import Foundation

enum TradingCalendar {
    private static let calendar: Calendar = {
        var cal = Calendar(identifier: .gregorian)
        cal.timeZone = TimeZone(identifier: "Asia/Shanghai")!
        return cal
    }()

    /// 2026 A-share holidays (extend yearly)
    private static let holidays: Set<String> = [
        "2026-01-01", "2026-01-02",
        "2026-01-28", "2026-01-29", "2026-01-30", "2026-01-31",
        "2026-02-01", "2026-02-02", "2026-02-03", "2026-02-04",
        "2026-04-04", "2026-04-05", "2026-04-06",
        "2026-05-01", "2026-05-02", "2026-05-03", "2026-05-04", "2026-05-05",
        "2026-06-19", "2026-06-20", "2026-06-21",
        "2026-09-25", "2026-09-26", "2026-09-27",
        "2026-10-01", "2026-10-02", "2026-10-03", "2026-10-04",
        "2026-10-05", "2026-10-06", "2026-10-07",
    ]

    static func isTradingDay(_ date: Date = Date()) -> Bool {
        let weekday = calendar.component(.weekday, from: date)
        if weekday == 1 || weekday == 7 { return false }
        let key = dateKey(date)
        return !holidays.contains(key)
    }

    static func isTradingSession(_ date: Date = Date()) -> Bool {
        guard isTradingDay(date) else { return false }
        let hour = calendar.component(.hour, from: date)
        let minute = calendar.component(.minute, from: date)
        let total = hour * 60 + minute
        let morning = (9 * 60 + 30)...(11 * 60 + 30)
        let afternoon = (13 * 60)...(15 * 60)
        return morning.contains(total) || afternoon.contains(total)
    }

    static func refreshInterval(for date: Date = Date()) -> TimeInterval {
        isTradingSession(date) ? 3 : 3600
    }

    private static func dateKey(_ date: Date) -> String {
        let c = calendar.dateComponents([.year, .month, .day], from: date)
        return String(format: "%04d-%02d-%02d", c.year!, c.month!, c.day!)
    }
}
