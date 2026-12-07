"""Site Standards E5: add a homepage JSON-LD block built from the page's own meta tags."""


def add_jsonld(index_path, ld_type, extra=None):
    import html as _h, json as _j, re as _r
    from pathlib import Path as _P
    p = _P(index_path)
    s = p.read_text(encoding="utf-8")
    if "application/ld+json" in s:
        return
    head = s.split("</head>", 1)[0]
    def meta(attr, name):
        m = _r.search(r'<meta[^>]+%s="%s"[^>]*content="([^"]*)"' % (attr, _r.escape(name)), head)
        return _h.unescape(m.group(1)) if m else ""
    canon = _r.search(r'<link[^>]+rel="canonical"[^>]*href="([^"]+)"', head)
    url = canon.group(1) if canon else meta("property", "og:url")
    if not url:
        return
    name = meta("property", "og:site_name") or _h.unescape(_r.search(r"<title>([^<]*)", head).group(1)).split(" · ")[0].split(" | ")[0]
    d = {"@context": "https://schema.org", "@type": ld_type, "name": name, "url": url}
    desc = meta("name", "description")
    if desc:
        d["description"] = desc
    img = meta("property", "og:image")
    if img:
        d["image"] = img
    body = s.split("</head>", 1)[1]
    logo = _r.search(r'<img[^>]+src="([^"]*logo[^"]*)"', body, _r.I)
    if logo and ld_type not in ("Person", "WebSite"):
        src = logo.group(1)
        if not src.startswith("http"):
            src = url.rstrip("/") + "/" + src.lstrip("/")
        d["logo"] = src
    if ld_type != "WebSite":
        tel = _r.search(r'href="tel:([^"]+)"', body)
        if tel:
            d["telephone"] = tel.group(1)
        mail = _r.search(r'href="mailto:([^"?]+)', body)
        if mail:
            d["email"] = mail.group(1)
        social = []
        for m in _r.finditer(r'href="(https://(?:www\.)?(?:facebook|instagram|youtube|linkedin|x|twitter|tiktok|threads)\.(?:com|net)/[^"]+)"', body):
            if m.group(1) not in social and "sharer" not in m.group(1) and "/share" not in m.group(1):
                social.append(m.group(1))
        if social:
            d["sameAs"] = social
    if extra:
        d.update(extra)
    tag = '<script type="application/ld+json">' + _j.dumps(d, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    p.write_text(s.replace("</head>", tag + "</head>", 1), encoding="utf-8")
