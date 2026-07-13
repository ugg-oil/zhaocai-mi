import SwiftUI

struct SpriteView: View {
    let cat: CatKind
    let animation: PetAnimation
    @State private var frameIndex = 0
    @State private var timer: Timer?

    var body: some View {
        Group {
            if let image = loadFrame() {
                Image(nsImage: image)
                    .interpolation(.none)
                    .resizable()
                    .aspectRatio(contentMode: .fit)
            } else {
                Image(systemName: "cat.fill")
                    .font(.system(size: 48))
                    .foregroundStyle(.orange)
            }
        }
        .frame(width: 72, height: 72)
        .onAppear { startTimer() }
        .onDisappear { stopTimer() }
        .onChange(of: animation) { _ in
            frameIndex = 0
            startTimer()
        }
        .onChange(of: cat) { _ in
            frameIndex = 0
            startTimer()
        }
    }

    private var resourceBundle: Bundle {
        #if SWIFT_PACKAGE
        return Bundle.module
        #else
        return Bundle.main
        #endif
    }

    private func loadFrame() -> NSImage? {
        let name = "\(animation.rawValue)_\(frameIndex)"
        let subdirs = [
            "Sprites/\(cat.spriteFolder)",
            cat.spriteFolder,
        ]
        let bundles = [resourceBundle, Bundle.main]
        for bundle in bundles {
            for sub in subdirs {
                if let url = bundle.url(forResource: name, withExtension: "png", subdirectory: sub) {
                    return NSImage(contentsOf: url)
                }
            }
        }
        return nil
    }

    private func startTimer() {
        stopTimer()
        let fps = animation.fps
        timer = Timer.scheduledTimer(withTimeInterval: 1.0 / fps, repeats: true) { _ in
            frameIndex = (frameIndex + 1) % animation.frameCount
        }
    }

    private func stopTimer() {
        timer?.invalidate()
        timer = nil
    }
}
