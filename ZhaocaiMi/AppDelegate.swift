import AppKit

final class AppDelegate: NSObject, NSApplicationDelegate {
    private var panelController: PetPanelController?

    func applicationDidFinishLaunching(_ notification: Notification) {
        NSApp.setActivationPolicy(.accessory)
        AppState.shared.start()
        panelController = PetPanelController(appState: AppState.shared)
        panelController?.show()
    }

    func applicationWillTerminate(_ notification: Notification) {
        AppState.shared.stop()
    }
}
