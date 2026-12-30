#!/usr/bin/env python3
"""Builds the About-page landmark scenes as layered 3D dioramas.

Time of day: each scene carries its city's time zone (data-zone). site.js sets data-phase to
dawn / day / dusk / night from that city's local hour, and site.css restyles the scene: sky colour,
low sun or moon, stars, lit windows and lamps, and a colour tint over the land and water.

Reads the flat line-art scenes in story-src/*.svg and writes _src/partials/pv-story-*.html.
Each scene is cut into four depth planes (sky, far, main, front). site.css puts the planes at
different depths inside a perspective box, so they shift against each other as the scene tilts.
Added here: sun rays, haze between planes, rim light and cast shadows, water reflections,
water depth and sparkles.   Run:  python _src/tools/story3d.py   then  python _src/build.py --preview
"""
import pathlib, random, re, copy
import xml.etree.ElementTree as ET
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "partials"
VB = 'viewBox="0 0 400 300" preserveAspectRatio="xMidYMid slice"'

SCENES = {
    # planes are lists of (first, last) child indexes, inclusive; water = y of the waterline or None
    "uk": dict(label="Illustration of the Elizabeth Tower and the Palace of Westminster on the Thames, with a red bus and a river boat",
               sky=[(1, 6), (167, 167)], far=[(7, 9)], main=[(10, 160)], front=[(161, 166)], water=262, ground="#e6d6c0", ground_y=238, zone="Europe/London", city="London", moon=(96, 58), win="#dfe6ea", shadow_on=[162, 166]),
    "nl": dict(label="Illustration of Amsterdam canal houses with bicycles on the quay and a canal boat",
               sky=[(1, 5), (263, 263)], far=[(6, 6)], main=[(7, 251)], front=[(252, 252), (260, 262)], water=244, ground="#d9c7ae", shadow_on=[262], zone="Europe/Amsterdam", city="Amsterdam", moon=(330, 50), win="#dfe6ea"),
    "in": dict(label="Illustration of the Charminar in Hyderabad with a market stall, people and an auto-rickshaw",
               sky=[(1, 5), (271, 271)], far=[(6, 8)], main=[(9, 9), (11, 262)], front=[(10, 10), (263, 270)], water=None, ground="#d9c7ae", shadow_on=[270], zone="Asia/Kolkata", city="Hyderabad", moon=(326, 60), win="#e9cfa9", night_off=[264, 265, 266, 267, 268, 269]),
    "us": dict(label="Illustration of the Golden Gate Bridge with sailing boats on the bay",
               sky=[(1, 5), (113, 113)], far=[(6, 13)], main=[(14, 108)], front=[(109, 112)], water=236, ground=None, shadow_on=[109, 110], water_in_far=True, zone="America/Los_Angeles", city="San Francisco", moon=(208, 58), win="#f1e2d0", sun_drop=0, night_off=[64, (63, 1)]),
}

def ser(e):
    s = ET.tostring(e, encoding="unicode", short_empty_elements=True)
    return re.sub(r'\s+xmlns(:\w+)?="[^"]*"', "", re.sub(r"<(/?)ns\d+:", r"<\1", s)).strip()

def build(n, cfg):
    root = ET.parse(HERE / "story-src" / f"{n}.svg").getroot()
    ch = list(root)
    pick = lambda spans: [ch[i] for a, b in spans for i in range(a, b + 1)]
    for i in cfg["shadow_on"]: ch[i].set("filter", f"url(#s3-cast-{n})")
    for i in cfg.get("night_off", []):      # people and some traffic are hidden at night (a quieter street)
        e = list(ch[i[0]])[i[1]] if isinstance(i, tuple) else ch[i]
        e.set("class", ((e.get("class") or "") + " s3-night-off").strip())
    sun = next(e for e in ch if e.get("class") == "sun"); sx, sy = float(sun.get("cx")), float(sun.get("cy"))
    rnd = random.Random(7 + len(n) + ord(n[0]))
    mx, my = cfg["moon"]
    extra_defs = [ser(e) for e in ch if e.tag.split("}")[-1] == "defs" for e in [e]]
    defs = "".join(re.sub(r"^<defs>|</defs>$", "", d) for d in extra_defs) + f'''
<radialGradient id="s3-ray-{n}" cx="{sx}" cy="{sy}" r="120" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffb35c" stop-opacity=".55"/><stop offset="1" stop-color="#ffb35c" stop-opacity="0"/></radialGradient>
<radialGradient id="s3-bloom-{n}" cx="{sx}" cy="{sy}" r="150" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff3df" stop-opacity=".75"/><stop offset=".35" stop-color="#ffc98a" stop-opacity=".3"/><stop offset="1" stop-color="#ffc98a" stop-opacity="0"/></radialGradient>
<linearGradient id="s3-haze-{n}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6e6d2" stop-opacity="0"/><stop offset=".62" stop-color="#f6e6d2" stop-opacity=".28"/><stop offset="1" stop-color="#f7ead8" stop-opacity=".62"/></linearGradient>
<linearGradient id="s3-deep-{n}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5f7f8a" stop-opacity="0"/><stop offset="1" stop-color="#48646e" stop-opacity=".3"/></linearGradient>
<linearGradient id="s3-fade-{n}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".5"/><stop offset=".8" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="s3-vig-{n}" x1="0" y1="0" x2="0" y2="1"><stop offset=".55" stop-color="#3b2408" stop-opacity="0"/><stop offset="1" stop-color="#3b2408" stop-opacity=".16"/></linearGradient>
<filter id="s3-lit-{n}" x="-6%" y="-8%" width="114%" height="122%" color-interpolation-filters="sRGB">
 <feGaussianBlur in="SourceAlpha" stdDeviation="2.2" result="b"/>
 <feDiffuseLighting in="b" surfaceScale="2.4" diffuseConstant="1" lighting-color="#fff" result="d"><feDistantLight azimuth="{215 if sx < 200 else 325}" elevation="48"/></feDiffuseLighting>
 <feComponentTransfer in="d" result="d2"><feFuncR type="linear" slope="1.35"/><feFuncG type="linear" slope="1.35"/><feFuncB type="linear" slope="1.35"/></feComponentTransfer>
 <feComposite in="d2" in2="SourceAlpha" operator="in" result="dl"/>
 <feBlend in="SourceGraphic" in2="dl" mode="multiply" result="shade"/>
 <feDropShadow in="SourceAlpha" dx="{5 if sx < 200 else -5}" dy="3.5" stdDeviation="4" flood-color="#5a3608" flood-opacity=".34" result="sh"/>
 <feMerge><feMergeNode in="sh"/><feMergeNode in="shade"/></feMerge>
</filter>
<linearGradient id="s3-dawn-{n}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cfd6ea"/><stop offset=".55" stop-color="#f6cfc0"/><stop offset="1" stop-color="#fbe3c4"/></linearGradient>
<linearGradient id="s3-dusk-{n}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5b4a86"/><stop offset=".45" stop-color="#d9788a"/><stop offset=".8" stop-color="#f6a35a"/><stop offset="1" stop-color="#fbc98a"/></linearGradient>
<linearGradient id="s3-night-{n}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d1630"/><stop offset=".6" stop-color="#1c2c56"/><stop offset="1" stop-color="#33457a"/></linearGradient>
<radialGradient id="s3-mglow-{n}" cx="{mx}" cy="{my}" r="70" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#dfe9ff" stop-opacity=".55"/><stop offset="1" stop-color="#dfe9ff" stop-opacity="0"/></radialGradient>
<mask id="s3-mmask-{n}" maskUnits="userSpaceOnUse" x="{mx - 20}" y="{my - 20}" width="40" height="40"><rect x="{mx - 20}" y="{my - 20}" width="40" height="40" fill="#fff"/><circle cx="{mx + 7}" cy="{my - 4}" r="12.5" fill="#000"/></mask>
<linearGradient id="s3-mpath-{n}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<filter id="s3-tint-dawn-{n}" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB"><feColorMatrix values=".97 0 0 0 .01  0 .9 0 0 0  0 0 .94 0 .03  0 0 0 1 0"/></filter>
<filter id="s3-tint-dusk-{n}" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB"><feColorMatrix values=".92 0 0 0 .03  0 .7 0 0 0  0 0 .68 0 .04  0 0 0 1 0"/></filter>
<filter id="s3-tint-night-{n}" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB"><feColorMatrix values=".3 0 0 0 .03  0 .37 0 0 .05  0 0 .6 0 .12  0 0 0 1 0"/></filter>
<filter id="s3-far-{n}" x="-6%" y="-8%" width="114%" height="122%"><feDropShadow dx="{4 if sx < 200 else -4}" dy="3" stdDeviation="3.5" flood-color="#6b4a1c" flood-opacity=".22"/></filter>
<filter id="s3-cast-{n}" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="{2.5 if sx < 200 else -2.5}" dy="2.5" stdDeviation="1.8" flood-color="#2a1c08" flood-opacity=".38"/></filter>
<filter id="s3-rip-{n}" x="0" y="-5%" width="100%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.014 0.11" numOctaves="2" seed="{rnd.randint(1, 40)}" result="t"/><feDisplacementMap in="SourceGraphic" in2="t" scale="7" xChannelSelector="R" yChannelSelector="G"/></filter>'''
    wy = cfg["water"]
    if wy:
        defs += f'\n<clipPath id="s3-wclip-{n}"><rect x="-30" y="{wy}" width="460" height="{330 - wy}"/></clipPath><mask id="s3-wmask-{n}"><rect x="-30" y="{wy}" width="460" height="{300 - wy}" fill="url(#s3-fade-{n})"/></mask>'
    # --- sky: rays and bloom behind the sun, a few extra high clouds
    rays = "".join(f'<path d="M{sx} {sy} L{sx + 150 * __import__("math").cos(a - .045):.1f} {sy + 150 * __import__("math").sin(a - .045):.1f} L{sx + 150 * __import__("math").cos(a + .045):.1f} {sy + 150 * __import__("math").sin(a + .045):.1f}Z"/>'
                   for a in [i * 6.2832 / 14 for i in range(14)])
    sky_el = pick(cfg["sky"])
    k = next(i for i, e in enumerate(sky_el) if e.get("class") == "sun")
    cloud = 'M0 14 Q0 4 10 5 Q14 -4 25 0 Q33 -6 41 2 Q52 1 52 10 Q58 12 56 18 H2 Q-2 18 0 14Z'
    wisps = "".join(f'<g class="drift" style="animation-duration:{d}s"><path transform="translate({x} {y}) scale({s})" d="{cloud}" fill="#fffaf2" opacity="{o}"/></g>'
                    for x, y, s, o, d in [(rnd.randint(30, 140), rnd.randint(18, 40), .42, .7, 70), (rnd.randint(170, 330), rnd.randint(10, 30), .34, .6, 84), (rnd.randint(120, 260), rnd.randint(60, 84), .3, .5, 96)])
    for e in sky_el:
        if e.tag.split("}")[-1] == "rect" and "sky" in (e.get("fill") or ""): e.set("x", "-40"); e.set("y", "-40"); e.set("width", "480"); e.set("height", "380")
    phases = "".join(f'<rect class="s3-sky s3-sky-{ph}" x="-40" y="-40" width="480" height="380" fill="url(#s3-{ph}-{n})"/>' for ph in ("dawn", "dusk", "night"))
    stars = "".join(f'<circle class="s3-star" cx="{rnd.randint(4, 396)}" cy="{rnd.randint(4, 150)}" r="{rnd.choice([.7, .8, 1, 1.2, 1.5])}" style="animation-delay:-{rnd.uniform(0, 6):.1f}s"/>' for _ in range(34))
    moon = (f'<g class="s3-moon"><circle cx="{mx}" cy="{my}" r="70" fill="url(#s3-mglow-{n})"/><circle cx="{mx}" cy="{my}" r="15" fill="#fdf6e0" mask="url(#s3-mmask-{n})"/>'
            f'<circle cx="{mx - 6}" cy="{my + 4}" r="1.6" fill="#e6dcc0"/><circle cx="{mx - 9}" cy="{my - 3}" r="1" fill="#e6dcc0"/></g>')
    sky = ("".join(ser(e) for e in sky_el[:k - 1]) + phases + f'<g class="s3-stars">{stars}</g>' + moon
           + f'<g class="s3-sun" style="--drop:{cfg.get("sun_drop", 46)}px"><circle cx="{sx}" cy="{sy}" r="150" fill="url(#s3-bloom-{n})"/><g class="s3-rays" style="transform-origin:{sx}px {sy}px" fill="url(#s3-ray-{n})">{rays}</g>'
           + "".join(ser(e) for e in sky_el[k - 1:k + 1]) + "</g>" + wisps + "".join(ser(e) for e in sky_el[k + 1:]))
    # --- far plane: its own soft shadow, then haze so it sits back
    far_el = pick(cfg["far"])
    if cfg.get("water_in_far"):
        land = [e for e in far_el if "water" not in (e.get("class") or "") and "fog" not in (e.get("class") or "")]
        rest = [e for e in far_el if e not in land]
        far = (f'<g filter="url(#s3-far-{n})">' + "".join(ser(e) for e in land) + "</g>" + f'<rect class="s3-haze" x="-30" y="-30" width="460" height="{wy + 4}" fill="url(#s3-haze-{n})"/>'
               + f'<rect class="water" x="-40" y="212" width="480" height="130"/>' + "".join(ser(e) for e in rest) + f'<rect x="-30" y="{wy - 24}" width="460" height="{324 - wy}" fill="url(#s3-deep-{n})"/>')
    else:
        far = f'<g filter="url(#s3-far-{n})">' + "".join(ser(e) for e in far_el) + "</g>" + f'<rect class="s3-haze" x="-30" y="-30" width="460" height="360" fill="url(#s3-haze-{n})"/>'
    # --- lights: windows and lamps that glow at dusk and at night (drawn over the tinted main plane)
    lights = ""
    for e in pick(cfg["main"]):
        tag = e.tag.split("}")[-1]
        if e.get("fill") == cfg["win"] and tag in ("path", "rect"):
            if rnd.random() < .62:
                c = copy.copy(e); c.attrib = {k_: v for k_, v in e.attrib.items() if k_ in ("d", "x", "y", "width", "height", "rx", "transform")}
                c.set("class", "s3-light " + ("l-a" if rnd.random() < .45 else "l-b")); c.set("fill", rnd.choice(["#ffd27a", "#ffe2a0", "#ffc864"]))
                lights += ser(c)
        elif tag == "circle" and ("acc-fill" in (e.get("class") or "") or (e.get("class") or "") == "lamp"):
            if (e.get("class") or "") == "lamp": e = copy.copy(e); e.set("r", "2.6")
            cx, cy, r = e.get("cx"), e.get("cy"), float(e.get("r") or 2)
            lights += f'<circle class="s3-light l-a" cx="{cx}" cy="{cy}" r="{r * 3.4:.1f}" fill="#ffd27a" opacity=".32"/><circle class="s3-light l-a" cx="{cx}" cy="{cy}" r="{r:.1f}" fill="#fff0c2"/>'
    # --- main plane: rim light + cast shadow; ground continues under the front plane so no gap opens when the scene tilts
    under = f'<rect x="-40" y="{cfg.get("ground_y", (wy or 262) - 1)}" width="480" height="{(wy or 262) + 26 - cfg.get("ground_y", (wy or 262) - 1)}" fill="{cfg["ground"]}"/>' if cfg["ground"] else ""
    refl_us = (f'<g clip-path="url(#s3-wclip-{n})"><g class="s3-refl" mask="url(#s3-wmask-{n})" filter="url(#s3-rip-{n})" opacity=".5"><use href="#s3-main-{n}" transform="translate(0 {2 * wy}) scale(1 -1)"/></g></g>' if cfg.get("water_in_far") else "")
    main = refl_us + under + f'<g filter="url(#s3-lit-{n})"><g id="s3-main-{n}">' + "".join(ser(e) for e in pick(cfg["main"])) + "</g></g>"
    if n == "in":
        main = '<ellipse cx="200" cy="251" rx="150" ry="5" fill="#3b2408" opacity=".22" style="filter:blur(3px)"/>' + main
    # --- front plane: water with depth, the reflection of the main plane, sparkles, then boats and vehicles
    fr = pick(cfg["front"]); front = ""
    for e in fr:
        if "water" in (e.get("class") or ""): front += f'<rect class="water" x="-40" y="{wy}" width="480" height="{340 - wy}"/>'
        if n == "in" and e is fr[0]: front += '<rect x="-40" y="262" width="480" height="80" fill="#d9c7ae"/>'
        front += ser(e)
        if wy and not cfg.get("water_in_far") and "water" in (e.get("class") or ""):
            front += (f'<rect x="-30" y="{wy}" width="460" height="{330 - wy}" fill="url(#s3-deep-{n})"/>'
                      f'<g clip-path="url(#s3-wclip-{n})"><g class="s3-refl" mask="url(#s3-wmask-{n})" filter="url(#s3-rip-{n})" opacity=".55"><use href="#s3-main-{n}" transform="translate(0 {2 * wy}) scale(1 -1)"/></g></g>')
    if wy:
        front += f'<rect class="s3-mpath" x="{mx - 7}" y="{wy + 4}" width="14" height="{292 - wy}" rx="7" fill="url(#s3-mpath-{n})"/>'
        y0 = wy + (16 if cfg.get("water_in_far") else 6)
        front += "".join(f'<path class="s3-spark" style="animation-delay:-{rnd.uniform(0, 5):.1f}s" d="M{rnd.randint(8, 380)} {rnd.randint(y0, 294)}h{rnd.randint(5, 11)}"/>' for _ in range(13))
    front += f'<rect x="-30" y="-30" width="460" height="360" fill="url(#s3-vig-{n})" pointer-events="none"/>'
    tint = lambda body: f'<g class="s3-tint">{body}</g>'
    far, main, front = tint(far), tint(main), tint(front)
    sv = lambda cls, body, first=False: (f'<svg class="sl {cls}" {VB} ' + (f'role="img" aria-label="{cfg["label"]}"' if first else 'aria-hidden="true"') + ">" + (f"<defs>{defs}</defs>" if first else "") + body + "</svg>")
    css = "".join(f'.s3d--{n}[data-phase="{ph}"] .s3-tint{{filter:url(#s3-tint-{ph}-{n})}}' for ph in ("dawn", "dusk", "night"))
    chip = f'<span class="s3d-time" aria-hidden="true"><b>{cfg["city"]}</b><span data-tz="{cfg["zone"]}" data-tz-plain>--:--</span><i></i></span>'
    html = (f'<!-- Generated by _src/tools/story3d.py from _src/tools/story-src/{n}.svg. Edit the source or the script, not this file. -->\n'
            f'<style>{css}</style><div class="s3d s3d--{n}" data-s3d data-zone="{cfg["zone"]}" data-phase="day">{sv("sl-sky", sky, True)}{sv("sl-far", far)}{sv("sl-main", main)}{sv("sl-lights", lights)}{sv("sl-front", front)}<span class="s3d-gloss" aria-hidden="true"></span>{chip}</div>\n')
    (OUT / f"pv-story-{n}.html").write_text(html, encoding="utf-8")
    print(n, len(html) // 1024, "KB")

if __name__ == "__main__":
    for n, cfg in SCENES.items(): build(n, cfg)
