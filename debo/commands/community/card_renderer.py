from __future__ import annotations
import io
import os
import asyncio
import aiohttp
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS_DIR = os.path.join(os.path.dirname(__file__), '../../fonts')
os.makedirs(FONTS_DIR, exist_ok=True)

WIDTH, HEIGHT = 920, 240
RADIUS = 24
PADDING = 28
AVATAR_SIZE = HEIGHT - PADDING * 2
BADGE_SIZE = 30
BADGE_GAP = 8
GUILD_PILL_HEIGHT = 26
GUILD_PILL_ICON_SIZE = 18
GUILD_PILL_PAD_X = 10
GUILD_PILL_GAP = 6
GUILD_PILL_RADIUS = 7

FONT_URL = 'https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-Bold.ttf'
FONT_PATH = os.path.join(FONTS_DIR, 'Poppins-Bold.ttf')

_font_cache: dict = {}
_http: aiohttp.ClientSession | None = None


def _get_session() -> aiohttp.ClientSession:
    global _http
    if _http is None or _http.closed:
        _http = aiohttp.ClientSession()
    return _http


async def _ensure_font():
    if not os.path.exists(FONT_PATH):
        try:
            async with _get_session().get(FONT_URL) as r:
                if r.status == 200:
                    with open(FONT_PATH, 'wb') as f:
                        f.write(await r.read())
        except Exception:
            pass


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    if size not in _font_cache:
        try:
            _font_cache[size] = ImageFont.truetype(FONT_PATH, size)
        except Exception:
            _font_cache[size] = ImageFont.load_default()
    return _font_cache[size]


async def _fetch_image(url: str) -> Image.Image | None:
    if not url:
        return None
    try:
        async with _get_session().get(url) as r:
            if r.status == 200:
                return Image.open(io.BytesIO(await r.read())).convert('RGBA')
    except Exception:
        pass
    return None


def _round_rect_mask(w: int, h: int, radius: int) -> Image.Image:
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([(0, 0), (w - 1, h - 1)], radius=radius, fill=255)
    return mask


def _circle_mask(size: int) -> Image.Image:
    mask = Image.new('L', (size, size), 0)
    ImageDraw.Draw(mask).ellipse([(0, 0), (size - 1, size - 1)], fill=255)
    return mask


def _cover_crop(img: Image.Image, w: int, h: int) -> Image.Image:
    src_ratio = img.width / img.height
    dst_ratio = w / h
    if src_ratio > dst_ratio:
        new_w = int(h * src_ratio)
        new_h = h
    else:
        new_w = w
        new_h = int(w / src_ratio)
    img = img.resize((new_w, new_h), Image.LANCZOS)
    x = (new_w - w) // 2
    y = (new_h - h) // 2
    return img.crop((x, y, x + w, y + h))


def _truncate(img: Image.Image, text: str, font, max_width: int) -> str:
    draw = ImageDraw.Draw(img)
    if draw.textlength(text, font=font) <= max_width:
        return text
    while len(text) > 1 and draw.textlength(text + '…', font=font) > max_width:
        text = text[:-1]
    return text + '…'


def _linear_gradient_h(w: int, h: int, stops: list[tuple[float, tuple]]) -> Image.Image:
    grad = Image.new('RGBA', (w, h))
    px = grad.load()
    for x in range(w):
        t = x / (w - 1)
        for i in range(len(stops) - 1):
            t0, c0 = stops[i]
            t1, c1 = stops[i + 1]
            if t0 <= t <= t1:
                f = (t - t0) / (t1 - t0)
                r = int(c0[0] + f * (c1[0] - c0[0]))
                g = int(c0[1] + f * (c1[1] - c0[1]))
                b = int(c0[2] + f * (c1[2] - c0[2]))
                a = int(c0[3] + f * (c1[3] - c0[3]))
                for y in range(h):
                    px[x, y] = (r, g, b, a)
                break
    return grad


def _linear_gradient_v(w: int, h: int, stops: list[tuple[float, tuple]]) -> Image.Image:
    grad = Image.new('RGBA', (w, h))
    px = grad.load()
    for y in range(h):
        t = y / (h - 1)
        for i in range(len(stops) - 1):
            t0, c0 = stops[i]
            t1, c1 = stops[i + 1]
            if t0 <= t <= t1:
                f = (t - t0) / (t1 - t0)
                r = int(c0[0] + f * (c1[0] - c0[0]))
                g = int(c0[1] + f * (c1[1] - c0[1]))
                b = int(c0[2] + f * (c1[2] - c0[2]))
                a = int(c0[3] + f * (c1[3] - c0[3]))
                for x in range(w):
                    px[x, y] = (r, g, b, a)
                break
    return grad


def _paint_background(card: Image.Image, bg_img: Image.Image | None, avatar: Image.Image | None, accent_hex: str | None):
    if bg_img:
        bg = _cover_crop(bg_img.convert('RGBA'), WIDTH, HEIGHT)
        blurred = bg.filter(ImageFilter.GaussianBlur(radius=2))
        dark = Image.new('RGBA', (WIDTH, HEIGHT), (0, 0, 0, 0))
        dark.putalpha(Image.eval(dark.split()[3], lambda _: int(255 * 0.30)))
        brightness_layer = Image.new('RGBA', (WIDTH, HEIGHT), (0, 0, 0, int(255 * 0.30)))
        card.paste(blurred, (0, 0))
        card.alpha_composite(brightness_layer)

        shade = _linear_gradient_h(WIDTH, HEIGHT, [
            (0.00, (0, 0, 0, int(255 * 0.66))),
            (0.36, (0, 0, 0, int(255 * 0.38))),
            (0.70, (0, 0, 0, int(255 * 0.28))),
            (1.00, (0, 0, 0, int(255 * 0.42))),
        ])
        card.alpha_composite(shade)

        top_glow = _linear_gradient_v(WIDTH, HEIGHT, [
            (0.00, (0, 0, 0, int(255 * 0.28))),
            (0.45, (0, 0, 0, int(255 * 0.08))),
            (1.00, (0, 0, 0, int(255 * 0.34))),
        ])
        card.alpha_composite(top_glow)
    else:
        if avatar:
            av_bg = _cover_crop(avatar.convert('RGBA'), WIDTH, HEIGHT)
            av_bg = av_bg.filter(ImageFilter.GaussianBlur(radius=48))
            dark_av = Image.new('RGBA', (WIDTH, HEIGHT), (0, 0, 0, int(255 * 0.62)))
            blended = Image.new('RGBA', (WIDTH, HEIGHT), (0, 0, 0, 0))
            blended.paste(av_bg, (0, 0))
            blended.putalpha(Image.eval(blended.split()[3], lambda p: int(p * 0.62)))
            card.alpha_composite(blended)

        base = Image.new('RGBA', (WIDTH, HEIGHT), (30, 31, 34, int(255 * 0.58)))
        card.alpha_composite(base)

        if accent_hex:
            try:
                h = accent_hex.lstrip('#')
                tint = Image.new('RGBA', (WIDTH, HEIGHT), (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 0x22))
                card.alpha_composite(tint)
            except Exception:
                pass


def _draw_shadow_text(card: Image.Image, pos: tuple, text: str, font, color: tuple, shadow_color: tuple = (0, 0, 0, 174), shadow_offset: tuple = (0, 2), shadow_blur: int = 3, anchor: str = 'ls'):
    sx, sy = pos[0] + shadow_offset[0], pos[1] + shadow_offset[1]
    shadow_layer = Image.new('RGBA', (WIDTH, HEIGHT), (0, 0, 0, 0))
    ImageDraw.Draw(shadow_layer).text((sx, sy), text, font=font, fill=shadow_color, anchor=anchor)
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=shadow_blur))
    card.alpha_composite(shadow_layer)
    ImageDraw.Draw(card).text(pos, text, font=font, fill=color, anchor=anchor)


def _draw_rounded_rect(img: Image.Image, x: int, y: int, w: int, h: int, radius: int, fill: tuple):
    layer = Image.new('RGBA', (WIDTH, HEIGHT), (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle([(x, y), (x + w, y + h)], radius=radius, fill=fill)
    img.alpha_composite(layer)


def _draw_foreground(card: Image.Image, avatar: Image.Image | None, display_name: str, username: str, badge_icons: list, guild_tag: dict | None):
    ax, ay = PADDING, PADDING

    if avatar:
        av = _cover_crop(avatar.convert('RGBA'), AVATAR_SIZE, AVATAR_SIZE)
        card.paste(av, (ax, ay), _circle_mask(AVATAR_SIZE))

    text_x = ax + AVATAR_SIZE + 28
    max_text_w = WIDTH - text_x - PADDING

    name_font = _font(40)
    handle_font = _font(22)
    pill_font = _font(14)

    pill_w = 0
    if guild_tag:
        tag_text_w = ImageDraw.Draw(Image.new('RGBA', (1, 1))).textlength(guild_tag['tag'], font=pill_font)
        icon_space = GUILD_PILL_ICON_SIZE + GUILD_PILL_GAP if guild_tag.get('icon') else 0
        pill_w = GUILD_PILL_PAD_X + icon_space + tag_text_w + GUILD_PILL_PAD_X

    name_available_w = max_text_w - (pill_w + 12 if pill_w else 0)
    safe_name = _truncate(card, display_name, name_font, max(100, name_available_w))
    rendered_name_w = ImageDraw.Draw(card).textlength(safe_name, font=name_font)

    _draw_shadow_text(card, (text_x, ay + 52), safe_name, name_font, (255, 255, 255, 255))

    if guild_tag and pill_w:
        bbox = name_font.getbbox('Ag')
        ascent = bbox[3]
        name_center_y = (ay + 52) - ascent / 2
        pill_x = int(text_x + rendered_name_w + 12)
        pill_y = int(name_center_y - GUILD_PILL_HEIGHT / 2)

        _draw_rounded_rect(card, pill_x, pill_y, int(pill_w), GUILD_PILL_HEIGHT, GUILD_PILL_RADIUS, (20, 21, 24, int(255 * 0.82)))

        stroke_layer = Image.new('RGBA', (WIDTH, HEIGHT), (0, 0, 0, 0))
        ImageDraw.Draw(stroke_layer).rounded_rectangle(
            [(pill_x + 1, pill_y + 1), (pill_x + int(pill_w) - 1, pill_y + GUILD_PILL_HEIGHT - 1)],
            radius=GUILD_PILL_RADIUS - 1,
            outline=(255, 255, 255, int(255 * 0.09)),
            width=1,
        )
        card.alpha_composite(stroke_layer)

        cursor = pill_x + GUILD_PILL_PAD_X
        if guild_tag.get('icon'):
            icon_y = pill_y + (GUILD_PILL_HEIGHT - GUILD_PILL_ICON_SIZE) // 2
            icon_img = guild_tag['icon'].convert('RGBA').resize((GUILD_PILL_ICON_SIZE, GUILD_PILL_ICON_SIZE), Image.LANCZOS)
            card.paste(icon_img, (cursor, icon_y), _round_rect_mask(GUILD_PILL_ICON_SIZE, GUILD_PILL_ICON_SIZE, 4))
            cursor += GUILD_PILL_ICON_SIZE + GUILD_PILL_GAP

        tag_y = pill_y + (GUILD_PILL_HEIGHT - pill_font.size) // 2
        ImageDraw.Draw(card).text((cursor, tag_y), guild_tag['tag'], font=pill_font, fill=(242, 243, 245, 255))

    handle = _truncate(card, f'@{username}', handle_font, max_text_w)
    _draw_shadow_text(card, (text_x, ay + 86), handle, handle_font, (255, 255, 255, int(255 * 0.68)))

    bx = text_x
    by = ay + 104

    if badge_icons:
        row_w = len(badge_icons) * BADGE_SIZE + (len(badge_icons) - 1) * BADGE_GAP
        glow_pad = 8
        glow = Image.new('RGBA', (WIDTH, HEIGHT), (0, 0, 0, 0))
        ImageDraw.Draw(glow).rounded_rectangle(
            [(text_x - glow_pad, by - glow_pad), (text_x - glow_pad + min(max_text_w, row_w) + glow_pad * 2, by - glow_pad + BADGE_SIZE + glow_pad * 2)],
            radius=12,
            fill=(0, 0, 0, int(255 * 0.3)),
        )
        glow = glow.filter(ImageFilter.GaussianBlur(radius=8))
        card.alpha_composite(glow)

    for icon in badge_icons:
        try:
            badge = icon.convert('RGBA').resize((BADGE_SIZE, BADGE_SIZE), Image.LANCZOS)
            card.paste(badge, (bx, by), _round_rect_mask(BADGE_SIZE, BADGE_SIZE, 7))
            bx += BADGE_SIZE + BADGE_GAP
        except Exception:
            pass


async def render_userinfo_card(
    avatar_url: str,
    banner_url: str | None,
    display_name: str,
    username: str,
    badge_urls: list[str],
    accent_hex: str | None = None,
    guild_tag: dict | None = None,
) -> bytes:
    await _ensure_font()

    async def _maybe(url):
        return await _fetch_image(url) if url else None

    avatar, banner = await asyncio.gather(_fetch_image(avatar_url), _maybe(banner_url))

    badge_icons = [img for img in [await _fetch_image(u) for u in badge_urls] if img]

    if guild_tag and guild_tag.get('icon_url'):
        guild_tag = {**guild_tag, 'icon': await _fetch_image(guild_tag['icon_url'])}

    card = Image.new('RGBA', (WIDTH, HEIGHT), (0, 0, 0, 0))
    _paint_background(card, banner, avatar, accent_hex)

    clipped = Image.new('RGBA', (WIDTH, HEIGHT), (0, 0, 0, 0))
    clipped.paste(card, mask=_round_rect_mask(WIDTH, HEIGHT, RADIUS))
    card = clipped

    _draw_foreground(card, avatar, display_name, username, badge_icons, guild_tag)

    out = io.BytesIO()
    card.convert('RGB').save(out, format='PNG', optimize=True)
    out.seek(0)
    return out.read()
