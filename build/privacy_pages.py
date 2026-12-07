"""Site Standards D4: privacy policy and accessibility statement pages, plus footer links.

Wording approved by Mark 2026-12-02 (sites/privacy-accessibility-templates.md in the
project files). The facts on each page come from the built site itself: whether it has a
contact form, the email and phone it already shows, and the donation services it links to.
Run after the build has written public/. Safe to run more than once.

    import privacy_pages
    privacy_pages.apply("public", name="Example Org", relay=True, privacy=True, accessibility=False)
"""
import glob
import html
import os
import re

UPDATED = "December 2, 2026"


def _read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def _write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(s)


def _facts(public):
    pages = [p for p in glob.glob(os.path.join(public, "**", "*.html"), recursive=True)
             if "/privacy/" not in p and "/accessibility/" not in p and not p.endswith("404.html")
             and "/wp-content/" not in p]
    allhtml = "\n".join(_read(p) for p in pages)
    mails = re.findall(r'href="mailto:([^"?]+)', allhtml)
    email = max(set(mails), key=mails.count) if mails else None
    tels = re.findall(r'href="tel:([^"]+)"', allhtml)
    tel = max(set(tels), key=tels.count) if tels else None
    tel_text = None
    if tel:
        m = re.search(r'href="tel:' + re.escape(tel) + r'"[^>]*>([^<]+)<', allhtml)
        tel_text = re.sub(r"^call\s*", "", html.unescape(m.group(1)).strip(), flags=re.I) if m else ""
        if not re.search(r"\d", tel_text):
            tel_text = tel
    form_page = None
    for p in sorted(pages, key=len):
        if re.search(r'<form[^>]+action="/api/contact', _read(p), re.I):
            rel = os.path.relpath(p, public).replace(os.sep, "/")
            form_page = "/" + (rel[:-len("index.html")] if rel.endswith("index.html") else rel)
            break
    donations = [n for n, pat in (("Givebutter", "givebutter.com"), ("Zeffy", "zeffy.com"), ("PayPal", "paypal.com"))
                 if pat in allhtml]
    js = "".join(_read(x) for x in glob.glob(os.path.join(public, "*.js")))
    toggle = "localStorage" in js or "localStorage" in allhtml
    return dict(email=email, tel=tel, tel_text=tel_text, form_page=form_page, donations=donations, pages=pages, toggle=toggle)


def _contact_line(f, what):
    bits = []
    if f["email"]:
        bits.append(f'email <a href="mailto:{f["email"]}">{html.escape(f["email"])}</a>')
    if f["form_page"] and not f["email"]:
        bits.append(f'send us a message through <a href="{f["form_page"]}">our contact form</a>')
    if not bits and f.get("contact"):
        bits.append(f["contact"])
    if not bits and f["tel"]:
        bits.append(f'call <a href="tel:{f["tel"]}">{html.escape(f["tel_text"])}</a>')
    return " or ".join(bits) if bits else None


def _privacy_body(name, f, relay, analytics=True):
    n = html.escape(name)
    p = [f"<h1>Privacy policy</h1>", f"<p><em>Last updated {UPDATED}</em></p>",
         f"<p>This page explains what information {n} collects through this website and how it is used.</p>",
         "<h2>What we collect when you visit</h2><ul>"]
    if analytics:
        p.append("<li><strong>Visit statistics.</strong> We use Google Analytics to count visits and see which pages are read. "
                 "It records things like the pages you view, the site that sent you, your general location (city level), and your device and browser type. "
                 "Google Analytics uses cookies to tell new visits from returning ones. We don't use this information to identify you, and we don't sell it. "
                 'You can opt out with Google\'s <a href="https://tools.google.com/dlpage/gaoptout" target="_blank" rel="noopener">browser add-on</a> or by blocking cookies.</li>')
    p.append("<li><strong>Security and delivery.</strong> The site is served by Cloudflare. Cloudflare processes your IP address to deliver pages and block attacks, "
             'and it may set a short-lived security cookie. See <a href="https://www.cloudflare.com/privacypolicy/" target="_blank" rel="noopener">Cloudflare\'s privacy policy</a>.</li>')
    if f["toggle"]:
        p.append("<li><strong>Your light/dark choice.</strong> If you use the light/dark button, your choice is saved in your own browser, not sent to us.</li>")
    p.append("</ul>")
    if f["form_page"]:
        p.append("<h2>Messages you send us</h2>")
        sheet = " by email, and a copy is kept in a private spreadsheet so that no message gets lost" if relay else " by email"
        p.append(f"<p>When you use the contact form, we receive the details you enter, such as your name, email address, phone number (if you give one) and your message. "
                 f"It goes to {n}{sheet}. We use it only to reply to you. To prevent spam, the form uses Cloudflare Turnstile, which checks that a person, not a bot, is sending it.</p>")
    if f["donations"]:
        svc = " or ".join(f["donations"])
        p.append("<h2>Donations and payments</h2>")
        p.append(f"<p>Donations and payments are handled on {svc}'s own secure pages. We never see or store your card details. Their privacy policy applies there.</p>")
    p.append("<h2>Links to other sites</h2><p>This site links to other websites. Their privacy policies apply once you leave this site.</p>")
    p.append("<h2>Children</h2><p>This site is not directed to children under 13, and we don't knowingly collect their information.</p>")
    c = _contact_line(f, "privacy")
    if c:
        ask = "To ask what we have about you, or to have your messages deleted" if f["form_page"] else "If you have a question about this policy"
        p.append(f"<h2>Questions or requests</h2><p>{ask}, {c}.</p>")
    return "\n".join(p)


def _a11y_body(name, f, extras, follows_device=True):
    n = html.escape(name)
    p = ["<h1>Accessibility</h1>",
         f"<p>{n} wants everyone to be able to use this website, including people who use screen readers, keyboard navigation, magnification or voice control.</p>",
         "<h2>What we do</h2><ul>",
         "<li>We build to the Web Content Accessibility Guidelines (WCAG) 2.2, level AA.</li>",
         "<li>We test each page with automated accessibility checks in light and dark mode, on desktop and on phones.</li>",
         "<li>Text has strong color contrast, every page works with a keyboard, images have text descriptions, and " + ("the site follows your device's light or dark setting." if follows_device else "you can switch between light and dark with the button at the top of the page.") + "</li></ul>",
         "<h2>Known limits</h2>"]
    lim = f"Some content comes from other services, such as {extras}, and those services control their own accessibility. " if extras else ""
    p.append(f"<p>{lim}Older PDF documents may not be fully accessible. If you need one in another format, ask us.</p>")
    c = _contact_line(f, "a11y")
    if c:
        p.append(f"<h2>Tell us about a problem</h2><p>If something on this site is hard to use, {c}. "
                 "Tell us the page and what happened, and we'll work to fix it and get you the information another way in the meantime.</p>")
    p.append(f"<p><em>Last reviewed {UPDATED}.</em></p>")
    return "\n".join(p)


def _page(home, title, desc, path, body):
    s = home
    m = re.search(r"<main([^>]*)>.*</main>", s, re.S)
    s = s[:m.start()] + (f'<main{m.group(1)}><article class="legal-page" style="max-width:44rem;margin:0 auto;padding:3rem 1.25rem 4rem">'
                         f"{body}</article></main>") + s[m.end():]
    mid = (re.search(r'id="([^"]+)"', m.group(1)) or [None, "main"])[1]
    s = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title)}</title>", s, count=1, flags=re.S)
    s = re.sub(r'(<meta[^>]+name="description"[^>]+content=")[^"]*', lambda x: x.group(1) + html.escape(desc), s)
    s = re.sub(r'(<meta[^>]+property="og:description"[^>]+content=")[^"]*', lambda x: x.group(1) + html.escape(desc), s)
    s = re.sub(r'(<meta[^>]+(?:property="og:title"|name="twitter:title")[^>]+content=")[^"]*', lambda x: x.group(1) + html.escape(title), s)
    canon = re.search(r'<link[^>]+rel="canonical"[^>]+href="(https?://[^/"]+)', s)
    if canon:
        s = re.sub(r'(<link[^>]+rel="canonical"[^>]+href=")[^"]*', lambda x: x.group(1) + canon.group(1) + path, s)
        s = re.sub(r'(<meta[^>]+property="og:url"[^>]+content=")[^"]*', lambda x: x.group(1) + canon.group(1) + path, s)
    s = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', "", s, flags=re.S)
    s = re.sub(r'\s*<link[^>]+rel="preload"[^>]*>', "", s)
    s = re.sub(r'href="#(?!' + re.escape(mid) + r'")([^"]+)"', r'href="/#\1"', s)
    s = re.sub(r'(<a[^>]*?)\s*aria-current="page"', r"\1", s)
    return s, (canon.group(1) if canon else None)


def _footer_links(page_html, links):
    want = [(h, t) for h, t in links if f'href="{h}"' not in page_html]
    if not want or "<footer" not in page_html:
        return page_html
    a = " · ".join(f'<a href="{h}">{t}</a>' for h, t in want)
    snippet = f'<p class="legal-links" style="margin:.75rem 0 0;font-size:.9em">{a}</p>'
    i = page_html.rfind("</footer>")
    head = page_html[:i]
    m = re.search(r"(</div>\s*)$", head)
    j = m.start() if m else i
    out = page_html[:j] + snippet + page_html[j:]
    css = ("<style>.legal-links a{text-decoration:none;font-weight:700}"
           ".legal-links a:hover,.legal-links a:focus-visible{text-decoration:underline}</style>")
    if ".legal-links a" not in out and "</head>" in out:
        out = out.replace("</head>", css + "\n</head>", 1)
    return out


def apply(public, name, relay=False, privacy=True, accessibility=False, a11y_extras=None, analytics=True, follows_device=True, contact=None, email=None):
    public = os.path.abspath(public)
    f = _facts(public)
    f["contact"] = contact
    if email is False:
        f["email"] = None
    elif email:
        f["email"] = email
    home = _read(os.path.join(public, "index.html"))
    made, links, base = [], [], None
    if privacy:
        s, base = _page(home, f"Privacy policy · {name}", f"How the {name} website handles your information: visit statistics, security, messages you send and your choices.", "/privacy/", _privacy_body(name, f, relay, analytics))
        _write(os.path.join(public, "privacy", "index.html"), s)
        made.append("/privacy/")
        links.append(("/privacy/", "Privacy"))
    if accessibility:
        s, base = _page(home, f"Accessibility · {name}", f"How {name} makes this website usable for everyone, and how to tell us about a problem.", "/accessibility/", _a11y_body(name, f, a11y_extras, follows_device))
        _write(os.path.join(public, "accessibility", "index.html"), s)
        made.append("/accessibility/")
        links.append(("/accessibility/", "Accessibility"))
    for p in f["pages"] + [os.path.join(public, x.strip("/"), "index.html") for x in made] + [os.path.join(public, "404.html")]:
        if os.path.exists(p):
            s = _read(p)
            t = _footer_links(s, links)
            if t != s:
                _write(p, t)
    sm = os.path.join(public, "sitemap.xml")
    if base and os.path.exists(sm):
        x = _read(sm)
        add = "".join(f"<url><loc>{base}{m}</loc></url>\n" for m in made if f"{base}{m}</loc>" not in x)
        if add and "</urlset>" in x:
            _write(sm, x.replace("</urlset>", add + "</urlset>"))
    return f
