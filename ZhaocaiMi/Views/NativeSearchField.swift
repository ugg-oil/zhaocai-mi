import AppKit
import SwiftUI

struct NativeSearchField: NSViewRepresentable {
    @Binding var text: String
    var placeholder: String
    var focusTrigger: UUID
    var onSubmit: () -> Void
    var onTextChange: (String) -> Void

    func makeCoordinator() -> Coordinator {
        Coordinator(text: $text, onSubmit: onSubmit, onTextChange: onTextChange)
    }

    func makeNSView(context: Context) -> NSTextField {
        let field = NSTextField()
        field.placeholderString = placeholder
        field.delegate = context.coordinator
        field.isBordered = true
        field.isBezeled = true
        field.bezelStyle = .roundedBezel
        field.focusRingType = .default
        field.font = .systemFont(ofSize: 13)
        field.stringValue = text
        field.target = context.coordinator
        field.action = #selector(Coordinator.submit)
        context.coordinator.field = field
        return field
    }

    func updateNSView(_ field: NSTextField, context: Context) {
        // 用户正在输入时，不要用 SwiftUI 状态覆盖 NSTextField
        if field.currentEditor() == nil, field.stringValue != text {
            field.stringValue = text
        }

        if context.coordinator.appliedFocusTrigger != focusTrigger {
            context.coordinator.appliedFocusTrigger = focusTrigger
            context.coordinator.focusOnce()
        }
    }

    final class Coordinator: NSObject, NSTextFieldDelegate {
        @Binding var text: String
        let onSubmit: () -> Void
        let onTextChange: (String) -> Void
        weak var field: NSTextField?
        var appliedFocusTrigger: UUID?

        init(text: Binding<String>, onSubmit: @escaping () -> Void, onTextChange: @escaping (String) -> Void) {
            _text = text
            self.onSubmit = onSubmit
            self.onTextChange = onTextChange
        }

        func focusOnce() {
            DispatchQueue.main.async { [weak self] in
                guard let field = self?.field else { return }
                Task { @MainActor in
                    PetPanelController.shared?.enableInputMode(true)
                    field.window?.makeFirstResponder(field)
                    // 光标移到末尾，不全选，避免下一个字符覆盖已有内容
                    if let editor = field.currentEditor() as? NSTextView {
                        let end = field.stringValue.count
                        editor.selectedRange = NSRange(location: end, length: 0)
                    }
                }
            }
        }

        @objc func submit() {
            onSubmit()
        }

        func controlTextDidChange(_ obj: Notification) {
            guard let field = obj.object as? NSTextField else { return }
            let value = field.stringValue
            guard text != value else { return }
            text = value
            onTextChange(value)
        }

        func control(_ control: NSControl, textView: NSTextView, doCommandBy commandSelector: Selector) -> Bool {
            if commandSelector == #selector(NSResponder.insertNewline(_:)) {
                onSubmit()
                return true
            }
            return false
        }
    }
}
