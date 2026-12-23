from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

SRC = Path("c:/Users/harpa/Documents/Skills/ui-medic-skill/assets/demo")

def load_font(size):
    for name in ("segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"):
        try: return ImageFont.truetype(name, size)
        except Exception: pass
    return ImageFont.load_default()

F_TITLE = load_font(28)
F_HEAD  = load_font(20)
F_BODY  = load_font(15)
F_TAG   = load_font(13)

def label(draw, xy, text, color, bg=None):
    x, y = xy
    tw, th = draw.textbbox((0,0), text, font=F_TAG)[2:]
    if bg:
        draw.rectangle([x-6, y-3, x+tw+6, y+th+3], fill=bg)
    draw.text((x, y), text, font=F_TAG, fill=color)

def arrow(draw, start, end, color):
    draw.line([start, end], fill=color, width=2)
    # arrow head
    import math
    ang = math.atan2(end[1]-start[1], end[0]-start[0])
    L = 10
    for dx in (math.pi*0.85, -math.pi*0.85):
        ax = end[0] - L * math.cos(ang + dx)
        ay = end[1] - L * math.sin(ang + dx)
        draw.line([end, (ax, ay)], fill=color, width=2)

def annotate(src_png, out_png, title, strip_color, items):
    img = Image.open(src_png).convert("RGB")
    W = img.width + 420   # side panel
    H = img.height + 70   # top strip
    canvas = Image.new("RGB", (W, H), (246, 247, 249))
    d = ImageDraw.Draw(canvas)
    # Top strip
    d.rectangle([0, 0, W, 60], fill=strip_color)
    d.text((24, 18), title, font=F_TITLE, fill=(255,255,255))
    # Paste screenshot with a border
    canvas.paste(img, (0, 70))
    d.rectangle([0, 70, img.width-1, 70+img.height-1], outline=(209,213,219), width=1)
    # Panel header
    px = img.width + 20
    py = 70 + 12
    d.text((px, py), "Findings & subskills", font=F_HEAD, fill=(17,24,39))
    py += 36
    for it in items:
        tag, body, color, (ax, ay) = it["tag"], it["body"], it["color"], it["target"]
        # draw label chip on panel
        d.rectangle([px, py, px+60, py+22], fill=color)
        d.text((px+8, py+3), it["sev"], font=F_TAG, fill=(255,255,255))
        d.text((px+72, py+4), tag, font=F_BODY, fill=(17,24,39))
        py += 26
        # wrap body
        words = body.split()
        line = ""
        for w in words:
            tst = (line + " " + w).strip()
            if d.textbbox((0,0), tst, font=F_BODY)[2] > 380:
                d.text((px, py), line, font=F_BODY, fill=(55,65,81)); py += 18; line = w
            else:
                line = tst
        if line:
            d.text((px, py), line, font=F_BODY, fill=(55,65,81)); py += 18
        py += 10
        # draw a numbered marker on the screenshot at (ax, ay)
        n = it["n"]
        r = 13
        d.ellipse([ax-r, ay-r, ax+r, ay+r], fill=color, outline=(255,255,255), width=2)
        tw, th = d.textbbox((0,0), str(n), font=F_BODY)[2:]
        d.text((ax-tw/2, ay-th/2-1), str(n), font=F_BODY, fill=(255,255,255))
        # arrow from panel chip to marker
        arrow(d, (px-6, py-24), (ax+r, ay), color)
    canvas.save(out_png, optimize=True)
    print("wrote", out_png, "(", Path(out_png).stat().st_size, "bytes )")

RED    = (185, 28, 28)
ORANGE = (217, 119, 6)
BLUE   = (37, 99, 235)
GREEN  = (5, 150, 105)

# BEFORE - clicked frame (the one that shows nothing changed after a click = dead-click surface)
annotate(
    SRC / "before-clicked.png",
    SRC / "before-annotated.png",
    "BEFORE  ·  Save clicked, 1.2s later",
    (185, 28, 28),
    [
        {"n":1, "sev":"P1", "tag":"ui-dead-click-detection",
         "body":"Click produced no visible state transition. Button looks idle, no spinner, no disabled, no text change.",
         "color":RED, "target":(165, 70+248)},
        {"n":2, "sev":"P2", "tag":"ui-accessibility-audit",
         "body":"No aria-live region. Screen reader users get no feedback whether save succeeded or failed.",
         "color":ORANGE, "target":(300, 70+300)},
        {"n":3, "sev":"P2", "tag":"ui-state-validator",
         "body":"Missing states: saving / saved / error. Only an idle UI exists; the save action transitions nothing.",
         "color":ORANGE, "target":(165, 70+300)},
        {"n":4, "sev":"P3", "tag":"ui-functional-audit",
         "body":"Cancel is <a> without href. Keyboard activation fails; axe-core would flag it.",
         "color":BLUE, "target":(245, 70+260)},
    ],
)

# AFTER - clicked frame (showing the proper saving/saved feedback)
annotate(
    SRC / "after-clicked.png",
    SRC / "after-annotated.png",
    "AFTER  ·  Save clicked, 1.2s later",
    (5, 150, 105),
    [
        {"n":1, "sev":"OK", "tag":"ui-dead-click-detection",
         "body":"Button becomes disabled with 'Saving...' label; aria-busy is set. Click now has an obvious state transition.",
         "color":GREEN, "target":(165, 70+248)},
        {"n":2, "sev":"OK", "tag":"ui-accessibility-audit",
         "body":"role=status / aria-live=polite region announces 'Saved.' to assistive tech.",
         "color":GREEN, "target":(165, 70+320)},
        {"n":3, "sev":"OK", "tag":"ui-state-validator",
         "body":"States named: idle / saving / saved. Transitions observable in UI and in instrumentation events.",
         "color":GREEN, "target":(290, 70+248)},
        {"n":4, "sev":"OK", "tag":"ui-functional-audit",
         "body":"Cancel is a real control with href and onClick resetting state. Keyboard-activatable.",
         "color":GREEN, "target":(250, 70+260)},
    ],
)
