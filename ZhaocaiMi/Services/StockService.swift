import Foundation

enum StockServiceError: Error, LocalizedError {
    case invalidResponse
    case parseFailed
    case network(Error)

    var errorDescription: String? {
        switch self {
        case .invalidResponse: return "行情数据无效"
        case .parseFailed: return "解析行情失败"
        case .network(let e): return e.localizedDescription
        }
    }
}

actor StockService {
    static let shared = StockService()

    private let session: URLSession

    init() {
        let config = URLSessionConfiguration.ephemeral
        config.timeoutIntervalForRequest = 10
        session = URLSession(configuration: config)
    }

    func fetchQuote(symbol: String) async throws -> StockQuote {
        let url = URL(string: "https://hq.sinajs.cn/list=\(symbol)")!
        var request = URLRequest(url: url)
        applyCommonHeaders(to: &request, referer: "https://finance.sina.com.cn")

        let (data, response) = try await session.data(for: request)
        guard let http = response as? HTTPURLResponse, http.statusCode == 200 else {
            throw StockServiceError.invalidResponse
        }

        guard let text = String(data: data, encoding: .gb18030) ?? String(data: data, encoding: .utf8) else {
            throw StockServiceError.parseFailed
        }
        return try parseSinaResponse(text, symbol: symbol)
    }

    func search(keyword: String) async -> [StockSearchResult] {
        let trimmed = keyword.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !trimmed.isEmpty else { return [] }

        if let direct = await searchByDirectCode(trimmed) {
            return [direct]
        }

        if let eastMoney = try? await searchEastMoney(keyword: trimmed), !eastMoney.isEmpty {
            return eastMoney
        }

        if let sina = try? await searchSina(keyword: trimmed), !sina.isEmpty {
            return sina
        }

        return []
    }

    // MARK: - Search providers

    private func searchByDirectCode(_ keyword: String) async -> StockSearchResult? {
        guard keyword.count == 6, keyword.allSatisfy(\.isNumber) else { return nil }
        let market = keyword.hasPrefix("6") ? "SH" : "SZ"
        let prefix = market == "SH" ? "sh" : "sz"
        guard let quote = try? await fetchQuote(symbol: "\(prefix)\(keyword)") else { return nil }
        guard !quote.name.isEmpty else { return nil }
        return StockSearchResult(code: keyword, name: quote.name, market: market)
    }

    private func searchEastMoney(keyword: String) async throws -> [StockSearchResult] {
        let encoded = keyword.addingPercentEncoding(withAllowedCharacters: .urlQueryAllowed) ?? keyword
        let urlString = "https://searchapi.eastmoney.com/api/suggest/get?input=\(encoded)&type=14"
        var request = URLRequest(url: URL(string: urlString)!)
        applyCommonHeaders(to: &request, referer: "https://www.eastmoney.com")

        let (data, response) = try await session.data(for: request)
        guard let http = response as? HTTPURLResponse, http.statusCode == 200 else { return [] }

        guard let json = try JSONSerialization.jsonObject(with: data) as? [String: Any],
              let table = json["QuotationCodeTable"] as? [String: Any],
              let dataList = table["Data"] as? [[String: Any]] else {
            return []
        }

        return dataList.compactMap { item -> StockSearchResult? in
            guard let code = item["Code"] as? String,
                  let name = item["Name"] as? String else { return nil }
            let mktNum = item["MktNum"]
            let market: String
            if code.hasPrefix("6") || mktNum as? String == "1" || mktNum as? Int == 1 {
                market = "SH"
            } else {
                market = "SZ"
            }
            return StockSearchResult(code: code, name: name, market: market)
        }
    }

    private func searchSina(keyword: String) async throws -> [StockSearchResult] {
        let encoded = keyword.addingPercentEncoding(withAllowedCharacters: .urlQueryAllowed) ?? keyword
        let url = URL(string: "https://suggest3.sinajs.cn/suggest/type=11,12,13,14,15&key=\(encoded)")!
        var request = URLRequest(url: url)
        applyCommonHeaders(to: &request, referer: "https://finance.sina.com.cn")

        let (data, response) = try await session.data(for: request)
        guard let http = response as? HTTPURLResponse, http.statusCode == 200 else { return [] }

        guard let text = String(data: data, encoding: .gb18030) ?? String(data: data, encoding: .utf8) else {
            return []
        }
        return parseSinaSuggest(text)
    }

    private func applyCommonHeaders(to request: inout URLRequest, referer: String) {
        request.setValue(referer, forHTTPHeaderField: "Referer")
        request.setValue(
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            forHTTPHeaderField: "User-Agent"
        )
    }

    private func parseSinaSuggest(_ text: String) -> [StockSearchResult] {
        var results: [StockSearchResult] = []
        let lines = text.split(separator: "\n")

        for line in lines {
            guard let start = line.firstIndex(of: "\""),
                  let end = line.lastIndex(of: "\""),
                  start < end else { continue }

            let body = String(line[line.index(after: start)..<end])
            if body.isEmpty { continue }

            for item in body.split(separator: ";") {
                let parts = item.split(separator: ",").map(String.init)
                guard parts.count >= 5 else { continue }

                let code = parts[2]
                let name = parts[4]
                guard code.count == 6, code.allSatisfy(\.isNumber), !name.isEmpty else { continue }

                let market = code.hasPrefix("6") ? "SH" : "SZ"
                let result = StockSearchResult(code: code, name: name, market: market)
                if !results.contains(result) {
                    results.append(result)
                }
            }
        }

        return results
    }

    private func parseSinaResponse(_ text: String, symbol: String) throws -> StockQuote {
        guard let start = text.firstIndex(of: "\""),
              let end = text.lastIndex(of: "\""),
              start < end else { throw StockServiceError.parseFailed }

        let body = String(text[text.index(after: start)..<end])
        let parts = body.split(separator: ",", omittingEmptySubsequences: false).map(String.init)
        guard parts.count >= 4, !parts[0].isEmpty else { throw StockServiceError.parseFailed }

        let name = parts[0]
        let previousClose = Double(parts[2]) ?? 0
        let price = Double(parts[3]) ?? previousClose
        let changePercent: Double
        if previousClose > 0 {
            changePercent = (price - previousClose) / previousClose * 100
        } else {
            changePercent = 0
        }

        let code = symbol.replacingOccurrences(of: "sh", with: "").replacingOccurrences(of: "sz", with: "")
        let isClosed = !TradingCalendar.isTradingSession()

        return StockQuote(
            code: code,
            name: name,
            price: price,
            changePercent: changePercent,
            previousClose: previousClose,
            isClosed: isClosed
        )
    }
}
