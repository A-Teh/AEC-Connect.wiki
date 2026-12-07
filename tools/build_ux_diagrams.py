"""Draws images/ux-screen-flow.svg: how a user moves between screens
(straight connectors only). Edit NODES and the edge(...) calls, then re-run."""
import pathlib
from xml.sax.saxutils import escape

OUT = pathlib.Path(__file__).resolve().parent.parent / "images"
OUT.mkdir(exist_ok=True)
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
INK, MUTED, FAINT, FILL, LINE = "#1f2328", "#59636e", "#afb8c1", "#eaeef2", "#8c959f"
ACCENT = "#1f2328"


def t(x, y, s, size=11, fill=INK, weight="400", anchor="start", family=SANS):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>')


def r(x, y, w, h, fill="#ffffff", stroke=LINE, sw=1, rx=0, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')


# ---------------------------------------------------------------- wireframes
PW, PH = 240, 470          # phone width / height
GX, GY = 60, 90            # gaps between phones
M = 40                     # outer margin
IN = 14                    # inner padding


def screen(x0, y0, items):
    """Lays out a list of wireframe elements top to bottom inside one phone."""
    s = [r(x0, y0, PW, PH, stroke=INK, sw=1.5, rx=0)]
    y = y0
    w = PW - 2 * IN
    x = x0 + IN
    for kind, *a in items:
        if kind == "header":      # title bar, optional avatar
            s.append(r(x0, y, PW, 44, fill=FILL, stroke=INK, sw=1.5))
            s.append(t(x, y + 27, a[0], 13, weight="700"))
            if len(a) > 1 and a[1]:
                s.append(f'<circle cx="{x0 + PW - 26}" cy="{y + 22}" r="12" fill="#ffffff" stroke="{INK}"/>')
                s.append(t(x0 + PW - 26, y + 26, a[1], 9, weight="700", anchor="middle"))
            y += 44 + 12
        elif kind == "back":      # back-arrow bar
            s.append(r(x0, y, PW, 44, fill=FILL, stroke=INK, sw=1.5))
            s.append(t(x, y + 27, "←  " + a[0], 13, weight="700"))
            y += 44 + 12
        elif kind == "h":
            s.append(t(x, y + 14, a[0], 13, weight="700")); y += 22
        elif kind == "p":
            s.append(t(x, y + 11, a[0], 9.5, fill=MUTED)); y += 18
        elif kind == "label":
            s.append(t(x, y + 11, a[0], 9.5, weight="700", fill=MUTED)); y += 16
        elif kind == "input":
            s.append(r(x, y, w, 26, stroke=FAINT))
            s.append(t(x + 8, y + 17, a[0], 9.5, fill=MUTED)); y += 26 + 8
        elif kind == "button":
            primary = len(a) < 2 or a[1]
            s.append(r(x, y, w, 28, fill=ACCENT if primary else "#ffffff", stroke=INK))
            s.append(t(x0 + PW / 2, y + 18, a[0], 10, fill="#ffffff" if primary else INK, weight="700", anchor="middle"))
            y += 28 + 10
        elif kind == "link":
            s.append(t(x0 + PW / 2, y + 12, a[0], 9.5, fill=INK, anchor="middle")); y += 20
        elif kind == "divider":
            s.append(f'<line x1="{x}" y1="{y + 8}" x2="{x + w}" y2="{y + 8}" stroke="{FAINT}"/>')
            s.append(r(x0 + PW / 2 - 14, y + 1, 28, 14, stroke="none"))
            s.append(t(x0 + PW / 2, y + 12, a[0], 9, fill=MUTED, anchor="middle")); y += 22
        elif kind == "chips":
            cx = x
            for i, c in enumerate(a[0]):
                cw = len(c) * 6 + 18
                s.append(r(cx, y, cw, 20, fill=FILL if i == 0 else "#ffffff", stroke=INK if i == 0 else FAINT, rx=10))
                s.append(t(cx + cw / 2, y + 14, c, 9, anchor="middle"))
                cx += cw + 6
            y += 20 + 12
        elif kind == "tabs":
            half = w / 2
            for i, c in enumerate(a[0]):
                s.append(r(x + i * half, y, half, 24, fill=ACCENT if i == 0 else "#ffffff", stroke=INK))
                s.append(t(x + i * half + half / 2, y + 16, c, 9.5, fill="#ffffff" if i == 0 else INK, weight="700", anchor="middle"))
            y += 24 + 12
        elif kind == "card":      # title, status line, optional right-side button
            title, line = a[0], a[1]
            btn = a[2] if len(a) > 2 else None
            s.append(r(x, y, w, 50, stroke=FAINT))
            s.append(t(x + 10, y + 19, title, 10.5, weight="700"))
            s.append(t(x + 10, y + 37, line, 9, fill=MUTED))
            if btn:
                bw = len(btn) * 5.6 + 16
                s.append(r(x + w - bw - 8, y + 14, bw, 22, stroke=INK))
                s.append(t(x + w - bw / 2 - 8, y + 29, btn, 9, weight="700", anchor="middle"))
            y += 50 + 8
        elif kind == "row":       # avatar + two lines + action
            name, sub, act = a
            s.append(r(x, y, w, 40, stroke=FAINT))
            s.append(f'<circle cx="{x + 18}" cy="{y + 20}" r="10" fill="{FILL}" stroke="{FAINT}"/>')
            s.append(t(x + 36, y + 17, name, 10, weight="700"))
            s.append(t(x + 36, y + 31, sub, 8.5, fill=MUTED))
            if act:
                bw = len(act) * 5.6 + 14
                s.append(r(x + w - bw - 6, y + 10, bw, 20, stroke=INK))
                s.append(t(x + w - bw / 2 - 6, y + 24, act, 8.5, weight="700", anchor="middle"))
            y += 40 + 6
        elif kind == "toggle":    # label + switch
            s.append(r(x, y, w, 30, fill=FILL, stroke=FAINT))
            s.append(t(x + 10, y + 19, a[0], 10, weight="700"))
            s.append(r(x + w - 42, y + 8, 30, 14, fill=ACCENT, stroke=INK, rx=7))
            s.append(f'<circle cx="{x + w - 19}" cy="{y + 15}" r="5" fill="#ffffff"/>')
            y += 30 + 6
        elif kind == "badge":     # small pill at the right of the previous header
            bw = len(a[0]) * 5.8 + 16
            s.append(r(x0 + PW - IN - bw, y0 + 12, bw, 20, fill="#ffffff", stroke=INK, rx=10))
            s.append(t(x0 + PW - IN - bw / 2, y0 + 26, a[0], 9, weight="700", anchor="middle"))
        elif kind == "gap":
            y += a[0]
        elif kind == "nav":       # bottom navigation bar
            ny = y0 + PH - 44
            s.append(r(x0, ny, PW, 44, fill=FILL, stroke=INK, sw=1.5))
            for i, c in enumerate(a[0]):
                cx = x0 + PW / len(a[0]) * (i + 0.5)
                s.append(t(cx, ny + 27, c, 10, weight="700" if i == a[1] else "400",
                           fill=INK if i == a[1] else MUTED, anchor="middle"))
                if i == a[1]:
                    s.append(f'<line x1="{cx - 22}" y1="{ny + 4}" x2="{cx + 22}" y2="{ny + 4}" stroke="{INK}" stroke-width="3"/>')
        elif kind == "sheet":     # bottom sheet overlay (drawn dashed)
            sy = y0 + PH - 44 - a[0]
            s.append(r(x0 + 6, sy, PW - 12, a[0] - 6, fill="#ffffff", stroke=INK, dash="5 3"))
            s.append(t(x0 + 16, sy + 18, a[1], 10, weight="700"))
            s.append(t(x0 + 16, sy + 34, a[2], 9, fill=MUTED))
    return s


SCREENS = [
    ("Account Creation", "AccountCreation", [
        ("gap", 30), ("h", "Create Your Account"),
        ("p", "Sign up with your URI email to access"), ("p", "AEC tutoring services."), ("gap", 8),
        ("label", "URI Email"), ("input", "name@uri.edu"),
        ("label", "Password"), ("input", "••••••••"),
        ("label", "Confirm Password"), ("input", "••••••••"),
        ("button", "Create Account"), ("divider", "OR"),
        ("button", "Sign in with URI SSO", False), ("gap", 4),
        ("link", "Already have an account? Log In"), ("gap", 20),
        ("p", "AEC - Library Ground Floor")]),
    ("User Login", "UserLogin", [
        ("gap", 30), ("p", "AEC Connect · URI Library"), ("h", "Log in to your account"), ("gap", 10),
        ("label", "Email"), ("input", "name@uri.edu"),
        ("label", "Password"), ("input", "••••••••"), ("gap", 4),
        ("button", "Log In"), ("gap", 6),
        ("link", "Don't have an account? Sign Up")]),
    ("Profile Setup", "ProfileSetup", [
        ("header", "Edit Your Profile", "AB"),
        ("p", "Personalize your AEC experience"),
        ("link", "Switch to Receptionist View  (receptionist only)"),
        ("label", "Name"), ("input", "First Last"),
        ("label", "Major"), ("input", "Computer Science"),
        ("label", "Student ID"), ("input", "100123456"),
        ("label", "Phone Number"), ("input", "401-555-0100"),
        ("label", "Courses Seeking Tutoring"), ("input", "Search and add courses"),
        ("chips", ["CSC 305", "MTH 141"]),
        ("button", "Save"), ("button", "Log Out", False)]),
    ("Drop-In Dashboard", "DropInDashboard", [
        ("header", "AEC Connect", "AB"),
        ("label", "Find Your Course"), ("input", "Search courses"),
        ("chips", ["All", "CHM", "CSC", "MTH"]),
        ("label", "Active Tutoring Sections"),
        ("card", "CHM 101", "● Tutor on shift now", None),
        ("card", "CSC 305", "Next Available: Tue 1:00 PM", "Notify Me"),
        ("card", "MTH 141", "Currently Closed", "Notify Me"),
        ("card", "BIO 101", "● Tutor on shift now", None)]),
    ("Course Page", "CoursePage", [
        ("back", "CSC 305"),
        ("label", "On shift for this course"),
        ("row", "Tutor A", "Until 4:00 PM", None),
        ("gap", 8), ("p", "— or, when no tutor covers the course —"), ("gap", 4),
        ("p", "No tutor is currently on shift for this course"),
        ("button", "Find a Tutor with Related Experience"),
        ("row", "Tutor B", "Related experience: MTH 244", None),
        ("row", "Tutor C", "Related experience: CSC 212", None),
        ("button", "Notify Me When Available", False)]),
    ("Tutor Profile", "TutorCompetency", [
        ("back", "Tutor Profile"),
        ("h", "Tutor A"), ("p", "Short bio from the tutors collection."), ("gap", 6),
        ("label", "Subject Competencies"),
        ("chips", ["CHM 101", "CHM 102"]), ("chips", ["MTH 141", "MTH 142"]),
        ("gap", 6), ("p", "Who can edit this page: TBD (admin page)")]),
    ("Classes (reception)", "CloseOpenClasses", [
        ("header", "Classes", "AB"),
        ("chips", ["All", "Open", "Closed"]),
        ("toggle", "CHM"),
        ("card", "CHM 101", "Open · 1 checked in", "Close"),
        ("card", "CHM 102", "Open", "Close"),
        ("toggle", "CSC"),
        ("card", "CSC 305", "Open", "Close"),
        ("nav", ["Classes", "Check In"], 0)]),
    ("Check In (reception)", "CheckIn", [
        ("header", "Check In"), ("badge", "Here now: 2"),
        ("tabs", ["Student Drop-In", "Tutor Shift"]),
        ("input", "Search student ID"),
        ("label", "Recent check-ins"),
        ("row", "Student A", "CHM 101 · 3:37 PM", "Sign Out"),
        ("row", "Student B", "BIO 101 · 3:52 PM", "Sign Out"),
        ("sheet", 110, "Check in Student C", "Course: CSC 305   [Check In] [Cancel]"),
        ("nav", ["Classes", "Check In"], 1)]),
]

cols = 4
W = M * 2 + cols * PW + (cols - 1) * GX
rows = (len(SCREENS) + cols - 1) // cols
H = M + 30 + rows * (PH + GY) + 20
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
       r(0, 0, W, H, stroke="none"),
       t(M, M, "AEC Connect · screen wireframes (low fidelity)", 15, weight="700")]
for i, (title, page, items) in enumerate(SCREENS):
    cx, cy = M + (i % cols) * (PW + GX), M + 30 + (i // cols) * (PH + GY)
    svg += screen(cx, cy, items)
    svg.append(t(cx, cy + PH + 24, f"{i + 1}. {title}", 13, weight="700"))
    svg.append(t(cx, cy + PH + 42, page, 11, fill=MUTED, family=MONO))
svg.append("</svg>")

# --------------------------------------------------------------- screen flow
BW, BH = 210, 64
COLX = [40, 340, 680, 1020, 1360]
ROWY = [150, 380, 610]
BLUE, ORANGE, GREY = "#0969da", "#bc4c00", "#59636e"
NODES = {   # key: (col, row, title, page, role colour, role)
    "ac": (1, 0, "Account Creation", "AccountCreation", GREY, "everyone"),
    "ul": (1, 1, "User Login", "UserLogin", GREY, "everyone"),
    "ps": (2, 0, "Profile Setup", "ProfileSetup", BLUE, "signed in"),
    "db": (3, 0, "Drop-In Dashboard", "DropInDashboard", BLUE, "student"),
    "cp": (4, 0, "Course Page", "CoursePage", BLUE, "student"),
    "tp": (3, 1, "Tutor Profile", "TutorCompetency", BLUE, "student"),
    "cl": (2, 2, "Classes", "CloseOpenClasses", ORANGE, "receptionist"),
    "ci": (3, 2, "Check In", "CheckIn", ORANGE, "receptionist"),
}
def X(k): return COLX[NODES[k][0]]
def Y(k): return ROWY[NODES[k][1]]

W2, H2 = COLX[-1] + BW + 40, ROWY[-1] + BH + 150
f = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W2}" height="{H2}" viewBox="0 0 {W2} {H2}">',
     '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
     f'<path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker></defs>',
     r(0, 0, W2, H2, stroke="none"),
     t(40, 36, "AEC Connect · app screen flow", 15, weight="700")]

def edge(points, text=None, at=None, anchor="middle", dashed=False):
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)
    dash = ' stroke-dasharray="6 4"' if dashed else ""
    f.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="1.5"{dash} marker-end="url(#arr)"/>')
    if text:
        lines = text.split("\n")
        lx, ly = at
        wmax = max(len(l) for l in lines) * 6.2 + 10
        bx = lx - wmax / 2 if anchor == "middle" else lx - 4
        f.append(r(bx, ly - 12, wmax, len(lines) * 14 + 4, stroke="none"))
        for i, l in enumerate(lines):
            f.append(t(lx, ly + i * 14, l, 10.5, fill=MUTED, anchor=anchor, family=MONO))

# start + decision
sx, sy = 40 + BW / 2, ROWY[0] + BH / 2
f.append(f'<circle cx="{sx - 70}" cy="{sy}" r="9" fill="{INK}"/>')
f.append(t(sx - 70, sy + 28, "app opens", 10.5, fill=MUTED, anchor="middle"))
dx = sx + 20
f.append(f'<path d="M{dx - 42},{sy} L{dx},{sy - 32} L{dx + 42},{sy} L{dx},{sy + 32} Z" fill="#ffffff" stroke="{INK}" stroke-width="1.5"/>')
f.append(t(dx, sy - 2, "Signed", 10.5, weight="700", anchor="middle"))
f.append(t(dx, sy + 11, "in?", 10.5, weight="700", anchor="middle"))
edge([(sx - 61, sy), (dx - 42, sy)])
edge([(dx + 42, sy), (X("ac"), sy)], "no", (dx + 42 + (X("ac") - dx - 42) / 2, sy - 8))
top = 90
edge([(dx, sy - 32), (dx, top), (X("db") + BW / 2, top), (X("db") + BW / 2, Y("db"))],
     "yes", (dx + 10, top + 26), anchor="start")

ya, yb = Y("ac") + BH / 2 - 10, Y("ac") + BH / 2 + 12
# Account Creation <-> User Login
edge([(X("ac") + 70, Y("ac") + BH), (X("ac") + 70, Y("ul"))], "Log In\nlink", (X("ac") + 62, Y("ac") + BH + 70), anchor="end")
edge([(X("ac") + 140, Y("ul")), (X("ac") + 140, Y("ac") + BH)], "Sign Up\nlink", (X("ac") + 148, Y("ac") + BH + 70), anchor="start")
# -> Profile Setup
edge([(X("ac") + BW, ya), (X("ps"), ya)], "Create Account", ((X("ac") + BW + X("ps")) / 2, ya - 10))
edge([(X("ul") + BW, Y("ul") + BH / 2 + 12), (X("ps") + 110, Y("ul") + BH / 2 + 12), (X("ps") + 110, Y("ps") + BH)],
     "Log In", (X("ps") + 118, Y("ul") + BH / 2 - 20), anchor="start")
edge([(X("ps") + 40, Y("ps") + BH), (X("ps") + 40, Y("ul") + BH / 2 - 12), (X("ul") + BW, Y("ul") + BH / 2 - 12)],
     "Log Out", (X("ps") + 32, Y("ps") + BH + 60), anchor="end")
# Profile Setup <-> Dashboard
edge([(X("ps") + BW, ya), (X("db"), ya)], "Save\n(valid)", ((X("ps") + BW + X("db")) / 2, ya - 24))
edge([(X("db"), yb), (X("ps") + BW, yb)], "avatar", ((X("ps") + BW + X("db")) / 2, yb + 18))
# Dashboard <-> Course Page
edge([(X("db") + BW, ya), (X("cp"), ya)], "course card", ((X("db") + BW + X("cp")) / 2, ya - 10))
edge([(X("cp"), yb), (X("db") + BW, yb)], "back", ((X("db") + BW + X("cp")) / 2, yb + 18))
# Dashboard <-> Tutor Profile
edge([(X("db") + 80, Y("db") + BH), (X("db") + 80, Y("tp"))], "tutor\nchip", (X("db") + 72, Y("db") + BH + 70), anchor="end")
edge([(X("db") + 150, Y("tp")), (X("db") + 150, Y("db") + BH)], "back\narrow", (X("db") + 158, Y("db") + BH + 70), anchor="start")
# Profile Setup <-> Classes (receptionists)
edge([(X("ps") + 190, Y("ps") + BH), (X("ps") + 190, Y("cl"))], "Switch to\nReceptionist\nView", (X("ps") + 198, Y("cl") - 80), anchor="start")
edge([(X("ps") + 160, Y("cl")), (X("ps") + 160, Y("ps") + BH)], "avatar", (X("ps") + 152, Y("cl") - 40), anchor="end")
# Classes <-> Check In
yc, yd = Y("cl") + BH / 2 - 10, Y("cl") + BH / 2 + 12
edge([(X("cl") + BW, yc), (X("ci"), yc)], "nav: Check In", ((X("cl") + BW + X("ci")) / 2, yc - 10))
edge([(X("ci"), yd), (X("cl") + BW, yd)], "nav: Classes", ((X("cl") + BW + X("ci")) / 2, yd + 18))

for k, (c, rw, title, page, col, role) in NODES.items():
    x, y = COLX[c], ROWY[rw]
    f.append(r(x, y, BW, BH, stroke=INK, sw=1.5))
    f.append(r(x, y, 6, BH, fill=col, stroke=col))
    f.append(t(x + 18, y + 26, title, 13, weight="700"))
    f.append(t(x + 18, y + 45, page, 10.5, fill=MUTED, family=MONO))
    f.append(t(x + BW - 10, y + 18, role, 9.5, fill=col, anchor="end", weight="700"))

# admin page placeholder
ax, ay = COLX[4], ROWY[2]
f.append(r(ax, ay, BW, BH, stroke=FAINT, sw=1.5, dash="6 4"))
f.append(t(ax + 18, ay + 26, "Admin page", 13, weight="700", fill=MUTED))
f.append(t(ax + 18, ay + 45, "TBD · end of sprint", 10.5, fill=MUTED, family=MONO))

ly = H2 - 70
f.append(f'<line x1="40" y1="{ly - 22}" x2="{W2 - 40}" y2="{ly - 22}" stroke="#d1d9e0"/>')
for i, (col, text) in enumerate([(GREY, "Before sign-in"), (BLUE, "Student screens"), (ORANGE, "Receptionist screens")]):
    lx = 40 + i * 230
    f.append(r(lx, ly - 8, 6, 18, fill=col, stroke=col))
    f.append(t(lx + 16, ly + 6, text, 12))
f.append(t(40 + 3 * 230, ly + 6, "Arrows are labelled with the tap that moves the user.", 12, fill=MUTED))
f.append(t(40, ly + 32, "Pop-ups that stay on the same screen (check-in sheet, close-section dialog, ratings) are not shown.", 12, fill=MUTED))
f.append("</svg>")
(OUT / "ux-screen-flow.svg").write_text("\n".join(f), encoding="utf-8")
print("wrote", OUT / "ux-screen-flow.svg")
