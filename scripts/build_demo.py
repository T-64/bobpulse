#!/usr/bin/env python3
"""Build the static website demo into dist/demo/ (served under /bobpulse/ on demo.zhaoqingtan.de).

    python3 scripts/build_demo.py            # build
    python3 scripts/build_demo.py --serve    # build, then serve dist/ at http://127.0.0.1:8765/demo/

Layout of dist/demo/:
    index.html   the dashboard full screen: web/index.html with <base href="web/">, plus the Tour button
                 and panel from site-demo/ (demo.css, tour.js)
    web/         the dashboard, the Bob trace replay and the pitch deck, as in the repo
    data/        the frozen data the pages read

Google Fonts links are dropped (the pages fall back to system fonts), so the demo makes no third-party requests.
"""
import re
import hashlib
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist" / "demo"
DATA = ["latest.json", "sources.json", "new_today.json", "bob_trace.json", "bob_insights.json"]
WEB = ["index.html", "app.js", "copy.js", "style.css", "trace.html", "deck.html"]
DEMO = ["demo.css", "tour.js", "favicon.svg", "og.png"]

FONT_LINKS = re.compile(r'\s*<link[^>]+fonts\.(googleapis|gstatic)\.com[^>]*>')


def strip_fonts(html: str) -> str:
    return FONT_LINKS.sub("", html)


def main() -> None:
    # Files are overwritten in place; nothing is deleted. Start from an empty dist/demo for a clean build.
    (OUT / "web").mkdir(parents=True, exist_ok=True)
    (OUT / "data").mkdir(exist_ok=True)


    for name in WEB:
        src = ROOT / "web" / name
        if name.endswith(".html"):
            (OUT / "web" / name).write_text(strip_fonts(src.read_text()))
        else:
            shutil.copy2(src, OUT / "web" / name)
    for name in DEMO:
        shutil.copy2(ROOT / "site-demo" / name, OUT / "web" / name)
    for name in DATA:
        shutil.copy2(ROOT / "data" / name, OUT / "data" / name)

    # index.html: the dashboard, resolved against web/ so its ../data/ paths still work.
    app = strip_fonts((ROOT / "web" / "index.html").read_text())
    app = app.replace("<html lang=\"en\">", '<html lang="en" data-store="session">', 1)
    app = app.replace("<head>", '<head>\n<base href="web/">\n<link rel="icon" href="favicon.svg" type="image/svg+xml">\n<meta name="description" content="What is gaining momentum in Agentic AI today, with every evidence link checked by IBM Bob. The real dashboard on one frozen day of data.">\n<meta property="og:type" content="website">\n<meta property="og:url" content="https://demo.zhaoqingtan.de/bobpulse/">\n<meta property="og:title" content="BobPulse: what is rising in Agentic AI">\n<meta property="og:description" content="A daily trend radar where IBM Bob checks every evidence link. First place at the IBM × TWT Bobathon 2026.">\n<meta property="og:image" content="https://demo.zhaoqingtan.de/bobpulse/web/og.png">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n<meta property="og:site_name" content="Zhaoqing Tan">\n<meta name="twitter:card" content="summary_large_image">', 1)
    app = app.replace('<link rel="stylesheet" href="style.css">', '<link rel="stylesheet" href="style.css">\n<link rel="stylesheet" href="demo.css">', 1)
    app = app.replace('<script src="app.js"></script>', '<script src="app.js"></script>\n<script src="tour.js"></script>', 1)
    app = app.replace("<title>BobPulse</title>", "<title>BobPulse — what is rising in Agentic AI</title>", 1)
    assert 'data-store="session"' in app and "tour.js" in app and "demo.css" in app, "web/index.html changed shape; update build_demo.py"
    (OUT / "index.html").write_text(app)

    # JS and CSS get a 4-hour browser cache on the demo host; HTML does not. Version each reference
    # by content so a redeploy reaches visitors at once.
    assets = {n: hashlib.sha256((OUT / "web" / n).read_bytes()).hexdigest()[:8]
              for n in ["style.css", "app.js", "copy.js", "demo.css", "tour.js"]}
    for page in [OUT / "index.html", *(OUT / "web").glob("*.html")]:
        html = page.read_text()
        for n, v in assets.items():
            html = html.replace(f'href="{n}"', f'href="{n}?v={v}"').replace(f'src="{n}"', f'src="{n}?v={v}"')
        page.write_text(html)

    leftovers = [p for p in OUT.rglob("*.html") if "fonts.googleapis" in p.read_text()]
    assert not leftovers, f"third-party font links left in {leftovers}"
    print(f"built {OUT.relative_to(ROOT)} ({sum(1 for _ in OUT.rglob('*') if _.is_file())} files)")


if __name__ == "__main__":
    main()
    if "--serve" in sys.argv:
        import functools
        import http.server
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT.parent))
        print("http://127.0.0.1:8765/demo/")
        http.server.ThreadingHTTPServer(("127.0.0.1", 8765), handler).serve_forever()
