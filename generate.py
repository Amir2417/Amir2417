"""Draws the profile README images. Run by .github/workflows/profile.yml every day."""
import datetime as dt, json, math, os, random, re, urllib.request
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

USER = "Amir2417"
ROLES = ["Software Engineer at AppDevs", "I build web apps with Laravel"]
CITY = "Dhaka, Bangladesh"
ABOUT = ["Software engineer at AppDevs in Dhaka, Bangladesh. I work across the stack, with PHP and",
         "Laravel on the backend and Vue.js or React in the browser. I also design in Illustrator",
         "and Photoshop."]
CY, VI, AM, WH, MU, BG = "#37d3ff", "#8b6cff", "#ffb65c", "#f2f5ff", "#a9b4d0", "#0d1126"
# icon, label, icon colour, group colour, position around the chip
TOOLS = [("html5", "HTML5", "#e34f26", VI, -285, -160), ("css3", "CSS3", "#1572b6", VI, -95, -170),
         ("vuedotjs", "Vue.js", "#2a9d68", VI, 95, -170), ("react", "React", "#1493b8", VI, 285, -160),
         ("sass", "Sass", "#c9518c", VI, -350, -20), ("tailwindcss", "Tailwind CSS", "#0d9db5", VI, -205, -20),
         ("laravel", "Laravel", "#ff2d20", CY, 205, -20), ("php", "PHP", "#5a62b0", CY, 350, -20),
         ("bootstrap", "Bootstrap", "#7a3fd0", VI, -300, 130), ("adobeillustrator", "Illustrator", "#d97a00", AM, -150, 150),
         ("adobephotoshop", "Photoshop", "#1b7fd0", AM, 0, 160), ("mongodb", "MongoDB", "#3a9438", CY, 150, 150),
         ("mysql", "MySQL", "#2c6f9e", CY, 300, 130)]
FONTS = {}


def font(w):
    if w not in FONTS:
        t = TTFont(f"node_modules/@fontsource/plus-jakarta-sans/files/plus-jakarta-sans-latin-{w}-normal.woff")
        FONTS[w] = t.getGlyphSet(), t.getBestCmap(), t["head"].unitsPerEm
    return FONTS[w]


def width(w, s, t):
    gs, cm, u = font(w)
    return sum(gs[cm[ord(c)]].width for c in t) * s / u


def text(w, s, x, y, t, fill, mid=False, ls=0):
    gs, cm, u = font(w)
    k = s / u
    x -= width(w, s, t) / 2 if mid else 0
    p = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in t:
        g = gs[cm[ord(c)]]
        g.draw(TransformPen(p, (k, 0, 0, -k, x, y)))
        x += g.width * k + ls
    return f'<path fill="{fill}" d="{p.getCommands()}"/>'


def icon(n):
    return re.search(r' d="([^"]+)"', open(f"node_modules/simple-icons/icons/{n}.svg").read())[1]


def rect(x, y, w, h, f, r=0, e="", kids=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" {e}>{kids}</rect>'


def path(d, f="none", e="", kids=""):
    return f'<path d="{d}" fill="{f}" {e}>{kids}</path>'


def poly(ps, f, e="", kids=""):
    return path("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in ps) + "Z", f, e, kids)


def anim(a, v, dur=8, begin=0, kt="", mode="linear"):
    kt = f'keyTimes="{kt}"' if kt else ""
    return f'<animate attributeName="{a}" values="{v}" dur="{dur}s" begin="{begin:.2f}s" {kt} calcMode="{mode}" repeatCount="indefinite"/>'


def bob(px, begin=0):
    return f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {px};0 0" dur="4s" begin="{begin:.2f}s" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" repeatCount="indefinite"/>'


def grad(i, a, b, x2=1, y2=1):
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'


def glow(i, c, a):
    return f'<radialGradient id="{i}"><stop stop-color="{c}" stop-opacity="{a}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'


def save(n, w, h, title, body):
    os.makedirs("assets", exist_ok=True)
    with open(f"assets/{n}.svg", "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{title}</title>{body}</svg>\n')


def typed(x, y, s):
    o, n = "", len(ROLES)
    for i, t in enumerate(ROLES):
        a, m = i / n, len(t)
        steps = [(0, 0)] + ([(a, 0)] if i else [])
        steps += [(a + .42 / n * j / m, width(600, s, t[:j]) + 3) for j in range(1, m + 1)]
        steps += [(a + (.86 + .1 * j / 6) / n, (width(600, s, t) + 3) * (1 - j / 6)) for j in range(7)]
        steps += [((i + 1) / n, 0)] + ([(1, 0)] if i + 1 < n else [])
        kt = ";".join(f"{k:.4f}" for k, _ in steps)
        cur = ";".join(f"{x + v:.1f}" if a <= k < a + 1 / n - 1e-6 else "-99" for k, v in steps)
        o += f'<clipPath id="t{i}">' + rect(x - 1, y - s * 1.1, 0, s * 1.6, "#fff", 0, "", anim("width", ";".join(f"{v:.1f}" for _, v in steps), 8, 0, kt, "discrete")) + "</clipPath>"
        o += f'<g clip-path="url(#t{i})">{text(600, s, x, y, t, "#dbe3ff")}</g>' + rect(-99, y - s * .85, 2.5, s * 1.1, CY, 0, "", anim("x", cur, 8, 0, kt, "discrete"))
    return o


def screen(x, y, seed):
    random.seed(seed)
    o = rect(x - 4, y - 4, 172, 124, "#0a0d1e", 7) + rect(x, y, 164, 116, "url(#m)", 4)
    for i in range(9):
        xx = x + 10 + random.choice([0, 10, 20, 20])
        for _ in range(random.randint(1, 3)):
            n = random.randint(14, 38)
            if xx + n > x + 156:
                break
            a = .05 + i * .055
            o += rect(xx, y + 13 + i * 11, n, 4, random.choice([CY, "#b9a5ff", AM, "#dfe6ff"]), 2, "", anim("width", f"0;0;{n};{n}", 8, 0, f"0;{a:.3f};{a + .04:.3f};1"))
            xx += n + 6
    return o


def header():
    b = "<defs>" + grad("s", "#0b1024", "#1b1747") + grad("m", "#12305c", "#2a1f66") + grad("n", CY, VI, 1, 0) + grad("w", "#141a45", "#3a2a78", 0) + glow("g", CY, .55)
    b += '<clipPath id="c"><rect width="846" height="360" rx="16"/></clipPath><clipPath id="v"><rect x="452" y="34" width="360" height="190" rx="6"/></clipPath></defs><g clip-path="url(#c)">' + rect(0, 0, 846, 360, "url(#s)")
    b += '<g clip-path="url(#v)">' + rect(452, 34, 360, 190, "url(#w)") + f'<circle cx="765" cy="72" r="15" fill="#ffe9c2"/>'
    random.seed(4)
    for i in range(22):
        tw = anim("opacity", ".9;.15;.9", 4, -random.random() * 4) if i % 2 else ""
        b += f'<circle cx="{random.randint(460, 805)}" cy="{random.randint(40, 105)}" r="1.1" fill="#fff" opacity=".8">{tw}</circle>'
    for c, lo, hi, lit in (("#332b7a", 105, 150, 0), ("#171643", 82, 122, 1)):
        x = 448
        while x < 815:
            w, h = random.randint(22, 42), random.randint(lo, hi)
            b += rect(x, 224 - h, w, h, c)
            for wx in range(x + 5, x + w - 6, 9) if lit else ():
                for wy in range(232 - h, 215, 12):
                    if random.random() < .45:
                        b += rect(wx, wy, 4, 5, AM, 0, 'opacity=".85"', anim("opacity", "1;1;.1;1", 8, -random.randint(0, 7)) if random.random() < .2 else "")
            x += w + random.randint(0, 4)
    b += "</g>" + rect(452, 34, 360, 190, "none", 6, 'stroke="#39407e" stroke-width="5"') + rect(630, 34, 4, 190, "#39407e")
    b += f'<ellipse cx="632" cy="215" rx="260" ry="150" fill="url(#g)">{anim("opacity", ".75;1;.75", 4)}</ellipse>'
    b += rect(430, 300, 416, 10, "#4a3f8f", 3) + rect(430, 310, 416, 60, "#110f2c")
    for x in (520, 712):
        b += rect(x + 17, 270, 10, 30, "#0a0d1e") + rect(x, 296, 44, 5, "#0a0d1e", 2)
    b += screen(462, 152, 3) + screen(638, 152, 9)
    b += rect(456, 281, 17, 19, AM, 3) + path("M456 285h-5v9h5", "none", f'stroke="{AM}" stroke-width="3"') + path("M462 276q-5-6 0-11t0-11", "none", 'stroke="#fff" stroke-width="1.8" opacity=".5"', anim("opacity", "0;.6;0", 4))
    b += rect(795, 278, 28, 22, "#d9577f", 4)
    for a, c in ((-48, "#1f9d7a"), (48, "#1f9d7a"), (-22, "#2cc497"), (22, "#2cc497"), (0, "#49e0b3")):
        b += path("M0 0C-9-14-7-32 0-42C7-32 9-14 0 0Z", c, f'transform="translate(809 279) rotate({a})"')
    b += "<g>" + bob(1.6) + path("M560 362C560 300 585 283 632 283S704 300 704 362", "#2c63f0", f'stroke="{CY}" stroke-width="2.5"') + rect(620, 262, 24, 28, "#b9785a", 8)
    b += path("M604 240C602 208 616 196 633 196S663 208 661 240C659 262 648 270 632 270S606 262 604 240Z", "#15122b") + path("M601 238C598 176 667 176 664 238", "none", 'stroke="#e9ecff" stroke-width="6"')
    b += rect(594, 228, 13, 28, VI, 6) + rect(658, 228, 13, 28, VI, 6) + "</g>" + rect(584, 318, 96, 60, "#0a0d1e", 16) + rect(592, 326, 80, 60, "#1c1a45", 12)
    b += text(800, 50, 36, 128, "Amir Sohel", WH, ls=-1.2) + text(800, 50, 36, 182, "Akash", "url(#n)", ls=-1.2) + typed(37, 224, 19) + text(500, 15, 37, 258, CITY, MU)
    save("header", 846, 360, "Amir Sohel Akash, software engineer in Dhaka, Bangladesh", b + "</g>")


def button(n, ic, label):
    b = rect(1, 1, 148, 44, "#12172e", 10, f'stroke="{CY}" stroke-width="1.5"') + path(icon(ic), CY, 'transform="translate(22 14) scale(.75)"')
    save(n, 150, 46, label, b + text(600, 15, 50, 28, label, WH))


OX, OY = 423, 246


def iso(x, y, z=0):
    return OX + (x - y) * .866, OY + (x + y) * .5 - z


def square(x, y, s, z=0):
    h = s / 2
    return [iso(x - h, y - h, z), iso(x + h, y - h, z), iso(x + h, y + h, z), iso(x - h, y + h, z)]


def box(x, y, s, h, top, left, right, edge):
    t, g = square(x, y, s, h), square(x, y, s)
    return poly([t[3], t[2], g[2], g[3]], left) + poly([t[1], t[2], g[2], g[1]], right) + poly(t, top, f'stroke="{edge}" stroke-width="1.5"')


def tech():
    b = "<defs>" + glow("g", "#3a45c8", .5) + '<clipPath id="c"><rect width="846" height="500" rx="16"/></clipPath></defs><g clip-path="url(#c)">' + rect(0, 0, 846, 500, BG)
    b += f'<ellipse cx="{OX}" cy="{OY}" rx="430" ry="240" fill="url(#g)"/>'
    lines = [(iso(*p), iso(*q)) for i in range(-480, 481, 30) for p, q in (((i, -480), (i, 480)), ((-480, i), (480, i)))]
    b += path("".join(f"M{p[0]:.0f} {p[1]:.0f}L{q[0]:.0f} {q[1]:.0f}" for p, q in lines), "none", 'stroke="#6c7cf0" stroke-opacity=".12"')
    wires = dots = ""
    tiles = []
    for i, (n, label, c, edge, sx, sy) in enumerate(TOOLS):
        x, y = sx / 1.732 + sy, sy - sx / 1.732
        bend = (x, 0) if abs(x) >= abs(y) else (0, y)
        d = "M" + "L".join(f"{u:.1f} {v:.1f}" for u, v in (iso(0, 0), iso(*bend), iso(x, y)))
        wires += path(d, "none", f'stroke="{edge}" stroke-opacity=".5" stroke-width="2"')
        for g in (0, -2):
            dots += f'<g><circle r="4" fill="{edge}"/><circle r="1.8" fill="#fff"/><animateMotion path="{d}" dur="4s" begin="{g - i * .31:.2f}s" repeatCount="indefinite"/></g>'
        ix, iy = iso(x - 16.7, y - 16.7, 8)
        t = poly(square(x, y, 54), "#050818", 'fill-opacity=".45"') + "<g>" + bob(-8, -i * .31) + box(x, y, 54, 8, "#f4f6ff", "#b9c4e8", "#8793c6", edge)
        t += path(icon(n), c, f'transform="matrix(1.208 .698 -1.208 .698 {ix:.1f} {iy:.1f})"') + "</g>"
        w = width(600, 14, label) + 16
        tiles.append(t + rect(round(OX + sx - w / 2, 1), OY + sy + 32, round(w, 1), 22, BG, 6, 'fill-opacity=".85"') + text(600, 14, OX + sx, OY + sy + 48, label, "#e8edff", True))
    b += wires + dots + "".join(tiles[:8]) + box(0, 0, 128, 16, "#1b2357", "#121840", "#0c1030", CY)
    for e, c in enumerate((CY, VI, CY)):
        b += poly(square(0, 0, 104 - e * 20, 17), "none", f'stroke="{c}" stroke-width="2"', anim("opacity", ".2;1;.2", 2, -e * .5))
    b += f'<g transform="matrix(.866 .5 -.866 .5 {OX} {OY - 17})">' + text(800, 20, 0, 7, "Amir", "#fff", True) + "</g>" + "".join(tiles[8:])
    for i, (l, c) in enumerate((("Frontend", VI), ("Backend", CY), ("Design", AM))):
        b += f'<circle cx="{306 + i * 104}" cy="478" r="5" fill="{c}"/>' + text(600, 14, 318 + i * 104, 483, l, "#cdd6f0")
    save("tech", 846, 500, "Tools: " + ", ".join(t[1] for t in TOOLS), b + "</g>")


def card(h):
    return rect(.75, .75, 844.5, h - 1.5, "#12172e", 14, 'stroke="#2c3566" stroke-width="1.5"')


def about():
    save("about", 846, 146, "About me: " + " ".join(ABOUT), card(146) + text(800, 20, 24, 40, "About me", WH) + "".join(text(500, 16.5, 24, 72 + i * 26, l, "#cdd6f0") for i, l in enumerate(ABOUT)))


def query(q):
    r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q}).encode(), {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    d = json.load(urllib.request.urlopen(r))
    if d.get("errors"):
        raise SystemExit(d["errors"])
    return d["data"]["user"]


def contributions():
    years = query(f'{{user(login:"{USER}"){{contributionsCollection{{contributionYears}}}}}}')["contributionsCollection"]["contributionYears"]
    parts = " ".join(f'y{y}:contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{y}-12-31T23:59:59Z"){{contributionCalendar{{weeks{{contributionDays{{date contributionCount}}}}}}}}' for y in years)
    data = query(f'{{user(login:"{USER}"){{{parts}}}}}')
    today = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=6)).date()
    days = {dt.date.fromisoformat(d["date"]): d["contributionCount"] for y in data.values() for w in y["contributionCalendar"]["weeks"] for d in w["contributionDays"]}
    return {d: c for d, c in sorted(days.items()) if d <= today}


def stats(days):
    run = best = 0
    for c in days.values():
        run = run + 1 if c else 0
        best = max(best, run)
    seq = list(days.values())
    seq = seq[:-1] if seq and not seq[-1] else seq  # today may still be empty
    now = next((i for i, c in enumerate(reversed(seq)) if not c), len(seq))
    last = max(days)
    start = last - dt.timedelta(days=(last.weekday() + 1) % 7 + 25 * 7)
    weeks = [sum(days.get(start + dt.timedelta(days=w * 7 + i), 0) for i in range(7)) for w in range(26)]
    first = next((d.year for d, c in days.items() if c), last.year)
    plural = lambda n: f"{n} day" + ("" if n == 1 else "s")
    b = "<defs>" + grad("b", CY, VI, 0) + "</defs>" + card(270)
    for x, v, l in ((24, f"{sum(days.values()):,}", f"contributions since {first}"), (330, plural(now), "current streak"), (560, plural(best), "longest streak")):
        b += text(800, 30, x, 58, v, WH) + text(500, 14, x, 82, l, MU)
    step, month = 798 / 26, None
    for i, n in enumerate(weeks):
        h, x, k = max(4, math.sqrt(n / max(weeks + [1])) * 112), 24 + i * step, f"0;{.06 + i * .006:.3f};.95;1"
        b += rect(round(x, 1), round(230 - h, 1), round(step - 7, 1), round(h, 1), "url(#b)", 4, "", anim("height", f"4;{h:.1f};{h:.1f};4", 8, 0, k) + anim("y", f"226;{230 - h:.1f};{230 - h:.1f};226", 8, 0, k))
        m = (start + dt.timedelta(weeks=i)).strftime("%b")
        if month and m != month:
            b += text(500, 12.5, x, 252, m, MU)
        month = m
    save("stats", 846, 270, f"{sum(days.values()):,} contributions, {plural(now)} current streak, {plural(best)} longest streak", b)


if __name__ == "__main__":
    header()
    button("linkedin", "linkedin", "LinkedIn")
    button("facebook", "facebook", "Facebook")
    button("email", "gmail", "Email me")
    tech()
    about()
    stats(contributions())
