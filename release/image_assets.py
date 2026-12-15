"""Bounded structural checks for explicitly reviewed static RGB/RGBA PNGs.

This is not pixel-content DLP, semantic review, authentication or a renderer.
"""
import struct
import re
import zlib

MAX_BYTES = 5 * 1024 * 1024
MAX_PIXELS = 16_000_000
MAX_CHUNKS = 1024
MAX_METADATA_BYTES = 256 * 1024
CHUNKS = {b'IHDR', b'IDAT', b'IEND', b'caBX'}


def metadata_views(content):
    """Bounded common text views; not an arbitrary embedded-format decoder."""
    views = {content.decode('utf-8', errors='ignore')}
    if b'\x00' in content or content.startswith((b'\xff\xfe', b'\xfe\xff')):
        for encoding in ('utf-16', 'utf-16-le', 'utf-16-be'):
            try:
                views.add(content.decode(encoding))
            except UnicodeError:
                pass
    escapes = re.compile(r'\\(?:u([0-9a-fA-F]{4})|x([0-9a-fA-F]{2})|(["\\/nrtbf]))')
    controls = {'n': '\n', 'r': '\r', 't': '\t', 'b': '\b', 'f': '\f'}
    def decoded(match):
        if match[1] or match[2]:
            return chr(int(match[1] or match[2], 16))
        return controls.get(match[3], match[3])
    for text in tuple(views):
        for _ in range(4):
            normalized = escapes.sub(decoded, text)
            if normalized == text:
                break
            views.add(normalized)
            text = normalized
    return views


def inspect_png(data, width, height, patterns):
    if len(data) > MAX_BYTES or data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('Invalid PNG signature or size')
    offset, seen, compressed, metadata, ended = 8, [], [], [], False
    idat_started, metadata_bytes = False, 0
    while offset < len(data):
        if len(seen) >= MAX_CHUNKS:
            raise ValueError('PNG chunk-count budget exceeded')
        if offset + 12 > len(data):
            raise ValueError('Truncated PNG chunk')
        length = struct.unpack('>I', data[offset:offset + 4])[0]
        kind = data[offset + 4:offset + 8]
        end = offset + 12 + length
        if end > len(data) or kind not in CHUNKS:
            raise ValueError('Unapproved or truncated PNG chunk')
        content = data[offset + 8:end - 4]
        if zlib.crc32(kind + content) & 0xffffffff != struct.unpack('>I', data[end - 4:end])[0]:
            raise ValueError('PNG chunk checksum mismatch')
        if not seen and kind != b'IHDR':
            raise ValueError('PNG must start with IHDR')
        if kind == b'IHDR':
            if seen or length != 13:
                raise ValueError('Invalid PNG header')
            w, h, depth, color, compression, filtering, interlace = struct.unpack('>IIBBBBB', content)
            if ((w, h) != (width, height) or not 0 < w <= 8192 or not 0 < h <= 8192
                    or w * h > MAX_PIXELS or depth != 8 or color not in (2, 6)
                    or (compression, filtering, interlace) != (0, 0, 0)):
                raise ValueError('Unsupported or mismatched PNG dimensions/format')
            stride = 1 + w * (3 if color == 2 else 4)
        elif kind == b'IDAT':
            if idat_started and seen[-1] != b'IDAT':
                raise ValueError('PNG IDAT chunks must be consecutive')
            idat_started = True
            compressed.append(content)
        elif kind == b'IEND':
            if length or not compressed or end != len(data):
                raise ValueError('Invalid PNG end or appended content')
            ended = True
        else:
            metadata_bytes += length
            if metadata_bytes > MAX_METADATA_BYTES:
                raise ValueError('PNG provenance metadata budget exceeded')
            metadata.append(content)
        seen.append(kind)
        offset = end
    if not ended:
        raise ValueError('Missing PNG end')
    try:
        decoder = zlib.decompressobj()
        raster = decoder.decompress(b''.join(compressed), stride * height + 1)
    except zlib.error as exc:
        raise ValueError('Invalid PNG compression') from exc
    if (len(raster) != stride * height or not decoder.eof or decoder.unused_data
            or decoder.unconsumed_tail or any(raster[i] > 4 for i in range(0, len(raster), stride))):
        raise ValueError('Invalid or excessive PNG raster')
    for content in metadata:
        if any(re.search(pattern, text) for text in metadata_views(content) for pattern in patterns.values()):
            raise ValueError('PNG metadata requires privacy review')
    return {'width': width, 'height': height, 'chunks': [v.decode('ascii') for v in seen]}
