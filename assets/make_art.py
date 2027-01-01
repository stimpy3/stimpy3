"""Draws the README graphics: ordered (Bayer) dithering in Chronicle's purple and orange, fading into its blue.

    python make_art.py <JetBrains Mono .woff2> <output folder>

Needs Pillow. Each picture is an SVG holding small pixel PNGs, so it stays sharp at any size.
"""
import base64, io, json, math, sys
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
NAVY, ORANGE, PURPLE, INK, BLUE, SKY = range(6)
HEX = ["#0c1118", "#ff9b39", "#a583ff", "#161618", "#2f6bff", "#8fb0ff"]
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


def image(img, cell=CELL, x=0, y=0, attrs="", clear=False):
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True, bits=4, **({"transparency": NAVY} if clear else {}))
    data = base64.b64encode(buf.getvalue()).decode()
    return (f'<image {attrs} x="{x}" y="{y}" width="{img.width * cell}" height="{img.height * cell}" '
            f'preserveAspectRatio="none" style="image-rendering:pixelated" href="data:image/png;base64,{data}"/>')


def save(name, w, h, body, css="", label=""):
    style = f"<style>{css}</style>" if css else ""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
           f"<title>{escape(label)}</title>{style}{body}</svg>\n")
    (OUT / name).write_text(svg, encoding="utf-8", newline="\n")
    print(f"{name:20} {len(svg) / 1024:6.1f} KB")


def fox(show, x, bottom, cell=6):
    """Chronicle's fox, acting out one of the shows in fox.json. Dark round the edge, to stand clear."""
    data = json.loads((Path(__file__).parent / "fox.json").read_text())[show]
    fur = {"#": (255, 106, 0), "+": (255, 106, 0), "W": (255, 246, 236), "w": (255, 246, 236), "o": (22, 17, 20)}
    total, body, css = sum(ms for _, ms in data["steps"]), "", ""
    for n, rows in enumerate(data["frames"]):
        high, wide = len(rows), len(rows[0])
        img = Image.new("RGBA", ((wide + 2) * 2, (high + 1) * 2))
        px = img.load()
        solid = {(i, j) for j, row in enumerate(rows) for i, c in enumerate(row) if c != "."}
        for j in range(-1, high):
            for i in range(-1, wide + 1):
                near = any((i + a, j + b) in solid for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
                for k in range(4) if near else ():
                    c, odd = rows[j][i] if (i, j) in solid else "o", k in (1, 2)
                    colour = fur["o"] if c == "+" and not odd else fur["#"] if c == "w" and not odd else fur[c]
                    px[(i + 1) * 2 + k % 2, (j + 1) * 2 + k // 2] = (*colour, 255)
        buf = io.BytesIO()
        img.quantize(8).save(buf, "PNG", optimize=True)
        body += (f'<image class="p p{n}" x="{x}" y="{bottom - (high + 1) * cell}" width="{(wide + 2) * cell}" height="{(high + 1) * cell}" '
                 f'style="image-rendering:pixelated" href="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}"/>')
        at, keys = 0, []
        for frame, ms in data["steps"]:
            keys.append(f"{at / total * 100:.3f}%{{opacity:{int(frame == n)}}}")
            at += ms
        css += f"@keyframes p{n}{{{''.join(keys)}}}.p{n}{{animation-name:p{n};opacity:{int(n == 0)}}}"
    return body, f".p{{animation-duration:{total}ms;animation-timing-function:step-end;animation-iteration-count:infinite}}{css}"


def header():
    rows, frames, seconds = 42, 32, 6
    def frame(n):
        a = 2 * math.pi * n / frames
        def flow(x, y):
            u, v = x / COLS, y / rows
            return (math.sin(u * 7 + a + math.sin(v * 4 - a) * 1.3) + math.sin(u * 12 - v * 5 - a)) / 2
        return paint(COLS, rows, [
            (BLUE, lambda x, y: clamp((1.08 - x / COLS) / 0.16 + flow(x, y) * 0.25)),
            (PURPLE, lambda x, y: clamp((0.96 - x / COLS) / 0.20 + flow(x, y) * 0.25)),
            (ORANGE, lambda x, y: clamp((0.87 - x / COLS) / 0.24 + flow(x, y) * 0.25)),
        ])
    body = image(frame(0))
    for n in range(frames):
        body += image(frame(n), attrs=f'class="f" opacity="0"').replace(
            'style="', f'style="animation-delay:{n * seconds / frames - seconds:.4f}s;', 1)
    css = (f".f{{animation:f {seconds}s steps(1) infinite}}@keyframes f{{0%{{opacity:1}}{100 / frames:.4f}%{{opacity:0}}}}"
           "@media(prefers-reduced-motion:reduce){.f,.p{animation:none!important}}")
    art, moves = fox("header", 650, rows * CELL)
    body, css = body + art, moves + css
    body += words("HELLO, I'M", 30, 28, 3, HEX[INK]) + words("SOHAN", 30, 68, 11, HEX[INK]) + words("BHADALKAR", 30, 159, 9, HEX[INK])
    save("header.svg", W, rows * CELL, body, css, "Hello, I'm Sohan Bhadalkar")


def strip():
    """The header's colours the other way round: out of the dark into blue, purple, then orange."""
    return paint(COLS, 7, [
        (BLUE, lambda x, y: clamp((x / COLS - 0.38) / 0.34)),
        (PURPLE, lambda x, y: clamp((x / COLS - 0.58) / 0.30)),
        (ORANGE, lambda x, y: clamp((x / COLS - 0.78) / 0.28)),
    ])


def heading(name, text, colour):
    save(name, W, 7 * CELL, image(strip()) + words(text, 18, 10, 3, HEX[colour]), label=text.title())


# Project pictures: 40 x 12 pixels drawn at 2px, with no background, so they sit beside a text heading.
def icon(name, label, layers):
    img = paint(40, 12, layers)
    save(name, 80, 24, image(img, cell=2, clear=True), label=label)


def wave(x, y):
    """A voice: quiet, then shaking."""
    tall = 0.6 + 5.2 * (x / 39) ** 0.8 * abs(math.sin(x * 0.55) * 0.6 + math.sin(x * 1.7) * 0.4)
    return 1 if x % 2 == 0 and abs(y - 5.5) <= max(tall, 0.6) else 0


def ridge(x, *peaks):
    return min(top + abs(x - at) * slope for at, top, slope in peaks)


def far(x, y):
    return 0.45 if ridge(x, (13, 1, 0.7), (30, 0, 0.7)) <= y < 9 else 0


def near(x, y):
    return 1 if ridge(x, (6, 4, 0.8), (21, 2, 0.8), (35, 4, 0.8)) <= y < 9 else 0


def edge(x, y):
    """A gap around the near mountains, so they stand clear of the far ones."""
    return 1 if near(x, y + 1) or near(x - 1, y) or near(x + 1, y) else 0


def lake(x, y):
    return {10: 1, 11: 0.5}.get(y, 0)


def frame(x, y):
    """The corners of a camera's viewfinder."""
    return 1 if (x in (0, 39) and (y < 3 or y > 8)) or (y in (0, 11) and (x < 4 or x > 35)) else 0


def capsule(x, y):
    """Solid on the left, see-through on the right."""
    d = math.hypot(max(abs(x - 19.5) - 8, 0), y - 5.5)
    if d > 3.7 or x == 19:
        return 0
    return 1 if x < 19 or d > 2.7 else 0.2


PIN = [".###.", "#####", "##.##", "#####", ".###.", "..#.."]


def pin(x, y):
    return 1 if 17 <= x < 22 and 0 <= y < 6 and PIN[y][x - 17] == "#" else 0


def ground(x, y):
    """Where the pin stands, with a gap left round it."""
    if any(pin(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
        return 0
    d = math.hypot((x - 19.5) / 19.5, (y - 8) / 3.6)
    return (1.05 - d) * 0.95 + 0.05 if d < 1 else 0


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
    body = f'<rect width="{W}" height="{h}" fill="{HEX[NAVY]}"/>' + image(strip())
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


LINKEDIN = [
    "#############", "#############", "##..#########", "##..#########", "#############", "##..#..#...##", "##..#.......#",
    "##..#...##..#", "##..#..###..#", "##..#..###..#", "##..#..###..#", "#############", "#############",
]
ENVELOPE = [
    ".............", ".............", "#############", "##.........##", "#.##.....##.#", "#...##.##...#", "#.....#.....#",
    "#...........#", "#...........#", "#...........#", "#############", ".............", ".............",
]


def card(name, title, detail, art, colour):
    """A plain contact card: pixel icon, name and handle."""
    w, h, dot = 400, 88, 3
    d = "".join(f"M{24 + i * dot} {24 + j * dot}h{dot}v{dot}h-{dot}z" for j, row in enumerate(art) for i, c in enumerate(row) if c == "#")
    save(name, w, h, f'<rect width="{w}" height="{h}" fill="{HEX[NAVY]}"/>'
         f'<path fill="{HEX[colour]}" shape-rendering="crispEdges" d="{d}"/>'
         f'<text x="84" y="39" style="font-size:20px" font-weight="700" fill="{PAPER}">{title}</text>'
         f'<text x="84" y="62" style="font-size:15px" fill="{MUTE}">{detail}</text>'
         f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="none" stroke="{LINE}" stroke-width="2"/>', MONO, title)


def goodbye():
    """The fox by himself, with something to say. No background, so he sits on the page."""
    h, c = 122, 4
    art, css = fox("connect", 16, h - 2, c)
    css += "@media(prefers-reduced-motion:reduce){.p{animation:none!important}}"
    x, y, w, tall = 140, 42, width("LET'S TALK", 3) + 32, 44
    bubble = (f'<g fill="{PAPER}" shape-rendering="crispEdges"><rect x="{x + c}" y="{y}" width="{w - 2 * c}" height="{tall}"/>'
              f'<rect x="{x}" y="{y + c}" width="{w}" height="{tall - 2 * c}"/>'
              f'<rect x="{x - c}" y="{y + 24}" width="{c}" height="12"/><rect x="{x - 2 * c}" y="{y + 28}" width="{c}" height="8"/>'
              f'<rect x="{x - 3 * c}" y="{y + 32}" width="{c}" height="4"/></g>')
    save("fox-connect.svg", W, h, f'<rect y="{h - 2}" width="{W}" height="2" fill="{LINE}"/>' + art + bubble
         + words("LET'S TALK", x + 16, y + 12, 3, HEX[INK]), css, "Let's talk")


OUT.mkdir(parents=True, exist_ok=True)
header()
about()
heading("experience.svg", "EXPERIENCE", ORANGE)
heading("projects.svg", "PROJECTS", PURPLE)
heading("skills-title.svg", "SKILLS", ORANGE)
icon("icon-lucent.svg", "Voice getting louder", [(PURPLE, wave), (ORANGE, lambda x, y: wave(x, y) * clamp((x - 16) / 20))])
icon("icon-neerrikshan.svg", "Mountains and a lake", [(PURPLE, far), (NAVY, edge), (PURPLE, near), (ORANGE, lake)])
icon("icon-medscan.svg", "Capsule in a camera frame", [(SKY, frame), (BLUE, capsule)])
icon("icon-echoes.svg", "Map pin", [(BLUE, ground), (ORANGE, pin)])
skills()
goodbye()
card("card-linkedin.svg", "LinkedIn", "sohan-bhadalkar", LINKEDIN, BLUE)
card("card-email.svg", "Email", "sohanbhadalkar@gmail.com", ENVELOPE, ORANGE)
