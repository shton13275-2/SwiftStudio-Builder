"""Swift project template utilities for the SwiftStudio Windows prototype."""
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
    return {
        "Sources/" + name + "App.swift": (
            "import SwiftUI\n\n"
            f"@main\nstruct {name}App: App {{\n"
            "    var body: some Scene {\n"
            "        WindowGroup {\n"
            "            ContentView()\n"
            "        }\n"
            "    }\n"
            "}\n"
        ),
        "Sources/ContentView.swift": (
            "import SwiftUI\n\n"
            "struct ContentView: View {\n"
            "    var body: some View {\n"
            "        VStack(spacing: 12) {\n"
            "            Image(systemName: \"swift\")\n"
            "                .font(.largeTitle)\n"
            "            Text(\"Hello, SwiftStudio!\")\n"
            "                .font(.title)\n"
            "        }\n"
            "        .padding()\n"
            "    }\n"
            "}\n"
        ),
        "README.md": f"# {name}\n\nCreated with SwiftStudio Windows prototype.\n",
    }

def write_project(project_dir: Path, project_name: str) -> list[Path]:
    created = []
    for relative, content in create_project_files(project_name).items():
        destination = project_dir / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8")
        created.append(destination)
    return created
