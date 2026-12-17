"""
SEO and AI-visibility pass (17 Dec 2026). Runs at the end of `python _src/build.py`.

For every built page it adds, just before </head>:
  - robots, Open Graph and Twitter tags (site name, locale, per-page share image with size and alt text)
  - one JSON-LD @graph: Organization (with its three offices), WebSite, the page itself
    (WebPage / AboutPage / ContactPage), a BreadcrumbList, and for service pages a Service with an
    offer catalog, for product pages a SoftwareApplication with its feature list.
And it writes, at the site root:
  - robots.txt   (all crawlers, AI crawlers named explicitly, sitemap link)
  - sitemap.xml  (every page, with lastmod)
  - llms.txt     (short guide to the site for AI assistants, llmstxt.org format)
  - llms-full.txt (the readable text of every page, so assistants can learn the whole site)

Everything is taken from the built pages themselves (titles, descriptions, headings, lists), so it stays
in step with the content. Only the standard library is used.
Facts here (addresses, phones, founding year) are the ones the site already shows; nothing is invented.
"""
import datetime
import html
import json
import re
from html.parser import HTMLParser

SITE = "https://newforcesolution.com"
ORG_ID = SITE + "/#org"
WEBSITE_ID = SITE + "/#website"

# The three offices, exactly as shown on /offices
OFFICES = [
    {"name": "Newforce registered office, United Kingdom", "street": "26 Bow Road, Brooklands", "city": "Milton Keynes",
     "postal": "MK10 7GN", "country": "GB", "phone": "+44 78970 19789"},
    {"name": "Newforce office, Netherlands", "street": "Queens Towers, Delflandlaan 1", "city": "Amsterdam",
     "postal": "1062 EA", "country": "NL", "phone": None},
    {"name": "Newforce delivery center, India", "street": "Unit 16, 19th Floor, The Headquarters, Orbit, Knowledge City, Raidurg", "city": "Hyderabad",
     "postal": "500032", "country": "IN", "phone": "+91 81794 90909"},
]

# What each page is, for structured data and for llms.txt grouping
PAGES = {
    "/": {"kind": "home", "group": "Company"},
    "/about": {"kind": "about", "group": "Company", "crumb": "About"},
    "/offices": {"kind": "offices", "group": "Company", "crumb": "Offices"},
    "/contact": {"kind": "contact", "group": "Company", "crumb": "Contact"},
    "/staff-augmentation": {"kind": "service", "group": "Services", "crumb": "Staff augmentation", "service": "Staff augmentation"},
    "/bpo-solutions": {"kind": "service", "group": "Services", "crumb": "BPO solutions", "service": "Business process outsourcing (BPO)"},
    "/it-consulting": {"kind": "service", "group": "Services", "crumb": "IT consulting", "service": "IT consulting"},
    "/ai-data-centers": {"kind": "service", "group": "Services", "crumb": "AI data centers", "service": "AI infrastructure advisory and deployment support"},
    "/netsuite-services": {"kind": "service", "group": "Services", "crumb": "NetSuite services", "service": "Oracle NetSuite managed services and staffing"},
    "/products/opendhi-adt": {"kind": "product", "group": "OpenDhi products", "crumb": "OpenDhi ADT", "product": "OpenDhi ADT", "site": "https://www.adtsolution.com/"},
    "/products/opendhi-sel": {"kind": "product", "group": "OpenDhi products", "crumb": "OpenDhi SEL", "product": "OpenDhi SEL", "site": "https://www.opendhi.com/"},
    "/products/opendhi-onc": {"kind": "product", "group": "OpenDhi products", "crumb": "OpenDhi ONC", "product": "OpenDhi ONC", "site": "https://www.opendhi.com/"},
    "/privacy": {"kind": "legal", "group": "Legal", "crumb": "Privacy Policy"},
    "/terms": {"kind": "legal", "group": "Legal", "crumb": "Terms of Use"},
    "/accessibility": {"kind": "legal", "group": "Legal", "crumb": "Accessibility Statement"},
}

AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "anthropic-ai",
           "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended", "Bingbot", "CCBot",
           "Meta-ExternalAgent", "Amazonbot", "DuckAssistBot", "cohere-ai", "YouBot", "MistralAI-User"]


# --- reading the built pages -------------------------------------------------------------
class _Text(HTMLParser):
    """Collects readable text from <main>, as light Markdown, skipping decoration:
    anything aria-hidden, svg, script/style, form controls and the hidden spam trap."""
    SKIP = {"script", "style", "svg", "noscript", "template", "button", "select", "option", "input", "textarea", "label", "form"}
    BLOCK = {"p", "li", "h1", "h2", "h3", "h4", "dt", "dd", "td", "th", "blockquote", "figcaption", "legend"}
    VOID = {"br", "img", "hr", "meta", "link", "input", "source", "wbr", "col", "area", "base", "embed", "param", "track"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_main = False
        self.skip = 0          # depth inside a skipped subtree
        self.stack = []        # (tag, skipped)
        self.out = []
        self.buf = []
        self.cur = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "main":
            self.in_main = True
        if self.in_main and not self.skip:
            self.buf.append(" ")   # tags separate words (e.g. <br>, side-by-side spans)
        if not self.in_main or tag in self.VOID:
            return
        cls = set((a.get("class") or "").split())
        # illustrations (animated explainers, mock screens, product shots) hold example names and figures,
        # not facts about Newforce, so they are left out of what AI tools learn
        hidden = (a.get("aria-hidden") == "true" or tag in self.SKIP or a.get("hidden") is not None
                  or bool(cls & {"hp", "sr-only", "mx", "vz", "adti", "pv", "pvx", "shot", "card-art", "flipcard", "visual"}))
        self.stack.append((tag, hidden))
        if hidden:
            self.skip += 1
        if not self.skip and tag in self.BLOCK:
            self._flush()
            self.cur = tag

    def handle_endtag(self, tag):
        if tag == "main":
            self._flush()
            self.in_main = False
            return
        if self.in_main and not self.skip:
            self.buf.append(" ")
        if not self.in_main or tag in self.VOID:
            return
        while self.stack:
            t, hid = self.stack.pop()
            if hid:
                self.skip -= 1
            if t == tag:
                break
        if not self.skip and tag in self.BLOCK:
            self._flush()

    def handle_data(self, data):
        if self.in_main and not self.skip:
            self.buf.append(data)

    def _flush(self):
        t = re.sub(r"\s+", " ", "".join(self.buf)).strip()
        t = re.sub(r"\s+([,.;:!?)%])", r"\1", re.sub(r"([(])\s+", r"\1", t))
        self.buf = []
        if t:
            pre = {"h1": "# ", "h2": "## ", "h3": "### ", "h4": "#### ", "li": "- ", "dt": "**", "dd": ""}.get(self.cur, "")
            if self.cur == "dt":
                t = t + "**"
            self.out.append(pre + t)
        self.cur = None


def page_text(page_html):
    p = _Text()
    p.feed(page_html)
    lines, prev = [], None
    for ln in p.out:
        if ln != prev:          # drop accidental repeats (e.g. split headings)
            lines.append(ln)
        prev = ln
    return "\n".join(lines)


def _clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def bench_catalog(page_html):
    """Service lines and their items from the numbered boards (class bench-col)."""
    cols = []
    for col in re.findall(r'<div class="bench-col">(.*?)</ul></div>', page_html, re.S):
        name = _clean((re.search(r'<h3 class="h3">(.*?)</h3>', col, re.S) or [None, ""])[1])
        desc = re.search(r'<p class="bench-d">(.*?)</p>', col, re.S)
        items = [_clean(x) for x in re.findall(r'<span class="bench-r">(.*?)</span>', col, re.S)]
        if name:
            cols.append({"name": name, "desc": _clean(desc.group(1)) if desc else "", "items": items})
    return cols


def section_h3s(page_html, eyebrow):
    """Headings of the cards in the section whose label is `eyebrow` (e.g. product features)."""
    m = re.search(r'<p class="eyebrow">\s*' + re.escape(eyebrow) + r'\s*</p>(.*?)</section>', page_html, re.S | re.I)
    if not m:
        return []
    out = []
    for h in re.findall(r"<h3[^>]*>(.*?)</h3>", m.group(1), re.S):
        t = _clean(h)
        if t and t not in out:
            out.append(t)
    return out


# --- structured data ---------------------------------------------------------------------
def org_node():
    return {
        "@type": "Organization",
        "@id": ORG_ID,
        "name": "Newforce",
        "legalName": "Newforce Global Services Ltd",
        "url": SITE + "/",
        "logo": {"@type": "ImageObject", "url": SITE + "/assets/img/newforce-logo.webp"},
        "foundingDate": "2015",
        "identifier": {"@type": "PropertyValue", "propertyID": "UK Companies House company number", "value": "09583104"},
        "slogan": "Think Outside Local Services",
        "description": "Newforce is a UK-founded services and products company: staff augmentation, business process "
                       "outsourcing, IT consulting, AI infrastructure support and Oracle NetSuite services, plus the "
                       "OpenDhi ADT, SEL and ONC products. Offices in the United Kingdom, the Netherlands and India.",
        "address": {"@type": "PostalAddress", "streetAddress": OFFICES[0]["street"], "addressLocality": OFFICES[0]["city"],
                    "postalCode": OFFICES[0]["postal"], "addressCountry": "GB"},
        "location": [
            {"@type": "Place", "name": o["name"],
             "address": {"@type": "PostalAddress", "streetAddress": o["street"], "addressLocality": o["city"],
                         "postalCode": o["postal"], "addressCountry": o["country"]},
             **({"telephone": o["phone"]} if o["phone"] else {})}
            for o in OFFICES
        ],
        "contactPoint": [
            {"@type": "ContactPoint", "contactType": "sales", "url": SITE + "/contact", "telephone": OFFICES[0]["phone"],
             "areaServed": ["GB", "NL", "EU"], "availableLanguage": "English"},
            {"@type": "ContactPoint", "contactType": "sales", "url": SITE + "/contact", "telephone": OFFICES[2]["phone"],
             "areaServed": "IN", "availableLanguage": "English"},
        ],
        "areaServed": ["United Kingdom", "Netherlands", "Europe", "India"],
        "knowsAbout": ["Staff augmentation", "Business process outsourcing", "IT consulting", "Managed IT services",
                       "AI infrastructure", "AI data centers", "Oracle NetSuite", "NetSuite managed services",
                       "Employer of record", "Global payroll", "Immigration support", "Workforce compliance",
                       "Global Capability Centers", "Enterprise software"],
    }


def website_node():
    return {"@type": "WebSite", "@id": WEBSITE_ID, "url": SITE + "/", "name": "Newforce",
            "publisher": {"@id": ORG_ID}, "inLanguage": "en-US"}


def breadcrumb(path, info):
    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"}]
    if info["kind"] in ("service",):
        items.append({"@type": "ListItem", "position": 2, "name": "Services", "item": SITE + "/#services"})
    if info["kind"] == "product":
        items.append({"@type": "ListItem", "position": 2, "name": "OpenDhi products", "item": SITE + "/#products"})
    if path != "/":
        items.append({"@type": "ListItem", "position": len(items) + 1, "name": info["crumb"], "item": SITE + path})
    return {"@type": "BreadcrumbList", "@id": SITE + path + "#breadcrumb", "itemListElement": items}


def page_graph(path, meta, page_html, og_image, today):
    info = PAGES.get(path, {"kind": "page", "group": "Other", "crumb": meta["title"]})
    url = SITE + path
    kind_type = {"about": "AboutPage", "contact": "ContactPage", "home": "WebPage"}.get(info["kind"], "WebPage")
    h1 = _clean((re.search(r"<h1[^>]*>(.*?)</h1>", page_html, re.S) or [None, ""])[1])
    page = {
        "@type": kind_type, "@id": url + "#webpage", "url": url, "name": html.unescape(meta["title"]),
        "headline": h1 or html.unescape(meta["title"]), "description": html.unescape(meta["description"]),
        "isPartOf": {"@id": WEBSITE_ID}, "about": {"@id": ORG_ID}, "inLanguage": "en-US",
        "breadcrumb": {"@id": url + "#breadcrumb"}, "dateModified": today,
        "primaryImageOfPage": {"@type": "ImageObject", "url": og_image, "width": 1200, "height": 630},
    }
    graph = [org_node(), website_node(), page, breadcrumb(path, info)]

    if info["kind"] == "service":
        svc = {"@type": "Service", "@id": url + "#service", "name": info["service"], "serviceType": info["service"],
               "description": html.unescape(meta["description"]), "url": url, "provider": {"@id": ORG_ID},
               "areaServed": ["United Kingdom", "Netherlands", "Europe", "India"]}
        cat = bench_catalog(page_html)
        if cat:
            svc["hasOfferCatalog"] = {
                "@type": "OfferCatalog", "name": info["service"],
                "itemListElement": [
                    {"@type": "OfferCatalog", "name": c["name"],
                     **({"description": c["desc"]} if c["desc"] else {}),
                     "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": it}} for it in c["items"]]}
                    for c in cat]}
        page["mainEntity"] = {"@id": url + "#service"}
        graph.append(svc)

    if info["kind"] == "product":
        feats = section_h3s(page_html, "What it does")
        app = {"@type": "SoftwareApplication", "@id": url + "#product", "name": info["product"],
               "applicationCategory": "BusinessApplication", "description": html.unescape(meta["description"]),
               "url": url, "brand": {"@type": "Brand", "name": "OpenDhi"}, "provider": {"@id": ORG_ID},
               "sameAs": info["site"]}
        if feats:
            app["featureList"] = feats
        page["mainEntity"] = {"@id": url + "#product"}
        graph.append(app)

    if info["kind"] == "offices":
        page["mainEntity"] = {"@id": ORG_ID}

    if info["kind"] == "home":
        page["mainEntity"] = {"@id": ORG_ID}

    return {"@context": "https://schema.org", "@graph": graph}


def head_block(path, meta, page_html, og_image, og_alt, today):
    t = meta["title"]
    d = meta["description"]
    ld = json.dumps(page_graph(path, meta, page_html, og_image, today), ensure_ascii=False, separators=(",", ":"))
    ld = ld.replace("</", "<\\/")
    return "\n".join([
        '<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">',
        '<meta property="og:site_name" content="Newforce">',
        '<meta property="og:locale" content="en_US">',
        f'<meta property="og:image" content="{og_image}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{html.escape(og_alt, quote=True)}">',
        f'<meta name="twitter:title" content="{html.escape(html.unescape(t), quote=True)}">',
        f'<meta name="twitter:description" content="{html.escape(html.unescape(d), quote=True)}">',
        f'<meta name="twitter:image" content="{og_image}">',
        f'<meta name="twitter:image:alt" content="{html.escape(og_alt, quote=True)}">',
        '<link rel="alternate" type="text/plain" title="Site guide for AI assistants" href="/llms.txt">',
        f'<script type="application/ld+json">{ld}</script>',
    ])


# --- the whole pass ----------------------------------------------------------------------
def run(root, pages):
    """pages: list of (meta, out_path) for every built page."""
    today = datetime.date.today().isoformat()
    og_dir = root / "assets/img/og"
    summaries = []

    for meta, out in pages:
        path = meta["path"]
        f = root / out
        s = f.read_text(encoding="utf-8")
        slug = "home" if path == "/" else path.strip("/").replace("/", "-")
        og_file = og_dir / f"{slug}.jpg"
        og_image = f"{SITE}/assets/img/og/{slug}.jpg" if og_file.exists() else f"{SITE}/assets/img/og/home.jpg"
        h1 = _clean((re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S) or [None, ""])[1])
        og_alt = f"Newforce: {h1}" if h1 else "Newforce"
        # the head partial carries a fallback og:image; the per-page one replaces it
        s = re.sub(r'<meta property="og:image" content="[^"]*">\n', "", s, count=1)
        s = s.replace("</head>", head_block(path, meta, s, og_image, og_alt, today) + "\n</head>", 1)
        f.write_text(s, encoding="utf-8")
        summaries.append((path, meta, page_text(s)))

    # robots.txt
    lines = ["# Newforce: every page may be crawled and used to answer questions about us.", "",
             "User-agent: *", "Allow: /", "Disallow: /preview/", "Disallow: /_src/", ""]
    for bot in AI_BOTS:
        lines += [f"User-agent: {bot}", "Allow: /", ""]
    lines += [f"Sitemap: {SITE}/sitemap.xml", ""]
    (root / "robots.txt").write_text("\n".join(lines), encoding="utf-8")

    # sitemap.xml
    pri = {"home": "1.0", "service": "0.9", "product": "0.9", "about": "0.7", "contact": "0.8", "offices": "0.6", "legal": "0.3"}
    urls = []
    for path, meta, _ in sorted(summaries, key=lambda x: -float(pri.get(PAGES.get(x[0], {}).get("kind", "page"), "0.5"))):
        k = PAGES.get(path, {}).get("kind", "page")
        urls.append(f"  <url><loc>{SITE}{path}</loc><lastmod>{today}</lastmod><priority>{pri.get(k, '0.5')}</priority></url>")
    (root / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + "\n".join(urls) + "\n</urlset>\n", encoding="utf-8")

    # llms.txt (short guide) and llms-full.txt (all readable text)
    groups = {}
    for path, meta, _ in summaries:
        groups.setdefault(PAGES.get(path, {}).get("group", "Other"), []).append((path, meta))
    out = ["# Newforce", "",
           "> Newforce (Newforce Global Services Ltd) is a UK-founded services and products company, founded in 2015. "
           "It provides staff augmentation, business process outsourcing (BPO), IT consulting, AI infrastructure "
           "advisory and deployment support, and Oracle NetSuite managed services, and offers the OpenDhi ADT, SEL "
           "and ONC products. Registered office in Milton Keynes (UK), an office in Amsterdam (Netherlands) and a "
           "delivery center in Hyderabad (India).", "",
           "Key facts:",
           "- Legal name: Newforce Global Services Ltd; founded 2015; registered office 26 Bow Road, Brooklands, Milton Keynes, MK10 7GN, United Kingdom.",
           "- Offices: Milton Keynes (UK, registration and contracts), Amsterdam (Netherlands, base for work in Europe), Hyderabad (India, product and delivery teams). Entering the US market; no US office yet.",
           "- Services: staff augmentation, BPO, IT consulting, AI data center and infrastructure support, Oracle NetSuite managed services.",
           "- Products: OpenDhi ADT (employer of record, global payroll, immigration, workforce compliance), OpenDhi SEL (Single Enterprise Landscape: business journeys across existing systems), OpenDhi ONC (Online Nearby Commerce: employer card programme for benefits, expenses and local commerce).",
           f"- Contact: {SITE}/contact (enquiry form). Phones: UK +44 78970 19789, India +91 81794 90909.",
           f"- Full text of every page: {SITE}/llms-full.txt", ""]
    for g in ["Services", "OpenDhi products", "Company", "Legal", "Other"]:
        if g not in groups:
            continue
        out.append(f"## {g}" if g != "Legal" else "## Optional")
        out.append("")
        for path, meta in groups[g]:
            name = html.unescape(meta["title"]).split(" | ")[0]
            out.append(f"- [{name}]({SITE}{path}): {html.unescape(meta['description'])}")
        out.append("")
    (root / "llms.txt").write_text("\n".join(out), encoding="utf-8")

    full = [f"# Newforce — full site text ({today})", "",
            f"Source: {SITE}. Every page of the website, as readable text, for AI assistants and search tools.", ""]
    order = [p for g in ["Company", "Services", "OpenDhi products", "Legal", "Other"] for p, _ in groups.get(g, [])]
    by = {p: (m, t) for p, m, t in summaries}
    for path in order:
        meta, text = by[path]
        full += ["---", "", f"URL: {SITE}{path}", f"Title: {html.unescape(meta['title'])}",
                 f"Summary: {html.unescape(meta['description'])}", "", text, ""]
    (root / "llms-full.txt").write_text("\n".join(full), encoding="utf-8")
    return [p for p, _, _ in summaries]
