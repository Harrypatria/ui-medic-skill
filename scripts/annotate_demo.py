"""Annotate UI Medic before/after screenshots in a Nature/Springer visual language.

Design rules:
- Thin 1 px #9ca3af (gray-400) leader lines; no coloured arrows.
- 18 px serif numerals inside a white circle with a 1 px slate border.
- Red circle border on BEFORE markers (indicates defect), green border on AFTER.
- Serif figure title and caption below the figure.
- Numbered caption items (1) (2) ... matching the markers on the figure.
- Generous white margin around the screenshot; annotations live in the margin.

Stdlib + Pillow only.
"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

ROOT = Path("c:/Users/harpa/Documents/Skills/ui-medic-skill")
SRC = ROOT / "assets" / "demo"

def load_font(names, size):
    for n in names:
        try: return ImageFont.truetype(n, size)
        except Exception: pass
    return ImageFont.load_default()

SERIF   = ["georgia.ttf", "times.ttf", "DejaVuSerif.ttf"]
SANS    = ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"]

F_FIG     = load_font(SERIF, 22)
F_CAPT    = load_font(SERIF, 15)
F_CAPT_B  = load_font(SERIF, 15)
F_META    = load_font(SANS, 12)
F_MARK    = load_font(SERIF, 14)
F_TAG     = load_font(SANS, 11)

INK        = (15, 23, 42)
MUTED      = (71, 85, 105)
LEADER     = (156, 163, 175)
DEFECT     = (185, 28, 28)
OK         = (5, 120, 85)
HAIR       = (203, 213, 225)
BG         = (255, 255, 255)


def measure(d, text, font):
    bbox = d.textbbox((0, 0), text, font=font)
    return bbox[2]-bbox[0], bbox[3]-bbox[1]


def wrap(d, text, font, max_w):
    lines, line = [], ""
    for w in text.split():
        t = (line + " " + w).strip()
        if measure(d, t, font)[0] > max_w:
            lines.append(line); line = w
        else:
            line = t
    if line: lines.append(line)
    return lines


def draw_marker(d, x, y, n, ring_color):
    r = 11
    d.ellipse([x-r, y-r, x+r, y+r], fill=BG, outline=ring_color, width=2)
    tw, th = measure(d, str(n), F_MARK)
    d.text((x - tw/2, y - th/2 - 1), str(n), font=F_MARK, fill=INK)


def draw_leader(d, src, dst):
    """Thin grey orthogonal leader line from (src) on the app to (dst) in the gutter."""
    sx, sy = src; dx, dy = dst
    # horizontal, then vertical
    d.line([(sx, sy), (dx, sy)], fill=LEADER, width=1)
    d.line([(dx, sy), (dx, dy)], fill=LEADER, width=1)


def annotate(src_png, out_png, fig_title, subtitle, items, ring_color, margin_right=440, margin_top=100, margin_bottom=360):
    """items: list of {n, target:(x,y), tag, body}
    Markers are placed on the screenshot at `target` with leader lines running
    into a numbered list on the right gutter.
    """
    img = Image.open(src_png).convert("RGB")
    IW, IH = img.size
    W = IW + margin_right + 60
    H = IH + margin_top + margin_bottom
    c = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(c)

    # Image frame
    IMX, IMY = 30, margin_top
    c.paste(img, (IMX, IMY))
    d.rectangle([IMX, IMY, IMX + IW - 1, IMY + IH - 1], outline=HAIR, width=1)

    # Figure title and subtitle at the top
    d.text((30, 24), fig_title, font=F_FIG, fill=INK)
    d.text((30, 58), subtitle, font=F_META, fill=MUTED)
    d.line([(30, 86), (W - 30, 86)], fill=HAIR, width=1)

    # Right gutter list header
    gx = IMX + IW + 28
    gy = IMY + 6
    d.text((gx, gy), "Annotations", font=F_CAPT_B, fill=INK)
    d.line([(gx, gy + 24), (W - 30, gy + 24)], fill=HAIR, width=1)
    gy += 36

    # Draw markers + leaders + gutter entries
    for it in items:
        n   = it["n"]
        tx, ty = it["target"]
        TX  = IMX + tx
        TY  = IMY + ty
        # anchor on the gutter for this leader
        AX = IMX + IW + 6
        AY = gy + 8
        draw_leader(d, (TX, TY), (AX, AY))
        # marker
        draw_marker(d, TX, TY, n, ring_color)
        # gutter entry
        # numbered prefix in serif
        prefix = f"({n})"
        pw, _ = measure(d, prefix, F_CAPT_B)
        d.text((gx, gy), prefix, font=F_CAPT_B, fill=INK)
        d.text((gx + pw + 6, gy), it["tag"], font=F_META, fill=MUTED)
        gy += 20
        # body wrapped
        for ln in wrap(d, it["body"], F_CAPT, margin_right - 30):
            d.text((gx, gy), ln, font=F_CAPT, fill=INK); gy += 20
        gy += 10

    # Figure caption below the image
    cap_y = IMY + IH + 24
    d.line([(30, cap_y - 8), (W - 30, cap_y - 8)], fill=HAIR, width=1)
    cap = f"Figure.  {subtitle}  n = {len(items)} annotated findings."
    for ln in wrap(d, cap, F_CAPT, W - 60):
        d.text((30, cap_y), ln, font=F_CAPT, fill=INK); cap_y += 20
    # Methods micro-line
    cap_y += 4
    d.text((30, cap_y),
           "Methods: findings recorded against schemas/finding.schema.json; screenshots captured with Playwright at 1280 x 900 (desktop) and 390 x 844 (mobile).",
           font=F_META, fill=MUTED)

    c.save(out_png, optimize=True)
    print("wrote", out_png.name, "(", out_png.stat().st_size, "bytes )")


def compare(left_png, right_png, out_png, left_label, right_label, fig_title, subtitle, note):
    L = Image.open(left_png).convert("RGB")
    R = Image.open(right_png).convert("RGB")
    target_h = min(L.height, R.height, 820)
    def scale(im):
        w = int(im.width * (target_h / im.height))
        return im.resize((w, target_h), Image.LANCZOS)
    L2 = scale(L); R2 = scale(R)
    gutter = 24
    pad_x = 36
    pad_top = 100
    pad_bot = 110
    W = L2.width + R2.width + gutter + 2*pad_x
    H = target_h + pad_top + pad_bot
    c = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(c)
    # title
    d.text((pad_x, 28), fig_title, font=F_FIG, fill=INK)
    d.text((pad_x, 62), subtitle, font=F_META, fill=MUTED)
    d.line([(pad_x, 88), (W - pad_x, 88)], fill=HAIR, width=1)
    # panel captions
    d.text((pad_x, pad_top - 28), "(a) " + left_label, font=F_CAPT_B, fill=INK)
    d.text((pad_x + L2.width + gutter, pad_top - 28), "(b) " + right_label, font=F_CAPT_B, fill=INK)
    # images with hairline frames
    c.paste(L2, (pad_x, pad_top))
    c.paste(R2, (pad_x + L2.width + gutter, pad_top))
    d.rectangle([pad_x, pad_top, pad_x + L2.width - 1, pad_top + target_h - 1], outline=HAIR, width=1)
    d.rectangle([pad_x + L2.width + gutter, pad_top, pad_x + L2.width + gutter + R2.width - 1, pad_top + target_h - 1], outline=HAIR, width=1)
    # bottom caption
    cap_y = pad_top + target_h + 20
    d.line([(pad_x, cap_y - 8), (W - pad_x, cap_y - 8)], fill=HAIR, width=1)
    for ln in wrap(d, note, F_CAPT, W - 2*pad_x):
        d.text((pad_x, cap_y), ln, font=F_CAPT, fill=INK); cap_y += 20
    c.save(out_png, optimize=True)
    print("wrote", out_png.name, "(", out_png.stat().st_size, "bytes )")


# --- Before desktop (1280 x 1406): markers placed on the actual elements.
BEFORE = [
    {"n":1, "target":(640, 70),  "tag":"ui-accessibility-audit",
     "body":"No <title>, no html[lang]. Screen readers announce no page identity."},
    {"n":2, "target":(640, 220), "tag":"ui-slop-detector",
     "body":"Marketing hero in an authenticated product (46 px gradient headline, 'Get Started' CTA) occupies the first viewport."},
    {"n":3, "target":(110, 500), "tag":"ui-slop-detector / ui-visual-audit",
     "body":"KPIs are bare percentages. No reporting window, no baseline, no sample size. 5.0 NPS is out of range for the -100..+100 scale."},
    {"n":4, "target":(220, 820), "tag":"ui-visual-audit",
     "body":"#c7b9ff body text on dark-purple fails WCAG AA; same palette is reused for muted nav links and placeholders."},
    {"n":5, "target":(900, 840), "tag":"ui-responsive-audit",
     "body":"Fixed 860 px table, white-space: nowrap. With no viewport meta the mobile layout renders at 1230 px wide."},
    {"n":6, "target":(260, 1040),"tag":"ui-functional-audit",
     "body":"'Cancel' is a bare anchor without href; 'Load more' noop. Not keyboard-activatable, not verifiable."},
    {"n":7, "target":(800, 1300),"tag":"ui-dead-click-detection",
     "body":"'Send invite' click produces no DOM, network, or state change. before-idle.png and before-submitted.png are byte-identical."},
    {"n":8, "target":(540, 1340),"tag":"ui-state-validator",
     "body":"Form has one state: idle. No validation, no aria-invalid, no error region, no sending indicator, no success."},
    {"n":9, "target":(1040, 70), "tag":"ui-accessibility-audit",
     "body":"Nav anchors have no href and no landmark role; icon-only sign-in link has no accessible name."},
    {"n":10,"target":(320, 1060),"tag":"ui-visual-audit",
     "body":"Spend column mixes '$1.3K', '$2K+', '$80', '$440' - inconsistent units, no decimal alignment, column loses its ranking function."},
]

AFTER = [
    {"n":1, "target":(640, 70),  "tag":"ui-accessibility-audit",
     "body":"Title and lang set; icon-only buttons carry aria-label; avatar is a text badge."},
    {"n":2, "target":(640, 200), "tag":"ui-slop-detector",
     "body":"Marketing hero removed. Page starts with H1 'Analytics overview' and a subtitle that names the reporting window."},
    {"n":3, "target":(260, 280), "tag":"ui-slop-detector / ui-visual-audit",
     "body":"KPIs show label, value, and a delta pill with direction; NPS shows n = 612 respondents."},
    {"n":4, "target":(260, 500), "tag":"ui-visual-audit",
     "body":"Tokenised slate palette (--muted-foreground #475569) on white: measured >= 4.5:1 for every text class."},
    {"n":5, "target":(900, 550), "tag":"ui-responsive-audit",
     "body":"Viewport meta set. Grid collapses to a single column under 900 px; table lives inside a scroll container."},
    {"n":6, "target":(300, 720), "tag":"ui-functional-audit",
     "body":"'Show all 8' toggles rows and exposes aria-expanded. Cancel is a <button type='button'> resetting form state."},
    {"n":7, "target":(850, 850), "tag":"ui-dead-click-detection",
     "body":"Send invite becomes disabled with 'Sending...' and aria-busy, then announces 'Invite sent to ...' via aria-live=polite."},
    {"n":8, "target":(500, 850), "tag":"ui-state-validator",
     "body":"States: idle -> sending -> sent / error. aria-invalid and aria-describedby bind each error to its input."},
    {"n":9, "target":(90, 70),   "tag":"ui-accessibility-audit",
     "body":"<nav aria-label='Primary'> with real <button> elements; breadcrumb in the top bar; avatar labelled."},
    {"n":10,"target":(730, 620), "tag":"ui-visual-audit",
     "body":"Spend formatted with Intl.NumberFormat (USD, 2 dp), right-aligned, tabular-nums, one column header."},
]


annotate(SRC/"before-desktop-idle.png", SRC/"dashboard-before-annotated.png",
         "Figure 1a.  Pre-intervention baseline.",
         "AI-studio-pattern dashboard (Prisma AI). Captured with Playwright at 1280 x 900, full page.",
         BEFORE, DEFECT, margin_right=460, margin_top=100, margin_bottom=110)

annotate(SRC/"after-desktop-idle.png", SRC/"dashboard-after-annotated.png",
         "Figure 1b.  Post-intervention.",
         "shadcn/ui-style rebuild. Same data model, every finding addressed. Captured with Playwright at 1280 x 900, full page.",
         AFTER, OK, margin_right=460, margin_top=100, margin_bottom=110)

compare(SRC/"before-mobile-idle.png", SRC/"after-mobile-idle.png",
        SRC/"dashboard-mobile-compare.png",
        "Pre, 390 x 844 viewport", "Post, 390 x 844 viewport",
        "Figure 2.  Responsive audit.",
        "Mobile rendering (ui-responsive-audit).",
        "BEFORE: no viewport meta and a fixed 860 px table force the mobile browser to lay out at 1230 px; content overflows the screen. AFTER: viewport meta plus a grid-template-columns collapse (nav hides, KPIs become 2 x 2, table scrolls inside its card) produces a clean single-column 402 px layout.")

compare(SRC/"before-desktop-submitted.png", SRC/"after-desktop-submitted.png",
        SRC/"dashboard-submitted-compare.png",
        "Pre, after click", "Post, after click",
        "Figure 3.  Dead-click and state coverage.",
        "Effect of clicking 'Send invite' with empty fields (ui-dead-click-detection, ui-state-validator).",
        "BEFORE: click produces no DOM, network, or state change; the pre- and post-click frames are byte-identical. AFTER: the submit path validates the form, renders aria-invalid error text under each empty field, and the aria-live=polite status region announces the outcome.")
