"""Read and write the 32-bit DIB subset of the Windows CUR format."""
from dataclasses import dataclass
from pathlib import Path
import struct

from PIL import Image


@dataclass(frozen=True)
class CursorFrame:
    image: Image.Image
    hotspot: tuple[int, int]


def read_cur(path: Path) -> list[CursorFrame]:
    """Decode BGRA pixels and check directory, hotspot and mask boundaries."""
    data = path.read_bytes()
    reserved, kind, count = struct.unpack_from('<HHH', data)
    if reserved or kind != 2 or not count or 6 + 16 * count > len(data):
        raise ValueError(f'Invalid CUR header: {path}')
    frames = []
    for index in range(count):
        width, height, colors, reserved, x, y, length, offset = struct.unpack_from(
            '<BBBBHHII', data, 6 + index * 16
        )
        width, height = width or 256, height or 256
        if reserved or not (x < width and y < height):
            raise ValueError(f'Invalid hotspot: {path}')
        if offset < 6 + 16 * count or offset + length > len(data) or length < 40:
            raise ValueError(f'Invalid frame bounds: {path}')
        header_size, w, h, planes, bpp, compression = struct.unpack_from(
            '<IiiHHI', data, offset
        )
        if (header_size, w, h, planes, bpp, compression) != (40, width, height * 2, 1, 32, 0):
            raise ValueError(f'Unsupported frame: {path}')
        pixel_count = width * height * 4
        mask_stride = ((width + 31) // 32) * 4
        if length != 40 + pixel_count + mask_stride * height:
            raise ValueError(f'Invalid bitmap length: {path}')
        start = offset + 40
        pixels = data[start:start + pixel_count]
        mask = data[start + pixel_count:offset + length]
        for row in range(height):
            for col in range(width):
                transparent = pixels[(row * width + col) * 4 + 3] == 0
                masked = bool(mask[row * mask_stride + col // 8] & (0x80 >> (col % 8)))
                if transparent != masked:
                    raise ValueError(f'Inconsistent AND mask: {path}')
        image = Image.frombytes('RGBA', (width, height), pixels, 'raw', 'BGRA')
        frames.append(CursorFrame(image.transpose(Image.Transpose.FLIP_TOP_BOTTOM), (x, y)))
    return frames


def encode_dib(image: Image.Image) -> bytes:
    """Encode a 32-bit BGRA DIB with a DWORD-aligned, bottom-up AND mask."""
    width, height = image.size
    flipped = image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    pixels = flipped.tobytes('raw', 'BGRA')
    alpha = flipped.getchannel('A').tobytes()
    stride = ((width + 31) // 32) * 4
    mask = bytearray(stride * height)
    for y in range(height):
        for x in range(width):
            if alpha[y * width + x] == 0:
                mask[y * stride + x // 8] |= 0x80 >> (x % 8)
    header = struct.pack('<IiiHHIIiiII', 40, width, height * 2, 1, 32, 0, len(pixels), 0, 0, 0, 0)
    return header + pixels + mask


def write_cur(path: Path, images: list[Image.Image], hotspot: tuple[int, int], virtual_size: int = 128) -> None:
    """Write a multi-resolution static CUR; hotspot is in virtual coordinates."""
    header = struct.pack('<HHH', 0, 2, len(images))
    offset = 6 + 16 * len(images)
    entries, bodies = [], []
    for image in images:
        width, height = image.size
        body = encode_dib(image)
        x = min(width - 1, max(0, round((hotspot[0] + 0.5) * width / virtual_size - 0.5)))
        y = min(height - 1, max(0, round((hotspot[1] + 0.5) * height / virtual_size - 0.5)))
        entries.append(struct.pack('<BBBBHHII', width % 256, height % 256, 0, 0, x, y, len(body), offset))
        bodies.append(body)
        offset += len(body)
    path.write_bytes(header + b''.join(entries) + b''.join(bodies))
