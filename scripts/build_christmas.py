#!/usr/bin/env python3
"""Build /christmas-mixes/index.html from scripts/christmas_mixes.json.

To add a mix: put christmas-mixes/img/<slug>.jpg (1280x720) and <slug>-s.jpg
(640x360) in place, add an entry to the JSON (newest first in its group), run this.
Touches only christmas-mixes/index.html.
"""
import json, os
from datetime import datetime, timezone
from html import escape as e

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://www.undomondo.com"
URL = BASE + "/christmas-mixes/"
TITLE = "Vintage Christmas Mixes: Jazz, Exotica, Carols & Cumbia | undomondo"
DESC = ("Christmas and New Year's Eve mixes from Undomondo, free to stream with full tracklists: "
        "old carols, jazz, exotica, easy listening, reggae, soul and cumbia.")
MIXES = json.load(open(os.path.join(ROOT, "scripts/christmas_mixes.json"), encoding="utf-8"))

def clock(s):
    h, m = s // 3600, s % 3600 // 60
    return f"{h} hr {m} min" if h and m else f"{h} hr" if h else f"{m} min"

def iso(s):
    return f"PT{s//3600}H{s%3600//60}M{s%60}S" if s >= 3600 else f"PT{s//60}M{s%60}S"

def secs(t):
    n = 0
    for p in t.split(":"):
        n = n * 60 + int(p)
    return n

def tracks(m):
    out = []
    for t, artist, title in m["tracks"]:
        time = (f'<a class="t" href="https://www.youtube.com/watch?v={m["id"]}&amp;t={secs(t)}s" '
                f'data-t="{secs(t)}">{t}</a>') if t else ""
        out.append(f'<li>{time}<span><b>{e(artist)}</b> {e(title)}</span></li>')
    return "\n".join(out)

def section(m, i):
    links = "".join(
        f' <a href="{e(u)}"{"" if u.startswith("/") else " target=_blank rel=noopener"}>{e(n)}</a>'
        for n, u in [["YouTube", f"https://www.youtube.com/watch?v={m['id']}"]] + m["links"])
    timed = " timed" if m["tracks"][0][0] else ""
    return f'''
<article class="mix{" flip" if i % 2 else ""}" id="{m["slug"]}">
  <div class="show">
    <div class="player" data-id="{m["id"]}" data-title="{e(m["title"])}"><a href="https://www.youtube.com/watch?v={m["id"]}" aria-label="Play {e(m["title"])}">
      <img src="img/{m["slug"]}.jpg" srcset="img/{m["slug"]}-s.jpg 640w, img/{m["slug"]}.jpg 1280w" sizes="(min-width:960px) 640px, 100vw" width="1280" height="720" alt="{e(m["alt"])}" loading="lazy">
      <span class="play" aria-hidden="true"></span>
    </a></div>
    <p class="meta">{e(m["meta"])} <span>{clock(m["seconds"])}</span></p>
    <h3>{e(m["title"])}</h3>
    <p>{e(m["desc"])}</p>
    <p class="for"><b>Good for</b> {e(m["good_for"][0].lower() + m["good_for"][1:]) if not m["good_for"].startswith("Christmas") else e(m["good_for"])}</p>
    <p class="links">{links}</p>
  </div>
  <div class="list">
    <h4>Tracklist</h4>
    <ol class="tracks{timed}">
{tracks(m)}
    </ol>
  </div>
</article>'''

def video(m):
    v = {"@type": "VideoObject", "name": f'{m["title"]} mix by Undomondo', "description": m["desc"],
         "thumbnailUrl": [f'{URL}img/{m["slug"]}.jpg'],
         "uploadDate": datetime.fromtimestamp(m["uploaded"], timezone.utc).isoformat(),
         "duration": iso(m["seconds"]), "url": f'{URL}#{m["slug"]}',
         "contentUrl": f'https://www.youtube.com/watch?v={m["id"]}',
         "embedUrl": f'https://www.youtube.com/embed/{m["id"]}', "inLanguage": "en"}
    return v

xmas = [m for m in MIXES if m["group"] == "christmas"]
nye = [m for m in MIXES if m["group"] == "nye"]
ORDER = xmas + nye
org = {"@type": "Organization", "@id": BASE + "/#org", "name": "Undomondo", "url": BASE + "/",
       "foundingDate": "2005", "sameAs": ["https://www.youtube.com/@undomondo",
       "https://www.mixcloud.com/undomondo/", "https://soundcloud.com/undomondo",
       "https://undomondo.substack.com", "https://www.instagram.com/undomondo"]}
ld = {"@context": "https://schema.org", "@graph": [org,
    {"@type": "CollectionPage", "@id": URL, "url": URL, "name": "Christmas Mixes", "description": DESC,
     "inLanguage": "en", "publisher": {"@id": BASE + "/#org"},
     "primaryImageOfPage": URL + "img/og.jpg",
     "mainEntity": {"@type": "ItemList", "numberOfItems": len(ORDER), "itemListElement": [
         {"@type": "ListItem", "position": i + 1, "item": video(m)} for i, m in enumerate(ORDER)]}},
    {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Undomondo", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Christmas Mixes", "item": URL}]}]}

picker = "\n".join(
    f'<li><a href="#{m["slug"]}"><img src="img/{m["slug"]}-s.jpg" width="640" height="360" alt="">'
    f'<b>{e(m["title"])}</b><span>{clock(m["seconds"])}</span></a></li>' for m in ORDER)

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
body{font:400 17px/1.6 'DM Sans',system-ui,sans-serif;background:#F2EFE5;color:#111;overflow-x:hidden}
a{color:inherit}
:focus-visible{outline:3px solid #FFB703;outline-offset:3px}
.wrap{max-width:1240px;margin:0 auto;padding:0 24px}
.top{background:#D62828;color:#F2EFE5;position:relative;overflow:hidden}
.snow::before{content:'';position:absolute;inset:-60px 0 0;pointer-events:none;
 background-image:radial-gradient(circle,#F2EFE5 1.5px,transparent 2px),radial-gradient(circle,#F2EFE5 2.5px,transparent 3px),radial-gradient(circle,#F2EFE5 1px,transparent 1.5px);
 background-size:60px 60px,140px 140px,34px 34px;background-position:0 0,40px 70px,11px 19px;opacity:.3;animation:fall 24s linear infinite}
@keyframes fall{to{background-position:60px 240px,180px 630px,45px 121px}}
.top .wrap,.night .wrap{position:relative}
nav{display:flex;justify-content:space-between;align-items:center;gap:16px;padding:22px 0;font:700 12px 'Space Mono',monospace;text-transform:uppercase;letter-spacing:.12em}
nav a{text-decoration:none}nav a:hover{color:#FFB703}
nav .logo{font:400 18px 'Dela Gothic One',sans-serif;letter-spacing:.02em}
nav div{display:flex;gap:22px}
h1{font:400 clamp(1.9rem,10.1vw,9.1rem)/.9 'Dela Gothic One',sans-serif;text-transform:uppercase;letter-spacing:-.02em;margin:44px 0 30px}
.intro{display:grid;gap:14px 48px;font-size:clamp(1.05rem,1.6vw,1.25rem);line-height:1.5;padding-bottom:44px}
.pick{list-style:none;display:grid;grid-auto-flow:column;grid-auto-columns:minmax(154px,1fr);gap:16px;overflow-x:auto;padding:4px 24px 40px;margin:0 -24px;scrollbar-width:thin;scrollbar-color:#F2EFE5 transparent}
.pick a{display:block;text-decoration:none}
.pick img{width:100%;height:auto;display:block;border:3px solid #F2EFE5;transition:transform .2s,box-shadow .2s}
.pick a:hover img{transform:translate(-3px,-3px);box-shadow:6px 6px 0 #111}
.pick b{display:block;font-size:15px;line-height:1.3;margin-top:10px}
.pick span{font:400 12px 'Space Mono',monospace}
h2{font:400 clamp(2rem,5.5vw,4.2rem)/1 'Dela Gothic One',sans-serif;text-transform:uppercase;letter-spacing:-.01em;padding:80px 0 0}
.mix{padding:56px 0;display:grid;gap:36px;scroll-margin-top:12px;border-bottom:4px solid #111}
.mix:last-of-type{border:0;padding-bottom:88px}
.player{display:block;position:relative;aspect-ratio:16/9;background:#111;border:4px solid #111;box-shadow:10px 10px 0 var(--sh,#D62828)}
.player a{position:absolute;inset:0;display:block}.player iframe{position:absolute;inset:0}
.player img,.player iframe{width:100%;height:100%;display:block;border:0;object-fit:cover}
.flip{--sh:#005F99}
.play{position:absolute;left:20px;bottom:20px;width:76px;height:76px;border-radius:50%;background:#FFB703;border:4px solid #111;transition:transform .2s}
.play::after{content:'';position:absolute;left:27px;top:19px;border:solid transparent;border-width:15px 0 15px 23px;border-left-color:#111}
.player:hover .play{transform:scale(1.1)}
.meta{font:700 12.5px 'Space Mono',monospace;margin:32px 0 10px;color:#B81F1F;display:flex;flex-wrap:wrap;gap:4px 18px}
.meta span{color:inherit;font-weight:400}
h3{font:400 clamp(1.55rem,3vw,2.35rem)/1.08 'Dela Gothic One',sans-serif;margin-bottom:14px;text-wrap:balance}
.show p:not(.meta){max-width:58ch}
.for{margin-top:12px}
.links{margin-top:16px;display:flex;flex-wrap:wrap;gap:10px 20px;font:700 13px 'Space Mono',monospace}
.links a{text-underline-offset:4px;text-decoration-thickness:2px}.links a:hover{color:#D62828}
h4{font:700 13px 'Space Mono',monospace;padding-bottom:10px;border-bottom:3px solid currentColor}
.tracks{list-style:none;counter-reset:n}
.tracks li{counter-increment:n;display:flex;gap:14px;padding:7px 0;border-bottom:1px solid rgba(17,17,17,.16);font-size:15px;line-height:1.4}
.tracks:not(.timed) li::before,.t{flex:0 0 44px;font:400 12.5px/1.7 'Space Mono',monospace}
.tracks:not(.timed) li::before{content:counter(n);flex-basis:24px;opacity:.65}
.t{color:#B81F1F;text-underline-offset:3px}.t:hover{background:#FFB703;color:#111}
.tracks b{font-weight:700;margin-right:4px}
.night{background:#111;color:#F2EFE5;position:relative;overflow:hidden;--sh:#FFB703}
.night.snow::before{opacity:.17}
.night .mix{border-color:rgba(242,239,229,.35);--sh:#D62828}.night .flip{--sh:#005F99}
.night .player{border-color:#F2EFE5}
.night .meta,.night .links a:hover{color:#FFB703}
.night .tracks li{border-color:rgba(242,239,229,.2)}
.more{padding-top:72px;padding-bottom:88px}
.more h2{padding:0;font-size:clamp(1.6rem,3.4vw,2.6rem);margin-bottom:22px}
.more ul{list-style:none;max-width:760px}
.more li{padding:16px 0;border-bottom:1px solid rgba(17,17,17,.25)}
.more li a{font-weight:700;text-underline-offset:4px;text-decoration-thickness:2px}.more li a:hover{color:#D62828}
footer{background:#005F99;color:#F2EFE5;padding:56px 0}
footer .wrap{display:flex;flex-wrap:wrap;gap:24px 48px;justify-content:space-between;align-items:end}
footer p{max-width:46ch}
footer a.big{font:400 clamp(1.5rem,3.4vw,2.5rem)/1.1 'Dela Gothic One',sans-serif;text-underline-offset:6px;text-decoration-thickness:4px}
footer a.big:hover{color:#FFB703}
@media(min-width:960px){
 .intro{grid-template-columns:1fr 1fr}
 .mix{grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:64px;padding:72px 0}
 .show{position:sticky;top:28px;align-self:start}
 .flip .show{order:2}.flip{grid-template-columns:minmax(0,5fr) minmax(0,7fr)}
}
@media(max-width:520px){nav div a:last-child{display:none}.play{width:60px;height:60px;left:12px;bottom:12px}.play::after{left:20px;top:13px;border-width:13px 0 13px 20px}}
@media(prefers-reduced-motion:reduce){.snow::before{animation:none}html{scroll-behavior:auto}*{transition:none!important}}
"""

JS = """
function play(p,t){
document.querySelectorAll('.player iframe').forEach(function(x){x.remove()});
var f=document.createElement('iframe');
f.src='https://www.youtube-nocookie.com/embed/'+p.dataset.id+'?autoplay=1&rel=0'+(t?'&start='+t:'');
f.title=p.dataset.title;f.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';f.allowFullscreen=true;
f.referrerPolicy='strict-origin-when-cross-origin';p.appendChild(f)}
document.addEventListener('click',function(ev){if(ev.metaKey||ev.ctrlKey||ev.shiftKey)return;
var t=ev.target.closest('.t'),a=ev.target.closest('.player a');if(!t&&!a)return;ev.preventDefault();
var p=t?t.closest('.mix').querySelector('.player'):a.parentNode;play(p,t&&t.dataset.t);
if(t&&innerWidth<960)p.scrollIntoView()});
"""

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(TITLE)}</title>
<meta name="description" content="{e(DESC)}">
<link rel="canonical" href="{URL}">
<meta name="robots" content="index,follow,max-image-preview:large,max-video-preview:-1">
<meta property="og:type" content="website">
<meta property="og:site_name" content="undomondo">
<meta property="og:title" content="Christmas Mixes by Undomondo">
<meta property="og:description" content="{e(DESC)}">
<meta property="og:url" content="{URL}">
<meta property="og:image" content="{URL}img/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Dela+Gothic+One&family=Space+Mono:wght@400;700&family=DM+Sans:wght@400;700&display=swap" rel="stylesheet">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script>
<style>{CSS}</style>
</head>
<body>
<header class="top snow"><div class="wrap">
<nav><a class="logo" href="/">Undomondo</a><div><a href="/archive/">Archive</a><a href="https://undomondo.substack.com">Newsletter</a></div></nav>
<h1>Christmas Mixes</h1>
<div class="intro">
<p>I've been making Christmas mixes since 2007, some of them for Dinamo FM in Istanbul. They're for people who love this time of year and can't take the same ten songs again.</p>
<p>Old carols, jazz, exotica, brass bands, reggae and cumbia, with a full tracklist for each mix. The New Year's Eve ones are at the bottom. Press play and go do the cooking.</p>
</div>
<ul class="pick" aria-label="All mixes">
{picker}
</ul>
</div></header>
<main>
<section class="wrap" aria-labelledby="c"><h2 id="c">Christmas</h2>
{"".join(section(m, i) for i, m in enumerate(xmas))}
</section>
<section class="night snow" aria-labelledby="n"><div class="wrap"><h2 id="n">New Year's Eve</h2>
{"".join(section(m, i) for i, m in enumerate(nye))}
</div></section>
<section class="wrap more"><h2>More holiday shows</h2>
<ul>
<li><a href="https://soundcloud.com/undomondo/an-undomondo-nye-rip-2023" target="_blank" rel="noopener">An Undomondo NYE: RIP 2023</a><br>New Year's Eve mix, on SoundCloud.</li>
<li><a href="/tumblr/2018/undomondo-radio-show-177-an-undomondo-xmas-2018.html">Radio Show #177: An Undomondo Xmas 2018</a><br>Mel Tormé, Rosemary Clooney, Harry Belafonte, Ernest Tubb and Dolly Parton.</li>
<li><a href="/archive/2007/undomondo-radio-show-39-happy-holidays.html">Radio Show #39: Happy Holidays, 2007</a><br>The oldest one here. Starts with Komeda and Gene Autry, then drifts into hip hop and booty bass.</li>
</ul></section>
</main>
<footer><div class="wrap">
<p>Undomondo is a music blog, radio show and DJ outlet, running since 2005.</p>
<a class="big" href="https://undomondo.substack.com">Get Mondo Times, the newsletter</a>
</div></footer>
<script>{JS}</script>
</body>
</html>
'''
open(os.path.join(ROOT, "christmas-mixes/index.html"), "w", encoding="utf-8").write(page)
print(len(ORDER), "mixes,", len(page) // 1024, "KB")
