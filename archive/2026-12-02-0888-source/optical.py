"""Optical weight studies for the compact .888 menu helper."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
import string

from audit_alphabet import ink, connected
from compact_type import encode, with_serifs
from letterforms import design, OPTIONS, parse_runs
from menu_type import index, search
from party_spacing import require

# Stem sets are nested. Keep counters open by reinforcing only one edge
# on narrow letters. Controls are independent of the M and m joins.
STEMS = ('', 'CEFHLNTUfhknuy', 'ACEFHJKLNTUVafhknruvy',
         'ABCDEFHJKLNPRSTUVabcdefghknprsuvy', 'ABCDEFHJKLNOPQRSTUVabcdefghknopqrsuvy')
CHOICES = tuple(product(range(5), range(2), range(2), range(2)))
ALNUM = string.ascii_letters + string.digits


def forms_for(font, number):
    weight, wide_m, curves, narrow = CHOICES[number-81]
    forms = design(font, OPTIONS[56-41])
    for r in (0, 1):
        for ch in STEMS[weight]:
            runs = forms[r, ch]
            edge = min(x for x,b,y,h in runs)
            end = max(b for x,b,y,h in runs)
            # Widen the primary stroke into the inside of its existing cell.
            def strengthen(x,b,y,h):
                if b-x == 1 and h >= 2:
                    if ch in 'Jadgq' and b == end:
                        return x-1,b,y,h
                    if ch not in 'Jadgq' and (x == edge or ch in 'Ttf'):
                        return x,b+1,y,h
                return x,b,y,h
            forms[r,ch] = tuple(strengthen(*run) for run in runs)
        def put(c, spec):
            forms[r,c] = tuple(parse_runs(spec))
        if weight>=2:
            put('G', '1501 0215 1561 4231 6133' if r else '1501 0213 1541 6123 4221')
            put('S', '1501 0212 6111 1531 5242 0151 1561' if r else '1601 0211 1521 5231 0641')
        if wide_m:
            put('M', '0207 7207 2112 6112 3131 5131 4141' if r else
                     '0205 7205 2111 6111 3121 5121 4131')
        if curves:
            put('m', '0225 2221 4134 5321 8134' if r else '0214 2211 4123 5311 8123')
            put('W', '0205 6205 3224 1151 6151 2161 5161' if r else
                     '0203 6203 3213 1131 6131 2141 5141')
            put('w', '0223 6223 3233 1151 6151 2161 5161' if r else
                     '0212 6212 3213 1131 6131 2141 5141')
        if narrow:
            put('i', '0201 0225' if r else '0201 0223')
            put('j', '2201 2226 0381' if r else '2201 2224 0361')
        # Keep alphanumeric ink bounds and advances. Square opposite corners of
        # zero and open the small triangle of 4 in the most compressed cells.
        put('0', '0501 0215 4215 1561' if r else '0501 0213 4213 1541')
        if r:
            put('8','2201 0212 4212 1431 0242 4242 1461')
        put('4', '3201 2311 1121 3225 0131 0641' if r else '3201 1311 4111 3221 0121 0631 3241')
        if not r:
            put('2','1401 0111 4211 3221 1231 0641')
    return forms


@lru_cache(maxsize=8192)
def topology(points):
    # Foreground is 8-connected. Count enclosed background regions using
    # 4-connectivity, which preserves diagonal walls at this scale.
    rest = {(x,y) for x in range(-1,max(i for i,j in points)+2)
            for y in range(min(j for i,j in points)-1,max(j for i,j in points)+2)} - points
    holes = -1
    while rest:
        todo = [rest.pop()]
        holes += 1
        while todo:
            x,y = todo.pop()
            for p in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if p in rest:
                    rest.remove(p)
                    todo.append(p)
    return holes


@lru_cache(maxsize=50000)
def shape(runs, scale, phase, step):
    points = ink(runs, scale, phase, step)
    start = min(x for x,y in points)
    return frozenset((x-start,y) for x,y in points)


def inspect(forms, small, normal):
    issues = Counter()
    for r in (0,1):
        for s in range(6,18):
            seen = defaultdict(set)
            for c in ALNUM:
                runs = forms[r,c]
                step = (small if s<8 else normal)[index(r,c)+3]
                native = topology(shape(runs,8,0,step))
                for p in range(8):
                    pts = shape(runs,s,p,step)
                    seen[pts].add(c)
                    if connected(pts) != 1 + (c in 'ij'):
                        issues[r,c,'split'] += 1
                    if topology(pts) != native:
                        issues[r,c,'counter'] += 1
            for group in seen.values():
                if len(group)>1:
                    issues[r,''.join(sorted(group)),'indistinct'] += 1
    return issues


def small_steps(font):
    # At 6/8 or 7/8 the two colon dots can run into the next digit.
    # Keep the native dots intact and allow one more unscaled unit.
    result = bytearray(font)
    for r in (0, 1):
        pos = index(r, ':') + 3
        require(result[pos] == 3, "Colon advance changed")
        result[pos] = 4
    return bytes(result)


def candidate(main, font, number):
    regular, report = search(main, font)
    require(report['selected']==37 and 81<=number<=120, 'Invalid optical trial')
    forms = forms_for(font, number)
    require(not inspect(forms,with_serifs(font),with_serifs(regular)), 'Unsafe optical trial')
    return encode(small_steps(font), regular, forms, prefix=PREFIX)


# Enter immediately before the unchanged Type 56 setup. A single short
# digit at 11/8 occupies an eight-pixel slot on the archived stat cards.
# Leave the last column clear. Preserve width, pen and all packet counts.
# $4 points at 0x80192a4c or 0x80192bc8, $5 holds the unscaled pen.
# The descriptor, count and new pen are already in $30, $13 and $28.
PREFIX = (
    0x2641fff5,  # addiu at,s2,-11
    0x00250825,  # or at,at,a1        (require initial pen)
    0x1420000b,  # bnez at,normal
    0x30990100,  # andi t9,a0,0x100   (reject tall font)
    0x2581ffd0,  # addiu at,t4,-48
    0x2c21000a,  # sltiu at,at,10
    0x10200007,  # beqz at,normal
    0x91610001,  # lbu at,1(t3)
    0,           # load delay
    0x00390825,  # or at,at,t9
    0x14200003,  # bnez at,normal
    0,
    0x10000016,  # b setup[21]    (load first run)
    0x241f0007,  # li ra,7
)
