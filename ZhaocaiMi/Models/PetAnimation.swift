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

    var isLooping: Bool {
        self == .idle
    }

    /// How long to show a given frame before advancing (happy / sad).
    func holdDuration(for frameIndex: Int) -> TimeInterval {
        switch self {
        case .idle:
            return 0
        case .happy:
            return 0.4
        case .sad:
            // Tear frames need a longer look; base pose shorter between them.
            switch frameIndex {
            case 0: return 0.9
            case 1, 2: return 2.0
            default: return 1.0
            }
        }
    }
}
