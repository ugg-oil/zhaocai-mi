import SwiftUI

/// MenuBarExtra 备用入口（主入口为 MenuBarController）
struct MenuBarView: View {
    @EnvironmentObject private var appState: AppState

    var body: some View {
        Group {
            Button(appState.isVisible ? "隐藏宠物" : "显示宠物") {
                appState.toggleVisibility()
            }

            Button(appState.alwaysOnTop ? "取消始终置顶" : "始终置顶") {
                appState.toggleAlwaysOnTop()
            }

            Divider()

            Button("切换股票…") {
                appState.openStockPanel()
            }

            Button("刷新行情") {
                Task { await appState.refreshQuoteNow() }
            }

            Button("重置宠物位置") {
                PetPanelController.shared?.resetPosition()
            }

            Divider()

            Button("退出") {
                NSApplication.shared.terminate(nil)
            }
            .keyboardShortcut("q")
        }
    }
}
