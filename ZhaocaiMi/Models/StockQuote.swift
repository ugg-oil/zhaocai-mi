import Foundation

struct StockQuote: Equatable {
    let code: String
    let name: String
    let price: Double
    let changePercent: Double
    let previousClose: Double
    let isClosed: Bool

    var changeDirection: ChangeDirection {
        if changePercent > 0 { return .up }
        if changePercent < 0 { return .down }
        return .flat
    }
}

enum ChangeDirection: Equatable {
    case up, down, flat
}

struct StockSearchResult: Identifiable, Equatable {
    let code: String
    let name: String
    let market: String

    var id: String { "\(market)\(code)" }

    var sinaSymbol: String {
        let prefix = market.uppercased() == "SH" ? "sh" : "sz"
        return "\(prefix)\(code)"
    }
}
