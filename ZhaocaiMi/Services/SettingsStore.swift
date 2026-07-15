import Foundation

final class SettingsStore {
    static let shared = SettingsStore()

    private let defaults = UserDefaults.standard

    private enum Keys {
        static let cat = "selectedCat"
        static let stockCode = "stockCode"
        static let stockName = "stockName"
        static let stockMarket = "stockMarket"
        static let windowX = "windowX"
        static let windowY = "windowY"
        static let alwaysOnTop = "alwaysOnTop"
        static let isVisible = "isVisible"
        static let showCat = "showCat"
        static let showStockInfo = "showStockInfo"
    }

    var selectedCat: CatKind {
        get {
            CatKind(rawValue: defaults.string(forKey: Keys.cat) ?? "") ?? .mimi
        }
        set { defaults.set(newValue.rawValue, forKey: Keys.cat) }
    }

    var stockCode: String {
        get { defaults.string(forKey: Keys.stockCode) ?? "600703" }
        set { defaults.set(newValue, forKey: Keys.stockCode) }
    }

    var stockName: String {
        get { defaults.string(forKey: Keys.stockName) ?? "三安光电" }
        set { defaults.set(newValue, forKey: Keys.stockName) }
    }

    var stockMarket: String {
        get { defaults.string(forKey: Keys.stockMarket) ?? "SH" }
        set { defaults.set(newValue, forKey: Keys.stockMarket) }
    }

    var alwaysOnTop: Bool {
        get { defaults.object(forKey: Keys.alwaysOnTop) as? Bool ?? false }
        set { defaults.set(newValue, forKey: Keys.alwaysOnTop) }
    }

    var isVisible: Bool {
        get { defaults.object(forKey: Keys.isVisible) as? Bool ?? true }
        set { defaults.set(newValue, forKey: Keys.isVisible) }
    }

    var showCat: Bool {
        get { defaults.object(forKey: Keys.showCat) as? Bool ?? true }
        set { defaults.set(newValue, forKey: Keys.showCat) }
    }

    var showStockInfo: Bool {
        get { defaults.object(forKey: Keys.showStockInfo) as? Bool ?? true }
        set { defaults.set(newValue, forKey: Keys.showStockInfo) }
    }

    var windowOrigin: CGPoint? {
        get {
            guard defaults.object(forKey: Keys.windowX) != nil else { return nil }
            return CGPoint(
                x: defaults.double(forKey: Keys.windowX),
                y: defaults.double(forKey: Keys.windowY)
            )
        }
        set {
            guard let p = newValue else { return }
            defaults.set(p.x, forKey: Keys.windowX)
            defaults.set(p.y, forKey: Keys.windowY)
        }
    }

    var sinaSymbol: String {
        let prefix = stockMarket.uppercased() == "SH" ? "sh" : "sz"
        return "\(prefix)\(stockCode)"
    }
}
