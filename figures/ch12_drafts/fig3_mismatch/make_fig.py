#!/usr/bin/env python3
"""Generate Figure 3: Worked Example of Per-Link vs. Aggregate Weighting (1:2:1 -> 1:4:1)."""
import sys
from pathlib import Path

SKILL_SCRIPTS = Path("/home/ljr/.agents/skills/figgenie-paper-diagram/scripts")
sys.path.insert(0, str(SKILL_SCRIPTS))
from place_text import place, svg_text, width_of

FONT = "helvetica"
STACK = "'TeX Gyre Heros', 'Helvetica Neue', Helvetica, Arimo, Arial, sans-serif"

TEAL_FILL = "#d3eee8"
TEAL_BAR = "#7ec4b6"
TEAL_DARK = "#175953"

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


def txt(text, box, size=6.5, bold=False, fill=TEXT_DARK, pad=0.5):
    p = place(text, box, size=size, font=FONT, bold=bold, pad=pad)
    if not p["fits"]:
        print(f"WARN text fit: {text!r} in {box} -> {p['short']}")
    attrs = f'fill="{fill}"'
    if bold:
        attrs += ' font-weight="bold"'
    return svg_text(p, attrs)


def icon_cross(cx, cy, r=2.5, color=RED_TEXT):
    return (
        f'<g data-symbol="cross">'
        f'<path d="M{cx-r:.2f} {cy-r:.2f} L{cx+r:.2f} {cy+r:.2f} '
        f'M{cx+r:.2f} {cy-r:.2f} L{cx-r:.2f} {cy+r:.2f}" '
        f'stroke="{color}" stroke-width="1.15" stroke-linecap="round" fill="none"/>'
        f'</g>'
    )


def icon_check(cx, cy, r=2.9, color=GREEN_TEXT):
    return (
        f'<g data-symbol="check">'
        f'<path d="M{cx-r:.2f} {cy+0.2:.2f} L{cx-0.6:.2f} {cy+r-0.4:.2f} '
        f'L{cx+r+0.5:.2f} {cy-r+0.5:.2f}" '
        f'stroke="{color}" stroke-width="1.25" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
        f'</g>'
    )


def build_svg():
    W, H = 504, 166
    out = []
    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'width="{W}pt" height="{H}pt" font-family="{STACK}" font-size="6.5" '
        f'data-spec="waft-ch2-mismatch" data-spec-version="1">'
    )
    out.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    out.append(
        '<defs>'
        f'<marker id="arr-teal" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="4.0" markerHeight="4.0" orient="auto">'
        f'<path d="M0.5 1 L7.2 4 L0.5 7 Z" fill="{TEAL_DARK}"/></marker>'
        f'<marker id="arr-blue" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="4.0" markerHeight="4.0" orient="auto">'
        f'<path d="M0.5 1 L7.2 4 L0.5 7 Z" fill="{BLUE_DARK}"/></marker>'
        f'<marker id="arr-amber" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="4.0" markerHeight="4.0" orient="auto">'
        f'<path d="M0.5 1 L7.2 4 L0.5 7 Z" fill="{AMBER_DARK}"/></marker>'
        '</defs>'
    )

    # --- Top shared legend + target ratio ---
    leg_items = [
        ("leg-a", TEAL_BAR, TEAL_DARK, "Flow A (w=1, Path 1)"),
        ("leg-b", BLUE_BAR, BLUE_DARK, "Flow B (w=2, Paths 1 & 2)"),
        ("leg-c", AMBER_BAR, AMBER_DARK, "Flow C (w=1, Path 2)"),
    ]
    target_lbl = "Target aggregate: A : B : C = 1 : 2 : 1"
    sw_w, sw_h = 9.5, 7.0
    gap_item = 12
    widths = [sw_w + 3.5 + width_of(lbl, FONT, 6.3)[0] for _, _, _, lbl in leg_items]
    tw_target = width_of(target_lbl, FONT, 6.4, bold=True)[0]
    total_lw = sum(widths) + gap_item * len(leg_items) + 8 + tw_target
    lx = (W - total_lw) / 2.0
    out.append('<g id="legend" data-kind="legend">')
    for (lid, fill, stroke, lbl), iw in zip(leg_items, widths):
        out.append(f'<g id="legend:{lid}" data-kind="legend-item">')
        out.append(
            f'<rect x="{lx:.2f}" y="6.5" width="{sw_w}" height="{sw_h}" rx="1.2" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="0.65"/>'
        )
        p = place(lbl, (lx + sw_w + 3.5, 4, iw - sw_w - 3.5, 12), size=6.3, font=FONT, pad=0.0)
        out.append(
            f'<text x="{lx + sw_w + 3.5:.2f}" y="{p["y"]:.2f}" text-anchor="start" '
            f'font-size="6.3" fill="{TEXT_DARK}">{lbl}</text>'
        )
        out.append('</g>')
        lx += iw + gap_item
    # Separator dot + Target label
    out.append(f'<line x1="{lx - 4:.2f}" y1="5.5" x2="{lx - 4:.2f}" y2="14.5" stroke="{DIVIDER}" stroke-width="0.7"/>')
    p_t = place(target_lbl, (lx + 3, 4, tw_target + 2, 12), size=6.4, font=FONT, bold=True, pad=0.0)
    out.append(
        f'<text x="{lx + 3:.2f}" y="{p_t["y"]:.2f}" text-anchor="start" '
        f'font-size="6.4" font-weight="bold" fill="{BLUE_DARK}">{target_lbl}</text>'
    )
    out.append('</g>')
    out.append(f'<line x1="6" y1="19.5" x2="{W-6}" y2="19.5" stroke="#e2e8f0" stroke-width="0.5"/>')

    # Vertical panel divider
    out.append(f'<line x1="252" y1="24" x2="252" y2="{H-4}" stroke="{DIVIDER}" stroke-width="0.65"/>')

    panels = [
        dict(
            pid="p-perlink",
            px=2,
            title="(a) Per-Link Independent Weighting (Per-Port WFQ / DWRR)",
            p1_tag="Path 1 (10G, local 1:2)",
            p2_tag="Path 2 (10G, local 2:1)",
            p1=(10.0 / 3.0, 20.0 / 3.0, "3.3G", "6.7G"),
            p2=(20.0 / 3.0, 10.0 / 3.0, "6.7G", "3.3G"),
            agg=(10.0 / 3.0, 40.0 / 3.0, 10.0 / 3.0),
            agg_txt=("3.3G", "13.3G", "3.3G"),
            verdict="Aggregate 1 : 4 : 1  —  double-counts B across paths",
            good=False,
        ),
        dict(
            pid="p-agg",
            px=258,
            title="(b) Aggregate Weighted Allocation (Target / WAFT)",
            p1_tag="Path 1 (10G, 1:1 split)",
            p2_tag="Path 2 (10G, 1:1 split)",
            p1=(5.0, 5.0, "5.0G", "5.0G"),
            p2=(5.0, 5.0, "5.0G", "5.0G"),
            agg=(5.0, 10.0, 5.0),
            agg_txt=("5.0G", "10.0G", "5.0G"),
            verdict="Aggregate 1 : 2 : 1  —  exact & 100% link utilization",
            good=True,
        ),
    ]

    pw = 244
    for cfg in panels:
        pid = cfg["pid"]
        px = cfg["px"]
        good = cfg["good"]
        out.append(f'<g id="p:{pid}" data-kind="panel">')

        # Panel header
        out.append(txt(cfg["title"], (px, 23, pw, 12), size=7.2, bold=True, fill=TEXT_DARK, pad=0.0))

        # Column coordinates
        src_x, src_w = px + 3, 28
        bar_x, bar_w = px + 48, 80
        agg_x = px + 148
        bar_max_w = 60.0  # 15 Gbps -> 60 pt (5G = 20pt, 10G = 40pt, 13.3G = 53.3pt)

        ya, yb, yc, sh = 49, 76, 103, 20  # source & agg row tops
        yp1, yp2, ph = 58, 94, 21         # two 10G path bars

        # Micro-headers
        out.append(txt("Flows", (src_x, 38, src_w, 9), size=6.0, fill=TEXT_MUTED, pad=0.0))
        out.append(txt(cfg["p1_tag"], (bar_x - 4, 47, bar_w + 8, 9), size=6.0, fill=TEXT_MUTED, pad=0.0))
        out.append(txt(cfg["p2_tag"], (bar_x - 4, 83, bar_w + 8, 9), size=6.0, fill=TEXT_MUTED, pad=0.0))
        out.append(txt("Aggregate throughput", (agg_x, 38, 86, 9), size=6.0, fill=TEXT_MUTED, pad=0.0))

        # --- Left-to-middle edges ---
        rx_src = src_x + src_w
        out.append(
            f'<g id="e:e-a-p1@{pid}" data-kind="edge" data-from="fa@{pid}" data-to="path1@{pid}" data-edge-kind="data">'
            f'<path d="M{rx_src} {ya+10} H{rx_src+9} V{yp1+6.5} H{bar_x-1.5}" stroke="{TEAL_DARK}" stroke-width="0.9" fill="none" marker-end="url(#arr-teal)"/>'
            f'</g>'
        )
        out.append(
            f'<g id="e:e-b-p1@{pid}" data-kind="edge" data-from="fb@{pid}" data-to="path1@{pid}" data-edge-kind="data">'
            f'<path d="M{rx_src} {yb+7.5} L{bar_x-2.0} {yp1+14.5}" stroke="{BLUE_DARK}" stroke-width="0.95" fill="none" marker-end="url(#arr-blue)"/>'
            f'</g>'
        )
        out.append(
            f'<g id="e:e-b-p2@{pid}" data-kind="edge" data-from="fb@{pid}" data-to="path2@{pid}" data-edge-kind="data">'
            f'<path d="M{rx_src} {yb+12.5} L{bar_x-2.0} {yp2+6.5}" stroke="{BLUE_DARK}" stroke-width="0.95" fill="none" marker-end="url(#arr-blue)"/>'
            f'</g>'
        )
        out.append(
            f'<g id="e:e-c-p2@{pid}" data-kind="edge" data-from="fc@{pid}" data-to="path2@{pid}" data-edge-kind="data">'
            f'<path d="M{rx_src} {yc+10} H{rx_src+9} V{yp2+14.5} H{bar_x-1.5}" stroke="{AMBER_DARK}" stroke-width="0.9" fill="none" marker-end="url(#arr-amber)"/>'
            f'</g>'
        )

        # --- Middle-to-right edges ---
        rx_bar = bar_x + bar_w
        out.append(
            f'<g id="e:e-p1-a@{pid}" data-kind="edge" data-from="path1@{pid}" data-to="agg-a@{pid}" data-edge-kind="data">'
            f'<path d="M{rx_bar} {yp1+6.5} H{rx_bar+8} V{ya+10} H{agg_x-2.0}" stroke="{TEAL_DARK}" stroke-width="0.85" fill="none" marker-end="url(#arr-teal)"/>'
            f'</g>'
        )
        out.append(
            f'<g id="e:e-p1-b@{pid}" data-kind="edge" data-from="path1@{pid}" data-to="agg-b@{pid}" data-edge-kind="data">'
            f'<path d="M{rx_bar} {yp1+14.5} L{agg_x-2.0} {yb+7.5}" stroke="{BLUE_DARK}" stroke-width="0.9" fill="none" marker-end="url(#arr-blue)"/>'
            f'</g>'
        )
        out.append(
            f'<g id="e:e-p2-b@{pid}" data-kind="edge" data-from="path2@{pid}" data-to="agg-b@{pid}" data-edge-kind="data">'
            f'<path d="M{rx_bar} {yp2+6.5} L{agg_x-2.0} {yb+12.5}" stroke="{BLUE_DARK}" stroke-width="0.9" fill="none" marker-end="url(#arr-blue)"/>'
            f'</g>'
        )
        out.append(
            f'<g id="e:e-p2-c@{pid}" data-kind="edge" data-from="path2@{pid}" data-to="agg-c@{pid}" data-edge-kind="data">'
            f'<path d="M{rx_bar} {yp2+14.5} H{rx_bar+8} V{yc+10} H{agg_x-2.0}" stroke="{AMBER_DARK}" stroke-width="0.85" fill="none" marker-end="url(#arr-amber)"/>'
            f'</g>'
        )

        # --- Left Source Nodes ---
        for nid, role, y0, fill, stroke, lbl in [
            ("fa", "existing", ya, TEAL_FILL, TEAL_DARK, "A\nw=1"),
            ("fb", "novel", yb, BLUE_FILL, BLUE_DARK, "B\nw=2"),
            ("fc", "existing", yc, AMBER_FILL, AMBER_DARK, "C\nw=1"),
        ]:
            out.append(f'<g id="n:{nid}@{pid}" data-kind="node" data-role="{role}">')
            out.append(f'<rect x="{src_x}" y="{y0}" width="{src_w}" height="{sh}" rx="2.5" fill="{fill}" stroke="{stroke}" stroke-width="0.75"/>')
            out.append(txt(lbl, (src_x, y0, src_w, sh), size=6.0, bold=True, fill=stroke, pad=0.3))
            out.append('</g>')

        # --- Middle Parallel 10G Path Bars (strictly to scale!) ---
        # Path 1: A (teal) + B (blue)
        a1, b1, t_a1, t_b1 = cfg["p1"]
        wa1 = bar_w * (a1 / 10.0)
        wb1 = bar_w - wa1
        c1 = f"clip-p1-{pid}"
        out.append(f'<g id="n:path1@{pid}" data-kind="node" data-role="existing" data-scale="data">')
        out.append(f'<defs><clipPath id="{c1}"><rect x="{bar_x}" y="{yp1}" width="{bar_w}" height="{ph}" rx="1.8"/></clipPath></defs>')
        out.append(f'<g clip-path="url(#{c1})">')
        out.append(f'<rect x="{bar_x}" y="{yp1}" width="{wa1:.2f}" height="{ph}" fill="{TEAL_BAR}"/>')
        out.append(f'<rect x="{bar_x + wa1:.2f}" y="{yp1}" width="{wb1:.2f}" height="{ph}" fill="{BLUE_BAR}"/>')
        out.append(f'<line x1="{bar_x + wa1:.2f}" y1="{yp1}" x2="{bar_x + wa1:.2f}" y2="{yp1+ph}" stroke="#ffffff" stroke-width="0.8"/>')
        out.append('</g>')
        out.append(f'<rect x="{bar_x}" y="{yp1}" width="{bar_w}" height="{ph}" rx="1.8" fill="none" stroke="{NEUTRAL_STROKE}" stroke-width="0.7"/>')
        out.append(txt(f"A: {t_a1}", (bar_x, yp1, wa1, ph), size=6.0, bold=True, fill="#0b3632", pad=0.2))
        out.append(txt(f"B: {t_b1}", (bar_x + wa1, yp1, wb1, ph), size=6.1, bold=True, fill="#0f2b46", pad=0.2))
        out.append('</g>')

        # Path 2: B (blue) + C (amber)
        b2, c2_v, t_b2, t_c2 = cfg["p2"]
        wb2 = bar_w * (b2 / 10.0)
        wc2 = bar_w - wb2
        c2 = f"clip-p2-{pid}"
        out.append(f'<g id="n:path2@{pid}" data-kind="node" data-role="existing" data-scale="data">')
        out.append(f'<defs><clipPath id="{c2}"><rect x="{bar_x}" y="{yp2}" width="{bar_w}" height="{ph}" rx="1.8"/></clipPath></defs>')
        out.append(f'<g clip-path="url(#{c2})">')
        out.append(f'<rect x="{bar_x}" y="{yp2}" width="{wb2:.2f}" height="{ph}" fill="{BLUE_BAR}"/>')
        out.append(f'<rect x="{bar_x + wb2:.2f}" y="{yp2}" width="{wc2:.2f}" height="{ph}" fill="{AMBER_BAR}"/>')
        out.append(f'<line x1="{bar_x + wb2:.2f}" y1="{yp2}" x2="{bar_x + wb2:.2f}" y2="{yp2+ph}" stroke="#ffffff" stroke-width="0.8"/>')
        out.append('</g>')
        out.append(f'<rect x="{bar_x}" y="{yp2}" width="{bar_w}" height="{ph}" rx="1.8" fill="none" stroke="{NEUTRAL_STROKE}" stroke-width="0.7"/>')
        out.append(txt(f"B: {t_b2}", (bar_x, yp2, wb2, ph), size=6.1, bold=True, fill="#0f2b46", pad=0.2))
        out.append(txt(f"C: {t_c2}", (bar_x + wb2, yp2, wc2, ph), size=6.0, bold=True, fill="#5c2d00", pad=0.2))
        out.append('</g>')

        # --- Right Aggregate Throughput Bars (strictly to scale: 15G = 60pt) ---
        bx0 = agg_x + 11
        bh_agg = 15
        # Subtle vertical reference line at 10G (target B)
        x10 = bx0 + bar_max_w * (10.0 / 15.0)
        out.append(f'<line x1="{x10:.2f}" y1="{ya+1}" x2="{x10:.2f}" y2="{yc+sh-1}" stroke="#cbd5e1" stroke-width="0.6" stroke-dasharray="2.0 1.8"/>')

        rows = [
            ("agg-a", "existing", "A", ya, cfg["agg"][0], cfg["agg_txt"][0], TEAL_BAR, TEAL_DARK, False),
            ("agg-b", "novel", "B", yb, cfg["agg"][1], cfg["agg_txt"][1], BLUE_BAR, RED_BORDER if not good else BLUE_DARK, True),
            ("agg-c", "existing", "C", yc, cfg["agg"][2], cfg["agg_txt"][2], AMBER_BAR, AMBER_DARK, False),
        ]
        for nid, role, rlbl, y0, val, vtxt, bfill, bstroke, is_b in rows:
            delta_attr = ' data-delta="d-agg-b"' if (good and is_b) else ""
            bw = bar_max_w * (val / 15.0)
            by = y0 + (sh - bh_agg) / 2.0
            sw_b = "1.1" if (is_b and not good) else ("0.9" if is_b else "0.65")
            out.append(f'<g id="n:{nid}@{pid}" data-kind="node" data-role="{role}" data-scale="data" data-label="outside"{delta_attr}>')
            p_r = place(rlbl, (agg_x, y0, 9, sh), size=6.3, font=FONT, bold=True, pad=0.0)
            rlbl_color = BLUE_DARK if is_b else bstroke
            out.append(
                f'<text x="{p_r["x"]:.2f}" y="{p_r["y"]:.2f}" text-anchor="middle" '
                f'font-size="6.3" font-weight="bold" fill="{rlbl_color}" data-label="outside">{rlbl}</text>'
            )
            out.append(f'<rect x="{bx0:.2f}" y="{by:.2f}" width="{bw:.2f}" height="{bh_agg}" rx="1.6" fill="{bfill}" stroke="{bstroke}" stroke-width="{sw_b}"/>')
            val_color = RED_TEXT if (is_b and not good) else (BLUE_DARK if is_b else TEXT_DARK)
            p_v = place(vtxt, (bx0 + bw + 3.0, y0, 26, sh), size=6.3, font=FONT, bold=is_b, pad=0.0)
            v_id = ("v-agg-b-ok" if good else "v-agg-b-bad") if is_b else ""
            if v_id:
                out.append(f'<g id="v:{v_id}" data-kind="value">')
            out.append(
                f'<text x="{bx0 + bw + 3.0:.2f}" y="{p_v["y"]:.2f}" text-anchor="start" '
                f'font-size="6.3" {"font-weight=\"bold\" " if is_b else ""}fill="{val_color}" data-label="outside">{vtxt}</text>'
            )
            if v_id:
                out.append('</g>')
            out.append('</g>')

        # Tiny 10G axis hint under the reference line
        out.append(txt("10G", (x10 - 10, yc + sh, 20, 8), size=6.0, fill="#94a3b8", pad=0.0))

        # --- Bottom Verdict Pill ---
        vx, vy, vw, vh = px + 6, 136, pw - 12, 22
        vbg = GREEN_BG if good else RED_BG
        vbd = GREEN_BORDER if good else RED_BORDER
        vtx = GREEN_TEXT if good else RED_TEXT
        out.append(f'<g id="n:verdict@{pid}" data-kind="node" data-role="existing">')
        out.append(f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" rx="3" fill="{vbg}" stroke="{vbd}" stroke-width="0.85"/>')
        tw = width_of(cfg["verdict"], FONT, 6.4, bold=True)[0]
        ic_w = 8.0
        start_x = vx + (vw - (ic_w + 3.0 + tw)) / 2.0
        cy = vy + vh / 2.0
        if good:
            out.append(icon_check(start_x + 3.5, cy, r=2.8, color=vtx))
        else:
            out.append(icon_cross(start_x + 3.5, cy, r=2.4, color=vtx))
        p_vr = place(cfg["verdict"], (start_x + ic_w + 2.5, vy, tw + 2, vh), size=6.4, font=FONT, bold=True, pad=0.0)
        out.append(
            f'<text x="{start_x + ic_w + 2.5:.2f}" y="{p_vr["y"]:.2f}" text-anchor="start" '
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
