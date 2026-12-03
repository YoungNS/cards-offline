"""生成 PWA 所需的 PNG 图标（192 / 512 / maskable 512）。"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "icons")
os.makedirs(OUT, exist_ok=True)

FONT_BOLD = "C:/Windows/Fonts/arialbd.ttf"
S = 1024  # 超采样画布，最终缩小以获得抗锯齿


def lerp(a, b, t):
    return int(a + (b - a) * t)


def gradient_bg(size, c1, c2):
    img = Image.new("RGB", (size, size))
    d = ImageDraw.Draw(img)
    for y in range(size):
        t = y / max(1, size - 1)
        # 对角线方向混合
        d.line([(0, y), (size, y)], fill=(lerp(c1[0], c2[0], t), lerp(c1[1], c2[1], t), lerp(c1[2], c2[2], t)))
    # 左上高光
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-size * 0.35, -size * 0.45, size * 0.75, size * 0.35), fill=(255, 255, 255, 46))
    glow = glow.filter(ImageFilter.GaussianBlur(size * 0.06))
    return Image.alpha_composite(img.convert("RGBA"), glow)


def person(d, cx, cy, scale, color):
    """简笔人形：头 + 身体 + 双臂。"""
    r = 0.13 * scale
    d.ellipse((cx - r, cy - 0.42 * scale, cx + r, cy - 0.42 * scale + 2 * r), fill=color)
    # 身体（梯形）
    d.polygon([
        (cx - 0.20 * scale, cy - 0.08 * scale),
        (cx + 0.20 * scale, cy - 0.08 * scale),
        (cx + 0.15 * scale, cy + 0.34 * scale),
        (cx - 0.15 * scale, cy + 0.34 * scale),
    ], fill=color)
    # 手臂
    d.line([(cx - 0.19 * scale, cy - 0.02 * scale), (cx - 0.30 * scale, cy + 0.20 * scale)], fill=color, width=int(0.075 * scale))
    d.line([(cx + 0.19 * scale, cy - 0.02 * scale), (cx + 0.30 * scale, cy + 0.20 * scale)], fill=color, width=int(0.075 * scale))
    # 腿
    d.line([(cx - 0.07 * scale, cy + 0.30 * scale), (cx - 0.10 * scale, cy + 0.52 * scale)], fill=color, width=int(0.085 * scale))
    d.line([(cx + 0.07 * scale, cy + 0.30 * scale), (cx + 0.10 * scale, cy + 0.52 * scale)], fill=color, width=int(0.085 * scale))


def draw_card(card_scale, rotate=-7):
    """绘制一张白色卡片（透明底），返回旋转后的图。"""
    cw = int(S * card_scale)
    ch = int(cw * 1.38)
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # 背后第二张卡片（错位、半透明）
    d.rounded_rectangle((S // 2 - cw // 2 + 26, S // 2 - ch // 2 - 18,
                         S // 2 + cw // 2 + 26, S // 2 + ch // 2 - 18),
                        radius=int(cw * 0.11), fill=(255, 255, 255, 70))

    # 主卡片
    d.rounded_rectangle((S // 2 - cw // 2, S // 2 - ch // 2,
                         S // 2 + cw // 2, S // 2 + ch // 2),
                        radius=int(cw * 0.11), fill=(255, 255, 255, 255),
                        outline=(255, 255, 255, 255), width=6)

    # 卡片内人形
    person(d, S // 2, S // 2 - ch * 0.08, ch * 0.58, (93, 76, 224, 255))

    # 卡片底部文字
    font = ImageFont.truetype(FONT_BOLD, int(cw * 0.115))
    text = "1 in 100B"
    box = d.textbbox((0, 0), text, font=font)
    tw = box[2] - box[0]
    d.text((S // 2 - tw / 2, S // 2 + ch * 0.33), text, font=font, fill=(70, 56, 170, 255))
    return layer.rotate(rotate, resample=Image.Resampling.BICUBIC)


def make(size, maskable=False):
    bg = gradient_bg(S, (109, 94, 252), (177, 92, 255))
    card = draw_card(0.44 if maskable else 0.50)
    img = Image.alpha_composite(bg, card)
    if not maskable:
        # 圆角外形
        mask = Image.new("L", (S, S), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, S - 1, S - 1), radius=int(S * 0.22), fill=255)
        out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        out.paste(img, (0, 0), mask)
        img = out
    img = img.resize((size, size), Image.Resampling.LANCZOS)
    img.convert("RGB").save(os.path.join(OUT, f"icon-{'maskable-' if maskable else ''}{size}.png"), optimize=True)


make(192)
make(512)
make(512, maskable=True)
print("生成完成:", os.listdir(OUT))
