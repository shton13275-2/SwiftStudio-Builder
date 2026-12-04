# SwiftUI Mirror — Live Preview Design

## Goal
Provide an automatically updating, fast Windows-side approximation of SwiftUI layout while editing. It is explicitly a **mirror/approximation**, not Apple's SwiftUI runtime and not a substitute for Xcode/Simulator validation.

## Two preview modes
1. **Mirror (local, fast):** Parse a supported subset of SwiftUI declarative syntax into a normalized view tree and render that tree locally. Updates are debounced after edits and only changed tree nodes are refreshed when safe.
2. **Apple-runtime validation (remote):** Optional Simulator-based preview through macOS/Xcode workflows. This mode is slower and validates actual Apple rendering; it must not be described as instant.

## First milestone: parser and static preview foundation
- A pure-Python, Tk-independent parser module and unit tests.
- Supported static subset: Text string literals; VStack/HStack with static alignment; ZStack with static alignment (approximate overlays); LazyVStack/LazyHStack; ScrollView with vertical/horizontal scrollbars and dynamic scroll region; Form; Group; Button static labels and label closures (action closures ignored); Spacer; Image placeholder; basic named/hex colors; directional padding approximations; explicit frame dimensions/alignment and maxWidth/maxHeight: .infinity flexible sizing; foreground/background/font/fontWeight and multilineTextAlignment/lineLimit parsing. ZStack child sizes are approximate; lineLimit is not faithfully truncated.
- Alignment approximations map `.leading/.trailing/.center` and `.top/.bottom` plus combined ZStack values to Tk anchor placement. Frame alignment is applied when explicitly specified; otherwise stack alignment remains inherited.
- Preview clearly labels unsupported constructs and parse failures; never silently claims faithful SwiftUI behavior.
- No execution of user Swift code, closures, expressions, scripts, or project build commands in the local mirror.
- Parser handles balanced braces/parentheses and string/comment boundaries; if unsupported or ambiguous syntax is encountered, emits a diagnostic and safely falls back to an explanatory placeholder instead of inventing output.
- Update scheduling uses debounce (initial target 500–700 ms), cancels superseded render work, and applies results only on Tk main thread.
- Device canvas uses an iPhone-like portrait proportion, centers and scales to fit, and has a light/dark toggle. Static font presets, frame dimensions and stack spacing have basic approximation support.

## Rendering approach
Keep the parser/model separate from UI. Initial normalized nodes are data-only (kind, text/label, children, modifiers, source span, warnings). Tk renderer maps nodes to widgets. Pure helper tests must not import Tkinter because the macOS CI Python environment may not ship `_tkinter`. Layout approximations are documented: SwiftUI spacing, font metrics, dynamic type, safe-area, navigation, state, animations, and platform controls may differ.

## Milestones
- [x] M0 design/spec (this document).
- [x] M1 parser/model + unit tests for supported subset and failure cases (initial subset).
- [x] M2 standalone Tk renderer + helper tests (interactive widget behavior still needs Windows validation).
- [x] M3 editor toolbar integration and 600 ms debounced auto-refresh, preview status and theme toggle.
- [ ] M4 improve supported subset/modifiers and source-to-preview selection.
- [ ] M5 optional remote Apple Simulator validation flow; do not use Actions on every keystroke.

## Acceptance criteria for M1/M2
- Pure parser tests cover nesting, strings containing delimiters, comments, modifiers, malformed input and unsupported syntax.
- Rendering input is deterministic model data; no Swift code execution.
- Unsupported syntax yields explicit diagnostic.
- Existing IDE tests/build/EXE workflow remain green.
- Documentation distinguishes local mirror from authentic Apple preview and makes no unmeasured speed claims.


## Current batch — flexible layout and modifiers
- Added static detection of flexible frame(maxWidth: .infinity) and frame(maxHeight: .infinity) requests. Tk children expand within their parent layout as an approximation.
- Added edge-aware padding for .horizontal, .vertical, .leading, .trailing, .top, and .bottom, with default padding approximated as 10 Tk pixels.
- Added .fontWeight(.bold/.semibold/.heavy/.black) approximation.
- The mirror remains static-only. Frame expansion is limited by the Tk parent layout; SwiftUI layout priority, intrinsic sizing, and corner-radius rendering are not implemented.


## Fidelity improvement batch — static shape primitives (2026-12-01)
- Added parser support for `Rectangle`, `RoundedRectangle(cornerRadius:)`, `Circle`, `Capsule`, `Ellipse`, and `Divider`.
- Added static `.fill(Color...)`, `.stroke(Color..., lineWidth:)`, and `.strokeBorder(...)` modifier capture.
- Tk Canvas draws the supported shape types with explicit pixel dimensions and approximate rounded corners; Divider is a thin separator.
- Shape rendering is still approximate: no SwiftUI stroke placement, adaptive colors, gradients, clipping, shadows, animation, layout negotiation, or dynamic content. Unsupported modifiers are diagnosed.
- Shapes support static background color and opacity blending; Windows GUI smoke asserts drawing, explicit dimensions, and blending. Actions validation is pending.

## Verification update (2026-11-30)
- Python unit tests passed in Builder CI #695.
- Windows GUI smoke passed for flexible width and fontWeight in Windows EXE Build #124.
- Standalone EXE packaging, launch smoke, and artifact upload passed.
- Full Builder CI remains in progress; static preview fidelity remains approximate.



## Fidelity batch 2 — Overlay and clipping support (2026-12-01)
- Parser captures static `.overlay { ... }` and `.overlay(alignment: ...)` closures as data-only child nodes; the Swift action/runtime is never evaluated.
- Renderer places the static overlay as a separate Tk widget layer at common alignment positions. This is a layout approximation, not native SwiftUI compositing.
- `.clipShape(...)` is captured for the basic static shapes (Rectangle, RoundedRectangle, Circle, Capsule, Ellipse), but actual non-rectangular pixel clipping of Tk child widgets is not implemented. The parser emits an explicit diagnostic so the preview does not imply that masking occurred.
- Windows GUI smoke for an aligned badge overlay and the clipShape limitation warning passed in Windows Executable Build #46574237193. Parser/unit tests and the complete Builder CI passed in #46574237175.


## Fidelity batch 3 — Images and system-symbol stand-ins (2026-12-01)
- Parser records static `Image("asset-name")` as an asset placeholder and `Image(systemName: "symbol")` as a system-symbol request. Dynamic image values are not evaluated.
- Renderer uses a small built-in Unicode mapping for common symbol names; unsupported names show a generic outline glyph. This is not Apple's SF Symbols artwork, font, or renderer and may vary by Windows font.
- Asset image contents are not loaded in this batch. The preview displays the asset name as a placeholder.
- Static `.frame(width:height:)` modifiers continue to be captured for image nodes; layout sizing is approximate.
- Parser and helper tests are added. Windows GUI smoke initially failed on a label-text expectation; the validator was changed to assert symbol metadata and glyph separately. Follow-up CI is pending.


## Stage 4 — local static asset image loading (branch `preview-fidelity-image-assets`)
- `Image("assetName")` looks for a local file with that name in the opened Swift file's directory and common resource directories (`Assets`, `Resources`, `Images`, `Resources/Images`), and for image-set filenames inside `.xcassets` catalogs.
- Supported file formats in this batch: PNG, GIF, PPM and PGM, matching Tk `PhotoImage` support. JPEG/WebP are not included.
- Actual image widgets are shown when a matching supported file is found. Otherwise a named placeholder remains. Large images are downsized by integer subsampling to stay within preview bounds; this does not upscale small images or preserve precise SwiftUI sizing.
- Asset lookup accepts only simple asset names, not path strings, and resolved files must remain within the opened project directory. Dynamic expressions remain unsupported and are never executed.
- Added pure helper tests for resource-directory lookup, asset-catalog `Contents.json`, missing names and path rejection, plus Windows GUI smoke coverage for a real temporary PNG. CI is pending.

### Stage 4 CI fixture fix (2026-12-01)
- First Windows GUI smoke run failed in fixture setup (`PhotoImage.save` is unavailable). The smoke fixture now writes a valid tiny PNG directly from embedded bytes, without extra dependencies. Rerun CI; Stage 4 remains pending until verified.

### Second Stage 4 smoke-fixture correction (2026-12-01)
- The previous correction did not replace the fixture lines; CI log confirmed `PhotoImage.save()` was still called. This has now been corrected directly: the GUI smoke test builds a valid 1×1 RGBA PNG using standard-library `struct` and `zlib`, then writes it as bytes. Verify the new CI run before claiming Stage 4 passes.


### Stage 4 smoke-test follow-up (2026-12-01)
- Latest Windows GUI smoke run failed because PNG fixture byte literals were double-escaped and wrote text instead of binary PNG bytes. Corrected the fixture source to use normal Python byte escapes in commit `ef29870`; rerun CI before declaring Stage 4 verified.


## Stage 5.3 — Spacer and stack-axis expansion (implemented; CI pending)
- The preview root now fills the available device content viewport, giving flexible layouts a bounded area to expand within.
- Static `Spacer()` nodes expand along their parent stack's main axis: vertical in VStack/LazyVStack, horizontal in HStack/LazyHStack. Multiple spacers share available pack expansion approximately.
- GUI smoke coverage checks vertical and horizontal Spacer fill/expand configuration.
- This remains Tk pack geometry, not SwiftUI layout negotiation. Flexible spacing, alignment, intrinsic sizes, and nested frames can differ from native SwiftUI.


## Stage 5.4 — Stack alignment coverage (implemented; CI pending)
- The renderer's existing cross-axis alignment mapping is now covered by Windows GUI smoke: `VStack(alignment: .trailing)` anchors children to the right, and `HStack(alignment: .bottom)` anchors children to the bottom.
- This is Tk pack-anchor behavior; SwiftUI alignment guides and custom alignment IDs are not supported.


## Stage 5.4 device-test follow-up — adaptive text wrapping (2026-12-01)
- Real Windows preview testing found Text and image-symbol labels clipping horizontally even when Device and Safe Area settings changed.
- Confirmed renderer cause: Text Labels used a fixed `wraplength=300` instead of the available parent width.
- Text and placeholder/system-symbol labels now calculate wraplength from their parent width and update when the parent resizes. The local preview remains a Tk approximation; native SwiftUI text metrics are not reproduced.
- Added helper tests and a Windows GUI smoke assertion for width adaptation. CI/device validation is pending.


## Dynamic Island visual refinement (2026-12-01)
- Refined the island pill with a dark fill and subtle outline.
- Added a small camera/sensor detail to iPhone presets, scaled with the viewport; generic preset hides it.
- Added helper geometry checks and GUI smoke assertions for sensor visibility.
- Still a Tk approximation: it does not emulate live Dynamic Island activities, animations, or iOS status-bar behavior.


## Dynamic Island shape refinement
- Replaced the ellipse with a smooth capsule outline (rounded ends, elongated pill silhouette).
- Moved the camera/lens detail to the left end of the capsule.
- Added geometry unit tests and a GUI smoke assertion for the capsule renderer.
- This remains a Tk approximation, not native iOS rendering.


## Window behavior — Always on top
- The local preview window includes an **Always on top** checkbox. When enabled, it requests the Tk/Windows topmost window attribute so the preview stays above other windows. It is off by default and can be switched off at any time.
- This is a native window-level toggle; it does not change the rendered preview or project source.


## Runtime error handling (2026-12-01)
- If the local renderer throws during refresh, the preview window now shows a readable error placeholder and diagnostic instead of leaving a blank canvas.
- If preview initialization fails, the IDE removes the partial window and reports the exception in a dialog.
- The error-handling behavior must be verified in the Windows GUI smoke validator; this is not proof of every real SwiftUI source renders correctly.


## Verified runtime initialization fix
- Windows CI log identified the blank-window root cause: the Always-on-top checkbox callback referenced a method that was not implemented. The missing callback has now been added; verify GUI smoke again.


## Audit follow-up (2026-12-01)
- Reviewed PR #6 renderer/helper/test changes after the blank-window incident. Found the adaptive wrap helper was tested but the renderer duplicated the logic, and the 80 px minimum could exceed narrow parent widths.
- Renderer now uses the tested helper and the wrap width is bounded to the available width. GUI smoke now injects a rendering exception, verifies visible error status/diagnostics/placeholder, then verifies recovery with valid source.
- Fixed the render-error placeholder newline escaping so the error text is formatted across lines.
- Verification is pending on the updated PR head.


## Audit: preview initialization failure handling (2026-12-01)
- Preview initialization is wrapped at the IDE launch point. If construction fails, the IDE removes any partially created SwiftUI Mirror Toplevel, clears the stale preview reference, and shows the exception dialog.
- Reopening a preview also handles a stale/destroyed window reference.
- CI pending.


## GUI smoke test layout caveat
- The CI GUI smoke intentionally withdraws the root window; widget widths can remain at 1 px before mapping. Text wrap assertions now compare against the shared helper output instead of assuming a realized viewport width, while unit tests verify actual width calculations.

- Corrected the launch-error dialog's newline formatting so the exception appears on separate lines rather than as escaped characters.


## GUI smoke fixture lifetime correction
- The render-error recovery test re-renders the preview, so the temporary asset directory must remain alive for the entire smoke test. Changed asset tempdir lifetime from constructor-only scope to test scope to avoid false image-load failures.


## GUI smoke fixture indentation correction
- Reworked the test setup block to ensure the PNG fixture is created once and the temporary directory persists through all recovery checks.

- Fixed the PNG smoke-fixture helper syntax (missing closing parenthesis), caught by Windows CI before GUI tests could run.
