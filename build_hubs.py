#!/usr/bin/env python3
"""Build topic hub pages under /guides/ from the posts in blog/.

Run from the repo root after publishing new posts:  python3 build_hubs.py
Rewrites guides/index.html and guides/<hub>/index.html, adds a
"More <topic> guides" link to each post's footer, and keeps sitemap.xml
entries for the hubs. Safe to re-run.
"""
import glob, html, json, os, re, datetime

SITE = "https://gcci.io"
TODAY = datetime.date.today().isoformat()

# Order matters: first matching hub wins.
HUBS = [
    {
        "slug": "sextortion-and-image-abuse",
        "name": "Sextortion & intimate image abuse",
        "short": "Sextortion & image abuse",
        "title": "Sextortion and intimate image abuse help",
        "desc": "Someone is threatening to share private photos, or already has. Calm, practical guides on stopping the spread, reporting, and protecting yourself.",
        "cats": ["Sextortion", "Image abuse"],
        "kw": r"sextortion|private-photos|nude|intimate|video-of-me|webcam",
        "intro": [
            "If someone is threatening to share intimate images of you, or has already posted them, the most important thing to know is that this is not your fault and it is a crime in most places. Threats like these are usually made by people running the same script on many victims at once, and paying rarely makes them stop.",
            "The first steps are the same in almost every case: stop replying, do not pay, and save the evidence (screenshots of the profile, the messages, usernames, and any payment details they asked for) before you block. Then work on stopping the spread. <a href=\"https://stopncii.org/\" target=\"_blank\" rel=\"noopener\">StopNCII.org</a> helps adults keep images off participating platforms by creating a digital fingerprint on your own device, so the photo is never uploaded. If you were under 18 when the image was taken, <a href=\"https://takeitdown.ncmec.org/\" target=\"_blank\" rel=\"noopener\">Take It Down</a> from NCMEC does the same.",
            "Report the account to the platform, and report the threat to the FBI at <a href=\"https://www.ic3.gov/\" target=\"_blank\" rel=\"noopener\">IC3.gov</a>. The guides below walk through specific situations, from scam-style sextortion to an ex who posted photos and AI-generated fakes.",
        ],
    },
    {
        "slug": "crypto-scams",
        "name": "Crypto scams",
        "short": "Crypto scams",
        "title": "Crypto scam help: report, trace, and recover",
        "desc": "Lost money to a crypto scam? Plain-language guides on reporting, tracing funds, avoiding recovery scams, and what recovery is realistic.",
        "cats": ["Crypto fraud", "Investment fraud"],
        "kw": r"crypto|bitcoin|pig-butchering|wallet|seed-phrase|coinbase|whatsapp-stock|task-scam|investment",
        "intro": [
            "Crypto scams move fast, and the money usually moves faster. Most of them follow a few patterns: a fake investment platform that shows big gains but won't let you withdraw, a romance or &ldquo;wrong number&rdquo; contact who slowly steers you into investing, a fake support agent, or a site that drains your wallet once you connect it.",
            "What helps most in the first hours: stop sending money, write down every wallet address and transaction ID, take screenshots of the platform and the conversations, and report to the exchange you sent from and to the FBI at <a href=\"https://www.ic3.gov/\" target=\"_blank\" rel=\"noopener\">IC3.gov</a>. Blockchain transactions are public, so funds can often be traced, even though getting them back depends on where they end up.",
            "Be very careful of anyone who contacts you offering to recover your crypto for a fee. Recovery scams target people who were just scammed. The guides below cover tracing, reporting, realistic recovery odds, and how each common scam works.",
        ],
    },
    {
        "slug": "online-harassment-and-stalking",
        "name": "Online harassment & stalking",
        "short": "Harassment & stalking",
        "title": "Online harassment and stalking help",
        "desc": "Harassment, doxxing, threats, tracking, or someone who won't stop making new accounts. Practical steps, evidence, police reports, and protective orders.",
        "cats": ["Online harassment", "Harassment", "Digital abuse", "Privacy"],
        "kw": r"harass|doxx|stalk|threat|swatted|restraining|airtag|tracking|hidden-camera|smart-home|partner|deliveries|phone-number-in-fake-ads|posting-lies|mass-reporting|cyberbull|police-report|remove-personal-info",
        "intro": [
            "Online harassment can feel endless, especially when the person keeps coming back under new accounts or starts involving your family, your employer, or your home address. You do not have to just absorb it, and you are not overreacting by taking it seriously.",
            "Three things make the biggest difference. Keep a clean record: screenshots with dates, profile links, and a simple timeline. Reduce what they can reach: lock down privacy settings, remove your details from people-search sites, and check your phone and car for tracking. And use the formal routes: platform reports, a police report, and in many states a protective order that covers online contact.",
            "If you are ever in immediate danger, call 911. The guides below cover specific situations, from doxxing and threats to stalkerware, AirTags, and harassment that spills into your workplace.",
        ],
    },
    {
        "slug": "identity-theft",
        "name": "Identity theft",
        "short": "Identity theft",
        "title": "Identity theft help: what to do and in what order",
        "desc": "Someone used your name, SSN, or ID. Step-by-step guides on freezing credit, disputing accounts, tax and benefits fraud, and protecting your family.",
        "cats": ["Identity theft", "Card fraud", "Wire fraud"],
        "kw": r"identity|ssn|freeze-your-credit|accounts-in-my-name|tax-return|unemployment|home-title|change-of-address|data-breach|id-to-scammer|buy-now-pay-later|direct-deposit|unauthorized-charges|apple-pay|washed|fake-check|deduct-scam",
        "intro": [
            "Identity theft is stressful because it shows up in pieces: a credit alert, a bill for something you never bought, a tax return rejected because one was already filed in your name. The good news is that most of it can be untangled, and the steps are well established.",
            "Start with the things that stop new damage. Freeze your credit with all three bureaus (Equifax, Experian, and TransUnion), which is free. Report it at <a href=\"https://www.identitytheft.gov/\" target=\"_blank\" rel=\"noopener\">IdentityTheft.gov</a>, the FTC's site, which builds a recovery plan and an identity theft report you can use with banks and creditors. Then contact each company where a fraudulent account or charge appeared.",
            "The guides below cover specific kinds of identity theft, including tax and unemployment fraud, medical identity theft, children's and deceased relatives' identities, and what to do if you sent your ID to a scammer.",
        ],
    },
    {
        "slug": "hacked-accounts",
        "name": "Hacked accounts",
        "short": "Hacked accounts",
        "title": "Hacked account help: get back in and lock it down",
        "desc": "Your email, phone, social media, bank, or Apple account was hacked. How to recover it, secure it, and stop the hacker from getting back in.",
        "cats": ["Account takeover", "Phishing", "Malware alert", "Tech support scam"],
        "kw": r"hacked|phishing|verification-code|sim-swap|remote-access|phone-stolen|email-bombing|captcha|google-voice|virus-popup|qr-code",
        "intro": [
            "When an account is taken over, the order you do things in matters. Start with your email account, because it is usually the key to resetting everything else. Then your phone number, then banking, then social media.",
            "For each account, use the platform's official recovery page (never a link from a message), change the password to one you have not used elsewhere, turn on two-step verification with an authenticator app where you can, and sign out all other sessions. Check for changes the hacker may have made to keep access, such as forwarding rules, recovery emails, or new devices.",
            "If you clicked a link, entered a code, or let someone connect to your computer, the guides below walk through exactly what to check. Avoid anyone online offering to &ldquo;hack back&rdquo; your account for a fee. That is a scam of its own.",
        ],
    },
    {
        "slug": "impersonation-and-catfishing",
        "name": "Impersonation & catfishing",
        "short": "Impersonation & catfishing",
        "title": "Impersonation and catfishing help",
        "desc": "Someone is pretending to be you, using your photos, or copying your business. How to get fake profiles and sites removed and find out who is behind them.",
        "cats": ["Impersonation"],
        "kw": r"impersonat|catfish|fake-website-copying|gofundme|spoofing-my-email|fake-negative-reviews|business-profile|find-a-scammers-identity|romance-scammer-is-using-ai",
        "intro": [
            "Finding a fake profile with your name or face on it is unsettling, and it can damage your relationships and your reputation quickly. Most platforms have a dedicated impersonation report form that works faster than a general report, especially when you can show ID or a link to your real profile.",
            "Before you report, save the evidence: the profile link, screenshots of the profile and posts, and messages from anyone who was contacted by the fake. Then report it on the platform, warn your contacts through your real account, and keep a record of every report you file.",
            "When fake accounts keep coming back, or someone is using your identity to scam others, it can help to find out who is behind them. The guides below cover fake social media profiles, stolen photos, spoofed email, fake fundraisers, and businesses being copied or attacked with fake reviews.",
        ],
    },
    {
        "slug": "imposter-calls-and-texts",
        "name": "Imposter calls & texts",
        "short": "Imposter calls & texts",
        "title": "Is this call or text a scam? Imposter scam guides",
        "desc": "Calls and texts pretending to be the IRS, police, your bank, Amazon, or family. How to tell if it is real, and what to do if you already responded.",
        "cats": ["Text &amp; message scams", "Phone scams"],
        "kw": r"call|text|irs|social-security|jury-duty|grandchild|fbi|toll|package|fraud-alert|medicare|utility|car-warranty|debt-collector|ftc-refund|phantom-hacker|wrong-number|invited|voice-cloning|lost-phone|robocall|spoofing|prize|lottery|copyright|geek-squad|paypal-invoice|vote-for",
        "intro": [
            "Imposter scams work by borrowing someone else&rsquo;s authority or urgency: a government agency, your bank&rsquo;s fraud department, a delivery company, or a family member in trouble. The details change constantly, but the tells stay the same: pressure to act right now, a request to keep it secret, and a payment method that is hard to reverse, like gift cards, crypto, wire transfers, or payment apps.",
            "The safest habit is simple: hang up or stop replying, then contact the organization yourself using a number or website you already know is real. Real agencies and banks will not be bothered that you checked.",
            "If you already paid or shared information, act quickly. Call your bank or the payment app, change any passwords you gave out, and report it at <a href=\"https://reportfraud.ftc.gov/\" target=\"_blank\" rel=\"noopener\">ReportFraud.ftc.gov</a>. The guides below cover the most common calls, texts, and emails one by one.",
        ],
    },
    {
        "slug": "money-and-shopping-scams",
        "name": "Money, payment & shopping scams",
        "short": "Payment & shopping scams",
        "title": "Sent money to a scammer? Payment and shopping scam help",
        "desc": "Paid by Zelle, Venmo, Cash App, PayPal, wire, or gift card and it was a scam. What you can still try, plus guides on job, rental, romance, and shopping scams.",
        "cats": None,
        "kw": r".",
        "intro": [
            "If you sent money to someone who turned out to be a scammer, the most important thing is speed. Contact your bank, card issuer, or the payment app right away, say plainly that you were scammed, and ask what can be stopped, recalled, or disputed. Card payments have the strongest protections; payment apps, wires, and gift cards are harder, but not always hopeless.",
            "Save everything first: receipts, transaction IDs, usernames, profile links, and the conversation. Then report it to the platform where you met the person and to the FTC at <a href=\"https://reportfraud.ftc.gov/\" target=\"_blank\" rel=\"noopener\">ReportFraud.ftc.gov</a>, or the FBI at <a href=\"https://www.ic3.gov/\" target=\"_blank\" rel=\"noopener\">IC3.gov</a> for larger losses.",
            "The guides below cover each payment method and the most common scams, including fake job offers, rental and puppy deposits, romance scams, fake online stores, and what to do if a scammer used your account to move money.",
        ],
    },
]


PODCAST_URL = "https://podcasts.apple.com/us/podcast/rexxfield-investigates/id1881674780"
LISTEN = {'sextortion-and-image-abuse': ['How to Talk to Kids About Sextortion', 'Trapped Online: The Reality of Sextortion'], 'crypto-scams': ['Scams, Psychology, and Survival: Inside the Minds of Victims and Scammers', 'Why Scam Victims Refuse to Report the Crime'], 'online-harassment-and-stalking': ['Behind the Screen: How Rexxfield Tracks Anonymous Harassers, Online Scammers, and Sextortion'], 'impersonation-and-catfishing': ['Behind the Screen: How Rexxfield Tracks Anonymous Harassers, Online Scammers, and Sextortion'], 'imposter-calls-and-texts': ['Scams Aren’t an Intelligence Test: Stop, Step Out, and Verify with Beth Andress'], 'money-and-shopping-scams': ['Why Scam Victims Refuse to Report the Crime', 'How Banks, Law Enforcement & Threat Intel Teams Fight Modern Scams']}


def esc(s):
    return html.escape(html.unescape(s), quote=True)


def read_posts():
    posts = []
    for f in sorted(glob.glob("blog/*/index.html")):
        slug = f.split("/")[1]
        if slug == "welcome":
            continue
        s = open(f, encoding="utf-8").read()
        t = re.search(r'property="og:title" content="([^"]*)"', s)
        d = re.search(r'name="description" content="([^"]*)"', s)
        dt = re.search(r'"datePublished":"([^"]*)"', s)
        cat = re.search(r'<div class="post-meta">[^<]*&middot; ([^<]*)</div>', s)
        posts.append({"slug": slug, "file": f, "title": t.group(1) if t else slug,
                      "desc": d.group(1) if d else "", "date": dt.group(1) if dt else "",
                      "cat": cat.group(1).strip() if cat else ""})
    return posts


OVERRIDES = {
    "can-i-deduct-scam-losses-on-my-taxes": "money-and-shopping-scams",
    "real-estate-wire-fraud-what-to-do": "money-and-shopping-scams",
    "deposited-a-fake-check-scam": "money-and-shopping-scams",
    "mailed-check-stolen-and-washed": "money-and-shopping-scams",
    "how-to-find-a-scammers-identity": "impersonation-and-catfishing",
    "fake-negative-reviews-on-my-business": "impersonation-and-catfishing",
    "how-to-tell-if-a-romance-scammer-is-using-ai": "money-and-shopping-scams",
    "preserve-evidence": "online-harassment-and-stalking",
}


def assign(p):
    if p["slug"] in OVERRIDES:
        return next(h for h in HUBS if h["slug"] == OVERRIDES[p["slug"]])
    for h in HUBS:
        if h["cats"] and p["cat"] in h["cats"]:
            return h
    for h in HUBS:
        if re.search(h["kw"], p["slug"]):
            return h
    return HUBS[-1]


def page_shell(template, title, desc, url, h1, body, ld):
    s = template
    s = re.sub(r"<title>.*?</title>", f"<title>{esc(title)} | GCCI</title>", s, count=1)
    for pat in [r'(name="description" content=")[^"]*', r'(property="og:description" content=")[^"]*',
                r'(name="twitter:description" content=")[^"]*']:
        s = re.sub(pat, lambda m: m.group(1) + esc(desc), s, count=1)
    for pat in [r'(property="og:title" content=")[^"]*', r'(name="twitter:title" content=")[^"]*']:
        s = re.sub(pat, lambda m: m.group(1) + esc(title), s, count=1)
    s = re.sub(r'(rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, s, count=1)
    s = re.sub(r'(property="og:url" content=")[^"]*', lambda m: m.group(1) + url, s, count=1)
    s = s.replace('<meta property="og:type" content="article" />', '<meta property="og:type" content="website" />')
    s = re.sub(r'<script type="application/ld\+json">.*?</script>',
               lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(",", ":")) + "</script>", s, count=1, flags=re.S)
    css = ("\n    .hub-list{display:grid;gap:12px;margin:18px 0 30px}"
           "\n    .hub-card{display:block;text-decoration:none;color:inherit;padding:16px 18px;border:1px solid var(--line);border-radius:var(--radius-sm);background:rgba(255,255,255,.025);transition:border-color .15s,background .15s}"
           "\n    .hub-card:hover{border-color:rgba(214,161,74,.45);background:rgba(214,161,74,.05)}"
           "\n    .hub-card strong{display:block;color:var(--text);font-size:17px;line-height:1.35;margin-bottom:4px}"
           "\n    .hub-card span{display:block;color:var(--muted);font-size:15px;line-height:1.5}"
           "\n    .crumbs{color:var(--quiet);font-size:14px;margin-bottom:24px}.crumbs a{color:var(--quiet);text-decoration:none}.crumbs a:hover{color:var(--accent)}\n  </style>")
    s = s.replace("\n  </style>", css, 1)
    a = s.index('<div class="container">', s.index("<article>")) + len('<div class="container">')
    b = s.index('<div class="post-footer-nav">')
    s = s[:a] + "\n" + body + "\n        " + s[b:]
    s = re.sub(r'<div class="post-footer-nav">.*?</div>',
               '<div class="post-footer-nav">\n          <a href="/guides/">&larr; All topics</a>\n          <a href="/blog/">All guides &rarr;</a>\n        </div>', s, count=1, flags=re.S)
    return s


def card(p):
    return (f'          <a class="hub-card" href="/blog/{p["slug"]}/"><strong>{p["title"]}</strong>'
            f'<span>{p["desc"]}</span></a>')


def main():
    template = open("blog/is-that-ftc-refund-call-a-scam/index.html", encoding="utf-8").read()
    posts = read_posts()
    groups = {h["slug"]: [] for h in HUBS}
    for p in posts:
        h = assign(p)
        p["hub"] = h
        groups[h["slug"]].append(p)
    for h in HUBS:
        items = sorted(groups[h["slug"]], key=lambda p: p["date"], reverse=True)
        url = f"{SITE}/guides/{h['slug']}/"
        intro = "\n".join(f"        <p>{x}</p>" for x in h["intro"])
        eps = LISTEN.get(h["slug"], [])
        listen_html = ""
        if eps:
            li = "\n".join(f'          <li><a href="{PODCAST_URL}" target="_blank" rel="noopener">{html.escape(e)}</a></li>' for e in eps)
            listen_html = f"""        <h2>Related listening</h2>
        <p>Episodes of <em>Rexxfield Investigates</em>, the podcast from the investigation firm GCCI works alongside:</p>
        <ul>
{li}
        </ul>

"""
        others = " &middot; ".join(f'<a href="/guides/{o["slug"]}/">{o["short"]}</a>' for o in HUBS if o is not h)
        body = f'''        <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> &rsaquo; <a href="/guides/">Guides</a> &rsaquo; {h["short"]}</nav>
        <div class="post-meta">Topic guide &middot; {len(items)} guides</div>
        <h1>{h["name"]}</h1>
        <p class="byline" style="color:#948b81;font-size:14px;margin:-6px 0 22px">By <a href="/about">Gus &amp; Co. Cyber Investigations</a></p>
{intro}

        <h2>All {h["short"].lower()} guides</h2>
        <div class="hub-list">
{chr(10).join(card(p) for p in items)}
        </div>

{listen_html}        <h2>Need more than a guide?</h2>
        <p>If your situation doesn&rsquo;t fit neatly into one of these, or you need to know who is behind an account, <a href="/investigation-help">see how our flat-fee investigation help works</a>, or text <a href="sms:+13049065142">(304) 906-5142</a>. No judgment, and nothing is shared without your say.</p>

        <p style="color:var(--quiet);font-size:15px">Other topics: {others}</p>'''
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "CollectionPage", "name": h["title"], "description": html.unescape(h["desc"]), "url": url,
             "isPartOf": {"@type": "WebSite", "name": "GCCI", "url": SITE + "/"},
             "author": {"@type": "Organization", "name": "Gus & Co. Cyber Investigations", "url": SITE + "/about"},
             "mainEntity": {"@type": "ItemList", "itemListElement": [
                 {"@type": "ListItem", "position": i + 1, "url": f"{SITE}/blog/{p['slug']}/", "name": html.unescape(p["title"])}
                 for i, p in enumerate(items)]}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "Guides", "item": SITE + "/guides/"},
                {"@type": "ListItem", "position": 3, "name": html.unescape(h["short"]), "item": url}]}]}
        os.makedirs(f"guides/{h['slug']}", exist_ok=True)
        open(f"guides/{h['slug']}/index.html", "w", encoding="utf-8").write(
            page_shell(template, h["title"], h["desc"], url, h["name"], body, ld))

    # guides index
    url = SITE + "/guides/"
    cards = "\n".join(
        f'          <a class="hub-card" href="/guides/{h["slug"]}/"><strong>{h["name"]} ({len(groups[h["slug"]])})</strong><span>{h["desc"]}</span></a>'
        for h in HUBS)
    body = f'''        <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> &rsaquo; Guides</nav>
        <div class="post-meta">Cybercrime help by topic</div>
        <h1>Cybercrime help guides, by topic</h1>
        <p class="byline" style="color:#948b81;font-size:14px;margin:-6px 0 22px">By <a href="/about">Gus &amp; Co. Cyber Investigations</a></p>
        <p>Every guide here is free, private, and written for the person it is happening to. Pick the topic closest to your situation. Each topic page starts with the first steps that matter most, then lists every guide we have on it.</p>
        <div class="hub-list">
{cards}
        </div>
        <p>Not sure which fits? Start with <a href="/blog/preserve-evidence/">how to save evidence the right way</a>, which applies to almost every situation, or <a href="/#wizard">use the step finder on our homepage</a>.</p>'''
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Cybercrime help guides by topic",
          "url": url, "isPartOf": {"@type": "WebSite", "name": "GCCI", "url": SITE + "/"},
          "hasPart": [{"@type": "CollectionPage", "name": h["name"], "url": f"{SITE}/guides/{h['slug']}/"} for h in HUBS]}
    os.makedirs("guides", exist_ok=True)
    open("guides/index.html", "w", encoding="utf-8").write(page_shell(
        template, "Cybercrime help guides by topic",
        "Free, private guides for victims of scams, harassment, sextortion, identity theft, hacked accounts, and impersonation, organized by topic.",
        url, "", body, ld))

    # link each post back to its hub
    for p in posts:
        s = open(p["file"], encoding="utf-8").read()
        h = p["hub"]
        link = f'<a href="/guides/{h["slug"]}/" data-hub>More {h["short"].lower()} guides &rarr;</a>'
        s2 = re.sub(r'<a href="/guides/[^"]*" data-hub>[^<]*</a>', link, s)
        if s2 == s and "data-hub" not in s:
            for home in ('<a href="/">Home &rarr;</a>', '<a href="/">Home \u2192</a>'):
                if home in s:
                    s2 = s.replace(home, link, 1)
                    break
        if s2 != s:
            open(p["file"], "w", encoding="utf-8").write(s2)

    # sitemap
    sm = open("sitemap.xml", encoding="utf-8").read()
    sm = re.sub(r"  <url><loc>https://gcci.io/guides/[^\n]*\n", "", sm)
    lines = [f"  <url><loc>{SITE}/guides/</loc><lastmod>{TODAY}</lastmod><changefreq>weekly</changefreq><priority>0.9</priority></url>\n"]
    lines += [f"  <url><loc>{SITE}/guides/{h['slug']}/</loc><lastmod>{TODAY}</lastmod><changefreq>weekly</changefreq><priority>0.8</priority></url>\n" for h in HUBS]
    anchor = "  <url><loc>https://gcci.io/blog/</loc>"
    i = sm.index(anchor)
    sm = sm[:i] + "".join(lines) + sm[i:]
    open("sitemap.xml", "w", encoding="utf-8").write(sm)
    for h in HUBS:
        print(f"{len(groups[h['slug']]):3d}  {h['slug']}")


if __name__ == "__main__":
    main()
