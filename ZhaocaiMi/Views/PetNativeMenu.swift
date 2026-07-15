import AppKit

/// 原生 macOS 右键菜单（含二级子菜单）
@MainActor
enum PetNativeMenu {
    static func show(in view: NSView, with event: NSEvent) {
        let menu = NSMenu(title: "招财咪")
        menu.autoenablesItems = true
        let state = AppState.shared

        let catRoot = NSMenuItem(title: "切换猫咪", action: nil, keyEquivalent: "")
        catRoot.submenu = makeCatSubmenu()
        catRoot.isEnabled = state.showCat
        menu.addItem(catRoot)

        let stockItem = item("切换股票…", #selector(Actions.openStock))
        stockItem.isEnabled = state.showStockInfo
        menu.addItem(stockItem)

        menu.addItem(.separator())
        menu.addItem(item("刷新行情", #selector(Actions.refreshQuote)))
        menu.addItem(item("重置位置", #selector(Actions.resetPosition)))
        menu.addItem(.separator())

        // 未隐藏时不加对号，仅用文案区分
        menu.addItem(item(
            state.showCat ? "隐藏猫咪" : "显示猫咪",
            #selector(Actions.toggleShowCat)
        ))
        menu.addItem(item(
            state.showStockInfo ? "隐藏股票" : "显示股票",
            #selector(Actions.toggleShowStock)
        ))

        menu.addItem(.separator())
        menu.addItem(item("退出", #selector(Actions.quit)))

        for menuItem in menu.items where menuItem.action != nil {
            menuItem.target = Actions.shared
        }

        NSMenu.popUpContextMenu(menu, with: event, for: view)
    }

    static func makeCatSubmenu() -> NSMenu {
        let submenu = NSMenu(title: "切换猫咪")
        let current = AppState.shared.selectedCat
        for cat in CatKind.allCases {
            let item = NSMenuItem(
                title: cat.displayName,
                action: #selector(Actions.selectCat(_:)),
                keyEquivalent: ""
            )
            item.target = Actions.shared
            item.representedObject = cat.rawValue
            item.state = cat == current ? .on : .off
            submenu.addItem(item)
        }
        return submenu
    }

    private static func item(_ title: String, _ action: Selector) -> NSMenuItem {
        NSMenuItem(title: title, action: action, keyEquivalent: "")
    }

    final class Actions: NSObject {
        static let shared = Actions()

        @objc func toggleShowCat() {
            Task { @MainActor in
                _ = AppState.shared.toggleShowCat()
            }
        }

        @objc func toggleShowStock() {
            Task { @MainActor in
                _ = AppState.shared.toggleShowStockInfo()
            }
        }

        @objc func selectCat(_ sender: NSMenuItem) {
            guard let raw = sender.representedObject as? String,
                  let cat = CatKind(rawValue: raw) else { return }
            Task { @MainActor in
                AppState.shared.selectCat(cat)
            }
        }

        @objc func openStock() {
            Task { @MainActor in
                AppState.shared.openStockPanel()
            }
        }

        @objc func refreshQuote() {
            Task { @MainActor in
                await AppState.shared.refreshQuoteNow()
            }
        }

        @objc func resetPosition() {
            Task { @MainActor in
                PetPanelController.shared?.resetPosition()
            }
        }

        @objc func quit() {
            Task { @MainActor in
                NSApplication.shared.terminate(nil)
            }
        }
    }
}
