import SwiftUI

struct PetContextMenu: View {
    @EnvironmentObject private var appState: AppState

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            menuButton("切换猫咪") {
                appState.showContextMenu = false
                appState.openCatPanel()
            }
            menuButton("切换股票") {
                appState.showContextMenu = false
                appState.openStockPanel()
            }
            Divider()
            menuButton("刷新行情") {
                appState.showContextMenu = false
                Task { await appState.refreshQuoteNow() }
                appState.userInteracted()
            }
        }
        .padding(8)
        .frame(width: 140)
        .background(
            RoundedRectangle(cornerRadius: 8)
                .fill(Color(nsColor: .windowBackgroundColor))
                .shadow(color: .black.opacity(0.15), radius: 6, y: 2)
        )
        .overlay(
            RoundedRectangle(cornerRadius: 8)
                .stroke(Color(nsColor: .separatorColor), lineWidth: 1)
        )
    }

    private func menuButton(_ title: String, action: @escaping () -> Void) -> some View {
        Button(action: action) {
            Text(title)
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(.vertical, 4)
                .padding(.horizontal, 4)
        }
        .buttonStyle(.plain)
    }
}
