#!/usr/bin/env python3
"""Generate Figure 2: Spectrum of Datacenter Multipath Transports (§2.1)."""
import sys
from pathlib import Path

SKILL_SCRIPTS = Path("/home/ljr/.agents/skills/figgenie-paper-diagram/scripts")
sys.path.insert(0, str(SKILL_SCRIPTS))
from place_text import place, svg_text, width_of

FONT = "helvetica"
STACK = "'TeX Gyre Heros', 'Helvetica Neue', Helvetica, Arimo, Arial, sans-serif"

BLUE_FILL = "#cfe2f8"
BLUE_PKT = "#7cb3e6"
BLUE_DARK = "#1e4d7b"
AMBER_FILL = "#fde6c8"
AMBER_DARK = "#8c4600"
NEUTRAL_BG = "#f1f5f9"
NEUTRAL_STROKE = "#334155"
DIVIDER = "#cbd5e1"
IDLE_STROKE = "#94a3b8"
TEXT_DARK = "#111827"
TEXT_MUTED = "#4b5563"


def txt(text, box, size=6.5, bold=False, fill=TEXT_DARK, rotate=0, pad=0.5):
    p = place(text, box, size=size, font=FONT, bold=bold, rotate=rotate, pad=pad)
    if not p["fits"]:
        print(f"WARN text fit: {text!r} in {box} -> {p['short']}")
    attrs = f'fill="{fill}"'
    if bold:
        attrs += ' font-weight="bold"'
    return svg_text(p, attrs)


def draw_pkt(out, cx, cy, num, pw=9.6, ph=11.0):
    x = cx - pw / 2.0
    y = cy - ph / 2.0
    out.append(
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{pw}" height="{ph}" rx="1.6" '
        f'fill="{BLUE_PKT}" stroke="{BLUE_DARK}" stroke-width="0.65"/>'
    )
    out.append(txt(str(num), (x, y, pw, ph), size=6.0, bold=True, fill="#0d253f", pad=0.0))


def build_svg():
    W, H = 504, 150
    out = []
    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'width="{W}pt" height="{H}pt" font-family="{STACK}" font-size="6.5" '
        f'data-spec="waft-ch2-granularities" data-spec-version="1">'
    )
    out.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    out.append(
        '<defs>'
        f'<marker id="arr-rail" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="3.8" markerHeight="3.8" orient="auto">'
        f'<path d="M0.5 1 L7.2 4 L0.5 7 Z" fill="{NEUTRAL_STROKE}"/></marker>'
        f'<marker id="arr-idle" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="3.8" markerHeight="3.8" orient="auto">'
        f'<path d="M0.5 1 L7.2 4 L0.5 7 Z" fill="{IDLE_STROKE}"/></marker>'
        f'<marker id="arr-reroute" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="3.8" markerHeight="3.8" orient="auto">'
        f'<path d="M0.5 1 L7.2 4 L0.5 7 Z" fill="{BLUE_DARK}"/></marker>'
        '</defs>'
    )

    # --- Top shared legend (y = 3..17) ---
    leg_specs = [
        ("leg-pkt", "pkt", 11.0, "Packets of one logical flow (1-6)"),
        ("leg-state", "state", 22.0, "Per-path transport state"),
        ("leg-idle", "idle", 14.0, "Unused path"),
    ]
    gap_item = 16
    widths = [iw_ic + 4 + width_of(lbl, FONT, 6.4)[0] for _, _, iw_ic, lbl in leg_specs]
    total_lw = sum(widths) + gap_item * (len(leg_specs) - 1)
    lx = (W - total_lw) / 2.0
    out.append('<g id="legend" data-kind="legend">')
    for (lid, kind, iw_ic, lbl), iw in zip(leg_specs, widths):
        out.append(f'<g id="legend:{lid}" data-kind="legend-item">')
        if kind == "pkt":
            out.append(f'<rect x="{lx+0.5:.2f}" y="5.5" width="9.5" height="9.5" rx="1.5" fill="{BLUE_PKT}" stroke="{BLUE_DARK}" stroke-width="0.65"/>')
            out.append(txt("1", (lx + 0.5, 5.5, 9.5, 9.5), size=6.0, bold=True, fill="#0d253f", pad=0.0))
        elif kind == "state":
            out.append(f'<rect x="{lx:.2f}" y="5.2" width="{iw_ic}" height="10.2" rx="1.5" fill="{AMBER_FILL}" stroke="{AMBER_DARK}" stroke-width="0.7"/>')
            out.append(txt("cwnd", (lx, 5.2, iw_ic, 10.2), size=6.0, bold=True, fill=AMBER_DARK, pad=0.0))
        else:
            out.append(f'<line x1="{lx:.2f}" y1="10.2" x2="{lx+iw_ic:.2f}" y2="10.2" stroke="{IDLE_STROKE}" stroke-width="0.85" stroke-dasharray="2.6 1.8"/>')
        p = place(lbl, (lx + iw_ic + 4, 4, iw - iw_ic - 4, 12), size=6.4, font=FONT, pad=0.0)
        out.append(f'<text x="{lx + iw_ic + 4:.2f}" y="{p["y"]:.2f}" text-anchor="start" font-size="6.4" fill="{TEXT_DARK}">{lbl}</text>')
        out.append('</g>')
        lx += iw + gap_item
    out.append('</g>')
    out.append(f'<line x1="6" y1="19.5" x2="{W-6}" y2="19.5" stroke="#e2e8f0" stroke-width="0.5"/>')

    # Vertical panel dividers (top section y=23..114; note panels c & d share the bottom banner!)
    for idx, dx in enumerate((126, 252, 378)):
        y_end = 114 if idx == 2 else 144
        out.append(f'<line x1="{dx}" y1="24" x2="{dx}" y2="{y_end}" stroke="{DIVIDER}" stroke-width="0.6"/>')

    panels = [
        dict(pid="p-ecmp", px=2, title="(a) ECMP", sub="Single-path flow hash", mode="ecmp"),
        dict(pid="p-subflow", px=129, title="(b) Persistent Subflows", sub="MPTCP, MP-RDMA", mode="subflow"),
        dict(pid="p-flowlet", px=255, title="(c) Flowlet / Entropy", sub="CONGA, PLB, ConWeave", mode="flowlet"),
        dict(pid="p-spray", px=381, title="(d) Packet Spraying", sub="REPS, SRD, Falcon, UET", mode="spray"),
    ]
    pw = 121
    ys = [60.0, 81.0, 102.0]  # 3 parallel path rails

    for cfg in panels:
        pid = cfg["pid"]
        px = cfg["px"]
        mode = cfg["mode"]
        out.append(f'<g id="p:{pid}" data-kind="panel">')
        out.append(txt(cfg["title"], (px, 22, pw, 11), size=7.0, bold=True, fill=TEXT_DARK, pad=0.0))
        out.append(txt(cfg["sub"], (px, 33, pw, 9), size=6.0, fill=TEXT_MUTED, pad=0.0))

        tx_x, tx_w = px + 3, 13
        rx_x, rx_w = px + pw - 16, 13
        rail_x0 = tx_x + tx_w
        rail_x1 = rx_x - 1.5
        box_y, box_h = 49, 64

        # Rails P1, P2, P3 (edges behind packets)
        active_paths = {
            "ecmp": {0},
            "subflow": {0, 1, 2},
            "flowlet": {0, 1},
            "spray": {0, 1, 2},
        }[mode]

        for r_i, ry in enumerate(ys):
            is_act = r_i in active_paths
            stroke = NEUTRAL_STROKE if is_act else IDLE_STROKE
            dash = "" if is_act else ' stroke-dasharray="2.8 2.0"'
            mk = "url(#arr-rail)" if is_act else "url(#arr-idle)"
            out.append(
                f'<g id="e:e-p{r_i+1}@{pid}" data-kind="edge" data-from="tx@{pid}" data-to="rx@{pid}" data-edge-kind="data">'
                f'<line x1="{rail_x0}" y1="{ry:.1f}" x2="{rail_x1}" y2="{ry:.1f}" '
                f'stroke="{stroke}" stroke-width="0.75"{dash} marker-end="{mk}"/>'
                f'</g>'
            )
            # Subtle P1/P2/P3 label above left end of rail
            p_lbl_x = rail_x0 + 2
            p_lbl_y = ry - 8.5
            out.append(
                f'<text x="{p_lbl_x:.1f}" y="{p_lbl_y+4.5:.1f}" text-anchor="start" '
                f'font-size="6.0" fill="#64748b">P{r_i+1}</text>'
            )

        # Left Tx & Right Rx boxes
        out.append(f'<g id="n:tx@{pid}" data-kind="node" data-role="existing">')
        out.append(f'<rect x="{tx_x}" y="{box_y}" width="{tx_w}" height="{box_h}" rx="2" fill="{NEUTRAL_BG}" stroke="{NEUTRAL_STROKE}" stroke-width="0.7"/>')
        out.append(txt("Sender", (tx_x, box_y, tx_w, box_h), size=6.2, bold=True, fill=TEXT_DARK, rotate=-90, pad=0.5))
        out.append('</g>')

        out.append(f'<g id="n:rx@{pid}" data-kind="node" data-role="existing">')
        out.append(f'<rect x="{rx_x}" y="{box_y}" width="{rx_w}" height="{box_h}" rx="2" fill="{NEUTRAL_BG}" stroke="{NEUTRAL_STROKE}" stroke-width="0.7"/>')
        out.append(txt("Receiver", (rx_x, box_y, rx_w, box_h), size=6.2, bold=True, fill=TEXT_DARK, rotate=-90, pad=0.5))
        out.append('</g>')

        # 6 send-order x slots along rail (left to right: latest on left or earliest on right — use 1..6 left-to-right for natural reading!)
        # Actually: 6 slots from rail_x0+14 to rail_x1-8 -> span ~68 pt
        if mode == "ecmp":
            xs = [rail_x0 + 16 + i * 11.4 for i in range(6)]
            for idx, num in enumerate(range(1, 7)):
                draw_pkt(out, xs[idx], ys[0], num, pw=9.4, ph=10.5)
        elif mode == "subflow":
            # Per-path cwnd state boxes on left + 2 packets per subflow on right
            for r_i, ry in enumerate(ys):
                sx, sy, sw, sh = rail_x0 + 12, ry - 6.0, 26, 12.0
                da = ' data-delta="d-subflow-state"' if r_i == 0 else ""
                out.append(f'<g id="n:state{r_i+1}@{pid}" data-kind="node" data-role="novel"{da}>')
                out.append(f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{sw}" height="{sh}" rx="1.6" fill="{AMBER_FILL}" stroke="{AMBER_DARK}" stroke-width="0.75"/>')
                out.append(txt(f"cwnd{r_i+1}", (sx, sy, sw, sh), size=6.0, bold=True, fill=AMBER_DARK, pad=0.0))
                out.append('</g>')
            # Packets per subflow (slots on right half)
            pairs = [(1, 4), (2, 5), (3, 6)]
            for r_i, (n1, n2) in enumerate(pairs):
                draw_pkt(out, rail_x0 + 50, ys[r_i], n1, pw=9.4, ph=10.5)
                draw_pkt(out, rail_x0 + 64, ys[r_i], n2, pw=9.4, ph=10.5)
        elif mode == "flowlet":
            # Burst 1 (1,2,3) on P1 left half; Burst 2 (4,5,6) on P2 right half; reroute step arrow
            xs1 = [rail_x0 + 16, rail_x0 + 27.2, rail_x0 + 38.4]
            xs2 = [rail_x0 + 51.6, rail_x0 + 62.8, rail_x0 + 74.0]
            for x, num in zip(xs1, (1, 2, 3)):
                draw_pkt(out, x, ys[0], num, pw=9.4, ph=10.5)
            for x, num in zip(xs2, (4, 5, 6)):
                draw_pkt(out, x, ys[1], num, pw=9.4, ph=10.5)
            # Clean reroute arrow between burst 1 and burst 2
            ax0 = xs1[-1] + 5.2
            ax1 = xs2[0] - 5.2
            midx = (ax0 + ax1) / 2.0
            out.append(
                f'<path d="M{ax0:.1f} {ys[0]+4.0:.1f} H{midx:.1f} V{ys[1]-5.5:.1f}" '
                f'stroke="{BLUE_DARK}" stroke-width="0.75" fill="none" marker-end="url(#arr-reroute)"/>'
            )
            out.append(txt("reroute", (xs1[-1] + 5, ys[0] - 13, 30, 9), size=6.0, fill=BLUE_DARK, pad=0.0))
        elif mode == "spray":
            # Packets 1..6 sprayed across P1, P2, P3 in send order!
            xs = [rail_x0 + 16 + i * 11.4 for i in range(6)]
            for idx, num in enumerate(range(1, 7)):
                draw_pkt(out, xs[idx], ys[idx % 3], num, pw=9.4, ph=10.5)

        out.append('</g>')

    # --- Bottom State Classification Strip (y = 120..144) ---
    # Under (a): Single path (collision)
    out.append(f'<rect x="5" y="121" width="115" height="22" rx="2.8" fill="#f1f5f9" stroke="#64748b" stroke-width="0.7"/>')
    out.append(txt("Single path (collisions)", (5, 121, 115, 22), size=6.3, bold=True, fill="#334155", pad=0.5))

    # Under (b): Per-path state
    out.append(f'<rect x="132" y="121" width="115" height="22" rx="2.8" fill="{AMBER_FILL}" stroke="{AMBER_DARK}" stroke-width="0.8"/>')
    out.append(txt("Maintains per-path state", (132, 121, 115, 22), size=6.3, bold=True, fill=AMBER_DARK, pad=0.5))

    # Spanning (c) & (d): No persistent per-path state!
    out.append(f'<rect x="258" y="121" width="241" height="22" rx="2.8" fill="#e8f1fb" stroke="{BLUE_DARK}" stroke-width="0.9"/>')
    out.append(
        txt(
            "No persistent per-path state  —  no subflows to couple",
            (258, 121, 241, 22),
            size=6.5,
            bold=True,
            fill=BLUE_DARK,
            pad=0.5,
        )
    )

    out.append('</svg>')
    svg_path = Path(__file__).resolve().parent / "fig.svg"
    svg_path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"Wrote {svg_path}")


if __name__ == "__main__":
    build_svg()
