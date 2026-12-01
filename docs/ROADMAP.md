## SwiftUI live preview (feature branch implementation underway)
- [x] M0 design/spec: [SwiftUI Mirror design](SWIFTUI_MIRROR_PREVIEW.md).
- [x] M1 parser/model for supported static SwiftUI subset with diagnostics and tests.
- [x] M2 standalone Tk renderer and renderer-helper tests.
- [x] M3 IDE toolbar entry, preview window, 600 ms editor-change debounce, and light/dark toggle.
- [x] M4 static rendering: text, disabled Button label, Spacer/Image placeholder, VStack/HStack/ZStack, Lazy stacks, Form/Group, ScrollView, alignments, spacing, basic colors, fonts, frame dimensions/flex, padding, background/foreground inheritance, font inheritance, opacity blending, Color views, and lineLimit approximation.
- [x] M4.1 static backgrounds for stack/group/ScrollView containers (Builder CI #710 and Windows #139).
- [x] M4.2 container frame dimensions/flexible sizing and padding (Builder CI #715 and Windows #144).
- [x] M4.3 inherit static container foreground and ScrollView background tint (Builder CI #716 and Windows #145).
- [x] M4.4 inherit container font and fontWeight (Builder CI #717 and Windows #146).
- [x] M4.5 static opacity blending approximation (Builder CI #720 and Windows #149).
- [x] M4.6 static Color view rendering (Builder CI #721 and Windows #150).
- [x] M4.7 approximate Text lineLimit truncation (Builder CI #723 and Windows #152).
- [x] M4.8 Image symbol-name placeholder labels (Builder CI #724 tests and Windows Build #153 passed).\n- [x] Swift completion M4.9 property-wrapper candidates/trigger (@State, @Binding, etc.) (Builder CI #725 and Windows Build #154 passed).
- [ ] M5 optional Apple-runtime preview validation; local Mirror remains approximate and does not execute Swift.
- Scope caveat: local Mirror does not faithfully represent arbitrary SwiftUI, execute actions, or dynamic code. Source mapping and Apple-runtime validation remain separate.


## Swift code completion (2026-12-01)
- [ ] C5 synthetic completion quality benchmark implementation and CI verification (in progress). It measures fixture ranking/insertion correctness; processing time is report-only. Live LSP latency and semantic quality across real Swift projects remain unmeasured.
