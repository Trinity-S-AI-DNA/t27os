#!/usr/bin/env python3
"""
Рендер треугольника лепестков T27 OS из chat_petal.t27 в PNG.
Используется для пиксель-в-пиксель сравнения между платформами.
Читает геометрию из specs/os/petals/chat_petal.t27 — единый источник истины.
"""

import sys
import os
import re
from PIL import Image, ImageDraw

def read_t27(path):
    with open(path, 'r') as f:
        return f.read()

def extract_u32(text, name):
    patterns = [
        rf'pub const {name}\s*:\s*\w+\s*=\s*(\d+);',
    ]
    for p in patterns:
        m = re.search(p, text)
        if m:
            return int(m.group(1))
    raise ValueError(f"Не найдено {name}")

def extract_str(text, name):
    patterns = [
        rf'pub const {name}\s*:\s*str\s*=\s*"(.+?)";',
    ]
    for p in patterns:
        m = re.search(p, text)
        if m:
            return m.group(1)
    raise ValueError(f"Не найдено {name}")

def main():
    import argparse
    parser = argparse.ArgumentParser(description='Render T27 petal triangle from .t27 spec')
    parser.add_argument('--width', type=int, default=None, help='Output width in pixels')
    parser.add_argument('--height', type=int, default=None, help='Output height in pixels')
    parser.add_argument('--output', type=str, default='petal_chat_render.png', help='Output PNG path')
    args = parser.parse_args()

    # Читаем spec
    petal_t27 = read_t27('specs/os/petals/chat_petal.t27')
    home_t27 = read_t27('specs/os/home.t27')

    # Параметры экрана iPad
    width = args.width if args.width else extract_u32(home_t27, 'IPAD_SCREEN_WIDTH')
    height = args.height if args.height else extract_u32(home_t27, 'IPAD_SCREEN_HEIGHT')
    scale = extract_u32(home_t27, 'IPAD_SCALE')

    # Геометрия лепестка C / CHAT (блок 0)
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
    realm_r = extract_u32(petal_t27, 'REALM_COLOR_R')
    realm_g = extract_u32(petal_t27, 'REALM_COLOR_G')
    realm_b = extract_u32(petal_t27, 'REALM_COLOR_B')

    print(f"Rendering petal C/CHAT from chat_petal.t27")
    print(f"Canvas: {width}x{height} @{scale}x")
    print(f"SVG: {svg_width}x{svg_height}, center ({svg_cx},{svg_cy})")
    print(f"Vertices: ({v0_x},{v0_y}) ({v1_x},{v1_y}) ({v2_x},{v2_y}) ({v3_x},{v3_y})")

    # Создаём изображение
    img = Image.new('RGB', (width, height), color=(0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Масштабирование (как в Swift: fitScale = 0.63)
    s = fit_scale / 1000.0  # 63/1000 = 0.063? Нет, fit_scale = 63, т.е. 0.63
    s = fit_scale / 100.0   # 0.63

    offset_x = width / 2
    offset_y = height / 2

    # Рисуем один лепесток (block 0)
    block = [(v0_x/1000.0, v0_y/1000.0), (v1_x/1000.0, v1_y/1000.0),
             (v2_x/1000.0, v2_y/1000.0), (v3_x/1000.0, v3_y/1000.0)]

    # Преобразуем координаты
    pts = []
    for x, y in block:
        px = offset_x + (x - svg_cx) * s
        py = offset_y + (y - svg_cy) * s
        pts.append((px, py))

    # Заливка (idle state - black with opacity)
    fill_color = (int(0 * normal_opacity / 100.0), int(0 * normal_opacity / 100.0),
                  int(0 * normal_opacity / 100.0))
    draw.polygon(pts, fill=(5, 5, 5))  # near-black idle

    # Обводка белая 1px
    draw.line(pts + [pts[0]], fill=(255, 255, 255), width=outline_width)

    # Сохраняем
    output = args.output
    img.save(output, 'PNG')
    print(f"Saved: {output} ({width}x{height})")

    # Сохраняем также JSON с координатами для проверки
    import json
    coords = {
        'width': width,
        'height': height,
        'scale': scale,
        'vertices': [(round(p[0], 3), round(p[1], 3)) for p in pts],
        'svg_cx': svg_cx,
        'svg_cy': svg_cy,
        'fit_scale': fit_scale,
    }
    with open('petal_chat_coords.json', 'w') as f:
        json.dump(coords, f, indent=2)
    print(f"Saved: petal_chat_coords.json")

if __name__ == '__main__':
    main()