import SwiftUI

@main
struct HelloIOSApp: App {
    var body: some Scene {
        WindowGroup {
            ContentView()
        }
    }
}

struct ContentView: View {
    var body: some View {
        VStack(spacing: 16) {
            Image(systemName: "hammer.fill")
                .font(.system(size: 44))
                .foregroundStyle(.blue)
            Text("SwiftStudio Builder")
                .font(.title2.bold())
            Text("iOS Simulator build test")
                .foregroundStyle(.secondary)
        }
        .padding()
    }
}
