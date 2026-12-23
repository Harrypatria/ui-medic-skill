"""Annotate UI Medic before/after screenshots.

Nature/Springer visual language, but constrained: every marker sits on the
right edge of the app image; every leader line is a short horizontal stroke
into the annotation gutter. No line ever crosses the main UI.

Only the MAJOR findings are annotated (5 per side); less-important findings
are referenced in README Table 1 but not labelled on the figure.
"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # ml-ignore E01 derives repo root from script location, no absolute path
SRC = ROOT / "assets" / "demo"

def load_font(names, size):
    for n in names:
        try: return ImageFont.truetype(n, size)
        except Exception: pass
    return ImageFont.load_default()

SERIF = ["georgia.ttf", "times.ttf", "DejaVuSerif.ttf"]
SANS  = ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"]
F_FIG    = load_font(SERIF, 20)
F_CAPT   = load_font(SERIF, 12)
F_CAPT_B = load_font(SERIF, 12)
F_META   = load_font(SANS, 10)
F_MARK   = load_font(SERIF, 12)
F_TAG    = load_font(SANS, 10)

INK    = (15, 23, 42)
MUTED  = (71, 85, 105)
LEADER = (156, 163, 175)
DEFECT = (185, 28, 28)
OK     = (5, 120, 85)
HAIR   = (203, 213, 225)
BG     = (255, 255, 255)

def measure(d, text, font):
    bbox = d.textbbox((0, 0), text, font=font)
    return bbox[2]-bbox[0], bbox[3]-bbox[1]

def wrap(d, text, font, max_w):
    lines, line = [], ""
    for w in text.split():
        t = (line + " " + w).strip()
        if measure(d, t, font)[0] > max_w:
            if line: lines.append(line); line = w
            else: lines.append(t); line = ""
        else:
            line = t
    if line: lines.append(line)
    return lines

def marker(d, cx, cy, n, ring):
    r = 10
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=ring, outline=ring, width=1)
    tw, th = measure(d, str(n), F_MARK)
    d.text((cx - tw/2, cy - th/2 - 1), str(n), font=F_MARK, fill=BG)

def annotate_single(src_png, out_png, fig_title, fig_subtitle, items, ring, img_scale=0.78):
    """items: list of {n, row_y_ratio, tag, body}
    row_y_ratio is 0..1 position on the scaled image where the marker sits (vertical).
    The marker is placed just OUTSIDE the right edge of the image; a short
    horizontal leader connects it to the gutter entry.
    """
    im_full = Image.open(src_png).convert("RGB")
    # Scale image for the figure (keeps file size reasonable, keeps markers readable)
    new_w = int(im_full.width * img_scale)
    new_h = int(im_full.height * img_scale)
    img = im_full.resize((new_w, new_h), Image.LANCZOS)

    pad_l, pad_t = 30, 100
    gutter_gap = 44  # white space between image right edge and annotation panel
    panel_w = 420
    pad_r = 30

    # Panel contents need enough vertical room: measure first
    tmp = Image.new("RGB", (10,10))
    td = ImageDraw.Draw(tmp)
    panel_rows_h = []
    for it in items:
        head_h = 24  # chip + tag
        body_lines = wrap(td, it["body"], F_CAPT, panel_w - 20)
        total = head_h + len(body_lines) * 18 + 10
        panel_rows_h.append(max(total, 70))

    total_panel_h = sum(panel_rows_h) + 40  # top header
    content_h = max(img.height, total_panel_h)
    H = pad_t + content_h + 160  # caption area
    W = pad_l + img.width + gutter_gap + panel_w + pad_r

    c = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(c)

    # Fig title
    d.text((pad_l, 28), fig_title, font=F_FIG, fill=INK)
    d.text((pad_l, 62), fig_subtitle, font=F_META, fill=MUTED)
    d.line([(pad_l, 88), (W-pad_r, 88)], fill=HAIR, width=1)

    # Image frame
    img_x, img_y = pad_l, pad_t
    c.paste(img, (img_x, img_y))
    d.rectangle([img_x, img_y, img_x + img.width - 1, img_y + img.height - 1],
                outline=HAIR, width=1)

    # Panel header
    panel_x = img_x + img.width + gutter_gap
    panel_y = img_y
    d.text((panel_x, panel_y - 4), "Annotations (right-hand side only)", font=F_CAPT_B, fill=INK)
    d.line([(panel_x, panel_y + 22), (panel_x + panel_w - 20, panel_y + 22)], fill=HAIR, width=1)

    # Place each entry; keep rows vertically ordered.
    # Compute desired y for each marker (centre of each row in the image) and
    # a matching gutter entry y.  Entries may need to shift slightly to avoid
    # vertical overlap; we lay them out top-down by sorted row_y_ratio.
    entries = sorted(enumerate(items), key=lambda t: t[1]["row_y_ratio"])
    panel_cursor = panel_y + 36
    for order_i, (orig_i, it) in enumerate(entries):
        row_y = img_y + int(it["row_y_ratio"] * img.height)
        marker_x = img_x + img.width + 16  # safely outside the image edge
        # Panel entry occupies this block
        row_h = panel_rows_h[orig_i]
        entry_y = max(panel_cursor, row_y - row_h // 2)
        panel_cursor = entry_y + row_h

        # Short horizontal leader from marker (right edge of image) to panel entry
        leader_start = (img_x + img.width + 2, row_y)
        leader_elbow = (marker_x + 14, row_y)
        leader_end   = (panel_x - 6, entry_y + 10)
        d.line([leader_start, leader_elbow], fill=LEADER, width=1)
        d.line([leader_elbow, (leader_elbow[0], leader_end[1])], fill=LEADER, width=1)
        d.line([(leader_elbow[0], leader_end[1]), leader_end], fill=LEADER, width=1)

        # Marker on right edge
        marker(d, marker_x, row_y, it["n"], ring)

        # Panel entry: (n) tag  then body wrapped
        prefix = f"({it['n']})"
        pw, _ = measure(d, prefix, F_CAPT_B)
        d.text((panel_x, entry_y), prefix, font=F_CAPT_B, fill=INK)
        d.text((panel_x + pw + 6, entry_y), it["tag"], font=F_META, fill=MUTED)
        ey = entry_y + 20
        for ln in wrap(d, it["body"], F_CAPT, panel_w - 20):
            d.text((panel_x, ey), ln, font=F_CAPT, fill=INK); ey += 18

    # Caption below the image
    cap_y = img_y + img.height + 24
    d.line([(pad_l, cap_y - 8), (W - pad_r, cap_y - 8)], fill=HAIR, width=1)
    cap = f"{fig_subtitle}  n = {len(items)} annotated major findings."
    for ln in wrap(d, cap, F_CAPT, W - 60):
        d.text((pad_l, cap_y), ln, font=F_CAPT, fill=INK); cap_y += 18
    d.text((pad_l, cap_y + 6),
           "Markers lie on the right edge; leader lines are horizontal. Minor findings (n = 5) are listed in README Table 1.",
           font=F_META, fill=MUTED)

    c.save(out_png, optimize=True)
    print("wrote", out_png.name, "(", out_png.stat().st_size, "bytes )")


def compare(left_png, right_png, out_png, left_label, right_label, fig_title, fig_subtitle, caption, target_h=820):
    L = Image.open(left_png).convert("RGB")
    R = Image.open(right_png).convert("RGB")
    def scale(im):
        h = min(im.height, target_h)
        w = int(im.width * (h / im.height))
        return im.resize((w, h), Image.LANCZOS)
    L2 = scale(L); R2 = scale(R)
    pad_x = 36; gutter = 36; pad_top = 110; pad_bot = 120
    W = L2.width + R2.width + gutter + 2*pad_x
    H = max(L2.height, R2.height) + pad_top + pad_bot
    c = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(c)
    d.text((pad_x, 28), fig_title, font=F_FIG, fill=INK)
    d.text((pad_x, 62), fig_subtitle, font=F_META, fill=MUTED)
    d.line([(pad_x, 88), (W - pad_x, 88)], fill=HAIR, width=1)
    d.text((pad_x, pad_top - 28), "(a) " + left_label, font=F_CAPT_B, fill=INK)
    d.text((pad_x + L2.width + gutter, pad_top - 28), "(b) " + right_label, font=F_CAPT_B, fill=INK)
    c.paste(L2, (pad_x, pad_top))
    c.paste(R2, (pad_x + L2.width + gutter, pad_top))
    d.rectangle([pad_x, pad_top, pad_x + L2.width - 1, pad_top + L2.height - 1], outline=HAIR, width=1)
    d.rectangle([pad_x + L2.width + gutter, pad_top, pad_x + L2.width + gutter + R2.width - 1, pad_top + R2.height - 1], outline=HAIR, width=1)
    cap_y = max(L2.height, R2.height) + pad_top + 20
    d.line([(pad_x, cap_y - 8), (W - pad_x, cap_y - 8)], fill=HAIR, width=1)
    for ln in wrap(d, caption, F_CAPT, W - 2*pad_x):
        d.text((pad_x, cap_y), ln, font=F_CAPT, fill=INK); cap_y += 18
    c.save(out_png, optimize=True)
    print("wrote", out_png.name, "(", out_png.stat().st_size, "bytes )")


# === Major findings (5 per side), ordered by row_y_ratio top-down ===

BEFORE_MAJOR = [
    {"n":1, "row_y_ratio":0.19, "tag":"ui-slop-detector / ui-visual-audit",
     "body":"Marketing hero in an authenticated product. 'Transform Your Data into Insights' headline and 'Get Started' CTA occupy the top viewport that should hold actionable metrics."},
    {"n":2, "row_y_ratio":0.34, "tag":"ui-slop-detector",
     "body":"KPIs are decorative. '73%', '+12%', '5.0 NPS' carry no reporting window, no baseline, no sample size; NPS 5.0 is outside the -100..+100 scale."},
    {"n":3, "row_y_ratio":0.56, "tag":"ui-accessibility-audit",
     "body":"WCAG AA failure across the chrome: #c7b9ff body text on dark purple. No <title>, no html[lang], no alt text, placeholder-only inputs."},
    {"n":4, "row_y_ratio":0.74, "tag":"ui-visual-audit",
     "body":"Spend column mixes units ($1.3K, $2K+, $80, $440). No tabular numerics, no decimal alignment; the column no longer functions as a ranking."},
    {"n":5, "row_y_ratio":0.92, "tag":"ui-dead-click-detection / ui-state-validator",
     "body":"'Send invite' is a dead click. Comparing idle vs post-click frames pixel-wise shows a difference only in a 2 px button :active decoration; no validation, no aria-live, no sending state, no network request."},
]

AFTER_MAJOR = [
    {"n":1, "row_y_ratio":0.17, "tag":"ui-slop-detector / ui-visual-audit",
     "body":"Marketing hero removed. H1 'Analytics overview' with a subtitle naming the reporting window (Oct 1-31, 2026) and refresh cadence."},
    {"n":2, "row_y_ratio":0.30, "tag":"ui-slop-detector",
     "body":"KPIs now have label, value, direction-tagged delta pill, and a sample-size footnote (NPS n = 612). All numerals tabular-nums."},
    {"n":3, "row_y_ratio":0.55, "tag":"ui-accessibility-audit",
     "body":"lang=en, <title> set, icon-only buttons carry aria-label, breadcrumb, visually-hidden label on search; tokenised slate palette passes WCAG AA."},
    {"n":4, "row_y_ratio":0.70, "tag":"ui-visual-audit",
     "body":"Spend formatted with Intl.NumberFormat(USD, 2dp), right-aligned, tabular-nums, single consistent column header 'Spend (Oct)'."},
    {"n":5, "row_y_ratio":0.90, "tag":"ui-dead-click-detection / ui-state-validator",
     "body":"Submit validates, disables the button with aria-busy, renders inline aria-invalid errors, then announces success via role=status aria-live=polite."},
]

annotate_single(
    SRC/"before-desktop-idle.png", SRC/"dashboard-before-annotated.png",
    "Figure 1a.  Pre-intervention baseline.",
    "AI-studio-pattern dashboard. Markers 1-5 point at major findings; see Table 1 for the full catalogue.",
    BEFORE_MAJOR, DEFECT, img_scale=0.72,
)

annotate_single(
    SRC/"after-desktop-idle.png", SRC/"dashboard-after-annotated.png",
    "Figure 1b.  Post-intervention.",
    "shadcn/ui-style rebuild built against the findings file. Markers 1-5 confirm each major finding is resolved.",
    AFTER_MAJOR, OK, img_scale=0.80,
)

compare(
    SRC/"before-mobile-idle.png", SRC/"after-mobile-idle.png",
    SRC/"dashboard-mobile-compare.png",
    "390 x 844 viewport (BEFORE)", "390 x 844 viewport (AFTER)",
    "Figure 2.  Responsive audit (ui-responsive-audit).",
    "Mobile rendering at a 390 px viewport. Image widths are the actual rendered body widths.",
    "BEFORE: missing viewport meta and a fixed 860 px table force the mobile browser to lay out at 1230 px; the entire page horizontally scrolls. AFTER: viewport meta plus a grid collapse (nav hides, KPIs become 2 x 2, table scrolls inside its card) yields a clean 402 px layout.",
    target_h=820,
)

compare(
    SRC/"before-desktop-submitted.png", SRC/"after-desktop-submitted.png",
    SRC/"dashboard-submitted-compare.png",
    "After clicking Send invite (BEFORE)", "After clicking Send invite (AFTER)",
    "Figure 3.  Dead-click and state coverage.",
    "Effect of clicking 'Send invite' with empty fields (ui-dead-click-detection, ui-state-validator).",
    "BEFORE: pre- and post-click frames have identical SHA256 hashes - no DOM, network, or state change occurs. AFTER: the submit path validates the form, renders aria-invalid error text under each empty field, and the aria-live=polite status region announces the outcome.",
    target_h=820,
)
