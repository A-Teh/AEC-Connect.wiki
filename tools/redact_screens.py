"""Copies the raw Test Mode captures into images/screens/ and blurs personal details
(real people's names, initials, bios, student IDs, phone numbers) so the public wiki
shows the layout without identifying anyone."""
import pathlib, sys
from PIL import Image, ImageFilter

src = pathlib.Path(sys.argv[1]); dst = pathlib.Path(__file__).resolve().parent.parent / "images" / "screens"
dst.mkdir(parents=True, exist_ok=True)

def hide(img, box, pad=4):
    x0, y0, x1, y1 = box
    box = (max(x0 - pad, 0), max(y0 - pad, 0), min(x1 + pad, img.width), min(y1 + pad, img.height))
    region = img.crop(box)
    w, h = region.size
    small = region.resize((max(w // 14, 1), max(h // 14, 1)), Image.BILINEAR)
    region = small.resize((w, h), Image.NEAREST).filter(ImageFilter.GaussianBlur(5))
    img.paste(region, box)

SHOTS = {  # output name: (raw file, boxes to hide)
    "01-account-creation.png": ("screenshot-1796684169467-0.png", []),
    "02-user-login.png": ("screenshot-1796684184220-4.png", []),
    "03-profile-setup.png": ("screenshot-1796684660847-11.png", [(82, 290, 210, 314), (82, 468, 200, 492), (82, 534, 225, 558)]),
    "04-dashboard.png": ("screenshot-1796684627954-8.png", [(116, 411, 195, 432)]),
    "05-course-page-tutor-on-shift.png": ("screenshot-1796684570463-6.png", [(140, 153, 225, 172)]),
    "06-course-page-no-tutor.png": ("screenshot-1796684627957-9.png", []),
    "07-course-page-related-tutors.png": ("screenshot-1796684643947-10.png", [(120, 238, 245, 260), (120, 385, 245, 407)]),
    "08-tutor-profile.png": ("screenshot-1796684598802-7.png", [(138, 122, 228, 208), (98, 208, 268, 242), (30, 282, 322, 327)]),
    "09-classes.png": ("screenshot-1796684682313-13.png", []),
    "10-check-in.png": ("screenshot-1796684692457-14.png", [(98, 358, 184, 379)]),
}
for out, (raw, boxes) in SHOTS.items():
    img = Image.open(src / raw).convert("RGB")
    for b in boxes:
        hide(img, b)
    img.save(dst / out, optimize=True)
    print(out, img.size, len(boxes), "areas hidden")
