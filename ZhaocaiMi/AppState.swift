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
    private var lastReactionAt: Date = .distantPast
    private var lastChangePercent: Double?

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
        currentAnimation = .idle
    }

    func selectStock(_ result: StockSearchResult) {
        stockCode = result.code
        stockName = result.name
        stockMarket = result.market
        settings.stockCode = result.code
        settings.stockName = result.name
        settings.stockMarket = result.market
        closePanels()
        lastChangePercent = nil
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
        let now = Date()
        guard now.timeIntervalSince(lastReactionAt) >= 10 else { return }

        if let prev = lastChangePercent {
            let directionChanged = (prev > 0 && quote.changePercent <= 0)
                || (prev < 0 && quote.changePercent >= 0)
            let valueChanged = abs(prev - quote.changePercent) > 0.001
            if directionChanged || valueChanged {
                triggerReaction(for: quote.changeDirection)
            }
        }
        lastChangePercent = quote.changePercent
    }

    private func triggerReaction(for direction: ChangeDirection) {
        switch direction {
        case .up:
            currentAnimation = .happy
        case .down:
            currentAnimation = .sad
        case .flat:
            return
        }
        lastReactionAt = Date()
        Task {
            try? await Task.sleep(nanoseconds: 1_200_000_000)
            if Date().timeIntervalSince(lastReactionAt) >= 1.1 {
                currentAnimation = .idle
            }
        }
    }
}
