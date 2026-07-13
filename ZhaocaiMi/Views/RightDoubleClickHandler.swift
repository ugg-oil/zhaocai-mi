import AppKit
import SwiftUI

struct RightDoubleClickHandler: NSViewRepresentable {
    let onDoubleRightClick: () -> Void

    func makeNSView(context: Context) -> NSView {
        let view = RightClickView()
        view.onDoubleRightClick = onDoubleRightClick
        return view
    }

    func updateNSView(_ nsView: NSView, context: Context) {
        (nsView as? RightClickView)?.onDoubleRightClick = onDoubleRightClick
    }

    final class RightClickView: NSView {
        var onDoubleRightClick: (() -> Void)?
        private var lastRightClick = Date.distantPast

        override func rightMouseDown(with event: NSEvent) {
            let now = Date()
            if now.timeIntervalSince(lastRightClick) < 0.45 {
                onDoubleRightClick?()
                lastRightClick = .distantPast
            } else {
                lastRightClick = now
            }
        }
    }
}
