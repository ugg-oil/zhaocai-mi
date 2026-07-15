import AppKit
import SwiftUI

/// 透明区域点击穿透：只有真实子视图（图案热区）才接收鼠标
final class ContentHitHostingView<Content: View>: NSHostingView<Content> {
    override func hitTest(_ point: NSPoint) -> NSView? {
        guard let hit = super.hitTest(point) else { return nil }
        // 点在空白透明区域时，hit 往往是 hosting view 自己 → 放行穿透
        if hit === self { return nil }
        return hit
    }
}

struct ContentSizeKey: PreferenceKey {
    static var defaultValue: CGSize = .zero
    static func reduce(value: inout CGSize, nextValue: () -> CGSize) {
        let next = nextValue()
        if next.width > 0, next.height > 0 {
            value = next
        }
    }
}
