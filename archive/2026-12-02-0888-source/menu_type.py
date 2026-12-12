"""Measure 40 tracking alternatives using the exact December 2 .888 font."""
import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import string
import struct

from menu_text_metrics import FRAME_NAMES, HELPER_BASE, cstring, modules
from party_spacing import require
from status_spacing import DESCRIPTORS, RUNS, ink_reader

# Addresses of strings in the menu module. The controller suffix is a separate draw.
SCREENS = {
    "Main": (0x3a24, 0x3ad0, 0x3aff, 0x3b04, 0x3b18, 0x3b22, 0x3ade, 0x3c29),
    "Status": (0x3a48, 0x3af9, 0x3b09, 0x3b13, 0x3b1d, 0x3b2c),
    "Equipment": (0x3a37, 0x3a82, 0x3aec, 0x3af3, 0x3ad7),
    "Items": (0x3aaf, 0x3b30, 0x3c1c),
    "Elements": (0x3a0c, 0x3ab9),
    "Profile": (0x3ac1,),
    "Controller": (0x3a67, 0x3a75, 0x3b3b, 0x3b46, 0x3b63),
    "Customize": (0x3a59, 0x3a9a, 0x3aa5),
    "Memory card": (0x3a8e, 0x3ac9, 0x3ae5, 0x3b0e, 0x3b27, 0x3c24, 0x3c2e),
}
# Extra stress strings have no asserted game coordinates or active renderer.
STRESS = {"Main": ["Serge", "Kid", "Mel", "243/243", "214/214", "204/204"],
          "Status": ["STR. 111", "M.RES. 999", "AGL. 1"],
          "Equipment": ["Silver Swallow", "Mythril Mail", "Power Glove", "M.DEF. 100"],
          "Items": ["Key Items 99", "Power Glove  1"],
          "Elements": ["Allocate / Use Elements 99"],
          "Profile": ["Serge", "STAMINA RECOVERY"],
          "Controller": ["Analog Controller (DUALSHOCK)"],
          "Customize": ["Frame 15"],
          "Memory card": ["Block# 15", "Slot 2"]}
GROUPS = ("OUbop", "BDPRXY", "VWvw")
OPTIONS = ("", "m", "Il", "ml", "mIl")


def index(role, ch):
    return DESCRIPTORS + 4 * (95 * role + ord(ch) - 32)


def strings(main, font):
    rows = {key: [cstring(main, p) for p in offsets] for key, offsets in SCREENS.items()}
    rows["Memory card"].append(cstring(font, 0x4438))
    names = [cstring(font, p - HELPER_BASE) for p in struct.unpack_from("<15I", font, FRAME_NAMES)]
    require(len(set(names)) == 15 and all(s[0] == s[-1] == '"' for s in names),
            "Invalid frame-name table")
    return rows, names


def advance(font, role, text):
    return sum(font[index(role, ch)+3] for ch in text)


def fit(font, name):
    pen = advance(font, 1, name)
    scale = next(s for s in range(10, 6, -1) if pen * s // 8 <= 137)
    require(ink_reader(font, 1, scale)(name)[1] <= 136, "Frame name overflow")
    return scale


@lru_cache(maxsize=16384)
def edges(font, role, ch, scale, phase):
    start, count, step = struct.unpack_from("<HBB", font, index(role, ch))
    if ch == " ":
        require(count == 0, "Unexpected visible space")
        return step, None, None
    lo, hi = 1000, -1
    for j in range(start, start + count):
        a, b, y, h = struct.unpack_from("BBBB", font, RUNS + 4*j)
        require(a < b and h and y+h <= 16, "Invalid glyph bounds")
        x = (phase+a)*scale//8
        lo, hi = min(lo, x), max(hi, x+1, (phase+b)*scale//8)
    require(0 <= lo < hi, "Invalid ink")
    return step, lo, hi


def metrics(font, role, text, scale):
    pen = 0
    right = None
    gaps = []
    for ch in text:
        step, lo, hi = edges(font, role, ch, scale, pen % 8)
        origin = pen//8 * scale
        if lo is not None:
            if right is not None:
                gaps.append(origin + lo - right)
            right = origin + hi
        pen += step
    return right, gaps


def variants(font):
    for flags, extra in product(product((False, True), repeat=3), OPTIONS):
        selected = "".join(g for g, enabled in zip(GROUPS, flags) if enabled) + extra
        revision = bytearray(font)
        changes = []
        for role in (0, 1):
            for ch in selected:
                addr = index(role, ch) + 3
                gap = revision[addr] - edges(font, role, ch, 8, 0)[2]
                require(gap in (1, 2), "Unexpected bearing")
                if gap == 2:
                    revision[addr] -= 1
                    changes.append(f"{role}{ch}")
        yield bytes(revision), changes


def score(font, rows, names):
    # At native scale leave two columns after single-stem I and l. All other
    # letters aim for one. A digit's intentional leading inset is independent.
    deviations = 0
    for role in (0, 1):
        for ch in string.ascii_letters:
            adv, _, right = edges(font, role, ch, 8, 0)
            deviations += abs(adv - right - (2 if ch in "Il" else 1))
    scales = [fit(font, name) for name in names]
    frame_gaps = [g for name, s in zip(names, scales) for g in metrics(font, 1, name, s)[1]]
    report = {}
    for screen, labels in rows.items():
        samples = labels + STRESS[screen] + (names if screen == "Customize" else [])
        checks = [(scale, *metrics(font, r, text, scale))
                  for r in (0, 1) for scale in (6, 7, 8, 9, 10) for text in samples]
        safe = [g for s, _, gaps in checks if s >= 8 for g in gaps]
        require(min(safe) >= 1, "Lost glyph separation at 8/8 or above")
        report[screen] = dict(samples=len(samples), measurements=len(checks),
                              min_gap_8_to_10=min(safe),
                              stress_6_zero_or_negative=sum(g <= 0 for s, _, gaps in checks
                                                            if s == 6 for g in gaps),
                              stress_7_zero_or_negative=sum(g <= 0 for s, _, gaps in checks
                                                            if s == 7 for g in gaps))
    return dict(bearing_deviations=deviations, scales=dict(sorted(Counter(scales).items())),
                frame_contacts=sum(g <= 0 for g in frame_gaps), screens=report)


def search(main, font):
    rows, names = strings(main, font)
    tests = []
    candidates = {}
    for n, (f, changes) in enumerate(variants(font), 1):
        digest = sha256(f).hexdigest()
        require(digest not in candidates, "Duplicate trial")
        candidates[digest] = f
        tests.append(dict(trial=n, font_sha256=digest, changes=changes, **score(f, rows, names)))
    require(len(tests) == 40, "Expected 40 unique passes")

    def rank(t):
        return (t["frame_contacts"], t["scales"].get(7, 0), t["bearing_deviations"],
                sum(v["stress_7_zero_or_negative"] for v in t["screens"].values()),
                len(t["changes"]))

    best = min(tests, key=rank)
    winner = candidates[best["font_sha256"]]
    report = dict(selected=best["trial"], trials=tests,
                  widths_8=[dict(screen=k, text=t, role=r,
                                 before=metrics(font, r, t, 8)[0],
                                 after=metrics(winner, r, t, 8)[0])
                            for k, labels in rows.items() for t in labels for r in (0, 1)],
                  frames=[dict(text=t, before=[fit(font, t), metrics(font, 1, t, fit(font, t))[0]],
                               after=[fit(winner, t), metrics(winner, 1, t, fit(winner, t))[0]])
                          for t in names])
    return winner, report


def run(a, b, output):
    main, font = modules(a, 1)
    require((main, font) == modules(b, 2), "US resources disagree")
    _, report = search(main, font)
    output.write_text(json.dumps(report, indent=2) + "\n")
    for n in (1, report["selected"]):
        trial = report["trials"][n-1]
        print(n, trial["changes"], trial["bearing_deviations"], trial["scales"],
              trial["frame_contacts"], sum(v["stress_7_zero_or_negative"]
                                           for v in trial["screens"].values()))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disc1", type=Path)
    cli.add_argument("disc2", type=Path)
    cli.add_argument("report", type=Path)
    args = cli.parse_args()
    if not __debug__:
        cli.error("Use regular Python to retain parser checks")
    run(args.disc1, args.disc2, args.report)
