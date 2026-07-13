import AppKit
import SwiftUI

@MainActor
final class PetPanelController {
    static var shared: PetPanelController?

    private let panel: KeyablePanel
    private let appState: AppState
    private let windowSize = NSSize(width: 280, height: 360)

    init(appState: AppState) {
        self.appState = appState

        panel = KeyablePanel(
            contentRect: NSRect(x: 200, y: 200, width: windowSize.width, height: windowSize.height),
            styleMask: [.borderless],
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
        panel.becomesKeyOnlyIfNeeded = false

        let content = PetContentView().environmentObject(appState)
        panel.contentView = NSHostingView(rootView: content)

        if let origin = SettingsStore.shared.windowOrigin {
            let point = NSPoint(x: origin.x, y: origin.y)
            let target = WindowPositionHelper.isOnScreen(point, size: windowSize)
                ? WindowPositionHelper.clampedOrigin(point, size: windowSize)
                : WindowPositionHelper.defaultOrigin(for: windowSize)
            panel.setFrameOrigin(target)
            appState.saveWindowOrigin(CGPoint(x: target.x, y: target.y))
        } else {
            let target = WindowPositionHelper.defaultOrigin(for: windowSize)
            panel.setFrameOrigin(target)
        }

        updateLevel(alwaysOnTop: appState.alwaysOnTop)
        updateMouseEvents(ignores: !appState.isActive)
        setVisible(appState.isVisible)

        Self.shared = self
    }

    func show() {
        bringToFront()
        if !appState.hasOpenPanel {
            appState.deactivate()
        }
    }

    func resetPosition() {
        let origin = WindowPositionHelper.defaultOrigin(for: windowSize)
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
        panel.level = alwaysOnTop ? .statusBar : .floating
    }

    func updateMouseEvents(ignores: Bool) {
        panel.ignoresMouseEvents = ignores
    }

    func enableInputMode(_ enabled: Bool) {
        if enabled {
            panel.makeKeyAndOrderFront(nil)
            NSApp.activate(ignoringOtherApps: true)
        } else {
            panel.makeFirstResponder(nil)
        }
    }

    func bringToFront() {
        panel.orderFrontRegardless()
    }

    func updateLayout(stockPanel: Bool, catPanel: Bool) {
        _ = stockPanel
        _ = catPanel
    }

    func moveBy(dx: CGFloat, dy: CGFloat) {
        var origin = panel.frame.origin
        origin.x += dx
        origin.y += dy
        origin = WindowPositionHelper.clampedOrigin(origin, size: windowSize)
        panel.setFrameOrigin(origin)
        appState.saveWindowOrigin(origin)
    }

    var screenFrame: NSRect {
        panel.frame
    }
}
