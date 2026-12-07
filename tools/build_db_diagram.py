"""Draws images/database-diagram.svg: Firestore collections on a fixed grid,
joined only by horizontal and vertical connectors."""
import pathlib
from xml.sax.saxutils import escape

BOX_W, COL_GAP, ROW_GAP = 270, 150, 70
HEAD_H, ROW_H, PAD = 34, 21, 10
MARGIN = 30
FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"

INK, MUTED, LINE, HEAD, REF, SUB = "#1f2328", "#59636e", "#8c959f", "#f6f8fa", "#0969da", "#8250df"

# (name, grid col, grid row, subcollection?, fields)
ENTITIES = [
    ("subjects", 0, 0, False, [
        ("abbreviation", "string"), ("is_open", "boolean"),
        ("updated_at", "timestamp"), ("updated_by", "→ users")]),
    ("courses", 1, 0, False, [
        ("course_code", "string"), ("course_name", "string"), ("description", "string"),
        ("subject", "string"), ("is_active", "boolean"), ("is_open", "boolean"),
        ("has_available_tutor", "boolean"), ("available_tutors", "→ tutors[]"),
        ("availability_updated_at", "timestamp")]),
    ("tutors", 2, 0, False, [
        ("name", "string"), ("bio", "string"), ("competencies", "list<string>")]),
    ("users", 0, 1, False, [
        ("uid", "string"), ("email", "string"), ("display_name", "string"),
        ("phone_number", "string"), ("student_id", "integer"), ("major", "string"),
        ("user_roles", "list<string>"), ("student_information", "map"),
        ("metrics_information", "map"), ("photo_url", "string"), ("created_time", "timestamp")]),
    ("drop_in_analytics", 1, 1, False, [
        ("status", "string"), ("name", "string"), ("role", "string"),
        ("student_id", "string"), ("subject", "string"), ("section_id", "string"),
        ("competencies", "list<string>"), ("subject_status_at_checkin", "boolean"),
        ("tutor_available_at_checkin", "boolean"),
        ("user_ref", "→ users"), ("course_ref", "→ courses"),
        ("checked_in_time", "timestamp"), ("checked_in_by", "→ users"),
        ("signed_out_time", "timestamp"), ("signed_out_by", "→ users"),
        ("changed_at", "timestamp"), ("changed_by", "→ users")]),
    ("availability", 2, 1, True, [
        ("dayOfWeek", "string"), ("startTime", "string"),
        ("endTime", "string"), ("subject", "string")]),
    ("fcm_tokens", 0, 2, True, [
        ("fcm_token", "string"), ("device_type", "string"), ("created_at", "timestamp")]),
    ("scheduled_notifications", 1, 2, False, [
        ("user_ref", "→ users"), ("course_code", "string"),
        ("scheduled_time", "timestamp"), ("notification_sent", "boolean")]),
]
PARENT = {"availability": "tutors/{id}/", "fcm_tokens": "users/{id}/"}

def height(fields): return HEAD_H + PAD + len(fields) * ROW_H + PAD - 4

rows = {}
for name, c, r, sub, f in ENTITIES:
    rows[r] = max(rows.get(r, 0), height(f))
row_y = {0: MARGIN + 20}
for r in sorted(rows)[1:]:
    row_y[r] = row_y[r - 1] + rows[r - 1] + ROW_GAP
col_x = {c: MARGIN + c * (BOX_W + COL_GAP) for c in range(3)}

box = {}
for name, c, r, sub, f in ENTITIES:
    box[name] = (col_x[c], row_y[r], BOX_W, height(f))

W = col_x[2] + BOX_W + MARGIN
H = row_y[2] + rows[2] + 150
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{SANS}">',
       f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
       f'<text x="{MARGIN}" y="{MARGIN}" font-size="15" font-weight="600" fill="{INK}">AEC Connect · Cloud Firestore (aecap-560c5)</text>']

def label(x, y, lines, anchor="middle"):
    h = len(lines) * 14 + 6
    w = max(len(l) for l in lines) * 6.6 + 10
    lx = x - w / 2 if anchor == "middle" else x
    out.append(f'<rect x="{lx:.1f}" y="{y - h / 2:.1f}" width="{w:.1f}" height="{h}" fill="#ffffff"/>')
    for i, l in enumerate(lines):
        ty = y - h / 2 + 15 + i * 14
        tx = x if anchor == "middle" else x + 5
        out.append(f'<text x="{tx:.1f}" y="{ty:.1f}" font-family="{FONT}" font-size="11" fill="{MUTED}" text-anchor="{"middle" if anchor == "middle" else "start"}">{escape(l)}</text>')

def card(x, y, text, anchor):
    out.append(f'<text x="{x}" y="{y}" font-size="12" font-weight="700" fill="{INK}" text-anchor="{anchor}">{text}</text>')

def path(points, kind):
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)
    style = {"ref": f'stroke="{INK}" stroke-width="1.5"',
             "value": f'stroke="{INK}" stroke-width="1.5" stroke-dasharray="6 4"',
             "sub": f'stroke="{SUB}" stroke-width="3"'}[kind]
    out.append(f'<path d="{d}" fill="none" {style}/>')

def right(n): x, y, w, h = box[n]; return x + w
def left(n): return box[n][0]
def top(n): return box[n][1]
def bottom(n): x, y, w, h = box[n]; return y + h
def cx(n): x, y, w, h = box[n]; return x + w / 2

# Connectors: horizontal ones sit just under the headers, vertical ones on the column centre line.
yh0 = row_y[0] + HEAD_H + 22
path([(right("subjects"), yh0), (left("courses"), yh0)], "value")
label((right("subjects") + left("courses")) / 2, yh0 - 22, ["abbreviation", "= subject"])
card(right("subjects") + 6, yh0 + 16, "1", "start"); card(left("courses") - 6, yh0 + 16, "N", "end")

path([(right("courses"), yh0), (left("tutors"), yh0)], "ref")
label((right("courses") + left("tutors")) / 2, yh0 - 15, ["available_tutors[]"])
card(right("courses") + 6, yh0 + 16, "N", "start"); card(left("tutors") - 6, yh0 + 16, "N", "end")

for upper, lower, kind, text, ends in [
    ("subjects", "users", "ref", ["updated_by"], ("N", "1")),
    ("courses", "drop_in_analytics", "ref", ["course_ref"], ("1", "N")),
    ("tutors", "availability", "sub", ["subcollection"], ("1", "N")),
    ("users", "fcm_tokens", "sub", ["subcollection"], ("1", "N")),
]:
    x = cx(upper)
    path([(x, bottom(upper)), (x, top(lower))], kind)
    label(x + 8, (bottom(upper) + top(lower)) / 2, text, anchor="start")
    card(x - 6, bottom(upper) + 15, ends[0], "end"); card(x - 6, top(lower) - 5, ends[1], "end")

yh1 = row_y[1] + HEAD_H + 22
path([(right("users"), yh1), (left("drop_in_analytics"), yh1)], "ref")
label((right("users") + left("drop_in_analytics")) / 2, yh1 + 44,
      ["user_ref", "checked_in_by", "signed_out_by", "changed_by"])
card(right("users") + 6, yh1 - 6, "1", "start"); card(left("drop_in_analytics") - 6, yh1 - 6, "N", "end")

# users -> scheduled_notifications: one elbow through the column gap.
gx = (right("users") + left("scheduled_notifications")) / 2
ys = top("scheduled_notifications") + HEAD_H + 22
yu = bottom("users") - 22
path([(right("users"), yu), (gx, yu), (gx, ys), (left("scheduled_notifications"), ys)], "ref")
label(gx, (yu + ys) / 2, ["user_ref"])
card(right("users") + 6, yu - 6, "1", "start"); card(left("scheduled_notifications") - 6, ys - 6, "N", "end")

# Boxes are drawn last so connectors meet their edges cleanly.
for name, c, r, sub, fields in ENTITIES:
    x, y, w, h = box[name]
    border = SUB if sub else INK
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#ffffff" stroke="{border}" stroke-width="1.5"/>')
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{HEAD_H}" fill="{HEAD}" stroke="{border}" stroke-width="1.5"/>')
    prefix = PARENT.get(name, "")
    out.append(f'<text x="{x + 12}" y="{y + 22}" font-family="{FONT}" font-size="13" fill="{INK}">'
               f'<tspan fill="{MUTED}">{escape(prefix)}</tspan><tspan font-weight="700">{escape(name)}</tspan></text>')
    for i, (fname, ftype) in enumerate(fields):
        ty = y + HEAD_H + PAD + 11 + i * ROW_H
        color = REF if ftype.startswith("→") else MUTED
        out.append(f'<text x="{x + 12}" y="{ty}" font-family="{FONT}" font-size="12" fill="{INK}">{escape(fname)}</text>')
        out.append(f'<text x="{x + w - 12}" y="{ty}" font-family="{FONT}" font-size="12" fill="{color}" text-anchor="end">{escape(ftype)}</text>')

# Legend
ly = H - 95
out.append(f'<line x1="{MARGIN}" y1="{ly - 20}" x2="{W - MARGIN}" y2="{ly - 20}" stroke="#d1d9e0"/>')
items = [("ref", "Document reference field"), ("value", "Matched by value (no reference)"),
         ("sub", "Subcollection (parent → child)")]
for i, (kind, text) in enumerate(items):
    lx = MARGIN + i * 290
    path([(lx, ly), (lx + 46, ly)], kind)
    out.append(f'<text x="{lx + 56}" y="{ly + 4}" font-size="12" fill="{INK}">{text}</text>')
out.append(f'<text x="{MARGIN}" y="{ly + 30}" font-size="12" fill="{INK}"><tspan font-weight="700">1</tspan> / <tspan font-weight="700">N</tspan>: how many documents on each side.  '
           f'<tspan fill="{REF}" font-family="{FONT}">→ users</tspan>: field holds a reference to that collection.</text>')
out.append(f'<text x="{MARGIN}" y="{ly + 52}" font-size="12" fill="{MUTED}">courses, subjects, tutors and availability fields may change when the admin page ships (TBD, end of sprint).</text>')
out.append("</svg>")

dest = pathlib.Path(__file__).resolve().parent.parent / "images" / "database-diagram.svg"
dest.parent.mkdir(exist_ok=True)
dest.write_text("\n".join(out), encoding="utf-8")
print("wrote", dest, W, "x", H)
