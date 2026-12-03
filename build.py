#!/usr/bin/env python3
"""Builds index.html and work.html from content.json.
Edit content.json (or ask Claude to), then run:  python3 build.py
"""
import json, html, datetime, pathlib

ROOT = pathlib.Path(__file__).parent
C = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))
S = C["site"]
e = lambda s: html.escape(str(s), quote=True)
URL = f"https://{S['domain']}/"
WHATSAPP = f"https://wa.me/{S['whatsapp']}"

DESC = ("London-based sound recordist and production sound mixer for film, TV, "
        "documentary, branded and editorial content. Fully equipped, working worldwide.")

def head(title, path, extra=""):
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(DESC)}">
<link rel="canonical" href="{URL}{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(DESC)}">
<meta property="og:url" content="{URL}{path}">
<meta property="og:image" content="{URL}{C['frames'][0]['image']}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Courier+Prime:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
{extra}</head>
"""

def nav(current):
    cur = ' aria-current="page"'
    a = lambda href, label: f'<a href="{href}"{cur if current == label else ""}>{label}</a>'
    return f'<nav class="nav" aria-label="Main">{a("./", "About")}{a("work.html", "Work")}</nav>'

def contact_line():
    return (f'Reach me on <a class="u" href="{e(WHATSAPP)}">WhatsApp</a>, or write to '
            f'<a class="u" href="mailto:{e(S["email"])}">{e(S["email"])}</a>.')

def schema():
    same = [S["imdb"]] if S["imdb"].startswith("http") else []
    data = {"@context": "https://schema.org", "@type": "Person", "name": S["name"],
            "jobTitle": "Sound Recordist", "url": URL, "email": "mailto:" + S["email"],
            "address": {"@type": "PostalAddress", "addressLocality": "London", "addressCountry": "GB"},
            "knowsAbout": ["Production sound", "Location sound recording", "Sound mixing"]}
    if same: data["sameAs"] = same
    return f'<script type="application/ld+json">{json.dumps(data)}</script>\n'

# ---------- About (index.html) ----------
frames = C["frames"]
LAZY = ' loading="lazy"'
imgs = "\n".join(
    f'<img src="{e(f["image"])}" alt="{e(f["name"])} — {e(f["client"])}"'
    f'{"" if i == 0 else LAZY} class="{"on" if i == 0 else ""}">'
    for i, f in enumerate(frames))
about = "\n".join(f"<p>{e(p)}</p>" for p in S["about"])
index = head(f"{S['name']} — Sound Recordist, London", "", schema()) + f"""<body class="about">
{nav("About")}
<main class="about-wrap">
<article class="frame text">
<h1>{e(S['name'])}</h1>
<h2>{e(S['title'])}</h2>
{about}
<p class="last">{contact_line()}</p>
</article>
<div class="frame slides" aria-label="Frames from projects">
{imgs}
</div>
</main>
<script>
(function(){{var s=document.querySelectorAll('.slides img'),i=0;
if(window.matchMedia('(prefers-reduced-motion: reduce)').matches)return;
setInterval(function(){{s[i].className='';i=(i+1)%s.length;s[i].className='on';}},{int(S['slideshow_ms'])});}})();
</script>
</body>
</html>
"""

# ---------- Work (work.html) ----------
cols = "<span>Year</span><span>Talent</span><span>Project</span><span>Production</span><span>Director</span><span class=\"r\">Watch</span>"
parts, last = [], None
for sec in C["sections"]:
    rows = [p for p in C["projects"] if p["client"] == sec["client"]]
    if not rows: continue
    rows.sort(key=lambda p: str(p["year"]), reverse=True)
    if sec["type"] != last:
        parts.append(f'<h2 class="kind">{e(sec["type"])}</h2>'); last = sec["type"]
    trs = "\n".join(
        f'<a class="row" href="{e(p["url"])}" target="_blank" rel="noopener">'
        f'<span class="g">{e(p["year"])}</span><span>{e(p["talent"])}</span><span>{e(p["title"])}</span>'
        f'<span>{e(p["prod"])}</span><span>{e(p["director"])}</span><span class="r">{e(p["platform"])} ↗</span></a>'
        for p in rows)
    parts.append(f'<section class="client"><h3>{e(sec["heading"])}</h3><div class="table">'
                 f'<div class="row head" aria-hidden="true">{cols}</div>\n{trs}</div></section>')
grids = "\n".join(
    f'<div class="cgroup"><h3>{e(g["group"])}</h3><ul class="cgrid">'
    + "".join(f"<li>{e(n)}</li>" for n in g["names"]) + "</ul></div>"
    for g in C["clients"])
imdb = f'<a href="{e(S["imdb"])}">IMDb</a>' if S["imdb"].startswith("http") else ""
work = head(f"Work — {S['name']}, Sound Recordist", "work.html") + f"""<body class="work">
{nav("Work")}
<main class="work-wrap">
<p class="contact">{contact_line()}</p>
<h1>Work</h1>
<p class="intro">{e(S['work_intro'])}</p>
{''.join(parts)}
<section class="clients" aria-labelledby="ch"><h2 id="ch" class="kind">Clients</h2>
{grids}
</section>
</main>
<footer class="foot">
<p>{e(S['name'])} — Sound recordist, London</p>
<p class="links"><a href="{e(WHATSAPP)}">WhatsApp</a>{imdb}<a href="mailto:{e(S['email'])}">Email</a></p>
</footer>
</body>
</html>
"""

today = datetime.date.today().isoformat()
(ROOT / "index.html").write_text(index, encoding="utf-8")
(ROOT / "work.html").write_text(work, encoding="utf-8")
(ROOT / "CNAME").write_text(S["domain"] + "\n")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {URL}sitemap.xml\n")
(ROOT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    f"<url><loc>{URL}</loc><lastmod>{today}</lastmod></url>\n"
    f"<url><loc>{URL}work.html</loc><lastmod>{today}</lastmod></url>\n</urlset>\n")
print("Built index.html and work.html")
