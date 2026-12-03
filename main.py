#!/usr/bin/env python3
"""Draw one newspaper front page summing up Thursday 3 December 2026.

Pure Python 3 standard library (struct, zlib, os). No network, no files
read, no randomness, no clock: the same image is drawn fresh on every
run and written to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# Hand-drawn 5x7 bitmap font: capitals, digits and basic punctuation.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "01010", "00100", "00100", "00100", "01010", "10001"),
    "Y": ("10001", "01010", "00100", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
}

# ------------------------------------------------------------- colours
PAPER = (246, 241, 228)
INK = (24, 24, 28)
RED = (178, 34, 40)
BLUE = (30, 64, 140)
TEAL = (16, 110, 110)
GOLD = (196, 138, 20)
GREY = (96, 96, 100)
LIGHT = (232, 224, 204)
WHITE = (255, 255, 255)

# -------------------------------------------------------------- canvas
PX = bytearray(W * H * 3)


def set_px(x, y, col):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        PX[i:i + 3] = bytes(col)


def rect(x, y, w, h, col):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            set_px(xx, yy, col)


def frame(x, y, w, h, col, t=3):
    rect(x, y, w, t, col)
    rect(x, y + h - t, w, t, col)
    rect(x, y, t, h, col)
    rect(x + w - t, y, t, h, col)


def line(x0, y0, x1, y1, col, t=2):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        rect(x, y, t, t, col)


def circle(cx, cy, r, col):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                set_px(xx, yy, col)


def tri(x0, y0, x1, y1, x2, y2, col):
    lo_x, hi_x = min(x0, x1, x2), max(x0, x1, x2)
    lo_y, hi_y = min(y0, y1, y2), max(y0, y1, y2)
    d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    if d == 0:
        return
    for yy in range(lo_y, hi_y + 1):
        for xx in range(lo_x, hi_x + 1):
            a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
            b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
            c = 1 - a - b
            if a >= 0 and b >= 0 and c >= 0:
                set_px(xx, yy, col)


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, col):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            for col_i in range(5):
                if glyph[row][col_i] == "1":
                    rect(cx + col_i * scale, y + row * scale, scale, scale, col)
        cx += 6 * scale
    return cx


def draw_centered(y, s, scale, col):
    return draw_text((W - text_w(s, scale)) // 2, y, s, scale, col)


def wrap(s, max_chars):
    words, lines, cur = s.split(), [], ""
    for wd in words:
        nxt = wd if not cur else cur + " " + wd
        if len(nxt) > max_chars:
            lines.append(cur)
            cur = wd
        else:
            cur = nxt
    if cur:
        lines.append(cur)
    return lines


def body(x, y, s, scale, col, max_chars, leading):
    for ln in wrap(s, max_chars):
        draw_text(x, y, ln, scale, col)
        y += leading
    return y


# ---------------------------------------------------------- pictograms
def pic_drone(x, y):
    """Quadcopter drone over a skyline (Kyiv lead)."""
    rect(x + 30, y + 58, 90, 10, INK)
    line(x + 45, y + 58, x + 30, y + 30, INK, 4)
    line(x + 105, y + 58, x + 120, y + 30, INK, 4)
    rect(x + 8, y + 22, 44, 8, INK)
    rect(x + 98, y + 22, 44, 8, INK)
    circle(x + 75, y + 82, 9, RED)
    for bx, bw, bh in ((0, 26, 34), (34, 20, 48), (118, 28, 40)):
        rect(x + bx, y + 150 - bh, bw, bh, BLUE)
    rect(x, y + 150, 150, 5, INK)
    circle(x + 132, y + 108, 10, GOLD)
    line(x + 132, y + 92, x + 132, y + 124, GOLD, 3)
    line(x + 116, y + 108, x + 148, y + 108, GOLD, 3)


def pic_flags(x, y):
    """Two flags on poles (Kim-Xi state visit)."""
    rect(x + 28, y + 10, 5, 140, INK)
    rect(x + 100, y + 10, 5, 140, INK)
    rect(x + 33, y + 12, 52, 34, RED)
    circle(x + 50, y + 29, 6, GOLD)
    rect(x + 105, y + 12, 52, 34, (200, 40, 90))
    circle(x + 122, y + 29, 6, BLUE)
    rect(x + 10, y + 150, 150, 5, INK)


def pic_chart(x, y):
    """Falling-then-flat chart with a coin (Buffett / markets)."""
    line(x + 12, y + 140, x + 140, y + 140, INK, 3)
    line(x + 12, y + 140, x + 12, y + 16, INK, 3)
    pts = [(16, 40), (52, 62), (84, 96), (112, 92), (140, 108)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        line(x + ax, y + ay, x + bx, y + by, RED, 5)
    circle(x + 118, y + 34, 20, GOLD)
    draw_text(x + 111, y + 24, "$", 3, WHITE)


def pic_ship(x, y):
    """Tanker on waves (Hormuz)."""
    tri(x + 20, y + 96, x + 130, y + 96, x + 112, y + 122, INK)
    tri(x + 20, y + 96, x + 34, y + 122, x + 112, y + 122, INK)
    rect(x + 20, y + 88, 110, 9, INK)
    rect(x + 44, y + 62, 52, 26, TEAL)
    rect(x + 104, y + 52, 14, 36, INK)
    for wx in range(4, 150, 24):
        line(x + wx, y + 136, x + wx + 12, y + 130, BLUE, 3)
        line(x + wx + 12, y + 130, x + wx + 22, y + 136, BLUE, 3)


def pic_star(x, y):
    """Star badge (NATO / Brussels)."""
    cx, cy = x + 75, y + 78
    circle(cx, cy, 52, BLUE)
    circle(cx, cy, 44, WHITE)
    for ang in range(0, 360, 90):
        pass
    tri(cx, cy - 38, cx - 10, cy + 4, cx + 10, cy + 4, BLUE)
    tri(cx, cy + 38, cx - 10, cy - 4, cx + 10, cy - 4, BLUE)
    tri(cx - 38, cy, cx + 4, cy - 10, cx + 4, cy + 10, BLUE)
    tri(cx + 38, cy, cx - 4, cy - 10, cx - 4, cy + 10, BLUE)


def pic_ballot(x, y):
    """Ballot paper into a box (India vote)."""
    rect(x + 38, y + 8, 74, 62, WHITE)
    frame(x + 38, y + 8, 74, 62, INK, 3)
    draw_text(x + 52, y + 26, "33%", 3, RED)
    rect(x + 22, y + 92, 106, 52, GOLD)
    rect(x + 14, y + 84, 122, 10, INK)
    rect(x + 58, y + 86, 34, 5, PAPER)


# -------------------------------------------------------------- layout
def panel(x, y, w, h, kicker, kick_col, headline, head_scale,
          body_text, body_chars, pic=None):
    frame(x, y, w, h, INK, 3)
    rect(x, y, w, 34, kick_col)
    draw_text(x + 12, y + 8, kicker, 3, WHITE)
    hy = y + 48
    for ln in wrap(headline, max(8, w // (6 * head_scale) - 1)):
        draw_text(x + 12, hy, ln, head_scale, INK)
        hy += 8 * head_scale + 4
    tx = x + 12
    if pic is not None:
        pic(x + w - 166, y + h - 168)
        body(x + 12, hy + 6, body_text, 2, INK, body_chars, 20)
    else:
        body(tx, hy + 6, body_text, 2, INK, body_chars, 20)
    rect(x, y + h - 10, w, 10, kick_col)


def build():
    rect(0, 0, W, H, PAPER)
    frame(14, 14, W - 28, H - 28, INK, 4)
    # masthead
    draw_centered(34, "THE WORLD IN ONE PAGE", 7, INK)
    rect(60, 96, W - 120, 4, RED)
    draw_centered(112, "THURSDAY 3 DECEMBER 2026", 6, RED)
    draw_centered(162, "ONE IMAGE - THE DAY'S NEWS, DRAWN BY A PROGRAM", 2, GREY)
    rect(60, 190, W - 120, 3, INK)

    # lead story, full width
    frame(40, 206, W - 80, 218, INK, 3)
    rect(40, 206, W - 80, 36, RED)
    draw_text(54, 215, "LEAD - UKRAINE", 3, WHITE)
    draw_text(54, 256, "RUSSIAN DRONES HIT CENTRAL KYIV", 5, INK)
    draw_text(54, 302, "GERMAN EMBASSY DAMAGED - 17+ KILLED", 4, INK)
    body(54, 348,
         "DAYLIGHT DRONE AND MISSILE STRIKES HIT THE CAPITAL AND OTHER "
         "CITIES. DEBRIS FIRED BUILDINGS IN CENTRAL KYIV AND STRUCK THE "
         "NATIONAL OPERA. PRESIDENT ZELENSKY ASKED ALLIES FOR MORE AIR "
         "DEFENCES AS 60 PATRIOT INTERCEPTORS AWAIT US APPROVAL.",
         2, INK, 76, 20)

    # middle grid: 2 x 2 (short bodies, narrow wrap: pictograms sit
    # bottom-right and body text never runs underneath them)
    panel(40, 440, 462, 252, "BRUSSELS - NATO", BLUE,
          "RUBIO WARNS WAR RISKS SPREADING", 3,
          "RUBIO TOLD NATO FOREIGN MINISTERS THE UKRAINE WAR COULD "
          "SPREAD BEYOND ITS BORDERS. ALLIES SPLIT OVER POLAND'S "
          "MISSILE PLAN.", 23, pic_star)
    panel(522, 440, 462, 252, "BEIJING - DIPLOMACY", TEAL,
          "KIM IN BEIJING: STATE VISIT", 3,
          "KIM JONG UN HELD TALKS WITH XI JINPING: THE FIRST STATE "
          "VISIT BY A NORTH KOREAN LEADER TO CHINA SINCE 1982. HE "
          "WENT ON TO TIANJIN.", 23, pic_flags)
    panel(40, 708, 462, 168, "OMAHA - ECONOMY", GOLD,
          "BUFFETT DIES AT 96", 3,
          "WARREN BUFFETT BUILT BERKSHIRE HATHAWAY INTO A COMPANY "
          "WORTH ABOUT $1 TRILLION. GREG ABEL PLEDGED TO KEEP "
          "ITS CULTURE.", 36, None)
    panel(522, 708, 462, 168, "HORMUZ - ENERGY", BLUE,
          "TANKERS HIT MINES", 3,
          "IRAN SAID TWO MORE TANKERS STRUCK MINES IN THE STRAIT "
          "OF HORMUZ, ROUTE OF A FIFTH OF WORLD OIL. BRENT "
          "CLOSED UP 0.4% AT $93.01.", 36, None)

    # bottom story
    frame(40, 892, W - 80, 62, INK, 3)
    rect(40, 892, 210, 62, TEAL)
    draw_text(52, 906, "NEW DELHI", 3, WHITE)
    draw_text(52, 928, "INDIA VOTES", 2, WHITE)
    body(262, 904,
         "LOK SABHA PASSES DELIMITATION AND WOMEN'S RESERVATION "
         "BILLS BY 363 VOTES: 850 SEATS, 33% WOMEN'S QUOTA.",
         2, INK, 60, 20)

    # footer strip, two lines so nothing runs off the right edge
    rect(40, 962, W - 80, 44, INK)
    draw_text(52, 968,
              "ALSO TODAY: NVIDIA'S HUANG FACES 12H OF HOUSE QUESTIONS "
              "ON CHIP SALES", 2, WHITE)
    draw_text(52, 988,
              "FIRST EBOLA VACCINE TRIAL DOSES IN CONGO - OXFORD WORD "
              "OF 2026: SLOPAGANDA", 2, WHITE)


# ---------------------------------------------------------------- png
def encode_png():
    raw = b""
    stride = W * 3
    for yy in range(H):
        raw += b"\x00" + bytes(PX[yy * stride:(yy + 1) * stride])

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def main():
    build()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(encode_png())
    print("wrote", path)


if __name__ == "__main__":
    main()
