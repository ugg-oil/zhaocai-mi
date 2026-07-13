import Foundation

enum CatKind: String, CaseIterable, Codable, Identifiable {
    case mimi
    case yiyi

    var id: String { rawValue }

    var displayName: String {
        switch self {
        case .mimi: return "咪咪"
        case .yiyi: return "一一"
        }
    }

    var spriteFolder: String {
        switch self {
        case .mimi: return "Mimi"
        case .yiyi: return "Yiyi"
        }
    }
}
