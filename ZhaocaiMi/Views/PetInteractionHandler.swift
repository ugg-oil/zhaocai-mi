import AppKit
import SwiftUI

/// 覆盖在宠物区域上：左键拖拽（屏幕绝对坐标）、右键/双击唤起原生菜单
struct PetInteractionHandler: NSViewRepresentable {
    var canDrag: Bool

    func makeNSView(context: Context) -> InteractionView {
        let view = InteractionView()
        view.canDrag = canDrag
        return view
    }

    func updateNSView(_ view: InteractionView, context: Context) {
        view.canDrag = canDrag
    }

    final class InteractionView: NSView {
        var canDrag = true

        private var isDragging = false
        private var dragStartMouse = NSPoint.zero
        private var dragStartOrigin = NSPoint.zero

        override var isFlipped: Bool { false }

        override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }

        override func hitTest(_ point: NSPoint) -> NSView? {
            // 仅本视图自身边界内响应（overlay 已贴合图案）
            guard bounds.contains(point), !isHidden, alphaValue > 0.01 else { return nil }
            return self
        }

        override var intrinsicContentSize: NSSize {
            // 让 SwiftUI overlay 按内容尺寸布局，而不是无限撑开
            NSSize(width: NSView.noIntrinsicMetric, height: NSView.noIntrinsicMetric)
        }

        override func rightMouseDown(with event: NSEvent) {
            showNativeMenu(with: event)
        }

        override func mouseDown(with event: NSEvent) {
            if event.clickCount >= 2 {
                showNativeMenu(with: event)
                return
            }

            guard canDrag, let window else { return }

            isDragging = false
            dragStartMouse = NSEvent.mouseLocation
            dragStartOrigin = window.frame.origin

            while true {
                guard let tracked = window.nextEvent(
                    matching: [.leftMouseDragged, .leftMouseUp],
                    until: .distantFuture,
                    inMode: .eventTracking,
                    dequeue: true
                ) else { break }

                if tracked.type == .leftMouseUp {
                    if isDragging {
                        MainActor.assumeIsolated {
                            PetPanelController.shared?.endDragging()
                        }
                    }
                    break
                }

                let mouse = NSEvent.mouseLocation
                let dx = mouse.x - dragStartMouse.x
                let dy = mouse.y - dragStartMouse.y

                if !isDragging {
                    if hypot(dx, dy) < 4 { continue }
                    isDragging = true
                    MainActor.assumeIsolated {
                        PetPanelController.shared?.beginDragging()
                    }
                }

                let target = NSPoint(
                    x: dragStartOrigin.x + dx,
                    y: dragStartOrigin.y + dy
                )
                MainActor.assumeIsolated {
                    PetPanelController.shared?.setOrigin(target)
                }
            }
        }

        private func showNativeMenu(with event: NSEvent) {
            MainActor.assumeIsolated {
                PetNativeMenu.show(in: self, with: event)
            }
        }
    }
}
