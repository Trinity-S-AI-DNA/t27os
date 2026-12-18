#!/usr/bin/env python3
"""
Генератор Swift/UIKit кода для iPad-версии T27 OS из .t27 спецификаций.

Читает specs/os/petals/chat_petal.t27 и specs/os/home.t27,
извлекает геометрию лепестка C/CHAT, цвета, параметры экрана iPad,
и производит Swift файл TriangleLogo+ChatScreen для iOS.

Это артефакт генерации — не правится вручную.
"""

import re
import sys

def read_t27(path):
    with open(path, 'r') as f:
        return f.read()

def extract_const(text, name):
    """Извлечь pub const ИМЯ : тип = значение; из .t27 текста."""
    patterns = [
        rf'pub const {name}\s*:\s*\w+\s*=\s*(.+?);',
        rf'pub const {name}\s*:\s*\w+\s*=\s*"(.+?)";',
    ]
    for p in patterns:
        m = re.search(p, text)
        if m:
            val = m.group(1).strip().strip('"')
            return val
    return None

def extract_u32(text, name):
    val = extract_const(text, name)
    if val is None:
        raise ValueError(f"Не найдено {name} в .t27")
    return int(val)

def extract_str(text, name):
    val = extract_const(text, name)
    if val is None:
        raise ValueError(f"Не найдено {name} в .t27")
    return val

def main():
    home_t27 = read_t27('specs/os/home.t27')
    petal_t27 = read_t27('specs/os/petals/chat_petal.t27')

    # Параметры экрана iPad из home.t27
    ipad_width = extract_u32(home_t27, 'IPAD_SCREEN_WIDTH')
    ipad_height = extract_u32(home_t27, 'IPAD_SCREEN_HEIGHT')
    ipad_scale = extract_u32(home_t27, 'IPAD_SCALE')
    ipad_orient = extract_str(home_t27, 'IPAD_ORIENTATION')

    # Геометрия лепестка из chat_petal.t27
    petal_index = extract_u32(petal_t27, 'PETAL_INDEX')
    petal_letter = extract_str(petal_t27, 'PETAL_LETTER')
    petal_name = extract_str(petal_t27, 'PETAL_NAME')
    petal_formula = extract_str(petal_t27, 'PETAL_FORMULA')
    petal_realm = extract_u32(petal_t27, 'PETAL_REALM')
    realm_name = extract_str(petal_t27, 'REALM_NAME')
    realm_r = extract_u32(petal_t27, 'REALM_COLOR_R')
    realm_g = extract_u32(petal_t27, 'REALM_COLOR_G')
    realm_b = extract_u32(petal_t27, 'REALM_COLOR_B')
    v0_x = extract_u32(petal_t27, 'V0_X')
    v0_y = extract_u32(petal_t27, 'V0_Y')
    v1_x = extract_u32(petal_t27, 'V1_X')
    v1_y = extract_u32(petal_t27, 'V1_Y')
    v2_x = extract_u32(petal_t27, 'V2_X')
    v2_y = extract_u32(petal_t27, 'V2_Y')
    v3_x = extract_u32(petal_t27, 'V3_X')
    v3_y = extract_u32(petal_t27, 'V3_Y')
    svg_width = extract_u32(petal_t27, 'SVG_WIDTH')
    svg_height = extract_u32(petal_t27, 'SVG_HEIGHT')
    svg_cx = extract_u32(petal_t27, 'SVG_CENTER_X')
    svg_cy = extract_u32(petal_t27, 'SVG_CENTER_Y')
    normal_opacity = extract_u32(petal_t27, 'NORMAL_OPACITY')
    outline_width = extract_u32(petal_t27, 'OUTLINE_WIDTH')
    fit_scale = extract_u32(petal_t27, 'FIT_SCALE')

    print(f"iPad screen: {ipad_width}x{ipad_height} @{ipad_scale}x, {ipad_orient}")
    print(f"Petal {petal_index} ({petal_letter}): {petal_name} — {petal_formula}")
    print(f"Realm: {realm_name} ({realm_r},{realm_g},{realm_b})")
    print(f"Vertices: ({v0_x},{v0_y}) ({v1_x},{v1_y}) ({v2_x},{v2_y}) ({v3_x},{v3_y})")

    # Генерируем Swift файл
    swift = f'''//
// Generated from .t27 specifications — DO NOT EDIT BY HAND
// Source: specs/os/petals/chat_petal.t27, specs/os/home.t27
// Petal {petal_index} ({petal_letter}): {petal_name}
// φ² + 1/φ² = 3 = TRINITY
//

import SwiftUI

// MARK: - Petal {petal_letter} / {petal_name} (generated from chat_petal.t27)

public struct Petal{petal_letter}Data {{
    public static let index: Int = {petal_index}
    public static let letter: String = "{petal_letter}"
    public static let name: String = "{petal_name}"
    public static let formula: String = "{petal_formula}"
    public static let realm: Int = {petal_realm}
    public static let realmName: String = "{realm_name}"
    public static let realmColor: Color = Color(red: {realm_r}/255.0, green: {realm_g}/255.0, blue: {realm_b}/255.0)

    // SVG canvas constants (from photon_trinity_canvas.zig)
    public static let svgWidth: CGFloat = {svg_width}
    public static let svgHeight: CGFloat = {svg_height}
    public static let svgCenterX: CGFloat = {svg_cx}
    public static let svgCenterY: CGFloat = {svg_cy}

    // 4 vertices of petal block {petal_index}, in milli-units of the SVG viewBox
    public static let rawBlocks: [[CGPoint]] = [
        [
            CGPoint(x: {v0_x/1000.0}, y: {v0_y/1000.0}),
            CGPoint(x: {v1_x/1000.0}, y: {v1_y/1000.0}),
            CGPoint(x: {v2_x/1000.0}, y: {v2_y/1000.0}),
            CGPoint(x: {v3_x/1000.0}, y: {v3_y/1000.0}),
        ]
    ]

    public static let normalOpacity: Double = {normal_opacity}/100.0
    public static let outlineWidth: CGFloat = {outline_width}
    public static let fitScale: Double = {fit_scale}/100.0
}}

// MARK: - TriangleLogo (generated from chat_petal.t27 geometry)

public struct TriangleLogo: View {{
    @Binding var selectedScreen: Int?
    let onSelect: (Int) -> Void
    @State private var hoveredBlock: Int? = nil

    public var body: some View {{
        GeometryReader {{ geo in
            let scale = min(geo.size.width / Petal{petal_letter}Data.svgWidth,
                            geo.size.height / Petal{petal_letter}Data.svgHeight) * Petal{petal_letter}Data.fitScale
            let offsetX = geo.size.width / 2
            let offsetY = geo.size.height / 2

            ZStack {{
                makePetalCanvas(scale: scale, offsetX: offsetX, offsetY: offsetY)
            }}
            .onTapGesture {{ location in
                if let idx = hitTest(location, scale: scale, ox: offsetX, oy: offsetY) {{
                    onSelect(idx)
                }}
            }}
            .onContinuousHover {{ phase in
                switch phase {{
                case .active(let loc):
                    hoveredBlock = hitTest(loc, scale: scale, ox: offsetX, oy: offsetY)
                case .ended:
                    hoveredBlock = nil
                @unknown default:
                    hoveredBlock = nil
                }}
            }}
        }}
    }}

    private func makePetalCanvas(scale: CGFloat, offsetX: CGFloat, offsetY: CGFloat) -> some View {{
        Canvas {{ context, _ in
            for (idx, block) in Petal{petal_letter}Data.rawBlocks.enumerated() {{
                let path = petalPath(block, scale: scale, ox: offsetX, oy: offsetY)
                let isHovered = hoveredBlock == idx
                let isSelected = selectedScreen == idx

                let fillColor: Color = {{
                    if isSelected {{
                        return Petal{petal_letter}Data.realmColor
                    }} else if isHovered {{
                        return .white
                    }} else {{
                        return Color.black.opacity(Petal{petal_letter}Data.normalOpacity)
                    }}
                }}()

                context.fill(path, with: .color(fillColor))
                context.stroke(path, with: .color(.white), lineWidth: Petal{petal_letter}Data.outlineWidth)
            }}
        }}
    }}

    private func petalPath(_ block: [CGPoint], scale: CGFloat, ox: CGFloat, oy: CGFloat) -> Path {{
        Path {{ path in
            for (i, pt) in block.enumerated() {{
                let x = ox + (pt.x - Petal{petal_letter}Data.svgCenterX) * scale
                let y = oy + (pt.y - Petal{petal_letter}Data.svgCenterY) * scale
                if i == 0 {{
                    path.move(to: CGPoint(x: x, y: y))
                }} else {{
                    path.addLine(to: CGPoint(x: x, y: y))
                }}
            }}
            path.closeSubpath()
        }}
    }}

    private func hitTest(_ location: CGPoint, scale: CGFloat, ox: CGFloat, oy: CGFloat) -> Int? {{
        for (idx, block) in Petal{petal_letter}Data.rawBlocks.enumerated() {{
            let transformed = block.map {{ pt in
                CGPoint(x: ox + (pt.x - Petal{petal_letter}Data.svgCenterX) * scale,
                        y: oy + (pt.y - Petal{petal_letter}Data.svgCenterY) * scale)
            }}
            if pointInPoly(transformed, px: location.x, py: location.y) {{
                return idx
            }}
        }}
        return nil
    }}

    private func pointInPoly(_ verts: [CGPoint], px: CGFloat, py: CGFloat) -> Bool {{
        var inside = false
        let count = verts.count
        var j = count - 1
        for i in 0..<count {{
            let yi = verts[i].y
            let yj = verts[j].y
            let xi = verts[i].x
            let xj = verts[j].x
            if ((yi > py) != (yj > py)) &&
                (px < (xj - xi) * (py - yi) / (yj - yi) + xi) {{
                inside = !inside
            }}
            j = i
        }}
        return inside
    }}
}}

// MARK: - ChatScreen (petal {petal_letter} / {petal_name})

public struct ChatScreen: View {{
    @State private var input = ""
    @State private var messages: [ChatMessage] = [
        ChatMessage(id: UUID(), text: "Ask anything about Trinity...", isUser: false, timestamp: Date()),
    ]
    @FocusState private var focused: Bool

    public var body: some View {{
        VStack(spacing: 0) {{
            ScrollViewReader {{ proxy in
                ScrollView {{
                    LazyVStack(spacing: 12) {{
                        ForEach(messages) {{ msg in
                            MessageRow(message: msg)
                        }}
                    }}
                    .padding(.horizontal, 16)
                    .padding(.top, 8)
                    .padding(.bottom, 8)
                }}
            }}
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .background(Color.black)

            VStack(spacing: 0) {{
                Divider()
                    .background(Color.white.opacity(0.2))

                HStack(spacing: 12) {{
                    TextField("Ask anything about Trinity...", text: $input, axis: .vertical)
                        .textFieldStyle(.plain)
                        .padding(.horizontal, 12)
                        .padding(.vertical, 10)
                        .background(Color.white.opacity(0.08))
                        .cornerRadius(8)
                        .focused($focused)

                    Button(action: sendMessage) {{
                        Image(systemName: "arrow.up.circle.fill")
                            .font(.system(size: 24, weight: .medium))
                            .foregroundStyle(.white)
                    }}
                    .disabled(input.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
                }}
                .padding(.horizontal, 16)
                .padding(.vertical, 12)
                .background(Color.black.opacity(0.8))
            }}
        }}
        .background(Color.black)
        .onAppear {{ focused = true }}
    }}

    private func sendMessage() {{
        let text = input.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !text.isEmpty else {{ return }}
        messages.append(ChatMessage(id: UUID(), text: text, isUser: true, timestamp: Date()))
        input = ""
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) {{
            messages.append(ChatMessage(id: UUID(), text: "Received: \(text)", isUser: false, timestamp: Date()))
        }}
    }}
}}

public struct ChatMessage: Identifiable {{
    public let id: UUID
    public let text: String
    public let isUser: Bool
    public let timestamp: Date
}}

public struct MessageRow: View {{
    let message: ChatMessage

    public var body: some View {{
        HStack(alignment: .top, spacing: 10) {{
            if message.isUser {{
                Spacer()
                Text(message.text)
                    .font(.system(size: 14, design: .monospaced))
                    .foregroundStyle(.black)
                    .padding(.horizontal, 12)
                    .padding(.vertical, 10)
                    .background(Color.white)
                    .cornerRadius(12)
            }} else {{
                Image(systemName: "bubble.left.fill")
                    .font(.system(size: 20))
                    .foregroundStyle(Petal{petal_letter}Data.realmColor)
                Text(message.text)
                    .font(.system(size: 14, design: .monospaced))
                    .foregroundStyle(.white)
                    .padding(.horizontal, 12)
                    .padding(.vertical, 10)
                    .background(Color.white.opacity(0.15))
                    .cornerRadius(12)
                Spacer()
            }}
        }}
    }}
}}

// MARK: - Screen mapping (petal {petal_letter} → block {petal_index})

public struct ScreenMapping {{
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

    public static func screenForBlock(_ idx: Int) -> Int {{
        guard idx >= 0, idx < screenForBlock.count else {{ return 0 }}
        return screenForBlock[idx]
    }}
}}

extension Int {{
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
}}
'''

    # MARK: - macOS constants for QueenUILib (generated from chat_petal.t27)
    macos_constants = f'''//
// Generated from .t27 specifications — DO NOT EDIT BY HAND
// Source: specs/os/petals/chat_petal.t27, specs/os/home.t27
// Petal {petal_index} ({petal_letter}): {petal_name}
// φ² + 1/φ² = 3 = TRINITY
//

import SwiftUI

public struct Petal{petal_letter}Constants {{
    public static let index: Int = {petal_index}
    public static let letter: String = "{petal_letter}"
    public static let name: String = "{petal_name}"
    public static let formula: String = "{petal_formula}"
    public static let realm: Int = {petal_realm}
    public static let realmName: String = "{realm_name}"
    public static let realmColor: Color = Color(red: {realm_r}/255.0, green: {realm_g}/255.0, blue: {realm_b}/255.0)
    public static let svgWidth: CGFloat = {svg_width}
    public static let svgHeight: CGFloat = {svg_height}
    public static let svgCenterX: CGFloat = {svg_cx}
    public static let svgCenterY: CGFloat = {svg_cy}
    public static let rawBlocks: [[CGPoint]] = [
        [
            CGPoint(x: {v0_x/1000.0}, y: {v0_y/1000.0}),
            CGPoint(x: {v1_x/1000.0}, y: {v1_y/1000.0}),
            CGPoint(x: {v2_x/1000.0}, y: {v2_y/1000.0}),
            CGPoint(x: {v3_x/1000.0}, y: {v3_y/1000.0}),
        ]
    ]
    public static let normalOpacity: Double = {normal_opacity}/100.0
    public static let outlineWidth: CGFloat = {outline_width}
    public static let fitScale: Double = {fit_scale}/100.0
}}
'''

    macos_output_path = 'specs/os/tools/generated/PetalCHATConstants_macOS.swift'
    import os
    os.makedirs('specs/os/tools/generated', exist_ok=True)
    with open(macos_output_path, 'w') as f:
        f.write(macos_constants)
    print(f"\nGenerated macOS constants: {macos_output_path}")

    output_path = 'specs/os/tools/generated/ChatPetal_iOS.swift'
    os.makedirs('specs/os/tools/generated', exist_ok=True)
    with open(output_path, 'w') as f:
        f.write(swift)
    print(f"Generated iOS app: {output_path}")
    print(f"iPad screen: {ipad_width}x{ipad_height} @{ipad_scale}x {ipad_orient}")

if __name__ == '__main__':
    main()