# Newforce website (newforcesolution.com)

Static site: plain HTML, one CSS file and one JS file. No framework and no
build step is needed to host it.

## What's here

```
index.html, about.html, offices.html, contact.html      ← finished pages
staff-augmentation.html, bpo-solutions.html, it-consulting.html,
ai-data-centers.html, netsuite-services.html
products/dhi-adt.html, opendhi-sel.html, opendhi-onc.html
assets/css/site.css     all styles (sections are numbered at the top)
assets/js/site.js       all behaviour: menus, scroll animations, form
assets/vendor/          GSAP 3.15 (+ScrollTrigger, SplitText) and Lenis 1.3, self-hosted
assets/fonts/           Geist and Geist Mono (SIL Open Font License), self-hosted
assets/img/             logo (colour + white) and favicon
assets/video/           product videos go here (see assets/video/README.md)
_src/partials/pv-story-*.html, pv-iso-dc.html   isometric illustrations (generated SVG)
_src/partials/pv-viz-*.html                    service-page hero visuals ("Example" cards)
_src/                   the source the pages are built from (do not deploy)
PENDING-SIGNOFF.md      everything still waiting for confirmation
```

## Editing a page

1. Edit the page in `_src/pages/` (or the shared header/footer in `_src/partials/`).
2. Run `python _src/build.py` (Python 3, standard library only).
3. The finished `.html` files in the root are rewritten.

Do not edit the root `.html` files by hand: the next build overwrites them.

## Previewing on your computer

Quickest: open `preview/index.html` (double-click). That copy uses file links so it works
straight from the folder; rebuild it with `python _src/build.py --preview`. Do not deploy it.

To preview the real build:

The links are clean URLs (`/about`, not `about.html`), so the pages must be
served, not double-clicked. From this folder, any one of these works:

- `npx serve` (Node.js), then open http://localhost:3000
- VS Code → "Live Server" extension (enable clean URLs) or the "Preview" panel

## Hosting

Any static host. On the current nginx server, serve `about.html` for `/about` with:

```
location / { try_files $uri $uri.html $uri/ =404; }
```

Do not deploy `_src/`, `README.md` or `PENDING-SIGNOFF.md`.

The enquiry form posts to `/contact-submit` with the same fields as the current
site (`name, organization, email, phone, interest, message, website, elapsed`),
so the existing server handler keeps working. See PENDING-SIGNOFF.md for the
four new `interest` values.

## Before launch

- Work through PENDING-SIGNOFF.md.

## Design and motion notes

- Colours, type and spacing are CSS variables at the top of `site.css`.
  Brand orange `#f28a1a` is the only accent.
- Each `<section data-theme="light|dark">` sets the page theme while it is in the
  middle of the screen, so the whole page fades between light and dark.
- Animation attributes: `data-split` (headline rises word by word),
  `data-reveal` (fade up), `data-stagger` (children fade up in turn),
  `data-magnetic` (button follows the cursor).
- Visitors who have "reduce motion" switched on get no animation at all.
  Without JavaScript every page still shows all its content.
- Product visuals are SVG drawings in `_src/partials/pv-*.html` until product
  videos are added.

## Tested

All 12 pages at 1440×900 and 390×844 in Chromium: no console errors, no failed
requests (other than the logo files still to be added), no sideways scrolling,
no content left hidden after animation, menus open and close by mouse, click
and the Escape key, form validation and submission payload checked.

## SEO and AI visibility (17 Dec 2026)

`python _src/build.py` now also runs `_src/seo.py`, which:

- adds to every page: robots, Open Graph and Twitter tags (with a per-page share image) and one
  JSON-LD graph (Organization with its offices and company number, WebSite, the page, BreadcrumbList,
  plus Service with an offer catalog on service pages and SoftwareApplication with features on product pages);
- writes `robots.txt` (all crawlers and the main AI crawlers allowed, sitemap linked), `sitemap.xml`,
  `llms.txt` (a short guide for AI assistants) and `llms-full.txt` (the readable text of every page).
  Illustrations (example names and figures in the animated visuals) are left out of `llms-full.txt`.

Deploy these four files at the site root with the pages. The preview copy is marked `noindex`.

Share images live in `assets/img/og/` (one per page). When a page heading changes, run
`python _src/make_og.py` (needs Playwright and Chrome), then `python _src/build.py`.



## Redirects
The ADT product page moved from /products/opendhi-adt to /products/dhi-adt (Dec 2026). `products/opendhi-adt.html` is a small page that forwards visitors. On the live server, also set a permanent (301) redirect from /products/opendhi-adt to /products/dhi-adt so search engines move the ranking across.
