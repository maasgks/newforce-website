# Pending sign-off — Newforce website

These are the points from the draft copy doc ("Newforce website: draft page copy",
9 Dec 2026) that were **not confirmed** when the site was built. Per the brief, the
website does not show them as "unconfirmed": each one is either left out or
replaced with a neutral line (usually a link to the enquiry form). Every spot is
also marked in the page source with an HTML comment starting `PENDING:`, so a
search for `PENDING` in `_src/` finds them all.

When a point is confirmed: edit the page in `_src/pages/`, run `python _src/build.py`,
and tick it off here.

## Do not publish until signed off

| Page | Item | Owner | What the site does now |
|---|---|---|---|
| OpenDhi ONC | Every claim on the page needs ONC owner sign-off | Rahul | Page built as drafted, minus the items below |
| Dhi ADT | US trademark check on the name "ADT" before any US-facing use | Deepali | Page built as drafted |

## Contact details

| Item | Owner | What the site does now |
|---|---|---|
| Company email (one address) | To be decided | No email shown anywhere. Footer, Contact page, Offices and Home point to the enquiry form instead |
| US phone +1 972-360-9816 | Confirm ours and answered | Removed (Contact, footer) |
| UK phone +44 78970 19789 | Confirm ours and answered | **Shown** (it is on the live site today and the doc says "no change") |
| India phone +91 81794 90909 | Confirm ours and answered | **Shown** (same reason) |
| Netherlands phone, if any | Avinash | Not shown |
| US inquiries email | To be decided | "For US inquiries, write to us" links to the form |

## Legal and company details

| Item | Owner | What the site does now |
|---|---|---|
| Footer brand line "OpenDhi is the product brand of Newforce." | Avinash to clear wording | Left out of the footer ("Who is who" on Home/About still says OpenDhi is our product brand — that line was not flagged) |
| India company legal name for CIN U74999MH2018PTC314735 (Open Dhi Private Limited vs Newforce Global Services India Private Limited) | Avinash | India legal line left out of the footer; India row left out of About → "Our companies" |
| Netherlands company: legal name, KvK number, registered address | Avinash | Left out of footer, About table, Offices card |
| Other companies on the signed facts sheet (separate Newforce India company, Dhi Hyperlocal Private Limited, ADT Belgium) | Avinash | No rows added |

## About page

| Item | Owner | What the site does now |
|---|---|---|
| Headline: new ("A services and products company, built to be audited.") or current | Sada | Uses the new headline |
| What the company first did | Shrini | Sentence left out of the hero summary |
| Year Newforce opened in the Netherlands | Avinash | Timeline shows "Europe" instead of a year; hero says "We then opened…" |
| 2018 for Hyderabad (from the MCA listing) | Avinash | Timeline shows "Delivery" instead of 2018 |
| Leadership section | Shrini to approve | Not built |

## Product pages

| Item | Owner | What the site does now |
|---|---|---|
| ADT immigration scope (countries, permit types) | — | General line only, as drafted |
| ADT regions / any country count with a named source | Sada, Avinash | Only "operates from our office in the Netherlands" |
| SEL: which systems can be named (e.g. SAP S/4HANA) | Sada | No systems named |
| SEL "Where SEL is running today" | Sada | Section left out |
| ONC flexi-benefit cards are live | Rahul | Shown as drafted (it is also in the hero, title and meta) — **remove all four mentions if not live** |
| ONC "Live in India today" | Rahul | Section left out |
| ONC section URL on opendhi.com | — | Links to https://www.opendhi.com/ |
| ADT dashboard screenshot shows people's names (Meera Iyer, Rajan Kumar, Priya Sharma, Shaun Test1) and the "Dhi Hyperlocal" company switcher | Product owner | Shown as supplied. If these are real people or must not appear, retake the screenshot with demo data |
| ADT mobile screenshot shows "Tarak" and the Hyderabad office | Product owner | Shown as supplied |
| SEL hero is now a walkthrough video of the ADT "Hire and Onboard" journey (recorded 9 Dec 2026 on opendhiai.com); the onboarding band below still uses an ADT screen | Sada | Shown on the SEL page. Confirm visitors should see these as SEL, or supply SEL screens |
| SEL video shows demo names and money: "Anika Shah", "Norrbridge Logistics B.V.", the "Lena Braun … Helix Marine … EUR 18,500" prompt chip (was "Shiv Kumar"; replaced in the video on 31 Dec 2026 together with "TestEmp Antar" → "Sanne de Vries", "Rashi Singh" → "Lars Mulder", anika@testemp.com → anika@example.com, "Feb 28, 5" → "Feb 28", "Step 1 of 9" → "Step 1 of 8"), €6,500 salary, €10,218 / €9,963 quotes, €119,556 deal, €7,865 deposit | Product owner | Shown as recorded. Copy rules: no client names; check none of these are real clients or people |
| The live demo itself has three visible bugs (kept out of the video): a chat bubble reading "undefined" at the Working step, "€ -261,038 indicative" in the payroll log, and the first-pay date shown as "Feb 28, 5" | Dev team | Not on the website; fix in the product before demos |

## Home page

| Item | Owner | What the site does now |
|---|---|---|
| Four live sections not in the direction doc | Sada | Followed the doc's recommendation: kept "How we engage" after the service tiles; kept "Why Newforce" without point 3; merged "How engagements start" into the Contact block as one line; removed "Operating models" |

## Service pages and Contact (edits beyond the copy doc — please confirm)

| Page | Change | Why |
|---|---|---|
| Staff Augmentation | Certification note removed | Doc: keep only if it names the company holding the ISO 27001 certificate (Shrikant) |
| AI Data Centers | Removed "₹10,371.92 crore over five years" and "widely reported at ₹65 per GPU-hour" | As the doc instructs (Sada to confirm) |
| AI Data Centers | GPU count kept, with a source link to PIB, 25 March 2026 (PRID 2245069) | Doc: keep the GPU count only with a source link |
| AI Data Centers | Also removed "several times below commercial cloud pricing" and "Further expansion toward 100,000 GPUs has been announced" | The first depended on the removed price figure; the second is an unsourced count |
| NetSuite | "one operating model across the group's managed services" → "…across our managed services" | Site rule: no "group" wording. Doc said "no body changes", so please confirm |
| Contact | "which of the four fits" → "which of our services fits" | There are now five services and three products. Doc said "unchanged", so please confirm |
| Contact | "Email us directly" button → "Send an inquiry" | No company email yet |

## For the dev team before launch

- **Form topics:** the enquiry form posts to `/contact-submit` exactly as today, but the
  "What is this about?" list now also sends `NetSuite managed services`, `Dhi ADT`,
  `OpenDhi SEL` and `OpenDhi ONC`. Check the server accepts these values.
- **Form topics are now multi-select (17 Dec 2026):** `interest` still carries one value (the first
  topic ticked), so the server handler is unchanged. When more than one is ticked, the full list is added
  as the first line of `message` ("Topics: Staff augmentation, BPO solutions").
- **Logo:** added (colour + white versions, from the files supplied on 9 Dec). The logo's
  tagline reads "powered by Dhi" — ownership-style wording the copy rules remove elsewhere.
  Sada to confirm this is the logo version to use.
- **Social share images:** done (17 Dec 2026): one per page in `assets/img/og/`, made by `_src/make_og.py`.
- **Privacy, Terms, Accessibility pages** are now part of this build (15 Dec 2026), new layout only.
  The legal text is copied word for word from the live pages (last updated July 28, 2026). For Legal:
  - Privacy and Terms still name "Newforce Global Services India Private Limited" and the Dadar address;
    Compliance has confirmed Open Dhi Private Limited, Worli (Mumbai 400030).
  - Privacy says the site "uses no similar technologies" to cookies, but the contact form saves an
    unsent draft in the visitor's browser (localStorage). Either update the policy or remove the draft feature.
  - Privacy lists phone as one of the form details; the phone field is now required.
- **Phone is required on the contact form** and sent as one value, e.g. "+44 7700900123". Make the
  server reject inquiries without a phone too.

## Office locator (home + about "Where we are")
- Office hours: India confirmed as 10:00–19:00 (15 Dec 2026). UK and Netherlands are still assumed to be Mon–Fri 09:00–18:00 local. They drive the "Open now / Closed" badges and the working-hours overlap strip. Confirm real hours (and public holidays are not handled). Edit `data-open` / `data-close` in `_src/partials/pv-offices.html` (generated by the offices script).
- One-line descriptions per office ("Company registration and contracts", "Our base for work in Europe", "Product and delivery teams") come from the existing Offices page copy; confirm.

## Insights sign-up (service pages, added 15 Dec 2026)
- The "Stay ahead on enterprise operations" strip above the footer on the five service pages has **no
  mailing list behind it yet**. Each sign-up is posted to `/contact-submit` as interest
  "Insights subscription" and arrives in the business mailbox as an email.
- Before launch: add subscribers to a mailing tool that sends an unsubscribe link (the small print says
  "Unsubscribe any time"), and update the Privacy Policy, which today covers inquiries only.
- Check that the server accepts a submission with no phone and no organisation (the sign-up sends only an email).

## Feature visuals v2 (ADT and SEL pages, 15 Dec 2026): copy to confirm
- SEL "Works with the systems you have": the one-line descriptions shown on hover/tap for ERP, Finance,
  HR and Operations describe what SEL exchanges with each system. They're written as examples; product should confirm.
- ADT "Workforce compliance": statuses are now Done / In review / Scheduled with short notes
  ("Filed and recorded", "With the local authority", "Due before the start date"); the summary says "0 overdue". Sample data.
- ADT "Employer of record": role descriptions for the client, ADT Netherlands and the employee shown on hover/tap.
- SEL "Maker and checker": batch breakdown (NL 5 / €21,400, DE 4 / €17,300, IN 3 / €9,500 = €48,200) is sample data.
- SEL "Audit trail": roles (Hiring manager, Finance, Client, Treasury) and before→after values are sample data.
- Insights strip: topic chips "Workforce", "Finance and BPO", "IT and NetSuite", "AI data centers" are my wording; marketing to confirm.

## New copy added with the design changes (17 Dec 2026)

The insights sign-up was merged into the closing section on the five service pages as its second option. Two short lines were added that are not in the copy doc. They are shown on the site now; marketing to confirm or replace.

| Where | New line | Owner | What the site does now |
|---|---|---|---|
| Closing section, sign-up band (service pages) | "Not ready to talk yet?" | Marketing | **Shown** as the band's label |
| Closing section, sign-up band (service pages) | "Pick your topics (optional)" | Marketing | **Shown** above the topic choices |
| Closing section, sign-up band (service pages) | Promise line is still "Insights sent when we publish." | Marketing | Consider a stronger line (what readers get and how often) |
| Closing section, sign-up band (ADT, SEL, ONC pages) | "Not ready for a demo?" | Marketing | **Shown** as the band's label |
| Closing section, sign-up band (ADT, SEL, ONC pages) | "Get Dhi ADT / SEL / ONC updates" | Marketing (ADT: also the US trademark check) | **Shown** as the band's heading |
| Closing section, sign-up band (ADT, SEL, ONC pages) | "New features, release notes and customer stories, sent when we ship." | Marketing + each product owner (ONC: Rahul) | **Shown**. Only keep it if each product team will actually send these |
| Contact form, "What is it about?" | Hint "pick all that apply" | Marketing | **Shown** next to the label |
| Contact form, message hint when several topics are ticked | "A line on each: what you are looking at, and roughly how big." | Marketing | **Shown** under the message box |

## SEO and AI visibility: open points (17 Dec 2026)

| Item | Owner | Why it matters |
|---|---|---|
| **Hyderabad address differs between pages.** Footer and offices map: "Unit 16, 19th Floor, The Headquarters, Orbit, Knowledge City, Raidurg, Hyderabad 500032". Offices page card: "Floor 19, Flat No. 16, Orbit by Aurobindo Realty, Knowledge City Road, Hyderabad 500081". Structured data uses the footer version. | India office to confirm | Search engines and AI tools trust a business more when its address is identical everywhere |
| Company profiles to link (LinkedIn, Clutch, Crunchbase, Google Business Profile…) | Marketing | Added as `sameAs` in the structured data, they tie the site to one recognised company entity |
| Titles longer than 60 characters (Dhi ADT 74, BPO 62) and descriptions longer than 160 (ONC 211, ADT 183, BPO 171) | Marketing | Google cuts them off in results; the copy is left as supplied |
| After launch: add the site to Google Search Console and Bing Webmaster Tools and submit `/sitemap.xml` | Dev / marketing | Bing's index feeds ChatGPT and Copilot search; both tools show indexing problems |
| Google Business Profile for the Milton Keynes, Amsterdam and Hyderabad offices | Each office | Local results and map listings |


## Dec 2026 — design feedback round (Pallavi)
- Closing call-to-action glass panels now show the three offices with live local time: "NL · Office / Amsterdam", "UK · Registered office / Milton Keynes", "IN · Delivery center / Hyderabad". Labels match the footer office list; decorative (aria-hidden), not indexed. Please confirm the labels.
- No other wording changed in this round.

## Dec 2026 — copy doc "Newforce website: draft page copy" applied
Applied as written. Items the doc itself marks for review, now live on the preview:
- **ADT name and address:** "OpenDhi ADT" is now "Dhi ADT" everywhere, at /products/dhi-adt. The old /products/opendhi-adt sends visitors on (needs a 301 on the live server, see README). The hero label now reads just "Dhi ADT"; the repeated "Known in Europe as Dhi ADT" was removed. Deepali: US trademark check on the ADT name before any US-facing use.
- **Who is who (Home, About):** now two entries (Newforce, OpenDhi), per the doc. The third "In Europe: Dhi ADT" entry was removed because it no longer says anything once the product is called Dhi ADT.
- **ONC page:** rewritten to the doc (hero, Who it is for, Two programs on one platform, Live in India today). Rahul to confirm everything on this page, especially that flexi-benefit cards are live and "Live in India today". Feature pictures were reordered to match the new points.
- **Footer:** new line "OpenDhi is the product brand of Newforce." (Avinash to clear the wording). Legal lines now list Open Dhi Private Limited (Worli registered office) and ADT Nederland B.V. (KvK 76553426), using the details already on the About page, which Compliance confirmed. The doc still shows the older Dadar address; the Privacy page also still names "Newforce Global Services India Private Limited" at Dadar — Legal to update that page.
- **About timeline:** India now reads 2018 (doc: from the MCA listing, Avinash to confirm). Netherlands year still waiting on Avinash, so it stays "Europe".
- **Offices:** Hyderabad is "Delivery center" (no "Corporate office"), with the doc address ending 500032. The About table's extra Hyderabad "Corporate office ... 500081" note was removed. Please confirm 500032 vs 500081 for The Headquarters, Orbit. US card says "No office yet" instead of "North America".
- **Privacy and Terms:** "part of OpenDhi Group" removed; "other OpenDhi Group properties" now reads "the OpenDhi product sites". Legal to confirm.
- **Still open from the doc:** company email address (experts@newforceltd.com stays until one is chosen); immigration scope on the ADT page; Leadership block on About (only if Shrini approves).


## Design audit pass — 30 Dec 2026

What changed, and what still needs a person. Items 3 and 7 of the audit (the India company name in Privacy/Terms, and the
unapproved claims and public `PENDING` comments) were left alone on request and are still open.

| Area | What the site does now | Still needed |
|---|---|---|
| Hyderabad address | "Floor 19, Flat No. 16, Orbit by Aurobindo Realty, Knowledge City Road, Hyderabad, Telangana 500081" everywhere (cards, copy button, footer, Home, structured data). Confirmed by the site owner. | — |
| Company email | experts@newforceltd.com shown on Contact, Offices and the footer (it was already on Privacy/Terms). Confirmed by the site owner. | A new address, if one is chosen |
| Reply time | No number promised ("reply shortly" kept). | Team to agree a time |
| Contact form | Phone optional, company required. | **Server:** `/contact-submit` must accept an empty phone and should require `organization` |
| Office hours | Offices page now shows Open/Closed and the hours chart, like Home. | UK and Netherlands hours (09:00–18:00) are still an assumption |
| SEL hero | Product recording is back, cut to the clean 6-second journey tracker (steps 1 to 8). The parts with test accounts and the broken date are gone. | Re-record the full journey with clean demo data |
| Dhi ADT hero | Product screenshot is back with one test name blurred and the internal role tabs and entity switcher removed from the image. | A clean product screenshot of a payroll or contracts screen |
| Office illustrations | About: the landmark scenes are back, rebuilt as layered 3D dioramas (sun rays, haze, cast shadows, water reflections, tilt toward the pointer). Each keeps its "Illustration: …" credit, because the landmarks are not the offices. Offices page: isometric drawings made from the address only. | Real office photos |
| Service hero visuals | One labelled "Example" per service page. Figures and names are illustrative. | Marketing to confirm the example wording |
| Public registers | Companies House link is a direct link to company 09583104. KvK and MCA links go to each register's home page (no stable deep link was verified). | Deep links, if wanted |
| Header logo | Unchanged on request. | — |
| About scenes: time of day | Each scene follows its own city clock (London, Amsterdam, Hyderabad, San Francisco): dawn 06–08, day 08–18, dusk 18–20, night otherwise. At night most people and some traffic are hidden. | Confirm San Francisco is the right US clock to show |
