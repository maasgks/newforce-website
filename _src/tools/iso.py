"""Isometric SVG scene generator for the Newforce site illustrations."""
import math, random
C, S = math.cos(math.radians(30)), 0.5

class Scene:
    def __init__(self, w=480, h=380, ox=240, oy=120, k=19, uid="s"):
        self.w, self.h, self.ox, self.oy, self.k, self.uid = w, h, ox, oy, k, uid
        self.out, self.defs = [], []
    def P(self, x, y, z=0):
        return (round(self.ox + (x - y) * C * self.k, 1), round(self.oy + (x + y) * S * self.k - z * self.k, 1))
    def pts(self, ps): return " ".join(f"{a},{b}" for a, b in ps)
    def poly(self, ps3, fill, extra=""):
        self.out.append(f'<polygon points="{self.pts([self.P(*p) for p in ps3])}" fill="{fill}" {extra}/>')
    def line(self, a, b, stroke, sw=1, extra=""):
        (x1, y1), (x2, y2) = self.P(*a), self.P(*b)
        self.out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')
    def raw(self, s): self.out.append(s)
    # ---- primitives
    def box(self, x, y, z, w, d, h, top, left, right, edge=None):
        self.poly([(x, y + d, z), (x + w, y + d, z), (x + w, y + d, z + h), (x, y + d, z + h)], left)
        self.poly([(x + w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x + w, y, z + h)], right)
        self.poly([(x, y, z + h), (x + w, y, z + h), (x + w, y + d, z + h), (x, y + d, z + h)], top)
        if edge:
            a, b, c = self.P(x, y + d, z + h), self.P(x + w, y + d, z + h), self.P(x + w, y, z + h)
            self.out.append(f'<polyline points="{self.pts([a, b, c])}" fill="none" stroke="{edge}" stroke-width="1" stroke-linejoin="round" opacity=".9"/>')
            self.line((x + w, y + d, z), (x + w, y + d, z + h), edge, 1, 'opacity=".55"')
    def shadow(self, x, y, w, d, h, clip=None, op=.13):
        sx, sy = h * .55, -h * .18
        pts = [(x, y), (x + w, y), (x + w, y + d), (x, y + d)]
        pts += [(a + sx, b + sy) for a, b in pts]
        hull = convex([self.P(a, b, 0) for a, b in pts])
        c = f'clip-path="url(#{clip})"' if clip else ""
        self.out.append(f'<polygon points="{self.pts(hull)}" fill="#12110e" opacity="{op}" {c}/>')
    def wins_left(self, x, yplane, z, w, h, cols, rows, fill, mx=.18, mz=.16, gap=.12, lit=None, litfill="#f28a1a", cls=""):
        cw, rh = (w - 2 * mx - (cols - 1) * gap) / cols, (h - 2 * mz - (rows - 1) * gap) / rows
        for i in range(cols):
            for j in range(rows):
                x0, z0 = x + mx + i * (cw + gap), z + mz + j * (rh + gap)
                f = litfill if lit and (i, j) in lit else fill
                self.poly([(x0, yplane, z0), (x0 + cw, yplane, z0), (x0 + cw, yplane, z0 + rh), (x0, yplane, z0 + rh)], f, cls if (lit and (i, j) in lit) else "")
    def wins_right(self, xplane, y, z, d, h, cols, rows, fill, my=.18, mz=.16, gap=.12, lit=None, litfill="#f28a1a", cls=""):
        cw, rh = (d - 2 * my - (cols - 1) * gap) / cols, (h - 2 * mz - (rows - 1) * gap) / rows
        for i in range(cols):
            for j in range(rows):
                y0, z0 = y + my + i * (cw + gap), z + mz + j * (rh + gap)
                f = litfill if lit and (i, j) in lit else fill
                self.poly([(xplane, y0, z0), (xplane, y0 + cw, z0), (xplane, y0 + cw, z0 + rh), (xplane, y0, z0 + rh)], f, cls if (lit and (i, j) in lit) else "")
    def sheen(self, x, y, z, w, d, h):
        """Soft top-down light on the two visible walls (reads as glass)."""
        gid = f"{self.uid}sh"
        if not any(gid + '"' in dd for dd in self.defs):
            self.defs.append(f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".2"/><stop offset=".6" stop-color="#fff" stop-opacity="0"/></linearGradient>')
            self.defs.append(f'<linearGradient id="{gid}2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".22"/></linearGradient>')
        self.poly([(x, y + d, z), (x + w, y + d, z), (x + w, y + d, z + h), (x, y + d, z + h)], f"url(#{gid})", 'pointer-events="none"')
        self.poly([(x + w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x + w, y, z + h)], f"url(#{gid}2)", 'pointer-events="none"')
    def disc(self, x, y, z, r, fill, extra=""):
        cx, cy = self.P(x, y, z)
        self.out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{round(r*self.k*1.2247,1)}" ry="{round(r*self.k*.7071,1)}" fill="{fill}" {extra}/>')
    def tree(self, x, y, s=1.0, tone=0):
        cols = [("#aab892", "#8a9c74"), ("#b9c4a2", "#96a680"), ("#9fb089", "#7f9169")][tone % 3]
        gid = f"{self.uid}t{tone % 3}"
        if not any(gid in d for d in self.defs):
            self.defs.append(f'<radialGradient id="{gid}" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="{cols[0]}"/><stop offset="1" stop-color="{cols[1]}"/></radialGradient>')
        self.disc(x + .12, y - .04, 0, .34 * s, "#12110e", 'opacity=".12"')
        bx, by = self.P(x, y, 0); tx, ty = self.P(x, y, .62 * s)
        self.out.append(f'<line x1="{bx}" y1="{by}" x2="{tx}" y2="{ty}" stroke="#6b5a45" stroke-width="{round(2.2*s,1)}" stroke-linecap="round"/>')
        r = 8.2 * s * self.k / 19
        self.out.append(f'<circle cx="{tx}" cy="{round(ty-r*.55,1)}" r="{round(r,1)}" fill="url(#{gid})"/>')
        self.out.append(f'<circle cx="{round(tx-r*.1,1)}" cy="{round(ty-r*1.45,1)}" r="{round(r*.68,1)}" fill="url(#{gid})"/>')
    def car(self, x, y, along="x", body="#f28a1a", z=0.0):
        if along == "x": w, d = .78, .4
        else: w, d = .4, .78
        self.disc(x + w / 2 + .08, y + d / 2, z, .36, "#12110e", 'opacity=".14"')
        self.box(x, y, z + .05, w, d, .17, shade(body, 1.12), body, shade(body, .8))
        if along == "x": self.box(x + .18, y + .05, z + .22, .4, .3, .14, "#fbf8f2", "#2a2823", "#1d1c18")
        else: self.box(x + .05, y + .18, z + .22, .3, .4, .14, "#fbf8f2", "#2a2823", "#1d1c18")
    def pin(self, x, y, z, scale=1.0, ghost=False):
        cx, cy = self.P(x, y, z)
        rx, ry = round(1.0 * self.k * 1.2247, 1), round(1.0 * self.k * .7071, 1)
        if ghost:
            self.out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="#8f8b84" stroke-width="1.4" stroke-dasharray="4 5"/>')
            self.out.append(f'<g transform="translate({cx} {cy-22}) scale({scale})"><g class="iso-pin"><path d="M0 0C-9-13-18-21-18-33a18 18 0 0 1 36 0C18-21 9-13 0 0Z" fill="rgba(251,248,242,.7)" stroke="#8f8b84" stroke-width="1.8" stroke-dasharray="4 4" stroke-linejoin="round"/><circle cx="0" cy="-33" r="6" fill="none" stroke="#8f8b84" stroke-width="1.8" stroke-dasharray="3 3"/></g></g>')
            return
        gid = f"{self.uid}pin"
        self.defs.append(f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffb35c"/><stop offset=".55" stop-color="#f28a1a"/><stop offset="1" stop-color="#c96a05"/></linearGradient>')
        self.out.append(f'<ellipse class="iso-ring" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="#f28a1a" stroke-width="1.6"/>')
        self.out.append(f'<ellipse class="iso-ring iso-ring--2" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="#f28a1a" stroke-width="1.6"/>')
        self.out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="7" ry="3.6" fill="#12110e" opacity=".28"/>')
        self.out.append(f'<g transform="translate({cx} {cy-9}) scale({scale})"><g class="iso-pin"><path d="M0 0C-9-13-18-21-18-33a18 18 0 0 1 36 0C18-21 9-13 0 0Z" fill="url(#{gid})"/><path d="M-12.5-41.5a16 16 0 0 1 17-7" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="2.2" stroke-linecap="round"/><circle cx="0" cy="-33" r="6.6" fill="#fffaf2"/></g></g>')
    def tile(self, n=10, top="#f4ecdf", clip="tile"):
        k = self.k
        cx, cy = self.P(n / 2, n / 2, -.95)
        self.defs.append(f'<filter id="{self.uid}blur" x="-30%" y="-80%" width="160%" height="260%"><feGaussianBlur stdDeviation="12"/></filter>')
        self.defs.append(f'<radialGradient id="{self.uid}glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#f28a1a" stop-opacity=".34"/><stop offset="1" stop-color="#f28a1a" stop-opacity="0"/></radialGradient>')
        gx, gy = self.P(n / 2, n / 2, 3.2)
        self.out.append(f'<circle cx="{gx}" cy="{gy}" r="{round(n*k*.86)}" fill="url(#{self.uid}glow)"/>')
        self.out.append(f'<ellipse cx="{cx}" cy="{cy+14}" rx="{round(n*k*.78)}" ry="{round(n*k*.26)}" fill="#3b2a12" opacity=".30" filter="url(#{self.uid}blur)"/>')
        self.box(.12, .12, -.78, n - .24, n - .24, .22, "#12110e", "#2a2823", "#12110e")
        self.box(0, 0, -.56, n, n, .56, top, "#e6d8c1", "#d3c1a4")
        self.line((0, n, -.28), (n, n, -.28), "#fbf8f2", 1, 'opacity=".55"')
        self.line((n, n, -.28), (n, 0, -.28), "#fbf8f2", 1, 'opacity=".3"')
        self.defs.append(f'<clipPath id="{self.uid}{clip}"><polygon points="{self.pts([self.P(0,0),self.P(n,0),self.P(n,n),self.P(0,n)])}"/></clipPath>')
        return f"{self.uid}{clip}"
    def svg(self, label, cls="iso"):
        return (f'<svg class="{cls}" viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{label}" xmlns="http://www.w3.org/2000/svg">'
                f'<defs>{"".join(self.defs)}</defs>{"".join(self.out)}</svg>')

def shade(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v * f))) for v in (r, g, b))

def convex(pts):
    pts = sorted(set(pts))
    def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]
