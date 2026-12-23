"""Annotate UI Medic before/after demo screenshots with subskill markers.

Reads raw Playwright screenshots from assets/demo/ and writes annotated
composites that feed the README comparison. Stdlib + Pillow only.
"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

ROOT = Path("c:/Users/harpa/Documents/Skills/ui-medic-skill")
SRC = ROOT / "assets" / "demo"

def load(size):
    for name in ("segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"):
        try: return ImageFont.truetype(name, size)
        except Exception: pass
    return ImageFont.load_default()

F_TITLE = load(26)
F_HEAD  = load(18)
F_BODY  = load(13)
F_TAG   = load(12)

RED    = (185, 28, 28)
ORANGE = (217, 119, 6)
BLUE   = (37, 99, 235)
TEAL   = (13, 148, 136)
GREEN  = (5, 150, 105)
GRAY   = (75, 85, 99)

def tbbox(d, text, font):
    bbox = d.textbbox((0,0), text, font=font)
    return bbox[2]-bbox[0], bbox[3]-bbox[1]

def chip(d, x, y, text, color):
    tw, th = tbbox(d, text, F_TAG)
    d.rounded_rectangle([x, y, x+tw+14, y+th+8], radius=6, fill=color)
    d.text((x+7, y+3), text, font=F_TAG, fill=(255,255,255))
    return x+tw+14, y+th+8

def arrow(d, start, end, color, w=2):
    import math
    d.line([start, end], fill=color, width=w)
    ang = math.atan2(end[1]-start[1], end[0]-start[0])
    L = 11
    for dx in (math.pi*0.85, -math.pi*0.85):
        ax = end[0] - L * math.cos(ang + dx)
        ay = end[1] - L * math.sin(ang + dx)
        d.line([end, (ax, ay)], fill=color, width=w)

def marker(d, x, y, n, color):
    r = 14
    d.ellipse([x-r, y-r, x+r, y+r], fill=color, outline=(255,255,255), width=2)
    tw, th = tbbox(d, str(n), F_BODY)
    d.text((x-tw/2, y-th/2-1), str(n), font=F_BODY, fill=(255,255,255))

def wrap(d, text, font, max_w):
    out, line = [], ""
    for w in text.split():
        t = (line + " " + w).strip()
        if tbbox(d, t, font)[0] > max_w:
            out.append(line); line = w
        else:
            line = t
    if line: out.append(line)
    return out

def annotate_single(src_png, out_png, title, strip_color, items, panel_w=440, panel_bg=(249,250,251)):
    img = Image.open(src_png).convert("RGB")
    W = img.width + panel_w
    H = img.height + 64
    c = Image.new("RGB", (W, H), panel_bg)
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 54], fill=strip_color)
    d.text((22, 15), title, font=F_TITLE, fill=(255,255,255))
    c.paste(img, (0, 64))
    d.rectangle([0, 64, img.width-1, 64+img.height-1], outline=(209,213,219), width=1)

    px = img.width + 20
    py = 64 + 12
    d.text((px, py), "Findings & subskills", font=F_HEAD, fill=(17,24,39)); py += 28

    for it in items:
        n = it["n"]; sev = it["sev"]; tag = it["tag"]; body = it["body"]
        color = it["color"]; tx, ty = it["target"]
        # chip + title
        _, ch = chip(d, px, py, sev, color)
        d.text((px + 48, py + 2), tag, font=F_BODY, fill=(17,24,39))
        py += ch + 2
        for line in wrap(d, body, F_BODY, panel_w - 40):
            d.text((px, py), line, font=F_BODY, fill=(55,65,81)); py += 17
        py += 10
        # marker on screenshot; panel-to-marker arrow
        marker(d, tx, ty + 64, n, color)  # +64 accounts for top strip
        arrow(d, (px - 6, py - 22), (tx + 14, ty + 64), color)
    c.save(out_png, optimize=True)
    print("wrote", out_png.name, "(", out_png.stat().st_size, "bytes )")


def side_by_side(left_png, right_png, out_png, left_label, right_label, note=""):
    L = Image.open(left_png).convert("RGB")
    R = Image.open(right_png).convert("RGB")
    # Scale both to same height
    target_h = min(L.height, R.height, 900)
    def scale(im):
        w = int(im.width * (target_h / im.height))
        return im.resize((w, target_h), Image.LANCZOS)
    L2 = scale(L); R2 = scale(R)
    gutter = 20
    W = L2.width + R2.width + gutter
    header_h = 48
    note_h = 32 if note else 0
    H = target_h + header_h + note_h + 24
    c = Image.new("RGB", (W, H), (255,255,255))
    d = ImageDraw.Draw(c)
    # Headers
    d.rectangle([0, 0, L2.width, header_h], fill=(185,28,28))
    d.rectangle([L2.width+gutter, 0, W, header_h], fill=(5,150,105))
    d.text((18, 13), left_label, font=F_TITLE, fill=(255,255,255))
    d.text((L2.width + gutter + 18, 13), right_label, font=F_TITLE, fill=(255,255,255))
    c.paste(L2, (0, header_h))
    c.paste(R2, (L2.width + gutter, header_h))
    if note:
        d.text((16, header_h + target_h + 10), note, font=F_BODY, fill=(55,65,81))
    c.save(out_png, optimize=True)
    print("wrote", out_png.name, "(", out_png.stat().st_size, "bytes )")


# === Annotations tuned to the BEFORE desktop screenshot (1420x961) ===
BEFORE_ITEMS = [
    {"n":1,  "sev":"P2", "tag":"ui-accessibility-audit",  "color":RED,
     "body":"<html> has no lang. No <title>. Avatar is an <img> with no alt. Icon-only buttons have no accessible name.",
     "target":(1180, 60)},
    {"n":2,  "sev":"P2", "tag":"ui-visual-audit", "color":RED,
     "body":"Hero gradient and KPI blocks have no clear hierarchy. Decorative photo carries no information.",
     "target":(540, 190)},
    {"n":3,  "sev":"P2", "tag":"ui-slop-detector", "color":ORANGE,
     "body":"KPIs are bare percentages with no time window, baseline, or sample size. '5.0 NPS' and '73%' read as decoration, not data.",
     "target":(1100, 200)},
    {"n":4,  "sev":"P3", "tag":"ui-design-governance", "color":ORANGE,
     "body":"Three different button styles (gradient, flat gray, bare anchor). Text colour #c0c0c0 on white fails WCAG AA contrast.",
     "target":(170, 320)},
    {"n":5,  "sev":"P2", "tag":"ui-responsive-audit", "color":RED,
     "body":"No viewport meta. Table is pinned at 860px width. On a 390px mobile viewport the whole page scales to 1420px and content overflows.",
     "target":(900, 600)},
    {"n":6,  "sev":"P2", "tag":"ui-functional-audit", "color":RED,
     "body":"'Load more' has an onClick that does nothing. 'Cancel' is an anchor with no href, not keyboard-activatable.",
     "target":(880, 760)},
    {"n":7,  "sev":"P1", "tag":"ui-dead-click-detection", "color":RED,
     "body":"'Send invite' click produces no DOM, network, or state change. No disabled, no spinner, no feedback.",
     "target":(1100, 870)},
    {"n":8,  "sev":"P2", "tag":"ui-state-validator", "color":ORANGE,
     "body":"Form has no idle / sending / sent / error states. No validation, no aria-invalid, no error region.",
     "target":(650, 870)},
    {"n":9,  "sev":"P3", "tag":"ui-network-inspector", "color":BLUE,
     "body":"Avatar src returns 404 (httpbin.org/status/404). Broken image is rendered silently.",
     "target":(1340, 40)},
    {"n":10, "sev":"P2", "tag":"ui-friction-detection", "color":ORANGE,
     "body":"Search input has placeholder-only labelling with #c0c0c0 text on white; many users will not realise it is a search field.",
     "target":(400, 40)},
]

AFTER_ITEMS = [
    {"n":1,  "sev":"OK", "tag":"ui-accessibility-audit",  "color":GREEN,
     "body":"lang=en, <title> set, icon-only buttons carry aria-label, avatar is a text badge with aria-label.",
     "target":(1180, 60)},
    {"n":2,  "sev":"OK", "tag":"ui-visual-audit", "color":GREEN,
     "body":"KPI grid replaces the hero. Each tile carries an uppercase label, a bold number, and a delta line with direction.",
     "target":(540, 190)},
    {"n":3,  "sev":"OK", "tag":"ui-slop-detector", "color":GREEN,
     "body":"KPIs now name the window (Oct 1 to 31, 2026), the baseline (prior 30 days), and sample size (n = 612 for NPS).",
     "target":(1100, 200)},
    {"n":4,  "sev":"OK", "tag":"ui-design-governance", "color":GREEN,
     "body":"Single primary + single secondary palette driven by CSS variables. Text uses --muted (#4b5563) on white, passes WCAG AA.",
     "target":(170, 320)},
    {"n":5,  "sev":"OK", "tag":"ui-responsive-audit", "color":GREEN,
     "body":"viewport meta set. CSS grid collapses to a single column under 860px. Table scrolls inside its card, body never overflows.",
     "target":(900, 500)},
    {"n":6,  "sev":"OK", "tag":"ui-functional-audit", "color":GREEN,
     "body":"'Load more' toggles rows shown and exposes aria-expanded. 'Cancel' is a <button type=button> that resets form state.",
     "target":(600, 660)},
    {"n":7,  "sev":"OK", "tag":"ui-dead-click-detection", "color":GREEN,
     "body":"Send invite becomes disabled with 'Sending...' and aria-busy, then announces 'Invite sent to ...' via aria-live=polite.",
     "target":(1100, 790)},
    {"n":8,  "sev":"OK", "tag":"ui-state-validator", "color":GREEN,
     "body":"Explicit idle / sending / sent states. Submit validates and sets aria-invalid + error text via aria-describedby.",
     "target":(650, 790)},
    {"n":9,  "sev":"OK", "tag":"ui-network-inspector", "color":GREEN,
     "body":"No external avatar fetch. Static text badge means zero broken image requests.",
     "target":(1230, 40)},
    {"n":10, "sev":"OK", "tag":"ui-friction-detection", "color":GREEN,
     "body":"Search has a (visually hidden but screen-reader accessible) <label>, higher-contrast placeholder, descriptive example text.",
     "target":(400, 40)},
]

annotate_single(SRC/"before-desktop-idle.png", SRC/"dashboard-before-annotated.png",
                "BEFORE  ·  Prisma analytics (desktop)", RED, BEFORE_ITEMS, panel_w=440)
annotate_single(SRC/"after-desktop-idle.png",  SRC/"dashboard-after-annotated.png",
                "AFTER  ·  Prisma analytics (desktop)",  GREEN, AFTER_ITEMS, panel_w=440)

side_by_side(SRC/"before-mobile-idle.png", SRC/"after-mobile-idle.png",
             SRC/"dashboard-mobile-compare.png",
             "BEFORE mobile (390px)", "AFTER mobile (390px)",
             note="ui-responsive-audit: BEFORE has no viewport meta and a 860px fixed table, so the page renders at 1420px wide and overflows. AFTER collapses the grid, hides the sidebar, and keeps the table inside a scroll container.")

side_by_side(SRC/"before-desktop-submitted.png", SRC/"after-desktop-submitted.png",
             SRC/"dashboard-submitted-compare.png",
             "BEFORE: clicked Send invite", "AFTER: clicked Send invite",
             note="ui-dead-click-detection + ui-state-validator: BEFORE produced no DOM, network, or state change. AFTER shows aria-invalid errors next to each empty field and announces the outcome via aria-live=polite.")
