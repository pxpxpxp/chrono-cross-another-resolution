"""Make measured A/B figures from the project's archived menu captures (Pillow)."""

import argparse
from functools import cache
import hashlib
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFont

from audit_hp_spacing import HP_WORDS, PARTY_SLASH_DX
from party_spacing import ORIGINAL, REPLACEMENT, require

ARCHIVES = {
    "Chrono_Cross_0.888_Lighter_Pixel_Font_Both_Discs.zip":
        "7d0247caf9ae4e3ab5e35b91b9d0d99f827b0f69b375eb3429291bb27360a80f",
    "Chrono_Cross_0.888_Menu_Text_Test_Both_Discs.zip":
        "9d5ce66234547040f56ff2c128ce6c8692c981d32ed4ab3909361931fbb217c1",
    "ChronoCross_AnotherResolution_Typography217.zip":
        "686034bdbadc91e3b144f2b4883d2b3fde58f6a738a7c233ea626d1529559dfb",
    "ChronoCross_AnotherResolution_Typography218.zip":
        "5370fa193f11adee48736ba7e500c53c8435f020d1defbc3d72febb3ec0b4482",
}
INK = (255, 250, 255)
RULE = (156, 145, 148)
NEAREST = Image.Resampling.NEAREST
W, M, G = 1320, 48, 32
PANE = (W - 2 * M - G) // 2
COLS = (M, M + PANE + G)
BG, PANEL, LINE = "#161917", "#272b27", "#444a43"
PAPER, MUTED = "#f3f0e6", "#bdc5bc"
GOLD, MINT = "#edc68c", "#96e0c0"


def read_images(path, names):
    with path.open("rb") as stream:
        require(hashlib.file_digest(stream, "sha256").hexdigest() == ARCHIVES[path.name],
                f"Unexpected source archive: {path.name}")
    with ZipFile(path) as archive:
        return [Image.open(BytesIO(archive.read(name))).convert("RGB") for name in names]


def enlarge(image, x, y=None):
    return image.resize((image.width * x, image.height * (y or x)), NEAREST)


def native_pixels(image, box, x, y):
    crop = image.crop(box)
    native = crop.resize((crop.width // x, crop.height // y), NEAREST)
    require(enlarge(native, x, y).tobytes() == crop.tobytes(),
            "Archive detail is not an exact nearest-neighbor enlargement")
    return native


def color_mask(image, color=INK):
    channels = ImageChops.difference(image, Image.new("RGB", image.size, color)).split()
    delta = ImageChops.lighter(ImageChops.lighter(channels[0], channels[1]), channels[2])
    return delta.point([255] + [0] * 255)


def move_ink(mask, edits):
    result = mask.copy()
    for box, _ in edits:
        result.paste(0, box)
    for box, dx in edits:
        glyphs = mask.crop(box)
        result.paste(255, (box[0] + dx, box[1], box[2] + dx, box[3]), glyphs)
    require(result.histogram() == mask.histogram(), "Lost or overlapping glyph pixels")
    return result


def gap_edges(mask, fields, y_range):
    spans = []
    for left, right in fields:
        box = mask.crop((left, y_range[0], right, y_range[1])).getbbox()
        require(box is not None, "Expected a visible field")
        spans.append((left + box[0], left + box[2]))
    return [(a[1], b[0]) for a, b in zip(spans, spans[1:])]


@cache
def font(size, bold=False):
    names = (("DMSans_700Bold.ttf", "DejaVuSans-Bold.ttf") if bold else
             ("DMSans_400Regular.ttf", "DejaVuSans.ttf"))
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    raise ValueError("Install DM Sans or DejaVu Sans for figure captions")


def label(img, x, y, value, size=22, color=PAPER, bold=False, anchor="lt"):
    ImageDraw.Draw(img).text((x, y), value, fill=color, font=font(size, bold), anchor=anchor)


def canvas(height, title, subtitle, project="CHRONO CROSS   /   ANOTHER RESOLUTION .888"):
    img = Image.new("RGB", (W, height), BG)
    label(img, M, 26, project, 17, GOLD, True)
    label(img, M, 54, title, 47, PAPER, True)
    label(img, M, 116, subtitle, 23, MUTED)
    ImageDraw.Draw(img).line((M, 157, W - M, 157), fill=LINE)
    return img


def headers(img, y, left, right):
    for x, tag, detail, accent in zip(COLS, ("BEFORE", "AFTER"), (left, right), (GOLD, MINT)):
        label(img, x, y, tag, 16, accent, True)
        label(img, x, y + 23, detail, 26, PAPER, True)


def center_image(img, x, y, crop):
    require(crop.width <= PANE, "Figure detail exceeds column")
    img.paste(crop, (x + (PANE - crop.width) // 2, y))


def measured_panel(img, x, y, mask, box, scale, gaps, accent):
    draw = ImageDraw.Draw(img)
    draw.rectangle((x, y, x + PANE - 1, y + 141), fill=PANEL)
    detail = enlarge(mask.crop(box), scale)
    left = x + (PANE - detail.width) // 2
    top = y + 13 + (75 - detail.height) // 2
    img.paste(INK, (left, top, left + detail.width, top + detail.height), detail)
    baseline = top + 7 + detail.height
    for start, end in gaps:
        a, b = left + (start - box[0]) * scale, left + (end - box[0]) * scale - 1
        draw.line((a, baseline, b, baseline), fill=accent, width=2)
        for edge in (a, b):
            draw.line((edge, baseline - 5, edge, baseline + 2), fill=accent, width=2)
        label(img, (a + b) // 2, baseline + 8, str(end - start), 20, accent, True, "mt")


def main_spacing(native):
    mask = color_mask(native)
    # Crop-local, half-open boxes enclose the original digits and slash on Serge's card.
    dx = int.from_bytes(REPLACEMENT, "little") - int.from_bytes(ORIGINAL, "little")
    stats = move_ink(mask, [((95, 24, 111, 29), dx), ((97, 32, 110, 37), dx)])
    current_dx, max_dx = [new - old for _, old, new in HP_WORDS]
    hp = move_ink(mask, [((38, 15, 70, 22), current_dx), ((75, 15, 80, 22), PARTY_SLASH_DX),
                         ((83, 15, 115, 22), max_dx)])
    groups = [
        ("AGL", stats, [(63, 90), (92, 111), (112, 153), (155, 172)],
         (32, 37), (60, 23, 173, 38), 5, [[9, 3, 5], [7, 5, 5]]),
        ("HP", hp, [(35, 71), (71, 81), (81, 118), (120, 164)],
         (15, 22), (33, 13, 164, 23), 4, [[5, 3, 6], [4, 4, 8]]),
    ]
    img = canvas(689, "Serge’s party-card spacing",
                 "Main menu  ·  December 2 Lighter Pixel Font  ·  Brackets count blank pixels between glyphs")
    headers(img, 178, "Captured positions", "Projected positions")
    report = {}
    for group, y in zip(groups, (270, 486)):
        name, changed, fields, rows, box, scale, expected = group
        title = "ACC and AGL" if name == "AGL" else "HP slash and INNATE"
        state = "Experimental patch for both US discs" if name == "AGL" else "Layout proposal"
        label(img, M, y - 27, title, 22, PAPER, True)
        label(img, W - M, y - 26, state, 18, MUTED, anchor="rt")
        measured = []
        for x, pixels, accent in zip(COLS, (mask, changed), (GOLD, MINT)):
            edges = gap_edges(pixels, fields, rows)
            measured.append([end - start for start, end in edges])
            measured_panel(img, x, y, pixels, box, scale, edges, accent)
        require(measured == expected, f"{name} ink gaps differ from reference")
        report[name] = {"before": measured[0], "projected": measured[1]}
        note = ("Gaps from left to right  ·  AGL. to 11,   11 to M.RES.,   M.RES. to 13."
                if name == "AGL" else
                "Gaps from left to right  ·  current HP to slash,   slash to max HP,   max HP to INNATE.")
        label(img, M, y + 151, note, 19, MUTED)
    label(img, M, 663, "Both columns use glyphs from one archived Disc 1 capture. An emulator capture of the new spacing is pending.", 17, MUTED)
    return img, report


def december_captures(sheet, old, lighter, equipment):
    img = canvas(1017, "December 2 menu captures", "Disc 1  ·  Matched SwanStation images")
    headers(img, 176, "Menu Text Test", "Lighter Pixel Font")
    for x, source_x, detail in zip(COLS, (622, 32), (old, lighter)):
        center_image(img, x, 236, sheet.crop((source_x, 143, source_x + 570, 571)))
        center_image(img, x, 681, enlarge(detail, 3))
    changed = ImageChops.difference(old, lighter)
    removed = ImageChops.subtract(color_mask(old), color_mask(lighter)).histogram()[255]
    equal = color_mask(changed, (0, 0, 0)).histogram()[255]
    require(old.width * old.height - equal == removed == 73, "Unexpected font comparison")
    label(img, M, 810, "Serge’s card at 3×. The lighter font removes 73 ink pixels in this crop.", 19, MUTED)
    ImageDraw.Draw(img).line((M, 848, W - M, 848), fill=LINE)
    headers(img, 863, ".888 Beta  ·  Equipment", "Menu Text Test  ·  Equipment")
    zooms = [native_pixels(equipment, (x, 590, x + 436, 639), 4, 7) for x in (71, 613)]
    for x, zoom in zip(COLS, zooms):
        center_image(img, x, 923, enlarge(zoom, 5, 6))
    masks = [color_mask(zoom) for zoom in zooms]
    shifted = move_ink(masks[0], [((54, 0, 92, 7), -2)])
    require(shifted.tobytes() == masks[1].tobytes(), "Unexpected M.RES. glyph movement")
    gap_lists = [[b - a for a, b in gap_edges(m, [(34, 49), (50, 93), (94, 109)], (0, 7))]
                 for m in masks]
    require(gap_lists == [[6, 2], [4, 4]], "Equipment M.RES. gaps differ from reference")
    label(img, M, 981, "Equipment at 2 MB. The two-pixel move gives M.RES. four pixels of space on each side.", 20, MUTED)
    return img, {"main_card_removed_ink": removed, "equipment_M.RES._gaps": gap_lists}


def equipment_rows(before, after):
    img = canvas(888, "Clearance under Equipment names",
                 "Matched PCSX-ReARMed images  ·  Populated lists from the earlier Typography builds",
                 "CHRONO CROSS   /   ANOTHER RESOLUTION")
    headers(img, 177, "Typography217", "Typography218")
    report = {}
    for row, (name, item, old, new) in enumerate(zip(
            ("Weapon", "Armor", "Accessory"), ("Silver Swallow", "Mythril Mail", "Power Glove"),
            before, after)):
        y = (248, 440, 632)[row]
        first = 51 if name == "Accessory" else 39
        # The archive's 640x480 presentation repeats every framebuffer row twice.
        native = [native_pixels(frame, (0, 0, 640, 480), 1, 2) for frame in (old, new)]
        old_line, new_line = [color_mask(frame, RULE) for frame in native]
        old_ink, new_ink = [color_mask(frame) for frame in native]
        rule_span = (376, first, 536, first + 1)
        letters = old_ink.crop(rule_span).histogram()[255]
        require(letters and letters + old_line.crop(rule_span).histogram()[255] == 160,
                "Expected rule under the original item text")
        require(new_line.crop((376, first + 2, 536, first + 3)).histogram()[255] == 160,
                "Revised rule does not clear the item")
        text_box = (376, first - 7, 536, first + 2)
        glyphs = old_ink.crop(text_box)
        require(glyphs.tobytes() == new_ink.crop(text_box).tobytes(), "Item name ink changed")
        last_ink = text_box[1] + glyphs.getbbox()[3] - 1
        report[name] = {"old_rule_y": first, "new_rule_y": first + 2,
                        "last_item_ink_y": last_ink, "clear_rows_after": first + 1 - last_ink}
        label(img, M, y, name + "  ·  " + item, 21, PAPER, True)
        label(img, W - M, y, f"Rule moves from row {first} to {first + 2}", 18, MUTED, anchor="rt")
        # Keep the title, first item and count in view. Power Glove occupies slot two.
        top, bottom = (38, 118) if name == "Accessory" else (38, 103)
        for x, frame in zip(COLS, (old, new)):
            center_image(img, x, y + 33, enlarge(frame.crop((316, top, 610, bottom)), 2))
    require([r["clear_rows_after"] for r in report.values()] == [1, 0, 1],
            "Changed populated-list clearance")
    label(img, M, 841, "The y in Mythril Mail reaches the row just above the new rule. The .888 port still needs a populated capture.", 20, MUTED)
    return img, report


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archives", type=Path, help="Directory with the four original ZIPs")
    cli.add_argument("output", type=Path, help="Local directory for the three PNGs")
    args = cli.parse_args()
    lighter_zip, menu_zip, old_zip, new_zip = [args.archives / name for name in ARCHIVES]
    sheet, = read_images(lighter_zip, ["Chrono_Cross_0.888_Pixel_Font_Comparison.png"])
    equipment, = read_images(menu_zip, ["Chrono_Cross_MRES_Menu_Comparison.png"])
    old, lighter = [native_pixels(sheet, (x, 629, x + 567, 746), 3, 3) for x in (622, 32)]
    screens = [f"screens/{name}.png" for name in ("Weapon", "Armor", "Accessory")]
    figures = {
        "Chrono_Cross_0888_Main_Spacing": main_spacing(lighter),
        "Chrono_Cross_0888_December_2_Captures": december_captures(sheet, old, lighter, equipment),
        "Chrono_Cross_Equipment_Rule_Comparison": equipment_rows(read_images(old_zip, screens),
                                                               read_images(new_zip, screens)),
    }
    args.output.mkdir(parents=True, exist_ok=True)
    for name, (figure, metrics) in figures.items():
        figure.save(args.output / (name + ".png"), optimize=True)
        print(name, json.dumps(metrics, sort_keys=True))


if __name__ == "__main__":
    main()
