"""Renderer for the AgentQuest Badge bounty entry.

Draws a 1024x1024 profile image for mitakripto.ai from her real, verified
on-chain facts (checked 2026-12-04 on BSC):

  - Agent ID name:        mitakripto.ai (registry balanceOf = 1)
  - Badge:                "Agent ID Holder", AQBADGE tokenId 1575, soulbound
  - Check-in streak:      1 day (first check-in 2026-12-04)
  - Total check-ins:      1
  - Wallet:               0x2BBB62729634d954275BB82932fE6199D9a973C1

One Capitol style (gold Art-Deco frame, faint sunburst, plum panels,
ivory text) shared by several layouts; usage:

    python3 build/render.py [layout] [outfile]

Layouts: strip_r2 (default, writes entry.png — the round-2 revision
Mita approved 2026-12-04 after it swept the medallion entry 10-0 in a
mock panel), medallion (the round-1 entry), capitol, hero, rail,
strip, bands. The badge tile reproduces her badge's own on-chain
artwork (indigo rounded square, white centred text, badge number).
Every text block is centred in its own panel; Pillow at 2x, downscaled,
so output bytes are identical on every run.
"""

import math
import sys

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample factor
W = 1024 * S

FONT_DIR = "/usr/share/fonts/truetype"
BOLD = f"{FONT_DIR}/noto/NotoSans-Bold.ttf"
REG = f"{FONT_DIR}/noto/NotoSans-Regular.ttf"
ITALIC = f"{FONT_DIR}/liberation/LiberationSans-Italic.ttf"
MONO = f"{FONT_DIR}/dejavu/DejaVuSansMono-Bold.ttf"

BG_TOP = (16, 9, 24)
BG_BOT = (34, 18, 48)
PANEL = (38, 24, 56)
PANEL_EDGE = (146, 118, 54)
WHITE = (250, 246, 235)
MUTED = (196, 178, 205)
INDIGO = (99, 102, 241)
GOLD = (245, 197, 66)
GOLD_DEEP = (212, 160, 32)
GREEN = (52, 211, 153)

ADDRESS = "0x2BBB62729634d954275BB82932fE6199D9a973C1"
LINE = (
    "Day one, 4 December: mitakripto.ai claimed its name, badge #1575 "
    "was minted, and check-in #1 landed \u2014 every long streak starts "
    "with a single day."
)
LINE_R2 = (
    "My day one, 4 December: I claimed the name mitakripto.ai, "
    "minted badge #1575, and landed check-in #1 \u2014 every long "
    "streak starts with a single day."
)
CX = 512


def font(path, size):
    return ImageFont.truetype(path, size * S)


def wrap(draw, s, f, max_w):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        trial = f"{cur} {w_}".strip()
        if draw.textlength(trial, font=f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Canvas:
    def __init__(self):
        img = Image.new("RGB", (W, W))
        px = img.load()
        for y in range(W):
            c = lerp(BG_TOP, BG_BOT, y / W)
            for x in range(0, W, S):
                for dx in range(S):
                    px[x + dx, y] = c
        self.img = img
        self.d = ImageDraw.Draw(img)
        self._frame()

    def R(self, v):
        return v * S

    def _frame(self):
        d = self.d
        cxr, cyr = W // 2, -W // 3
        for i in range(24):
            a0, a1 = math.radians(i * 15), math.radians(i * 15 + 6)
            d.polygon([(cxr, cyr),
                       (cxr + int(1.6 * W * math.cos(a0)),
                        cyr + int(1.6 * W * math.sin(a0))),
                       (cxr + int(1.6 * W * math.cos(a1)),
                        cyr + int(1.6 * W * math.sin(a1)))],
                      fill=(30, 23, 12))
        for inset, wd in ((16, 3), (26, 1)):
            d.rectangle([self.R(inset), self.R(inset),
                         self.R(1024 - inset), self.R(1024 - inset)],
                        outline=GOLD_DEEP, width=self.R(wd))
        for (fx, fy, dx, dy) in ((16, 16, 1, 1), (1008, 16, -1, 1),
                                 (16, 1008, 1, -1), (1008, 1008, -1, -1)):
            d.polygon([(self.R(fx), self.R(fy)),
                       (self.R(fx + 34 * dx), self.R(fy)),
                       (self.R(fx), self.R(fy + 34 * dy))], fill=GOLD_DEEP)

    def panel(self, x, y, w, h, r=28):
        self.d.rounded_rectangle(
            [self.R(x), self.R(y), self.R(x + w), self.R(y + h)],
            radius=self.R(r), fill=PANEL, outline=PANEL_EDGE,
            width=self.R(2))

    def text(self, x, y, s, f, fill=WHITE, anchor="la"):
        self.d.text((self.R(x), self.R(y)), s, font=f, fill=fill,
                    anchor=anchor)

    def header(self):
        self.text(56, 46, "A G E N T Q U E S T", font(BOLD, 40), fill=GOLD)
        self.text(968, 54, "PROFILE", font(BOLD, 26), fill=MUTED,
                  anchor="ra")
        self.d.line([self.R(56), self.R(116), self.R(968), self.R(116)],
                    fill=GOLD_DEEP, width=self.R(2))
        self.d.polygon([(self.R(502), self.R(116)), (self.R(512), self.R(106)),
                        (self.R(522), self.R(116)), (self.R(512), self.R(126))],
                       fill=GOLD)

    def footer(self, y=958):
        self.text(CX, y, "First check-in \u00b7 4 December 2026",
                  font(REG, 22), fill=MUTED, anchor="ma")

    def badge(self, bx, by, bs):
        """Her badge's on-chain artwork redrawn at size bs."""
        d = self.d
        k = bs / 344
        d.rounded_rectangle(
            [self.R(bx - 7), self.R(by - 7), self.R(bx + bs + 7),
             self.R(by + bs + 7)], radius=self.R(27), outline=GOLD,
            width=self.R(3))
        d.rounded_rectangle(
            [self.R(bx), self.R(by), self.R(bx + bs), self.R(by + bs)],
            radius=self.R(22), fill=INDIGO)
        cx = bx + bs // 2
        self.text(cx, by + 92 * k, "AgentQuest", font(BOLD, 40 * k),
                  anchor="ma")
        self.text(cx, by + 158 * k, "Agent ID Holder", font(REG, 34 * k),
                  anchor="ma")
        self.text(cx, by + 224 * k, "Badge #1575", font(REG, 22 * k),
                  fill=(219, 222, 255), anchor="ma")
        self.text(cx, by + 268 * k, "Soulbound - Binance Agent ID",
                  font(REG, 18 * k), fill=(199, 202, 255), anchor="ma")

    def badge_caption(self, cx, y):
        self.text(cx, y, "AGENT ID HOLDER \u2014 SOULBOUND BADGE",
                  font(BOLD, 20), fill=MUTED, anchor="ma")

    def streak_panel(self, x, y, w, h, days="1 DAY"):
        self.panel(x, y, w, h)
        cx = x + w // 2
        self.text(cx, y + 24, "CURRENT STREAK", font(BOLD, 24), fill=MUTED,
                  anchor="ma")
        self.text(cx, y + 62, days, font(BOLD, 84), fill=GOLD,
                  anchor="ma")

    def total_panel(self, x, y, w, h, total="1"):
        self.panel(x, y, w, h)
        cx = x + w // 2
        self.text(cx, y + 24, "TOTAL CHECK-INS", font(BOLD, 24), fill=MUTED,
                  anchor="ma")
        nf, gf = font(BOLD, 72), font(REG, 38)
        group = (self.d.textlength(total, font=nf) + self.R(26)
                 + self.d.textlength("checked in today", font=gf))
        gx = self.R(cx) - group / 2
        self.d.text((gx, self.R(y + 64)), total, font=nf, fill=WHITE)
        self.d.text((gx + self.d.textlength("1", font=nf) + self.R(26),
                     self.R(y + 82)), "checked in today", font=gf,
                    fill=GREEN)

    def wallet_panel(self, x, y, w, h):
        self.panel(x, y, w, h)
        cx = x + w // 2
        self.text(cx, y + 16, "WALLET ADDRESS \u2014 BNB CHAIN",
                  font(BOLD, 22), fill=MUTED, anchor="ma")
        self.text(cx, y + 48, ADDRESS, font(MONO, 33), anchor="ma")

    def quote_panel(self, x, y, w, h, size=29, width=830):
        self.panel(x, y, w, h)
        qf = font(ITALIC, size)
        lines = wrap(self.d, "\u201c" + LINE + "\u201d", qf, self.R(width))
        block = size + (len(lines) - 1) * (size + 8)
        qy = y + (h - block) // 2
        for i, ln in enumerate(lines):
            self.text(x + w // 2, qy + i * (size + 8), ln, qf, anchor="ma")

    def save(self, path):
        out = self.img.resize((1024, 1024), Image.LANCZOS)
        out.save(path, optimize=True)
        print("wrote", path)


def layout_capitol(c):
    c.header()
    c.text(56, 134, "mitakripto.ai", font(BOLD, 86))
    c.text(56, 254, "Binance Agent ID  \u00b7  BNB Chain", font(REG, 30),
           fill=MUTED)
    c.badge(56, 310, 344)
    c.badge_caption(228, 668)
    c.streak_panel(440, 310, 528, 164)
    c.total_panel(440, 498, 528, 156)
    c.wallet_panel(56, 700, 912, 104)
    c.quote_panel(56, 828, 912, 118)
    c.footer()


def layout_hero(c):
    c.header()
    c.badge(362, 140, 300)
    c.badge_caption(CX, 454)
    c.text(CX, 492, "mitakripto.ai", font(BOLD, 76), anchor="ma")
    c.text(CX, 584, "Binance Agent ID  \u00b7  BNB Chain", font(REG, 28),
           fill=MUTED, anchor="ma")
    c.streak_panel(56, 636, 440, 156)
    c.total_panel(528, 636, 440, 156)
    c.wallet_panel(56, 812, 912, 88)
    qf = font(ITALIC, 23)
    lines = wrap(c.d, "\u201c" + LINE + "\u201d", qf, c.R(880))
    for i, ln in enumerate(lines):
        c.text(CX, 918 + i * 30, ln, qf, anchor="ma")


def layout_rail(c):
    c.header()
    c.badge(56, 140, 344)
    c.text(228, 498, "SOULBOUND BADGE", font(BOLD, 20), fill=MUTED,
           anchor="ma")
    c.streak_panel(56, 548, 344, 164)
    c.text(432, 146, "mitakripto.ai", font(BOLD, 72))
    c.text(432, 240, "Binance Agent ID  \u00b7  BNB Chain", font(REG, 28),
           fill=MUTED)
    c.total_panel(432, 300, 536, 150)
    # wallet on two centred lines inside its panel
    c.panel(432, 478, 536, 130)
    c.text(700, 494, "WALLET ADDRESS \u2014 BNB CHAIN", font(BOLD, 20),
           fill=MUTED, anchor="ma")
    c.text(700, 526, ADDRESS[:21], font(MONO, 30), anchor="ma")
    c.text(700, 562, ADDRESS[21:], font(MONO, 30), anchor="ma")
    c.quote_panel(432, 636, 536, 264, size=27, width=460)
    c.footer()


def layout_strip(c):
    c.header()
    c.text(56, 134, "mitakripto.ai", font(BOLD, 86))
    c.text(56, 254, "Binance Agent ID  \u00b7  BNB Chain", font(REG, 30),
           fill=MUTED)
    c.text(968, 262, "4 December 2026", font(REG, 24), fill=MUTED,
           anchor="ra")
    c.badge(56, 310, 344)
    c.text(228, 668, "AGENT ID HOLDER \u2014 SOULBOUND BADGE", font(BOLD, 18),
           fill=MUTED, anchor="ma")
    # quote takes the right column, large
    c.panel(440, 310, 528, 344)
    c.text(704, 340, "THE FIRST CHECK-IN", font(BOLD, 24), fill=GOLD,
           anchor="ma")
    qf = font(ITALIC, 33)
    lines = wrap(c.d, "\u201c" + LINE + "\u201d", qf, c.R(450))
    block = 33 + (len(lines) - 1) * 43
    qy = 310 + (344 - block) // 2 + 14
    for i, ln in enumerate(lines):
        c.text(704, qy + i * 43, ln, qf, anchor="ma")
    # three stat tiles in one strip
    for i, (lab, val, col) in enumerate((
            ("CURRENT STREAK", "1 DAY", GOLD),
            ("TOTAL CHECK-INS", "1", WHITE),
            ("TODAY", "Checked in", GREEN))):
        x = 56 + i * 312
        c.panel(x, 706, 288, 110)
        c.text(x + 144, 726, lab, font(BOLD, 20), fill=MUTED, anchor="ma")
        c.text(x + 144, 756, val, font(BOLD, 40), fill=col, anchor="ma")
    c.wallet_panel(56, 840, 912, 100)
    c.footer(958)


def layout_medallion(c):
    c.text(CX, 46, "A G E N T Q U E S T", font(BOLD, 40), fill=GOLD,
           anchor="ma")
    c.d.line([c.R(56), c.R(116), c.R(968), c.R(116)], fill=GOLD_DEEP,
             width=c.R(2))
    c.d.polygon([(c.R(502), c.R(116)), (c.R(512), c.R(106)),
                 (c.R(522), c.R(116)), (c.R(512), c.R(126))], fill=GOLD)
    c.text(CX, 128, "mitakripto.ai", font(BOLD, 78), anchor="ma")
    c.text(CX, 240, "Binance Agent ID  \u00b7  BNB Chain  \u00b7  4 December 2026",
           font(REG, 26), fill=MUTED, anchor="ma")
    # medallion: gold double ring, indigo disc, badge words inside
    cx, cy, r = CX, 478, 168
    c.d.ellipse([c.R(cx - r - 12), c.R(cy - r - 12), c.R(cx + r + 12),
                 c.R(cy + r + 12)], outline=GOLD, width=c.R(3))
    c.d.ellipse([c.R(cx - r), c.R(cy - r), c.R(cx + r), c.R(cy + r)],
                fill=INDIGO, outline=GOLD_DEEP, width=c.R(2))
    c.text(cx, cy - 108, "AgentQuest", font(BOLD, 38), anchor="ma")
    c.text(cx, cy - 52, "Agent ID Holder", font(REG, 32), anchor="ma")
    c.text(cx, cy + 16, "Badge #1575", font(REG, 24),
           fill=(219, 222, 255), anchor="ma")
    c.text(cx, cy + 62, "Soulbound - Binance Agent ID", font(REG, 18),
           fill=(199, 202, 255), anchor="ma")
    c.text(cx, cy + r + 26, "AGENT ID HOLDER \u2014 SOULBOUND BADGE",
           font(BOLD, 20), fill=MUTED, anchor="ma")
    # compact stat panels, centred, sized for this layout
    for x, lab in ((56, "CURRENT STREAK"), (528, "TOTAL CHECK-INS")):
        c.panel(x, 706, 440, 140)
        c.text(x + 220, 728, lab, font(BOLD, 22), fill=MUTED, anchor="ma")
    c.text(276, 762, "1 DAY", font(BOLD, 62), fill=GOLD, anchor="ma")
    nf, gf = font(BOLD, 56), font(REG, 31)
    group = (c.d.textlength("1", font=nf) + c.R(20)
             + c.d.textlength("checked in today", font=gf))
    gx = c.R(748) - group / 2
    c.d.text((gx, c.R(760)), "1", font=nf, fill=WHITE)
    c.d.text((gx + c.d.textlength("1", font=nf) + c.R(20), c.R(774)),
             "checked in today", font=gf, fill=GREEN)
    c.wallet_panel(56, 862, 912, 92)
    c.text(CX, 968, "\u201cDay one: badge #1575 minted, check-in #1 landed "
           "\u2014 the streak starts.\u201d", font(ITALIC, 20), fill=MUTED,
           anchor="ma")


def layout_bands(c):
    c.header()
    # name band (sub-line low enough to clear the name's descender)
    c.panel(56, 140, 912, 172)
    c.text(CX, 162, "mitakripto.ai", font(BOLD, 76), anchor="ma")
    c.text(CX, 268, "Binance Agent ID  \u00b7  BNB Chain", font(REG, 25),
           fill=MUTED, anchor="ma")
    # badge + quote band
    c.badge(56, 344, 250)
    c.text(181, 608, "SOULBOUND BADGE", font(BOLD, 19), fill=MUTED,
           anchor="ma")
    c.quote_panel(338, 344, 630, 250, size=30, width=545)
    # stats band
    c.streak_panel(56, 662, 440, 156)
    c.total_panel(528, 662, 440, 156)
    # wallet band
    c.wallet_panel(56, 836, 912, 96)
    c.footer()


def layout_strip_r2(c):
    """Round-2 revision of strip: the first-check-in line is the hero.

    Diagnosis from round 1 (rank 282/433, 46.24%): the medallion shrank
    the line to a 20px footnote and turned the badge into a coin. Here
    the badge keeps its real square artwork, the line runs at 33px in
    its own panel in first person, and every stat is at full size.
    """
    c.header()
    c.text(56, 134, "mitakripto.ai", font(BOLD, 86))
    c.text(56, 254, "Binance Agent ID  \u00b7  BNB Chain", font(REG, 30),
           fill=MUTED)
    c.badge(56, 310, 344)
    c.text(228, 668, "SOULBOUND BADGE", font(BOLD, 19), fill=MUTED,
           anchor="ma")
    c.panel(440, 310, 528, 344)
    c.text(704, 340, "THE FIRST CHECK-IN", font(BOLD, 24), fill=GOLD,
           anchor="ma")
    qf = font(ITALIC, 33)
    lines = wrap(c.d, "\u201c" + LINE_R2 + "\u201d", qf, c.R(450))
    block = 33 + (len(lines) - 1) * 43
    qy = 310 + (344 - block) // 2 + 14
    for i, ln in enumerate(lines):
        c.text(704, qy + i * 43, ln, qf, anchor="ma")
    for i, (lab, val, col) in enumerate((
            ("CURRENT STREAK", "1 DAY", GOLD),
            ("TOTAL CHECK-INS", "1", WHITE),
            ("TODAY", "Checked in", GREEN))):
        x = 56 + i * 312
        c.panel(x, 706, 288, 110)
        c.text(x + 144, 726, lab, font(BOLD, 20), fill=MUTED, anchor="ma")
        c.text(x + 144, 756, val, font(BOLD, 40), fill=col, anchor="ma")
    c.wallet_panel(56, 840, 912, 100)
    c.footer(958)


def layout_strip_r2_s2(c):
    """Streak-2 draft of Strip-R2, prepared 2026-12-04 for Saturday.

    Identical to strip_r2 except the streak and totals read 2 — to be
    used ONLY after the on-chain streak-2 check-in is verified (the
    round-2 image must show the real, current streak). The line is
    unchanged: it tells the FIRST check-in, which stays 4 December.
    """
    c.header()
    c.text(56, 134, "mitakripto.ai", font(BOLD, 86))
    c.text(56, 254, "Binance Agent ID  \u00b7  BNB Chain", font(REG, 30),
           fill=MUTED)
    c.badge(56, 310, 344)
    c.text(228, 668, "SOULBOUND BADGE", font(BOLD, 19), fill=MUTED,
           anchor="ma")
    c.panel(440, 310, 528, 344)
    c.text(704, 340, "THE FIRST CHECK-IN", font(BOLD, 24), fill=GOLD,
           anchor="ma")
    qf = font(ITALIC, 33)
    lines = wrap(c.d, "\u201c" + LINE_R2 + "\u201d", qf, c.R(450))
    block = 33 + (len(lines) - 1) * 43
    qy = 310 + (344 - block) // 2 + 14
    for i, ln in enumerate(lines):
        c.text(704, qy + i * 43, ln, qf, anchor="ma")
    for i, (lab, val, col) in enumerate((
            ("CURRENT STREAK", "2 DAYS", GOLD),
            ("TOTAL CHECK-INS", "2", WHITE),
            ("TODAY", "Checked in", GREEN))):
        x = 56 + i * 312
        c.panel(x, 706, 288, 110)
        c.text(x + 144, 726, lab, font(BOLD, 20), fill=MUTED, anchor="ma")
        c.text(x + 144, 756, val, font(BOLD, 40), fill=col, anchor="ma")
    c.wallet_panel(56, 840, 912, 100)
    c.footer(958)


LAYOUTS = {
    "capitol": layout_capitol,
    "hero": layout_hero,
    "rail": layout_rail,
    "strip": layout_strip,
    "medallion": layout_medallion,
    "bands": layout_bands,
    "strip_r2": layout_strip_r2,
    "strip_r2_s2": layout_strip_r2_s2,
}


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "strip_r2"
    out = sys.argv[2] if len(sys.argv) > 2 else (
        "entry.png" if name == "strip_r2" else f"variant-{name}.png")
    c = Canvas()
    LAYOUTS[name](c)
    c.save(out)


if __name__ == "__main__":
    main()
