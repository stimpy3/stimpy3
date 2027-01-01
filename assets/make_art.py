"""Draws the README graphics: ordered (Bayer) dithering in Chronicle's purple and orange.

    python make_art.py <JetBrains Mono .woff2> <output folder>

Needs Pillow. Each picture is an SVG holding small pixel PNGs, so it stays sharp at any size.
"""
import base64, io, math, sys
from html import escape
from pathlib import Path
from PIL import Image

FONT, OUT = Path(sys.argv[1]), Path(sys.argv[2])

BAYER = [
    [0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26],
    [12, 44, 4, 36, 14, 46, 6, 38], [60, 28, 52, 20, 62, 30, 54, 22],
    [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25],
    [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21],
]
NAVY, ORANGE, PURPLE, INK = 0, 1, 2, 3
HEX = ["#0c1118", "#ff9b39", "#a583ff", "#161618"]
PALETTE = [int(h[i:i + 2], 16) for h in HEX for i in (1, 3, 5)]
PAPER, MUTE, LINE, PANEL = "#dfdad6", "#9aa4b2", "#354152", "#151c27"
W, CELL = 840, 6
COLS = W // CELL

GLYPHS = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110", "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
    "R": "11110 10001 10001 11110 10100 10010 10001", "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100", "U": "10001 10001 10001 10001 10001 10001 01110",
    "X": "10001 10001 01010 00100 01010 10001 10001", "'": "00100 00100 00000 00000 00000 00000 00000",
    ",": "00000 00000 00000 00000 00000 00100 01000", " ": "00000 00000 00000 00000 00000 00000 00000",
}


def clamp(x):
    return max(0.0, min(1.0, x))


def words(text, x, y, dot, fill):
    """Pixel letters as one path."""
    d = []
    for n, ch in enumerate(text):
        for row, bits in enumerate(GLYPHS[ch].split()):
            col = 0
            while col < 5:
                run = 0
                while col + run < 5 and bits[col + run] == "1":
                    run += 1
                if run:
                    d.append(f"M{x + (n * 6 + col) * dot} {y + row * dot}h{run * dot}v{dot}h-{run * dot}z")
                col += run or 1
    return f'<path fill="{fill}" shape-rendering="crispEdges" d="{"".join(d)}"/>'


def width(text, dot):
    return (len(text) * 6 - 1) * dot


def paint(cols, rows, layers, base=NAVY):
    """Back to front, like paintDither in Chronicle: a layer draws a pixel where its level beats the threshold."""
    img = Image.new("P", (cols, rows), base)
    img.putpalette(PALETTE)
    px = img.load()
    for y in range(rows):
        for x in range(cols):
            threshold = (BAYER[y & 7][x & 7] + 0.5) / 64
            for colour, level in layers:
                if level(x, y) > threshold:
                    px[x, y] = colour
    return img


def image(img, cell=CELL, x=0, y=0, attrs=""):
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True, bits=2)
    data = base64.b64encode(buf.getvalue()).decode()
    return (f'<image {attrs} x="{x}" y="{y}" width="{img.width * cell}" height="{img.height * cell}" '
            f'preserveAspectRatio="none" style="image-rendering:pixelated" href="data:image/png;base64,{data}"/>')


def save(name, w, h, body, css="", label=""):
    style = f"<style>{css}</style>" if css else ""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
           f"<title>{escape(label)}</title>{style}{body}</svg>\n")
    (OUT / name).write_text(svg, encoding="utf-8", newline="\n")
    print(f"{name:20} {len(svg) / 1024:6.1f} KB")


def header():
    rows, frames, seconds = 42, 32, 6
    def frame(n):
        a = 2 * math.pi * n / frames
        def flow(x, y):
            u, v = x / COLS, y / rows
            return (math.sin(u * 7 + a + math.sin(v * 4 - a) * 1.3) + math.sin(u * 12 - v * 5 - a)) / 2
        return paint(COLS, rows, [
            (PURPLE, lambda x, y: clamp((1.06 - x / COLS) / 0.20 + flow(x, y) * 0.35)),
            (ORANGE, lambda x, y: clamp((0.90 - x / COLS) / 0.26 + flow(x, y) * 0.26)),
        ])
    body = image(frame(0))
    for n in range(frames):
        body += image(frame(n), attrs=f'class="f" opacity="0"').replace(
            'style="', f'style="animation-delay:{n * seconds / frames - seconds:.4f}s;', 1)
    css = (f".f{{animation:f {seconds}s steps(1) infinite}}@keyframes f{{0%{{opacity:1}}{100 / frames:.4f}%{{opacity:0}}}}"
           "@media(prefers-reduced-motion:reduce){.f{animation:none}}")
    body += words("HELLO, I'M", 30, 28, 3, HEX[INK]) + words("SOHAN", 30, 68, 11, HEX[INK]) + words("BHADALKAR", 30, 159, 9, HEX[INK])
    save("header.svg", W, rows * CELL, body, css, "Hello, I'm Sohan Bhadalkar")


def heading(name, text, first, second):
    rows = 7
    strip = paint(COLS, rows, [
        (second, lambda x, y: clamp((x / COLS - 0.42) / 0.5)),
        (first, lambda x, y: clamp((x / COLS - 0.72) / 0.34)),
    ])
    save(name, W, rows * CELL, image(strip) + words(text, 18, 10, 3, HEX[first]), label=text.title())


def banner(name, text, field, other, art):
    """A project's name on a solid colour that breaks up into a small picture."""
    rows = 16
    img = paint(COLS, rows, [
        (field, lambda x, y: clamp((92 - x) / 16)),
        *[(other if c is None else c, f) for c, f in art],
    ])
    save(name, W, rows * CELL, image(img) + words(text, 24, 27, 6, HEX[INK]), label=text)


def wave(x, y):
    """A voice: quiet, then shaking."""
    if x < 84 or x % 2:
        return 0
    k = (x - 84) / 56
    tall = 1 + 6.6 * k * abs(math.sin(x * 0.55) * 0.65 + math.sin(x * 1.7) * 0.35)
    return 1 if abs(y - 7.5) <= tall else 0


def ridge(x, base, *peaks):
    return min([base] + [top + abs(x - at) * slope for at, top, slope in peaks])


def far(x, y):
    top = ridge(x, 30, (108, 1, 0.75), (130, 2.5, 0.7))
    return 0.4 if y >= top and y < 13 and x > 92 else 0


def near(x, y):
    top = ridge(x, 30, (98, 7, 0.8), (119, 4, 0.8), (137, 6.5, 0.8))
    return 1 if y >= top and y < 13 and x > 88 else 0


def edge(x, y):
    """A gap around the near mountains, so they stand clear of the far ones."""
    return 1 if near(x, y + 1) or near(x - 1, y) or near(x + 1, y) else 0


def lake(x, y):
    return (1 if y == 14 else 0.5) if y >= 14 and x > 92 else 0


def pill(cx, cy, half):
    """Half of a capsule: -1 left, 1 right."""
    def level(x, y):
        dx, dy = x - cx, y - cy
        if math.hypot(max(abs(dx) - 7, 0), dy) > 4.6 or dx * half < 0:
            return 0
        return 1 if half < 0 else clamp(0.95 - (dy + 4.6) / 14)
    return level


def rings(x, y):
    d = math.hypot(x - 117, (y - 7.5) * 1.15)
    return clamp((0.5 + 0.5 * math.cos(d * 1.05)) * (1.15 - d / 27)) if x > 84 else 0


def pin(x, y):
    dx, dy = abs(x - 117), y - 5.5
    head = math.hypot(dx, dy) <= 4.2 and math.hypot(dx, dy) > 1.5
    return 1 if head or (4 <= dy + 1.5 and dy <= 8 and dx <= (8 - dy) * 0.75 and math.hypot(dx, dy) > 1.5) else 0


def halo(x, y):
    return 1 if any(pin(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)) or math.hypot(x - 117, y - 5.5) < 2 else 0


MONO = ("@font-face{font-family:JB;font-weight:100 800;src:url(data:font/woff2;base64,"
        + base64.b64encode(FONT.read_bytes()).decode() + ") format('woff2')}"
        "text{font-family:JB,ui-monospace,Consolas,monospace;font-size:16px;white-space:pre}")


def about():
    rows = [
        ("Role", "Full stack developer, AI/ML"), ("Studying", "B.Tech Computer Engineering, 2023-2027"),
        ("Honours", "Data Science"), ("CGPA", "9.64 / 10"), ("College", "K. J. Somaiya College of Engineering, Mumbai"),
        ("Worked at", "Percipere (AI/ML), MeshCraft (Web)"), ("Based in", "Thane, Maharashtra, India"),
    ]
    h = 72 + len(rows) * 30 + 18
    bar = paint(COLS, 7, [(PURPLE, lambda x, y: clamp((x / COLS - 0.35) / 0.4)), (ORANGE, lambda x, y: clamp((x / COLS - 0.66) / 0.3))])
    body = f'<rect width="{W}" height="{h}" fill="{HEX[NAVY]}"/>' + image(bar)
    body += f'<text x="24" y="27" font-weight="700" fill="{HEX[PURPLE]}">sohan@devbox</text>'
    for n, (key, value) in enumerate(rows):
        y = 84 + n * 30
        body += (f'<text x="24" y="{y}" font-weight="700" fill="{HEX[ORANGE]}">{key}</text>'
                 f'<text x="124" y="{y}" fill="{LINE}">{"." * 8}</text><text x="220" y="{y}" fill="{PAPER}">{escape(value)}</text>')
    body += f'<rect x="1" y="1" width="{W - 2}" height="{h - 2}" fill="none" stroke="{LINE}" stroke-width="2"/>'
    save("about.svg", W, h, body, MONO, "About Sohan")


SKILLS = [
    ("Languages", ["Python", "C++", "JavaScript"]),
    ("Web and backend", ["React", "React Native", "Node.js", "Express", "FastAPI", "Socket.IO", "Redis", "BullMQ"]),
    ("Data and cloud", ["PostgreSQL", "pgvector", "MongoDB", "MySQL", "AWS", "Docker", "Git", "CI/CD", "Google Earth Engine"]),
    ("LLM and GenAI", ["RAG", "QLoRA", "Distillation", "LangChain", "LangGraph", "Hugging Face", "Ollama", "Speech (STT/TTS)"]),
    ("Retrieval and ML", ["PyTorch", "Hybrid search", "Reranking", "Qdrant", "RAGAS", "U-Net", "K-Means"]),
]


def skills():
    y, body = 20, ""
    for n, (group, items) in enumerate(SKILLS):
        tone = HEX[ORANGE if n % 2 == 0 else PURPLE]
        body += f'<rect x="24" y="{y + 9}" width="12" height="12" fill="{tone}"/><text x="46" y="{y + 21}" font-weight="700" fill="{tone}">{group}</text>'
        x = 230
        for item in items:
            w = round(len(item) * 9.6) + 24
            if x + w > W - 20:
                x, y = 230, y + 40
            body += (f'<rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="30" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>'
                     f'<text x="{x + 12}" y="{y + 21}" fill="{PAPER}">{escape(item)}</text>')
            x += w + 8
        y += 52
    h = y + 2
    save("skills.svg", W, h, f'<rect width="{W}" height="{h}" fill="{HEX[NAVY]}"/>{body}'
         f'<rect x="1" y="1" width="{W - 2}" height="{h - 2}" fill="none" stroke="{LINE}" stroke-width="2"/>', MONO, "Skills")


def button(name, text, field, other):
    cols, rows, dot = 40, 8, 3
    img = paint(cols, rows, [(field, lambda x, y: 1), (other, lambda x, y: clamp((x - 27) / 14))])
    save(name, cols * CELL, rows * CELL, image(img) + words(text, 16, 14, dot, HEX[INK]), label=text.title())


OUT.mkdir(parents=True, exist_ok=True)
header()
about()
heading("experience.svg", "EXPERIENCE", ORANGE, PURPLE)
heading("projects.svg", "PROJECTS", PURPLE, ORANGE)
heading("skills-title.svg", "SKILLS", ORANGE, PURPLE)
heading("connect.svg", "CONNECT", PURPLE, ORANGE)
banner("lucent.svg", "LUCENT", ORANGE, PURPLE, [(None, wave)])
banner("neerrikshan.svg", "NEERRIKSHAN", PURPLE, ORANGE, [(PURPLE, far), (NAVY, edge), (PURPLE, near), (ORANGE, lake)])
banner("medscan.svg", "MEDSCAN", ORANGE, PURPLE, [(ORANGE, pill(104, 7.5, -1)), (None, pill(104, 7.5, 1)), (None, pill(128, 7.5, -1)), (ORANGE, pill(128, 7.5, 1))])
banner("echoes.svg", "ECHOES", PURPLE, ORANGE, [(PURPLE, rings), (NAVY, halo), (None, pin)])
skills()
button("linkedin.svg", "LINKEDIN", PURPLE, ORANGE)
button("email.svg", "EMAIL", ORANGE, PURPLE)
