"""
Share images (Open Graph / LinkedIn / WhatsApp / Slack previews), one per page, 1200 x 630.

    python _src/make_og.py      (needs:  pip install playwright  and a Chrome/Chromium browser)

Reads each built page's label and main heading, draws them in the site's style, and saves
assets/img/og/<page>.jpg. Run it again only when a page heading changes, then run build.py.
The build itself does not need this script or Playwright.
"""
import asyncio
import html
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/img/og"

GROUP = {"staff-augmentation": "Services", "bpo-solutions": "Services", "it-consulting": "Services",
         "ai-data-centers": "Services", "netsuite-services": "Services",
         "products-dhi-adt": "Dhi ADT", "products-opendhi-sel": "OpenDhi SEL", "products-opendhi-onc": "OpenDhi ONC",
         "about": "About Newforce", "offices": "Offices", "contact": "Contact", "home": "Newforce",
         "privacy": "Legal", "terms": "Legal", "accessibility": "Legal"}

TEMPLATE = """<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:G;src:url('FONTS/Geist-Regular.woff2') format('woff2');font-weight:400}
@font-face{font-family:G;src:url('FONTS/Geist-Medium.woff2') format('woff2');font-weight:500}
@font-face{font-family:M;src:url('FONTS/GeistMono-Regular.woff2') format('woff2')}
*{margin:0;box-sizing:border-box}
body{width:1200px;height:630px;background:#12110e;color:#f2f0eb;font-family:G;position:relative;overflow:hidden}
.glow{position:absolute;width:760px;height:760px;right:-240px;bottom:-380px;border-radius:50%;
  background:radial-gradient(circle,rgba(242,138,26,.55),transparent 65%);filter:blur(30px)}
.cs{position:absolute;border-radius:32px;border:1px solid rgba(242,240,235,.14);
  background:linear-gradient(150deg,rgba(242,240,235,.09),rgba(242,240,235,.015) 55%,rgba(242,138,26,.10))}
.c1{width:230px;height:290px;right:230px;top:190px;transform:rotate(-6deg)}
.c2{width:270px;height:330px;right:70px;top:140px;transform:rotate(5deg)}
.c3{width:190px;height:190px;right:40px;top:60px;transform:rotate(-3deg);border-color:rgba(242,138,26,.4);
  background:linear-gradient(140deg,rgba(242,138,26,.6),rgba(201,106,5,.2) 60%,rgba(242,138,26,.05))}
.wrap{position:absolute;left:72px;top:64px;bottom:64px;width:610px;display:flex;flex-direction:column}
.logo{height:58px;width:auto;align-self:flex-start}
.eb{margin-top:auto;font-family:M;font-size:20px;letter-spacing:.08em;text-transform:uppercase;color:#f28a1a;display:flex;align-items:center;gap:14px}
.eb:before{content:"";width:11px;height:11px;border-radius:3px;background:#f28a1a}
h1{margin-top:22px;font-weight:500;font-size:SIZEpx;line-height:1.04;letter-spacing:-.035em}
.url{margin-top:34px;font-family:M;font-size:19px;color:#8f8c86}
</style></head><body><div class="glow"></div><div class="cs c1"></div><div class="cs c2"></div><div class="cs c3"></div>
<div class="wrap"><img class="logo" src="LOGO"><p class="eb">EYEBROW</p><h1>HEADLINE</h1><p class="url">newforcesolution.com</p></div>
</body></html>"""


def pages():
    for f in sorted(list(ROOT.glob("*.html")) + list(ROOT.glob("products/*.html"))):
        s = f.read_text(encoding="utf-8")
        m = re.search(r'<link rel="canonical" href="https://newforcesolution.com([^"]*)"', s)
        path = m.group(1) if m else "/"
        slug = "home" if path == "/" else path.strip("/").replace("/", "-")
        mh = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
        if not mh:   # redirect pages have no headline and need no share image
            continue
        h1 = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", mh.group(1)))).strip()
        yield slug, h1


async def main():
    from playwright.async_api import async_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    fonts = (ROOT / "assets/fonts").as_uri()
    logo = (ROOT / "assets/img/newforce-logo-white.webp").as_uri()
    chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=chrome) if chrome else await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1200, "height": 630})
        for slug, h1 in pages():
            size = 72 if len(h1) <= 34 else 60 if len(h1) <= 52 else 50
            doc = (TEMPLATE.replace("FONTS", fonts).replace("LOGO", logo).replace("SIZE", str(size))
                   .replace("EYEBROW", html.escape(GROUP.get(slug, "Newforce"))).replace("HEADLINE", html.escape(h1)))
            tmp = OUT / "_og.html"
            tmp.write_text(doc, encoding="utf-8")
            await pg.goto(tmp.as_uri())
            await pg.wait_for_timeout(250)
            await pg.screenshot(path=str(OUT / f"{slug}.jpg"), type="jpeg", quality=86)
            print("og:", slug, "-", h1)
        tmp.unlink(missing_ok=True)
        await b.close()


if __name__ == "__main__":
    asyncio.run(main())
