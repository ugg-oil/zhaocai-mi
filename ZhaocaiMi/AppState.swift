import AppKit
import Combine
import SwiftUI

@MainActor
final class AppState: ObservableObject {
    static let shared = AppState()

    @Published var selectedCat: CatKind
    @Published var stockCode: String
    @Published var stockName: String
    @Published var stockMarket: String
    @Published var quote: StockQuote?
    @Published var quoteError: String?
    @Published var isVisible: Bool
    @Published var alwaysOnTop: Bool
    @Published var showCat: Bool
    @Published var showStockInfo: Bool
    @Published var currentAnimation: PetAnimation = .idle

    private let settings = SettingsStore.shared
    private var refreshTask: Task<Void, Never>?

    private init() {
        selectedCat = settings.selectedCat
        stockCode = settings.stockCode
        stockName = settings.stockName
        stockMarket = settings.stockMarket
        isVisible = settings.isVisible
        alwaysOnTop = settings.alwaysOnTop
        showCat = settings.showCat
        showStockInfo = settings.showStockInfo
    }

    var sinaSymbol: String {
        let prefix = stockMarket.uppercased() == "SH" ? "sh" : "sz"
        return "\(prefix)\(stockCode)"
    }

    func start() {
        startRefreshLoop()
        Task { await refreshQuote() }
    }

    func stop() {
        refreshTask?.cancel()
        NativeStockSearchController.shared.close()
    }

    func openStockPanel() {
        isVisible = true
        settings.isVisible = true
        PetPanelController.shared?.setVisible(true)
        NativeStockSearchController.shared.show()
    }

    func closePanels() {
        NativeStockSearchController.shared.close()
    }

    func toggleVisibility() {
        isVisible.toggle()
        settings.isVisible = isVisible
        PetPanelController.shared?.setVisible(isVisible)
    }

    func toggleAlwaysOnTop() {
        alwaysOnTop.toggle()
        settings.alwaysOnTop = alwaysOnTop
        PetPanelController.shared?.updateLevel(alwaysOnTop: alwaysOnTop)
    }

    /// 隐藏猫咪；若股票也已隐藏则不允许（至少显示一项）
    @discardableResult
    func toggleShowCat() -> Bool {
        if showCat && !showStockInfo { return false }
        showCat.toggle()
        settings.showCat = showCat
        return true
    }

    /// 隐藏股票面板；若猫咪也已隐藏则不允许（至少显示一项）
    @discardableResult
    func toggleShowStockInfo() -> Bool {
        if showStockInfo && !showCat { return false }
        showStockInfo.toggle()
        settings.showStockInfo = showStockInfo
        return true
    }

    func selectCat(_ cat: CatKind) {
        selectedCat = cat
        settings.selectedCat = cat
        // Keep the same 涨红开心 / 跌绿伤心 mood for the newly selected cat.
        if let quote {
            handleQuoteReaction(quote)
        } else {
            currentAnimation = .idle
        }
    }

    func selectStock(_ result: StockSearchResult) {
        stockCode = result.code
        stockName = result.name
        stockMarket = result.market
        settings.stockCode = result.code
        settings.stockName = result.name
        settings.stockMarket = result.market
        closePanels()
        currentAnimation = .idle
        Task { await refreshQuote() }
    }

    func saveWindowOrigin(_ point: CGPoint) {
        settings.windowOrigin = point
    }

    func refreshQuoteNow() async {
        await refreshQuote()
    }

    private func startRefreshLoop() {
        refreshTask?.cancel()
        refreshTask = Task {
            while !Task.isCancelled {
                let interval = TradingCalendar.refreshInterval()
                await refreshQuote()
                try? await Task.sleep(nanoseconds: UInt64(interval * 1_000_000_000))
            }
        }
    }

    private func refreshQuote() async {
        do {
            let q = try await StockService.shared.fetchQuote(symbol: sinaSymbol)
            quote = q
            quoteError = nil
            if q.isClosed {
                stockName = q.name
            }
            handleQuoteReaction(q)
        } catch {
            quoteError = error.localizedDescription
        }
    }

    private func handleQuoteReaction(_ quote: StockQuote) {
        // 始终跟随当前涨跌色：涨红 → 开心，跌绿 → 伤心（不只在数值变动时闪一下）
        let target: PetAnimation
        switch quote.changeDirection {
        case .up: target = .happy
        case .down: target = .sad
        case .flat: target = .idle
        }
        if currentAnimation != target {
            currentAnimation = target
        }
    }
}
