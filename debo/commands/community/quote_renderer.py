from __future__ import annotations
import io
import os
import math
import random
import asyncio
import aiohttp
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTS_DIR = os.path.join(os.path.dirname(__file__), '../../fonts')
os.makedirs(FONTS_DIR, exist_ok=True)

FONTS = {
    'rounded':   {'label': 'M PLUS Rounded',      'file': 'MPLUSRounded1c-Regular.ttf'},
    'inter':     {'label': 'Inter',                'file': 'Inter-Variable.ttf'},
    'poppins':   {'label': 'Poppins Bold',         'file': 'Poppins-Bold.ttf'},
    'mplus':     {'label': 'M PLUS Rounded Bold',  'file': 'MPLUSRounded1c-Bold.ttf'},
    'dela':      {'label': 'Dela Gothic One',      'file': 'DelaGothicOne-Regular.ttf'},
    'dotgothic': {'label': 'DotGothic16',          'file': 'DotGothic16-Regular.ttf'},
    'impact':    {'label': 'Impact',               'file': 'Impact.ttf'},
}

PANELS = {
    'black':     {'base': (0,   0,   0),   'is_light': False, 'text': (255,255,255), 'muted': (156,163,175)},
    'blackSoft': {'base': (13,  13,  15),  'is_light': False, 'text': (255,255,255), 'muted': (156,163,175)},
    'white':     {'base': (255,255,255),   'is_light': True,  'text': (17, 17, 17),  'muted': (107,114,128)},
    'misery':    {'base': (21,  10,  13),  'is_light': False, 'text': (255,255,255), 'muted': (201,138,154)},
    'silver':    {'base': (20,  22,  28),  'is_light': False, 'text': (255,255,255), 'muted': (154,167,187)},
    'warm':      {'base': (26,  18,  9),   'is_light': False, 'text': (255,255,255), 'muted': (207,159,110)},
}

FONT_SIZES = {
    'small':  {'quote': 44, 'author': 22, 'handle': 16},
    'medium': {'quote': 56, 'author': 26, 'handle': 18},
    'large':  {'quote': 64, 'author': 28, 'handle': 20},
}

_font_cache: dict = {}
_http: aiohttp.ClientSession | None = None


def _session() -> aiohttp.ClientSession:
    global _http
    if _http is None or _http.closed:
        _http = aiohttp.ClientSession()
    return _http


def _font(size: int, font_key: str = 'poppins') -> ImageFont.FreeTypeFont:
    cache_key = (font_key, size)
    if cache_key not in _font_cache:
        path = os.path.join(FONTS_DIR, FONTS.get(font_key, FONTS['poppins'])['file'])
        if not os.path.exists(path):
            path = os.path.join(FONTS_DIR, 'Poppins-Bold.ttf')
        try:
            _font_cache[cache_key] = ImageFont.truetype(path, size)
        except Exception:
            _font_cache[cache_key] = ImageFont.load_default()
    return _font_cache[cache_key]


async def _fetch_image(url: str) -> Image.Image | None:
    if not url:
        return None
    try:
        async with _session().get(url) as r:
            if r.status == 200:
                return Image.open(io.BytesIO(await r.read())).convert('RGBA')
    except Exception:
        pass
    return None


def _cover_crop(img: Image.Image, w: int, h: int) -> Image.Image:
    src_ratio = img.width / img.height
    dst_ratio = w / h
    if src_ratio > dst_ratio:
        new_h = h
        new_w = int(h * src_ratio)
    else:
        new_w = w
        new_h = int(w / src_ratio)
    img = img.resize((new_w, new_h), Image.LANCZOS)
    x = (new_w - w) // 2
    y = (new_h - h) // 2
    return img.crop((x, y, x + w, y + h))


def _flip_image(img: Image.Image) -> Image.Image:
    return img.transpose(Image.FLIP_LEFT_RIGHT)


def _grayscale(img: Image.Image) -> Image.Image:
    gray = img.convert('L').convert('RGBA')
    r, g, b, a = img.split()
    return Image.merge('RGBA', (gray.split()[0], gray.split()[0], gray.split()[0], a))


def _text_len(draw: ImageDraw.ImageDraw, text: str, font) -> float:
    return draw.textlength(text, font=font)


def _wrap(draw: ImageDraw.ImageDraw, text: str, font, max_w: int) -> list[str]:
    words = text.split(' ')
    lines, cur = [], ''
    for word in words:
        attempt = f'{cur} {word}'.strip()
        if _text_len(draw, attempt, font) <= max_w:
            cur = attempt
        else:
            if cur:
                lines.append(cur)
            if _text_len(draw, word, font) > max_w:
                chunk = ''
                for ch in word:
                    if _text_len(draw, chunk + ch, font) > max_w and chunk:
                        lines.append(chunk)
                        chunk = ch
                    else:
                        chunk += ch
                cur = chunk
            else:
                cur = word
    if cur:
        lines.append(cur)
    return lines


def _fit_text(draw: ImageDraw.ImageDraw, text: str, max_w: int, max_lines: int,
              start_size: int, min_size: int, font_key: str) -> tuple[list[str], int]:
    for size in range(start_size, min_size - 1, -2):
        f = _font(size, font_key)
        lines = _wrap(draw, text, f, max_w)
        if len(lines) <= max_lines:
            return lines, size
    f = _font(min_size, font_key)
    lines = _wrap(draw, text, f, max_w)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and _text_len(draw, last + '…', f) > max_w:
            last = last[:-1]
        lines[-1] = last + '…'
    return lines, min_size


def _ellipsize(draw: ImageDraw.ImageDraw, text: str, font, max_w: int) -> str:
    if _text_len(draw, text, font) <= max_w:
        return text
    while text and _text_len(draw, text + '…', font) > max_w:
        text = text[:-1]
    return text + '…'


def _random_hex() -> tuple[int, int, int]:
    v = random.randint(0, 0xFFFFFF)
    return ((v >> 16) & 0xFF, (v >> 8) & 0xFF, v & 0xFF)


def _is_light(rgb: tuple[int, int, int]) -> bool:
    return (0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]) / 255 > 0.6


def _round_rect_mask(w: int, h: int, r: int) -> Image.Image:
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([(0, 0), (w - 1, h - 1)], radius=r, fill=255)
    return mask


def _watermark(card: Image.Image, w: int, h: int, text: str, color: tuple, right: bool = True):
    draw = ImageDraw.Draw(card)
    f = _font(16, 'poppins')
    tw = draw.textlength(text, font=f)
    x = w - 24 - tw if right else 24
    draw.text((x, h - 36), text, font=f, fill=color)


def _render_gradient(avatar: Image.Image | None, opts: dict, panel: dict, font_key: str,
                     sizes: dict, mirrored: bool = False) -> Image.Image:
    W, H = 1200, 630
    FADE_END = 540
    FADE_WIDTH = 230
    FADE_CX = -1000
    COLUMN_LEFT = 512
    CENTER_X = (W - COLUMN_LEFT) // 2 if mirrored else (COLUMN_LEFT + W) // 2
    MAX_TW = 560
    SLANT = 0.21

    card = Image.new('RGBA', (W, H), panel['base'] + (255,))

    if avatar:
        av = avatar if not opts.get('grayscale') else _grayscale(avatar)
        av = _cover_crop(av.convert('RGBA'), H, H)
        if opts.get('flip') != mirrored:
            av = _flip_image(av)

        photo_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        if mirrored:
            photo_layer.paste(av, (W - H, 0))
        else:
            photo_layer.paste(av, (0, 0))

        if opts.get('curved_blend'):
            mask = Image.new('L', (W, H), 0)
            md = ImageDraw.Draw(mask)
            edge_x = (W - FADE_END + 60) if mirrored else (FADE_END - 60)
            md.rectangle([(W - edge_x if mirrored else 0, 0), (W - edge_x + H if mirrored else edge_x, H)], fill=255)
            photo_layer.putalpha(mask)
            blurred = photo_layer.filter(ImageFilter.GaussianBlur(35))
            card.alpha_composite(blurred)
        else:
            card.alpha_composite(photo_layer)
            br, bg, bb = panel['base']
            fade = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            fade_px = fade.load()
            fade_start = (W - FADE_END) if mirrored else (FADE_END - FADE_WIDTH)
            for x in range(W):
                dist_from_cx = abs(x - (FADE_CX if not mirrored else W - FADE_CX))
                outer = abs(FADE_END - FADE_CX)
                inner = outer - FADE_WIDTH
                if dist_from_cx >= outer:
                    a = 255
                elif dist_from_cx <= inner:
                    a = 0
                else:
                    t = (dist_from_cx - inner) / FADE_WIDTH
                    a = int(255 * t * t * (3 - 2 * t))
                for y in range(H):
                    fade_px[x, y] = (br, bg, bb, a)
            card.alpha_composite(fade)

    draw = ImageDraw.Draw(card)

    CLASSIC_FITS = [
        {'max_lines': 4, 'min_size': 36},
        {'max_lines': 6, 'min_size': 30},
        {'max_lines': 8, 'min_size': 24},
    ]
    quote_size = sizes['quote']
    quote_lines, q_sz = None, quote_size
    for fit in CLASSIC_FITS:
        lines, sz = _fit_text(draw, opts['quote'], MAX_TW, fit['max_lines'], quote_size, fit['min_size'], font_key)
        quote_lines, q_sz = lines, sz
        if len(lines) <= fit['max_lines'] and not (len(lines) == fit['max_lines'] and lines[-1].endswith('…')):
            break
        quote_size = fit['min_size'] - 2

    qf = _font(q_sz, font_key)
    af = _font(sizes['author'], font_key)
    hf = _font(sizes['handle'], font_key)
    line_h = int(q_sz * 1.45)
    after_quote_gap = int(q_sz * 0.6)
    after_name_gap = int(sizes['author'] * 1.4)

    total_h = (len(quote_lines) - 1) * line_h + q_sz + after_quote_gap + sizes['author'] + after_name_gap + sizes['handle']
    y = (H - total_h) // 2

    for i, line in enumerate(quote_lines):
        tw = draw.textlength(line, font=qf)
        draw.text((CENTER_X - tw // 2, y + i * line_h), line, font=qf, fill=opts['primary'])

    y += (len(quote_lines) - 1) * line_h + q_sz + after_quote_gap
    name_text = _ellipsize(draw, f'- {opts["display_name"]}', af, MAX_TW)
    ntw = draw.textlength(name_text, font=af)

    slant_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(slant_layer)
    sd.text((CENTER_X - ntw // 2, y), name_text, font=af, fill=opts['secondary'])
    slant_layer = slant_layer.transform(
        (W, H), Image.AFFINE, (1, SLANT, -SLANT * y, 0, 1, 0), resample=Image.BILINEAR
    )
    card.alpha_composite(slant_layer)

    y += sizes['author'] + after_name_gap
    handle_text = _ellipsize(draw, f'@{opts["username"]}', hf, MAX_TW)
    htw = draw.textlength(handle_text, font=hf)
    muted = panel['muted'] + (int(255 * (0.8 if panel['is_light'] else 0.45)),)
    draw.text((CENTER_X - htw // 2, y), handle_text, font=hf, fill=muted)

    if not opts.get('remove_watermark'):
        _watermark(card, W, H, opts.get('watermark_text', 'Quote'), panel['muted'] + (180,), right=not mirrored)

    return card.convert('RGB')


def _render_portrait(avatar: Image.Image | None, opts: dict, panel: dict, font_key: str, sizes: dict) -> Image.Image:
    W, H = 1080, 720
    PAD_LEFT = 90
    BOX_PAD_X, BOX_PAD_Y = 20, 10
    MARK_GAP = 16

    card = Image.new('RGBA', (W, H), panel['base'] + (255,))

    if avatar:
        av = avatar if not opts.get('grayscale') else _grayscale(avatar)
        av = _cover_crop(av.convert('RGBA'), W, H)
        if opts.get('flip'):
            av = _flip_image(av)
        card.paste(av, (0, 0))

    vignette = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vignette)
    for i in range(200):
        alpha = int(140 * (i / 200))
        vd.ellipse([(PAD_LEFT - i * 3, H - 40 - i * 3), (PAD_LEFT + i * 3, H - 40 + i * 3)], fill=(0, 0, 0, alpha))
    vignette = vignette.filter(ImageFilter.GaussianBlur(60))
    card.alpha_composite(vignette)

    box_color = opts['secondary']
    box_text_color = (17, 17, 17, 255) if _is_light(box_color[:3]) else (255, 255, 255, 255)
    name_color = opts['primary']

    draw = ImageDraw.Draw(card)
    mark_size = 64
    mf = _font(mark_size, font_key)
    mark_w = int(draw.textlength('"', font=mf))

    text_max_w = W - PAD_LEFT - mark_w - MARK_GAP - BOX_PAD_X * 2 - 60
    qf_size = sizes['quote'] - 8
    quote_lines, q_sz = _fit_text(draw, opts['quote'], text_max_w, 4, qf_size, 26, font_key)
    qf = _font(q_sz, font_key)

    box_h = q_sz + BOX_PAD_Y * 2
    line_gap = 10
    af = _font(sizes['author'], font_key)
    total_h = len(quote_lines) * (box_h + line_gap) - line_gap + sizes['author'] + 20
    cursor_y = H - total_h - 60
    text_x = PAD_LEFT + mark_w + MARK_GAP

    draw.text((PAD_LEFT, cursor_y + box_h // 2 + int(mark_size * 0.32)), '"', font=mf, fill=box_color + (255,) if len(box_color) == 3 else box_color)

    for line in quote_lines:
        lw = int(draw.textlength(line, font=qf))
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        bc = box_color if len(box_color) == 4 else box_color + (255,)
        ld.rounded_rectangle([(text_x, cursor_y), (text_x + lw + BOX_PAD_X * 2, cursor_y + box_h)], radius=4, fill=bc)
        card.alpha_composite(layer)
        draw = ImageDraw.Draw(card)
        draw.text((text_x + BOX_PAD_X, cursor_y + box_h // 2 + int(q_sz * 0.34)), line, font=qf, fill=box_text_color)
        cursor_y += box_h + line_gap

    cursor_y += 6
    nc = name_color if len(name_color) == 4 else name_color + (255,)
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).text((text_x + 2, cursor_y + sizes['author'] + 2), opts['display_name'].upper(), font=af, fill=(0, 0, 0, 178))
    card.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(3)))
    ImageDraw.Draw(card).text((text_x, cursor_y + sizes['author']), opts['display_name'].upper(), font=af, fill=nc)

    if not opts.get('remove_watermark'):
        _watermark(card, W, H, opts.get('watermark_text', 'Quote'), (255, 255, 255, 178))

    return card.convert('RGB')


async def render_quote_card(
    avatar_url: str,
    quote: str,
    display_name: str,
    username: str,
    template: str = 'gradient',
    panel_color: str = 'black',
    font: str = 'poppins',
    font_size: str = 'medium',
    text_color_mode: str = 'default',
    primary_color: tuple | None = None,
    secondary_color: tuple | None = None,
    flip: bool = False,
    grayscale: bool = False,
    curved_blend: bool = False,
    remove_watermark: bool = False,
    export_gif: bool = False,
    watermark_text: str = 'Quote',
) -> tuple[bytes, str]:
    panel = PANELS.get(panel_color, PANELS['black'])
    sizes = FONT_SIZES.get(font_size, FONT_SIZES['medium'])
    font_key = font if font in FONTS else 'poppins'

    primary = panel['text']
    secondary = (51, 51, 51) if panel['is_light'] else (255, 255, 255)
    if text_color_mode == 'randomise':
        primary = _random_hex()
        secondary = _random_hex()
    elif text_color_mode == 'custom':
        if primary_color:
            primary = primary_color
        if secondary_color:
            secondary = secondary_color

    avatar = await _fetch_image(avatar_url)

    opts = {
        'quote': quote,
        'display_name': display_name,
        'username': username,
        'flip': flip,
        'grayscale': grayscale,
        'curved_blend': curved_blend,
        'remove_watermark': remove_watermark,
        'watermark_text': watermark_text,
        'primary': primary + (255,) if len(primary) == 3 else primary,
        'secondary': secondary + (255,) if len(secondary) == 3 else secondary,
    }

    if template == 'portrait':
        img = _render_portrait(avatar, opts, panel, font_key, sizes)
    elif template == 'flip':
        img = _render_gradient(avatar, opts, panel, font_key, sizes, mirrored=True)
    else:
        img = _render_gradient(avatar, opts, panel, font_key, sizes, mirrored=False)

    if export_gif:
        frames = []
        for alpha in [*range(0, 256, 16), *range(255, -1, -16)]:
            frame = img.copy().convert('RGBA')
            overlay = Image.new('RGBA', frame.size, (0, 0, 0, 255 - alpha))
            frame.alpha_composite(overlay)
            frames.append(frame.convert('P', palette=Image.ADAPTIVE))
        buf = io.BytesIO()
        frames[0].save(buf, format='GIF', save_all=True, append_images=frames[1:], loop=0, duration=40)
        buf.seek(0)
        return buf.read(), 'gif'

    buf = io.BytesIO()
    img.save(buf, format='PNG', optimize=True)
    buf.seek(0)
    return buf.read(), 'png'
