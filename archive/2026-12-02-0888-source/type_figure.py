"""Plot measured .888 compact glyph runs as a local SVG, with no font substitution."""
from html import escape
from pathlib import Path
import argparse
import struct

from menu_type import fit, index, metrics, search, strings
from menu_text_metrics import modules
from status_spacing import RUNS


def runs(font, text, scale):
    pen = 0
    for ch in text:
        start, n, step = struct.unpack_from("<HBB", font, index(1, ch))
        for i in range(start, start+n):
            a, b, y, height = struct.unpack_from("BBBB", font, RUNS+4*i)
            x = (pen+a)*scale//8
            yield x, y-4, max(1, (pen+b)*scale//8-x), height
        pen += step


def figure(main, font):
    rows, names = strings(main, font)
    selected, report = search(main, font)
    examples = [("Customize   /   Longest frame name", names[13]),
                ("Customize   /   Frame name", names[10]),
                ("Equipment", rows["Equipment"][0]),
                ("Elements", rows["Elements"][0]),
                ("Controller", rows["Controller"][2]),
                ("Profile", rows["Profile"][0]),
                ("Memory card", rows["Memory card"][-1])]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1464" height="1060">']
    gold, mint, white, pale = "#f5ca87", "#8ae0bb", "#fffaff", "#bbc9ca"

    def rect(x, y, w, h, color):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')

    def label(x, y, s, size, color=pale, weight=400, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-family="DM Sans, sans-serif" '
                   f'font-size="{size}" font-weight="{weight}" fill="{color}" '
                   f'text-anchor="{anchor}">{escape(s)}</text>')

    rect(0, 0, 1464, 1060, "#10191c")
    label(42, 42, "CHRONO CROSS    /    ANOTHER RESOLUTION    .888", 19, pale, 700)
    label(40, 99, "Letter spacing in the compact menu font", 42, white, 700)
    rect(40, 123, 1384, 1, "#465656")
    label(40, 165, "Before    /    December 2", 27, gold, 700)
    label(748, 165, f'After    /    Pass {report["selected"]}', 27, mint, 700)
    for j, (title, text) in enumerate(examples):
        y = 208 + 114*j
        for x, data, color in ((40, font, gold), (748, selected, mint)):
            scale = fit(data, text) if text in names else 8
            right, gaps = metrics(data, 1, text, scale)
            label(x, y, title, 21, pale, 700)
            label(x+675, y, f"{scale}/8   ·   {right} px", 20, color, 700, "end")
            rect(x, y+12, 676, 74, "#253033")
            for a, b, w, h in runs(data, text, scale):
                rect(x+18+4*a, y+24+6*b, 4*w, 6*h, white)
            if text in names:
                rect(x+18+136*4, y+15, 2, 66, color)
    label(40, 1014, "The vertical lines mark the 136 px limit for frame names. Other rows show the same 8/8 scale on both sides.", 21)
    label(40, 1044, "Plotted from role 1 glyph data. Actual menu positions and display scaling still need emulator verification.", 20)
    return "".join(svg) + "</svg>"


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disc1", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    args.output.write_text(figure(*modules(args.disc1, 1)))
