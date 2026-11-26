"""One-off SEO pass: titles, descriptions, social cards, structured data, form fallbacks, skip link."""
import os, re, json, html as H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://www.gulfcoastcharm.com/"

META = {
    "index.html": ("Gulfcoast Charm | St. Pete Beach House with a Private Volleyball Court",
                   "Remodeled waterfront home for 8 with a private pro sand volleyball court, 4 minutes from St. Pete Beach. Pet friendly. Book direct, no platform fees.",
                   "images/court-corner.jpeg"),
    "stay.html": ("The House: 3BR Vacation Rental Near St. Pete Beach | Gulfcoast Charm",
                  "Tour the 3-bedroom, 2-bath waterfront rental in South Pasadena, FL: sleeps 8, private sand volleyball court, dock, parking for 8 cars. Check dates and book direct.",
                  "images/living-room.jpg"),
    "play.html": ("Private Sand Volleyball Court Rental, St. Petersburg FL | Gulfcoast Charm",
                  "Rent a private, tournament-grade sand volleyball court near St. Pete Beach by the hour. Padded posts, pro net, deep sand, courtside lounge. Request court time.",
                  "images/court-post.jpeg"),
    "celebrations.html": ("Group Rental for Teams, Bachelorettes and Reunions | Gulfcoast Charm",
                          "A St. Pete house for eight with its own pro sand court: built for volleyball team weekends, bachelorette trips, reunions and milestone birthdays near the Gulf.",
                          "images/dining-2.jpg"),
    "guide.html": ("St. Pete Beach Local Guide: Beaches, Food, Things to Do | Gulfcoast Charm",
                   "The hosts' guide to St. Pete Beach, Gulfport, Pass-a-Grille and downtown St. Pete: beaches, restaurants, volleyball courts and essentials, with drive times.",
                   "images/bay-kayaks.jpg"),
}
CRUMB = {"stay.html": "The House", "play.html": "The Court", "celebrations.html": "Gather", "guide.html": "Local Guide"}
FORM_IDS = {"stay": "xjywewgr", "court": "xbgoaodg", "gather": "xjywewgr"}

RENTAL = {
    "@context": "https://schema.org", "@type": "VacationRental", "@id": SITE + "#rental",
    "name": "Gulfcoast Charm",
    "description": "Newly remodeled 3-bedroom, 2-bath waterfront vacation home for eight in South Pasadena, Florida, with a private professional sand volleyball court and a dock on Bear Creek, four minutes from St. Pete Beach.",
    "url": SITE,
    "image": [SITE + "images/" + n for n in ["court-corner.jpeg", "living-room.jpg", "kitchen.jpg", "dining-1.jpg", "bedroom-1.jpg", "bath-shower.jpg", "dock-creek.jpeg", "courtside-chairs.jpeg"]],
    "address": {"@type": "PostalAddress", "addressLocality": "South Pasadena", "addressRegion": "FL", "postalCode": "33707", "addressCountry": "US"},
    "priceRange": "$263 to $309 per night",
    "checkinTime": "16:00", "checkoutTime": "10:00", "petsAllowed": True,
    "containsPlace": {"@type": "Accommodation", "additionalType": "EntirePlace",
                      "occupancy": {"@type": "QuantitativeValue", "value": 8},
                      "numberOfBedrooms": 3, "numberOfBathroomsTotal": 2, "petsAllowed": True,
                      "bed": [{"@type": "BedDetails", "typeOfBed": "Queen sofa bed", "numberOfBeds": 1}],
                      "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": n, "value": True} for n in
                                         ["Private sand volleyball court", "Waterfront dock", "Free parking for 8 to 10 vehicles", "Full kitchen", "Wifi", "Air conditioning", "TV", "Pets allowed", "Arcade cabinet", "Beach chairs and umbrellas"]]},
}
SITE_LD = {"@context": "https://schema.org", "@type": "WebSite", "name": "Gulfcoast Charm", "url": SITE}
COURT = {
    "@context": "https://schema.org", "@type": "Service", "name": "Private sand volleyball court rental",
    "serviceType": "Sports court rental", "url": SITE + "play.html",
    "description": "Hourly rental of a private, tournament-grade sand volleyball court in South Pasadena, Florida, for practices, private games, small clinics and team socials.",
    "provider": {"@type": "LocalBusiness", "name": "Gulfcoast Charm", "url": SITE, "image": SITE + "images/court-corner.jpeg",
                 "address": {"@type": "PostalAddress", "addressLocality": "South Pasadena", "addressRegion": "FL", "postalCode": "33707", "addressCountry": "US"}},
    "areaServed": ["St. Petersburg, FL", "St. Pete Beach, FL", "Gulfport, FL", "Treasure Island, FL", "South Pasadena, FL"],
}


def ld(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, indent=2, ensure_ascii=False) + "\n</script>"


def strip_tags(s):
    return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", "", s))).strip()


for page, (title, desc, img) in META.items():
    p = os.path.join(ROOT, page)
    s = open(p, encoding="utf-8").read()
    url = SITE if page == "index.html" else SITE + page

    s = re.sub(r"<title>.*?</title>", "<title>" + title.replace("&", "&amp;") + "</title>", s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % desc, s, count=1)
    # drop old social tags and JSON-LD, then write one consistent block
    s = re.sub(r'\n<meta property="og:[^>]*>', "", s)
    s = re.sub(r'\n<meta name="twitter:[^>]*>', "", s)
    s = re.sub(r'\n<script type="application/ld\+json">.*?</script>', "", s, flags=re.S)
    social = "\n".join([
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="Gulfcoast Charm">',
        '<meta property="og:title" content="%s">' % title.replace("&", "&amp;"),
        '<meta property="og:description" content="%s">' % desc,
        '<meta property="og:url" content="%s">' % url,
        '<meta property="og:image" content="%s">' % (SITE + img),
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="theme-color" content="#152B28">',
    ])
    blocks = []
    if page == "index.html":
        blocks += [ld(RENTAL), ld(SITE_LD)]
    else:
        blocks.append(ld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": CRUMB[page], "item": url}]}))
    if page == "stay.html":
        blocks.append(ld(RENTAL))
        faqs = re.findall(r"<details><summary>(.*?)</summary><div class=\"a\">(.*?)</div></details>", s, flags=re.S)
        blocks.append(ld({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": strip_tags(q), "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}} for q, a in faqs]}))
    if page == "play.html":
        blocks.append(ld(COURT))
    s = re.sub(r'(<link rel="canonical"[^>]*>)', lambda m: m.group(1) + "\n" + social, s, count=1)
    s = s.replace("</head>", "\n".join(blocks) + "\n</head>", 1)

    # forms work even if the script fails to load
    for key, fid in FORM_IDS.items():
        s = re.sub(r'(data-form="%s" method="POST" action="https://formspree.io/f/)YOUR_FORM_ID' % key, r"\g<1>" + fid, s)

    # skip link + main landmark target
    if 'class="skip"' not in s:
        s = s.replace("<body>\n", '<body>\n<a class="skip" href="#main">Skip to content</a>\n', 1)
        s = s.replace('<section class="hero', '<section id="main" class="hero', 1)
    open(p, "w", encoding="utf-8").write(s)
    print("%-20s title %d  desc %d  ld blocks %d" % (page, len(title), len(desc), len(blocks)))

# sitemap with lastmod
import datetime
today = datetime.date.today().isoformat()
rows = [("", "1.0"), ("stay.html", "0.9"), ("play.html", "0.8"), ("celebrations.html", "0.8"), ("guide.html", "0.7")]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
for path, pr in rows:
    sm += "  <url><loc>%s%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>\n" % (SITE, path, today, pr)
open(os.path.join(ROOT, "sitemap.xml"), "w").write(sm + "</urlset>\n")
open(os.path.join(ROOT, "robots.txt"), "w").write(
    "User-agent: *\nAllow: /\nDisallow: /docs/\nDisallow: /source-photos/\nDisallow: /tools/\n\nSitemap: %ssitemap.xml\n" % SITE)
