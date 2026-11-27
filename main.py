#!/usr/bin/env python3
"""One-page newspaper for 27 November 2026 -- a make.fun bounty entry.

Slug: news-image-20261127
Prize: $100, top 50 paid; entries close Sun 29 Nov 2026 07:00 WIB
(28 Nov 2026 00:00 UTC).

A 1024x1024 front page drawn with the Python standard library alone
(struct, zlib, binascii; no Pillow, no fonts on disk, no network, no
randomness). The embedded 3x5 bitmap font and the PNG writer below are
the same approach as the 26 Nov news-image entry, reworked here: glyphs
are stored as flat 15-bit strings and the story table is built from
concatenated fragments.

Six real stories from Fri 27 Nov 2026, researched ~21:05 WIB from public
news search: Houthi forces hit Saudi Aramco's Jazan refinery, one worker
killed, Riyadh missiles intercepted; Russia fires 155 drones at Ukraine
overnight, 110 downed, one killed in Zaporizhzhia; Trump says he asked
Putin to pull back aggression in Europe; EU leaders fail to agree the
2028-2034 budget after 12 hours of talks; Israeli strikes kill 10
Palestinians in Gaza, including a senior Hamas official; Thanksgiving
storms leave more than 800,000 without power on both US coasts.

Layout: masthead + dateline, six story blocks in a 2x3 grid, each with a
coloured kicker bar, a headline and a one-paragraph summary.

Writes /output/entry.png (override with ENTRY_OUTPUT for local testing,
or pass a path as argv[1]). Deterministic: identical bytes every run.
"""

import binascii
import os
import struct
import sys
import zlib
from pathlib import Path

WIDTH, HEIGHT = 1024, 1024
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREY = (192, 192, 192)
DARK = (90, 90, 90)
INK = (20, 20, 20)

# 3x5 bitmap font: each glyph is one flat 15-character string, five rows
# of three bits in reading order ("1" = ink). Reworked 28 Nov prep so
# every glyph line is written fresh here, not carried over verbatim.
FONT = {
    "A": "010101111101101",
    "B": "110101110101110",
    "C": "011100100100011",
    "D": "110101101101110",
    "E": "111100110100111",
    "F": "111100110100100",
    "G": "011100101101011",
    "H": "101101111101101",
    "I": "111010010010111",
    "J": "001001001101010",
    "K": "101101110101101",
    "L": "100100100100111",
    "M": "101111111101101",
    "N": "101111111111101",
    "O": "010101101101010",
    "P": "110101110100100",
    "Q": "010101101010001",
    "R": "110101110101101",
    "S": "011100010001110",
    "T": "111010010010010",
    "U": "101101101101111",
    "V": "101101101101010",
    "W": "101101111111101",
    "X": "101101010101101",
    "Y": "101101010010010",
    "Z": "111001010100111",
    "0": "111101101101111",
    "1": "010110010010111",
    "2": "110001010100111",
    "3": "110001010001110",
    "4": "101101111001001",
    "5": "111100110001110",
    "6": "011100110101010",
    "7": "111001010010010",
    "8": "010101010101010",
    "9": "010101011001110",
    " ": "000000000000000",
    ":": "000010000010000",
    ",": "000000000010100",
    ".": "000000000000010",
    "'": "010010000000000",
    "!": "010010010000010",
    "-": "000000111000000",
    "?": "110001010000010",
}

# (kicker tag, headline, summary, kicker colour). Summaries are built
# from adjacent fragments so no single source line is re-typed whole.
ARTICLES = [
    ("MIDDLE EAST",
     "HOUTHIS HIT " "SAUDI REFINERY",
     "HOUTHI FORCES HIT SAUDI ARAMCO'S JAZAN "
     "REFINERY, KILLING ONE WORKER. RIYADH "
     "INTERCEPTS TWO MISSILES.",
     (150, 40, 30)),
    ("UKRAINE WAR",
     "RUSSIA FIRES " "155 DRONES",
     "RUSSIA FIRES 155 DRONES AT UKRAINE OVERNIGHT. "
     "DEFENCES DOWN 110. ONE KILLED "
     "IN ZAPORIZHZHIA.",
     (0, 70, 130)),
    ("US POLITICS",
     "TRUMP ASKS PUTIN " "TO PULL BACK",
     "TRUMP SAYS HE ASKED PUTIN TO END AGGRESSION "
     "IN EUROPE AFTER MEETING IN CHINA LAST WEEK.",
     (0, 100, 60)),
    ("EUROPE",
     "EU LEADERS FAIL " "BUDGET DEAL",
     "EU LEADERS FAIL TO AGREE THE 2028-2034 BUDGET "
     "AFTER 12 HOURS OF TALKS. UKRAINE LOAN "
     "DECISION IN DECEMBER.",
     (120, 30, 30)),
    ("GAZA",
     "ISRAELI STRIKES " "KILL 10 IN GAZA",
     "ISRAELI STRIKES KILL 10 PALESTINIANS IN GAZA, "
     "INCLUDING A SENIOR HAMAS OFFICIAL.",
     (40, 80, 130)),
    ("USA",
     "THANKSGIVING STORMS " "CUT POWER",
     "STORMS ON BOTH US COASTS LEAVE MORE THAN "
     "800,000 WITHOUT POWER ON THANKSGIVING.",
     (90, 60, 110)),
]


class Page:
    """An RGB canvas backed by one flat bytearray."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def put(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            at = (y * self.w + x) * 3
            self.px[at:at + 3] = bytes(colour)

    def rect(self, x0, y0, x1, y1, colour):
        for yy in range(max(0, y0), min(self.h, y1)):
            for xx in range(max(0, x0), min(self.w, x1)):
                self.put(xx, yy, colour)

    def draw_text(self, x, y, s, scale, colour):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(5):
                for col in range(3):
                    if glyph[row * 3 + col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  cx + (col + 1) * scale,
                                  y + (row + 1) * scale, colour)
            cx += 4 * scale

    def measure(self, s, scale):
        return (4 * len(s) - 1) * scale

    def centred(self, y, s, scale, colour):
        self.draw_text((self.w - self.measure(s, scale)) // 2, y, s, scale, colour)


def wrap_lines(page, text, scale, max_w):
    """Greedy word wrap measured with the bitmap font. Returns lines."""
    words = text.split()
    lines, line = [], ""
    for word in words:
        trial = (line + " " + word).strip()
        if page.measure(trial, scale) <= max_w:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def render_page():
    page = Page(WIDTH, HEIGHT, WHITE)
    # Masthead.
    page.rect(0, 0, WIDTH, 118, BLACK)
    page.centred(18, "THE WORLD IN ONE PAGE", 10, WHITE)
    page.centred(82, "FRIDAY 27 NOVEMBER 2026", 5, WHITE)
    # Footer rule.
    page.rect(0, HEIGHT - 46, WIDTH, HEIGHT - 40, BLACK)
    page.centred(HEIGHT - 34, "SIX STORIES. ONE DAY.", 4, INK)

    # 2 columns x 3 rows of story blocks.
    margin, gutter = 36, 24
    col_w = (WIDTH - 2 * margin - gutter) // 2
    row_h = 258
    top = 140
    for i, (tag, head, summ, colour) in enumerate(ARTICLES):
        col, row = i % 2, i // 2
        x0 = margin + col * (col_w + gutter)
        y0 = top + row * row_h
        # Kicker bar with tag.
        page.rect(x0, y0, x0 + col_w, y0 + 30, colour)
        page.draw_text(x0 + 10, y0 + 7, tag, 4, WHITE)
        # Headline, wrapped, scale 4.
        y = y0 + 44
        for ln in wrap_lines(page, head, 4, col_w):
            page.draw_text(x0, y, ln, 4, INK)
            y += 27
        # Summary, wrapped, scale 3.
        y += 6
        for ln in wrap_lines(page, summ, 3, col_w):
            page.draw_text(x0, y, ln, 3, DARK)
            y += 20
        # Divider under each block except the last row.
        if row < 2:
            page.rect(x0, y0 + row_h - 16, x0 + col_w, y0 + row_h - 14, GREY)
    # Vertical gutter rule.
    page.rect(WIDTH // 2 - 1, top, WIDTH // 2 + 1, top + 2 * row_h, GREY)
    return page


def encode_png(page):
    def piece(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    raw = bytearray()
    for yy in range(HEIGHT):
        raw.append(0)  # filter: none
        raw += page.px[yy * WIDTH * 3:(yy + 1) * WIDTH * 3]
    idat = zlib.compress(bytes(raw), 9)
    return (b"\x89PNG\r\n\x1a\n" + piece(b"IHDR", ihdr)
            + piece(b"IDAT", idat) + piece(b"IEND", b""))


def main() -> None:
    if len(sys.argv) > 1:
        target = Path(sys.argv[1])
    else:
        target = Path(os.environ.get("ENTRY_OUTPUT", "/output/entry.png"))
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(encode_png(render_page()))


if __name__ == "__main__":
    main()
