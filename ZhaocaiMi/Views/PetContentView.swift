import SwiftUI

struct PetContentView: View {
    @EnvironmentObject private var appState: AppState

    var body: some View {
        HStack(alignment: .bottom, spacing: 8) {
            if appState.showStockInfo {
                StockInfoView(
                    name: appState.quote?.name ?? appState.stockName,
                    price: appState.quote?.price,
                    changePercent: appState.quote?.changePercent,
                    isClosed: appState.quote?.isClosed ?? !TradingCalendar.isTradingSession(),
                    error: appState.quoteError
                )
            }

            if appState.showCat {
                SpriteView(cat: appState.selectedCat, animation: appState.currentAnimation)
                    .id(appState.selectedCat)
            }
        }
        .fixedSize()
        // 热区仅覆盖图案本身，不撑满大窗口
        .overlay {
            PetInteractionHandler(canDrag: true)
        }
        .padding(4)
        .background(
            GeometryReader { geo in
                Color.clear
                    .preference(key: ContentSizeKey.self, value: geo.size)
            }
        )
        .onPreferenceChange(ContentSizeKey.self) { size in
            guard size.width > 1, size.height > 1 else { return }
            PetPanelController.shared?.resizeToContent(size)
        }
    }
}
