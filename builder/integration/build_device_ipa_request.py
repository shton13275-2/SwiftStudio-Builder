"""Build generic iOS device target with signing disabled and package the app as IPA."""
from __future__ import annotations
import json,pathlib,sys
from typing import Any
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]))
from builder.integration.build_simulator_request import run,discover_container
from builder.package_device_ipa import package_device_app_as_ipa
def build_device_ipa_request(request:dict[str,Any],workspace:pathlib.Path)->dict[str,Any]:
 workspace=workspace.resolve();project=(workspace/request["project_path"]).resolve()
 try:project.relative_to(workspace)
 except ValueError:return {"success":False,"diagnostics":["Project path escapes the workspace."],"artifacts":[]}
 if not project.is_dir():return {"success":False,"diagnostics":["Project path is not an existing directory."],"artifacts":[]}
 found=discover_container(project)
 if found is None:return {"success":False,"diagnostics":["Could not uniquely detect an Xcode workspace or project."],"artifacts":[]}
 kind,container=found;listing=run(["xcodebuild","-list","-json","-workspace" if kind=="workspace" else "-project",str(container)])
 if listing["exit_code"]!=0:return {"success":False,"diagnostics":["Scheme discovery failed: "+listing["stderr"][-2500:]],"artifacts":[]}
 try:
  data=json.loads(listing["stdout"]);schemes=data.get("workspace",{}).get("schemes",[]) if kind=="workspace" else data.get("project",{}).get("schemes",[])
 except json.JSONDecodeError:return {"success":False,"diagnostics":["Invalid scheme-list JSON."],"artifacts":[]}
 if not isinstance(schemes,list) or not schemes:return {"success":False,"diagnostics":["No shared schemes were found."],"artifacts":[]}
 choice=request.get("scheme")
 if choice:
  if choice not in schemes:return {"success":False,"diagnostics":[f"Scheme not found: {choice}. Available: {', '.join(schemes)}"],"artifacts":[]}
  scheme=choice
 elif len(schemes)==1:scheme=schemes[0]
 else:return {"success":False,"diagnostics":["Multiple schemes found; specify scheme. Available: "+", ".join(schemes)],"artifacts":[]}
 out=workspace/"build-output"/request["request_id"];derived=out/"DerivedData";log=out/"xcodebuild-device.log";out.mkdir(parents=True,exist_ok=True)
 cmd=["xcodebuild","-workspace" if kind=="workspace" else "-project",str(container),"-scheme",scheme,"-configuration","Debug","-sdk","iphoneos","-destination","generic/platform=iOS","-derivedDataPath",str(derived),"CODE_SIGNING_ALLOWED=NO","CODE_SIGNING_REQUIRED=NO","CODE_SIGN_IDENTITY=","build"]
 build=run(cmd);log.write_text(build["stdout"]+"\n--- STDERR ---\n"+build["stderr"],encoding="utf-8")
 if build["exit_code"]!=0:return {"success":False,"diagnostics":["Device build failed. See xcodebuild-device.log. "+build["stderr"][-2000:]],"artifacts":[{"path":log,"name":log.name}]}
 products=derived/"Build"/"Products"/"Debug-iphoneos";apps=sorted(a for a in products.glob("*.app") if a.is_dir())
 if len(apps)!=1:return {"success":False,"diagnostics":[f"Expected one .app product, found {len(apps)}."],"artifacts":[{"path":log,"name":log.name}]}
 app=apps[0];packaged=package_device_app_as_ipa(workspace,app,out/"packages")
 xcode=run(["xcodebuild","-version"]);swift=run(["swift","--version"]);xt=xcode["stdout"].strip();st=swift["stdout"].strip()
 toolchain={"xcode_version":xt.splitlines()[0] if xcode["exit_code"]==0 and xt else None,"swift_version":st.splitlines()[0] if swift["exit_code"]==0 and st else None,"sdk":"iOS Device (iphoneos)"}
 ipa=workspace/packaged["ipa"];manifest=workspace/packaged["manifest"];report=out/"packages"/f"{ipa.name}-validation-report.json"
 artifacts=[{"path":f,"name":f.name} for f in (ipa,manifest,report,log) if f.is_file()]
 return {"success":bool(packaged["success"]),"scheme":scheme,"container":container.relative_to(workspace).as_posix(),"app_bundle":app.relative_to(workspace).as_posix(),"bundle_identifier":packaged["artifact_metadata"]["bundle_identifier"],"diagnostics":["Unsigned device IPA validation passed." if packaged["success"] else "IPA validation failed."],"toolchain":toolchain,"artifacts":artifacts}
