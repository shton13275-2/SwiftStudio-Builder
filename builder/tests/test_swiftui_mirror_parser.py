import unittest

from builder.windows_ide.swiftui_mirror_parser import parse_swiftui_preview


class SwiftUIMirrorParserTests(unittest.TestCase):
    def test_nested_basic_views_and_button_action_is_not_executed(self):
        source = '''
        struct ContentView: View {
            var body: some View {
                VStack {
                    Text("Hello")
                    Button("Tap") { dangerousAction() }
                    HStack { Text("A"); Text("B") }
                }
            }
        }
        '''
        result = parse_swiftui_preview(source)
        self.assertIsNotNone(result.root)
        self.assertEqual(result.root.kind, "VStack")
        self.assertEqual([node.kind for node in result.root.children],
                         ["Text", "Button", "HStack"])
        self.assertEqual(result.root.children[0].text, "Hello")
        self.assertEqual(result.root.children[1].text, "Tap")
        self.assertEqual(len(result.root.children[2].children), 2)

    def test_container_frame_and_padding_modifiers_are_captured(self):
        result = parse_swiftui_preview("""
        var body: some View {
            HStack { Text("Sized") }.frame(width: 180, height: 60).padding(.horizontal, 8).foregroundStyle(Color.red).font(.title2).fontWeight(.bold).opacity(0.5)
        }
        """)
        self.assertEqual(result.root.modifiers.get("frame"), "width:180,height:60")
        self.assertEqual(result.root.modifiers.get("padding"), ".horizontal,8")
        self.assertEqual(result.root.modifiers.get("foregroundStyle"), "Color.red")
        self.assertEqual(result.root.modifiers.get("font"), ".title2")
        self.assertEqual(result.root.modifiers.get("fontWeight"), ".bold")
        self.assertEqual(result.root.modifiers.get("opacity"), "0.5")

    def test_named_color_view_and_frame_are_parsed(self):
        result = parse_swiftui_preview("""
        var body: some View {
            Color.blue.frame(width: 40, height: 20)
        }
        """)
        self.assertEqual(result.root.kind, "Color")
        self.assertEqual(result.root.modifiers.get("color"), "Color.blue")
        self.assertEqual(result.root.modifiers.get("frame"), "width:40,height:20")

    def test_rgb_color_view_constructor_is_parsed(self):
        result = parse_swiftui_preview("""
        var body: some View {
            Color(red: 0.2, green: 0.5, blue: 1.0)
        }
        """)
        self.assertEqual(result.root.kind, "Color")
        self.assertEqual(result.root.modifiers.get("color"), "Color(red:0.2,green:0.5,blue:1.0)")

    def test_line_limit_modifier_is_parsed(self):
        result = parse_swiftui_preview("""
        var body: some View {
            Text("Truncate").lineLimit(1)
        }
        """)
        self.assertEqual(result.root.modifiers.get("lineLimit"), "1")

    def test_static_container_background_is_parsed(self):
        result = parse_swiftui_preview("""
        var body: some View {
            VStack { Text("Background") }.background(Color.blue)
        }
        """)
        self.assertEqual(result.root.modifiers.get("background"), "Color.blue")

    def test_stack_spacing_is_parsed(self):
        result = parse_swiftui_preview('''
        var body: some View {
            VStack(spacing: 14) { Text("Spaced") }
        }
        ''')
        self.assertEqual(result.root.modifiers.get("spacing"), "14")

    def test_static_modifiers_are_recorded(self):
        result = parse_swiftui_preview('''
        var body: some View {
            Text("Preview").padding(12).foregroundStyle(Color.blue).font(.title)
        }
        ''')
        self.assertEqual(result.root.kind, "Text")
        self.assertEqual(result.root.text, "Preview")
        self.assertIn("padding", result.root.modifiers)
        self.assertIn("foregroundStyle", result.root.modifiers)
        self.assertIn("font", result.root.modifiers)

    def test_string_with_delimiter_and_comment(self):
        result = parse_swiftui_preview('''
        var body: some View {
            VStack { Text("A } \\"quote\\"") // brace in comment }
                Spacer()
            }
        }
        ''')
        self.assertEqual(result.root.kind, "VStack")
        self.assertEqual(result.root.children[0].kind, "Text")
        self.assertIn('quote', result.root.children[0].text)

    def test_unsupported_view_reports_warning_without_execution(self):
        result = parse_swiftui_preview('''
        var body: some View {
            VStack { CustomView() }
        }
        ''')
        self.assertEqual(result.root.kind, "VStack")
        self.assertTrue(any("Unsupported SwiftUI node" in d.message for d in result.diagnostics))

    def test_unsupported_custom_view_children_are_not_leaked(self):
        result = parse_swiftui_preview('''
        var body: some View {
            VStack {
                CustomView { Text("Should not be parsed") }
                Text("Sibling")
            }
        }
        ''')
        self.assertEqual([n.text for n in result.root.children], ["Sibling"])

    def test_button_trailing_label_closure_is_parsed_without_action_execution(self):
        result = parse_swiftui_preview("""
        var body: some View {
            Button(action: { sideEffect() }) { Text("Closure label") }
        }
        """)
        self.assertEqual(result.root.kind, "Button")
        self.assertEqual(result.root.text, "Closure label")
        self.assertEqual(result.root.children[0].kind, "Text")

    def test_button_label_closure_inside_arguments_is_parsed(self):
        result = parse_swiftui_preview("""
        var body: some View {
            Button(action: { action() }, label: { Text("Argument label") })
        }
        """)
        self.assertEqual(result.root.text, "Argument label")
        self.assertEqual(result.root.children[0].text, "Argument label")

    def test_button_named_label_closure_is_parsed(self):
        result = parse_swiftui_preview("""
        var body: some View {
            Button { action() } label: { Text("Named label") }
        }
        """)
        self.assertEqual(result.root.text, "Named label")
        self.assertEqual(result.root.children[0].text, "Named label")

    def test_stack_alignment_argument_is_parsed(self):
        result = parse_swiftui_preview("""
        var body: some View {
            VStack(alignment: .leading) {
                Text("Left")
            }
        }
        """)
        self.assertEqual(result.root.modifiers.get("alignment"), ".leading")

    def test_zstack_alignment_argument_is_parsed(self):
        result = parse_swiftui_preview("""
        var body: some View {
            ZStack(alignment: .topTrailing) {
                Text("Badge")
            }
        }
        """)
        self.assertEqual(result.root.modifiers.get("alignment"), ".topTrailing")

    def test_frame_alignment_modifier_is_parsed(self):
        result = parse_swiftui_preview("""
        var body: some View {
            Text("Aligned").frame(width: 200, alignment: .trailing)
        }
        """)
        self.assertEqual(result.root.modifiers.get("frameAlignment"), ".trailing")

    def test_flexible_frame_and_font_weight_are_captured(self):
        result = parse_swiftui_preview("""
        var body: some View {
            Text("Flexible").frame(maxWidth: .infinity, maxHeight: .infinity).fontWeight(.bold)
        }
        """)
        self.assertEqual(result.root.modifiers.get("frame"), "maxWidth:.infinity,maxHeight:.infinity")
        self.assertEqual(result.root.modifiers.get("fontWeight"), ".bold")

    def test_text_alignment_modifier_is_captured(self):
        result = parse_swiftui_preview("""
        var body: some View {
            Text("Aligned").multilineTextAlignment(.center).lineLimit(3)
        }
        """)
        self.assertEqual(result.root.modifiers.get("multilineTextAlignment"), ".center")
        self.assertEqual(result.root.modifiers.get("lineLimit"), "3")

    def test_lazy_stacks_form_group_and_scrollview_parse(self):
        result = parse_swiftui_preview("""
        var body: some View {
            Form {
                Group { LazyVStack(spacing: 8) {
                    Text("One")
                    LazyHStack { Text("Two") }
                } }
                ScrollView(.horizontal) { HStack { Text("Card") } }
            }
        }
        """)
        self.assertEqual(result.root.kind, "Form")
        group = result.root.children[0]
        lazy_v = group.children[0]
        self.assertEqual(lazy_v.kind, "LazyVStack")
        self.assertEqual(lazy_v.modifiers.get("spacing"), "8")
        scroll = result.root.children[1]
        self.assertEqual(scroll.kind, "ScrollView")
        self.assertEqual(scroll.modifiers.get("orientation"), "horizontal")
        self.assertEqual(scroll.children[0].kind, "HStack")

    def test_static_shapes_and_divider_are_parsed(self):
        result = parse_swiftui_preview("""
        var body: some View {
            VStack {
                RoundedRectangle(cornerRadius: 14).fill(Color.blue).frame(width: 120, height: 60)
                Circle().stroke(Color.red, lineWidth: 3).frame(width: 44, height: 44)
                Capsule().fill(Color.green)
                Rectangle().fill(Color.orange)
                Ellipse().fill(Color.purple)
                Divider()
            }
        }
        """)
        self.assertEqual([node.kind for node in result.root.children],
                         ["RoundedRectangle", "Circle", "Capsule", "Rectangle", "Ellipse", "Divider"])
        rounded = result.root.children[0]
        self.assertEqual(rounded.modifiers.get("cornerRadius"), "14")
        self.assertEqual(rounded.modifiers.get("fill"), "Color.blue")
        self.assertEqual(rounded.modifiers.get("frame"), "width:120,height:60")
        circle = result.root.children[1]
        self.assertEqual(circle.modifiers.get("stroke"), "Color.red,lineWidth:3")

    def test_shape_background_and_opacity_modifiers_are_parsed(self):
        result = parse_swiftui_preview("""
        var body: some View {
            RoundedRectangle(cornerRadius: 8).fill(Color.blue).background(Color.red).opacity(0.5)
        }
        """)
        self.assertEqual(result.root.modifiers.get("background"), "Color.red")
        self.assertEqual(result.root.modifiers.get("opacity"), "0.5")

    def test_static_overlay_closure_and_alignment_are_parsed_without_execution(self):
        result = parse_swiftui_preview("""
        var body: some View {
            Text("Base").overlay(alignment: .topTrailing) {
                Text("Badge").background(Color.red)
            }
        }
        """)
        self.assertEqual(result.root.text, "Base")
        self.assertEqual(result.root.modifiers.get("overlayAlignment"), ".topTrailing")
        overlay = result.root.modifiers.get("overlayNode")
        self.assertIsNotNone(overlay)
        self.assertEqual(overlay.kind, "Text")
        self.assertEqual(overlay.text, "Badge")
        self.assertEqual(overlay.modifiers.get("background"), "Color.red")

    def test_clipshape_static_shape_is_captured_and_warns_about_mask_limit(self):
        result = parse_swiftui_preview("""
        var body: some View {
            Text("Clipped").clipShape(RoundedRectangle(cornerRadius: 12))
        }
        """)
        self.assertEqual(result.root.modifiers.get("clipShape"), "RoundedRectangle(cornerRadius:12)")
        self.assertTrue(any("cannot be pixel-clipped" in item.message for item in result.diagnostics))

    def test_image_asset_name_is_parsed_as_static_placeholder(self):
        result = parse_swiftui_preview('''
        var body: some View {
            Image("logo")
        }
        ''')
        self.assertEqual(result.root.kind, "Image")
        self.assertEqual(result.root.text, "logo")
        self.assertEqual(result.root.modifiers.get("imageSource"), "asset")
        self.assertEqual(result.root.modifiers.get("imageName"), "logo")

    def test_system_symbol_name_is_parsed_without_runtime_lookup(self):
        result = parse_swiftui_preview('''
        var body: some View {
            Image(systemName: "star.fill").frame(width: 24, height: 24)
        }
        ''')
        self.assertEqual(result.root.kind, "Image")
        self.assertEqual(result.root.text, "star.fill")
        self.assertEqual(result.root.modifiers.get("imageSource"), "systemSymbol")
        self.assertEqual(result.root.modifiers.get("imageName"), "star.fill")
        self.assertEqual(result.root.modifiers.get("frame"), "width:24,height:24")

    def test_missing_body_is_diagnostic(self):
        result = parse_swiftui_preview('struct EmptyView {}')
        self.assertIsNone(result.root)
        self.assertTrue(result.diagnostics)


if __name__ == "__main__":
    unittest.main()
