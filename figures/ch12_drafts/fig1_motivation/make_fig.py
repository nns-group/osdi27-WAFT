#!/usr/bin/env python3
"""Generate Figure 1: Why Multipath Transport and Flow-Level Allocation Must Work Together."""
import sys
from pathlib import Path

SKILL_SCRIPTS = Path("/home/ljr/.agents/skills/figgenie-paper-diagram/scripts")
sys.path.insert(0, str(SKILL_SCRIPTS))
from place_text import place, svg_text, width_of

FONT = "helvetica"
STACK = "'TeX Gyre Heros', 'Helvetica Neue', Helvetica, Arimo, Arial, sans-serif"

# Palette harmonised with waft_architecture.pdf & signal_fluid.pdf
BLUE_FILL = "#cfe2f8"
BLUE_BAR = "#7cb3e6"
BLUE_DARK = "#1e4d7b"
AMBER_FILL = "#fde6c8"
AMBER_BAR = "#f0b672"
AMBER_DARK = "#8c4600"
NEUTRAL_STROKE = "#334155"
DIVIDER = "#cbd5e1"
TEXT_DARK = "#111827"
TEXT_MUTED = "#4b5563"
RED_BG = "#fdecec"
RED_BORDER = "#c0392b"
RED_TEXT = "#991b1b"
GREEN_BG = "#e7f5ec"
GREEN_BORDER = "#1e7e44"
GREEN_TEXT = "#145a30"
IDLE_STROKE = "#94a3b8"


def txt(text, box, size=6.5, bold=False, fill=TEXT_DARK, extra="", pad=1.0):
    p = place(text, box, size=size, font=FONT, bold=bold, pad=pad)
    if not p["fits"]:
        print(f"WARN text fit: {text!r} in {box} -> {p['short']}")
    attrs = f'fill="{fill}"'
    if bold:
        attrs += ' font-weight="bold"'
    if extra:
        attrs += f" {extra}"
    return svg_text(p, attrs)


def icon_cross(cx, cy, r=2.6, color=RED_TEXT):
    return (
        f'<g data-symbol="cross">'
        f'<path d="M{cx-r:.2f} {cy-r:.2f} L{cx+r:.2f} {cy+r:.2f} '
        f'M{cx+r:.2f} {cy-r:.2f} L{cx-r:.2f} {cy+r:.2f}" '
        f'stroke="{color}" stroke-width="1.15" stroke-linecap="round" fill="none"/>'
        f'</g>'
    )


def icon_check(cx, cy, r=3.0, color=GREEN_TEXT):
    return (
        f'<g data-symbol="check">'
        f'<path d="M{cx-r:.2f} {cy+0.2:.2f} L{cx-0.6:.2f} {cy+r-0.4:.2f} '
        f'L{cx+r+0.5:.2f} {cy-r+0.5:.2f}" '
        f'stroke="{color}" stroke-width="1.25" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
        f'</g>'
    )


def build_svg():
    W, H = 504, 152
    out = []
    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'width="{W}pt" height="{H}pt" font-family="{STACK}" font-size="6.5" '
        f'data-spec="waft-ch1-motivation" data-spec-version="1">'
    )
    out.append(
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>'
    )
    out.append(
        '<defs>'
        f'<marker id="arr-blue" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="4.2" markerHeight="4.2" orient="auto">'
        f'<path d="M0.5 1 L7.2 4 L0.5 7 Z" fill="{BLUE_DARK}"/></marker>'
        f'<marker id="arr-amber" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="4.2" markerHeight="4.2" orient="auto">'
        f'<path d="M0.5 1 L7.2 4 L0.5 7 Z" fill="{AMBER_DARK}"/></marker>'
        f'<marker id="arr-grey" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="4.0" markerHeight="4.0" orient="auto">'
        f'<path d="M0.5 1 L7.2 4 L0.5 7 Z" fill="{NEUTRAL_STROKE}"/></marker>'
        '</defs>'
    )

    # --- Top shared legend bar (y = 3..17) ---
    leg_items = [
        ("leg-f1", BLUE_BAR, BLUE_DARK, False, "Critical flow F1 (w = 3)"),
        ("leg-f2", AMBER_BAR, AMBER_DARK, False, "Background flow F2 (w = 1)"),
        ("leg-idle", "#ffffff", IDLE_STROKE, True, "Unused path capacity"),
    ]
    sw_w, sw_h = 10, 7
    gap_item = 16
    widths = [sw_w + 4 + width_of(lbl, FONT, 6.5)[0] for _, _, _, _, lbl in leg_items]
    total_lw = sum(widths) + gap_item * (len(leg_items) - 1)
    lx = (W - total_lw) / 2.0
    out.append('<g id="legend" data-kind="legend">')
    for (lid, fill, stroke, dashed, lbl), iw in zip(leg_items, widths):
        dash_attr = ' stroke-dasharray="2.4 1.6"' if dashed else ""
        out.append(f'<g id="legend:{lid}" data-kind="legend-item">')
        out.append(
            f'<rect x="{lx:.2f}" y="6.5" width="{sw_w}" height="{sw_h}" rx="1.2" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="0.7"{dash_attr}/>'
        )
        p = place(lbl, (lx + sw_w + 4, 4, iw - sw_w - 4, 12), size=6.5, font=FONT, pad=0.0)
        out.append(
            f'<text x="{lx + sw_w + 4:.2f}" y="{p["y"]:.2f}" text-anchor="start" '
            f'font-size="6.5" fill="{TEXT_DARK}">{lbl}</text>'
        )
        out.append('</g>')
        lx += iw + gap_item
    out.append('</g>')
    # Subtle rule under legend
    out.append(f'<line x1="6" y1="19.5" x2="{W-6}" y2="19.5" stroke="#e2e8f0" stroke-width="0.5"/>')

    # Vertical panel dividers (solid light slate so dashed has ONE meaning: idle capacity)
    for dx in (168, 336):
        out.append(f'<line x1="{dx}" y1="24" x2="{dx}" y2="{H-4}" stroke="{DIVIDER}" stroke-width="0.6"/>')

    panels = [
        dict(
            pid="p-ecmp",
            px=2,
            title="(a) Single-Path ECMP + WBA",
            mode="ecmp",
            p1=(75, 25),
            p2=(0, 0),
            agg=("75G", "25G"),
            summary="Total: 100G  ·  Share ratio 3 : 1",
            verdict="50% capacity stranded",
            good=False,
        ),
        dict(
            pid="p-equal",
            px=172,
            title="(b) Packet Spraying + Equal CC",
            mode="equal",
            p1=(50, 50),
            p2=(50, 50),
            agg=("100G", "100G"),
            summary="Total: 200G  ·  Share ratio 1 : 1",
            verdict="Ignores critical flow weight",
            good=False,
        ),
        dict(
            pid="p-waft",
            px=342,
            title="(c) Packet Spraying + WAFT",
            mode="waft",
            p1=(75, 25),
            p2=(75, 25),
            agg=("150G", "50G"),
            summary="Total: 200G  ·  Share ratio 3 : 1",
            verdict="Full 200G pool + 3:1 shares",
            good=True,
        ),
    ]

    pw = 160
    for cfg in panels:
        pid = cfg["pid"]
        px = cfg["px"]
        out.append(f'<g id="p:{pid}" data-kind="panel">')

        # Panel title
        out.append(txt(cfg["title"], (px, 23, pw, 12), size=7.2, bold=True, fill=TEXT_DARK, pad=0.5))

        # Column micro-headers (y = 37..44)
        src_x, src_w = px + 2, 24
        bar_x, bar_w = px + 44, 62
        agg_x, agg_w = px + 124, 34
        y1, y2, bh = 48, 81, 19

        out.append(txt("Flows", (src_x, 37, src_w, 9), size=6.0, fill=TEXT_MUTED, pad=0.0))
        out.append(txt("Path 1 (100G)", (bar_x, 37, bar_w, 9), size=6.0, fill=TEXT_MUTED, pad=0.0))
        out.append(txt("Path 2 (100G)", (bar_x, 70, bar_w, 9), size=6.0, fill=TEXT_MUTED, pad=0.0))
        out.append(txt("Aggregate", (agg_x, 37, agg_w, 9), size=6.0, fill=TEXT_MUTED, pad=0.0))

        # --- Edges (drawn behind nodes) ---
        rx_src = src_x + src_w
        lx_bar = bar_x
        rx_bar = bar_x + bar_w
        lx_agg = agg_x
        if cfg["mode"] == "ecmp":
            # Both F1 and F2 go to Path 1 (hash collision)
            out.append(
                f'<g id="e:e-f1-p1@{pid}" data-kind="edge" data-from="f1@{pid}" data-to="path1@{pid}" data-edge-kind="data">'
                f'<path d="M{rx_src} {y1+7} H{lx_bar-1.5}" stroke="{BLUE_DARK}" stroke-width="0.9" fill="none" marker-end="url(#arr-blue)"/>'
                f'</g>'
            )
            out.append(
                f'<g id="e:e-f2-p1@{pid}" data-kind="edge" data-from="f2@{pid}" data-to="path1@{pid}" data-edge-kind="data">'
                f'<path d="M{rx_src} {y2+9.5} H{rx_src+8} V{y1+13.5} H{lx_bar-1.5}" stroke="{AMBER_DARK}" stroke-width="0.9" fill="none" marker-end="url(#arr-amber)"/>'
                f'</g>'
            )
            # Path 1 fans out to Agg1 and Agg2
            out.append(
                f'<g id="e:e-p1-agg@{pid}" data-kind="edge" data-from="path1@{pid}" data-to="agg1@{pid}" data-edge-kind="data">'
                f'<path d="M{rx_bar} {y1+7} H{lx_agg-1.5}" stroke="{BLUE_DARK}" stroke-width="0.85" fill="none" marker-end="url(#arr-blue)"/>'
                f'<path d="M{rx_bar} {y1+13.5} H{rx_bar+5.5} V{y2+9.5} H{lx_agg-1.5}" stroke="{AMBER_DARK}" stroke-width="0.85" fill="none" marker-end="url(#arr-amber)"/>'
                f'</g>'
            )
        else:
            # Both F1 and F2 spray across Path 1 and Path 2
            out.append(
                f'<g id="e:e-f1-p1@{pid}" data-kind="edge" data-from="f1@{pid}" data-to="path1@{pid}" data-edge-kind="data">'
                f'<path d="M{rx_src} {y1+6.5} H{lx_bar-1.5}" stroke="{BLUE_DARK}" stroke-width="0.9" fill="none" marker-end="url(#arr-blue)"/>'
                f'</g>'
            )
            out.append(
                f'<g id="e:e-f1-p2@{pid}" data-kind="edge" data-from="f1@{pid}" data-to="path2@{pid}" data-edge-kind="data">'
                f'<path d="M{rx_src} {y1+12.5} L{lx_bar-2.0} {y2+6.5}" stroke="{BLUE_DARK}" stroke-width="0.85" fill="none" marker-end="url(#arr-blue)"/>'
                f'</g>'
            )
            out.append(
                f'<g id="e:e-f2-p1@{pid}" data-kind="edge" data-from="f2@{pid}" data-to="path1@{pid}" data-edge-kind="data">'
                f'<path d="M{rx_src} {y2+6.5} L{lx_bar-2.0} {y1+13.0}" stroke="{AMBER_DARK}" stroke-width="0.85" fill="none" marker-end="url(#arr-amber)"/>'
                f'</g>'
            )
            out.append(
                f'<g id="e:e-f2-p2@{pid}" data-kind="edge" data-from="f2@{pid}" data-to="path2@{pid}" data-edge-kind="data">'
                f'<path d="M{rx_src} {y2+12.5} H{lx_bar-1.5}" stroke="{AMBER_DARK}" stroke-width="0.9" fill="none" marker-end="url(#arr-amber)"/>'
                f'</g>'
            )
            # Path 1 & Path 2 merge into Agg1 (F1) and Agg2 (F2)
            out.append(
                f'<g id="e:e-p1-agg@{pid}" data-kind="edge" data-from="path1@{pid}" data-to="agg1@{pid}" data-edge-kind="data">'
                f'<path d="M{rx_bar} {y1+6.5} H{lx_agg-1.5}" stroke="{BLUE_DARK}" stroke-width="0.85" fill="none" marker-end="url(#arr-blue)"/>'
                f'<path d="M{rx_bar} {y2+6.5} L{lx_agg-2.0} {y1+13.0}" stroke="{BLUE_DARK}" stroke-width="0.75" fill="none" marker-end="url(#arr-blue)"/>'
                f'</g>'
            )
            out.append(
                f'<g id="e:e-p2-agg@{pid}" data-kind="edge" data-from="path2@{pid}" data-to="agg2@{pid}" data-edge-kind="data">'
                f'<path d="M{rx_bar} {y1+13.0} L{lx_agg-2.0} {y2+6.5}" stroke="{AMBER_DARK}" stroke-width="0.75" fill="none" marker-end="url(#arr-amber)"/>'
                f'<path d="M{rx_bar} {y2+12.5} H{lx_agg-1.5}" stroke="{AMBER_DARK}" stroke-width="0.85" fill="none" marker-end="url(#arr-amber)"/>'
                f'</g>'
            )

        # --- Left Flow Nodes ---
        out.append(f'<g id="n:f1@{pid}" data-kind="node" data-role="novel">')
        out.append(f'<rect x="{src_x}" y="{y1}" width="{src_w}" height="{bh}" rx="2.5" fill="{BLUE_FILL}" stroke="{BLUE_DARK}" stroke-width="0.75"/>')
        out.append(txt("F1\nw=3", (src_x, y1, src_w, bh), size=6.0, bold=True, fill=BLUE_DARK, pad=0.5))
        out.append('</g>')

        out.append(f'<g id="n:f2@{pid}" data-kind="node" data-role="existing">')
        out.append(f'<rect x="{src_x}" y="{y2}" width="{src_w}" height="{bh}" rx="2.5" fill="{AMBER_FILL}" stroke="{AMBER_DARK}" stroke-width="0.75"/>')
        out.append(txt("F2\nw=1", (src_x, y2, src_w, bh), size=6.0, bold=True, fill=AMBER_DARK, pad=0.5))
        out.append('</g>')

        # --- Middle Parallel Path Bars (strictly to scale: bar_w = 100G) ---
        for path_idx, (py, (g1, g2)) in enumerate([(y1, cfg["p1"]), (y2, cfg["p2"])], start=1):
            nid = f"path{path_idx}@{pid}"
            delta_attr = ' data-delta="d-ecmp-p2"' if (pid == "p-ecmp" and path_idx == 2) else ""
            out.append(f'<g id="n:{nid}" data-kind="node" data-role="existing" data-scale="data"{delta_attr}>')
            if g1 == 0 and g2 == 0:
                out.append(
                    f'<rect x="{bar_x}" y="{py}" width="{bar_w}" height="{bh}" rx="2" '
                    f'fill="#ffffff" stroke="{IDLE_STROKE}" stroke-width="0.8" stroke-dasharray="3.0 2.0"/>'
                )
                out.append(txt("Idle (0G)", (bar_x, py, bar_w, bh), size=6.3, fill="#64748b", pad=0.5))
            else:
                w1 = bar_w * (g1 / 100.0)
                w2 = bar_w - w1
                clip_id = f"clip-{pid}-p{path_idx}"
                out.append(
                    f'<defs><clipPath id="{clip_id}">'
                    f'<rect x="{bar_x}" y="{py}" width="{bar_w}" height="{bh}" rx="1.8"/>'
                    f'</clipPath></defs>'
                )
                out.append(f'<g clip-path="url(#{clip_id})">')
                out.append(f'<rect x="{bar_x}" y="{py}" width="{w1:.2f}" height="{bh}" fill="{BLUE_BAR}" stroke="none"/>')
                out.append(f'<rect x="{bar_x + w1:.2f}" y="{py}" width="{w2:.2f}" height="{bh}" fill="{AMBER_BAR}" stroke="none"/>')
                out.append(f'<line x1="{bar_x + w1:.2f}" y1="{py}" x2="{bar_x + w1:.2f}" y2="{py+bh}" stroke="#ffffff" stroke-width="0.8"/>')
                out.append('</g>')
                out.append(f'<rect x="{bar_x}" y="{py}" width="{bar_w}" height="{bh}" rx="1.8" fill="none" stroke="{NEUTRAL_STROKE}" stroke-width="0.7"/>')
                out.append(txt(f"{g1}G", (bar_x, py, w1, bh), size=6.2, bold=True, fill="#0f2b46", pad=0.3))
                out.append(txt(f"{g2}G", (bar_x + w1, py, w2, bh), size=6.0, bold=True, fill="#5c2d00", pad=0.3))
            out.append('</g>')

        # --- Right Aggregate Readouts ---
        agg1_delta = ' data-delta="d-waft-agg"' if pid == "p-waft" else (' data-delta="d-equal-agg"' if pid == "p-equal" else "")
        a1_fill = "#b8d6f5" if pid == "p-waft" else BLUE_FILL
        a1_sw = "1.05" if pid == "p-waft" else "0.7"
        out.append(f'<g id="n:agg1@{pid}" data-kind="node" data-role="novel"{agg1_delta}>')
        out.append(f'<rect x="{agg_x}" y="{y1}" width="{agg_w}" height="{bh}" rx="2.5" fill="{a1_fill}" stroke="{BLUE_DARK}" stroke-width="{a1_sw}"/>')
        out.append(txt(f"F1\n{cfg['agg'][0]}", (agg_x, y1, agg_w, bh), size=6.2, bold=True, fill=BLUE_DARK, pad=0.5))
        out.append('</g>')

        out.append(f'<g id="n:agg2@{pid}" data-kind="node" data-role="existing">')
        out.append(f'<rect x="{agg_x}" y="{y2}" width="{agg_w}" height="{bh}" rx="2.5" fill="{AMBER_FILL}" stroke="{AMBER_DARK}" stroke-width="0.7"/>')
        out.append(txt(f"F2\n{cfg['agg'][1]}", (agg_x, y2, agg_w, bh), size=6.2, bold=True, fill=AMBER_DARK, pad=0.5))
        out.append('</g>')

        # --- Summary line + Verdict Pill ---
        out.append(txt(cfg["summary"], (px, 105, pw, 11), size=6.3, fill=TEXT_DARK, pad=0.5))

        vx, vy, vw, vh = px + 6, 120, pw - 12, 22
        vbg = GREEN_BG if cfg["good"] else RED_BG
        vbd = GREEN_BORDER if cfg["good"] else RED_BORDER
        vtx = GREEN_TEXT if cfg["good"] else RED_TEXT
        vsw = "0.9" if cfg["good"] else "0.75"
        out.append(f'<g id="n:verdict@{pid}" data-kind="node" data-role="existing">')
        out.append(f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" rx="3" fill="{vbg}" stroke="{vbd}" stroke-width="{vsw}"/>')
        # Measure verdict label to center icon + text together
        tw = width_of(cfg["verdict"], FONT, 6.4, bold=True)[0]
        ic_w = 8.0
        start_x = vx + (vw - (ic_w + 3.0 + tw)) / 2.0
        cy = vy + vh / 2.0
        if cfg["good"]:
            out.append(icon_check(start_x + 3.5, cy, r=2.8, color=vtx))
        else:
            out.append(icon_cross(start_x + 3.5, cy, r=2.4, color=vtx))
        p_v = place(cfg["verdict"], (start_x + ic_w + 2.5, vy, tw + 2, vh), size=6.4, font=FONT, bold=True, pad=0.0)
        out.append(
            f'<text x="{start_x + ic_w + 2.5:.2f}" y="{p_v["y"]:.2f}" text-anchor="start" '
            f'font-size="6.4" font-weight="bold" fill="{vtx}">{cfg["verdict"]}</text>'
        )
        out.append('</g>')

        out.append('</g>')

    out.append('</svg>')
    svg_path = Path(__file__).resolve().parent / "fig.svg"
    svg_path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"Wrote {svg_path}")


if __name__ == "__main__":
    build_svg()
