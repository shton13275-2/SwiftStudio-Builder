import pathlib,plistlib,tempfile,unittest,zipfile
from builder.package_device_ipa import package_device_app_as_ipa
from builder.integration.build_device_ipa_request import build_device_ipa_request
from unittest.mock import patch
import json
class UnsignedDeviceIPATests(unittest.TestCase):
 def create_app(self,root):
  app=root/"products/Demo.app";app.mkdir(parents=True);(app/"Demo").write_bytes(b"executable");(app/"Assets.car").write_bytes(b"assets")
  (app/"Info.plist").write_bytes(plistlib.dumps({"CFBundleIdentifier":"org.example.demo","CFBundleExecutable":"Demo"}));return app
 def test_package_structure_and_metadata(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=pathlib.Path(tmp);app=self.create_app(root);out=root/"packages";report=package_device_app_as_ipa(root,app,out)
   self.assertTrue(report["success"])
   with zipfile.ZipFile(out/"Demo.ipa") as z:
    self.assertIsNone(z.testzip());self.assertIn("Payload/Demo.app/Info.plist",z.namelist());self.assertIn("Payload/Demo.app/Demo",z.namelist());self.assertIn("Payload/Demo.app/Assets.car",z.namelist())
   self.assertEqual(report["artifact_metadata"]["code_signing"],"disabled");self.assertFalse(report["artifact_metadata"]["installable_on_physical_devices"])
 def test_rejects_paths_outside_workspace(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=pathlib.Path(tmp);app=self.create_app(root)
   with self.assertRaises(ValueError):package_device_app_as_ipa(root,app,root.parent/"outside")
 def test_rejects_bad_executable_metadata(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=pathlib.Path(tmp);app=root/"Broken.app";app.mkdir();(app/"Info.plist").write_bytes(plistlib.dumps({"CFBundleIdentifier":"x","CFBundleExecutable":"../escape"}))
   with self.assertRaises(ValueError):package_device_app_as_ipa(root,app,root/"out")
 def mock_xcode(self,schemes):
  def mocked(command,capture_output,text,check):
   if "-list" in command:return type("R",(),{"returncode":0,"stdout":json.dumps({"project":{"schemes":schemes}}),"stderr":""})()
   if "-derivedDataPath" in command:
    dd=pathlib.Path(command[command.index("-derivedDataPath")+1]);app=dd/"Build/Products/Debug-iphoneos/Demo.app";app.mkdir(parents=True);(app/"Demo").write_bytes(b"exec");(app/"Info.plist").write_bytes(plistlib.dumps({"CFBundleIdentifier":"org.example.demo","CFBundleExecutable":"Demo"}))
    return type("R",(),{"returncode":0,"stdout":"BUILD SUCCEEDED","stderr":""})()
   return type("R",(),{"returncode":0,"stdout":"Xcode 26\nSwift 6","stderr":""})()
  return mocked
 def test_runner_unsigned_ipa_success(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=pathlib.Path(tmp);(root/"project/Demo.xcodeproj").mkdir(parents=True);request={"request_id":"ipa-test","project_path":"project","target":"device_ipa"}
   with patch("builder.integration.build_device_ipa_request.subprocess.run",side_effect=self.mock_xcode(["Demo"])):
    result=build_device_ipa_request(request,root)
   self.assertTrue(result["success"],result["diagnostics"]);self.assertTrue(any(a["name"].endswith(".ipa") for a in result["artifacts"]))
 def test_runner_rejects_ambiguous_schemes(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=pathlib.Path(tmp);(root/"project/Demo.xcodeproj").mkdir(parents=True);request={"request_id":"ipa-test2","project_path":"project","target":"device_ipa"}
   with patch("builder.integration.build_device_ipa_request.subprocess.run",side_effect=self.mock_xcode(["Demo","Tests"])):
    result=build_device_ipa_request(request,root)
   self.assertFalse(result["success"]);self.assertIn("Multiple schemes",result["diagnostics"][0])
if __name__=="__main__":unittest.main()
