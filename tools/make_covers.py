"""Gera capas de demonstração para os jogos do catálogo.

Desenha um gradiente na cor do jogo com formas suaves e as iniciais,
e salva:
    covers/<slug>.png        -> capa 728x300 com cantos arredondados
    covers/<slug>_thumb.png  -> miniatura 88x88 com cantos arredondados

Uso:  python tools/make_covers.py
"""

from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import COVERS_DIR, load_games, slugify  # noqa: E402

FONT_DIR = Path("C:/Windows/Fonts")


def load_font(names, size):
    for name in names:
        path = FONT_DIR / name
        if path.exists():
            try:
                return ImageFont.truetype(str(path), size)
            except OSError:
                pass
    return ImageFont.load_default()


def hex_rgb(color):
    color = color.lstrip("#")
    return tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))


def mix(color, other, ratio):
    return tuple(round(a + (b - a) * ratio) for a, b in zip(color, other))


def make_cover(game, size=(728, 300)):
    base = hex_rgb(game.get("color", "#4f8cff"))
    top = mix(base, (255, 255, 255), 0.30)
    bottom = mix(base, (10, 16, 35), 0.45)

    grad = Image.linear_gradient("L").resize(size)
    cover = ImageOps.colorize(grad, black=bottom, white=top).convert("RGBA")

    overlay = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    w, h = size

    # formas decorativas
    d.ellipse([w - 260, -140, w + 120, 240], outline=(255, 255, 255, 46), width=3)
    d.ellipse([w - 210, 120, w + 60, 390], fill=(255, 255, 255, 24))
    d.ellipse([w - 90, -60, w + 40, 70], fill=(255, 255, 255, 30))
    d.polygon([(w * 0.45, h), (w * 0.75, 0), (w * 0.9, 0), (w * 0.6, h)],
              fill=(255, 255, 255, 16))

    cover = Image.alpha_composite(cover, overlay)

    draw = ImageDraw.Draw(cover)
    initials = "".join(wd[0] for wd in game["title"].split()[:2]).upper() or "?"
    big = load_font(["segoeuib.ttf", "arialbd.ttf"], 112)
    small = load_font(["segoeuisb.ttf", "segoeui.ttf", "arial.ttf"], 18)

    draw.text((60 + 3, h / 2 + 4), initials, font=big, anchor="lm",
              fill=(10, 16, 35, 70))
    draw.text((60, h / 2), initials, font=big, anchor="lm",
              fill=(255, 255, 255, 235))

    genre = (game.get("genre") or "").upper()
    if genre:
        tw = draw.textlength(genre, font=small)
        draw.rounded_rectangle([56, h - 62, 56 + tw + 28, h - 30], radius=16,
                               fill=(10, 16, 35, 70))
        draw.text((70, h - 46), genre, font=small, anchor="lm",
                  fill=(255, 255, 255, 235))
    return cover


def make_thumb(game, size=176):
    base = hex_rgb(game.get("color", "#4f8cff"))
    top = mix(base, (255, 255, 255), 0.30)
    bottom = mix(base, (10, 16, 35), 0.45)
    grad = Image.linear_gradient("L").resize((size, size))
    img = ImageOps.colorize(grad, black=bottom, white=top).convert("RGBA")

    d = ImageDraw.Draw(img)
    d.ellipse([size * 0.55, -size * 0.30, size * 1.25, size * 0.40],
              fill=(255, 255, 255, 26))
    initials = "".join(wd[0] for wd in game["title"].split()[:2]).upper() or "?"
    font = load_font(["segoeuib.ttf", "arialbd.ttf"], int(size * 0.40))
    d.text((size / 2, size / 2), initials, font=font, anchor="mm",
           fill=(255, 255, 255, 235))
    return img.resize((88, 88), Image.LANCZOS)


def rounded(image, radius):
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, image.width - 1, image.height - 1], radius=radius, fill=255)
    image.putalpha(mask)
    return image


def main():
    COVERS_DIR.mkdir(parents=True, exist_ok=True)
    games = load_games()
    for game in games:
        slug = slugify(game["title"])
        cover = make_cover(game)
        cover = rounded(cover, 32)
        cover.save(COVERS_DIR / f"{slug}.png")

        side = min(cover.width, cover.height)
        left = (cover.width - side) // 2
        thumb = make_thumb(game)
        thumb = rounded(thumb, 22)
        thumb.save(COVERS_DIR / f"{slug}_thumb.png")
        print(f"capa gerada: {slug}")


if __name__ == "__main__":
    main()
