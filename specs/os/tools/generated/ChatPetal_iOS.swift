//
// Generated from .t27 specifications — DO NOT EDIT BY HAND
// Source: specs/os/petals/chat_petal.t27, specs/os/home.t27
// Petal 0 (C): CHAT
// φ² + 1/φ² = 3 = TRINITY
//

import SwiftUI

// MARK: - Petal C / CHAT (generated from chat_petal.t27)

public struct PetalCData {
    public static let index: Int = 0
    public static let letter: String = "C"
    public static let name: String = "CHAT"
    public static let formula: String = "phi = 1.618"
    public static let realm: Int = 0
    public static let realmName: String = "RAZUM"
    public static let realmColor: Color = Color(red: 255/255.0, green: 215/255.0, blue: 0/255.0)

    // SVG canvas constants (from photon_trinity_canvas.zig)
    public static let svgWidth: CGFloat = 596
    public static let svgHeight: CGFloat = 526
    public static let svgCenterX: CGFloat = 298
    public static let svgCenterY: CGFloat = 263

    // 4 vertices of petal block 0, in milli-units of the SVG viewBox
    public static let rawBlocks: [[CGPoint]] = [
        [
            CGPoint(x: 296.767, y: 435.228),
            CGPoint(x: 236.563, y: 329.491),
            CGPoint(x: 211.501, y: 373.56),
            CGPoint(x: 296.767, y: 523.496),
        ]
    ]

    public static let normalOpacity: Double = 22/100.0
    public static let outlineWidth: CGFloat = 1
    public static let fitScale: Double = 63/100.0
}

// MARK: - TriangleLogo (generated from chat_petal.t27 geometry)

public struct TriangleLogo: View {
    @Binding var selectedScreen: Int?
    let onSelect: (Int) -> Void
    @State private var hoveredBlock: Int? = nil

    public var body: some View {
        GeometryReader { geo in
            let scale = min(geo.size.width / PetalCData.svgWidth,
                            geo.size.height / PetalCData.svgHeight) * PetalCData.fitScale
            let offsetX = geo.size.width / 2
            let offsetY = geo.size.height / 2

            ZStack {
                makePetalCanvas(scale: scale, offsetX: offsetX, offsetY: offsetY)
            }
            .onTapGesture { location in
                if let idx = hitTest(location, scale: scale, ox: offsetX, oy: offsetY) {
                    onSelect(idx)
                }
            }
            .onContinuousHover { phase in
                switch phase {
                case .active(let loc):
                    hoveredBlock = hitTest(loc, scale: scale, ox: offsetX, oy: offsetY)
                case .ended:
                    hoveredBlock = nil
                @unknown default:
                    hoveredBlock = nil
                }
            }
        }
    }

    private func makePetalCanvas(scale: CGFloat, offsetX: CGFloat, offsetY: CGFloat) -> some View {
        Canvas { context, _ in
            for (idx, block) in PetalCData.rawBlocks.enumerated() {
                let path = petalPath(block, scale: scale, ox: offsetX, oy: offsetY)
                let isHovered = hoveredBlock == idx
                let isSelected = selectedScreen == idx

                let fillColor: Color = {
                    if isSelected {
                        return PetalCData.realmColor
                    } else if isHovered {
                        return .white
                    } else {
                        return Color.black.opacity(PetalCData.normalOpacity)
                    }
                }()

                context.fill(path, with: .color(fillColor))
                context.stroke(path, with: .color(.white), lineWidth: PetalCData.outlineWidth)
            }
        }
    }

    private func petalPath(_ block: [CGPoint], scale: CGFloat, ox: CGFloat, oy: CGFloat) -> Path {
        Path { path in
            for (i, pt) in block.enumerated() {
                let x = ox + (pt.x - PetalCData.svgCenterX) * scale
                let y = oy + (pt.y - PetalCData.svgCenterY) * scale
                if i == 0 {
                    path.move(to: CGPoint(x: x, y: y))
                } else {
                    path.addLine(to: CGPoint(x: x, y: y))
                }
            }
            path.closeSubpath()
        }
    }

    private func hitTest(_ location: CGPoint, scale: CGFloat, ox: CGFloat, oy: CGFloat) -> Int? {
        for (idx, block) in PetalCData.rawBlocks.enumerated() {
            let transformed = block.map { pt in
                CGPoint(x: ox + (pt.x - PetalCData.svgCenterX) * scale,
                        y: oy + (pt.y - PetalCData.svgCenterY) * scale)
            }
            if pointInPoly(transformed, px: location.x, py: location.y) {
                return idx
            }
        }
        return nil
    }

    private func pointInPoly(_ verts: [CGPoint], px: CGFloat, py: CGFloat) -> Bool {
        var inside = false
        let count = verts.count
        var j = count - 1
        for i in 0..<count {
            let yi = verts[i].y
            let yj = verts[j].y
            let xi = verts[i].x
            let xj = verts[j].x
            if ((yi > py) != (yj > py)) &&
                (px < (xj - xi) * (py - yi) / (yj - yi) + xi) {
                inside = !inside
            }
            j = i
        }
        return inside
    }
}

// MARK: - ChatScreen (petal C / CHAT)

public struct ChatScreen: View {
    @State private var input = ""
    @State private var messages: [ChatMessage] = [
        ChatMessage(id: UUID(), text: "Ask anything about Trinity...", isUser: false, timestamp: Date()),
    ]
    @FocusState private var focused: Bool

    public var body: some View {
        VStack(spacing: 0) {
            ScrollViewReader { proxy in
                ScrollView {
                    LazyVStack(spacing: 12) {
                        ForEach(messages) { msg in
                            MessageRow(message: msg)
                        }
                    }
                    .padding(.horizontal, 16)
                    .padding(.top, 8)
                    .padding(.bottom, 8)
                }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .background(Color.black)

            VStack(spacing: 0) {
                Divider()
                    .background(Color.white.opacity(0.2))

                HStack(spacing: 12) {
                    TextField("Ask anything about Trinity...", text: $input, axis: .vertical)
                        .textFieldStyle(.plain)
                        .padding(.horizontal, 12)
                        .padding(.vertical, 10)
                        .background(Color.white.opacity(0.08))
                        .cornerRadius(8)
                        .focused($focused)

                    Button(action: sendMessage) {
                        Image(systemName: "arrow.up.circle.fill")
                            .font(.system(size: 24, weight: .medium))
                            .foregroundStyle(.white)
                    }
                    .disabled(input.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
                }
                .padding(.horizontal, 16)
                .padding(.vertical, 12)
                .background(Color.black.opacity(0.8))
            }
        }
        .background(Color.black)
        .onAppear { focused = true }
    }

    private func sendMessage() {
        let text = input.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !text.isEmpty else { return }
        messages.append(ChatMessage(id: UUID(), text: text, isUser: true, timestamp: Date()))
        input = ""
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) {
            messages.append(ChatMessage(id: UUID(), text: "Received: \(text)", isUser: false, timestamp: Date()))
        }
    }
}

public struct ChatMessage: Identifiable {
    public let id: UUID
    public let text: String
    public let isUser: Bool
    public let timestamp: Date
}

public struct MessageRow: View {
    let message: ChatMessage

    public var body: some View {
        HStack(alignment: .top, spacing: 10) {
            if message.isUser {
                Spacer()
                Text(message.text)
                    .font(.system(size: 14, design: .monospaced))
                    .foregroundStyle(.black)
                    .padding(.horizontal, 12)
                    .padding(.vertical, 10)
                    .background(Color.white)
                    .cornerRadius(12)
            } else {
                Image(systemName: "bubble.left.fill")
                    .font(.system(size: 20))
                    .foregroundStyle(PetalCData.realmColor)
                Text(message.text)
                    .font(.system(size: 14, design: .monospaced))
                    .foregroundStyle(.white)
                    .padding(.horizontal, 12)
                    .padding(.vertical, 10)
                    .background(Color.white.opacity(0.15))
                    .cornerRadius(12)
                Spacer()
            }
        }
    }
}

// MARK: - Screen mapping (petal C → block 0)

public struct ScreenMapping {
    public static let screenForBlock: [Int] = [
        // RAZUM (0-8)
        .chat, .sevoFarm, .arenaLLM, .arenaCode, .faculty,
        .oracle, .muMemory, .scholar, .swarm,
        // MATERIYA (9-17)
        .build, .triTools, .issues, .git, .deploy,
        .bridge, .telegram, .keys, .state,
        // DUKH (18-26)
        .files, .todo, .rainbowBridge, .sacredMath, .techTree,
        .fpga, .vsa, .pipeline, .benchmarks, .settings,
    ]

    public static func screenForBlock(_ idx: Int) -> Int {
        guard idx >= 0, idx < screenForBlock.count else { return 0 }
        return screenForBlock[idx]
    }
}

extension Int {
    public static let chat: Int = 0
    public static let sevoFarm: Int = 1
    public static let arenaLLM: Int = 2
    public static let arenaCode: Int = 3
    public static let faculty: Int = 4
    public static let oracle: Int = 5
    public static let muMemory: Int = 6
    public static let scholar: Int = 7
    public static let swarm: Int = 8
    public static let build: Int = 9
    public static let triTools: Int = 10
    public static let issues: Int = 11
    public static let git: Int = 12
    public static let deploy: Int = 13
    public static let bridge: Int = 14
    public static let telegram: Int = 15
    public static let keys: Int = 16
    public static let state: Int = 17
    public static let files: Int = 18
    public static let todo: Int = 19
    public static let rainbowBridge: Int = 20
    public static let sacredMath: Int = 21
    public static let techTree: Int = 22
    public static let fpga: Int = 23
    public static let vsa: Int = 24
    public static let pipeline: Int = 25
    public static let benchmarks: Int = 26
    public static let settings: Int = 27
}
