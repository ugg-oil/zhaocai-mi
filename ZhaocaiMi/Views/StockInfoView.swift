import SwiftUI

struct StockInfoView: View {
    let name: String
    let price: Double?
    let changePercent: Double?
    let isClosed: Bool
    let error: String?

    var body: some View {
        VStack(alignment: .leading, spacing: 2) {
            Text(name)
                .font(.system(size: 13, weight: .semibold, design: .monospaced))
                .foregroundStyle(.primary)

            if let error {
                Text(error)
                    .font(.system(size: 10, design: .monospaced))
                    .foregroundStyle(.orange)
            } else if let price, let changePercent {
                HStack(spacing: 6) {
                    Text(String(format: "%.2f", price))
                        .font(.system(size: 14, weight: .bold, design: .monospaced))
                    Text(String(format: "%+.2f%%", changePercent))
                        .font(.system(size: 12, weight: .medium, design: .monospaced))
                }
                .foregroundStyle(color(for: changePercent))

                if isClosed {
                    Text("已收盘")
                        .font(.system(size: 9, design: .monospaced))
                        .foregroundStyle(.secondary)
                }
            } else {
                Text("加载中…")
                    .font(.system(size: 11, design: .monospaced))
                    .foregroundStyle(.secondary)
            }
        }
        .padding(.horizontal, 8)
        .padding(.vertical, 6)
        .background(
            RoundedRectangle(cornerRadius: 8)
                .fill(.ultraThinMaterial.opacity(0.85))
        )
    }

    private func color(for change: Double) -> Color {
        if change > 0 { return Color(red: 0.92, green: 0.26, blue: 0.26) }
        if change < 0 { return Color(red: 0.18, green: 0.72, blue: 0.45) }
        return .secondary
    }
}
