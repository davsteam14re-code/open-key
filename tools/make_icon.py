"""Gera o app.ico do Open Key.

Uso:  python tools/make_icon.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = Path("C:/Windows/Fonts")


def load_font(size):
    for name in ["segoeuib.ttf", "arialbd.ttf"]:
        path = FONT_DIR / name
        if path.exists():
            try:
                return ImageFont.truetype(str(path), size)
            except OSError:
                pass
    return ImageFont.load_default()


def make(size=256):
    top = (124, 170, 255)
    bottom = (38, 74, 160)
    grad = Image.linear_gradient("L").resize((size, size))
    img = ImageOps.colorize(grad, black=bottom, white=top).convert("RGBA")

    d = ImageDraw.Draw(img)
    d.ellipse([size * 0.55, -size * 0.25, size * 1.2, size * 0.4],
              fill=(255, 255, 255, 28))
    font = load_font(int(size * 0.42))
    d.text((size / 2, size / 2 - size * 0.02), "OK", font=font, anchor="mm",
           fill=(255, 255, 255, 240))

    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, size - 1, size - 1], radius=int(size * 0.22), fill=255)
    img.putalpha(mask)
    return img


def main():
    img = make(256)
    img.save(ROOT / "app.ico",
             sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64),
                    (128, 128), (256, 256)])
    print("app.ico gerado")


if __name__ == "__main__":
    main()
