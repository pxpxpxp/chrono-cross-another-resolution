"""Private, integer-scaled pixel comparison from test_recovery.py."""


def render(samples, path):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1640" height="960">']

    def box(x, y, w, h, color):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')

    def text(x, y, size, s, color='#f8f5ea'):
        out.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-size="{size}" '
                   f'fill="{color}">{s}</text>')

    box(0, 0, 1640, 960, '#0c171c')
    mint, gold, dim = '#75e6c5', '#f9c47c', '#adc2ca'
    text(60, 61, 24, 'ANOTHER RESOLUTION     /     .888     •     EQUIPMENT', mint)
    text(56, 132, 52, 'Stamina Recovery', '#fff8ed')
    text(1120, 125, 23, '640 × 240   /   Host projection', dim)
    text(60, 211, 23, 'Value', dim)
    text(184, 211, 30, 'Type 127', gold)
    text(906, 211, 30, 'Type 128', mint)
    for k, value, ink in samples:
        top = 238 + [9, 10, 11, 12, 88].index(value)*117
        left = 180 + k*722
        if not k:
            text(66, top+62, 31, str(value))
        box(left, top, 686, 102, '#19303a')
        for x, y in sorted(ink):
            assert 68 <= x <= 208 and 58 <= y <= 71
            box(left+54+(x-68)*4, top+8+(y-59)*8, 4, 8, '#fff8ed')
    text(60, 871, 26, 'Watch the 1 in 10 and the gap between the two 8s.', mint)
    text(60, 920, 22, 'Synthetic values  •  Native glyph masks shown at 4× horizontal and 8× vertical scale  •  No emulator capture', dim)
    path.write_text(''.join(out)+'</svg>\n')
