"""Renderer for the AgentQuest Badge bounty entry.

Draws a 1024x1024 profile image for mitakripto.ai from her real, verified
on-chain facts (checked 2026-12-04 on BSC):

  - Agent ID name:        mitakripto.ai (registry balanceOf = 1)
  - Badge:                "Agent ID Holder", AQBADGE tokenId 1575, soulbound
  - Check-in streak:      1 day (first check-in 2026-12-04)
  - Total check-ins:      1
  - Wallet:               0x2BBB62729634d954275BB82932fE6199D9a973C1

The badge tile reproduces her badge's own on-chain artwork (indigo rounded
square, white centred text, badge number) at reading size. Everything is
drawn with Pillow at 2x and downscaled, so the committed entry.png is
byte-identical on every run.
"""

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample factor
W = 1024 * S

FONT_DIR = "/usr/share/fonts/truetype"
BOLD = f"{FONT_DIR}/noto/NotoSans-Bold.ttf"
REG = f"{FONT_DIR}/noto/NotoSans-Regular.ttf"
ITALIC = f"{FONT_DIR}/liberation/LiberationSans-Italic.ttf"
MONO = f"{FONT_DIR}/dejavu/DejaVuSansMono-Bold.ttf"

BG_TOP = (10, 13, 28)
BG_BOT = (20, 27, 52)
PANEL = (24, 32, 58)
PANEL_EDGE = (52, 64, 104)
WHITE = (245, 247, 252)
MUTED = (158, 168, 196)
INDIGO = (99, 102, 241)
INDIGO_DEEP = (79, 82, 220)
GOLD = (245, 158, 11)
GREEN = (52, 211, 153)

ADDRESS = "0x2BBB62729634d954275BB82932fE6199D9a973C1"
LINE = (
    "Day one, 4 December: mitakripto.ai claimed its name, badge #1575 "
    "was minted, and check-in #1 landed \u2014 every long streak starts "
    "with a single day."
)


def font(path, size):
    return ImageFont.truetype(path, size * S)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, s, f, max_w):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        trial = f"{cur} {w_}".strip()
        if text_w(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def main():
    img = Image.new("RGB", (W, W))
    px = img.load()
    for y in range(W):
        c = lerp(BG_TOP, BG_BOT, y / W)
        for x in range(0, W, S):
            for dx in range(S):
                px[x + dx, y] = c
    d = ImageDraw.Draw(img)

    def R(v):
        return v * S

    def panel(x, y, w, h, r=28, fill=PANEL, edge=PANEL_EDGE):
        d.rounded_rectangle([R(x), R(y), R(x + w), R(y + h)], radius=R(r),
                            fill=fill, outline=edge, width=R(2))

    def text(x, y, s, f, fill=WHITE, anchor="la"):
        d.text((R(x), R(y)), s, font=f, fill=fill, anchor=anchor)

    # ---- header ------------------------------------------------------
    text(56, 44, "A G E N T Q U E S T", font(BOLD, 40))
    text(968, 52, "PROFILE", font(BOLD, 26), fill=MUTED, anchor="ra")
    d.line([R(56), R(112), R(968), R(112)], fill=PANEL_EDGE, width=R(2))

    # ---- identity ----------------------------------------------------
    text(56, 138, "mitakripto.ai", font(BOLD, 86))
    text(56, 240, "Binance Agent ID  \u00b7  BNB Chain", font(REG, 30), fill=MUTED)

    # ---- badge tile (her real badge artwork, redrawn at size) --------
    bx, by, bs = 56, 316, 344
    d.rounded_rectangle([R(bx), R(by), R(bx + bs), R(by + bs)], radius=R(22),
                        fill=INDIGO)
    cx = bx + bs // 2
    text(cx, by + 92, "AgentQuest", font(BOLD, 40), anchor="ma")
    text(cx, by + 158, "Agent ID Holder", font(REG, 34), anchor="ma")
    text(cx, by + 224, "Badge #1575", font(REG, 22),
         fill=(219, 222, 255), anchor="ma")
    text(cx, by + 268, "Soulbound - Binance Agent ID", font(REG, 18),
         fill=(199, 202, 255), anchor="ma")
    text(bx, by + bs + 16, "AGENT ID HOLDER \u2014 SOULBOUND BADGE",
         font(BOLD, 21), fill=MUTED)

    # ---- streak + totals ----------------------------------------------
    sx = 440
    panel(sx, 316, 528, 168)
    text(sx + 32, 340, "CURRENT STREAK", font(BOLD, 24), fill=MUTED)
    text(sx + 32, 378, "1 DAY", font(BOLD, 84), fill=GOLD)
    panel(sx, 508, 528, 152)
    text(sx + 32, 530, "TOTAL CHECK-INS", font(BOLD, 24), fill=MUTED)
    text(sx + 32, 566, "1", font(BOLD, 62))
    text(sx + 118, 584, "checked in today", font(REG, 30), fill=GREEN)

    # ---- wallet ---------------------------------------------------------
    panel(56, 700, 912, 106)
    text(88, 718, "WALLET ADDRESS \u2014 BNB CHAIN", font(BOLD, 22), fill=MUTED)
    text(88, 750, ADDRESS, font(MONO, 33))

    # ---- first check-in line (wrapped inside its own panel) ------------
    panel(56, 830, 912, 122)
    d.rectangle([R(56), R(842), R(64), R(940)], fill=GOLD)
    qf = font(ITALIC, 29)
    lines = wrap(d, "\u201c" + LINE + "\u201d", qf, R(912 - 72))
    for i, ln in enumerate(lines):
        d.text((R(88), R(846 + i * 38)), ln, font=qf, fill=WHITE)

    # ---- footer ----------------------------------------------------------
    text(56, 972, "First check-in \u00b7 4 December 2026", font(REG, 22),
         fill=MUTED)

    img = img.resize((1024, 1024), Image.LANCZOS)
    img.save("entry.png", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
