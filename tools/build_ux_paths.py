"""Builds images/paths/*.png: one filmstrip per user path, made from the
(already redacted) screenshots in images/screens/, joined by arrows labeled
with the tap that moves the user on."""
import pathlib
import textwrap
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent.parent
SCREENS = HERE / "images" / "screens"
OUT = HERE / "images" / "paths"
OUT.mkdir(parents=True, exist_ok=True)

FONT = "C:/Windows/Fonts/segoeui.ttf"
BOLD = "C:/Windows/Fonts/segoeuib.ttf"
f_title = ImageFont.truetype(BOLD, 22)
f_step = ImageFont.truetype(BOLD, 15)
f_tap = ImageFont.truetype(FONT, 14)
f_num = ImageFont.truetype(BOLD, 14)

INK, MUTED, LINE = (31, 35, 40), (89, 99, 110), (209, 217, 224)
SHOT_W, GAP, M = 190, 150, 30

PATHS = {
    "path-1-first-visit": ("Path 1 · First visit (new student)", [
        ("01-account-creation.png", "Account Creation"),
        ("Create Account", None),
        ("03-profile-setup.png", "Profile Setup"),
        ("Save (all fields valid)", None),
        ("04-dashboard.png", "Drop-In Dashboard"),
    ]),
    "path-2-golden-path": ("Path 2 · Golden path (tutor on shift)", [
        ("04-dashboard.png", "Drop-In Dashboard"),
        ("tap a course card marked Available Now", None),
        ("05-course-page-tutor-on-shift.png", "Course Page"),
    ]),
    "path-3-no-tutor": ("Path 3 · No tutor on shift (AI matching)", [
        ("04-dashboard.png", "Drop-In Dashboard"),
        ("tap a course marked Currently Unavailable", None),
        ("06-course-page-no-tutor.png", "Course Page: no tutor"),
        ("Find a Tutor with Related Experience", None),
        ("07-course-page-related-tutors.png", "Related tutors"),
    ]),
    "path-4-reception": ("Path 4 · Receptionist shift", [
        ("02-user-login.png", "User Login"),
        ("Log In", None),
        ("03-profile-setup.png", "Profile Setup"),
        ("Switch to Receptionist View", None),
        ("09-classes.png", "Classes"),
        ("Check In tab", None),
        ("10-check-in.png", "Check In"),
    ]),
}


def build(key, title, steps):
    shots = [s for s in steps if s[1]]
    taps = [s[0] for s in steps if not s[1]]
    imgs = []
    for f, _ in shots:
        im = Image.open(SCREENS / f).convert("RGB")
        imgs.append(im.resize((SHOT_W, round(im.height * SHOT_W / im.width)), Image.LANCZOS))
    shot_h = max(i.height for i in imgs)
    W = M * 2 + len(imgs) * SHOT_W + (len(imgs) - 1) * GAP
    top = M
    H = top + shot_h + 64
    canvas = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(canvas)
    # The wiki page gives each path its own heading, so the image carries no title.

    for i, (im, (_, label)) in enumerate(zip(imgs, shots)):
        x = M + i * (SHOT_W + GAP)
        canvas.paste(im, (x, top))
        # numbered caption under each screen
        cy = top + shot_h + 14
        d.ellipse([x, cy, x + 22, cy + 22], fill=INK)
        n = str(i + 1)
        d.text((x + 11, cy + 11), n, font=f_num, fill="white", anchor="mm")
        d.text((x + 30, cy + 11), label, font=f_step, fill=INK, anchor="lm")

    for i, tap in enumerate(taps):
        x0 = M + (i + 1) * SHOT_W + i * GAP + 12
        x1 = x0 + GAP - 24
        y = top + shot_h // 2
        d.line([(x0, y), (x1 - 2, y)], fill=INK, width=3)
        d.polygon([(x1, y), (x1 - 12, y - 7), (x1 - 12, y + 7)], fill=INK)
        lines = textwrap.wrap(tap, 16)
        for j, line in enumerate(reversed(lines)):
            d.text(((x0 + x1) / 2, y - 14 - j * 18), line, font=f_tap, fill=MUTED, anchor="ms")

    canvas.save(OUT / f"{key}.png", optimize=True)
    print(key, canvas.size)


for key, (title, steps) in PATHS.items():
    build(key, title, steps)
