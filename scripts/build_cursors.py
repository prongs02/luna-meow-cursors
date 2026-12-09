# -*- coding: utf-8 -*-
"""Generate static Windows CUR files from the unchanged 4-column x 3-row assets/artwork.png.
Run: python -m pip install -r requirements.txt; python scripts/build_cursors.py
Only necessary when editing/rebuilding the assets; installation itself needs no Python.
"""
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

from cursor_format import write_cur

ROOT = Path(__file__).resolve().parents[1]
CHARACTER_SCALE = 0.92  # character long edge / cursor canvas; adjust here (e.g. 0.95)
SYMBOL_SCALE = 1.0      # functional symbol size, relative to the compact default
SIZES = (32, 48, 64, 96, 128)
# Artwork numbered 1–12, left to right, top to bottom.
# Windows registry role, file, Chinese label, artwork number, symbol, description
MAPPING = [
    ('Arrow', 'normal_select.cur', '正常选择', 1, 'arrow', '红温持刀露娜'),
    ('Help', 'help_select.cur', '帮助选择', 2, 'arrow', '疑惑露娜'),
    ('AppStarting', 'working_in_background.cur', '后台运行', 10, 'arrow', '跑路露娜'),
    ('Wait', 'busy.cur', '忙 / 等待', 4, 'wait', '大哭露娜'),
    ('Crosshair', 'precision_select.cur', '精确选择', 7, 'cross', '射箭露娜'),
    ('IBeam', 'text_select.cur', '文本选择', 7, 'ibeam', '射箭露娜'),
    ('NWPen', 'handwriting.cur', '手写', 3, 'pen', '爱心露娜'),
    ('No', 'unavailable.cur', '不可用', 6, 'no', '气急败坏露娜'),
    ('SizeNS', 'vertical_resize.cur', '垂直调整', 5, 'ns', '向上探头露娜'),
    ('SizeWE', 'horizontal_resize.cur', '水平调整', 5, 'we', '向左探头露娜'),
    ('SizeNWSE', 'diagonal_resize_nwse.cur', '斜向调整 ↖↘', 5, 'nwse', '向左上探头露娜'),
    ('SizeNESW', 'diagonal_resize_nesw.cur', '斜向调整 ↙↗', 5, 'nesw', '向右上探头露娜'),
    ('SizeAll', 'move.cur', '移动', 8, 'move', '星星眼露娜'),
    ('UpArrow', 'alternate_select.cur', '候选选择', 9, 'up', '得意露娜'),
    ('Hand', 'link_select.cur', '链接选择', 12, 'hand', '非洲之心露娜'),
    ('Pin', 'location_select.cur', '位置选择', 11, 'pin', '侦查露娜'),
    ('Person', 'person_select.cur', '人员选择', 8, 'person', '星星眼露娜'),
]
# All symbol coordinates and hotspots refer to a virtual 128 x 128 canvas.
SUPERSAMPLE = 4
VIRTUAL_SIZE = 128
DARK = '#29232e'
WHITE = '#fffafc'
PURPLE = '#c896ff'


def load_artwork() -> list[Image.Image]:
    """Extract each sticker from the unchanged 4 x 3 source sheet."""
    sheet = Image.open(ROOT / 'assets' / 'artwork.png').convert('RGBA')
    w, h = sheet.size
    result = []
    for i in range(12):
        r, c = divmod(i, 4)
        cell = sheet.crop((round(c * w / 4), round(r * h / 3), round((c + 1) * w / 4), round((r + 1) * h / 3)))
        a = cell.getchannel('A')
        bbox = a.point(lambda x: 255 if x > 32 else 0).getbbox()
        if not bbox:
            raise ValueError(f'Empty sticker {i + 1}')
        l, t, rr, b = bbox
        cell = cell.crop((max(0, l - 1), max(0, t - 1), min(cell.width, rr + 1), min(cell.height, b + 1)))
        result.append(cell)
    return result


# Coordinates are on the virtual 128 px canvas.
HOTSPOTS = {
    'arrow': (4, 4), 'wait': (19, 20), 'cross': (19, 20),
    'ibeam': (11, 64), 'pen': (5, 123), 'no': (19, 20),
    'ns': (64, 20), 'we': (20, 64), 'nwse': (19, 19),
    'nesw': (109, 19), 'move': (19, 19), 'up': (20, 4),
    'hand': (13, 4), 'pin': (17, 40), 'person': (20, 20),
}


def make_symbol(kind: str) -> Image.Image:
    """Draw the functional cursor symbol on the supersampled canvas."""
    image = Image.new('RGBA', (VIRTUAL_SIZE * SUPERSAMPLE, VIRTUAL_SIZE * SUPERSAMPLE))
    d = ImageDraw.Draw(image)
    hx, hy = HOTSPOTS[kind]

    def point(p):
        return (round((hx + (p[0] - hx) * SYMBOL_SCALE) * SUPERSAMPLE), round((hy + (p[1] - hy) * SYMBOL_SCALE) * SUPERSAMPLE))

    def path(p, fill=WHITE, outline=DARK, width=3):
        p = [point(x) for x in p]
        d.polygon(p, fill=fill)
        d.line(p + [p[0]], fill=outline, width=max(1, round(width * SUPERSAMPLE * SYMBOL_SCALE)), joint='curve')

    def line(p, width=3, fill=WHITE):
        p = [point(x) for x in p]
        d.line(p, fill=DARK, width=round((width + 3) * SUPERSAMPLE * SYMBOL_SCALE), joint='curve')
        d.line(p, fill=fill, width=max(1, round(width * SUPERSAMPLE * SYMBOL_SCALE)), joint='curve')

    def ellipse(bounds, fill=WHITE, outline=DARK, width=3):
        d.ellipse([point(bounds[:2]), point(bounds[2:])], fill=fill, outline=outline, width=max(1, round(width * SUPERSAMPLE * SYMBOL_SCALE)))
    if kind == 'arrow':
        path([(4, 4), (4, 39), (13, 30), (20, 44), (27, 40), (21, 27), (36, 27)])
    elif kind == 'hand':
        path([
            (13, 4), (17, 5), (18, 21), (21, 16), (26, 16), (28, 21), (33, 19), (37, 23), (37, 32),
            (30, 43), (15, 43), (9, 35), (3, 26), (7, 22), (13, 27),
        ])
    elif kind == 'ibeam':
        # The actual text-selection hotspot is the middle of the I-beam.
        line([(11, 42), (11, 86)], 4)
        line([(4, 42), (18, 42)], 4)
        line([(4, 86), (18, 86)], 4)
    elif kind == 'cross':
        for pts in [[(19, 4), (19, 15)], [(19, 25), (19, 36)], [(3, 20), (14, 20)], [(24, 20), (35, 20)]]:
            line(pts, 4, PURPLE)
        ellipse((17, 18, 21, 22), PURPLE, DARK, 1)
    elif kind == 'wait':
        ellipse((3, 4, 35, 36), PURPLE, DARK, 3)
        ellipse((11, 12, 27, 28), DARK, WHITE, 2)
        line([(19, 12), (19, 20), (25, 23)], 2)
    elif kind == 'no':
        ellipse((3, 4, 35, 36), '#ff687a', DARK, 3)
        ellipse((9, 10, 29, 30), WHITE, DARK, 1)
        line([(8, 9), (30, 31)], 5, '#ff687a')
    elif kind in ('ns', 'we', 'nwse', 'nesw', 'up', 'move'):

        def double(a, length=18, half=5, head=10):
            rad = math.radians(a)
            base = [
                (-length, 0), (-length + head, -head), (-length + head, -half),
                (length - head, -half), (length - head, -head), (length, 0), (length - head, head),
                (length - head, half), (-length + head, half), (-length + head, head),
            ]
            path([(hx + x * math.cos(rad) - y * math.sin(rad), hy + x * math.sin(rad) + y * math.cos(rad)) for x, y in base])
        if kind == 'up':
            path([(20, 4), (36, 20), (26, 20), (26, 38), (14, 38), (14, 20), (4, 20)])
        elif kind == 'move':
            path([
                (19, 3), (26, 11), (22, 11), (22, 16), (27, 16), (27, 12), (35, 19), (27, 26),
                (27, 22), (22, 22), (22, 27), (26, 27), (19, 35), (12, 27), (16, 27), (16, 22),
                (11, 22), (11, 26), (3, 19), (11, 12), (11, 16), (16, 16), (16, 11), (12, 11),
            ])
        else:
            double({'ns': 90, 'we': 0, 'nwse': 45, 'nesw': -45}[kind])
    elif kind == 'pen':
        path([(5, 123), (9, 108), (29, 88), (39, 98), (19, 118)])
        line([(9, 108), (19, 118)], 2)
    elif kind == 'pin':
        path([(17, 40), (4, 21), (4, 12), (10, 5), (24, 5), (30, 12), (30, 21)], '#ff8c9d')
        ellipse((12, 11, 22, 21), WHITE, DARK, 2)
    elif kind == 'person':
        ellipse((13, 4, 27, 18))
        path([(4, 36), (4, 28), (12, 22), (28, 22), (36, 28), (36, 36)])
    return image


# (mirror horizontally, rotation counterclockwise, anchor description)
RESIZE_POSES = {
    'ns': (False, 35, 'bottom'),
    'we': (True, 30, 'right'),
    'nwse': (True, 0, 'bottom_right'),
    'nesw': (False, 0, 'bottom_left'),
}


def orient_sticker(sticker: Image.Image, kind: str) -> Image.Image:
    """Mirror or rotate resize artwork without redrawing it."""
    pose = RESIZE_POSES.get(kind)
    if pose is None:
        return sticker
    mirror, angle, _ = pose
    if mirror:
        sticker = ImageOps.mirror(sticker)
    if angle:
        sticker = sticker.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    bbox = sticker.getchannel('A').point(lambda x: 255 if x > 32 else 0).getbbox()
    if not bbox:
        raise ValueError('Empty rotated sticker')
    l, t, r, b = bbox
    return sticker.crop((max(0, l - 1), max(0, t - 1), min(sticker.width, r + 1), min(sticker.height, b + 1)))


def render_cursor(sticker: Image.Image, kind: str, size: int) -> Image.Image:
    """Composite original art, contrasting outline and hotspot symbol."""
    if not 0.5 <= CHARACTER_SCALE <= 0.97:
        raise ValueError('CHARACTER_SCALE should be between 0.50 and 0.97')
    canvas = Image.new('RGBA', (VIRTUAL_SIZE * SUPERSAMPLE, VIRTUAL_SIZE * SUPERSAMPLE))
    sticker = orient_sticker(sticker, kind)
    limit = round(VIRTUAL_SIZE * SUPERSAMPLE * CHARACTER_SCALE)
    scale = limit / max(sticker.size)
    art = sticker.resize(
        tuple(max(1, round(x * scale)) for x in sticker.size),
        Image.Resampling.LANCZOS,
    )
    pad = 2 * SUPERSAMPLE
    x, y = (VIRTUAL_SIZE * SUPERSAMPLE - art.width - pad, VIRTUAL_SIZE * SUPERSAMPLE - art.height - pad)
    if kind == 'nesw':
        x = pad
    if kind == 'pen':
        y = pad
    if kind == 'ns':
        x = (VIRTUAL_SIZE * SUPERSAMPLE - art.width) // 2
    if kind == 'we':
        y = (VIRTUAL_SIZE * SUPERSAMPLE - art.height) // 2
    # A narrow contrasting halo keeps dark artwork legible on dark desktops.
    mask = Image.new('L', canvas.size)
    mask.paste(art.getchannel('A'), (x, y))
    halo = Image.new('RGBA', canvas.size, WHITE)
    halo.putalpha(mask.filter(ImageFilter.MaxFilter(2 * SUPERSAMPLE + 1)))
    canvas.alpha_composite(halo)
    canvas.alpha_composite(art, (x, y))
    canvas.alpha_composite(make_symbol(kind))
    return canvas.resize((size, size), Image.Resampling.LANCZOS)


def build() -> None:
    """Build all 17 cursor roles and their descriptive manifest."""
    artwork = load_artwork()
    output = ROOT / 'cursors'
    output.mkdir(exist_ok=True)
    manifest = []
    for role, filename, label, index, symbol, theme in MAPPING:
        frames = [render_cursor(artwork[index - 1], symbol, size) for size in SIZES]
        write_cur(output / filename, frames, HOTSPOTS[symbol], VIRTUAL_SIZE)
        entry = {
            'role': role,
            'file': filename,
            'label': label,
            'theme': theme,
            'artwork_index': index,
            'hotspot_at_128': list(HOTSPOTS[symbol]),
            'sizes': list(SIZES),
            'character_scale': CHARACTER_SCALE,
        }
        if symbol in RESIZE_POSES:
            mirror, angle, anchor = RESIZE_POSES[symbol]
            entry['resize_pose'] = {'mirror': mirror, 'rotation_ccw': angle, 'anchor': anchor}
        manifest.append(entry)
    (ROOT / 'manifest.json').write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8'
    )
    print(f'Generated {len(manifest)} static CUR files in {output}')


if __name__ == '__main__':
    build()
