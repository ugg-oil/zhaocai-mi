// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "ZhaocaiMi",
    defaultLocalization: "zh-Hans",
    platforms: [.macOS(.v13)],
    products: [
        .executable(name: "ZhaocaiMi", targets: ["ZhaocaiMi"]),
    ],
    targets: [
        .executableTarget(
            name: "ZhaocaiMi",
            path: "ZhaocaiMi",
            exclude: ["Info.plist"],
            resources: [
                .copy("Resources/Sprites"),
            ]
        ),
    ]
)
