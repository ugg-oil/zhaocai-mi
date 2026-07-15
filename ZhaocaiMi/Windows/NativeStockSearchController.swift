import AppKit

/// 原生股票搜索窗口（NSPanel + 搜索框 + 列表）
@MainActor
final class NativeStockSearchController: NSObject, NSSearchFieldDelegate, NSTableViewDataSource, NSTableViewDelegate, NSWindowDelegate {
    static let shared = NativeStockSearchController()

    private var panel: NSPanel?
    private var searchField: NSSearchField!
    private var tableView: NSTableView!
    private var statusLabel: NSTextField!
    private var currentLabel: NSTextField!
    private var results: [StockSearchResult] = []
    private var searchTask: Task<Void, Never>?

    var isVisible: Bool {
        panel?.isVisible == true
    }

    func show() {
        if panel == nil {
            buildPanel()
        }
        guard let panel else { return }

        currentLabel.stringValue = "当前：\(AppState.shared.stockName)（\(AppState.shared.stockCode)）"
        searchField.stringValue = ""
        results = []
        statusLabel.stringValue = "输入代码或名称搜索"
        tableView.reloadData()

        positionNearPet()
        panel.makeKeyAndOrderFront(nil)
        NSApp.activate(ignoringOtherApps: true)
        panel.makeFirstResponder(searchField)
    }

    func close() {
        searchTask?.cancel()
        panel?.orderOut(nil)
    }

    private func positionNearPet() {
        guard let panel else { return }
        if let pet = PetPanelController.shared?.screenFrame {
            var origin = NSPoint(x: pet.minX, y: pet.maxY + 8)
            let size = panel.frame.size
            origin = WindowPositionHelper.clampedOrigin(origin, size: size)
            panel.setFrameOrigin(origin)
        } else if let screen = NSScreen.main {
            let f = screen.visibleFrame
            panel.setFrameOrigin(NSPoint(x: f.midX - 140, y: f.midY - 120))
        }
    }

    private func buildPanel() {
        let panel = NSPanel(
            contentRect: NSRect(x: 0, y: 0, width: 300, height: 280),
            styleMask: [.titled, .closable, .utilityWindow, .nonactivatingPanel],
            backing: .buffered,
            defer: false
        )
        panel.title = "切换股票"
        panel.isFloatingPanel = true
        panel.level = .floating
        panel.hidesOnDeactivate = false
        panel.isReleasedWhenClosed = false
        panel.delegate = self

        let content = NSView(frame: NSRect(x: 0, y: 0, width: 300, height: 280))
        content.wantsLayer = true

        let current = NSTextField(labelWithString: "")
        current.font = .systemFont(ofSize: 11)
        current.textColor = .secondaryLabelColor
        current.frame = NSRect(x: 16, y: 246, width: 268, height: 16)
        content.addSubview(current)
        currentLabel = current

        let search = NSSearchField(frame: NSRect(x: 16, y: 214, width: 268, height: 24))
        search.placeholderString = "输入代码或名称"
        search.delegate = self
        search.sendsSearchStringImmediately = true
        search.sendsWholeSearchString = false
        search.target = self
        search.action = #selector(searchSubmitted(_:))
        content.addSubview(search)
        searchField = search

        let status = NSTextField(labelWithString: "输入代码或名称搜索")
        status.font = .systemFont(ofSize: 11)
        status.textColor = .tertiaryLabelColor
        status.frame = NSRect(x: 16, y: 192, width: 268, height: 16)
        content.addSubview(status)
        statusLabel = status

        let scroll = NSScrollView(frame: NSRect(x: 16, y: 16, width: 268, height: 170))
        scroll.hasVerticalScroller = true
        scroll.borderType = .bezelBorder
        scroll.autohidesScrollers = true

        let table = NSTableView(frame: scroll.bounds)
        table.headerView = nil
        table.rowHeight = 28
        table.delegate = self
        table.dataSource = self
        table.target = self
        table.doubleAction = #selector(chooseSelected)
        table.style = .plain
        table.usesAlternatingRowBackgroundColors = true

        let col = NSTableColumn(identifier: NSUserInterfaceItemIdentifier("stock"))
        col.width = 250
        table.addTableColumn(col)

        scroll.documentView = table
        content.addSubview(scroll)
        tableView = table

        panel.contentView = content
        self.panel = panel
    }

    // MARK: - Search

    func controlTextDidChange(_ obj: Notification) {
        guard obj.object as? NSSearchField === searchField else { return }
        scheduleSearch()
    }

    @objc private func searchSubmitted(_ sender: NSSearchField) {
        scheduleSearch()
    }

    private func scheduleSearch() {
        let keyword = searchField.stringValue.trimmingCharacters(in: .whitespacesAndNewlines)
        searchTask?.cancel()
        guard !keyword.isEmpty else {
            results = []
            statusLabel.stringValue = "输入代码或名称搜索"
            statusLabel.textColor = .tertiaryLabelColor
            tableView.reloadData()
            return
        }

        statusLabel.stringValue = "搜索中…"
        statusLabel.textColor = .secondaryLabelColor
        searchTask = Task {
            try? await Task.sleep(nanoseconds: 200_000_000)
            guard !Task.isCancelled else { return }
            let found = await StockService.shared.search(keyword: keyword)
            guard !Task.isCancelled else { return }
            results = found
            if found.isEmpty {
                statusLabel.stringValue = "未找到相关股票"
                statusLabel.textColor = .systemOrange
            } else {
                statusLabel.stringValue = "共 \(found.count) 条结果，双击或回车选择"
                statusLabel.textColor = .secondaryLabelColor
            }
            tableView.reloadData()
            if !found.isEmpty {
                tableView.selectRowIndexes(IndexSet(integer: 0), byExtendingSelection: false)
            }
        }
    }

    @objc private func chooseSelected() {
        let row = tableView.selectedRow
        guard row >= 0, row < results.count else { return }
        AppState.shared.selectStock(results[row])
        close()
    }

    // MARK: - Table

    func numberOfRows(in tableView: NSTableView) -> Int {
        results.count
    }

    func tableView(_ tableView: NSTableView, viewFor tableColumn: NSTableColumn?, row: Int) -> NSView? {
        let id = NSUserInterfaceItemIdentifier("cell")
        let cell = tableView.makeView(withIdentifier: id, owner: self) as? NSTableCellView
            ?? {
                let c = NSTableCellView()
                c.identifier = id
                let label = NSTextField(labelWithString: "")
                label.translatesAutoresizingMaskIntoConstraints = false
                c.addSubview(label)
                c.textField = label
                NSLayoutConstraint.activate([
                    label.leadingAnchor.constraint(equalTo: c.leadingAnchor, constant: 8),
                    label.trailingAnchor.constraint(equalTo: c.trailingAnchor, constant: -8),
                    label.centerYAnchor.constraint(equalTo: c.centerYAnchor),
                ])
                return c
            }()

        let item = results[row]
        cell.textField?.stringValue = "\(item.name)    \(item.code)"
        return cell
    }

    func tableView(_ tableView: NSTableView, shouldSelectRow row: Int) -> Bool { true }

    // MARK: - Keyboard

    func control(_ control: NSControl, textView: NSTextView, doCommandBy commandSelector: Selector) -> Bool {
        if commandSelector == #selector(NSResponder.insertNewline(_:)) {
            if tableView.selectedRow >= 0 {
                chooseSelected()
            } else {
                scheduleSearch()
            }
            return true
        }
        if commandSelector == #selector(NSResponder.cancelOperation(_:)) {
            close()
            return true
        }
        if commandSelector == #selector(NSResponder.moveDown(_:)) {
            let row = min(tableView.selectedRow + 1, results.count - 1)
            if row >= 0 {
                tableView.selectRowIndexes(IndexSet(integer: row), byExtendingSelection: false)
                tableView.scrollRowToVisible(row)
            }
            return true
        }
        if commandSelector == #selector(NSResponder.moveUp(_:)) {
            let row = max(tableView.selectedRow - 1, 0)
            tableView.selectRowIndexes(IndexSet(integer: row), byExtendingSelection: false)
            tableView.scrollRowToVisible(row)
            return true
        }
        return false
    }

    func windowWillClose(_ notification: Notification) {
        searchTask?.cancel()
    }
}
