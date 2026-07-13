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
    @Published var isActive = false
    @Published var isVisible: Bool
    @Published var alwaysOnTop: Bool
    @Published var currentAnimation: PetAnimation = .idle
    @Published var showStockPanel = false
    @Published var showCatPanel = false
    @Published var showContextMenu = false
    @Published var stockPanelToken = UUID()
    @Published var catPanelToken = UUID()

    private let settings = SettingsStore.shared
    private var refreshTask: Task<Void, Never>?
    private var inactivityTask: Task<Void, Never>?
    private var lastReactionAt: Date = .distantPast
    private var lastChangePercent: Double?
    private var globalMonitor: Any?
    private var localMonitor: Any?
    private var suppressOutsideClickUntil: Date = .distantPast

    var hasOpenPanel: Bool {
        showStockPanel || showCatPanel || showContextMenu
    }

    private init() {
        selectedCat = settings.selectedCat
        stockCode = settings.stockCode
        stockName = settings.stockName
        stockMarket = settings.stockMarket
        isVisible = settings.isVisible
        alwaysOnTop = settings.alwaysOnTop
    }

    var sinaSymbol: String {
        let prefix = stockMarket.uppercased() == "SH" ? "sh" : "sz"
        return "\(prefix)\(stockCode)"
    }

    var inactiveOpacity: Double { isActive ? 1.0 : 0.55 }

    func start() {
        installClickMonitors()
        startRefreshLoop()
        Task { await refreshQuote() }
    }

    func stop() {
        refreshTask?.cancel()
        inactivityTask?.cancel()
        removeClickMonitors()
    }

    func activate() {
        isActive = true
        resetInactivityTimer()
        PetPanelController.shared?.updateMouseEvents(ignores: false)
    }

    func deactivate() {
        isActive = false
        closePanels()
        inactivityTask?.cancel()
        PetPanelController.shared?.updateMouseEvents(ignores: true)
        PetPanelController.shared?.enableInputMode(false)
        PetPanelController.shared?.bringToFront()
    }

    func openStockPanel() {
        suppressOutsideClickUntil = Date().addingTimeInterval(0.8)
        isVisible = true
        settings.isVisible = true
        showContextMenu = false
        showCatPanel = false
        stockPanelToken = UUID()
        showStockPanel = true
        isActive = true
        inactivityTask?.cancel()
        PetPanelController.shared?.updateMouseEvents(ignores: false)
        PetPanelController.shared?.setVisible(true)
        PetPanelController.shared?.enableInputMode(true)
        PetPanelController.shared?.bringToFront()
    }

    func openCatPanel() {
        suppressOutsideClickUntil = Date().addingTimeInterval(0.8)
        showContextMenu = false
        showStockPanel = false
        catPanelToken = UUID()
        showCatPanel = true
        isActive = true
        inactivityTask?.cancel()
        PetPanelController.shared?.updateMouseEvents(ignores: false)
        PetPanelController.shared?.setVisible(true)
        PetPanelController.shared?.enableInputMode(false)
        PetPanelController.shared?.bringToFront()
    }

    func closePanels() {
        showStockPanel = false
        showCatPanel = false
        showContextMenu = false
        PetPanelController.shared?.enableInputMode(false)
    }

    func userInteracted() {
        if isActive { resetInactivityTimer() }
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

    func selectCat(_ cat: CatKind) {
        selectedCat = cat
        settings.selectedCat = cat
        closePanels()
        currentAnimation = .idle
        userInteracted()
    }

    func selectStock(_ result: StockSearchResult) {
        stockCode = result.code
        stockName = result.name
        stockMarket = result.market
        settings.stockCode = result.code
        settings.stockName = result.name
        settings.stockMarket = result.market
        closePanels()
        isActive = true
        inactivityTask?.cancel()
        PetPanelController.shared?.updateMouseEvents(ignores: false)
        lastChangePercent = nil
        currentAnimation = .idle
        resetInactivityTimer()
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

    private func resetInactivityTimer() {
        inactivityTask?.cancel()
        guard !showStockPanel else { return }
        inactivityTask = Task {
            try? await Task.sleep(nanoseconds: 10_000_000_000)
            if !Task.isCancelled { deactivate() }
        }
    }

    private func installClickMonitors() {
        globalMonitor = NSEvent.addGlobalMonitorForEvents(matching: [.leftMouseDown, .rightMouseDown]) { [weak self] _ in
            Task { @MainActor in
                guard let self, self.isActive else { return }
                guard Date() > self.suppressOutsideClickUntil else { return }
                let point = NSEvent.mouseLocation
                if let frame = PetPanelController.shared?.screenFrame, !frame.contains(point) {
                    self.deactivate()
                }
            }
        }
        localMonitor = NSEvent.addLocalMonitorForEvents(matching: [.leftMouseDown, .rightMouseDown]) { [weak self] event in
            Task { @MainActor in
                self?.userInteracted()
            }
            return event
        }
    }

    private func removeClickMonitors() {
        if let g = globalMonitor { NSEvent.removeMonitor(g) }
        if let l = localMonitor { NSEvent.removeMonitor(l) }
        globalMonitor = nil
        localMonitor = nil
    }
}
