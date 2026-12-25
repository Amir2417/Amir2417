"""Draws the profile README images. Run by .github/workflows/profile.yml every day."""
import datetime as dt, json, math, os, random, re, urllib.request
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

USER = "Amir2417"
ROLES = ["Software Engineer at AppDevs", "I build web apps with Laravel"]
CITY = "Dhaka, Bangladesh"
ABOUT = """Software engineer with 3+ years of building production web apps, REST APIs and admin dashboards in Laravel.
I have shipped 10+ commercial SaaS products, including remittance, digital wallet, contactless payment and parking booking platforms.
I also work with Claude, prompts and agent harnesses."""
EXPERIENCE = [("Software Engineer, Laravel", "AppDevs", "Jun 2023 to present"),
              ("Junior Software Engineer", "AmaderCode Lab", "Feb 2023 to May 2023"),
              ("Computer Science and Engineering", "Bachelor's degree, IUBAT", "")]
CY, VI, AM, GR, PK, WH, MU, BG = "#37d3ff", "#8b6cff", "#ffb65c", "#3fe0a5", "#ff7fb0", "#f2f5ff", "#a9b4d0", "#0d1126"
# icon (or short text), label, icon colour, group colour, position around the chip
TOOLS = [("html5", "HTML5", "#e34f26", VI, -340, -222), ("css3", "CSS3", "#1572b6", VI, -170, -232),
         ("javascript", "JavaScript", "#c9a800", VI, 0, -238), ("vuedotjs", "Vue.js", "#2a9d68", VI, 170, -232),
         ("react", "React", "#1493b8", VI, 340, -222), ("tailwindcss", "Tailwind CSS", "#0d9db5", VI, -290, -112),
         ("bootstrap", "Bootstrap", "#7a3fd0", VI, -135, -122), ("sass", "Sass", "#c9518c", VI, 135, -122),
         ("jquery", "jQuery", "#0769ad", VI, 290, -112), ("claude", "Claude", "#d97757", GR, -350, 0),
         ("prompt", "Prompts", "#12805a", GR, -205, 0), ("laravel", "Laravel", "#ff2d20", CY, 205, 0),
         ("php", "PHP", "#5a62b0", CY, 350, 0), ("harness", "Agent harness", "#12805a", GR, -290, 112),
         ("git", "Git", "#f05032", PK, -135, 122), ("mysql", "MySQL", "#2c6f9e", CY, 135, 122),
         ("mongodb", "MongoDB", "#3a9438", CY, 290, 112), ("adobeillustrator", "Illustrator", "#d97a00", AM, -340, 222),
         ("adobephotoshop", "Photoshop", "#1b7fd0", AM, -170, 232), ("postman", "Postman", "#ff6c37", PK, 0, 238),
         ("database", "SQL Server", "#b3282d", CY, 170, 232),
         ("composer", "Composer", "#885630", PK, 340, 222)]
GROUPS = [("Frontend", VI), ("Backend", CY), ("AI", GR), ("Tools", PK), ("Design", AM)]
PAYMENTS = [("stripe", "Stripe", "#635bff"), ("paypal", "PayPal", "#003087"), ("FW", "Flutterwave", "#e08a00"),
            ("razorpay", "Razorpay", "#0c5fe0"), ("SSL", "SSLCommerz", "#1f5fae"), ("bK", "bKash", "#d8126a"),
            ("PS", "Paystack", "#0a87ab"), ("aP", "aamarPay", "#2f8f3e"), ("AN", "Authorize.Net", "#24507a"),
            ("Tap", "Tap Payment", "#3b3f46")]
# picture, name, description, colour, x, y, width, height
PROJECTS = [("parking", "ParkToll", "Airport parking booking with admin, vendor and customer panels, dynamic pricing and bookings from 5 external providers.", CY, 0, 42, 556, 232),
            ("nfc", "NFCPay", "Contactless payments, saved cards and peer-to-peer transfers.", VI, 572, 42, 274, 232),
            ("globe", "Remitium", "Cross-border remittance and wallet with virtual cards and KYC.", GR, 0, 290, 271, 236),
            ("send", "XRemit Pro", "Secure remittance transfers with multi-gateway payments.", PK, 287, 290, 272, 236),
            ("chart", "AdCrypto", "Crypto buy and sell platform with wallets and order handling.", AM, 575, 290, 271, 236)]
# small icons drawn here because simple-icons has none for them
OWN = {"prompt": "M2 3h20v18H2zM4 5v14h16V5zM6 8l1.5-1.5L13 12l-5.5 5.5L6 16l4-4zM13 15h5v2h-5z",
       "harness": "M9 1h6v6h-2v3h7v5h2v6h-6v-6h2v-3H6v3h2v6H2v-6h2v-5h7V7H9z",
       "database": "M12 1c5 0 9 1.5 9 3.5S17 8 12 8 3 6.5 3 4.5 7 1 12 1zM3 7.5C5 9.3 8.500 10 12 10s7-.7 9-2.5V12c0 2-4 3.5-9 3.5S3 14 3 12zM3 15c2 1.8 5.5 2.5 9 2.5s7-.7 9-2.5v4.5c0 2-4 3.5-9 3.5s-9-1.5-9-3.5z"}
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
    return OWN.get(n) or re.search(r' d="([^"]+)"', open(f"node_modules/simple-icons/icons/{n}.svg").read())[1]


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


OX = 423


def iso(x, y, z=0):
    return OX + (x - y) * .866, OY + (x + y) * .5 - z


def square(x, y, s, z=0):
    h = s / 2
    return [iso(x - h, y - h, z), iso(x + h, y - h, z), iso(x + h, y + h, z), iso(x - h, y + h, z)]


def box(x, y, s, h, top, left, right, edge):
    t, g = square(x, y, s, h), square(x, y, s)
    return poly([t[3], t[2], g[2], g[3]], left) + poly([t[1], t[2], g[2], g[1]], right) + poly(t, top, f'stroke="{edge}" stroke-width="1.5"')


def board(name, tools, chip, oy, height, title, extra):
    """A chip in the middle, wired to one tile per tool."""
    global OY
    OY = oy
    b = "<defs>" + glow("g", "#3a45c8", .5) + f'<clipPath id="c"><rect width="846" height="{height}" rx="16"/></clipPath></defs><g clip-path="url(#c)">' + rect(0, 0, 846, height, BG)
    b += f'<ellipse cx="{OX}" cy="{OY}" rx="430" ry="{height * .48:.0f}" fill="url(#g)"/>'
    lines = [(iso(*p), iso(*q)) for i in range(-600, 601, 30) for p, q in (((i, -600), (i, 600)), ((-600, i), (600, i)))]
    b += path("".join(f"M{p[0]:.0f} {p[1]:.0f}L{q[0]:.0f} {q[1]:.0f}" for p, q in lines), "none", 'stroke="#6c7cf0" stroke-opacity=".12"')
    wires = dots = back = front = ""
    for i, (n, label, c, edge, sx, sy) in enumerate(tools):
        x, y = sx / 1.732 + sy, sy - sx / 1.732
        bend = (x, 0) if abs(x) >= abs(y) else (0, y)
        d = "M" + "L".join(f"{u:.1f} {v:.1f}" for u, v in (iso(0, 0), iso(*bend), iso(x, y)))
        wires += path(d, "none", f'stroke="{edge}" stroke-opacity=".5" stroke-width="2"')
        for g in (0, -2):
            dots += f'<g><circle r="4" fill="{edge}"/><circle r="1.8" fill="#fff"/><animateMotion path="{d}" dur="4s" begin="{g - i * .31:.2f}s" repeatCount="indefinite"/></g>'
        t = poly(square(x, y, 54), "#050818", 'fill-opacity=".45"') + "<g>" + bob(-8, -i * .31) + box(x, y, 54, 8, "#f4f6ff", "#b9c4e8", "#8793c6", edge)
        if n in OWN or n.islower():
            ix, iy = iso(x - 16.7, y - 16.7, 8)
            t += path(icon(n), c, f'fill-rule="evenodd" transform="matrix(1.208 .698 -1.208 .698 {ix:.1f} {iy:.1f})"') + "</g>"
        else:
            ix, iy = iso(x, y, 8)
            t += f'<g transform="matrix(.866 .5 -.866 .5 {ix:.1f} {iy:.1f})">' + text(800, 21, 0, 7.5, n, c, True) + "</g></g>"
        w = width(600, 14, label) + 16
        t += rect(round(OX + sx - w / 2, 1), OY + sy + 32, round(w, 1), 22, BG, 6, 'fill-opacity=".85"') + text(600, 14, OX + sx, OY + sy + 48, label, "#e8edff", True)
        back, front = (back + t, front) if sy <= 0 else (back, front + t)
    b += wires + dots + back + box(0, 0, 128, 16, "#1b2357", "#121840", "#0c1030", CY)
    for e, c in enumerate((CY, VI, CY)):
        b += poly(square(0, 0, 104 - e * 14, 17), "none", f'stroke="{c}" stroke-width="2"', anim("opacity", ".2;1;.2", 2, -e * .5))
    b += f'<g transform="matrix(.866 .5 -.866 .5 {OX} {OY - 17})">' + text(800, 20, 0, 7, chip, "#fff", True) + "</g>" + front + extra
    save(name, 846, height, title, b + "</g>")


def tech():
    x, b = 423 - sum(width(600, 14, l) + 40 for l, _ in GROUPS) / 2 + 12, ""
    for l, c in GROUPS:
        b += f'<circle cx="{x:.1f}" cy="618" r="5" fill="{c}"/>' + text(600, 14, x + 12, 623, l, "#cdd6f0")
        x += width(600, 14, l) + 40
    board("tech", TOOLS, "Amir", 306, 642, "Tools: " + ", ".join(t[1] for t in TOOLS), b)


def mark(n, c, x, y, s):
    """Gateway icon, or its short name, centred on x, y."""
    if n.islower():
        return path(icon(n), c, f'transform="translate({x - s / 2:.1f} {y - s / 2:.1f}) scale({s / 24:.3f})"')
    return text(800, s * .72, x, y + s * .26, n, c, True)


def during(i, a, b, lo=0, hi=1):
    """Opacity animation: visible from a to b seconds inside gateway i's two-second turn."""
    n = len(PAYMENTS) * 2
    p = [(0, lo), (i * 2 + a, lo), (i * 2 + a + .15, hi), (i * 2 + b - .15, hi), (i * 2 + b, lo), (n, lo)]
    return anim("opacity", ";".join(str(v) for _, v in p), n, 0, ";".join(f"{t / n:.4f}" for t, _ in p))


def payments():
    n = len(PAYMENTS) * 2
    b = "<defs>" + grad("p", "#1a2358", "#2b1d63") + glow("g", "#4a3ff0", .55) + grad("k", CY, VI, 1, 0) + '<clipPath id="c"><rect width="846" height="410" rx="16"/></clipPath></defs><g clip-path="url(#c)">' + rect(0, 0, 846, 410, BG)
    b += '<ellipse cx="690" cy="205" rx="300" ry="260" fill="url(#g)"/>'
    b += text(800, 20, 24, 42, "Payment gateways I have integrated", WH) + text(500, 15, 24, 67, "Checkout, webhook verification and reconciliation", MU)
    wires = rows = names = ticks = ""
    for i, (m, label, c) in enumerate(PAYMENTS):
        x, y = 24 + i % 2 * 254, 92 + i // 2 * 59
        d = f"M{x + 242} {y + 25}H540C572 {y + 25} 566 205 612 205"
        wires += path(d, "none", 'stroke="#5566c8" stroke-opacity=".35" stroke-width="1.6"') + path(d, "none", f'stroke="{CY}" stroke-width="2.5" opacity="0"', during(i, .2, 1.95))
        t = [0, (i * 2 + .4) / n, (i * 2 + 1) / n, 1]
        wires += f'<g opacity="0">{during(i, .3, 1.05)}<circle r="5" fill="#fff" stroke="{CY}" stroke-width="3"/><animateMotion path="{d}" dur="{n}s" keyPoints="0;0;1;1" keyTimes="{";".join(f"{k:.4f}" for k in t)}" calcMode="linear" repeatCount="indefinite"/></g>'
        rows += rect(x, y, 242, 50, "#161d3d", 10, 'stroke="#2f3a72" stroke-width="1.5"') + rect(x, y, 242, 50, "#20306b", 10, f'stroke="{CY}" stroke-width="2" opacity="0"', during(i, 0, 1.95))
        rows += rect(x + 9, y + 8, 48, 34, "#f4f6ff", 7) + mark(m, c, x + 33, y + 25, 22) + text(600, 16, x + 70, y + 31, label, "#eef2ff")
        names += f'<g opacity="{0 if i else 1}">{during(i, 0, 1.98)}' + rect(634, 164, 52, 36, "#f4f6ff", 7) + mark(m, c, 660, 182, 23) + text(600, 15, 696, 187, label, WH) + "</g>"
        ticks += f'<g opacity="0">{during(i, 1.05, 1.98)}' + rect(634, 262, 162, 42, "#149b6b", 10) + path("M652 283l6 6 11-12", "none", 'stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"') + text(600, 15, 682, 288, "Verified", "#fff") + "</g>"
    b += wires + rows + rect(610, 22, 210, 366, "#060919", 28, 'stroke="#6675d8" stroke-width="2"') + rect(619, 31, 192, 348, "url(#p)", 20) + rect(688, 40, 54, 7, "#060919", 3.5)
    b += text(800, 18, 634, 82, "Checkout", WH) + rect(634, 98, 100, 7, "#5f6db8", 3.5) + rect(634, 113, 66, 7, "#434f92", 3.5) + text(500, 13, 634, 150, "Pay with", MU) + names
    b += rect(634, 220, 162, 7, "#434f92", 3.5) + rect(634, 235, 120, 7, "#434f92", 3.5) + rect(634, 262, 162, 42, "#3568e8", 10) + text(600, 15, 715, 288, "Pay now", "#fff", True) + ticks
    b += path("M707 336v-5a8 8 0 0 1 16 0v5", "none", 'stroke="#a9b4d0" stroke-width="2.5"') + rect(703, 336, 24, 18, MU, 4) + rect(678, 368, 74, 4, "#8e9ad6", 2)
    save("payments", 846, 410, "Payment gateways: " + ", ".join(p[1] for p in PAYMENTS), b + "</g>")


def blend(a, b, t):
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02x}" for i in (1, 3, 5))


def wrap(w, s, t, room):
    lines = [""]
    for word in t.split():
        if width(w, s, f"{lines[-1]} {word}") > room:
            lines.append("")
        lines[-1] = f"{lines[-1]} {word}".strip()
    return lines


def art(kind, c):
    """Small looping picture for a project card, drawn on a 180 x 120 area."""
    soft, line = f'fill="none" stroke="{c}" stroke-opacity=".35" stroke-width="1.6"', f'stroke="{c}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "parking":
        b = "".join(path(f"M{20 + i * 52} 14v44M{20 + i * 52} 106v30", "none", f'stroke="{c}" stroke-opacity=".6" stroke-width="2"') for i in range(6))
        car = lambda x, y, f: rect(x, y, 30, 46, f, 9) + rect(x + 5, y + 10, 20, 9, "#0b1024", 3) + rect(x + 6, y + 34, 18, 6, "#0b1024", 2)
        b += car(31, 10, "#5f6db8") + car(83, 10, "#8b6cff") + car(239, 10, "#5f6db8")
        go = '<animateTransform attributeName="transform" type="translate" values="-60 78;135 78;135 78;135 0;135 0;-60 78" keyTimes="0;.35;.4;.6;.97;1" dur="8s" repeatCount="indefinite"/>'
        return b + path("M0 82h280", "none", 'stroke="#a9b4d0" stroke-opacity=".4" stroke-width="2" stroke-dasharray="9 9"') + f'<g transform="translate(135 0)">{go}{car(0, 10, CY)}</g>' + rect(187, 4, 46, 58, "none", 8, f'stroke="{GR}" stroke-width="2"', anim("opacity", "0;0;1;1;0", 8, 0, "0;.58;.62;.97;1"))
    if kind == "globe":
        b = f'<circle cx="90" cy="60" r="46" {soft}/><ellipse cx="90" cy="60" rx="46" ry="16" {soft}/><ellipse cx="90" cy="60" rx="18" ry="46" {soft}/>' + path("M44 60h92", "none", f'stroke="{c}" stroke-opacity=".35"')
        for i, d in enumerate(("M52 74Q80 0 128 48", "M128 48Q150 100 74 92", "M74 92Q20 90 52 74")):
            b += path(d, "none", line + ' stroke-opacity=".75" stroke-dasharray="4 6"') + f'<circle r="4.5" fill="#fff"><animateMotion path="{d}" dur="4s" begin="{-i * 1.3}s" repeatCount="indefinite"/></circle>'
        return b + "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="{c}"/>' for x, y in ((52, 74), (128, 48), (74, 92)))
    if kind == "nfc":
        b = rect(36, 12, 54, 98, "#060919", 11, f'stroke="{c}" stroke-width="2"') + rect(44, 38, 38, 26, c, 5, 'opacity=".85"') + rect(44, 72, 38, 5, "#434f92", 2.5) + rect(44, 83, 24, 5, "#434f92", 2.5) + rect(55, 18, 16, 4, "#434f92", 2)
        b += "".join(path(f"M{102 + i * 13} {48 - i * 9}q{9 + i * 3} {13 + i * 9} 0 {26 + i * 18}", "none", line, anim("opacity", ".15;1;.15", 2, i * .3 - 2)) for i in range(3))
        return b + rect(148, 34, 26, 54, "#1d2750", 6, f'stroke="{c}" stroke-width="2"') + rect(153, 41, 16, 12, GR, 2, "", anim("opacity", ".2;1;.2", 2, -.6))
    if kind == "send":
        d = "M22 88C60 20 110 120 158 30"
        plane = path("M-13-10L15 0L-13 10L-7 0Z", "#fff")
        return path(d, "none", soft.replace('fill="none" ', "") + ' stroke-dasharray="4 6"') + f'<circle cx="22" cy="88" r="10" {soft}/><circle cx="22" cy="88" r="4.5" fill="{c}"/><circle cx="158" cy="30" r="10" {soft}/><circle cx="158" cy="30" r="4.5" fill="{GR}"/><g>{plane}<animateMotion path="{d}" dur="4s" rotate="auto" repeatCount="indefinite"/></g>'
    bars = ((34, 62, 30, 0), (54, 50, 34, 1), (74, 56, 26, 0), (94, 36, 38, 1), (114, 42, 24, 0), (134, 22, 36, 1), (154, 14, 30, 1))
    b = path("M20 104h148", "none", 'stroke="#434f92" stroke-width="2"')
    for i, (x, y, h, up) in enumerate(bars):
        k = GR if up else PK
        b += "<g>" + bob(-4 if up else 4, -i * .5) + path(f"M{x} {y - 9}v{h + 18}", "none", f'stroke="{k}" stroke-width="1.6"') + rect(x - 5, y, 10, h, k, 2) + "</g>"
    return b


def projects():
    b = "<defs>" + "".join(f'<clipPath id="p{i}"><rect width="{w}" height="{h}" rx="14"/></clipPath>' for i, (*_, w, h) in enumerate(PROJECTS)) + "</defs>" + text(800, 22, 0, 24, "Projects", WH)
    for i, (kind, name, info, c, x, y, w, h) in enumerate(PROJECTS):
        b += f'<g transform="translate({x} {y})">' + f'<g clip-path="url(#p{i})">' + rect(0, 0, w, h, "#12172e") + glow(f"g{i}", c, .3) + f'<ellipse cx="{w * .7:.0f}" cy="20" rx="{w * .6:.0f}" ry="150" fill="url(#g{i})"/>'
        b += f'<g transform="translate({w - 300 if w > 400 else (w - 180) / 2} {46 if w > 400 else 14})">{art(kind, c)}</g></g>' + rect(.75, .75, w - 1.5, h - 1.5, "none", 14, 'stroke="#2c3566" stroke-width="1.5"')
        room, ty = (210, 52) if w > 400 else (w - 40, 162)
        b += text(800, 21 if w > 400 else 18, 20, ty, name, WH) + "".join(text(500, 14, 20, ty + 26 + j * 20, l, "#c3cce8") for j, l in enumerate(wrap(500, 14, info, room))) + "</g>"
    save("projects", 846, 526, "Projects: " + ". ".join(f"{p[1]}: {p[2]}" for p in PROJECTS), b)


def card(h):
    return rect(.75, .75, 844.5, h - 1.5, "#12172e", 14, 'stroke="#2c3566" stroke-width="1.5"')


def about():
    b, y = card(262) + text(800, 20, 24, 40, "About me", WH) + text(800, 20, 556, 40, "Experience", WH) + rect(528, 24, 1.5, 214, "#2c3566"), 72
    for para in ABOUT.split("\n"):
        line = ""
        for word in para.split() + [None]:
            if word and width(500, 16, f"{line} {word}") <= 474:
                line = f"{line} {word}".strip()
                continue
            b += text(500, 16, 24, y, line, "#cdd6f0")
            y, line = y + 24, word
        y += 8
    for i, (role, place, when) in enumerate(EXPERIENCE):
        b += text(600, 16, 556, 74 + i * 72, role, "#e8edff") + text(600, 14.5, 556, 95 + i * 72, place, CY) + (text(500, 13.5, 556, 115 + i * 72, when, MU) if when else "")
    save("about", 846, 262, "About me: " + " ".join(ABOUT.split()), b)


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
    first = next((d.year for d, c in days.items() if c), last.year)
    plural = lambda n: f"{n} day" + ("" if n == 1 else "s")
    top = max([1] + [c for d, c in days.items() if d >= start])
    b = "<defs>" + glow("g", "#3a45c8", .5) + '<clipPath id="c"><rect width="846" height="400" rx="16"/></clipPath></defs><g clip-path="url(#c)">' + rect(0, 0, 846, 400, BG)
    b += '<ellipse cx="423" cy="220" rx="430" ry="200" fill="url(#g)"/>'
    at = lambda x, y, z: (200 + (x - y) * 1.08, 84 + (x + y) * .4 - z)
    cells = sorted((w + d, w, d) for w in range(26) for d in range(7) if start + dt.timedelta(days=w * 7 + d) <= last)
    for _, w, d in cells:
        n = days.get(start + dt.timedelta(days=w * 7 + d), 0)
        x, y, h = w * 19, d * 19, 7 + math.sqrt(n / top) * 88 if n else 3
        c = blend("#2f62d8", CY, min(1, n / 8)) if n <= 8 else blend(CY, VI, min(1, (n - 8) / 30))
        c = c if n else "#222b4a"
        t = [at(x, y, h), at(x + 15, y, h), at(x + 15, y + 15, h), at(x, y + 15, h)]
        g = [at(x, y, 0), at(x + 15, y, 0), at(x + 15, y + 15, 0), at(x, y + 15, 0)]
        b += poly([t[3], t[2], g[2], g[3]], blend(c, "#000000", .35)) + poly([t[1], t[2], g[2], g[1]], blend(c, "#000000", .55)) + poly(t, blend(c, "#ffffff", .15) if n else c)
        if n >= top * .4:
            cx, cy = (t[0][0] + t[2][0]) / 2, (t[0][1] + t[2][1]) / 2
            b += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3" fill="none" stroke="#fff" stroke-width="1.5">{anim("r", "2;17", 4, -(n % 4))}{anim("opacity", ".9;0", 4, -(n % 4))}</circle>'
    month = None
    for w in range(26):
        m = (start + dt.timedelta(weeks=w)).strftime("%b")
        if month and m != month:
            x, y = at(w * 19 + 8, 7 * 19 + 14, 0)
            b += text(500, 13, x - 14, y + 8, m, MU, True)
        month = m
    b += text(800, 38, 560, 62, f"{sum(days.values()):,}", WH) + text(500, 15, 560, 87, f"contributions since {first}", MU)
    b += text(800, 26, 28, 342, plural(now), WH) + text(500, 14, 28, 366, "current streak", MU) + text(800, 26, 158, 342, plural(best), WH) + text(500, 14, 158, 366, "longest streak", MU)
    save("stats", 846, 400, f"{sum(days.values()):,} contributions, {plural(now)} current streak, {plural(best)} longest streak", b + "</g>")


if __name__ == "__main__":
    header()
    button("linkedin", "linkedin", "LinkedIn")
    button("facebook", "facebook", "Facebook")
    button("email", "gmail", "Email me")
    tech()
    payments()
    projects()
    about()
    stats(contributions())
