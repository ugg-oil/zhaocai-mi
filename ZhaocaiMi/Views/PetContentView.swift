import SwiftUI

struct PetContentView: View {
    @EnvironmentObject private var appState: AppState
    @State private var dragOffset: CGSize = .zero

    var body: some View {
        ZStack(alignment: .topLeading) {
            // 宠物层：固定贴底部
            VStack(alignment: .leading, spacing: 8) {
                Spacer(minLength: 0)

                if appState.showContextMenu {
                    PetContextMenu()
                }

                HStack(alignment: .bottom, spacing: 8) {
                    StockInfoView(
                        name: appState.quote?.name ?? appState.stockName,
                        price: appState.quote?.price,
                        changePercent: appState.quote?.changePercent,
                        isClosed: appState.quote?.isClosed ?? !TradingCalendar.isTradingSession(),
                        error: appState.quoteError
                    )

                    SpriteView(cat: appState.selectedCat, animation: appState.currentAnimation)
                        .id(appState.selectedCat)
                }
                .opacity(appState.inactiveOpacity)
                .saturation(appState.isActive ? 1.0 : 0.75)
                .offset(dragOffset)
                .allowsHitTesting(!appState.showStockPanel && !appState.showCatPanel)
                .gesture(dragGesture)
                .onTapGesture { appState.activate() }
                .background(RightDoubleClickHandler {
                    guard appState.isActive else {
                        appState.activate()
                        return
                    }
                    appState.showContextMenu.toggle()
                    appState.userInteracted()
                })
            }

            // 面板层：置顶，不阻挡下方空白区域
            if appState.showStockPanel {
                StockSearchPanel()
                    .id(appState.stockPanelToken)
            }

            if appState.showCatPanel {
                CatPickerPanel()
                    .id(appState.catPanelToken)
            }
        }
        .padding(10)
        .frame(width: 260, height: 340, alignment: .topLeading)
        .background(Color.clear)
    }

    private var dragGesture: some Gesture {
        DragGesture(minimumDistance: 4)
            .onChanged { value in
                guard appState.isActive, !appState.showStockPanel, !appState.showCatPanel else { return }
                dragOffset = value.translation
                appState.userInteracted()
            }
            .onEnded { value in
                guard appState.isActive, !appState.showStockPanel, !appState.showCatPanel else { return }
                dragOffset = .zero
                PetPanelController.shared?.moveBy(dx: value.translation.width, dy: -value.translation.height)
                appState.userInteracted()
            }
    }
}
