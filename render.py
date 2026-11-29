#!/usr/bin/env python3
"""Draw a newspaper front page summing up Saturday 28 November 2026.

One image, 1024x1024, drawn with PIL and the DejaVu fonts already on
this machine. No network, no downloads, no timestamps anywhere in the
pixels: run it twice and the file comes out byte for byte the same.

    python3 render.py        # writes entry.png in this folder

The page: a masthead naming the day, one lead story, eight stories
in a two-by-four grid covering eight regions, and a short footer of
three more items. Every fact on it was checked against live news
reporting of 28 November 2026.
"""
import textwrap

from PIL import Image, ImageDraw, ImageFont

PAGE = 1024
EDGE = 48
PAPER = (255, 255, 255)
INK = (20, 20, 20)
RED = (178, 34, 34)
GREY = (96, 96, 96)
FAINT = (205, 205, 205)
BODY_GREY = (62, 62, 62)

FONTS = {
    "bold": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "plain": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "serif": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
}


def typeface(kind, size):
    return ImageFont.truetype(FONTS[kind], size)


def wrapped(draw, x, y, text, face, size, fill, width, leading, max_lines=None):
    """Draw wrapped lines starting at (x, y); return the y below them."""
    lines = textwrap.wrap(text, width)
    if max_lines is not None:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=typeface(face, size), fill=fill)
        y += leading
    return y


def rule(draw, y, x0, x1, weight=1, colour=FAINT):
    draw.line([(x0, y), (x1, y)], fill=colour, width=weight)


LEAD_KICKER = "UKRAINE WAR"
LEAD_HEAD = "A record night of drones over Russia"
LEAD_BODY = (
    "Russia said its air defences brought down 1,246 Ukrainian drones "
    "overnight, more than 400 of them bound for Moscow. Ukraine said "
    "Russia sent 162 drones, of which 141 were shot down or suppressed, "
    "and said it had proposed a Black Sea ceasefire so food exports can "
    "move. Moscow has not answered."
)

STORIES = [
    (
        "AFGHANISTAN",
        "School blast kills seven pupils in Kunar",
        "A blast at a depot holding mining explosives beside a school "
        "in Asadabad killed seven pupils and wounded up to 99 people.",
    ),
    (
        "SAUDI ARABIA",
        "Houthi missile aimed at Riyadh shot down",
        "Saudi defences destroyed a Houthi cruise missile headed for "
        "Riyadh, the third weapon aimed at the kingdom in three days.",
    ),
    (
        "GAZA",
        "Two MSF workers killed in Gaza City strike",
        "An Israeli strike killed two Médecins Sans Frontières "
        "staff outside a clinic, taking the number of its staff "
        "killed in Gaza to 17.",
    ),
    (
        "AUSTRALIA",
        "Conservatives win Victoria in a landslide",
        "Conservatives won a landslide in Victoria's state election, "
        "ending twelve years of Labor rule.",
    ),
    (
        "TAIWAN",
        "Taiwan votes as Chinese warplanes circle",
        "Taiwan held local elections and a referendum on nuclear "
        "power while China sent 33 warplanes and eight warships "
        "around the island.",
    ),
    (
        "GERMANY",
        "Germany passes record €556bn budget",
        "The Bundestag approved a record €556 billion budget for "
        "2027, 317 votes to 260, with €210.4 billion of new borrowing.",
    ),
    (
        "KENYA",
        "Cult leader convicted over 123 deaths",
        "A court in Mombasa convicted doomsday cult leader Paul "
        "Mackenzie of the manslaughter of 123 followers.",
    ),
    (
        "UNITED STATES",
        "Black Friday sales reach $13.1bn online",
        "Online spending in the US rose 11 percent to a record "
        "$13.1 billion on Black Friday, Adobe Analytics reported.",
    ),
]

FOOTER = (
    "SPAIN votes on Sunday in a snap general election, with the "
    "People's Party ahead in the polls  •  PERU: a helicopter "
    "crash in the VRAEM valley killed eight, leaving one survivor  "
    "•  ISRAEL: Netanyahu offers a unity government led by Eisenkot."
)


def main():
    page = Image.new("RGB", (PAGE, PAGE), PAPER)
    draw = ImageDraw.Draw(page)
    right = PAGE - EDGE

    # Masthead: the paper's name, then the day it sums up.
    draw.text((EDGE, 28), "THE WORLD IN ONE DAY",
              font=typeface("serif", 52), fill=INK)
    draw.text((EDGE, 94), "SATURDAY 28 NOVEMBER 2026",
              font=typeface("bold", 26), fill=RED)
    rule(draw, 134, EDGE, right, weight=3, colour=INK)
    rule(draw, 140, EDGE, right, weight=1, colour=INK)

    # Lead story, full width.
    y = 158
    draw.text((EDGE, y), LEAD_KICKER, font=typeface("bold", 20), fill=RED)
    draw.text((EDGE, y + 26), LEAD_HEAD, font=typeface("serif", 34), fill=INK)
    y = wrapped(draw, EDGE, y + 74, LEAD_BODY, "plain", 19, INK, 76, 26)
    y += 12
    rule(draw, y, EDGE, right)
    y += 16

    # Eight stories, two columns by four rows.
    col = (PAGE - 2 * EDGE - 28) // 2
    row_h = 140
    for i, (kicker, head, body) in enumerate(STORIES):
        cx = EDGE + (i % 2) * (col + 28)
        cy = y + (i // 2) * row_h
        draw.text((cx, cy), kicker, font=typeface("bold", 16), fill=RED)
        cy = wrapped(draw, cx, cy + 22, head, "bold", 21, INK, 28, 25)
        wrapped(draw, cx, cy + 4, body, "plain", 15, BODY_GREY, 46, 19, 3)
        if i % 2 == 0:
            draw.line([(cx + col + 14, y + (i // 2) * row_h),
                       (cx + col + 14, y + (i // 2) * row_h + row_h - 18)],
                      fill=FAINT, width=1)

    # Footer: three more items from the same day.
    y = y + 4 * row_h + 4
    rule(draw, y, EDGE, right, weight=2, colour=INK)
    y += 12
    draw.text((EDGE, y), "ALSO TODAY", font=typeface("bold", 18), fill=RED)
    wrapped(draw, EDGE, y + 26, FOOTER, "plain", 15, GREY, 92, 20)

    page.save("entry.png", optimize=True)
    print("saved entry.png")


if __name__ == "__main__":
    main()
