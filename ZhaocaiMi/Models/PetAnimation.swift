import Foundation

enum PetAnimation: String, CaseIterable {
    case idle
    case happy
    case sad

    var frameCount: Int {
        switch self {
        case .idle: return 4
        case .happy, .sad: return 3
        }
    }

    var fps: Double {
        switch self {
        case .idle: return 3
        case .happy, .sad: return 6
        }
    }

    var isLooping: Bool {
        self == .idle
    }
}
