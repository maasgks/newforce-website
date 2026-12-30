#!/usr/bin/env python3
"""
Newforce static site builder.

Edit the files in _src/ and run:   python _src/build.py
It writes the finished .html pages into the site root (next to /assets).

- _src/partials/head.html, header.html, footer.html  are shared by every page.
- _src/pages/*.html  hold each page's <main> content. The first line of each
  page is a meta comment, for example:
    <!--meta {"title": "...", "description": "...", "path": "/about",
              "out": "about.html", "nav": "about"} -->
- {{arrow}}, {{chev}}, {{ext}} insert the small SVG icons.

Only the Python standard library is used. No install step.
"""
import hashlib
import json
import pathlib
import re

SRC = pathlib.Path(__file__).resolve().parent
ROOT = SRC.parent

ICONS = {
    "arrow": '<svg viewBox="0 0 14 14" fill="none" aria-hidden="true"><path d="M1 7h11M7.5 2.5 12 7l-4.5 4.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "chev": '<svg class="chev" viewBox="0 0 10 10" fill="none" aria-hidden="true"><path d="M2 3.5 5 6.5l3-3" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "ext": '<svg viewBox="0 0 10 10" fill="none" aria-hidden="true"><path d="M3 1.5h5.5V7M8.5 1.5 1.5 8.5" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/></svg>',
    "copy": '<svg viewBox="0 0 14 14" fill="none" aria-hidden="true"><rect x="4.5" y="4.5" width="8" height="8" rx="1.5" stroke="currentColor" stroke-width="1.3"/><path d="M9.5 4.5v-2a1 1 0 0 0-1-1h-6a1 1 0 0 0-1 1v6a1 1 0 0 0 1 1h2" stroke="currentColor" stroke-width="1.3"/></svg>',
    "pin": '<svg viewBox="0 0 14 14" fill="none" aria-hidden="true"><path d="M7 13s4.5-4.2 4.5-7.5a4.5 4.5 0 0 0-9 0C2.5 8.8 7 13 7 13Z" stroke="currentColor" stroke-width="1.3"/><circle cx="7" cy="5.5" r="1.5" stroke="currentColor" stroke-width="1.3"/></svg>',
}
NAV_KEYS = ["services", "products", "about", "offices", "contact"]

ORG_SCHEMA = {
    "@context": "https://schema.org",
    "@type": "Organization",
    "name": "Newforce",
    "legalName": "Newforce Global Services Ltd",
    "url": "https://newforcesolution.com/",
    "logo": "https://newforcesolution.com/assets/img/newforce-logo.webp",
    "foundingDate": "2015",
    "address": {
        "@type": "PostalAddress",
        "streetAddress": "26 Bow Road, Brooklands",
        "addressLocality": "Milton Keynes",
        "postalCode": "MK10 7GN",
        "addressCountry": "GB",
    },
}


def fill(text, values):
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values.get(m.group(1), m.group(0)), text)


LIVE = "https://newforcesolution.com"
PAGE_FILES = {"": "index.html", "about": "about.html", "offices": "offices.html", "contact": "contact.html",
              "staff-augmentation": "staff-augmentation.html", "bpo-solutions": "bpo-solutions.html",
              "it-consulting": "it-consulting.html", "ai-data-centers": "ai-data-centers.html",
              "netsuite-services": "netsuite-services.html",
              "products/dhi-adt": "products/dhi-adt.html", "products/opendhi-sel": "products/opendhi-sel.html",
              "products/opendhi-onc": "products/opendhi-onc.html",
              "privacy": "privacy.html", "terms": "terms.html", "accessibility": "accessibility.html"}


def to_preview(html, out_name):
    """Rewrite site-root links (/about, /assets/...) as relative file links
    (about.html, ../assets/...) so the copy opens straight from a folder."""
    up = "../" * out_name.count("/")

    def fix(m):
        attr, path = m.group(1), m.group(2)
        base, sep, rest = re.match(r"([^?#]*)([?#]?)(.*)", path).groups()
        base = base.strip("/")
        if base.startswith("assets/"):
            return f'{attr}="{up}{base}{sep}{rest}"'
        if base in PAGE_FILES:
            return f'{attr}="{up}{PAGE_FILES[base]}{sep}{rest}"'
        return f'{attr}="{LIVE}/{base}{sep}{rest}"'  # e.g. /privacy: only on the live site

    html = re.sub(r'<link rel="preload"[^>]*>\n', "", html)  # browsers block font preloads from local files
    html = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex, nofollow">', html)  # preview copy: never indexed
    # srcset holds several "url width" pairs: make each site-root URL relative too
    html = re.sub(r'\bsrcset="([^"]*)"',
                  lambda m: 'srcset="' + re.sub(r'(^|,\s*)/(?!/)', lambda n: n.group(1) + up, m.group(1)) + '"', html)
    return re.sub(r'\b(href|src|poster)="/(?!/)([^"]*)"', fix, html)   # poster: the video still, so the preview copy finds it too


# Old addresses that moved. Each gets a small page that sends visitors (and search engines) on.
# On the live server, also add a permanent (301) redirect for each — see README.
REDIRECTS = {"products/opendhi-adt.html": "products/dhi-adt"}


def redirect_page(target_href, canonical):
    return ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n"
            f"<title>Moved</title><meta name=\"robots\" content=\"noindex\">\n"
            f"<link rel=\"canonical\" href=\"{canonical}\">\n"
            f"<meta http-equiv=\"refresh\" content=\"0; url={target_href}\">\n"
            f"<script>location.replace({target_href!r} + location.search + location.hash);</script>\n"
            f"</head><body><p>This page has moved to <a href=\"{target_href}\">{target_href}</a>.</p></body></html>\n")


def build_preview():
    """python _src/build.py --preview  →  writes ./preview/ for double-click viewing."""
    import shutil
    prev = ROOT / "preview"
    if prev.exists():
        shutil.rmtree(prev)
    shutil.copytree(ROOT / "assets", prev / "assets")
    for out in PAGE_FILES.values():
        html = (ROOT / out).read_text(encoding="utf-8")
        dest = prev / out
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(to_preview(html, out), encoding="utf-8")
    for old, new in REDIRECTS.items():
        up = "../" * old.count("/")
        (prev / old).write_text(redirect_page(up + PAGE_FILES[new], f"{LIVE}/{new}"), encoding="utf-8")
    print(f"Preview written to {prev} — open preview/index.html in a browser.")


def build():
    head = (SRC / "partials/head.html").read_text(encoding="utf-8")
    header = (SRC / "partials/header.html").read_text(encoding="utf-8")
    footer = (SRC / "partials/footer.html").read_text(encoding="utf-8")

    # Cache-busting version from the CSS and JS contents
    h = hashlib.sha1()
    for p in ("assets/css/site.css", "assets/js/site.js"):
        h.update((ROOT / p).read_bytes())
    version = h.hexdigest()[:10]

    # Product visuals (_src/partials/pv-*.html) are inserted with {{pv_adt}} etc.
    visuals = {
        p.stem.replace("-", "_"): p.read_text(encoding="utf-8")
        for p in (SRC / "partials").glob("pv-*.html")
    }
    # A visual may include another visual or an icon (one level deep), e.g. {{pv_iso_dc}} inside pv-viz-dc.html
    inner = dict(ICONS); inner.update(visuals)
    visuals = {k: fill(v, inner) for k, v in visuals.items()}

    built = []
    built_meta = []
    for page in sorted((SRC / "pages").glob("*.html")):
        raw = page.read_text(encoding="utf-8")
        m = re.match(r"\s*<!--meta\s+(\{.*?\})\s*-->\s*", raw, re.S)
        if not m:
            raise SystemExit(f"{page.name}: first line must be a <!--meta {{...}} --> comment")
        meta = json.loads(m.group(1))
        body = raw[m.end():]

        values = dict(ICONS)
        values.update(visuals)
        values.update(
            title=meta["title"],
            description=meta["description"],
            path=meta["path"],
            v=version,
            schema="",   # structured data is added for every page by seo.py (see the end of build())
        )
        for key in NAV_KEYS:
            values["cur_" + key] = 'aria-current="page"' if meta.get("nav") == key else ""

        html = (
            fill(head, values)
            + "<body>\n"
            + fill(header, values)
            + '\n<main id="main" tabindex="-1">\n'
            + fill(body, values)
            + "\n</main>\n\n"
            + fill(footer, values)
        )
        out = ROOT / meta["out"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
        built.append(meta["out"])
        built_meta.append((meta, meta["out"]))

    for old, new in REDIRECTS.items():
        (ROOT / old).write_text(redirect_page("/" + new, f"{LIVE}/{new}"), encoding="utf-8")

    import seo   # SEO and AI-visibility pass: structured data, share tags, robots.txt, sitemap.xml, llms.txt
    seo.run(ROOT, built_meta)
    print(f"Built {len(built)} pages (asset version {version}), plus robots.txt, sitemap.xml, llms.txt, llms-full.txt:")
    for b in built:
        print("  " + b)


if __name__ == "__main__":
    import sys
    build()
    if "--preview" in sys.argv:
        build_preview()
