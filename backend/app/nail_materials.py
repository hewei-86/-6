from functools import lru_cache
from math import cos, pi, sin
from random import Random

from PIL import Image, ImageChops, ImageDraw, ImageFilter


MATERIAL_NAMES = {
    "shell-flakes": "裸粉碎贝母",
    "champagne-flakes": "香槟彩虹闪粉",
    "ice-silver": "冰晶银蓝",
    "pearl-satin": "奶白珍珠缎光",
}
TEXTURE_SIZE = (232, 424)


def _clouds(rng: Random, ink: tuple[int, int, int], strength: int, scale: int) -> Image.Image:
    field = Image.new("L", (scale, scale * 2))
    field.putdata([rng.randrange(strength + 1) for _ in range(scale * scale * 2)])
    cloud = Image.new("RGBA", TEXTURE_SIZE, (*ink, 0))
    cloud.putalpha(field.resize(TEXTURE_SIZE, Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(3)))
    return cloud


def _chip(rng: Random, x: float, y: float, size: float, height: float, sides: int) -> list[tuple[float, float]]:
    turn = rng.uniform(0, 2 * pi)
    points = []
    for i in range(sides):
        angle = turn + (i + rng.uniform(-.2, .2)) * 2 * pi / sides
        edge = rng.uniform(.62, 1.15)
        points.append((x + size * edge * cos(angle), y + height * edge * sin(angle)))
    return points


def _dust(draw: ImageDraw.ImageDraw, rng: Random, count: int, radius: float, colors: tuple) -> None:
    width, height = TEXTURE_SIZE
    for _ in range(count):
        x, y = rng.uniform(0, width), rng.uniform(0, height)
        r = radius * rng.uniform(.32, 1)
        draw.ellipse((x-r, y-r, x+r, y+r), fill=rng.choice(colors))


def _shell(rng: Random) -> Image.Image:
    texture = _clouds(rng, (128, 76, 94), 62, 9)
    texture.alpha_composite(_clouds(rng, (255, 232, 222), 145, 7))
    width, height = TEXTURE_SIZE
    palette = ((255, 248, 241), (254, 228, 218), (233, 225, 243), (215, 233, 233), (228, 180, 164))
    for _ in range(64):
        x, y = rng.randrange(width), rng.randrange(height)
        rx, ry = rng.uniform(9, 37), rng.uniform(11, 48)
        edge = _chip(rng, x, y, rx, ry, rng.randint(5, 8))
        points = []
        for i, (a, b) in enumerate(edge):
            c, d = edge[(i + 1) % len(edge)]
            bend = rng.uniform(.63, 1.14)
            points.extend(((a, b), (x + ((a + c) / 2 - x) * bend, y + ((b + d) / 2 - y) * bend)))
        chip = Image.new("RGBA", TEXTURE_SIZE)
        draw = ImageDraw.Draw(chip)
        satin = rng.choice(palette)
        draw.polygon([(a + 1.6, b + 2.4) for a, b in points], fill=(135, 86, 92, rng.randint(23, 60)))
        draw.polygon(points, fill=(*satin, rng.randint(50, 143)))

        reflection = Image.new("RGBA", TEXTURE_SIZE)
        reflect = ImageDraw.Draw(reflection)
        tilt = rng.uniform(-.85, .85)
        for _ in range(rng.randint(4, 9)):
            y0 = y + ry * rng.uniform(-1, 1)
            bend = ry * rng.uniform(-.3, .3)
            sweep = [(x + rx * t, y0 + ry * tilt * t + bend * sin(t * pi)) for t in (-1.4, -.75, -.3, .2, .7, 1.4)]
            tone = rng.choice((*palette, (255, 255, 248), (255, 255, 250)))
            reflect.line(sweep, fill=(*tone, rng.randint(45, 168)), width=rng.randint(2, 11), joint="curve")
        reflection = reflection.filter(ImageFilter.GaussianBlur(.75))
        inside = Image.new("L", TEXTURE_SIZE)
        ImageDraw.Draw(inside).polygon(points, fill=255)
        reflection.putalpha(ImageChops.multiply(reflection.getchannel("A"), inside))
        chip.alpha_composite(reflection)
        draw = ImageDraw.Draw(chip)
        for _ in range(rng.randint(1, 3)):
            a = rng.randint(0, len(points) - 2)
            draw.line((points[a], points[a + 1]), fill=(255, 250, 244, rng.randint(72, 171)), width=rng.choice((1, 2)))
        texture.alpha_composite(chip)
    grain = Image.new("RGBA", TEXTURE_SIZE)
    _dust(ImageDraw.Draw(grain), rng, 460, 1.65, ((255, 255, 248, 124), (255, 245, 230, 170), (193, 137, 125, 70)))
    texture.alpha_composite(grain)
    return texture


def _champagne(rng: Random) -> Image.Image:
    texture = _clouds(rng, (131, 79, 86), 77, 13)
    shimmer = Image.new("RGBA", TEXTURE_SIZE)
    draw = ImageDraw.Draw(shimmer)
    _dust(draw, rng, 3100, 2, ((111, 67, 69, 99), (243, 171, 139, 178), (255, 223, 172, 215), (255, 252, 226, 229)))
    width, height = TEXTURE_SIZE
    metals = ((235, 170, 143), (255, 219, 175), (222, 166, 188), (247, 186, 137), (254, 249, 234))
    colors = ((220, 198, 249), (203, 230, 255), (194, 248, 237), (250, 193, 232), (255, 244, 178), (255, 255, 250))
    for count, low, high in ((580, 1.5, 4.3), (145, 3.5, 8.5), (28, 6.0, 13.0)):
        for _ in range(count):
            x, y = rng.uniform(0, width), rng.uniform(0, height)
            r = rng.uniform(low, high)
            points = _chip(rng, x, y, r, r * rng.uniform(.58, 1.25), rng.randint(4, 7))
            draw.polygon([(a + .9, b + 1.3) for a, b in points], fill=(118, 70, 66, 150))
            color = rng.choice(colors if high >= 8 and rng.random() < .63 else metals)
            draw.polygon(points, fill=(*color, rng.randint(158, 248)))
            draw.polygon([(x, y), points[0], points[1]], fill=(255, 253, 248, rng.randint(162, 253)))
            if r > 5:
                draw.line((points[0], points[1]), fill=(255, 255, 255, 235), width=1)
    texture.alpha_composite(shimmer)
    return texture


def _fine_shimmer(rng: Random, satin: bool) -> Image.Image:
    texture = _clouds(rng, (243, 227, 242) if satin else (212, 245, 255), 48 if satin else 95, 6)
    shimmer = Image.new("RGBA", TEXTURE_SIZE)
    draw = ImageDraw.Draw(shimmer)
    if satin:
        _dust(draw, rng, 4600, 1.17, ((255, 251, 242, 127), (243, 217, 231, 110), (163, 141, 155, 77)))
    else:
        _dust(draw, rng, 3250, 1.55, ((225, 243, 252, 179), (247, 254, 255, 215), (74, 122, 152, 135)))
        _dust(draw, rng, 215, 2.25, ((255, 255, 255, 236), (226, 244, 255, 192)))
    texture.alpha_composite(shimmer)
    return texture


@lru_cache(maxsize=len(MATERIAL_NAMES))
def nail_texture(material: str) -> Image.Image:
    if material == "shell-flakes":
        return _shell(Random(262))
    if material == "champagne-flakes":
        return _champagne(Random(137))
    return _fine_shimmer(Random(421), satin=material == "pearl-satin")
