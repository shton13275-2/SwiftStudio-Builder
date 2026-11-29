"""SwiftUI project template generation for the Windows IDE prototype."""
from pathlib import Path
import re


def sanitize_project_name(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_]", "", name)
    if not cleaned:
        raise ValueError("Project name must contain at least one letter, number, or underscore.")
    if cleaned[0].isdigit():
        cleaned = "App" + cleaned
    return cleaned


def create_project_files(project_name: str) -> dict[str, str]:
    name = sanitize_project_name(project_name)
    bundle_id = f"org.swiftstudio.{name.lower()}"
    app_source = "\n".join([
        "import SwiftUI", "",
        f"@main struct {name}App: App {{",
        "    var body: some Scene {",
        "        WindowGroup { ContentView() }",
        "    }",
        "}",
    ]) + "\n"
    view_source = "\n".join([
        "import SwiftUI", "",
        "struct ContentView: View {",
        "    var body: some View {",
        "        VStack(spacing: 12) {",
        "            Image(systemName: \"swift\").font(.largeTitle)",
        "            Text(\"Hello, SwiftStudio!\").font(.title)",
        "        }.padding()",
        "    }",
        "}",
    ]) + "\n"
    pbxproj = f"""// !$*UTF8*$!
{{
  archiveVersion = 1;
  objectVersion = 56;
  objects = {{
    A10000000000000000000001 = {{ isa = PBXProject; attributes = {{ LastUpgradeCheck = 1600; }}; buildConfigurationList = A10000000000000000000010; compatibilityVersion = "Xcode 14.0"; developmentRegion = en; mainGroup = A10000000000000000000002; productRefGroup = A10000000000000000000005; projectDirPath = ""; projectRoot = ""; targets = (A10000000000000000000008,); }};
    A10000000000000000000002 = {{ isa = PBXGroup; children = (A10000000000000000000003, A10000000000000000000005,); sourceTree = "<group>"; }};
    A10000000000000000000003 = {{ isa = PBXGroup; children = (A10000000000000000000004, A10000000000000000000006,); name = Sources; path = Sources; sourceTree = "<group>"; }};
    A10000000000000000000004 = {{ isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = {name}App.swift; sourceTree = "<group>"; }};
    A10000000000000000000006 = {{ isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = ContentView.swift; sourceTree = "<group>"; }};
    A10000000000000000000005 = {{ isa = PBXGroup; children = (A10000000000000000000007,); name = Products; sourceTree = "<group>"; }};
    A10000000000000000000007 = {{ isa = PBXFileReference; explicitFileType = wrapper.application; includeInIndex = 0; path = {name}.app; sourceTree = BUILT_PRODUCTS_DIR; }};
    A10000000000000000000008 = {{ isa = PBXNativeTarget; buildConfigurationList = A10000000000000000000011; buildPhases = (A10000000000000000000012, A10000000000000000000013,); buildRules = (); dependencies = (); name = {name}; productName = {name}; productReference = A10000000000000000000007; productType = "com.apple.product-type.application"; }};
    A10000000000000000000012 = {{ isa = PBXSourcesBuildPhase; buildActionMask = 2147483647; files = (A10000000000000000000014, A10000000000000000000015,); runOnlyForDeploymentPostprocessing = 0; }};
    A10000000000000000000014 = {{ isa = PBXBuildFile; fileRef = A10000000000000000000004; }};
    A10000000000000000000015 = {{ isa = PBXBuildFile; fileRef = A10000000000000000000006; }};
    A10000000000000000000013 = {{ isa = PBXFrameworksBuildPhase; buildActionMask = 2147483647; files = (); runOnlyForDeploymentPostprocessing = 0; }};
    A10000000000000000000010 = {{ isa = XCConfigurationList; buildConfigurations = (A10000000000000000000016, A10000000000000000000017,); defaultConfigurationIsVisible = 0; defaultConfigurationName = Release; }};
    A10000000000000000000011 = {{ isa = XCConfigurationList; buildConfigurations = (A10000000000000000000018, A10000000000000000000019,); defaultConfigurationIsVisible = 0; defaultConfigurationName = Release; }};
    A10000000000000000000016 = {{ isa = XCBuildConfiguration; buildSettings = {{ SDKROOT = iphoneos; }}; name = Debug; }};
    A10000000000000000000017 = {{ isa = XCBuildConfiguration; buildSettings = {{ SDKROOT = iphoneos; }}; name = Release; }};
    A10000000000000000000018 = {{ isa = XCBuildConfiguration; buildSettings = {{ PRODUCT_BUNDLE_IDENTIFIER = {bundle_id}; PRODUCT_NAME = "$(TARGET_NAME)"; SWIFT_VERSION = 5.0; TARGETED_DEVICE_FAMILY = "1,2"; IPHONEOS_DEPLOYMENT_TARGET = 16.0; GENERATE_INFOPLIST_FILE = YES; CODE_SIGNING_ALLOWED = NO; }}; name = Debug; }};
    A10000000000000000000019 = {{ isa = XCBuildConfiguration; buildSettings = {{ PRODUCT_BUNDLE_IDENTIFIER = {bundle_id}; PRODUCT_NAME = "$(TARGET_NAME)"; SWIFT_VERSION = 5.0; TARGETED_DEVICE_FAMILY = "1,2"; IPHONEOS_DEPLOYMENT_TARGET = 16.0; GENERATE_INFOPLIST_FILE = YES; CODE_SIGNING_ALLOWED = NO; }}; name = Release; }};
  }};
  rootObject = A10000000000000000000001;
}}
"""
    scheme = f"""<?xml version="1.0" encoding="UTF-8"?>
<Scheme LastUpgradeVersion="2660" version="1.7">
  <BuildAction parallelizeBuildables="YES" buildImplicitDependencies="YES">
    <BuildActionEntries>
      <BuildActionEntry buildForTesting="YES" buildForRunning="YES" buildForProfiling="YES" buildForArchiving="YES" buildForAnalyzing="YES">
        <BuildableReference BuildableIdentifier="primary" BlueprintIdentifier="A10000000000000000000008" BuildableName="{name}.app" BlueprintName="{name}" ReferencedContainer="container:{name}.xcodeproj"/>
      </BuildActionEntry>
    </BuildActionEntries>
  </BuildAction>
  <TestAction buildConfiguration="Debug" selectedDebuggerIdentifier="Xcode.DebuggerFoundation.Debugger" selectedLauncherIdentifier="Xcode.DebuggerFoundation.Launcher" shouldUseLaunchSchemeArgs="YES"/>
  <LaunchAction buildConfiguration="Debug" selectedDebuggerIdentifier="Xcode.DebuggerFoundation.Debugger" selectedLauncherIdentifier="Xcode.DebuggerFoundation.Launcher" launchStyle="0" useCustomWorkingDirectory="NO" ignoresPersistentStateOnLaunch="NO" debugDocumentVersioning="YES" debugServiceExtension="internal" allowLocationSimulation="YES">
    <BuildableProductRunnable runnableDebuggingMode="0">
      <BuildableReference BuildableIdentifier="primary" BlueprintIdentifier="A10000000000000000000008" BuildableName="{name}.app" BlueprintName="{name}" ReferencedContainer="container:{name}.xcodeproj"/>
    </BuildableProductRunnable>
  </LaunchAction>
  <ProfileAction buildConfiguration="Release" shouldUseLaunchSchemeArgs="YES">
    <BuildableProductRunnable runnableDebuggingMode="0">
      <BuildableReference BuildableIdentifier="primary" BlueprintIdentifier="A10000000000000000000008" BuildableName="{name}.app" BlueprintName="{name}" ReferencedContainer="container:{name}.xcodeproj"/>
    </BuildableProductRunnable>
  </ProfileAction>
  <AnalyzeAction buildConfiguration="Debug"/>
  <ArchiveAction buildConfiguration="Release" revealArchiveInOrganizer="YES"/>
</Scheme>
"""
"SwiftUI project template generation for the Windows IDE prototype."""
from pathlib import Path
import re


def sanitize_project_name(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_]", "", name)
    if not cleaned:
        raise ValueError("Project name must contain at least one letter, number, or underscore.")
    if cleaned[0].isdigit():
        cleaned = "App" + cleaned
    return cleaned


def create_project_files(project_name: str) -> dict[str, str]:
    name = sanitize_project_name(project_name)
    bundle_id = f"org.swiftstudio.{name.lower()}"
    app_source = "\n".join([
        "import SwiftUI", "",
        f"@main struct {name}App: App {{",
        "    var body: some Scene {",
        "        WindowGroup { ContentView() }",
        "    }",
        "}",
    ]) + "\n"
    view_source = "\n".join([
        "import SwiftUI", "",
        "struct ContentView: View {",
        "    var body: some View {",
        "        VStack(spacing: 12) {",
        "            Image(systemName: \"swift\").font(.largeTitle)",
        "            Text(\"Hello, SwiftStudio!\").font(.title)",
        "        }.padding()",
        "    }",
        "}",
    ]) + "\n"
    pbxproj = f"""// !$*UTF8*$!
{{
  archiveVersion = 1;
  objectVersion = 56;
  objects = {{
    A10000000000000000000001 = {{ isa = PBXProject; attributes = {{ LastUpgradeCheck = 1600; }}; buildConfigurationList = A10000000000000000000010; compatibilityVersion = "Xcode 14.0"; developmentRegion = en; mainGroup = A10000000000000000000002; productRefGroup = A10000000000000000000005; projectDirPath = ""; projectRoot = ""; targets = (A10000000000000000000008,); }};
    A10000000000000000000002 = {{ isa = PBXGroup; children = (A10000000000000000000003, A10000000000000000000005,); sourceTree = "<group>"; }};
    A10000000000000000000003 = {{ isa = PBXGroup; children = (A10000000000000000000004, A10000000000000000000006,); name = Sources; path = Sources; sourceTree = "<group>"; }};
    A10000000000000000000004 = {{ isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = {name}App.swift; sourceTree = "<group>"; }};
    A10000000000000000000006 = {{ isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = ContentView.swift; sourceTree = "<group>"; }};
    A10000000000000000000005 = {{ isa = PBXGroup; children = (A10000000000000000000007,); name = Products; sourceTree = "<group>"; }};
    A10000000000000000000007 = {{ isa = PBXFileReference; explicitFileType = wrapper.application; includeInIndex = 0; path = {name}.app; sourceTree = BUILT_PRODUCTS_DIR; }};
    A10000000000000000000008 = {{ isa = PBXNativeTarget; buildConfigurationList = A10000000000000000000011; buildPhases = (A10000000000000000000012, A10000000000000000000013,); buildRules = (); dependencies = (); name = {name}; productName = {name}; productReference = A10000000000000000000007; productType = "com.apple.product-type.application"; }};
    A10000000000000000000012 = {{ isa = PBXSourcesBuildPhase; buildActionMask = 2147483647; files = (A10000000000000000000014, A10000000000000000000015,); runOnlyForDeploymentPostprocessing = 0; }};
    A10000000000000000000014 = {{ isa = PBXBuildFile; fileRef = A10000000000000000000004; }};
    A10000000000000000000015 = {{ isa = PBXBuildFile; fileRef = A10000000000000000000006; }};
    A10000000000000000000013 = {{ isa = PBXFrameworksBuildPhase; buildActionMask = 2147483647; files = (); runOnlyForDeploymentPostprocessing = 0; }};
    A10000000000000000000010 = {{ isa = XCConfigurationList; buildConfigurations = (A10000000000000000000016, A10000000000000000000017,); defaultConfigurationIsVisible = 0; defaultConfigurationName = Release; }};
    A10000000000000000000011 = {{ isa = XCConfigurationList; buildConfigurations = (A10000000000000000000018, A10000000000000000000019,); defaultConfigurationIsVisible = 0; defaultConfigurationName = Release; }};
    A10000000000000000000016 = {{ isa = XCBuildConfiguration; buildSettings = {{ SDKROOT = iphoneos; }}; name = Debug; }};
    A10000000000000000000017 = {{ isa = XCBuildConfiguration; buildSettings = {{ SDKROOT = iphoneos; }}; name = Release; }};
    A10000000000000000000018 = {{ isa = XCBuildConfiguration; buildSettings = {{ PRODUCT_BUNDLE_IDENTIFIER = {bundle_id}; PRODUCT_NAME = "$(TARGET_NAME)"; SWIFT_VERSION = 5.0; TARGETED_DEVICE_FAMILY = "1,2"; IPHONEOS_DEPLOYMENT_TARGET = 16.0; GENERATE_INFOPLIST_FILE = YES; CODE_SIGNING_ALLOWED = NO; }}; name = Debug; }};
    A10000000000000000000019 = {{ isa = XCBuildConfiguration; buildSettings = {{ PRODUCT_BUNDLE_IDENTIFIER = {bundle_id}; PRODUCT_NAME = "$(TARGET_NAME)"; SWIFT_VERSION = 5.0; TARGETED_DEVICE_FAMILY = "1,2"; IPHONEOS_DEPLOYMENT_TARGET = 16.0; GENERATE_INFOPLIST_FILE = YES; CODE_SIGNING_ALLOWED = NO; }}; name = Release; }};
  }};
  rootObject = A10000000000000000000001;
}}
"""
    scheme = f"""<?xml version="1.0" encoding="UTF-8"?>
<Scheme LastUpgradeVersion="1600" version="1.7">
  <BuildAction parallelizeBuildables="YES" buildImplicitDependencies="YES"><BuildActionEntries><BuildActionEntry buildForTesting="YES" buildForRunning="YES" buildForProfiling="YES" buildForAnalyzing="YES"><BuildableReference BuildableIdentifier="primary" BlueprintIdentifier="A10000000000000000000008" BuildableName="{name}.app" BlueprintName="{name}" ReferencedContainer="container:{name}.xcodeproj"/></BuildActionEntry></BuildActionEntries>
  <TestAction buildConfiguration="Debug" selectedDebuggerIdentifier="Xcode.DebuggerFoundation.Debugger" selectedLauncherIdentifier="Xcode.DebuggerFoundation.Launcher" shouldUseLaunchSchemeArgs="YES"/>
  <LaunchAction buildConfiguration="Debug" selectedDebuggerIdentifier="Xcode.DebuggerFoundation.Debugger" selectedLauncherIdentifier="Xcode.DebuggerFoundation.Launcher" launchStyle="0" useCustomWorkingDirectory="NO" ignoresPersistentStateOnLaunch="NO" debugDocumentVersioning="YES" debugServiceExtension="internal" allowLocationSimulation="YES"/>
  <ProfileAction buildConfiguration="Release" shouldUseLaunchSchemeArgs="YES" savedToolIdentifier="" useCustomWorkingDirectory="NO" debugDocumentVersioning="YES"/>
  <AnalyzeAction buildConfiguration="Debug"/>
  <ArchiveAction buildConfiguration="Release" revealArchiveInOrganizer="YES"/>
</Scheme>
"""
    return {
        "Sources/" + name + "App.swift": app_source,
        "Sources/ContentView.swift": view_source,
        name + ".xcodeproj/project.pbxproj": pbxproj,
        name + ".xcodeproj/xcshareddata/xcschemes/" + name + ".xcscheme": scheme,
        "README.md": f"# {name}\n\nSwiftUI project generated by SwiftStudio Windows prototype.\n\nBundle identifier: {bundle_id}\n",
    }


def write_project(project_dir: Path, project_name: str) -> list[Path]:
    created = []
    for relative, content in create_project_files(project_name).items():
        destination = project_dir / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8")
        created.append(destination)
    return created
