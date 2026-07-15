import AppKit

@MainActor
final class MenuBarController: NSObject, NSMenuDelegate {
    private var statusItem: NSStatusItem?
    private let appState: AppState

    init(appState: AppState) {
        self.appState = appState
        super.init()
        setup()
    }

    private func setup() {
        statusItem = NSStatusBar.system.statusItem(withLength: NSStatusItem.variableLength)
        guard let button = statusItem?.button else { return }

        if let image = NSImage(systemSymbolName: "cat.fill", accessibilityDescription: "招财咪") {
            image.isTemplate = true
            button.image = image
        } else {
            button.title = "咪"
        }
        button.toolTip = "招财咪"

        let menu = NSMenu()
        menu.delegate = self
        statusItem?.menu = menu
    }

    func menuNeedsUpdate(_ menu: NSMenu) {
        menu.removeAllItems()

        let visibleTitle = appState.isVisible ? "隐藏宠物" : "显示宠物"
        menu.addItem(actionItem(visibleTitle, #selector(toggleVisible)))

        let topTitle = appState.alwaysOnTop ? "取消始终置顶" : "始终置顶"
        let topItem = actionItem(topTitle, #selector(toggleAlwaysOnTop))
        topItem.state = appState.alwaysOnTop ? .on : .off
        menu.addItem(topItem)

        menu.addItem(.separator())

        let catRoot = NSMenuItem(title: "切换猫咪", action: nil, keyEquivalent: "")
        catRoot.submenu = PetNativeMenu.makeCatSubmenu()
        catRoot.isEnabled = appState.showCat
        menu.addItem(catRoot)

        let stockItem = actionItem("切换股票…", #selector(openStock))
        stockItem.isEnabled = appState.showStockInfo
        menu.addItem(stockItem)

        menu.addItem(actionItem("刷新行情", #selector(refreshQuote)))
        menu.addItem(actionItem("重置宠物位置", #selector(resetPosition)))
        menu.addItem(.separator())

        // 未隐藏时不加对号，仅用文案区分
        menu.addItem(actionItem(
            appState.showCat ? "隐藏猫咪" : "显示猫咪",
            #selector(toggleShowCat)
        ))
        menu.addItem(actionItem(
            appState.showStockInfo ? "隐藏股票" : "显示股票",
            #selector(toggleShowStock)
        ))

        menu.addItem(.separator())

        let quit = actionItem("退出招财咪", #selector(quit))
        quit.keyEquivalent = "q"
        menu.addItem(quit)
    }

    private func actionItem(_ title: String, _ action: Selector) -> NSMenuItem {
        let item = NSMenuItem(title: title, action: action, keyEquivalent: "")
        item.target = self
        return item
    }

    @objc private func toggleVisible() {
        appState.toggleVisibility()
    }

    @objc private func toggleAlwaysOnTop() {
        appState.toggleAlwaysOnTop()
    }

    @objc private func toggleShowCat() {
        _ = appState.toggleShowCat()
    }

    @objc private func toggleShowStock() {
        _ = appState.toggleShowStockInfo()
    }

    @objc private func openStock() {
        appState.openStockPanel()
    }

    @objc private func refreshQuote() {
        Task { await appState.refreshQuoteNow() }
    }

    @objc private func resetPosition() {
        PetPanelController.shared?.resetPosition()
    }

    @objc private func quit() {
        NSApplication.shared.terminate(nil)
    }
}
