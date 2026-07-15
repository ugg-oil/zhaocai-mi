import AppKit

final class AppDelegate: NSObject, NSApplicationDelegate {
    private var panelController: PetPanelController?
    private var menuBarController: MenuBarController?
    private var quitMonitor: Any?

    func applicationDidFinishLaunching(_ notification: Notification) {
        AppState.shared.start()
        panelController = PetPanelController(appState: AppState.shared)
        menuBarController = MenuBarController(appState: AppState.shared)
        panelController?.show()
        installQuitShortcut()
    }

    private func installQuitShortcut() {
        quitMonitor = NSEvent.addLocalMonitorForEvents(matching: .keyDown) { event in
            if event.modifierFlags.contains(.command), event.charactersIgnoringModifiers?.lowercased() == "q" {
                NSApplication.shared.terminate(nil)
                return nil
            }
            return event
        }
    }

    func applicationWillTerminate(_ notification: Notification) {
        if let quitMonitor { NSEvent.removeMonitor(quitMonitor) }
        AppState.shared.stop()
    }
}
