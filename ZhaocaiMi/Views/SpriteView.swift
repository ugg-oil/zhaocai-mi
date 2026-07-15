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
                    .frame(width: 72, height: 72)
            } else {
                Image(systemName: "cat.fill")
                    .font(.system(size: 48))
                    .foregroundStyle(.orange)
            }
        }
        .frame(width: 72, height: 72)
        .onAppear { startPlayback() }
        .onDisappear { stopPlayback() }
        .onChange(of: animation) { _ in
            frameIndex = 0
            startPlayback()
        }
        .onChange(of: cat) { _ in
            frameIndex = 0
            startPlayback()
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
        // Prefer app Resources (build_app copies latest), then SPM Bundle.module.
        let bundles = [Bundle.main, resourceBundle]
        for bundle in bundles {
            for sub in subdirs {
                if let url = bundle.url(forResource: name, withExtension: "png", subdirectory: sub) {
                    return NSImage(contentsOf: url)
                }
            }
        }
        return nil
    }

    private func startPlayback() {
        stopPlayback()
        switch animation {
        case .idle:
            scheduleIdleRest()
        case .happy, .sad:
            scheduleHoldFrame()
        }
    }

    private func scheduleHoldFrame() {
        let hold = animation.holdDuration(for: frameIndex)
        let t = Timer(timeInterval: hold, repeats: false) { _ in
            frameIndex = (frameIndex + 1) % animation.frameCount
            scheduleHoldFrame()
        }
        RunLoop.main.add(t, forMode: .common)
        timer = t
    }

    /// Idle mostly holds open eyes; blink briefly, then wait again.
    private func scheduleIdleRest() {
        frameIndex = 0
        let hold = Double.random(in: 3.5...7.0)
        let t = Timer(timeInterval: hold, repeats: false) { _ in
            playIdleBlink()
        }
        RunLoop.main.add(t, forMode: .common)
        timer = t
    }

    private func playIdleBlink() {
        // Mostly half-blink (1); occasionally wink (3). Skip full-close (2).
        frameIndex = Bool.random() && Bool.random() ? 3 : 1
        let t = Timer(timeInterval: 0.2, repeats: false) { _ in
            frameIndex = 0
            scheduleIdleRest()
        }
        RunLoop.main.add(t, forMode: .common)
        timer = t
    }

    private func stopPlayback() {
        timer?.invalidate()
        timer = nil
    }
}
