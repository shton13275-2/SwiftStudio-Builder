"""Package an unsigned iOS device app bundle into an IPA and validate its contents."""
from __future__ import annotations
import hashlib,json,os,pathlib,plistlib,zipfile
from datetime import datetime,timezone
def sha256_file(path:pathlib.Path)->str:
 h=hashlib.sha256()
 with path.open("rb") as f:
  for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
 return h.hexdigest()
def package_device_app_as_ipa(workspace:pathlib.Path,app_path:pathlib.Path,output_dir:pathlib.Path)->dict:
 workspace,app_path,output_dir=workspace.resolve(),app_path.resolve(),output_dir.resolve()
 for candidate,label in ((app_path,"App bundle"),(output_dir,"Output directory")):
  try:candidate.relative_to(workspace)
  except ValueError:raise ValueError(f"{label} must remain inside workspace.") from None
 if app_path.suffix!=".app" or not app_path.is_dir():raise ValueError("Expected a built .app directory.")
 ip=app_path/"Info.plist"
 if not ip.is_file() or ip.is_symlink():raise ValueError("App bundle is missing a valid Info.plist.")
 try:info=plistlib.loads(ip.read_bytes())
 except (OSError,plistlib.InvalidFileException,ValueError):raise ValueError("App bundle Info.plist is invalid.") from None
 if not isinstance(info,dict):raise ValueError("App bundle Info.plist must contain a dictionary.")
 bid,exe=info.get("CFBundleIdentifier"),info.get("CFBundleExecutable")
 if (not isinstance(bid,str) or not bid.strip() or not isinstance(exe,str) or not exe or pathlib.Path(exe).name!=exe or any(c in exe for c in ("/",chr(92)))):
  raise ValueError("App bundle validation failed: bundle ID or executable name is invalid.")
 binary=app_path/exe
 if binary.is_symlink() or not binary.is_file() or binary.stat().st_size==0:raise ValueError("App bundle validation failed: executable missing or invalid.")
 output_dir.mkdir(parents=True,exist_ok=True)
 ipa=output_dir/f"{app_path.stem}.ipa";manifest=output_dir/f"{ipa.name}.manifest.json";report_path=output_dir/f"{ipa.name}-validation-report.json"
 root=pathlib.PurePosixPath("Payload")/app_path.name
 with zipfile.ZipFile(ipa,"w",compression=zipfile.ZIP_DEFLATED) as z:
  for cur,dirs,files in os.walk(app_path,followlinks=False):
   curp=pathlib.Path(cur);dirs[:]=sorted(d for d in dirs if not (curp/d).is_symlink())
   for name in sorted(files):
    f=curp/name
    if f.is_symlink():raise ValueError("Symbolic links are not allowed in IPA app bundle.")
    z.write(f,(root/f.relative_to(app_path).as_posix()).as_posix())
 with zipfile.ZipFile(ipa) as z:
  names=set(z.namelist());safe=all(not pathlib.PurePosixPath(n).is_absolute() and ".." not in pathlib.PurePosixPath(n).parts for n in names)
  required={(root/"Info.plist").as_posix(),(root/exe).as_posix()};integrity=z.testzip() is None;valid=integrity and required.issubset(names) and safe
 metadata={"artifact":ipa.name,"sha256":sha256_file(ipa),"artifact_size_bytes":ipa.stat().st_size,"application_bundle":app_path.name,"bundle_identifier":bid,"executable":exe,"build_target":"iOS Device","code_signing":"disabled","installable_on_physical_devices":False,"created_utc":datetime.now(timezone.utc).isoformat()}
 manifest.write_text(json.dumps(metadata,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
 report={"builder_stage":"unsigned-device-ipa-package-and-validation","success":bool(valid),"app_bundle":app_path.relative_to(workspace).as_posix(),"ipa":ipa.relative_to(workspace).as_posix(),"manifest":manifest.relative_to(workspace).as_posix(),"validation":{"zip_integrity_passed":integrity,"required_entries_present":required.issubset(names),"paths_safe":safe},"artifact_metadata":metadata}
 report_path.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
 return report
