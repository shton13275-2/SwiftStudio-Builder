import unittest
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

from builder.windows_ide.swift_completion import (
    CompletionItem, completion_candidates, completion_prefix, completion_suffix, detect_sourcekit_lsp, expand_lsp_snippet,
)


class SwiftCompletionTests(unittest.TestCase):
    def test_prefix_filters_candidates_case_insensitively(self):
        items = completion_candidates("Tex")
        self.assertEqual([item.label for item in items], ["Text", "TextField"])

    def test_member_context_returns_member_candidates(self):
        items = completion_candidates("is", member_context=True)
        self.assertIn("isEmpty", [item.label for item in items])
        self.assertNotIn("import", [item.label for item in items])

    def test_swiftui_member_modifiers_insert_call_syntax(self):
        items = completion_candidates("pad", member_context=True)
        self.assertEqual(items[0].label, "padding()")
        self.assertEqual(items[0].insert_text, "padding()")

    def test_swiftui_member_completion_covers_common_modifiers(self):
        labels = {item.label for item in completion_candidates("", member_context=True, limit=100)}
        for modifier in ("frame()", "foregroundStyle()", "fontWeight()", "cornerRadius()", "onAppear()", "sheet()"):
            self.assertIn(modifier, labels)

    def test_property_wrapper_prefix_and_candidates(self):
        self.assertEqual(completion_prefix("var value: Int\\n@Sta"), "@Sta")
        items = completion_candidates("@Sta")
        self.assertEqual([item.label for item in items], ["@State", "@StateObject"])
        self.assertEqual(completion_prefix("var value = 1\\n@"), "@")
        self.assertIn("@Binding", [item.label for item in completion_candidates("@", limit=100)])

    def test_empty_prefix_returns_candidates_bounded_by_limit(self):
        items = completion_candidates("", limit=5)
        self.assertEqual(len(items), 5)
        self.assertTrue(all(isinstance(item, CompletionItem) for item in items))

    def test_prefix_and_suffix_extract_full_identifier_around_cursor(self):
        self.assertEqual(completion_prefix("let value = TextF"), "TextF")
        self.assertEqual(completion_suffix("ield()"), "ield")
        self.assertEqual(completion_prefix("@Sta"), "@Sta")
        self.assertEqual(completion_suffix("te = true"), "te")
        self.assertEqual(completion_prefix("object."), "")
        self.assertEqual(completion_suffix("()"), "")
        self.assertEqual(completion_prefix(""), "")
        self.assertEqual(completion_suffix(""), "")

    def test_lsp_snippet_expands_defaults_choices_and_tabstops(self):
        self.assertEqual(expand_lsp_snippet("func ${1:name}(${2:arg}: ${3:Type}) {$0}"), "func name(arg: Type) {}")
        self.assertEqual(expand_lsp_snippet("${1|first,second|} $2 ${TM_SELECTED_TEXT:chosen}"), "first  chosen")
        self.assertEqual(expand_lsp_snippet(r"\$literal \}"), "$literal }")

    def test_lsp_discovery_accepts_explicit_existing_path(self):
        with patch("builder.windows_ide.swift_completion.shutil.which", return_value=None):
            with patch("builder.windows_ide.swift_completion.Path.is_file", return_value=True):
                self.assertIsNotNone(detect_sourcekit_lsp("fake-sourcekit-lsp.exe"))

    def test_lsp_discovery_finds_versioned_toolchain_layout(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "Swift"
            executable = root / "Toolchains" / "6.4.3+Asserts" / "usr" / "bin" / "sourcekit-lsp.exe"
            executable.parent.mkdir(parents=True)
            executable.write_text("", encoding="utf-8")
            env = {
                "ProgramFiles": temp,
                "LOCALAPPDATA": str(Path(temp) / "Local"),
            }
            with patch("builder.windows_ide.swift_completion.shutil.which", return_value=None):
                with patch.dict(os.environ, env, clear=False):
                    self.assertEqual(
                        detect_sourcekit_lsp(),
                        str(executable.resolve()),
                    )

    def test_lsp_discovery_returns_none_when_unavailable(self):
        with patch("builder.windows_ide.swift_completion.shutil.which", return_value=None):
            with patch("builder.windows_ide.swift_completion.Path.is_file", return_value=False):
                self.assertIsNone(detect_sourcekit_lsp())


if __name__ == "__main__":
    unittest.main()
