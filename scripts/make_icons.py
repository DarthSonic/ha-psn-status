"""Draw the integration's brand icons (an own, neutral design; no third-party logos).

    python scripts/make_icons.py

Needs Pillow. Writes icon.png (256 px) and icon@2x.png (512 px) to the brand folder.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

BRAND = Path(__file__).parent.parent / "custom_components" / "psn_status" / "brand"
TOP = (79, 70, 229)  # indigo
BOTTOM = (15, 23, 42)  # near black
PAPER = (255, 255, 255)
DARK = (15, 23, 42)
LINES = (199, 210, 254)
GOOD = (74, 222, 128)


def draw(size: int) -> Image.Image:
    """A globe with a pulse line across it, and a tick for "in operation"."""
    scale = 4  # draw large, then shrink for smooth edges
    s = size * scale
    gradient = Image.new("RGB", (1, s))
    for y in range(s):
        t = y / (s - 1)
        gradient.putpixel(
            (0, y), tuple(round(a + (b - a) * t) for a, b in zip(TOP, BOTTOM, strict=True))
        )
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, s - 1, s - 1), radius=s * 0.22, fill=255)
    image = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    image.paste(gradient.resize((s, s)), (0, 0), mask)

    d = ImageDraw.Draw(image)
    u = s / 100  # one percent of the icon

    def line(points: list[tuple[float, float]], width: float, fill: object) -> None:
        scaled = [(x * u, y * u) for x, y in points]
        d.line(scaled, fill=fill, width=round(width * u), joint="curve")
        radius = width * u / 2
        for x, y in (scaled[0], scaled[-1]):  # round ends
            d.ellipse((x - radius, y - radius, x + radius, y + radius), fill=fill)

    # The globe of a network: a disc with its meridian and two parallels.
    d.ellipse((13 * u, 11 * u, 81 * u, 79 * u), fill=PAPER)
    d.ellipse((31 * u, 11 * u, 63 * u, 79 * u), outline=LINES, width=round(3 * u))
    line([(21, 29), (73, 29)], 3, LINES)
    line([(21, 61), (73, 61)], 3, LINES)
    # The pulse across it.
    d.rectangle((16 * u, 38 * u, 78 * u, 52 * u), fill=PAPER)
    line([(19, 45), (34, 45), (41, 33), (51, 57), (58, 45), (75, 45)], 4.5, DARK)
    # The tick, on a disc that sets it apart from the globe.
    d.ellipse((59 * u, 57 * u, 95 * u, 93 * u), fill=DARK)
    d.ellipse((62 * u, 60 * u, 92 * u, 90 * u), fill=GOOD)
    line([(70, 75.5), (75.5, 81), (84.5, 70)], 4.5, DARK)

    return image.resize((size, size), Image.Resampling.LANCZOS)


def main() -> None:
    """Write both sizes."""
    BRAND.mkdir(parents=True, exist_ok=True)
    draw(256).save(BRAND / "icon.png")
    draw(512).save(BRAND / "icon@2x.png")
    print(f"icons written to {BRAND}")


if __name__ == "__main__":
    main()
