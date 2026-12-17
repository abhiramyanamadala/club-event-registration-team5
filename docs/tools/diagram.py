"""Small helper that lays out a diagram with Graphviz and writes three files:

* <name>.dot    - Graphviz source
* <name>.png    - rendered image
* <name>.drawio - editable diagram for draw.io (same positions as the PNG)

Node kinds:
  box       rectangle (WBS element, external entity)
  root      bold rectangle (WBS root)
  process   circle (Yourdon/DeMarco DFD process)
  entity    square external entity (DFD)
  store     open-ended rectangle (Yourdon/DeMarco data store)
"""
from __future__ import annotations

import html
import json
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

FONT = "Helvetica"

GV_STYLE = {
    "box": 'shape=box, style="rounded,filled", fillcolor="#eef3fb", color="#335a8c"',
    "root": 'shape=box, style="rounded,filled,bold", fillcolor="#c9daf5", color="#1f3f73", penwidth=2',
    "leaf": 'shape=box, style="filled", fillcolor="#ffffff", color="#5c7799"',
    "process": 'shape=circle, style=filled, fillcolor="#eef3fb", color="#335a8c", fixedsize=true, width=1.75',
    "bigprocess": 'shape=circle, style=filled, fillcolor="#eef3fb", color="#335a8c", fixedsize=true, width=2.4',
    "entity": 'shape=box, style=filled, fillcolor="#fdf2e0", color="#8c5a1f", width=1.6, height=0.8',
    "store": "shape=plaintext",
}

DRAWIO_STYLE = {
    "box": "rounded=1;whiteSpace=wrap;html=1;fillColor=#eef3fb;strokeColor=#335a8c;fontSize=12;",
    "root": "rounded=1;whiteSpace=wrap;html=1;fillColor=#c9daf5;strokeColor=#1f3f73;strokeWidth=2;fontStyle=1;fontSize=13;",
    "leaf": "rounded=0;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#5c7799;fontSize=11;",
    "process": "ellipse;whiteSpace=wrap;html=1;aspect=fixed;fillColor=#eef3fb;strokeColor=#335a8c;fontSize=11;",
    "bigprocess": "ellipse;whiteSpace=wrap;html=1;aspect=fixed;fillColor=#eef3fb;strokeColor=#335a8c;fontSize=12;",
    "entity": "rounded=0;whiteSpace=wrap;html=1;fillColor=#fdf2e0;strokeColor=#8c5a1f;fontSize=12;",
    "store": "shape=partialRectangle;whiteSpace=wrap;html=1;left=0;right=0;fillColor=none;fontSize=11;",
}


def _gv_label(kind, label):
    if kind == "store":
        cells = html.escape(label).replace("\n", "<br/>")
        return ('<<table border="0" cellspacing="0" cellpadding="0"><tr>'
                f'<td border="1" sides="TB" cellpadding="7">{cells}</td></tr></table>>')
    return json.dumps(label)


def build(out_base: Path, nodes, edges, rankdir="TB", graph_attrs="", tree=False, title=None):
    """nodes: list of (id, label, kind); edges: list of (src, dst, label)."""
    out_base.parent.mkdir(parents=True, exist_ok=True)
    lines = ["digraph G {",
             f'  graph [rankdir={rankdir}, fontname="{FONT}", nodesep=0.35, ranksep=0.6, pad=0.3'
             + (", splines=ortho" if tree else "") + (f", {graph_attrs}" if graph_attrs else "") + "];",
             f'  node [fontname="{FONT}", fontsize=11, margin="0.15,0.08"];',
             f'  edge [fontname="{FONT}", fontsize=9, color="#333333"'
             + (", arrowhead=none, tailport=e, headport=w" if tree else ", arrowsize=0.7") + "];"]
    if title:
        lines.append(f'  labelloc=t; fontsize=16; label={json.dumps(title)};')
    for nid, label, kind in nodes:
        lines.append(f'  "{nid}" [label={_gv_label(kind, label)}, {GV_STYLE[kind]}];')
    for src, dst, label in edges:
        attr = f' [label={json.dumps(" " + label + " ")}]' if label else ""
        lines.append(f'  "{src}" -> "{dst}"{attr};')
    lines.append("}")
    dot_src = "\n".join(lines) + "\n"
    out_base.with_suffix(".dot").write_text(dot_src, encoding="utf-8")
    subprocess.run(["dot", "-Tpng", "-Gdpi=150", "-o", str(out_base.with_suffix(".png"))],
                   input=dot_src.encode(), check=True)
    layout = json.loads(subprocess.run(["dot", "-Tjson"], input=dot_src.encode(), check=True,
                                       capture_output=True).stdout)
    out_base.with_suffix(".drawio").write_text(_drawio(layout, nodes, edges, tree, title),
                                              encoding="utf-8")


def _drawio(layout, nodes, edges, tree, title):
    kinds = {n[0]: (n[1], n[2]) for n in nodes}
    bb = [float(v) for v in layout["bb"].split(",")]
    height = bb[3]
    cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
    gv_id = {}
    for obj in layout.get("objects", []):
        if "pos" not in obj:
            continue
        name = obj["name"]
        label, kind = kinds[name]
        x, y = (float(v) for v in obj["pos"].split(","))
        w, h = float(obj["width"]) * 72, float(obj["height"]) * 72
        cid = f"n{obj['_gvid']}"
        gv_id[obj["_gvid"]] = cid
        value = escape(label).replace("\n", "&lt;br&gt;").replace('"', "&quot;")
        cells.append(f'<mxCell id="{cid}" value="{value}" style="{DRAWIO_STYLE[kind]}" vertex="1" parent="1">'
                     f'<mxGeometry x="{x - w / 2:.1f}" y="{height - y - h / 2:.1f}" width="{w:.1f}" '
                     f'height="{h:.1f}" as="geometry"/></mxCell>')
    edge_style = ("edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=none;" if tree else
                  "edgeStyle=none;curved=1;html=1;endArrow=classic;fontSize=10;")
    for i, e in enumerate(layout.get("edges", [])):
        label = next((lbl for s, d, lbl in edges
                      if layout["objects"][e["tail"]]["name"] == s
                      and layout["objects"][e["head"]]["name"] == d), "")
        points = ""
        if not tree and "pos" in e:
            pts = [p for p in e["pos"].split() if not p.startswith("e,")]
            mids = pts[1:-1][1::3] if len(pts) > 4 else []
            if mids:
                points = '<Array as="points">' + "".join(
                    f'<mxPoint x="{float(p.split(",")[0]):.1f}" y="{height - float(p.split(",")[1]):.1f}"/>'
                    for p in mids) + "</Array>"
        value = escape(label).replace('"', "&quot;")
        cells.append(f'<mxCell id="e{i}" value="{value}" style="{edge_style}" edge="1" parent="1" '
                     f'source="{gv_id[e["tail"]]}" target="{gv_id[e["head"]]}">'
                     f'<mxGeometry relative="1" as="geometry">{points}</mxGeometry></mxCell>')
    if title:
        cells.append(f'<mxCell id="title" value="{escape(title)}" style="text;html=1;fontSize=16;fontStyle=1;'
                     f'align=center;" vertex="1" parent="1"><mxGeometry x="0" y="-40" width="{bb[2]:.0f}" '
                     'height="30" as="geometry"/></mxCell>')
    return ('<mxfile host="drawio"><diagram name="Page-1"><mxGraphModel dx="1200" dy="800" grid="1" '
            'gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" '
            'pageWidth="1654" pageHeight="1169" math="0" shadow="0"><root>' + "".join(cells)
            + "</root></mxGraphModel></diagram></mxfile>\n")
