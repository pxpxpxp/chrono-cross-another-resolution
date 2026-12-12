"""Passes 41–80. Check native rectangle ink across both compact roles."""
import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import string

from build_party_hp import resources
from compact_type import guarded, OPTIONS, design, encode, original, with_serifs
from menu_text_metrics import modules, cstring
from menu_type import STRESS, fit, index, search, strings
from party_spacing import require


def samples(main, font, code, gfx):
    rows, names = strings(main, font)
    result = [(k, 'module', s) for k, labels in rows.items() for s in labels]
    result += [('Customize', 'frame', s) for s in names]
    result += [(k, 'stress', s) for k, labels in STRESS.items() for s in labels]
    for obj, screen, where, offsets in (
        (main, 'Main', 'main', (0x3b34,)),
        (font, 'Main', 'helper', (0x59e0, 0x59e7, 0x59f0, 0x59f6, 0x5a0d, 0x5a17)),
        (font, 'Elements', 'helper', (0x5a00, 0x5a09)),
        (font, 'Customize', 'helper', (0x5c20,)),
        (font, 'Controller', 'helper', (0x4428, 0x442e, 0x4463, 0x446e)),
        (code, 'Controller', 'overlay', (0x1fc90, 0x1fc98, 0x1fcf0, 0x1fcfc)),
        (code, 'Main', 'overlay', (0x1f7c8, 0x1f9e4, 0x1fbb4, 0x1f9f0))):
        for offset in offsets:
            result.append((screen, f'{where}+{offset:x}', cstring(obj, offset)))
    pos = 0x1934
    for _ in range(28):
        end = gfx.index(0, pos+1)
        title, detail = gfx[pos+1:end].decode('ascii').split('\r')
        for j, line in enumerate((title, detail)):
            require(line and line.isprintable(), "Unexpected chapter text")
            result.append(('Memory card', f'chapter+{pos:x}.{j}', line))
        pos = end+2
    require(pos == 0x1ef5 and gfx[pos] == 255, "Chapter end marker")
    return result


@lru_cache(maxsize=50000)
def ink(runs, scale, phase, step):
    dots = set()
    for a, b, y, h in runs:
        left = (phase+a)*scale//8
        end = (phase+b)*scale//8
        if step and scale < 8:
            cap = (phase+step)*scale//8-1
            require(left <= cap and end <= cap+1, "Unclampable endpoints")
            left, end = min(left, cap-1), min(end, cap)
        dots.update((x, j) for x in range(left, max(left+1, end)) for j in range(y, y+h))
    return frozenset(dots)


@lru_cache(maxsize=50000)
def connected(dots):
    rest, groups = set(dots), 0
    while rest:
        todo = [rest.pop()]
        groups += 1
        while todo:
            x,y = todo.pop()
            for i in range(x-1, x+2):
                for j in range(y-1, y+2):
                    if (i,j) in rest:
                        rest.remove((i,j))
                        todo.append((i,j))
    return groups


def alphabet(forms, small):
    disconnected = duplicates = 0
    for role in range(2):
        for scale in range(6, 11):
            for phase in range(8):
                seen = set()
                for c in string.ascii_letters:
                    dots = ink(forms[role,c], scale, phase, small[index(role,c)+3])
                    disconnected += connected(dots) != 1+(c in 'ij')
                    duplicates += dots in seen
                    seen.add(dots)
    return disconnected, duplicates


@lru_cache(maxsize=50000)
def sides(runs, scale, phase, step):
    dots = ink(runs, scale, phase, step)
    if not dots:
        return None
    low, high = min(x for x,y in dots), max(x for x,y in dots)
    return (low, high, sum(1 << y for x,y in dots if x==low),
            sum(1 << y for x,y in dots if x==high))


def check_text(forms, steps, role, text, scale, corrected):
    pen = closed = touching = packets = 0
    end, mask = -1, 0
    for c in text:
        runs = forms[role,c]
        packets += len(runs)
        step = steps[index(role, c)+3]
        bounds = sides(runs, scale, pen%8, step if corrected and guarded(c) else 0)
        if bounds:
            x = pen//8*scale
            low, high, left, right = bounds
            require(x+low >= end, "Overlapping glyph columns")
            if x+low == end:
                closed += 1
                touching += bool(mask & left)
            end, mask = x+high+1, right
        pen += steps[index(role, c)+3]
    return closed, touching, packets, end


def measure(corpus, forms, small, large, corrected):
    totals = {s:[0,0,0] for s in range(6, 11)}
    stats = []
    for k, src, text in corpus:
        for r in range(2):
            for s in totals:
                checks = check_text(forms, small if s < 8 else large, r, text, s, corrected)
                for i in range(3):
                    totals[s][i] += checks[i]
                stats.append(checks)
    return totals, stats


def sweep(main, font, code, graphics):
    regular, baseline = search(main, font)
    require(baseline['selected'] == 37, "Unrecognized Type 37")
    corpus = samples(main, font, code, graphics)
    old = {(r,c): original(font,r,c) for r in (0,1) for c in map(chr,range(32,127))}
    december, control = measure(corpus, old, font, font, False)
    type37, _ = measure(corpus, old, regular, regular, False)
    small, regular = with_serifs(font), with_serifs(regular)
    trials = []
    for n, choice in enumerate(OPTIONS, 41):
        forms = design(font, choice)
        metrics, measurements = measure(corpus, forms, small, regular, True)
        split, duplicates = alphabet(forms, small)
        excess = max(a[2]-b[2] for a,b in zip(measurements, control))
        require(all(metrics[s][0]==0 for s in (8,9,10)), "Native gap lost")
        sig = sha256(repr(sorted(forms.items())).encode()).hexdigest()
        trials.append(dict(number=n, choice=choice, sha256=sig, broken=split, duplicate=duplicates,
                           max_extra_runs=excess, scales=metrics))
    require(len(set(t['sha256'] for t in trials)) == 40, "Repeated alphabet")
    return dict(samples=len(corpus), tests_per_pass=len(corpus)*10,
                sources=dict(Counter(k for k,src,t in corpus)),
                december=december, type37=type37, trials=trials), corpus, regular


def inputs(a,b):
    main, font = modules(a, 1)
    require((main,font) == modules(b, 2), "Different fonts")
    _, code, graphics = resources(a.read_bytes())
    require((code,graphics) == resources(b.read_bytes())[1:], "Different menu resources")
    return main, font, code, graphics


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('disc1', type=Path)
    cli.add_argument('disc2', type=Path)
    cli.add_argument('report', type=Path)
    args = cli.parse_args()
    if not __debug__:
        cli.error('Use regular Python')
    report, _, _ = sweep(*inputs(args.disc1, args.disc2))
    args.report.write_text(json.dumps(report, indent=2)+'\n')
    print(report['samples'], report['sources'], report['december'], report['type37'])
    for t in report['trials']:
        print(t['number'], t['broken'], t['duplicate'], t['max_extra_runs'],
              *[t['scales'][s][1] for s in (6,7)])
