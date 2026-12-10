"""Builds the illustrated sample invitations at site/invite/<design>/index.html.

Shared look and behaviour live in site/invite/assets/inv.css and inv.js. Art is in site/img/invite/
(made with Figma AI image generation; sources in art-src/invite/). All names are fictional, dates are
always N days from today, and RSVPs are never sent anywhere. Called from build_website.py.
"""
import html as _h
import json
from pathlib import Path

ICON_ON = '<svg class="on" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9H4z"/><path d="M16 9a4 4 0 0 1 0 6M18.5 6.5a8 8 0 0 1 0 11"/></svg>'
ICON_OFF = '<svg class="off" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9H4z"/><path d="M17 9l5 6M22 9l-5 6"/></svg>'

DESIGNS = [
    dict(
        slug="rajwada-royale", name="Rajwada Royale", prefix="rr",
        bride=("Riddhima", "रिद्धिमा"), groom=("Aditya", "आदित्य"),
        city=("Jodhpur, Rajasthan", "जोधपुर, राजस्थान"),
        theme=dict(paper="#fbf4e4", paper2="#f6ecd6", card="rgba(255,250,238,.85)", ink="#3a1a14", muted="#7a5a48", accent="#7a1626", on_accent="#fff7e6",
                   gold="#c39a3f", gold_hi="#f6dc8f", gold_ink="#9a7128", line="rgba(154,113,40,.38)", glass="rgba(255,248,232,.86)",
                   cover_bg="#5c1018", cue="#fbe9c0", env="#6b1420", env_flap="linear-gradient(180deg,#83202d,#6f1723)", env_in="#2a0609", env_glow="#5a1119", env_dark="#4a0c14", env_edge="rgba(0,0,0,.25)", env_ink="#f3d998",
                   env_pattern="radial-gradient(circle at 50% 50%,rgba(233,196,106,.55) 1.2px,transparent 1.8px) 0 0/18px 18px,radial-gradient(circle at 50% 50%,rgba(233,196,106,.3) 1px,transparent 1.6px) 9px 9px/18px 18px",
                   seal="#c9a14a", seal_hi="#f6dfa0", seal_lo="#86601e", seal_ink="#5b3b0f", foot="#4a0d14", foot_ink="#f0d79a"),
        foil=["#a87a26", "#f6dc8f", "#b8892f", "#ecd07f"],
        petals=dict(colors=["#e8892b", "#f2b33d", "#c9541f", "#f6cf5a"], count=22),
        music=dict(inst="shehnai", scale="yaman", root=261.63, tempo=64, drone=True, tabla=0,
                   melody=[[-1, 1], [1, 1], [2, 2], [1, 1], [0, 1], [-1, 1], [1, 1], [0, 2], [2, 1], [3, 1], [4, 2], [5, 1], [6, 1], [7, 2], [6, 1], [5, 1], [4, 1], [3, 1], [2, 2], [1, 1], [2, 1], [3, 2], [2, 1], [1, 1], [0, 4], [None, 2]]),
        families=dict(
            bride_of=("Daughter of Smt. Kavita &amp; Shri Rajendra Maheshwari", "श्रीमती कविता एवं श्री राजेन्द्र माहेश्वरी की सुपुत्री"),
            groom_of=("Son of Smt. Meena &amp; Shri Suresh Agarwal", "श्रीमती मीना एवं श्री सुरेश अग्रवाल के सुपुत्र"),
            blessing=("With the blessings of Smt. Gayatri Devi &amp; Late Shri Mohanlal Maheshwari", "श्रीमती गायत्री देवी एवं स्व. श्री मोहनलाल माहेश्वरी के आशीर्वाद से"),
        ),
        venue=("Chandrakala Palace", "चन्द्रकला पैलेस", "Ratanada Road, Jodhpur", "Jodhpur, Rajasthan"),
        stay=("Rooms are held for guests at the palace from the evening before the Mayra. Tell us on your RSVP and we will share your room details on WhatsApp.",
              "मायरा से एक दिन पहले की शाम से पैलेस में मेहमानों के लिए कमरे रखे गए हैं। RSVP में बताएँ, हम कमरे की जानकारी व्हाट्सऐप पर भेज देंगे।"),
        travel=("Jodhpur airport is 20 minutes away. Cars will meet every flight on the wedding days; share your arrival time with us.",
                "जोधपुर हवाई अड्डा 20 मिनट दूर है। शादी के दिनों में हर फ्लाइट पर गाड़ी मिलेगी; अपने पहुँचने का समय हमें बताएँ।"),
        events=[
            ("Mayra", "मायरा", "mayra", 40, "11:00", ("The Haveli Courtyard", "हवेली आँगन"), ("The maternal family arrives with gifts and blessings for the bride's mother.", "ननिहाल पक्ष वधू की माँ के लिए उपहार और आशीर्वाद लेकर आता है।"), ("Bandhej reds", "बंधेज लाल"), ["#b3202e", "#e8a33d"]),
            ("Pithi &amp; Haldi", "पीठी व हल्दी", "haldi", 41, "10:00", ("The Haveli Courtyard", "हवेली आँगन"), ("Turmeric, marigolds and folk songs to bless the couple.", "हल्दी, गेंदे के फूल और लोकगीतों से वर-वधू को आशीर्वाद।"), ("Haldi yellow", "हल्दी पीला"), ["#f2c230", "#e8892b"]),
            ("Mehendi &amp; Mahila Sangeet", "मेहंदी व महिला संगीत", "sangeet", 41, "18:30", ("The Sheesh Mahal Lawns", "शीश महल लॉन"), ("An evening of henna, dholak and dancing led by the women of the family.", "मेहंदी, ढोलक और नाच-गाने की शाम, परिवार की महिलाओं के साथ।"), ("Greens &amp; pinks", "हरा व गुलाबी"), ["#2f7d4f", "#d8577e"]),
            ("Baraat", "बारात", "baraat", 42, "18:00", ("From the Palace Gate", "पैलेस द्वार से"), ("The groom arrives on the ghodi with the band, the dhol and every dancing uncle.", "दूल्हा घोड़ी पर बैंड, ढोल और नाचते बारातियों के साथ आता है।"), ("Safas in maroon", "मरून साफ़ा"), ["#7a1626", "#c39a3f"]),
            ("Phere", "फेरे", "phere", 42, "21:00", ("The Palace Courtyard Mandap", "पैलेस आँगन मंडप"), ("Seven rounds around the sacred fire, seven promises for a lifetime.", "पवित्र अग्नि के सात फेरे, जीवन भर के सात वचन।"), ("Ivory &amp; gold", "हाथीदांत व सुनहरा"), ["#f4ead2", "#c39a3f"]),
            ("Reception", "रिसेप्शन", "reception", 43, "19:30", ("The Durbar Hall", "दरबार हॉल"), ("Dinner, music and a night under the lights to celebrate together.", "रात्रिभोज, संगीत और रोशनी के बीच साथ मिलकर जश्न।"), ("Evening formal", "शाम का औपचारिक"), ["#1f2a5c", "#c39a3f"]),
        ],
        main=4, cover_pos="50% 50%", cover_top="-14vh",
    ),
    dict(
        slug="gulabi-bagh", name="Gulabi Bagh", prefix="gb",
        bride=("Tanvi", "तन्वी"), groom=("Kunal", "कुणाल"),
        city=("Jaipur, Rajasthan", "जयपुर, राजस्थान"),
        theme=dict(paper="#fdf6f2", paper2="#f9ece7", card="rgba(255,252,250,.88)", ink="#4a2b2e", muted="#8a6a6a", accent="#a2475a", on_accent="#fff",
                   gold="#c8a06a", gold_hi="#f8e3c2", gold_ink="#a47c4a", line="rgba(164,124,74,.32)", glass="rgba(255,250,248,.88)",
                   cover_bg="#f6e6df", cue="#8a5a5e", env="#e6bfba", env_flap="linear-gradient(180deg,#efcfca,#e7c2bd)", env_in="#d9b3ad", env_glow="#fbeae6", env_dark="#c99891", env_edge="rgba(120,60,60,.22)", env_ink="#7b3d47",
                   env_pattern="radial-gradient(circle at 50% 50%,rgba(255,255,255,.6) 1.2px,transparent 1.8px) 0 0/20px 20px,radial-gradient(circle at 50% 50%,rgba(200,160,106,.35) 1px,transparent 1.6px) 10px 10px/20px 20px",
                   seal="#d29b92", seal_hi="#f7d6cf", seal_lo="#9e625a", seal_ink="#6e3434", foot="#7b3d47", foot_ink="#fbe3dc"),
        foil=["#c99a7a", "#f8e3cf", "#d4a98a", "#f2d6c0"],
        petals=dict(colors=["#f2b8c0", "#e897a6", "#fbd5db", "#f7c9b6"], count=20),
        music=dict(inst="santoor", scale="bilawal", root=293.66, tempo=88, drone=True, tabla=1,
                   melody=[[0, 1], [2, 1], [4, 1], [5, 1], [4, 2], [2, 1], [3, 1], [4, 1], [5, 1], [7, 2], [6, 1], [5, 1], [4, 2], [3, 1], [2, 1], [1, 1], [2, 1], [0, 2], [4, 1], [5, 1], [6, 1], [7, 1], [9, 2], [8, 1], [7, 1], [5, 1], [4, 1], [2, 1], [1, 1], [0, 4]]),
        families=dict(
            bride_of=("Daughter of Smt. Anjali &amp; Shri Vikas Somani", "श्रीमती अंजलि एवं श्री विकास सोमानी की सुपुत्री"),
            groom_of=("Son of Smt. Ritu &amp; Shri Manoj Bajaj", "श्रीमती रितु एवं श्री मनोज बजाज के सुपुत्र"),
            blessing=("With the blessings of Smt. Shanti Devi &amp; Shri Gopal Somani", "श्रीमती शांति देवी एवं श्री गोपाल सोमानी के आशीर्वाद से"),
        ),
        venue=("Gulmohar Bagh", "गुलमोहर बाग़", "Amer Road, Jaipur", "Jaipur, Rajasthan"),
        stay=("We have kept rooms for outstation guests close to the garden. Tell us on your RSVP and we will send the details.",
              "बाहर से आने वाले मेहमानों के लिए बाग़ के पास कमरे रखे गए हैं। RSVP में बताएँ, हम जानकारी भेज देंगे।"),
        travel=("Jaipur airport and railway station are both about 30 minutes away. We will arrange pick-ups on the wedding days.",
                "जयपुर हवाई अड्डा और रेलवे स्टेशन दोनों लगभग 30 मिनट दूर हैं। शादी के दिनों में पिक-अप की व्यवस्था होगी।"),
        events=[
            ("Mayra", "मायरा", "mayra", 52, "11:30", ("The Rose Courtyard", "गुलाब आँगन"), ("The maternal family brings gifts and blessings for the bride's mother.", "ननिहाल पक्ष वधू की माँ के लिए उपहार और आशीर्वाद लाता है।"), ("Soft pastels", "हल्के पेस्टल"), ["#f2c4c8", "#e9d8b8"]),
            ("Haldi", "हल्दी", "haldi", 53, "10:30", ("The Garden Pavilion", "बाग़ मंडप"), ("A sunny morning of turmeric, jasmine and laughter.", "हल्दी, मोगरे और हँसी से भरी धूप भरी सुबह।"), ("Butter yellow", "हल्का पीला"), ["#f6dc8a", "#fff6dc"]),
            ("Mehendi &amp; Sangeet", "मेहंदी व संगीत", "sangeet", 53, "18:00", ("The Lotus Lawn", "कमल लॉन"), ("Henna, fairy lights and an evening of family performances.", "मेहंदी, जगमग रोशनी और परिवार की प्रस्तुतियों की शाम।"), ("Blush &amp; sage", "गुलाबी व हरा"), ["#e8a7b3", "#a9bfa0"]),
            ("Baraat", "बारात", "baraat", 54, "17:30", ("From the Garden Gate", "बाग़ द्वार से"), ("The groom's family dances in with the band and the ghodi.", "दूल्हे का परिवार बैंड और घोड़ी के साथ नाचते हुए आता है।"), ("Ivory safas", "हाथीदांत साफ़ा"), ["#f6efe4", "#c8a06a"]),
            ("Phere", "फेरे", "phere", 54, "20:00", ("The Rose Mandap", "गुलाब मंडप"), ("Seven rounds, seven promises, under a canopy of roses.", "गुलाबों की छाँव में सात फेरे, सात वचन।"), ("Rose &amp; gold", "गुलाबी व सुनहरा"), ["#c8627a", "#c8a06a"]),
            ("Reception", "रिसेप्शन", "reception", 55, "19:30", ("The Glass House", "ग्लास हाउस"), ("Dinner and dancing under a sky of lanterns.", "लालटेनों के आसमान तले रात्रिभोज और नृत्य।"), ("Evening pastels", "शाम के पेस्टल"), ["#c9b6d6", "#f2c4c8"]),
        ],
        main=4, cover_pos="50% 50%", cover_top="-10vh",
    ),
]


def t(en, hi, tag="span", cls="", extra=""):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c}{extra} data-hi="{_h.escape(hi, quote=True)}">{en}</{tag}>'


def page(d, base, ver):
    th = d["theme"]
    css_vars = ";".join(f"--{k.replace('_', '-')}:{v}" for k, v in th.items()).replace("--paper2", "--paper-2")
    (be, bh), (ge, gh) = d["bride"], d["groom"]
    couple = f"{be} &amp; {ge}"
    couple_hi = f"{bh} व {gh}"
    p = d["prefix"]
    img = f"/img/invite/{p}"
    ev_main = d["events"][d["main"]]
    vn, vnh, vaddr, vcity = d["venue"]
    maps = "https://www.google.com/maps/search/?api=1&query=" + vcity.replace(" ", "+").replace(",", "%2C")

    evs = []
    for i, (en, hi, art, day, time, (wen, whi), (nen, nhi), (den, dhi), sw) in enumerate(d["events"]):
        evs.append(f'''<article class="ev">
  <img class="ev-art" src="{img}-{art}.webp" alt="" width="720" height="720" loading="lazy" decoding="async">
  <div class="ev-n">{"0" + str(i + 1)}</div>
  {t(en, hi, "h3")}
  {'' if False else f'<div class="hi-sub" lang="hi">{hi}</div>'}
  <div class="when"><span data-d="{day}" data-t="{time}" data-f="when"></span></div>
  <div class="where">{t(wen, whi)} · {t(vn, vnh)}</div>
  {t(nen, nhi, "p", "note")}
  <div class="dress"><i style="background:{sw[0]}"></i><i style="background:{sw[1]}"></i>{t(den, dhi)}</div>
  <div class="acts"><a class="btn" href="{maps}" target="_blank" rel="noopener">{t("Directions", "रास्ता देखें")}</a><button class="btn" type="button" data-cal="{i}">{t("Add to calendar", "कैलेंडर में जोड़ें")}</button></div>
</article>''')

    chips = "".join(f'<label><input type="checkbox" name="events" value="{i}" checked>{t(e[0], e[1])}</label>' for i, e in enumerate(d["events"]))
    cfg = dict(couple=f"{be} & {ge}", foil=d["foil"], petals=d["petals"], music=d["music"],
               shareText=f"{be} & {ge} invite you to their wedding (a Bfiluxe sample invitation).",
               events=[dict(name=_h.unescape(e[0]), d=e[3], t=e[4], h=3, where=f"{_h.unescape(e[5][0])}, {vn}, {vcity}") for e in d["events"]])
    title = f"{be} & {ge} · {d['name']} sample invitation · Bfiluxe"
    desc = f"A live sample of the {d['name']} digital Marwari wedding invitation: envelope opening, Hindi/English, every function, countdown, RSVP and music. Names are fictional."
    url = f"{base}/invite/{d['slug']}/"

    return f'''<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{_h.escape(title)}</title>
<meta name="description" content="{_h.escape(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:title" content="{_h.escape(title)}"><meta property="og:description" content="{_h.escape(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{base}{img}-cover.webp">
<meta name="theme-color" content="{th['env']}">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" href="/img/favicon-32.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400&family=Pinyon+Script&family=Tenor+Sans&family=Tiro+Devanagari+Hindi&display=swap" rel="stylesheet">
<link rel="preload" as="image" href="{img}-cover.webp">
<link rel="stylesheet" href="/invite/assets/inv.css?v={ver}">
<style>:root{{{css_vars}}}.cover-art,.env-card{{background-image:url({img}-cover.webp)}}.cover-art{{background-position:{d['cover_pos']}}}.cover-in{{margin-top:{d['cover_top']}}}</style>
</head>
<body>
<div class="sbar"><span>Sample · fictional names</span><a href="/design-{d['slug']}">Create yours</a></div>

<div class="env" data-env role="button" tabindex="0" aria-label="Open the invitation">
  <div class="env-box" aria-hidden="true">
    <div class="env-back"></div>
    <div class="env-card"></div>
    <div class="env-pocket"></div>
    <div class="env-flap"><span></span></div>
    <div class="env-seal"><span class="wax"></span><span class="ring"></span><span class="mono">{be[0]}{ge[0]}</span></div>
  </div>
  <div class="env-to">{t("For our dearest family &amp; friends", "हमारे प्रिय परिवार व मित्रों के लिए")}<b>{couple}</b></div>
  <div class="env-hint">{t("Tap the seal", "मुहर छूकर खोलें")}<small>{t("to open your invitation", "अपना निमंत्रण खोलें")}</small></div>
</div>

<div class="ctl ctl-lang" role="group" aria-label="Language"><button class="pill" type="button" data-lang="en" aria-pressed="true">EN</button><button class="pill hi" type="button" data-lang="hi" aria-pressed="false">हिंदी</button></div>
<div class="ctl ctl-music"><button class="round" type="button" data-music aria-pressed="false" aria-label="Play music">{ICON_ON}{ICON_OFF}</button></div>
<canvas class="petals" aria-hidden="true"></canvas>

<main>
<header class="cover">
  <div class="cover-art" role="img" aria-label="{_h.escape(d['name'])} illustrated invitation cover"></div>
  <div class="cover-in">
    <div class="invoc" lang="hi">॥ श्री गणेशाय नमः ॥</div>
    {t("Together with their families", "अपने परिवारों के साथ", "div", "kicker")}
    <h1 class="names shine">{t(be, bh)}<span class="amp">&amp;</span>{t(ge, gh)}</h1>
    {t("invite you to celebrate their wedding", "आपको अपने विवाह में आमंत्रित करते हैं", "div", "kicker")}
    <div class="cdate"><b data-d="{ev_main[3]}" data-f="short"></b>{t(d["city"][0], d["city"][1])}</div>
  </div>
  {t("Scroll", "आगे देखें", "div", "scroll-cue")}
</header>

<section class="sec" aria-labelledby="inv-h">
  <div class="in reveal">
    <div class="eyebrow">{t("The invitation", "निमंत्रण")}</div>
    <h2 class="h" id="inv-h">{t("With joy", "हर्ष सहित")}</h2>
    {t("We request the pleasure of your company at the wedding of", "आपकी गरिमामयी उपस्थिति के लिए सादर आमंत्रण, शुभ विवाह", "p", "lead")}
    <div class="fam">
      <div>{t(be, bh, "div", "who")}{t(d["families"]["bride_of"][0], d["families"]["bride_of"][1], "div", "of")}</div>
      <div class="and">&amp;</div>
      <div>{t(ge, gh, "div", "who")}{t(d["families"]["groom_of"][0], d["families"]["groom_of"][1], "div", "of")}</div>
    </div>
    <div class="rule"><i></i></div>
    {t(d["families"]["blessing"][0], d["families"]["blessing"][1], "p", "blessing")}
  </div>
</section>

<section class="sec alt" aria-labelledby="date-h">
  <div class="in reveal">
    <div class="eyebrow">{t("Save the date", "तिथि याद रखें")}</div>
    <h2 class="h" id="date-h">{t("The muhurat", "शुभ मुहूर्त")}</h2>
    {t("Scratch the gold to reveal the wedding date", "सोने को खुरचें और विवाह की तिथि देखें", "p", "hint")}
    <div class="scratch-wrap">
      <div class="scr"><b data-d="{ev_main[3]}" data-f="day"></b><small>{t("Day", "दिन")}</small><canvas tabindex="0" aria-label="Scratch to reveal the day"></canvas></div>
      <div class="scr"><b data-d="{ev_main[3]}" data-f="month"></b><small>{t("Month", "माह")}</small><canvas tabindex="0" aria-label="Scratch to reveal the month"></canvas></div>
      <div class="scr"><b data-d="{ev_main[3]}" data-f="year"></b><small>{t("Year", "वर्ष")}</small><canvas tabindex="0" aria-label="Scratch to reveal the year"></canvas></div>
    </div>
    <p class="later" data-scratch-done><span data-d="{ev_main[3]}" data-f="long"></span></p>
  </div>
</section>

<section class="sec" aria-labelledby="cd-h">
  <div class="arch reveal">
    <div class="eyebrow">{t("Counting down to the phere", "फेरों में बाकी")}</div>
    <h2 class="h" id="cd-h">{t("Almost there", "बस कुछ ही दिन")}</h2>
    <div class="cd" data-countdown data-cd-d="{ev_main[3]}" data-cd-t="{ev_main[4]}" aria-live="off">
      <div><b>00</b>{t("Days", "दिन")}</div><div><b>00</b>{t("Hours", "घंटे")}</div><div><b>00</b>{t("Mins", "मिनट")}</div><div><b>00</b>{t("Secs", "सेकंड")}</div>
    </div>
  </div>
</section>

<section class="sec alt" aria-labelledby="ev-h">
  <div class="in">
    <div class="reveal"><div class="eyebrow">{t("The celebrations", "उत्सव")}</div>
    <h2 class="h" id="ev-h">{t("Festivities", "मांगलिक कार्यक्रम")}</h2>
    {t("Every function, with the time, the place and what to wear.", "हर कार्यक्रम, समय, स्थान और पहनावे के साथ।", "p", "hint")}</div>
    <div class="evs">
{chr(10).join(evs)}
    </div>
  </div>
</section>

<section class="sec" aria-labelledby="venue-h">
  <div class="in reveal">
    <div class="eyebrow">{t("Where", "स्थान")}</div>
    <h2 class="h" id="venue-h">{t("The venue", "विवाह स्थल")}</h2>
    <div class="cards">
      <div class="card"><div class="k">{t("Venue", "स्थल")}</div><h4>{t(vn, vnh)}</h4><p>{vaddr}</p><div class="acts" style="justify-content:flex-start"><a class="btn solid" href="{maps}" target="_blank" rel="noopener">{t("Open in Maps", "मैप में खोलें")}</a></div></div>
      <div class="card"><div class="k">{t("Stay", "ठहरना")}</div>{t(d["stay"][0], d["stay"][1], "p")}</div>
      <div class="card"><div class="k">{t("Getting there", "कैसे पहुँचें")}</div>{t(d["travel"][0], d["travel"][1], "p")}</div>
    </div>
  </div>
</section>

<section class="sec alt" aria-labelledby="rsvp-h" id="rsvp">
  <div class="in reveal">
    <div class="eyebrow">{t("Kindly reply", "कृपया उत्तर दें")}</div>
    <h2 class="h" id="rsvp-h">{t("Will you join us?", "क्या आप पधारेंगे?")}</h2>
    <form class="rsvp" novalidate>
      <div class="f"><label for="r-name">{t("Your name", "आपका नाम")}</label><input id="r-name" name="name" required autocomplete="name" maxlength="80"></div>
      <div class="f"><label>{t("Will you attend?", "क्या आप आएँगे?")}</label><div class="seg"><label><input type="radio" name="coming" value="yes" checked>{t("Joyfully, yes", "ज़रूर, हाँ")}</label><label><input type="radio" name="coming" value="no">{t("Sadly, no", "माफ़ कीजिए, नहीं")}</label></div></div>
      <div data-if-yes>
        <div class="f"><label>{t("Number of guests", "मेहमानों की संख्या")}</label><div class="step"><button type="button" data-step="-1" aria-label="Fewer guests">−</button><output aria-live="polite">2</output><input type="hidden" name="guests" value="2"><button type="button" data-step="1" aria-label="More guests">+</button></div></div>
        <div class="f" style="margin-top:14px"><label>{t("Functions you will attend", "आप किन कार्यक्रमों में आएँगे")}</label><div class="chips">{chips}</div></div>
      </div>
      <div class="f"><label for="r-msg">{t("A message for the couple", "वर-वधू के लिए संदेश")}</label><textarea id="r-msg" name="msg" maxlength="500"></textarea></div>
      <button class="btn solid" type="submit">{t("Send my reply", "उत्तर भेजें")}</button>
      {t("This is a sample: your reply is not sent anywhere.", "यह एक नमूना है: आपका उत्तर कहीं नहीं भेजा जाता।", "p", "small")}
    </form>
    <div class="thanks" data-thanks aria-live="polite">
      <h3 class="h">{t("Thank you", "धन्यवाद")}, <span data-thanks-name></span></h3>
      <p data-thanks-yes>{t("We can't wait to celebrate with you.", "आपके साथ जश्न मनाने का इंतज़ार है।")}</p>
      <p data-thanks-no hidden>{t("You will be missed. Thank you for your blessings.", "आपकी कमी खलेगी। आशीर्वाद के लिए धन्यवाद।")}</p>
    </div>
  </div>
</section>

<section class="sec" aria-labelledby="end-h">
  <div class="in reveal">
    <img class="close-art" src="{img}-reception.webp" alt="" width="720" height="720" loading="lazy" decoding="async">
    <h2 class="sign" id="end-h">{t("With love, the families", "सप्रेम, समस्त परिवार")}</h2>
    {t("Your presence is the greatest gift.", "आपकी उपस्थिति ही हमारा सबसे बड़ा उपहार है।", "p", "hint")}
    <div class="acts"><button class="btn solid" type="button" data-share>{t("Share on WhatsApp", "व्हाट्सऐप पर भेजें")}</button></div>
  </div>
</section>
</main>
<footer class="foot">A Bfiluxe sample invitation · names are fictional<br><a href="/design-{d['slug']}">Make this invitation yours</a> · <a href="/invitations">All designs</a></footer>
<script>window.INV = {json.dumps(cfg, ensure_ascii=False)};</script>
<script src="/invite/assets/inv.js?v={ver}" defer></script>
</body>
</html>
'''


def build(out: Path, base: str, ver: str):
    for d in DESIGNS:
        p = out / "invite" / d["slug"]
        p.mkdir(parents=True, exist_ok=True)
        (p / "index.html").write_text(page(d, base, ver), encoding="utf-8")
    return [f"invite/{d['slug']}/" for d in DESIGNS]


if __name__ == "__main__":
    print(build(Path(__file__).resolve().parent.parent / "site", "https://bfiluxe.com", "1"))
