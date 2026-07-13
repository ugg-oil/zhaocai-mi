import SwiftUI

struct StockSearchPanel: View {
    @EnvironmentObject private var appState: AppState
    @State private var keyword = ""
    @State private var results: [StockSearchResult] = []
    @State private var isSearching = false
    @State private var searchError: String?

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack {
                Text("切换股票")
                    .font(.system(size: 14, weight: .semibold))
                    .foregroundStyle(Color(nsColor: .labelColor))
                Spacer()
                Button("关闭") {
                    appState.closePanels()
                }
                .buttonStyle(.plain)
                .foregroundStyle(.secondary)
            }

            NativeSearchField(
                text: $keyword,
                placeholder: "输入代码或名称",
                focusTrigger: appState.stockPanelToken,
                onSubmit: { search() },
                onTextChange: { new in
                    if new.count >= 2 { search() }
                }
            )
            .frame(height: 24)

            Text("当前：\(appState.stockName)（\(appState.stockCode)）")
                .font(.caption)
                .foregroundStyle(.secondary)

            if isSearching {
                ProgressView("搜索中…")
                    .controlSize(.small)
            } else if let searchError {
                Text(searchError)
                    .font(.caption)
                    .foregroundStyle(.orange)
            } else if results.isEmpty && !keyword.isEmpty {
                Text("未找到相关股票")
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }

            ScrollView {
                LazyVStack(alignment: .leading, spacing: 2) {
                    ForEach(results) { item in
                        Button {
                            appState.selectStock(item)
                        } label: {
                            HStack {
                                Text(item.name)
                                    .foregroundStyle(Color(nsColor: .labelColor))
                                Spacer()
                                Text(item.code)
                                    .foregroundStyle(.secondary)
                            }
                            .padding(.vertical, 6)
                            .padding(.horizontal, 4)
                            .contentShape(Rectangle())
                        }
                        .buttonStyle(.plain)
                    }
                }
            }
            .frame(maxHeight: 140)
        }
        .padding(12)
        .frame(width: 250)
        .background(
            RoundedRectangle(cornerRadius: 10)
                .fill(Color(nsColor: .windowBackgroundColor))
                .shadow(color: .black.opacity(0.18), radius: 8, y: 2)
        )
        .overlay(
            RoundedRectangle(cornerRadius: 10)
                .stroke(Color(nsColor: .separatorColor), lineWidth: 1)
        )
        .onAppear {
            keyword = ""
            results = []
            searchError = nil
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.05) {
                PetPanelController.shared?.enableInputMode(true)
                PetPanelController.shared?.bringToFront()
            }
        }
    }

    private func search() {
        let q = keyword.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !q.isEmpty else {
            results = []
            return
        }
        isSearching = true
        searchError = nil
        Task {
            results = await StockService.shared.search(keyword: q)
            if results.isEmpty {
                searchError = "未找到相关股票"
            }
            isSearching = false
        }
    }
}
