import random, sys
from iso import Scene, shade
INK = ("#3d3a33", "#2a2823", "#16150f"); CREAM = ("#fffaf1", "#f6ead6", "#e3d2b6"); SAND = ("#efe0c8", "#e2cfb1", "#cdb792")
ROAD, DASH, GRASS, WATER = "#dccfba", "#fbf8f2", "#e7e6cf", "#cddbdc"
N = 10

def road_x(s, y0, y1, clip, dashes=True):
    s.poly([(0, y0, 0), (N, y0, 0), (N, y1, 0), (0, y1, 0)], ROAD)
    if dashes:
        m = (y0 + y1) / 2
        s.line((0.2, m, 0), (N - .2, m, 0), DASH, 1.6, 'stroke-dasharray="7 7" stroke-linecap="round"')
def road_y(s, x0, x1, clip, dashes=True):
    s.poly([(x0, 0, 0), (x1, 0, 0), (x1, N, 0), (x0, N, 0)], ROAD)
    if dashes:
        m = (x0 + x1) / 2
        s.line((m, .2, 0), (m, N - .2, 0), DASH, 1.6, 'stroke-dasharray="7 7" stroke-linecap="round"')
def plot(s, x, y, w, d, fill=GRASS):
    s.poly([(x, y, 0), (x + w, y, 0), (x + w, y + d, 0), (x, y + d, 0)], fill)

def uk():
    s = Scene(h=420, oy=160, k=20, uid="uk"); clip = s.tile()
    plot(s, .5, .5, 5.7, 5.3); plot(s, .5, 7.9, 5.7, 1.6); plot(s, 8.2, .5, 1.3, 5.3); plot(s, 8.2, 7.9, 1.3, 1.6)
    road_x(s, 6.2, 7.5, clip); road_y(s, 6.6, 7.9, clip)
    s.disc(7.25, 6.85, 0, 1.25, ROAD); s.disc(7.25, 6.85, 0, .62, GRASS); s.disc(7.25, 6.85, 0, .62, "none", 'stroke="#fbf8f2" stroke-width="1.4"')
    for t in [(1.0, 1.0, 1.05, 0), (5.6, 1.0, .9, 1), (.95, 5.3, .95, 2), (8.9, 1.2, 1.0, 1), (8.8, 3.4, .9, 0)]: s.tree(*t)
    # main building: 26 Bow Road, three storeys
    x, y, w, d, h = 1.7, 1.7, 3.9, 2.9, 2.25
    s.shadow(x, y, w, d, h, clip)
    s.box(x, y, 0, w, d, h, *CREAM, edge="#fffdf8")
    s.box(x - .08, y - .08, h, w + .16, d + .16, .12, "#fffdf8", "#eadcc4", "#d6c3a4")       # parapet
    s.poly([(x + .3, y + .3, h + .121), (x + w - .3, y + .3, h + .121), (x + w - .3, y + d - .3, h + .121), (x + .3, y + d - .3, h + .121)], "#efe2cd")
    s.box(x + .35, y + .4, h + .12, .8, .6, .3, "#4a463f", "#2a2823", "#16150f")              # roof plant
    s.box(x + 2.9, y + .5, h + .12, .5, .5, .2, "#fffaf1", "#e2cfb1", "#cdb792")
    s.wins_left(x, y + d, .0, w, h, 6, 3, "#2a2823", mx=.3, mz=.2, gap=.2, lit={(1, 1), (4, 2), (5, 0)}, litfill="#ffb35c", cls='class="iso-lit"')
    s.wins_right(x + w, y, .0, d, h, 4, 3, "#16150f", my=.28, mz=.2, gap=.2, lit={(2, 1)}, litfill="#f28a1a", cls='class="iso-lit"')
    # entrance + awning on the left face
    s.poly([(x + 1.72, y + d, 0), (x + 2.32, y + d, 0), (x + 2.32, y + d, .62), (x + 1.72, y + d, .62)], "#12110e")
    s.box(x + 1.55, y + d, .66, .94, .42, .07, "#ffb35c", "#f28a1a", "#c96a05")
    s.tree(1.3, 5.25, .8, 1); s.tree(5.3, 5.3, .85, 0)
    s.car(3.0, 6.35, "x", "#12110e"); s.car(5.0, 6.98, "x", "#f28a1a")
    s.tree(1.4, 8.6, 1.0, 2); s.tree(3.4, 8.7, .9, 0); s.tree(5.4, 8.55, 1.0, 1); s.tree(8.9, 8.7, .9, 2)
    s.pin(x + w / 2 + .2, y + d / 2 + .35, h + .13)
    return s.svg("Illustration of a three-storey office building beside a roundabout, with a location pin above it")

def nl():
    s = Scene(h=420, oy=188, uid="nl"); clip = s.tile()
    plot(s, .5, .5, 9, 5.0)
    # canal
    s.poly([(0, 7.0, 0), (N, 7.0, 0), (N, 8.7, 0), (0, 8.7, 0)], "#b9c9cb")
    s.poly([(0, 7.16, 0), (N, 7.16, 0), (N, 8.7, 0), (0, 8.7, 0)], WATER)
    for yy, x0, x1 in [(7.6, 1.0, 2.4), (8.2, 3.2, 4.3), (7.5, 5.2, 6.1), (8.3, 6.6, 7.8), (7.7, 8.5, 9.3)]:
        s.line((x0, yy, 0), (x1, yy, 0), "#fbfdfd", 1.4, 'stroke-linecap="round" opacity=".8" class="iso-ripple"')
    road_x(s, 5.75, 6.55, clip, dashes=True)
    for t in [(1.0, 1.0, 1.0, 0), (8.9, 1.1, .95, 1), (8.8, 4.6, .9, 2)]: s.tree(*t)
    # podium + two towers (Queens Towers)
    s.shadow(1.7, 1.6, 5.9, 3.5, 3.0, clip)
    s.box(1.7, 1.6, 0, 5.9, 3.5, .7, *SAND, edge="#fbf4e6")
    s.wins_left(1.7, 5.1, 0, 5.9, .7, 12, 1, "#2a2823", mx=.25, mz=.16, gap=.14)
    s.wins_right(7.6, 1.6, 0, 3.5, .7, 7, 1, "#16150f", my=.25, mz=.16, gap=.14)
    # tower B (cream, lower) drawn first: it is further back on x? (smaller x+y first)
    s.box(2.1, 2.0, .7, 2.3, 2.3, 6.4, *INK, edge="#57534b")
    random.seed(4)
    lit = {(random.randrange(5), random.randrange(15)) for _ in range(12)}
    s.wins_left(2.1, 4.3, .7, 2.3, 6.4, 5, 15, "#55514a", mx=.16, mz=.14, gap=.1, lit=lit, litfill="#ffcf96", cls='class="iso-lit"')
    lit = {(random.randrange(5), random.randrange(15)) for _ in range(8)}
    s.wins_right(4.4, 2.0, .7, 2.3, 6.4, 5, 15, "#34312b", my=.16, mz=.14, gap=.1, lit=lit, litfill="#f28a1a", cls='class="iso-lit"')
    s.sheen(2.1, 2.0, .7, 2.3, 2.3, 6.4)
    s.box(2.1, 2.0, 7.1, 2.3, 2.3, .16, "#ffb35c", "#f28a1a", "#c96a05")
    s.box(2.7, 2.6, 7.26, 1.1, 1.1, .3, "#3d3a33", "#2a2823", "#16150f")
    s.box(4.9, 2.4, .7, 2.3, 2.3, 4.9, *CREAM, edge="#fffdf8")
    s.wins_left(4.9, 4.7, .7, 2.3, 4.9, 4, 10, "#2a2823", mx=.2, mz=.18, gap=.16, lit={(1, 3), (2, 7), (0, 8)}, litfill="#ffb35c", cls='class="iso-lit"')
    s.wins_right(7.2, 2.4, .7, 2.3, 4.9, 4, 10, "#16150f", my=.2, mz=.18, gap=.16, lit={(2, 5)}, litfill="#f28a1a", cls='class="iso-lit"')
    s.box(4.82, 2.32, 5.6, 2.46, 2.46, .12, "#fffdf8", "#eadcc4", "#d6c3a4")
    s.box(5.5, 3.0, 5.72, .8, .8, .22, "#4a463f", "#2a2823", "#16150f")
    for xx in (1.1, 2.7, 4.3, 5.9, 7.5, 9.0): s.tree(xx, 5.4, .72, int(xx) % 3)
    s.car(2.2, 5.95, "x", "#12110e"); s.car(6.4, 5.95, "x", "#fbf8f2")
    # bridge over the canal + boat
    s.box(8.0, 6.9, .0, .9, 1.9, .16, "#efe0c8", "#e2cfb1", "#cdb792")
    s.box(2.4, 7.55, .0, 1.5, .5, .14, "#fffaf1", "#f28a1a", "#c96a05"); s.box(2.8, 7.62, .14, .6, .36, .16, "#fbf8f2", "#2a2823", "#16150f")
    for xx in (.9, 3.9, 6.5): s.tree(xx, 9.35, .8, int(xx * 3) % 3)
    s.pin(3.25, 3.15, 7.57)
    return s.svg("Illustration of two office towers on a shared base beside a canal, with a location pin above the taller tower")

def india():
    s = Scene(h=420, oy=202, k=18, uid="in"); clip = s.tile()
    plot(s, .5, .5, 9, 6.0)
    road_x(s, 7.0, 8.0, clip)
    s.tree(1.0, 1.0, 1.0, 1); s.tree(1.1, 3.0, .9, 0); s.tree(8.9, 5.6, .9, 2)
    # neighbour (back right)
    s.shadow(6.9, 1.0, 1.9, 1.9, 3.6, clip)
    s.box(6.9, 1.0, 0, 1.9, 1.9, 3.6, *CREAM, edge="#fffdf8")
    s.wins_left(6.9, 2.9, 0, 1.9, 3.6, 3, 8, "#2a2823", mx=.2, mz=.16, gap=.16); s.wins_right(8.8, 1.0, 0, 1.9, 3.6, 3, 8, "#16150f", my=.2, mz=.16, gap=.16)
    # podium + main tower (24 floors; floor 19 lit)
    s.shadow(2.3, 1.9, 4.3, 4.3, 4.2, clip)
    s.box(2.3, 1.9, 0, 4.3, 4.3, .6, *SAND, edge="#fbf4e6")
    s.wins_left(2.3, 6.2, 0, 4.3, .6, 9, 1, "#2a2823", mx=.25, mz=.14, gap=.14); s.wins_right(6.6, 1.9, 0, 4.3, .6, 9, 1, "#16150f", my=.25, mz=.14, gap=.14)
    x, y, w, d, fh, nf = 3.1, 2.7, 2.7, 2.7, .35, 24
    H = fh * nf
    s.box(x, y, .6, w, d, H, *INK, edge="#5b574f")
    random.seed(11)
    for j in range(nf):
        z0 = .6 + j * fh
        if j == 18:
            s.poly([(x, y + d, z0 + .03), (x + w, y + d, z0 + .03), (x + w, y + d, z0 + fh - .03), (x, y + d, z0 + fh - .03)], "#ffb35c", 'class="iso-floor"')
            s.poly([(x + w, y, z0 + .03), (x + w, y + d, z0 + .03), (x + w, y + d, z0 + fh - .03), (x + w, y, z0 + fh - .03)], "#f28a1a", 'class="iso-floor"')
            continue
        for i in range(6):
            cw = (w - .3 - 5 * .09) / 6; x0 = x + .15 + i * (cw + .09)
            lit = random.random() < .11
            s.poly([(x0, y + d, z0 + .07), (x0 + cw, y + d, z0 + .07), (x0 + cw, y + d, z0 + fh - .07), (x0, y + d, z0 + fh - .07)], "#ffcf96" if lit else "#55514a", 'class="iso-lit"' if lit else "")
            y0 = y + .15 + i * (cw + .09); lit = random.random() < .08
            s.poly([(x + w, y0, z0 + .07), (x + w, y0 + cw, z0 + .07), (x + w, y0 + cw, z0 + fh - .07), (x + w, y0, z0 + fh - .07)], "#f28a1a" if lit else "#34312b", 'class="iso-lit"' if lit else "")
    top = .6 + H
    s.sheen(x, y, .6, w, d, H)
    s.box(x, y, top, w, d, .14, "#ffb35c", "#f28a1a", "#c96a05")
    s.box(x + .5, y + .5, top + .14, 1.7, 1.7, .34, "#3d3a33", "#2a2823", "#16150f")
    s.line((x + 1.35, y + 1.35, top + .48), (x + 1.35, y + 1.35, top + 1.1), "#12110e", 1.6, 'stroke-linecap="round"')
    # floor-19 marker: a tick out from the tower's front corner
    a = s.P(x + w, y + d, .6 + 18.5 * fh); 
    s.raw(f'<g class="iso-mark"><line x1="{a[0]}" y1="{a[1]}" x2="{a[0]}" y2="{a[1]}" stroke="#f28a1a" stroke-width="2"/><circle cx="{a[0]}" cy="{a[1]}" r="5.5" fill="#fffaf2" stroke="#f28a1a" stroke-width="2.4"/><circle class="iso-ring" cx="{a[0]}" cy="{a[1]}" r="11" fill="none" stroke="#f28a1a" stroke-width="1.4"/></g>')
    # low block front-left
    s.shadow(.8, 5.0, 1.3, 1.5, 1.9, clip)
    s.box(.8, 5.0, 0, 1.3, 1.5, 1.9, *CREAM, edge="#fffdf8"); s.wins_left(.8, 6.5, 0, 1.3, 1.9, 2, 4, "#2a2823", mx=.18, mz=.16, gap=.16); s.wins_right(2.1, 5.0, 0, 1.5, 1.9, 2, 4, "#16150f", my=.18, mz=.16, gap=.16)
    for xx in (2.9, 4.5, 6.1, 7.7): s.tree(xx, 6.62, .7, int(xx) % 3)
    s.car(1.6, 7.12, "x", "#f28a1a"); s.car(5.6, 7.55, "x", "#12110e"); s.car(8.2, 7.12, "x", "#fbf8f2")
    for xx in (1.0, 3.3, 5.6, 8.6): s.tree(xx, 9.0, .85, int(xx * 2) % 3)
    s.pin(x + 1.35, y + 1.35, top + 1.1, .9)
    return s.svg("Illustration of a tall office tower with its nineteenth floor lit, and a location pin above it")

def us():
    s = Scene(h=420, oy=160, k=20, uid="us"); clip = s.tile(top="#f6efe4")
    road_x(s, 7.6, 8.7, clip)
    x0, y0, w, d = 2.2, 1.6, 5.2, 4.6
    s.poly([(x0, y0, 0), (x0 + w, y0, 0), (x0 + w, y0 + d, 0), (x0, y0 + d, 0)], "#fbf6ec", 'stroke="#c96a05" stroke-width="1.6" stroke-dasharray="6 6" stroke-linejoin="round" class="iso-dash"')
    # ghost building outline
    gx, gy, gw, gd, gh = 3.2, 2.5, 3.2, 2.8, 2.6
    def L(a, b): s.line(a, b, "#8f8b84", 1.3, 'stroke-dasharray="4 5" stroke-linecap="round" opacity=".85"')
    for (a, b) in [((gx, gy + gd, 0), (gx + gw, gy + gd, 0)), ((gx + gw, gy + gd, 0), (gx + gw, gy, 0)), ((gx, gy + gd, 0), (gx, gy + gd, gh)), ((gx + gw, gy + gd, 0), (gx + gw, gy + gd, gh)), ((gx + gw, gy, 0), (gx + gw, gy, gh)),
                   ((gx, gy + gd, gh), (gx + gw, gy + gd, gh)), ((gx + gw, gy + gd, gh), (gx + gw, gy, gh)), ((gx + gw, gy, gh), (gx, gy, gh)), ((gx, gy, gh), (gx, gy + gd, gh))]: L(a, b)
    s.poly([(gx, gy, gh), (gx + gw, gy, gh), (gx + gw, gy + gd, gh), (gx, gy + gd, gh)], "#fbf8f2", 'opacity=".45"')
    # corner stakes with flags
    for (sx, sy) in [(x0, y0), (x0 + w, y0), (x0 + w, y0 + d), (x0, y0 + d)]:
        a, b = s.P(sx, sy, 0), s.P(sx, sy, .95)
        s.raw(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#12110e" stroke-width="1.8" stroke-linecap="round"/><path d="M{b[0]} {b[1]}l11 3.5-11 4.5z" fill="#f28a1a"/>')
    for t in [(.9, 2.4, 1.0, 0), (8.9, 1.2, .95, 1), (.95, 6.6, .9, 2), (8.8, 6.5, .9, 0), (1.4, 9.3, .9, 1), (5.2, 9.3, .95, 2), (8.6, 9.35, .85, 0)]: s.tree(*t)
    s.car(4.0, 7.95, "x", "#12110e")
    s.pin(gx + gw / 2, gy + gd / 2, gh, 1.0, ghost=True)
    return s.svg("Illustration of an empty marked plot with the dashed outline of a future building")

if __name__ == "__main__":
    import pathlib
    out = pathlib.Path(sys.argv[1])
    for name, fn in [("uk", uk), ("nl", nl), ("in", india), ("us", us)]:
        (out / f"iso-{name}.svg").write_text(fn())

def dc():
    """AI data-center stack: four floating layers."""
    s = Scene(w=360, h=400, ox=192, oy=236, k=17, uid="dc")
    n, th, gap = 6, .34, 3.7
    cx, cy = s.P(n / 2, n / 2, -.6)
    s.defs.append('<filter id="dcblur" x="-30%" y="-80%" width="160%" height="260%"><feGaussianBlur stdDeviation="11"/></filter>')
    s.defs.append('<radialGradient id="dcglow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#f28a1a" stop-opacity=".38"/><stop offset="1" stop-color="#f28a1a" stop-opacity="0"/></radialGradient>')
    g = s.P(n / 2, n / 2, 3.4); s.raw(f'<circle cx="{g[0]}" cy="{g[1]}" r="170" fill="url(#dcglow)"/>')
    s.raw(f'<ellipse cx="{cx}" cy="{cy+16}" rx="100" ry="30" fill="#3b2a12" opacity=".34" filter="url(#dcblur)"/>')
    def slab(i, top, left, right):
        z = i * gap
        s.raw(f'<g class="dc-layer" style="--i:{i}">')
        s.box(0, 0, z - th, n, n, th, top, left, right)
        a, b, c = s.P(0, n, z), s.P(n, n, z), s.P(n, 0, z)
        s.raw(f'<polyline points="{s.pts([a,b,c])}" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1"/>')
        return z
    def close(i, z):
        b = s.P(0, n, z - th / 2); b = (b[0] - 17, b[1] - 3.5)
        s.raw(f'<circle cx="{b[0]}" cy="{b[1]}" r="11.5" fill="#12110e" stroke="#f28a1a" stroke-width="1.4"/><text x="{b[0]}" y="{b[1]+4.4}" text-anchor="middle" font-size="12.5" font-weight="600" fill="#fbf8f2" font-family="Geist, system-ui, sans-serif">{i+1}</text></g>')
    def posts(z0, z1):
        for (x, y) in [(0.15, n - .15), (n - .15, n - .15), (n - .15, .15)]:
            s.line((x, y, z0), (x, y, z1 - th), "#c96a05", 1.2, 'stroke-dasharray="3 4" opacity=".75" class="dc-post"')
    # 1 facility: power and cooling
    z = slab(0, "#f6ecdc", "#e6d8c1", "#d3c1a4")
    for (x, y) in [(.7, .8), (2.5, .8), (4.3, .8)]:
        s.box(x, y, z, 1.2, 1.2, .55, "#fffaf1", "#f6ead6", "#e3d2b6"); s.disc(x + .6, y + .6, z + .551, .36, "#2a2823"); s.disc(x + .6, y + .6, z + .551, .13, "#f28a1a", 'class="iso-lit"')
    s.box(.8, 3.4, z, 2.2, 1.5, .8, "#3d3a33", "#2a2823", "#16150f"); s.wins_left(.8, 4.9, z, 2.2, .8, 4, 1, "#f28a1a", mx=.2, mz=.28, gap=.18)
    b = s.P(4.55, 4.2, z + .01); s.raw(f'<path d="M{b[0]} {b[1]-13}l-13 12h10l-5 12 15-14h-10z" fill="#f28a1a" stroke="#c96a05" stroke-width=".8" stroke-linejoin="round"/>')
    close(0, z); posts(z, z + gap)
    # 2 network fabric
    z = slab(1, "#2f2c27", "#211f1b", "#12110e")
    for t in (1, 2, 3, 4, 5):
        s.line((t, .5, z + .01), (t, n - .5, z + .01), "#f28a1a", 1.3, 'opacity=".8" class="dc-flow"'); s.line((.5, t, z + .01), (n - .5, t, z + .01), "#f28a1a", 1.3, 'opacity=".8" class="dc-flow"')
    for i in (1, 2, 3, 4, 5):
        for j in (1, 2, 3, 4, 5):
            p = s.P(i, j, z + .01); big = (i + j) % 3 == 0
            s.raw(f'<ellipse cx="{p[0]}" cy="{p[1]}" rx="{4.2 if big else 2.6}" ry="{2.4 if big else 1.5}" fill="{"#fffaf2" if big else "#ffb35c"}"/>')
    close(1, z); posts(z, z + gap)
    # 3 compute: rack rows
    z = slab(2, "#efe0c8", "#e2cfb1", "#cdb792")
    for y in (.7, 2.6, 4.5):
        for x in (.7, 1.9, 3.1, 4.3):
            s.box(x, y, z, 1.05, 1.0, 1.0, "#4a463f", "#2a2823", "#16150f", edge="#6a665e")
            s.wins_left(x, y + 1.0, z, 1.05, 1.0, 2, 4, "#55514a", mx=.14, mz=.12, gap=.1, lit={(0, 1), (1, 3)} if (x + y) % 2 > 1 else {(1, 0), (0, 2)}, litfill="#f28a1a", cls='class="iso-lit"')
    # shadows were projected at ground level: lift them to this slab
    close(2, z); posts(z, z + gap)
    # 4 operations
    z = slab(3, "#fffaf1", "#f6ead6", "#e3d2b6")
    s.poly([(.6, .6, z + .01), (n - .6, .6, z + .01), (n - .6, n - .6, z + .01), (.6, n - .6, z + .01)], "#12110e")
    for i, hh in enumerate((.5, .9, .65, 1.25, 1.0)):
        s.box(1.1 + i * .82, 3.7, z + .01, .5, .5, hh, "#ffb35c", "#f28a1a", "#c96a05")
    pts = [s.P(1.2 + i * .9, 1.6 + (.5 if i % 2 else 0) - i * .08, z + .02) for i in range(5)]
    s.raw(f'<polyline points="{s.pts(pts)}" fill="none" stroke="#fbf8f2" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')
    for p in pts: s.raw(f'<ellipse cx="{p[0]}" cy="{p[1]}" rx="3.2" ry="1.9" fill="#f28a1a"/>')
    close(3, z)
    return s.svg("Four stacked layers of an AI data center: facility, network, compute and operations", cls="iso iso--dc")

if __name__ == "__main__":
    (out / "iso-dc.svg").write_text(dc())
