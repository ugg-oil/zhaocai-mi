import AppKit

/// 允许接收键盘输入的悬浮面板
final class KeyablePanel: NSPanel {
    override var canBecomeKey: Bool { true }
    override var canBecomeMain: Bool { true }
}
