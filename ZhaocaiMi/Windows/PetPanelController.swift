import AppKit
import SwiftUI

@MainActor
final class PetPanelController {
    static var shared: PetPanelController?

    private let panel: KeyablePanel
    private let appState: AppState
    private var contentSize = NSSize(width: 200, height: 100)
    private var isDragging = false
    private let dragLevel = NSWindow.Level(rawValue: Int(CGWindowLevelForKey(.popUpMenuWindow)))

    init(appState: AppState) {
        self.appState = appState

        panel = KeyablePanel(
            contentRect: NSRect(x: 200, y: 200, width: contentSize.width, height: contentSize.height),
            styleMask: [.borderless, .nonactivatingPanel],
            backing: .buffered,
            defer: false
        )
        panel.isOpaque = false
        panel.backgroundColor = .clear
        panel.hasShadow = false
        panel.level = .floating
        panel.collectionBehavior = [.canJoinAllSpaces, .fullScreenAuxiliary, .stationary]
        panel.isMovableByWindowBackground = false
        panel.hidesOnDeactivate = false
        panel.becomesKeyOnlyIfNeeded = true

        let content = PetContentView().environmentObject(appState)
        panel.contentView = ContentHitHostingView(rootView: content)

        if let origin = SettingsStore.shared.windowOrigin {
            let point = NSPoint(x: origin.x, y: origin.y)
            let target = WindowPositionHelper.isOnScreen(point, size: contentSize)
                ? WindowPositionHelper.clampedOrigin(point, size: contentSize)
                : WindowPositionHelper.defaultOrigin(for: contentSize)
            panel.setFrameOrigin(target)
            appState.saveWindowOrigin(CGPoint(x: target.x, y: target.y))
        } else {
            let target = WindowPositionHelper.defaultOrigin(for: contentSize)
            panel.setFrameOrigin(target)
        }

        updateLevel(alwaysOnTop: appState.alwaysOnTop)
        updateMouseEvents(ignores: false)
        setVisible(appState.isVisible)

        Self.shared = self
    }

    func show() {
        bringToFront()
        updateMouseEvents(ignores: false)
    }

    /// 窗口贴合内容尺寸，减少透明空白热区
    func resizeToContent(_ size: CGSize) {
        let newSize = NSSize(
            width: max(40, ceil(size.width)),
            height: max(40, ceil(size.height))
        )
        guard abs(newSize.width - contentSize.width) > 0.5
            || abs(newSize.height - contentSize.height) > 0.5 else { return }

        let oldFrame = panel.frame
        // 保持底边对齐，避免收起股票/猫咪时整体跳动
        var newFrame = oldFrame
        newFrame.size = newSize
        newFrame.origin.y = oldFrame.origin.y + (oldFrame.height - newSize.height)
        newFrame.origin = WindowPositionHelper.clampedOrigin(newFrame.origin, size: newSize)

        contentSize = newSize
        panel.setFrame(newFrame, display: true)
        appState.saveWindowOrigin(newFrame.origin)
    }

    func resetPosition() {
        let origin = WindowPositionHelper.defaultOrigin(for: contentSize)
        panel.setFrameOrigin(origin)
        appState.saveWindowOrigin(CGPoint(x: origin.x, y: origin.y))
        bringToFront()
    }

    func setVisible(_ visible: Bool) {
        if visible {
            panel.orderFrontRegardless()
        } else {
            panel.orderOut(nil)
        }
    }

    func updateLevel(alwaysOnTop: Bool) {
        guard !isDragging else { return }
        panel.level = alwaysOnTop ? .statusBar : .floating
    }

    func beginDragging() {
        guard !isDragging else { return }
        isDragging = true
        panel.level = dragLevel
        panel.orderFrontRegardless()
    }

    func endDragging() {
        isDragging = false
        updateLevel(alwaysOnTop: appState.alwaysOnTop)
        panel.orderFrontRegardless()
    }

    func updateMouseEvents(ignores: Bool) {
        panel.ignoresMouseEvents = ignores
    }

    func enableInputMode(_ enabled: Bool) {
        _ = enabled
    }

    func bringToFront() {
        panel.orderFrontRegardless()
    }

    func updateLayout(stockPanel: Bool, catPanel: Bool) {
        _ = stockPanel
        _ = catPanel
    }

    func moveBy(dx: CGFloat, dy: CGFloat) {
        setOrigin(NSPoint(x: panel.frame.origin.x + dx, y: panel.frame.origin.y + dy))
    }

    func setOrigin(_ origin: NSPoint) {
        let clamped = WindowPositionHelper.clampedOrigin(origin, size: contentSize)
        panel.setFrameOrigin(clamped)
        appState.saveWindowOrigin(clamped)
    }

    var screenFrame: NSRect {
        panel.frame
    }
}
