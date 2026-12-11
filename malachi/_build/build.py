"""Generate the /malachi/ prototype pages from Malachi Patton's own site content.

source.json is a verbatim extraction of malachipatton.com (Dec 11, 2026). Every
sentence on the generated pages comes from it. Edits are limited to reordering,
trimming, typo fixes and light rephrasing, and each one is listed in FIXES or
written inline below where it happens.

His resume (public/malachi/Malachi-Patton-Resume.pdf, "Designed Resume 2027") is the
second source: titles, dates, the OHG competition result, agency and experience
come from it and are marked "# resume" below.

Run:  python3 malachi/_build/build.py   (from the repo root)
"""

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # malachi/
SRC = json.loads((Path(__file__).parent / "source.json").read_text())
P = {p["slug"]: p for p in SRC["projects"]}
E = html.escape

EMAIL = SRC["site"]["email"]
RESUME = "/malachi/Malachi-Patton-Resume.pdf"
LINKEDIN = next(s["href"] for s in SRC["site"]["socials"] if s["name"].lower() == "linkedin").replace("http://", "https://")


# ---------- helpers ----------

def para(slug, starts):
    """Return the one paragraph in a project that starts with `starts`, verbatim."""
    hits = [b["text"] for b in P[slug]["text_blocks"] if b["type"] == "paragraph" and b["text"].startswith(starts)]
    assert len(hits) == 1, (slug, starts, len(hits))
    return hits[0]


def media_id(url):
    return url.split("/media/")[1]


def wix(url, w):
    mid = media_id(url)
    ext = mid.rsplit(".", 1)[-1]
    return f"https://static.wixstatic.com/media/{mid}/v1/fit/w_{w},h_{w * 2},q_85/img.{ext}"


def img_tag(im, alt, sizes="(max-width: 720px) 100vw, 50vw", eager=False, lightbox=True):
    url = im["url"]
    w, h = im.get("width"), im.get("height")
    dims = f' width="{w}" height="{h}"' if w and h else ""
    srcset = f'{wix(url, 800)} 800w, {wix(url, 1600)} 1600w, {wix(url, 2400)} 2400w'
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    tag = f'<img src="{wix(url, 1600)}" srcset="{srcset}" sizes="{sizes}" alt="{E(alt)}"{dims} {load} decoding="async" />'
    return tag


def video_tag(src, label):
    return (
        f'<video controls playsinline preload="metadata" aria-label="{E(label)}">'
        f'<source src="{src}#t=0.5" type="video/mp4" /></video>'
    )


def text_html(blocks):
    out = []
    for b in blocks:
        if isinstance(b, tuple) and b[0] == "h":
            out.append(f"<h3>{E(b[1])}</h3>")
        elif isinstance(b, tuple) and b[0] == "q":
            out.append(f"<blockquote>{E(b[1])}</blockquote>")
        elif isinstance(b, tuple) and b[0] == "ul":
            out.append("<ul>" + "".join(f"<li>{E(x)}</li>" for x in b[1]) + "</ul>")
        else:
            out.append(f"<p>{E(b)}</p>")
    return "".join(out)


# ---------- shared chrome ----------

def head(title, desc, path, og_image=None):
    og = f'<meta property="og:image" content="{og_image}" />' if og_image else ""
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
    <title>{E(title)}</title>
    <meta name="description" content="{E(desc)}" />
    <meta name="robots" content="noindex" />
    <meta name="theme-color" content="#f4f1ea" />
    <meta property="og:type" content="website" />
    <meta property="og:title" content="{E(title)}" />
    <meta property="og:description" content="{E(desc)}" />
    <meta property="og:url" content="https://charlesdavidolivar.com{path}" />
    {og}
    <meta name="twitter:card" content="summary_large_image" />
    <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%230b0f1a'/%3E%3Ctext x='16' y='23' font-family='Arial Black,Arial' font-weight='900' font-size='18' text-anchor='middle' fill='%23f5821f'%3EMP%3C/text%3E%3C/svg%3E" />
    <script type="module" src="/malachi/malachi.js"></script>
  </head>
  <body>
"""


def top(current):
    def link(href, label, key):
        cur = ' aria-current="page"' if key == current else ""
        return f'<a href="{href}"{cur}>{label}</a>'

    return f"""    <a class="skip" href="#main">Skip to content</a>
    <p class="mp-proto">Prototype redesign for review. All content is from <a href="https://www.malachipatton.com/" target="_blank" rel="noopener">malachipatton.com</a>.</p>
    <header class="mp-top">
      <div class="mp-top__in">
        <a class="mp-logo" href="/malachi/">Malachi Patton<span>Advertising · NYC</span></a>
        <nav class="mp-nav" aria-label="Main">
          {link("/malachi/#work", "Work", "work")}
          {link("/malachi/photography/", "Photography", "photography")}
          {link("/malachi/about/", "About", "about")}
          <a href="{RESUME}" target="_blank" rel="noopener">Resume</a>
          <a href="mailto:{EMAIL}">Contact</a>
        </nav>
      </div>
    </header>
"""


def foot():
    return f"""    <footer class="mp-foot">
      <div class="mp-foot__in">
        <p class="eyebrow" style="color:#a8a49b">Let's talk</p>
        <p class="display"><a href="mailto:{EMAIL}">{E(EMAIL)}</a></p>
        <div class="mp-foot__row">
          <span>Malachi Patton · New York City</span>
          <span><a href="{RESUME}" target="_blank" rel="noopener">Resume (PDF) ↗</a> &nbsp;·&nbsp; <a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn ↗</a></span>
        </div>
      </div>
    </footer>
  </body>
</html>
"""


# ---------- projects (in display order) ----------
# Order: advertising campaigns first (he wants a career in advertising),
# strongest proof first, the AI hackathon product and the spec poster series after.

PROJECTS = []

# --- TALLIED ---
s = "tallied"
T = P[s]["images"]
PROJECTS.append(dict(
    slug="tallied", src=s, title="TALLIED",
    kind="Civic campaign · Hackathon", badge="Audience Award",
    line="Tell the city. Get an answer.",
    summary=para(s, "A civic reporting service").replace(" which is built around", ", built around"),
    cover=P[s]["cover_image"],
    facts=[
        ("Context", "Civic by Design 2026 · AIGA New York × Designpreneurs · NYC Government Hackathon"),
        ("Format", "Two days · Team of four · Nov 2026"),  # date: resume
        ("My role", "Brand and campaign, window decal, copy, presentation"),
        ("Outcome", "Winner, Audience Award"),
    ],
    links=[("Presentation (Figma) ↗", "https://www.figma.com/deck/kCwU7hIgbBK5BtYoEc3u0E")],
    hero=dict(kind="img", im=T[0], alt="TALLIED logo: tally marks and the line “Fixed by a neighbor.”"),
    video=dict(src=P[s]["videos"][0], label="TALLIED campaign video"),
    sections=[
        ("The brief", [para(s, "The NYC Office of Technology")]),
        ("The problem", [para(s, "2.5 million New Yorkers can't fully")]),
        ("The insight", [("q", para(s, "The city already has a trusted network")), para(s, "13,000 bodegas")]),
        ("How it works", [para(s, "1 · The neighbor speaks"), para(s, "2 · The city answers"),
                          para(s, "3 · The block sees").replace("and its not just", "and it's not just")]),
        ("The hardest part to design", [("q", para(s, "The window doesn't only say Fixed")), para(s, "Most civic trackers")]),
        ("The identity", [para(s, "TALLIED is past tense"), para(s, "Color — five"), para(s, "City blue #1B44E8"),
                          para(s, "Orange is work-zone orange"), para(s, "Type: Archivo Black")]),
    ],
    gallery=[
        dict(cols=3, ratio="4 / 5", items=[(T[i], f"TALLIED poster, {lang}") for i, lang in
                            zip(range(1, 7), ["English", "Spanish", "Bengali", "Arabic", "Russian", "Chinese"])]),
    ],
    sections2=[
        ("The campaign", [para(s, "Six posters in English")]),
    ],
    gallery2=[
        dict(cols=2, items=[(T[7], "TALLIED billboard"), (T[8], "TALLIED window decal")]),
        dict(cols=2, items=[(T[9], "The TALLIED slip scanner and stubs"), (T[10], "TALLIED paper slips being filled in")]),
        dict(cols=3, items=[(T[i], "TALLIED in place on a New York street") for i in (11, 12, 14, 15, 18, 19)]),
    ],
    role=[para(s, "I co-designed the brand"),
          ("ul", [para(s, "- The window decal")[2:], para(s, "- The color system")[2:],
                  "Came up with the name TALLIED", "Designed the final presentation"])],
    outcome=[para(s, "Audience Award, voted by")],
    credits=[("Nour Mohsen", "Concept and system design"), ("Aarohi Lal", "Brand and campaign, posters"),
             ("Isik Erturk", "Logo and slips"), ("Malachi Patton", "Brand and campaign, window decal, copy, presentation")],
))

# --- The Black Canon ---
s = "the-black-canon-moments-frozen-in-time"
V = P[s]["videos"]
PROJECTS.append(dict(
    slug="the-black-canon", src=s, title="The Black Canon",
    kind="Client campaign · Film", badge="Produced",
    line="Moments Frozen In Time.",
    summary="A two-film campaign that makes people care about an archive of Black art, film and history they didn't know existed.",  # rephrased from his Problem section
    cover=None, cover_video=V[1],
    facts=[
        ("Client", "The Black Canon"),
        ("Agency", "100 Roses from Concrete · May – Jul 2026"),  # resume
        ("My role", "Copywriter: research, scripts, ad copy, storyboards; shot video on set"),  # resume + site
        ("Outcome", "Both films were selected by the client and produced."),
    ],
    links=[],
    hero=dict(kind="video", src=V[0], label="The Black Canon, film 1"),
    sections=[
        ("The problem", [
            # Run-on split into two sentences; otherwise verbatim.
            para(s, "The Black Canon preserves").replace("history they have an archive", "history. They have an archive"),
        ]),
        ("The idea", [para(s, "We positioned the collection"), para(s, "That thinking shaped a two-film campaign")]),
    ],
    gallery=[dict(cols=1, items=[], videos=[(V[1], "The Black Canon, film 2")])],
    role=[para(s, "Copywriter. I helped"),
          # resume bullets
          ("ul", ["Wrote scripts and ad copy for The Black Canon’s digital and social campaign, from research and storyboards to production.",
                  "Presented concepts to the client with the creative team; turned revisions around same or next day.",
                  "Supported two films from pre-production through the shoot, and shot video on set."])],
    outcome=[para(s, "Both films were selected")],
    credits=[("Account managers", "Sydney Spotts, Merina Begum"), ("Art directors", "Cing Dim, Nicole Rosas, Amy Le"),
             ("Copywriters", "Chelsea Edwards, Malachi Patton, Ilyssa Pitzer"),
             ("Production", "Maya Dubose, Marilyn Gayosso, Ethan Hutchins"),
             ("Project managers", "Mehmet Vardal, Nicholas Fernandez"),
             ("Strategy", "Gregery Clemons Jr, Yukta Kulkarni")],
    credits_by_role=True,
))

# --- REPLY. ---
s = "civic-by-design"
R = P[s]["images"]
PROJECTS.append(dict(
    slug="reply", src=s, title="REPLY.",
    kind="Brand · Figma Challenge", badge=None,
    line="A civic brand built on honesty instead of reassurance.",
    summary=para(s, "REPLY. doesn’t promise").split(" An officer")[0],
    cover=P[s]["cover_image"],
    facts=[
        ("Context", "Figma Challenge · Civic by Design"),
        ("Brief", "Design a creative noise complaint solution where New Yorkers actually get closure."),
        ("Deliverables", "Brand, two posters"),
    ],
    links=[],
    hero=dict(kind="img", im=R[2], alt="Both REPLY. posters on a subway platform wall"),
    sections=[
        ("The challenge", [para(s, "New Yorkers file roughly"), para(s, "Design a creative noise")]),
        ("The solution", [para(s, "REPLY. doesn’t promise"), para(s, "The name is the one word")]),
        ("Strategy", [para(s, "Most responses to this brief"), para(s, "Two posters built as opposites")]),
    ],
    gallery=[dict(cols=2, items=[(R[0], "REPLY. poster: a small orange 137 over a ghosted 21,466"),
                                 (R[1], "REPLY. poster: “You filed. Here’s what happened.” on flat orange")])],
    sections2=[
        ("The system", [para(s, "Colors with a civic claim"), para(s, "Type as the whole system"), para(s, "Every number sourced")]),
    ],
))

# --- Fentanyl ---
s = "fentanyl-project"
F = P[s]["images"]
PROJECTS.append(dict(
    slug="fentanyl", src=s, title="Fentanyl Project",
    kind="Public awareness · Posters", badge=None,
    line="Typography that carries the entire message.",  # from his Solution: "I wanted the typography to carry the entire message"
    summary="Three typography-only posters for New Yorkers aged 18–40, each showing a hidden way fentanyl reaches people: injection, pills and powder.",  # condensed from his Solution and Target Audience
    cover=P[s]["cover_image"],
    facts=[
        ("Audience", "Adults aged 18–40 in NYC"),
        ("Deliverables", "Three typographic posters"),
        ("My role", "Designer, copywriter and strategist"),
    ],
    links=[],
    hero=None,
    gallery_first=[dict(cols=3, items=[(F[0], "Fentanyl poster: type shaped into a syringe"),
                                       (F[1], "Fentanyl poster: type shaped into pills"),
                                       (F[2], "Fentanyl poster: type shaped into a pile of powder")])],
    sections=[
        ("The problem", [para(s, "According to the NYC Department")]),
        ("Why fentanyl", [para(s, "For this campaign, I selected fentanyl")]),
        ("The solution", [para(s, "For this campaign I wanted the typography")
                          .replace("Rather than relying on graphic image I wanted the words themselves construct",
                                   "Rather than relying on a graphic image, I wanted the words themselves to construct")]),
    ],
))

# --- CityTechLink ---
s = "citytechlink"
C = P[s]["images"]
PROJECTS.append(dict(
    slug="citytechlink", src=s, title="CityTechLink",
    kind="Product · AI Hackathon", badge="3rd place",
    line="Turning the commute into study time.",  # rephrased from his Overview
    summary=para(s, "City Tech students spend hours"),
    cover=P[s]["cover_image"],
    facts=[
        ("Context", "AI Design Hackathon · Designpreneurs × COMD, NYC College of Technology"),
        ("Timeline", "Under 24 hours · Apr 2026"),  # date: resume
        ("My role", "Co-developer"),  # resume
        ("Tools", "Claude, ChatGPT, Gemini, Lovable, Luma AI, Flora, Gamma"),
        ("Outcome", "3rd place"),
    ],
    links=[],
    hero=dict(kind="video", src=P[s]["videos"][0], label="CityTechLink pitch video"),
    sections=[
        ("The problem", [para(s, "City Tech students are commuters").replace("one direction ,", "one direction,"),
                         para(s, "After speaking with classmates")]),
        ("Our thinking", [("q", "The commute already happens."), para(s, "The core insight driving"), para(s, "We also knew that any solution")]),
        ("The solution", [para(s, "CityTechLink is a two-part system"),
                          ("h", "Track 1 — The app"), para(s, "The CityTechLink mobile app"), para(s, "Beyond studying")]),
    ],
    gallery=[dict(cols=2, items=[(C[0], "CityTechLink app screens: onboarding and home"),
                                 (C[1], "CityTechLink app screens: study session")])],
    sections2=[("", [("h", "Track 2 — The Commute Hub"), para(s, "The CityTechLink Commute Hub")])],
    gallery2=[dict(cols=2, items=[(C[2], "Commute Hub display at Jay Street–MetroTech station"),
                                  (C[3], "CityTechLink interface: “Play together. Talk only if you want.”")])],
    role=["Built and presented a working prototype, PRD and pitch video in under 24 hours using Claude, ChatGPT, Gemini, Lovable and Luma."],  # resume
    extra2=[("How it's built", [para(s, "The platform is powered by four AI")])],
    outcome=[para(s, "CityTechLink was developed in under 24 hours")],
    extra=[("Deliverables", [para(s, "Live clickable prototype")])],
    credits=[("Team", "Malachi Patton, Valeria Lee, Vicky Dominguez")], credits_by_role=True,
))

# --- OHG ---
s = "ohg-campaign"
O = P[s]["images"]
PROJECTS.append(dict(
    slug="obesity-without-stigma", src=s, title="Obesity Without Stigma",  # resume name; "OHG Campaign" on his site
    kind="Health campaign · Omnicom Health", badge="2nd place",
    line="Small steps add up.",  # headline from his posters
    summary=para(s, "Inspire patients and HCPs").replace("HCPs", "healthcare providers (HCPs)"),
    cover=P[s]["cover_image"],
    facts=[
        ("Context", "Omnicom Health Brand Challenge · Oct – Nov 2025"),  # resume
        ("Audience", "Individuals and communities seeking professional weight-loss support"),
        ("My role", "Copywriter and designer: campaign copy, the poster, the icon set and every mock-up"),  # resume
        ("Outcome", "2nd place"),  # resume
    ],
    links=[],
    hero=dict(kind="img", im=O[3], alt="Obesity Without Stigma billboard: “Small steps add up. Earn rewards when you fight obesity!”"),
    sections=[
        ("The problem", [para(s, "Obesity is often viewed")]),
        ("The insight", [para(s, "Through research and team discussion")]),
        ("Strategic idea", [para(s, "Our strategy centered")]),
        ("Execution", [para(s, "To bring the idea to life")]),
    ],
    gallery=[dict(cols=3, items=[(O[1], "OHG poster: doctor and patient shaking hands"),
                                 (O[2], "OHG poster: “Small steps add up”"),
                                 (O[4], "OHG recipe card")], videos=[]),
             dict(cols=1, items=[(O[0], "OHG rewards app screens")], videos=[(P[s]["videos"][0], "OHG campaign video")]),
             dict(cols=3, items=[(O[5], "OHG poster at a subway entrance"), (O[6], "OHG digital billboard on the street"),
                                 (O[7], "OHG social post")])],
    outcome=["2nd place, Omnicom Health Brand Challenge."],  # resume
    extra=[("Reflection", [para(s, "This project strengthened")])],
    credits=[("COMD team", "Erika Maza, Melissa Marana, Shay Paz, Miranda Norris, Amir Gamble and Malachi Patton")],
    credits_by_role=True,
))

# --- Invisible Poverty ---
s = "invisible-poverty"
I = P[s]["images"]
PROJECTS.append(dict(
    slug="invisible-poverty", src=s, title="Invisible Poverty",
    kind="Awareness campaign · Photography", badge=None,
    line="Making the invisible visible.",  # from his overview
    summary="An awareness campaign that humanizes student poverty through documentary-style photography and data-driven facts.",  # condensed from his overview
    cover=P[s]["cover_image"],
    facts=[
        ("My role", "Solo project, full creative control"),
        ("Deliverables", "Posters, billboards, social posts, documentary photography, website"),
    ],
    links=[],
    hero=dict(kind="img", im=I[20], alt="Invisible Poverty billboard mockup"),
    sections=[
        ("Overview", [para(s, "My project is focused on invisible poverty")]),
        ("Strategy", [para(s, "This awareness campaign aims")
                      .replace("This project will contain", "The project contains")
                      .replace("I will also build a website that contains", "A campaign website carries")]),
    ],
    gallery=[dict(cols=5, ratio="9 / 16", items=[(I[i], "Invisible Poverty poster, black-and-white portrait with headline") for i in range(5)]),
             dict(cols=2, items=[(I[5], "Invisible Poverty billboard: “The heaviest backpack is the one nobody else can see”"),
                                 (I[6], "Invisible Poverty billboard: “How do you do homework if you are homeless”")]),
             dict(cols=3, items=[(I[12], "Invisible Poverty poster in a bus shelter"), (I[13], "Invisible Poverty poster on the street"),
                                 (I[19], "Invisible Poverty poster mockup")]),
             dict(cols=1, items=[(I[22], "Invisible Poverty campaign website on a laptop")])],
))

# --- Nike ---
s = "nike"
N = P[s]["images"]
PROJECTS.append(dict(
    slug="nike", src=s, title="Nike: Play for the World",
    kind="Spec campaign · Posters", badge=None,
    line=para(s, "When the ball becomes the world").split(".")[0] + ".",
    summary="A poster series that connects each athlete's moment of action to the world they represent.",  # condensed from his Solution
    cover=P[s]["cover_image"],
    facts=[
        ("Audience", "Performance-driven high school and emerging professional athletes"),
        ("Deliverables", "Four posters"),
        ("My role", "Designer, copywriter, strategist"),
    ],
    links=[],
    hero=None,
    gallery_first=[dict(cols=4, ratio="2 / 3", items=[(N[i], "Play for the World poster") for i in range(4)])],
    sections=[
        ("The problem", [para(s, "Nike has long owned performance")]),
        ("Audience", [para(s, "The target audience is")]),
        ("The solution", [para(s, "The solution that I have")
                          .replace("The solution that I have for this problem is by visually integrating",
                                   "My solution visually integrates")]),
        ("Why it matters", [para(s, "When the ball becomes the world")]),
    ],
))


ORDER = ["tallied", "the-black-canon", "obesity-without-stigma", "reply", "citytechlink", "fentanyl", "invisible-poverty", "nike"]
PROJECTS.sort(key=lambda p: ORDER.index(p["slug"]))

# ---------- render ----------

CARD_COVERS = {
    "tallied": [P["tallied"]["images"][20]],
    "reply": [P["civic-by-design"]["images"][2]],
    "fentanyl": P["fentanyl-project"]["images"][:3],
    "obesity-without-stigma": [P["ohg-campaign"]["images"][3]],
    "invisible-poverty": [P["invisible-poverty"]["images"][5]],
    "nike": P["nike"]["images"][:4],
}


def card(p, n, featured=False):
    badge = f'<span class="mp-card__badge">{E(p["badge"])}</span>' if p.get("badge") else ""
    covers = CARD_COVERS.get(p["slug"])
    if covers:
        per = 100 // len(covers)
        sz = "(max-width: 720px) " + (f"{per}vw, " if len(covers) > 1 else "100vw, ") + ("100vw" if featured else f"{50 // len(covers)}vw")
        media = "".join(img_tag(im, f'{p["title"]}: campaign image', sizes=sz, eager=featured) for im in covers)
        if len(covers) > 1:
            media = f'<div class="mp-card__set">{media}</div>'
    elif p.get("cover"):
        media = img_tag({"url": p["cover"]}, f'{p["title"]} cover',
                        sizes="(max-width: 720px) 100vw, " + ("100vw" if featured else "50vw"), eager=featured)
    else:
        media = (f'<video muted playsinline loop preload="metadata" aria-label="{E(p["title"])} film still" '
                 f'data-hover-play><source src="{p["cover_video"]}#t=4" type="video/mp4" /></video>')
    return f"""        <a class="mp-card" href="/malachi/work/{p["slug"]}/">
          <div class="mp-card__img">{media}{badge}</div>
          <div class="mp-card__body"><h3><span class="mp-card__n">{n:02d}</span>{E(p["title"])}</h3><span class="mp-card__kind">{E(p["kind"])}</span></div>
          <p class="mp-card__line">{E(p["summary"] if featured else p["line"])}</p>
        </a>
"""


def gallery_html(groups):
    out = []
    for g in groups or []:
        cols = g.get("cols", 2)
        figs = []
        for im, alt in g.get("items", []):
            sizes = "(max-width: 640px) 100vw, " + f"{max(20, 100 // cols)}vw"
            figs.append(f'<figure><button type="button" class="lb-btn" data-lb="{wix(im["url"], 2400)}" aria-label="View larger: {E(alt)}">'
                        f'{img_tag(im, alt, sizes=sizes)}</button></figure>')
        for src, label in g.get("videos", []):
            figs.append(f'<figure class="wide">{video_tag(src, label)}<figcaption>{E(label)}</figcaption></figure>')
        ratio = f';--ratio:{g["ratio"]}' if g.get("ratio") else ""
        cls = "cs-media has-ratio" if ratio else "cs-media"
        out.append(f'<div class="{cls}" style="--cols:{cols}{ratio}">{"".join(figs)}</div>')
    return "\n".join(out)


def section(label, blocks):
    head = f"<h2>{E(label)}</h2>" if label else "<div></div>"
    return f'<section class="cs-body{" cs-body--cont" if not label else ""}">{head}<div class="cs-text">{text_html(blocks)}</div></section>'


def project_page(p, nxt):
    facts = "".join(
        f'<div class="{"is-outcome" if k == "Outcome" else ""}"><dt>{E(k)}</dt><dd>{E(v)}</dd></div>' for k, v in p["facts"])
    links = ""
    if p.get("links"):
        links = '<ul class="cs-links">' + "".join(
            f'<li><a class="btn btn--solid" href="{h}" target="_blank" rel="noopener">{E(t)}</a></li>' for t, h in p["links"]) + "</ul>"

    hero = ""
    h = p.get("hero")
    if h and h["kind"] == "img":
        hero = f'<div class="cs-hero-media">{img_tag(h["im"], h["alt"], sizes="(max-width: 1320px) 100vw, 1320px", eager=True)}</div>'
    elif h and h["kind"] == "video":
        hero = f'<div class="cs-hero-media">{video_tag(h["src"], h["label"])}</div>'

    body = [gallery_html(p.get("gallery_first"))]
    if p.get("video"):
        body.append(f'<div class="cs-media" style="--cols:1"><figure class="wide">{video_tag(p["video"]["src"], p["video"]["label"])}'
                    f'<figcaption>{E(p["video"]["label"])}</figcaption></figure></div>')
    body += [section(l, b) for l, b in p["sections"]]
    body.append(gallery_html(p.get("gallery")))
    body += [section(l, b) for l, b in p.get("sections2", [])]
    body.append(gallery_html(p.get("gallery2")))
    for l, b in p.get("extra2", []):
        body.append(section(l, b))
    if p.get("role"):
        body.append(section("My role", p["role"]))
    for l, b in p.get("extra", []):
        body.append(section(l, b))
    if p.get("outcome"):
        body.append(section("Outcome", p["outcome"]))
    if p.get("credits"):
        rows = "".join(f"<li><span>{E(a)}</span><strong>{E(b)}</strong></li>" if p.get("credits_by_role")
                       else f"<li><strong>{E(a)}</strong><span>{E(b)}</span></li>" for a, b in p["credits"])
        body.append(f'<section class="cs-body"><h2>Credits</h2><ul class="cs-credits">{rows}</ul></section>')

    og = wix((CARD_COVERS.get(p["slug"]) or [{"url": p["cover"]}])[0]["url"], 1200) if p.get("cover") else None
    nxt_cover = (CARD_COVERS.get(nxt["slug"]) or ([{"url": nxt["cover"]}] if nxt.get("cover") else []))
    nxt_media = img_tag(nxt_cover[0], "", sizes="(max-width: 720px) 100vw, 40vw") if nxt_cover else ""
    return (
        head(f'{p["title"]} — Malachi Patton, Advertising', p["summary"], f'/malachi/work/{p["slug"]}/', og)
        + top("work")
        + f"""    <main id="main">
      <header class="cs-head">
        <p class="eyebrow"><a href="/malachi/#work">Work</a> / {E(p["kind"])}</p>
        <h1 class="display">{E(p["title"])}</h1>
        <p class="cs-head__line"><strong>{E(p["line"])}</strong> {E(p["summary"]) if p["summary"] != p["line"] else ""}</p>
        {links}
      </header>
      <dl class="cs-facts">{facts}</dl>
      {hero}
      {"".join(body)}
      <a class="cs-next" href="/malachi/work/{nxt["slug"]}/">
        <div><p class="eyebrow">Next project</p><p class="display">{E(nxt["title"])}&nbsp;→</p><p class="cs-next__line">{E(nxt["line"])}</p></div>
        <div class="cs-next__img">{nxt_media}</div>
      </a>
    </main>
"""
        + foot()
    )


def home_page():
    home = SRC["home"]["sections"]
    cards = "".join(card(p, i + 1, featured=(i == 0)) for i, p in enumerate(PROJECTS))
    return (
        head("Malachi Patton — Advertising, New York City",
             "Malachi Patton is a visual designer and copywriter in New York City, working in advertising. BFA in Communication Design, NYC College of Technology (CUNY).",
             "/malachi/", wix(CARD_COVERS["tallied"][0]["url"], 1200))
        + top("home")
        + f"""    <main id="main">
      <section class="mp-hero">
        <p class="eyebrow">Advertising · New York City</p>
        <h1 class="display">Malachi Patton<em>.</em></h1>
        <div class="mp-hero__row">
          <p class="mp-hero__lede">I write, design and build strategy for advertising that tells stories, inspires action, and builds relationships between brands and their audiences.</p>
          <p class="mp-hero__meta">Visual designer &amp; copywriter. BFA in Communication Design, New York City College of Technology (CUNY), 2026. <a href="/malachi/about/">About me</a> · <a href="{RESUME}" target="_blank" rel="noopener">Resume (PDF)</a></p>
        </div>
      </section>
      <ul class="mp-proof" aria-label="Recognition">
        <li><strong>Audience Award</strong><span>TALLIED · Civic by Design 2026, AIGA New York × Designpreneurs</span></li>
        <li><strong>2nd place</strong><span>Obesity Without Stigma · Omnicom Health Brand Challenge</span></li>
        <li><strong>3rd place</strong><span>CityTechLink · AI Design Hackathon, Designpreneurs × COMD</span></li>
        <li><strong>Produced</strong><span>The Black Canon · both films selected by the client</span></li>
      </ul>
      <div class="mp-section-head" id="work"><h2>Selected work</h2><p>{len(PROJECTS)} projects</p></div>
      <div class="mp-grid">
{cards}      </div>
      <a class="mp-band" href="/malachi/photography/">
        <div><p class="eyebrow">Also</p><p class="display">Photography →</p>
        <p class="mp-band__line">Photography has taught me how to pay attention to detail, capture emotion, and tell stories through visuals.</p></div>
        <div class="mp-band__strip">{"".join(img_tag(im, "", sizes="200px") for im in [PH[i] for i in (4, 16, 27, 41)])}</div>
      </a>
    </main>
"""
        + foot()
    )


PH = P["photography"]["images"]
# Curated first view (15 of 48). Order is mine; Malachi should make the final selection.
PH_PICKS = [0, 4, 5, 1, 9, 11, 16, 27, 24, 28, 31, 41, 35, 45, 15]
# Two images are tiny at origin (240x320, 300x400) and are left out entirely.
PH_REST = [i for i in range(len(PH)) if i not in PH_PICKS and (PH[i].get("width") or 0) >= 800]


def photo_page():
    def btn(i):
        im = PH[i]
        alt = f"Photograph {i + 1} by Malachi Patton"
        return (f'<button type="button" data-lb="{wix(im["url"], 2400)}" aria-label="View larger: {alt}">'
                f'{img_tag(im, alt, sizes="(max-width: 700px) 100vw, 33vw")}</button>')
    picks = "".join(btn(i) for i in PH_PICKS)
    rest = "".join(btn(i) for i in PH_REST)
    return (
        head("Photography — Malachi Patton", "Photography by Malachi Patton, New York City.", "/malachi/photography/",
             wix(PH[4]["url"], 1200))
        + top("photography")
        + f"""    <main id="main">
      <header class="ph-head">
        <p class="eyebrow">Photography</p>
        <h1 class="display">The vision behind the frame.</h1>
        <p class="cs-head__line">Photography has taught me how to pay attention to detail, capture emotion, and tell stories through visuals. It allows me to see the world from different perspectives and understand how a single image can communicate a powerful message.</p>
      </header>
      <div class="ph-grid">{picks}</div>
      <details class="ph-more">
        <summary class="btn">Show all {len(PH_PICKS) + len(PH_REST)} photos</summary>
        <div class="ph-grid">{rest}</div>
      </details>
    </main>
"""
        + foot()
    )


# All from his resume ("Designed Resume 2027").
RESUME_ROWS = {
    "Recognition": [
        ("Audience Award", "TALLIED · Civic by Design 2026, AIGA NY × Designpreneurs", "Nov 2026"),
        ("3rd place", "CityTechLink · Designpreneurs AI Hackathon", "Apr 2026"),
        ("2nd place", "Obesity Without Stigma · Omnicom Health Brand Challenge", "Oct – Nov 2025"),
    ],
    "Experience": [
        ("Copywriter", "100 Roses from Concrete · New York, NY. Scripts and ad copy for The Black Canon’s digital and social campaign; presented concepts to the client; shot video on set.", "May – Jul 2026"),
        ("Design Intern", "NYPIRG (New York Public Interest Research Group). Social media infographics on voting rights, The People’s Money and NYPIRG events; turned policy statistics into data visualizations for a general audience.", "Sep – Dec 2025"),
        ("Library Assistant", "Brooklyn Educational Opportunity Center. Library resources, tech support, student records, exam proctoring.", "Oct 2023 – Present"),
    ],
    "Education": [
        ("BFA, Communication Design", "New York City College of Technology (CUNY) · Brooklyn, NY", "May 2026"),
    ],
    "Volunteering": [
        ("Photographer & Videographer", "Area Youth Ministry. Shot two youth volleyball tournaments; edited the highlight video.", "2025"),
    ],
}
RESUME_SKILLS = [
    ("Design", "Branding, campaign design, typography, layout, data visualization, web design, photography"),
    ("Writing", "Copywriting, ad & social copy, video scripts, campaign concepts, client presentations"),
    ("Software", "Photoshop, Illustrator, InDesign, Lightroom, Premiere Pro, Figma, PowerPoint, Excel, Outlook"),
    ("AI tools", "Claude, ChatGPT, Gemini, Lovable (prototyping), Luma, Flora, Magnific (image & video)"),
]


def resume_html():
    blocks = []
    for label, rows in RESUME_ROWS.items():
        items = "".join(f'<li><div><strong>{E(a)}</strong><p>{E(b)}</p></div><span>{E(c)}</span></li>' for a, b, c in rows)
        blocks.append(f'<section class="cs-body"><h2>{E(label)}</h2><ul class="rs-list">{items}</ul></section>')
        if label == "Experience":
            skills = "".join(f"<div><dt>{E(a)}</dt><dd>{E(b)}</dd></div>" for a, b in RESUME_SKILLS)
            blocks.append(f'<section class="cs-body"><h2>Skills &amp; tools</h2><dl class="rs-skills">{skills}</dl></section>')
    return "\n".join(blocks)


def about_page():
    about = SRC["about"]["paragraphs"]
    vision = SRC["home"]["sections"][2]
    portrait = {"url": vision["image"]["url"]}
    mission1 = about[0]
    mission2 = about[1].replace("​", "").replace(" ", " ")
    photo_part, growth = mission2.split("audiences. I hope")
    photo_part += "audiences."
    growth = "I hope" + growth
    intro = vision["paragraphs"][0].replace(" ", " ").replace("  ", " ").strip()
    return (
        head("About — Malachi Patton, Advertising", intro, "/malachi/about/", wix(portrait["url"], 1200))
        + top("about")
        + f"""    <main id="main">
      <div class="ab">
        <div>
          <div class="ab__photo">{img_tag(portrait, "Portrait of Malachi Patton", sizes="(max-width: 820px) 100vw, 40vw", eager=True)}</div>
          <ul class="ab__list">
            <li><span>Title</span>Visual Designer &amp; Copywriter</li>
            <li><span>Based in</span>New York, NY</li>
            <li><span>Email</span><a href="mailto:{EMAIL}">{E(EMAIL)}</a></li>
            <li><span>LinkedIn</span><a href="{LINKEDIN}" target="_blank" rel="noopener">malachi-patton ↗</a></li>
            <li><span>Resume</span><a href="{RESUME}" target="_blank" rel="noopener">PDF ↗</a></li>
          </ul>
        </div>
        <div>
          <p class="eyebrow">About</p>
          <h1 class="display">Hi, I'm Malachi.</h1>
          <div class="cs-text">
            <p>{E(intro)}</p>
            <h3>My mission</h3>
            <p>{E(mission1)}</p>
            <h3>Why photography</h3>
            <p>{E(photo_part)}</p>
            <p>{E(growth)}</p>
          </div>
          <ul class="cs-links"><li><a class="btn btn--solid" href="/malachi/#work">See the work</a></li><li><a class="btn" href="{RESUME}" target="_blank" rel="noopener">Resume (PDF)</a></li><li><a class="btn" href="mailto:{EMAIL}">Email me</a></li></ul>
        </div>
      </div>
      <div class="rs">{resume_html()}</div>
    </main>
"""
        + foot()
    )


def write(rel, text):
    out = ROOT / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    print("wrote", out.relative_to(ROOT.parent))


if __name__ == "__main__":
    write("index.html", home_page())
    write("about/index.html", about_page())
    write("photography/index.html", photo_page())
    # The OHG page was renamed; keep the old URL working.
    write("work/ohg/index.html", '<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex">'
          '<meta http-equiv="refresh" content="0; url=/malachi/work/obesity-without-stigma/">'
          '<title>Moved</title>'
          '<a href="/malachi/work/obesity-without-stigma/">Moved to Obesity Without Stigma</a>\n')
    for i, p in enumerate(PROJECTS):
        write(f"work/{p['slug']}/index.html", project_page(p, PROJECTS[(i + 1) % len(PROJECTS)]))
