"""Native .888 compact runs. Each four-digit group is x, width, y, height.
Y is relative to the existing cap line. Positions and lengths are integers.
"""
from itertools import product
import struct

from menu_type import index
from party_spacing import require
from status_spacing import RUNS

# Preserve the two cap heights and the original baseline and descender rows.
# A missing entry retains the archived form. No substitution of system fonts.
SHORT = {
    'A':'2301 1111 5111 0123 6123 1521',
    'B':'0105 1501 6111 1521 6131 1541',
    'D':'0105 1401 5111 6121 5131 1441',
    'E':'0105 1501 1421 1541',
    'F':'0105 1501 1421',
    'G':'1501 0113 1541 6123 3321',
    'H':'0105 6105 1521',
    'J':'4104 0131 1341',
    'K':'0105 4201 3111 1221 3131 4241',
    'O':'1401 0113 5113 1441',
    'P':'0105 1501 6111 1521',
    'Q':'1501 0113 6113 1441 4231 6141',
    'R':'0105 1501 6111 1521 4131 5241',
    'S':'1601 0111 1521 6131 0641',
    'T':'0701 3114',
    'U':'0104 5104 1441',
    'V':'0102 6102 1122 5122 2341',
    'X':'0201 5201 1211 4211 3121 1231 4231 0241 5241',
    'Y':'0201 5201 1211 4211 3123',
    'a':'1411 0122 5114 1441',
    'b':'0105 1311 4122 1341',
    'd':'5105 1411 0122 1441',
    'e':'1411 0621 0131 1541',
    'f':'2201 1114 0121 2221',
    'g':'5115 1411 0122 1441 1461',
    'h':'0105 1411 5123',
    'i':'0201 0123',
    'j':'3101 3124 0361',
    'k':'0105 4211 3121 1231 3341',
    'n':'0511 5123 0123',
    'o':'1311 0122 4122 1341',
    'p':'0116 1311 4122 1341',
    'q':'5116 1411 0122 1441',
    'r':'0114 1121 2311',
    's':'1511 0321 3331 0541',
    't':'1104 0111 2211 1341',
    'u':'0113 5114 1441',
    'v':'0112 5112 1131 4131 2241',
    'x':'0211 5211 2322 0241 5241',
    'y':'0113 5115 1441 1461',
}
TALL = {
    'A':'2301 1111 5111 0125 6125 1541',
    'B':'0107 1401 5112 1431 5142 1461',
    'C':'1501 0115 1561',
    'D':'0107 1201 3211 5123 3251 1261',
    'G':'1501 0115 1561 3331 6133',
    'H':'0107 6107 1531',
    'J':'5106 0151 1461',
    'K':'0107 5201 4111 3121 1231 3141 4151 5261',
    'O':'1401 0115 5115 1461',
    'P':'0107 1401 5112 1431',
    'Q':'1501 0115 6114 1461 4241 5151 6161',
    'R':'0107 1401 5112 1431 3141 4151 5161',
    'S':'1501 0112 6111 1531 6142 0151 1561',
    'T':'0701 3116',
    'U':'0106 5106 1461',
    'V':'0103 6103 1132 5132 2352',
    'X':'0102 5102 1121 4121 2231 1141 4141 0152 5152',
    'Y':'0102 5102 1121 4121 2231 3143',
    'a':'1421 5133 1441 0151 1561 6161',
    'b':'0107 1321 4133 1361',
    'd':'5107 1421 0133 1461',
    'e':'1421 0133 5131 1541 1561',
    'f':'2201 1116 0121 2221',
    'g':'5126 1421 0133 1461 1481',
    'h':'0107 1421 5134',
    'i':'0201 0125',
    'j':'3101 3126 0381',
    'k':'0107 4221 3131 1241 3151 4261',
    'n':'0521 5134 0134',
    'o':'1321 0133 4133 1361',
    'p':'0127 1321 4133 1361',
    'q':'5127 1421 0133 1461',
    'r':'0125 1131 2321',
    's':'1521 0131 1441 5151 0561',
    't':'1106 0121 2221 1361',
    'u':'0124 5125 1461',
    'v':'0122 6122 1142 5142 2361',
    'x':'0221 5221 1231 4231 3141 1251 4251 0261 5261',
    'y':'0124 5126 1461 1481',
}
OPTIONS = tuple(product(range(5), range(2), range(2), range(2)))


def options(role, choice):
    capital, lower, diagonal, double = choice
    height = 7 if role else 5
    # Five symmetric joins from shallow to deep. Both outside stems stay straight.
    joins = ('1201 6201 3111 5111 4121',
             '1101 7101 2111 6111 3121 5121 4131',
             '1101 7101 2211 5211 4121',
             '1101 7101 2111 6111 3121 5121 4132',
             '1201 6201 2111 6111 3121 5121 4131')
    join = joins[capital]
    if role and capital in (1, 4):
        join = join.replace('2111 6111 3121 5121 4131','2112 6112 3131 5131 4141')
    values = dict(TALL if role else SHORT)
    values['I'] = '0301 1115 0361' if role else '0301 1113 0341'
    values['l'] = '0107 1161' if role else '0105 1141'
    values['M'] = f'010{height} 810{height} '+join
    if role:
        values['N'] = '0107 6107 '+('1111 2121 3131 4141 5151' if diagonal else
                                       '1102 2121 3131 4141 5152')
        values['m'] = ('0125 1321 4134 5321 8134' if lower else
                       '0125 1221 3131 4321 8134 4143')
        values['W'] = ('0105 7105 3224 1151 6151 2161 5161' if double else
                       '0105 7105 3223 1251 5251 2161 5161')
        values['w'] = ('0123 7123 3233 1151 6151 2161 5161' if double else
                       '0123 7123 3223 1251 5251 2161 5161')
    else:
        values['N'] = '0105 6105 '+('1101 2111 3121 4131 5141' if diagonal else
                                       '1102 2111 3121 4131 5132')
        values['m'] = ('0114 1311 4123 5311 8123' if lower else
                       '0114 1211 3121 4311 8123 4132')
        values['W'] = ('0103 7103 3213 1131 6131 2141 5141' if double else
                       '0103 7103 3203 1231 5231 2141 5141')
        values['w'] = ('0112 7112 3213 1131 6131 2141 5141' if double else
                       '0112 7112 3212 1231 5231 2141 5141')
    return values


def original(font, role, ch):
    start, n = struct.unpack_from('<HB', font, index(role, ch))
    return tuple(struct.unpack_from('BBBB', font, RUNS + 4*i) for i in range(start, start+n))


def parse_runs(spec):
    for token in spec.split():
        x, w, y, h = map(int, token)
        yield x, x+w, y+4, h


def design(font, choice):
    result = {}
    for role in range(2):
        specs = options(role, choice)
        for ch in map(chr, range(32, 127)):
            result[role, ch] = (tuple(parse_runs(specs[ch])) if ch in specs
                                else original(font, role, ch))
    return result


def pack(forms):
    """Join sequences on identical edge runs, without changing their pixel union."""
    # Each path permits a glyph to share a prefix and a suffix with its neighbors.
    # A run cannot be assigned to both ends. Subsets are recovered after joining.
    unique = list(dict.fromkeys(frozenset(v) for v in forms.values() if v))
    paths = [[s] for s in unique if not any(s < t for t in unique)]
    def free(path):
        return path[-1] - (path[-2] if len(path)>1 else frozenset())
    while True:
        ends = [(i, side, free(p if side else p[::-1])) for i,p in enumerate(paths)
                for side in range(1 if len(p)==1 else 2)]
        best = max(((len(a & b), -len(a)-len(b), i, s, j, t)
                    for i,s,a in ends for j,t,b in ends if i<j and a & b), default=None)
        if best is None:
            break
        _, _, i, s, j, t = best
        paths[i] = (paths[i] if s else paths[i][::-1]) + (paths[j][::-1] if t else paths[j])
        del paths[j]
    flat = []
    for path in paths:
        prev = set()
        for a,b in zip(path, path[1:]+[set()]):
            common = (a & b)-prev
            flat.extend(sorted(a-prev-common))
            flat.extend(sorted(common))
            prev = common
    locations = {}
    for key in sorted(unique, key=len, reverse=True):
        n = len(key)
        for i in range(len(flat)-n+1):
            if frozenset(flat[i:i+n]) == key:
                locations[key] = i
                break
        else:
            locations[key] = len(flat)
            flat.extend(sorted(key))
    return flat, {k:locations.get(frozenset(v), 0) for k,v in forms.items()}
