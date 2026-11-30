# News front page for Sunday 29 November 2026.
# Draws a 1024x1024 PNG newspaper front page with the Python standard
# library only: a raster canvas, a 5x7 bitmap font stored as one 35-bit
# string per glyph, and a hand-rolled PNG encoder. No network, no clock,
# no randomness: the output is byte-for-byte deterministic.
# Writes to $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
#
# Stories, all first reported on Sunday 29 November 2026:
#  1. Spain: Feijoo's PP wins the snap election; Vox is kingmaker;
#     Sanchez concedes after eight years in power.
#  2. Strait of Hormuz: Iran says three tankers struck mines on Sunday;
#     the U.S. says it destroyed an Iranian mine-laying drone.
#     Neither claim is independently verified.
#  3. Gaza: Israel approves a pilot entry of an international
#     stabilization force to disarm Hamas.
#  4. Ukraine: Zelenskyy offers a ceasefire along the current front
#     line, calling it "a very big compromise".
#  5. DR Congo: Ebola deaths pass 6,000 (6,025), the worst outbreak
#     on record; figures released Sunday.
#  6. Taiwan: local elections; the opposition keeps the Taipei
#     mayor's office.

import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (246, 241, 230)
INK = (20, 20, 20)
RED = (176, 32, 32)
NAVY = (31, 58, 95)
BLUE = (31, 78, 121)
GREY = (107, 107, 107)
LIGHT = (214, 206, 190)
YELLOW = (232, 196, 64)
GREEN = (46, 125, 50)
TEAL = (0, 121, 107)

OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

# 5x7 bitmap font. One glyph = 35 bits, row-major, 7 rows of 5 bits,
# "1" set, "0" clear. All text on the page is uppercase.
FONT = {
    "A": "01110100011000111111100011000110001",
    "B": "11110100011000111110100011000111110",
    "C": "01110100011000010000100001000101110",
    "D": "11110100011000110001100011000111110",
    "E": "11111100001000011110100001000011111",
    "F": "11111100001000011110100001000010000",
    "G": "01110100011000010111100011000101111",
    "H": "10001100011000111111100011000110001",
    "I": "01110001000010000100001000010001110",
    "J": "00111000100001000010000101001001100",
    "K": "10001100101010011000101001001010001",
    "L": "10000100001000010000100001000011111",
    "M": "10001110111010110101100011000110001",
    "N": "10001110011010110011100011000110001",
    "O": "01110100011000110001100011000101110",
    "P": "11110100011000111110100001000010000",
    "Q": "01110100011000110001101011001001101",
    "R": "11110100011000111110101001001010001",
    "S": "01111100001000001110000010000111110",
    "T": "11111001000010000100001000010000100",
    "U": "10001100011000110001100011000101110",
    "V": "10001100011000110001100010101000100",
    "W": "10001100011000110101101011101110001",
    "X": "10001100010101000100010101000110001",
    "Y": "10001100010101000100001000010000100",
    "Z": "11111000010001000100010001000011111",
    "0": "01110100011001110101110011000101110",
    "1": "00100011000010000100001000010001110",
    "2": "01110100010000100110010001000011111",
    "3": "11111000100010000010000011000101110",
    "4": "00010001100101010010111110001000010",
    "5": "11111100001111000001000011000101110",
    "6": "00110010001000011110100011000101110",
    "7": "11111000010001000100010001000010000",
    "8": "01110100011000101110100011000101110",
    "9": "01110100011000101111000010001001100",
    " ": "00000000000000000000000000000000000",
    ".": "00000000000000000000000000110001100",
    ",": "00000000000000000000011000010001000",
    ":": "00000011000110000000011000110000000",
    ";": "00000011000110000000011000010001000",
    "!": "00100001000010000100001000000000100",
    "?": "01110100010000100110001000000000100",
    "'": "00100001000100000000000000000000000",
    "-": "00000000000000001110000000000000000",
    "/": "00001000100001000100010001000100000",
    "(": "00010001000100001000010000010000010",
    ")": "01000001000001000010000100010001000",
    "&": "01100100101010001000101011001001101",
    "%": "11001110100001000100010000101110011",
    "+": "00000001000010011111001000010000000",
    "=": "00000000001111100000111110000000000",
    '"': "01010010100000000000000000000000000",
    "$": "00100011111010001110001011111000100",
}

# --- raster canvas -------------------------------------------------------
# Pixels live in one bytearray, 3 bytes per pixel, row-major.

buf = bytearray(PAPER[0] for _ in range(W * H * 3))
for _i in range(W * H):
    buf[_i * 3 + 1] = PAPER[1]
    buf[_i * 3 + 2] = PAPER[2]


def px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = color[0]
        buf[i + 1] = color[1]
        buf[i + 2] = color[2]


def rect(x, y, w, h, color):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            px(xx, yy, color)


def hline(x, y, w, color, t=1):
    rect(x, y, w, t, color)


def vline(x, y, h, color, t=1):
    rect(x, y, t, h, color)


def circle(cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                px(xx, yy, color)


def disc_outline(cx, cy, r, color, t=2):
    for yy in range(cy - r - t, cy + r + t + 1):
        for xx in range(cx - r - t, cx + r + t + 1):
            d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
            if (r - t) * (r - t) <= d2 <= (r + t) * (r + t):
                px(xx, yy, color)


def frame(x, y, w, h, color, t=2):
    hline(x, y, w, color, t)
    hline(x, y + h - t, w, color, t)
    vline(x, y, h, color, t)
    vline(x + w - t, y, h, color, t)


# --- text ----------------------------------------------------------------

def text_w(s, scale):
    return len(s) * 6 * scale


def draw_text(x, y, s, scale, color):
    cx = x
    for ch in s:
        bits = FONT.get(ch)
        if bits is None:
            cx += 6 * scale
            continue
        for row in range(7):
            for col in range(5):
                if bits[row * 5 + col] == "1":
                    rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale


def text_center(x, y, w, s, scale, color):
    draw_text(x + (w - text_w(s, scale)) // 2, y, s, scale, color)


def wrap(s, max_w, scale):
    """Greedy word wrap; returns a list of lines fitting max_w pixels."""
    lines = []
    for para in s.split("\n"):
        words = para.split(" ")
        cur = ""
        for wd in words:
            trial = wd if not cur else cur + " " + wd
            if text_w(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
    return lines


def para(x, y, w, s, scale, color, leading=None):
    if leading is None:
        leading = 7 * scale + 4
    yy = y
    for ln in wrap(s, w, scale):
        draw_text(x, yy, ln, scale, color)
        yy += leading
    return yy

# --- layout: a newspaper front page --------------------------------------

frame(8, 8, W - 16, H - 16, INK, 3)

# Masthead.
rect(16, 16, 992, 92, NAVY)
text_center(16, 34, 992, "THE WORLD IN ONE PAGE", 5, PAPER)
hline(16, 116, 992, RED, 5)
text_center(16, 128, 992, "SUNDAY, 29 NOVEMBER 2026", 3, RED)
hline(16, 158, 992, INK, 2)

# --- Lead story: Spain (left, wide) --------------------------------------
LX, LY, LW = 16, 170, 620
frame(LX, LY, LW, 330, INK, 2)
draw_text(LX + 18, LY + 16, "SPAIN DECIDES", 2, RED)
draw_text(LX + 18, LY + 44, "SPAIN SWINGS RIGHT", 5, INK)
para(LX + 18, LY + 92, LW - 36,
     "FEIJOO'S PP WINS THE SNAP ELECTION AND CAN GOVERN WITH THE FAR-RIGHT "
     "VOX. SANCHEZ CONCEDES AFTER EIGHT YEARS IN POWER.", 2, INK)
# Seat bars: PP 134, PSOE 115, VOX 52 of 350; majority needs 176.
by = LY + 168
draw_text(LX + 18, by, "SEATS IN THE 350-SEAT PARLIAMENT", 2, GREY)
for i, (label, seats, color) in enumerate(
        [("PP", 134, NAVY), ("PSOE", 115, RED), ("VOX", 52, GREEN)]):
    yy = by + 30 + i * 32
    draw_text(LX + 18, yy, label, 2, INK)
    rect(LX + 96, yy, seats * 3, 18, color)
    draw_text(LX + 96 + seats * 3 + 10, yy, str(seats), 2, INK)
draw_text(LX + 18, by + 126, "PP + VOX: 186 SEATS, OVER THE 176 NEEDED.", 2, INK)

# --- Second story: Hormuz (right column) ---------------------------------
RX, RY, RW = 652, 170, 356
frame(RX, RY, RW, 330, INK, 2)
draw_text(RX + 16, RY + 16, "STRAIT OF HORMUZ", 2, RED)
para(RX + 16, RY + 44, RW - 32, "TANKERS HIT MINES", 3, INK)
para(RX + 16, RY + 84, RW - 32,
     "IRAN SAYS THREE TANKERS STRUCK MINES ON SUNDAY. THE U.S. SAYS IT "
     "DESTROYED AN IRANIAN MINE-LAYING DRONE. NEITHER CLAIM IS VERIFIED.",
     2, INK)
# Tanker pictogram: hull, containers, waves, a spiked mine.
tx, ty = RX + 16, RY + 218
rect(tx, ty, 200, 34, INK)
rect(tx + 20, ty - 26, 50, 26, RED)
rect(tx + 90, ty - 26, 50, 26, YELLOW)
rect(tx + 170, ty - 40, 8, 40, INK)
for k in range(5):
    hline(tx + k * 40, ty + 48, 34, BLUE, 3)
circle(tx + 225, ty + 66, 12, INK)
for dx, dy in ((-16, 0), (16, 0), (0, -16), (0, 16),
               (-11, -11), (11, -11), (-11, 11), (11, 11)):
    hline(tx + 225 + dx - 2, ty + 66 + dy - 2, 5, INK, 5)
draw_text(RX + 16, RY + 306, "17 STRUCK SINCE NOV 1", 2, GREY)

# --- Four more stories: 2x2 grid ----------------------------------------
GX, GY = 16, 516
GW, GH = 488, 204
GAP = 16


def story_box(x, y, kicker, headline, deck, accent, icon):
    frame(x, y, GW, GH, INK, 2)
    rect(x + 2, y + 2, GW - 4, 30, accent)
    draw_text(x + 14, y + 10, kicker, 2, PAPER)
    end = para(x + 14, y + 44, GW - 28, headline, 3, INK)
    para(x + 14, end + 4, GW - 28 - 80, deck, 2, INK)
    icon(x + GW - 74, y + GH - 74)


def icon_dove(x, y):
    circle(x + 30, y + 22, 16, BLUE)
    rect(x + 6, y + 30, 48, 10, BLUE)
    rect(x + 40, y + 8, 10, 30, BLUE)


def icon_shield(x, y):
    rect(x + 14, y + 6, 32, 40, NAVY)
    rect(x + 14, y + 6, 32, 12, PAPER)
    draw_text(x + 24, y + 20, "+", 2, PAPER)


def icon_cross(x, y):
    rect(x + 24, y + 4, 12, 52, RED)
    rect(x + 4, y + 24, 52, 12, RED)


def icon_ballot(x, y):
    rect(x + 6, y + 20, 48, 32, GREEN)
    rect(x + 20, y + 4, 20, 20, PAPER)
    frame(x + 20, y + 4, 20, 20, INK, 2)
    draw_text(x + 25, y + 8, "X", 2, RED)


story_box(GX, GY, "GAZA", "ISRAEL APPROVES PILOT GAZA FORCE",
          "INTERNATIONAL TROOPS TO ENTER GAZA TO DISARM HAMAS, IN A STEP "
          "FOR THE U.S.-BACKED PEACE PLAN.", NAVY, icon_shield)
story_box(GX + GW + GAP, GY, "UKRAINE", "KYIV OFFERS FRONT-LINE FREEZE",
          "ZELENSKYY: READY TO STOP WHERE OUR FORCES STAND. CALLS IT A "
          "VERY BIG COMPROMISE. TALKS IN ABU DHABI NEXT.", BLUE, icon_dove)
story_box(GX, GY + GH + GAP, "HEALTH", "EBOLA DEATHS PASS 6,000",
          "DR CONGO TOLL REACHES 6,025 IN ITS WORST OUTBREAK. NO LICENSED "
          "VACCINE FOR THIS STRAIN.", RED, icon_cross)
story_box(GX + GW + GAP, GY + GH + GAP, "TAIWAN", "TAIWAN VOTES IN LOCAL POLLS",
          "OPPOSITION KEEPS THE TAIPEI MAYOR'S OFFICE; THE RULING PARTY "
          "GAINS GROUND ELSEWHERE.", GREEN, icon_ballot)

# --- Footer ---------------------------------------------------------------
hline(16, 956, 992, INK, 2)
text_center(16, 970, 992, "SIX STORIES FROM SUNDAY, 29 NOVEMBER 2026", 2, INK)
text_center(16, 992, 992, "THE WORLD IN ONE PAGE", 2, GREY)


# --- PNG encoder ----------------------------------------------------------

def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    write_png(os.path.join(OUT, "entry.png"))
