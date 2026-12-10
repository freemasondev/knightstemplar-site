"""Delayed Google tag loader (Site Standards A1, 2026-12-10).

Adds a small script before </head> of every built page. It loads the Google tag from /ggg/
(forwarded to Google by this site's Worker, see src/tag-gateway.js) on the first scroll, tap
or key press, or 4 seconds after the page has loaded, instead of at the top of the page.
Call inject(public_dir, "G-XXXX") at the end of the build. Safe to run again: it replaces
its own block.
"""
import os
import re

MARK = "data-gtag-delay"
BLOCK_RE = re.compile(r'<script data-gtag-delay>.*?</script>\n?', re.S)

LOADER = (
    '<script data-gtag-delay>/* Google tag, loaded after the page for speed. The Worker forwards /ggg/ to Google. '
    'It loads on the first scroll, tap or key press, or 4 seconds after the page has loaded. */\n'
    "(function(w,d,id){if(d.querySelector('script[src=\"/ggg/\"]'))return;var done=0;"
    "function go(){if(done)return;done=1;var g='google_tags_first_party';w[g]=w[g]||[];w[g].push(id);"
    "var l=w.dataLayer=w.dataLayer||[];if(id.slice(0,4)=='GTM-'){(function(){l.push(arguments)})('set','developer_id.dYzg1YT',true);"
    "l.push({'gtm.start':new Date().getTime(),event:'gtm.js'})}else{w.gtag=w.gtag||function(){l.push(arguments)};"
    "w.gtag('js',new Date());w.gtag('set','developer_id.dYzg1YT',true);w.gtag('config',id)}"
    "var s=d.createElement('script');s.async=true;s.src='/ggg/';d.head.appendChild(s)}"
    "['scroll','pointerdown','keydown','touchstart'].forEach(function(e){w.addEventListener(e,go,{capture:true,passive:true,once:true})});"
    "function later(){setTimeout(go,4000)}if(d.readyState=='complete')later();else w.addEventListener('load',later)"
    "})(window,document,'%s');</script>\n"
)


def snippet(tag_id):
    if not re.fullmatch(r"(G|GT|GTM)-[A-Z0-9]+", tag_id):
        raise ValueError("bad tag id " + tag_id)
    return LOADER % tag_id


def inject_html(html, tag_id):
    html = BLOCK_RE.sub("", html)
    i = html.find("</head>")
    if i < 0:
        return html
    return html[:i] + snippet(tag_id) + html[i:]


def inject(public_dir, tag_id, skip_dirs=()):
    n = 0
    for root, dirs, files in os.walk(public_dir):
        dirs[:] = [x for x in dirs if os.path.join(root, x) not in skip_dirs]
        for f in files:
            if not f.endswith(".html"):
                continue
            p = os.path.join(root, f)
            with open(p, encoding="utf-8") as fh:
                old = fh.read()
            new = inject_html(old, tag_id)
            if new != old:
                with open(p, "w", encoding="utf-8") as fh:
                    fh.write(new)
                n += 1
    return n


if __name__ == "__main__":
    import sys
    print(inject(sys.argv[1], sys.argv[2]), "pages")
