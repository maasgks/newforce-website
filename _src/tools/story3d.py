#!/usr/bin/env python3
"""Builds the About-page landmark scenes as layered 3D dioramas.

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
               sky=[(1, 6), (167, 167)], far=[(7, 9)], main=[(10, 160)], front=[(161, 166)], water=262, ground="#e6d6c0", ground_y=238, shadow_on=[162, 166]),
    "nl": dict(label="Illustration of Amsterdam canal houses with bicycles on the quay and a canal boat",
               sky=[(1, 5), (263, 263)], far=[(6, 6)], main=[(7, 251)], front=[(252, 252), (260, 262)], water=244, ground="#d9c7ae", shadow_on=[262]),
    "in": dict(label="Illustration of the Charminar in Hyderabad with a market stall, people and an auto-rickshaw",
               sky=[(1, 5), (271, 271)], far=[(6, 8)], main=[(9, 9), (11, 262)], front=[(10, 10), (263, 270)], water=None, ground="#d9c7ae", shadow_on=[270]),
    "us": dict(label="Illustration of the Golden Gate Bridge with sailing boats on the bay",
               sky=[(1, 5), (113, 113)], far=[(6, 13)], main=[(14, 108)], front=[(109, 112)], water=236, ground=None, shadow_on=[109, 110], water_in_far=True),
}

def ser(e):
    s = ET.tostring(e, encoding="unicode", short_empty_elements=True)
    return re.sub(r'\s+xmlns(:\w+)?="[^"]*"', "", re.sub(r"<(/?)ns\d+:", r"<\1", s)).strip()

def build(n, cfg):
    root = ET.parse(HERE / "story-src" / f"{n}.svg").getroot()
    ch = list(root)
    pick = lambda spans: [ch[i] for a, b in spans for i in range(a, b + 1)]
    for i in cfg["shadow_on"]: ch[i].set("filter", f"url(#s3-cast-{n})")
    sun = next(e for e in ch if e.get("class") == "sun"); sx, sy = float(sun.get("cx")), float(sun.get("cy"))
    rnd = random.Random(7 + len(n) + ord(n[0]))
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
    sky = ("".join(ser(e) for e in sky_el[:k - 1])
           + f'<circle cx="{sx}" cy="{sy}" r="150" fill="url(#s3-bloom-{n})"/><g class="s3-rays" style="transform-origin:{sx}px {sy}px" fill="url(#s3-ray-{n})">{rays}</g>'
           + "".join(ser(e) for e in sky_el[k - 1:k + 1]) + wisps + "".join(ser(e) for e in sky_el[k + 1:]))
    # --- far plane: its own soft shadow, then haze so it sits back
    far_el = pick(cfg["far"])
    if cfg.get("water_in_far"):
        land = [e for e in far_el if "water" not in (e.get("class") or "") and "fog" not in (e.get("class") or "")]
        rest = [e for e in far_el if e not in land]
        far = (f'<g filter="url(#s3-far-{n})">' + "".join(ser(e) for e in land) + "</g>" + f'<rect x="-30" y="-30" width="460" height="{wy + 4}" fill="url(#s3-haze-{n})"/>'
               + f'<rect class="water" x="-40" y="212" width="480" height="130"/>' + "".join(ser(e) for e in rest) + f'<rect x="-30" y="{wy - 24}" width="460" height="{324 - wy}" fill="url(#s3-deep-{n})"/>')
    else:
        far = f'<g filter="url(#s3-far-{n})">' + "".join(ser(e) for e in far_el) + "</g>" + f'<rect x="-30" y="-30" width="460" height="360" fill="url(#s3-haze-{n})"/>'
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
        y0 = wy + (16 if cfg.get("water_in_far") else 6)
        front += "".join(f'<path class="s3-spark" style="animation-delay:-{rnd.uniform(0, 5):.1f}s" d="M{rnd.randint(8, 380)} {rnd.randint(y0, 294)}h{rnd.randint(5, 11)}"/>' for _ in range(13))
    front += f'<rect x="-30" y="-30" width="460" height="360" fill="url(#s3-vig-{n})" pointer-events="none"/>'
    sv = lambda cls, body, first=False: (f'<svg class="sl {cls}" {VB} ' + (f'role="img" aria-label="{cfg["label"]}"' if first else 'aria-hidden="true"') + ">" + (f"<defs>{defs}</defs>" if first else "") + body + "</svg>")
    html = (f'<!-- Generated by _src/tools/story3d.py from _src/tools/story-src/{n}.svg. Edit the source or the script, not this file. -->\n'
            f'<div class="s3d" data-s3d>{sv("sl-sky", sky, True)}{sv("sl-far", far)}{sv("sl-main", main)}{sv("sl-front", front)}<span class="s3d-gloss" aria-hidden="true"></span></div>\n')
    (OUT / f"pv-story-{n}.html").write_text(html, encoding="utf-8")
    print(n, len(html) // 1024, "KB")

if __name__ == "__main__":
    for n, cfg in SCENES.items(): build(n, cfg)
