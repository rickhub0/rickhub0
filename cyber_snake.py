"""Animated SVG snake for the existing public GitHub calendar; no new dependencies."""
from pathlib import Path
from xml.etree import ElementTree as ET

COLORS = ("#11231f", "#1b5438", "#24884f", "#3cc76d", "#84ffad")

def save_snake(days):
    if not days:
        raise ValueError("Contribution data is empty")
    offset = (days[0][0].weekday() + 1) % 7
    cells = []
    for i, (_, _, level) in enumerate(days):
        col, row = divmod(i + offset, 7)
        cells.append((col, row, level))
    cells.sort(key=lambda c: (c[0], -c[1] if c[0] % 2 else c[1]))
    n = len(cells)
    def xy(c):
        return 27 + c[0] * 17.7, 73 + c[1] * 17.7
    def pos(c):
        x, y = xy(c)
        return f"{x:.2f} {y:.2f}"
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="226" viewBox="0 0 1000 226" role="img" aria-label="Snake traversing actual public GitHub contributions">', '<title>Rickhub0 contribution snake</title><style>text{font-family:ui-monospace,Consolas,monospace}@media(prefers-reduced-motion:reduce){.snake{display:none}}</style><rect width="1000" height="226" rx="3" fill="#091516" stroke="#21443b"/><path d="M1 24V1H85" fill="none" stroke="#75f8a3" stroke-width="2"/><text x="25" y="31" fill="#75f8a3" font-size="17" font-weight="bold">06 / CONTRIBUTION SNAKE</text><text x="25" y="51" fill="#789b91" font-size="11">PUBLIC GITHUB CONTRIBUTIONS • REFRESHED DAILY</text>']
    for i, cell in enumerate(cells):
        x, y = xy(cell)
        c = COLORS[cell[2]]
        anim = ""
        if cell[2] > 0 and 0 < i < n - 1:
            anim = f'<animate attributeName="fill" values="{c};{c};{COLORS[0]};{COLORS[0]}" keyTimes="0;{i/n:.6f};{(i+1)/n:.6f};1" dur="35s" repeatCount="indefinite"/>'
        parts.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="14.5" height="14.5" rx="2" fill="{c}">{anim}</rect>')
    for off in range(5,-1,-1):
        seq = ";".join(pos(cells[(i-off)%n]) for i in range(n))
        color = "#55cfa1" if off else "#d5ffec"
        parts.append(f'<g class="snake" transform="translate({pos(cells[-off%n])})"><rect width="14.5" height="14.5" rx="3" fill="{color}" opacity="{1-off*.11:.2f}"/><animateTransform attributeName="transform" type="translate" values="{seq}" dur="35s" calcMode="discrete" repeatCount="indefinite"/></g>')
    parts.append('<text x="26" y="214" fill="#789b91" font-size="11">Animated route over the real daily contribution grid.</text></svg>')
    svg = "".join(parts)
    ET.fromstring(svg)
    Path("assets/cyber-snake.svg").write_text(svg, encoding="utf-8")
