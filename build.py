#!/usr/bin/env python3
"""Generate the Water Haulers Near Me static pages from data/haulers.json.
Only listings inside "haulers" (phone-confirmed by Donovan) are rendered as real listings.
"example_listing" is always rendered with the EXAMPLE badge."""
import html, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://waterhaulersnearme.com/"
EMAIL = "hello@waterhaulersnearme.com"
PHONE = "(480) 270-4787"
TEL = "tel:+14802704787"
E = html.escape
FORM_ENDPOINT = "https://formspree.io/f/mzegkdzy"

data = json.load(open(os.path.join(HERE, "data", "haulers.json"), encoding="utf-8"))
haulers = data.get("haulers", [])
example = data["example_listing"]

NAV = [("index.html", "Home"), ("search.html", "Search"), ("get-listed.html", "Haulers: Get Listed Free"),
       ("claim.html", "Claim / Correct / Remove"), ("contact.html", "Contact"), ("privacy.html", "Privacy")]

LOGO = ('<svg width="28" height="28" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
        '<path d="M12 2.5C8.5 7 6 10.2 6 13.8a6 6 0 0 0 12 0C18 10.2 15.5 7 12 2.5z" fill="#0369A1"/></svg>')

def head(page, title, desc, jsonld):
    url = BASE if page == "index.html" else BASE + page
    blocks = "\n".join('<script type="application/ld+json">%s</script>' % json.dumps(b, ensure_ascii=False) for b in jsonld)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Water Haulers Near Me">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}og-image.png">
<meta property="og:image:alt" content="Water Haulers Near Me - Arizona bulk water delivery directory">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{BASE}og-image.png">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="site.css">
{blocks}
</head>
<body>
<a class="skip" href="#main">Skip to main content</a>
<header class="site-header">
<div class="wrap">
<a class="brand" href="index.html">{LOGO}<span>Water Haulers Near Me</span></a>
<nav class="site-nav" aria-label="Main navigation">
<ul>
""" + "\n".join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == page else ""}>{E(t)}</a></li>' for h, t in NAV) + """
</ul>
</nav>
</div>
</header>
"""

FOOT = f"""<footer class="site-footer">
<div class="wrap">
<p><strong>Water Haulers Near Me</strong> is an independent directory run from Mesa, Maricopa County, Arizona. It is not affiliated with, endorsed by, or operated by any water hauler, water utility, county, or government agency.</p>
<p>Contact: <a href="mailto:{EMAIL}">{EMAIL}</a> · <a href="{TEL}">{PHONE}</a></p>
<nav aria-label="Footer navigation">
<ul>
""" + "\n".join(f'<li><a href="{h}">{E(t)}</a></li>' for h, t in NAV) + f"""
</ul>
</nav>
<p>Listing details come from the haulers themselves and are confirmed by phone before publishing. Always confirm price, availability, and water type directly with the hauler.</p>
</div>
</footer>
<script src="app.js" defer></script>
</body>
</html>
"""

def tel_href(p):
    d = "".join(c for c in p if c.isdigit())
    return "tel:+1" + d[-10:]

def card(h, is_example):
    cls = "card example" if is_example else "card listing"
    out = [f'<article class="{cls}" id="{E(h["id"])}">']
    if is_example:
        out.append('<p><span class="badge-example">EXAMPLE LISTING — SAMPLE ONLY</span></p>')
    out.append(f'<h3>{E(h["name"])}</h3>')
    out.append(f'<p class="meta"><strong>Service area:</strong> {E(", ".join(h["cities_served"]))} ({E(", ".join(c + " County" for c in h["counties_served"]))})</p>')
    if h.get("water_types"):
        out.append('<p class="meta"><strong>Water types:</strong> ' + " ".join(f'<span class="badge">{E(w)}</span>' for w in h["water_types"]) + "</p>")
    if h.get("details_confirmed_by_phone"):
        label = "Details confirmed by phone: " + h["details_confirmed_by_phone"] + (" (Example)" if is_example else "")
        out.append(f'<p class="meta"><span class="badge badge-status">{E(label)}</span></p>')
    if h.get("notes"):
        out.append(f'<p class="meta">{E(h["notes"])}</p>')
    if is_example:
        # Sample listing: show the placeholder number as plain text so nobody dials a fake number.
        out.append(f'<p class="btn-row">Phone: {E(h["phone"])}</p>')
    else:
        out.append(f'<p class="btn-row"><a class="call" href="{tel_href(h["phone"])}">Call {E(h["phone"])}</a></p>')
    if is_example:
        out.append('<p class="muted">Placeholder number, not a real hauler.</p>')
    if h.get("website"):
        out.append(f'<p><a href="{E(h["website"])}" rel="noopener">Visit website</a></p>')
    out.append('<p><a href="claim.html">Claim, correct, or remove this listing</a></p>')
    out.append("</article>")
    return "\n".join(out)

def field(fid, label, control, hint=None, required=False):
    req = ' <span aria-hidden="true">*</span>' if required else ""
    h = f'<span class="hint" id="{fid}-hint">{E(hint)}</span>' if hint else ""
    return f'<div class="field"><label for="{fid}">{E(label)}{req}</label>{h}{control}</div>'

WATER_OPTS = ["Potable / Cistern", "Pool &amp; Spa", "Construction / Dust", "Livestock / Ag", "Not sure"]

def water_select(fid, name):
    opts = '<option value="">Choose a water type</option>' + "".join(f"<option>{o}</option>" for o in WATER_OPTS)
    return f'<select id="{fid}" name="{name}" required>{opts}</select>'

FAQS = [
 ("What is the difference between potable and non-potable hauled water?",
  "Potable water is treated to drinking-water standards and is what you want for a home cistern or storage tank used for drinking and cooking. Non-potable water may be fine for dust control or construction, but not for drinking. Ask the hauler whether the water is potable and where it is filled."),
 ("Do Arizona water haulers need a permit to deliver drinking water?",
  "Hauled drinking water is regulated in Arizona, and county health or environmental departments commonly oversee potable water haulers. Ask any hauler for their permit details, and check with your county if you are unsure."),
 ("How much water does a delivery truck carry?",
  "It varies by company and truck. Ask the hauler for their load sizes in gallons, whether there is a minimum delivery, and how price changes with distance from the fill station."),
 ("What should I check before the truck arrives?",
  "Make sure the truck can safely reach your tank or pool: road and driveway conditions, gates, low wires, and how far the hose must run. Ask the hauler about hose length and access limits when you call."),
 ("How are listings added to this site?",
  "A hauler is listed only after we speak with them by phone and confirm their service area, phone number, and water types. We do not copy unclaimed listings from other directories, and water utilities or bottled-water stores are not listed as haulers unless they actually deliver bulk water by truck."),
]

def faq_html():
    return "\n".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in FAQS)

def faq_ld():
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQS]}

WEBSITE_LD = {"@context": "https://schema.org", "@type": "WebSite", "name": "Water Haulers Near Me", "url": BASE,
              "description": "Plain-English Arizona bulk water delivery directory built on phone-confirmed hauler listings.",
              "publisher": {"@type": "Organization", "name": "Water Haulers Near Me", "email": EMAIL, "telephone": "+1-480-270-4787"}}

def write(name, s):
    open(os.path.join(HERE, name), "w", encoding="utf-8").write(s)

QR_SECTION = """<section class="qr-share" aria-labelledby="qr-h">
<h2 id="qr-h">Scan or share</h2>
<div class="qr-row">
<div class="qr-frame"><img src="assets/waterhaulersnearme-qr.svg" width="180" height="180" alt="QR code linking to waterhaulersnearme.com"></div>
<div class="qr-text">
<p>Point your phone camera at the code to open <a href="https://waterhaulersnearme.com/">waterhaulersnearme.com</a>, or share the link with anyone who needs bulk water delivered.</p>
<p><a href="/assets/waterhaulersnearme-qr.png" download>Download print-ready QR code (PNG)</a></p>
</div>
</div>
</section>
"""

if haulers:
    listing_intro = f"<p>{len(haulers)} phone-confirmed hauler{'s' if len(haulers) != 1 else ''} listed. The sample card below shows how each listing looks.</p>"
    real = "\n".join(card(h, False) for h in haulers)
else:
    listing_intro = ('<p class="notice">No haulers are listed yet. We are signing up haulers and confirming each one by phone before it appears here. '
                     'Until then, send a water request below and we will contact you when a hauler in your area is available.</p>')
    real = ""

req_form = f"""<form id="water-request" action="https://formspree.io/f/mzegkdzy" method="POST" data-form-endpoint="https://formspree.io/f/mzegkdzy" data-mail-subject="Water delivery request - Water Haulers Near Me" novalidate>
<input type="hidden" name="_subject" value="Water Haulers Near Me — Customer Water Request">
<input type="hidden" name="form_type" value="customer_water_request">
<div class="hp" aria-hidden="true" style="display:none"><label for="req-gotcha">Leave this field empty</label><input id="req-gotcha" name="_gotcha" type="text" tabindex="-1" autocomplete="off"></div>
<p class="notice">We're signing up haulers in your area. We'll contact you when one is available.</p>
<p class="notice">For a fire or emergency, call 911. This form is not monitored around the clock.</p>
{field("req-name", "Name", '<input id="req-name" name="name" type="text" autocomplete="name" required>', required=True)}
{field("req-contact", "Phone or Email", '<input id="req-contact" name="contact" type="text" required>', "So we can reach you when a hauler is available.", required=True)}
{field("req-place", "City / ZIP Code", '<input id="req-place" name="city_or_zip" type="text" autocomplete="postal-code" required>', "For example: Apache Junction or 85120.", required=True)}
{field("req-type", "Water Type Needed", water_select("req-type", "water_type"), required=True)}
{field("req-notes", "Approximate Gallons / Notes", '<textarea id="req-notes" name="gallons_notes"></textarea>', "For example: 2,500 gallon cistern, long gravel driveway.")}
<p class="hint">Fields marked * are required. Your details are used only to connect you with a participating hauler. See our <a href="privacy.html">privacy policy</a>.</p>
<div><button class="btn btn-primary" type="submit">Send water request</button></div>
<p class="form-status" role="status" aria-live="polite"></p>
<p class="hint">Submissions go straight to <a href="mailto:{EMAIL}">{EMAIL}</a>. You can also call <a href="{TEL}">{PHONE}</a>.</p>
</form>"""

index = head("index.html", "Water Haulers Near Me | Arizona Bulk Water Delivery Directory",
  "Find Arizona bulk water haulers from phone-confirmed listings. Request water delivery for cisterns, pools, construction, or livestock anywhere in Arizona.",
  [WEBSITE_LD, faq_ld()]) + f"""
<div class="hero">
<div class="wrap">
<p class="eyebrow">Arizona bulk water delivery directory</p>
<h1>Arizona Bulk Water Haulers Near Me</h1>
<p class="lead">Water Haulers Near Me is a plain-English directory of Arizona businesses that deliver bulk water by truck to cisterns, storage tanks, pools, job sites, and ranches. Now signing up Arizona haulers. Every listing is confirmed by phone with the hauler before it goes live. We do not post unclaimed listings copied from other directories, and we do not list water utilities or bottled-water stores as haulers unless they actually deliver bulk water.</p>
<p>We are starting with the East Valley (Apache Junction and Mesa), Mohave County (Kingman and Golden Valley), Yavapai County (Prescott and the Verde Valley), and Coconino County (Flagstaff), and expanding statewide.</p>
<div class="btn-row"><a class="btn btn-primary" href="#request">Get notified when a hauler is available</a> <a class="btn btn-secondary" href="get-listed.html">Haulers: Get Listed Free</a></div>
</div>
</div>
<main id="main" class="wrap">
<section aria-labelledby="listings-h">
<h2 id="listings-h">Hauler listings</h2>
{listing_intro}
<div class="grid grid-2">
{real}
{card(example, True)}
</div>
</section>

<section aria-labelledby="request-h" id="request">
<h2 id="request-h">Request water delivery</h2>
<div class="card">
{req_form}
</div>
</section>

<section aria-labelledby="how-h">
<h2 id="how-h">How listings work</h2>
<div class="grid grid-3">
<div class="card"><h3>Phone-confirmed only</h3><p>We call each hauler to confirm the phone number, the areas they actually deliver to, and the water types they offer before listing them.</p></div>
<div class="card"><h3>Honest status labels</h3><p>Each listing shows the date its details were confirmed by phone. We do not use vague "verified" badges.</p></div>
<div class="card"><h3>Free for haulers</h3><p>Listings are free, with no pay-to-play placement. Haulers can claim, correct, or remove a listing at any time.</p></div>
</div>
</section>

<section aria-labelledby="faq-h">
<h2 id="faq-h">Arizona bulk water FAQ</h2>
{faq_html()}
</section>

<section class="cta" aria-labelledby="cta-h">
<h2 id="cta-h">Haulers: Get Listed Free</h2>
<p>Deliver bulk water in Arizona? Get a free listing with your real service area and water types, confirmed by phone so you don't get calls outside your route.</p>
<div class="btn-row"><a class="btn btn-primary" href="get-listed.html">Get listed free</a> <a class="btn btn-secondary" href="{TEL}">Call {PHONE}</a></div>
</section>
{QR_SECTION}</main>
""" + FOOT
write("index.html", index)

gl_form = f"""<form id="hauler-signup" action="https://formspree.io/f/mzegkdzy" method="POST" data-form-endpoint="https://formspree.io/f/mzegkdzy" data-mail-subject="Hauler listing request - Water Haulers Near Me" novalidate>
<input type="hidden" name="_subject" value="Water Haulers Near Me — Hauler Get Listed Request">
<input type="hidden" name="form_type" value="hauler_get_listed">
<div class="hp" aria-hidden="true" style="display:none"><label for="gl-gotcha">Leave this field empty</label><input id="gl-gotcha" name="_gotcha" type="text" tabindex="-1" autocomplete="off"></div>
{field("gl-business", "Business name", '<input id="gl-business" name="business" type="text" autocomplete="organization" required>', required=True)}
{field("gl-contact", "Your name", '<input id="gl-contact" name="contact_name" type="text" autocomplete="name" required>', required=True)}
{field("gl-phone", "Business phone", '<input id="gl-phone" name="phone" type="tel" autocomplete="tel" required>', required=True)}
{field("gl-email", "Email", '<input id="gl-email" name="email" type="email" autocomplete="email">')}
{field("gl-area", "Areas you actually deliver to", '<textarea id="gl-area" name="service_area" required></textarea>', "List cities, counties, or ZIP codes on your route.", required=True)}
{field("gl-types", "Water types you deliver", '<input id="gl-types" name="water_types" type="text">', "For example: potable / cistern, pool fills, construction / dust, livestock.")}
{field("gl-web", "Website (if any)", '<input id="gl-web" name="website" type="url" autocomplete="url">')}
<p class="hint">Fields marked * are required.</p>
<div><button class="btn btn-primary" type="submit">Submit your hauling business</button></div>
<p class="form-status" role="status" aria-live="polite"></p>
<p class="hint">Submissions go straight to <a href="mailto:{EMAIL}">{EMAIL}</a>. You can also call <a href="{TEL}">{PHONE}</a>.</p>
</form>"""

getlisted = head("get-listed.html", "Haulers: Get Listed Free | Water Haulers Near Me",
  "Arizona bulk water haulers can get a free listing. We confirm your service area and water types by phone, with no pay-to-play placement.",
  [WEBSITE_LD]) + f"""
<main id="main" class="wrap">
<h1>Haulers: Get Listed Free</h1>
<p class="lead">If you deliver bulk water by truck in Arizona, you can be listed here for free.</p>
<section aria-labelledby="how-h">
<h2 id="how-h">How it works</h2>
<ol>
<li><strong>Free listing.</strong> There is no charge to be listed and no paid placement. Listings are not ranked by who pays.</li>
<li><strong>We call you.</strong> Before your listing goes live, we confirm your business name, phone number, the areas you actually deliver to, and the water types you offer.</li>
<li><strong>Fewer junk calls.</strong> Because we list your real service area, customers outside your route are less likely to call you.</li>
<li><strong>Clear date.</strong> Your listing shows a "Details confirmed by phone" date, so customers know when it was last checked.</li>
<li><strong>Change it anytime.</strong> You can update or remove your listing whenever you like.</li>
</ol>
</section>
<section aria-labelledby="form-h">
<h2 id="form-h">Submit Your Hauling Business</h2>
<div class="card">
{gl_form}
</div>
</section>
<section aria-labelledby="direct-h">
<h2 id="direct-h">Prefer to call or email?</h2>
<ul class="contact-list">
<li>Phone: <a href="{TEL}">{PHONE}</a></li>
<li>Email: <a href="mailto:{EMAIL}?subject=Hauler%20listing%20request">{EMAIL}</a></li>
</ul>
</section>
{QR_SECTION}</main>
""" + FOOT
write("get-listed.html", getlisted)

claim_form = f"""<form id="claim-form" action="https://formspree.io/f/mzegkdzy" method="POST" data-form-endpoint="https://formspree.io/f/mzegkdzy" data-mail-subject="Claim, correct, or remove a listing - Water Haulers Near Me" novalidate>
<input type="hidden" name="_subject" value="Water Haulers Near Me — Claim / Correct / Remove Listing">
<input type="hidden" name="form_type" value="claim_correct_remove">
<div class="hp" aria-hidden="true" style="display:none"><label for="cl-gotcha">Leave this field empty</label><input id="cl-gotcha" name="_gotcha" type="text" tabindex="-1" autocomplete="off"></div>
{field("cl-business", "Business name on the listing", '<input id="cl-business" name="business" type="text" autocomplete="organization" required>', required=True)}
{field("cl-action", "What would you like us to do?", '<select id="cl-action" name="request" required><option value="">Choose one</option><option>Claim this listing</option><option>Correct this listing</option><option>Remove this listing</option></select>', required=True)}
{field("cl-name", "Your name", '<input id="cl-name" name="contact_name" type="text" autocomplete="name" required>', required=True)}
{field("cl-contact", "Phone or Email", '<input id="cl-contact" name="contact" type="text" required>', "So we can confirm the request with you.", required=True)}
{field("cl-details", "Details", '<textarea id="cl-details" name="details"></textarea>', "Tell us what should change, or anything that helps us confirm you represent the business.")}
<p class="hint">Fields marked * are required.</p>
<div><button class="btn btn-primary" type="submit">Send request</button></div>
<p class="form-status" role="status" aria-live="polite"></p>
<p class="hint">Submissions go straight to <a href="mailto:{EMAIL}">{EMAIL}</a>. You can also call <a href="{TEL}">{PHONE}</a>.</p>
</form>"""

claim = head("claim.html", "Claim, Correct, or Remove a Listing | Water Haulers Near Me",
  "Water haulers can claim, correct, or remove a Water Haulers Near Me listing. Removal requests are handled promptly and free of charge.",
  [WEBSITE_LD]) + f"""
<main id="main" class="wrap">
<h1>Claim, Correct, or Remove This Listing</h1>
<p class="lead">If your business is listed on Water Haulers Near Me, you control how it appears. You can claim the listing, ask us to correct any detail, or ask us to remove it. Removal requests are free and handled promptly, and you do not need to give a reason.</p>
<section aria-labelledby="form-h">
<h2 id="form-h">Send a request</h2>
<div class="card">
{claim_form}
</div>
</section>
<section aria-labelledby="direct-h">
<h2 id="direct-h">Or contact us directly</h2>
<ul class="contact-list">
<li>Email: <a href="mailto:{EMAIL}?subject=Claim%2C%20correct%2C%20or%20remove%20a%20listing">{EMAIL}</a></li>
<li>Phone: <a href="{TEL}">{PHONE}</a></li>
</ul>
</section>
</main>
""" + FOOT
write("claim.html", claim)

privacy = head("privacy.html", "Privacy Policy | Water Haulers Near Me",
  "Plain-English privacy policy for Water Haulers Near Me: no tracking cookies, no selling phone numbers, and request details used only to connect you with a hauler.",
  [WEBSITE_LD]) + f"""
<main id="main" class="wrap">
<h1>Privacy Policy</h1>
<p class="lead">This policy explains in plain English what happens to information you share with Water Haulers Near Me.</p>
<section aria-labelledby="p1"><h2 id="p1">No tracking cookies</h2><p>This website does not use tracking cookies, advertising trackers, or analytics that follow you around the web.</p></section>
<section aria-labelledby="p2"><h2 id="p2">We do not sell your information</h2><p>We do not sell, rent, or trade phone numbers, email addresses, or request details to lead brokers or anyone else.</p></section>
<section aria-labelledby="p3"><h2 id="p3">How request details are used</h2><p>If you send a water request, we use your name, contact details, location, and notes only to connect you with a participating hauler in your area. We do not use them for marketing.</p></section>
<section aria-labelledby="p4"><h2 id="p4">Forms and email</h2><p>When you submit a form on this site, it is sent through Formspree, a form-processing service, and delivered to {EMAIL}. Formspree handles the submission under its own privacy policy. If you email us directly, your email provider handles that message under its own privacy policy.</p></section>
<section aria-labelledby="p5"><h2 id="p5">Deleting your information</h2><p>To delete any message you sent us, email <a href="mailto:{EMAIL}?subject=Delete%20my%20information">{EMAIL}</a> or call <a href="{TEL}">{PHONE}</a>, and we will remove it.</p></section>
<section aria-labelledby="p6"><h2 id="p6">Hauler listings</h2><p>Hauler listings show business contact details that the hauler has confirmed for publication. A hauler can ask us to correct or remove a listing at any time on the <a href="claim.html">claim, correct, or remove</a> page.</p></section>
</main>
""" + FOOT
write("privacy.html", privacy)

contact = head("contact.html", "Contact Water Haulers Near Me | Arizona Water Delivery",
  f"Contact Water Haulers Near Me by email at {EMAIL} or by phone at (480) 270-4787. Based in Mesa, Maricopa County, Arizona.",
  [WEBSITE_LD]) + f"""
<main id="main" class="wrap">
<h1>Contact Water Haulers Near Me</h1>
<p class="lead">Questions, water requests, or listing changes? Reach us by email or phone.</p>
<section aria-labelledby="c1">
<h2 id="c1">Contact details</h2>
<ul class="contact-list">
<li>Email: <a href="mailto:{EMAIL}">{EMAIL}</a></li>
<li>Phone: <a href="{TEL}">{PHONE}</a></li>
<li>Location: Mesa, Maricopa County, Arizona</li>
</ul>
</section>
<section aria-labelledby="c2">
<h2 id="c2">Haulers</h2>
<ul class="contact-list">
<li><a href="get-listed.html">Haulers: Get Listed Free</a></li>
<li><a href="claim.html">Claim, correct, or remove a listing</a></li>
</ul>
</section>
<section aria-labelledby="c3">
<h2 id="c3">Non-affiliation disclaimer</h2>
<p>Water Haulers Near Me is an independent directory. It is not affiliated with, endorsed by, or operated by any water hauler, water utility, county, or government agency. Listing a business is not a recommendation or guarantee of its services. Always confirm price, availability, permits, and water type directly with the hauler.</p>
</section>
{QR_SECTION}</main>
""" + FOOT
write("contact.html", contact)
print("built; real haulers:", len(haulers))
