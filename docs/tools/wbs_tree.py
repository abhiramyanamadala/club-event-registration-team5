"""Classic WBS chart layout: root on top, level-2 elements in a row, work packages
stacked under each level-2 element with elbow connectors. Writes PNG and draw.io."""
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
COL_W, BOX_H, LEAF_H = 230, 46, 44
GAP_X, GAP_Y, INDENT = 28, 16, 22
TOP, ROOT_H = 70, 50
SCALE = 2  # PNG pixel density


def layout(root, branches):
    n = len(branches)
    width = n * COL_W + (n - 1) * GAP_X + 80
    boxes, lines = [], []
    root_w = 380
    rx = (width - root_w) / 2
    boxes.append((rx, TOP, root_w, ROOT_H, root, "root"))
    y_bar = TOP + ROOT_H + 28
    y_l2 = y_bar + 28
    xs = [40 + i * (COL_W + GAP_X) for i in range(n)]
    lines.append([(width / 2, TOP + ROOT_H), (width / 2, y_bar)])
    lines.append([(xs[0] + COL_W / 2, y_bar), (xs[-1] + COL_W / 2, y_bar)])
    bottom = y_l2 + BOX_H
    for x, (branch, leaves) in zip(xs, branches):
        lines.append([(x + COL_W / 2, y_bar), (x + COL_W / 2, y_l2)])
        boxes.append((x, y_l2, COL_W, BOX_H, branch, "box"))
        spine_x = x + INDENT / 2 + 4
        y = y_l2 + BOX_H + GAP_Y
        last_mid = None
        for leaf in leaves:
            h = LEAF_H + 16 * leaf.count("\n")
            boxes.append((x + INDENT, y, COL_W - INDENT, h, leaf, "leaf"))
            last_mid = y + h / 2
            lines.append([(spine_x, last_mid), (x + INDENT, last_mid)])
            y += h + GAP_Y
        if last_mid:
            lines.append([(spine_x, y_l2 + BOX_H), (spine_x, last_mid)])
        bottom = max(bottom, y)
    return width, bottom + 30, boxes, lines


def wrap(text, size, max_w):
    font = ImageFont.truetype(FONT, size)
    words, rows, cur = text.replace("\n", " ").split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if font.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            rows.append(cur)
            cur = w
    rows.append(cur)
    return "\n".join(rows)


def render(out_base: Path, title, root, branches):
    branches = [(b, [wrap(leaf, 11, COL_W - INDENT - 20) for leaf in leaves]) for b, leaves in branches]
    width, height, boxes, lines = layout(root, branches)
    S = SCALE
    img = Image.new("RGB", (int(width * S), int(height * S)), "white")
    d = ImageDraw.Draw(img)
    f_title = ImageFont.truetype(FONT_B, 18 * S)
    f = {"root": ImageFont.truetype(FONT_B, 13 * S), "box": ImageFont.truetype(FONT_B, 12 * S),
         "leaf": ImageFont.truetype(FONT, 11 * S)}
    fill = {"root": "#c9daf5", "box": "#eef3fb", "leaf": "#ffffff"}
    stroke = {"root": "#1f3f73", "box": "#335a8c", "leaf": "#5c7799"}
    tw = d.textlength(title, font=f_title)
    d.text(((width * S - tw) / 2, 22 * S), title, fill="#111111", font=f_title)
    for pts in lines:
        d.line([(x * S, y * S) for x, y in pts], fill="#333333", width=S)
    for x, y, w, h, text, kind in boxes:
        d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], radius=(8 if kind != "leaf" else 2) * S,
                            fill=fill[kind], outline=stroke[kind], width=(2 if kind == "root" else 1) * S)
        rows = text.split("\n")
        lh = f[kind].size * 1.25
        ty = y * S + (h * S - lh * len(rows)) / 2
        for row in rows:
            rw = d.textlength(row, font=f[kind])
            d.text((x * S + (w * S - rw) / 2, ty), row, fill="#111111", font=f[kind])
            ty += lh
    out_base.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_base.with_suffix(".png"))

    style = {"root": "rounded=1;whiteSpace=wrap;html=1;fillColor=#c9daf5;strokeColor=#1f3f73;strokeWidth=2;fontStyle=1;fontSize=13;",
             "box": "rounded=1;whiteSpace=wrap;html=1;fillColor=#eef3fb;strokeColor=#335a8c;fontStyle=1;fontSize=12;",
             "leaf": "rounded=0;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#5c7799;fontSize=11;"}
    cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>',
             f'<mxCell id="title" value="{escape(title)}" style="text;html=1;align=center;fontSize=18;fontStyle=1;" '
             f'vertex="1" parent="1"><mxGeometry x="0" y="15" width="{width}" height="30" as="geometry"/></mxCell>']
    for i, (x, y, w, h, text, kind) in enumerate(boxes):
        value = escape(text).replace("\n", "&lt;br&gt;")
        cells.append(f'<mxCell id="b{i}" value="{value}" style="{style[kind]}" vertex="1" parent="1">'
                     f'<mxGeometry x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" as="geometry"/></mxCell>')
    for i, pts in enumerate(lines):
        (x1, y1), (x2, y2) = pts
        cells.append(f'<mxCell id="l{i}" style="endArrow=none;html=1;strokeColor=#333333;" edge="1" parent="1">'
                     f'<mxGeometry relative="1" as="geometry"><mxPoint x="{x1:.0f}" y="{y1:.0f}" as="sourcePoint"/>'
                     f'<mxPoint x="{x2:.0f}" y="{y2:.0f}" as="targetPoint"/></mxGeometry></mxCell>')
    out_base.with_suffix(".drawio").write_text(
        '<mxfile host="drawio"><diagram name="WBS"><mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" '
        f'page="1" pageWidth="{int(width)}" pageHeight="{int(height)}"><root>' + "".join(cells)
        + "</root></mxGraphModel></diagram></mxfile>\n", encoding="utf-8")
