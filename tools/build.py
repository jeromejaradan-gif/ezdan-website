# -*- coding: utf-8 -*-
"""Static site builder for the Ezdan website.  Usage: python3 tools/build.py [outdir]"""
import hashlib, json, os, re, shutil, sys, html
from datetime import date
sys.path.insert(0, os.path.dirname(__file__))
from data import SITE, LANGS, LANG_NAME, UI, STREAMS, COURSES, GUIDES
from seo_content import SEO
from seo_titles import TITLES
from articles import ARTICLES
GL = {'en': ('Career guides', 'Practical guides to courses, careers and certifications in Kerala and the Gulf.', 'Read the guide', 'Courses mentioned in this guide', 'More career guides', 'Published'),
      'ml': ('കരിയർ ഗൈഡുകൾ', 'കേരളത്തിലെയും ഗൾഫിലെയും കോഴ്സുകൾ, കരിയർ, സർട്ടിഫിക്കേഷനുകൾ – പ്രായോഗിക ഗൈഡുകൾ.', 'ഗൈഡ് വായിക്കുക', 'ഈ ഗൈഡിലെ കോഴ്സുകൾ', 'കൂടുതൽ ഗൈഡുകൾ', 'പ്രസിദ്ധീകരിച്ചത്'),
      'hi': ('करियर गाइड', 'केरल और खाड़ी देशों में कोर्स, करियर और सर्टिफिकेशन पर व्यावहारिक गाइड।', 'गाइड पढ़ें', 'इस गाइड में बताए गए कोर्स', 'और करियर गाइड', 'प्रकाशित')}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "docs")
TODAY = date.today().isoformat()
E = html.escape

UI2 = {
 "en": {"kw_t": "Popular courses in Kollam", "guides": "Detailed guides on our student blog", "panel_t": "Find the right course", "panel_p": "Pick a stream and a course to see the details.", "stream": "Stream", "course": "Course", "view": "View course details",
        "f1": "Programmes", "f2": "Career streams", "f3": "Free counselling", "yes": "Yes",
        "trust": "Our students work with companies such as", "streams_sub": "Four career streams, from first job to senior international certification.",
        "feat_t": "Popular courses", "feat_sub": "Courses students ask about most.", "key": "Key information", "k_type": "Programme type", "k_stream": "Stream",
        "k_loc": "Location", "k_cert": "Certificate", "k_fee": "Fees and batch dates", "k_fee_v": "Confirmed at free counselling", "k_couns": "Career counselling", "k_couns_v": "Free",
        "t_dip": "Diploma programme", "t_intl": "International certification route", "t_short": "Short course", "overview": "Overview", "loc_v": "Moonamkutty, Kollam, Kerala",
        "why_sub": "What you get when you train with Ezdan."},
 "ml": {"kw_t": "കൊല്ലത്തെ ജനപ്രിയ കോഴ്സുകൾ", "guides": "സ്റ്റുഡന്റ് ബ്ലോഗിലെ വിശദമായ ഗൈഡുകൾ", "panel_t": "ശരിയായ കോഴ്സ് കണ്ടെത്തുക", "panel_p": "വിവരങ്ങൾ കാണാൻ ഒരു മേഖലയും കോഴ്സും തിരഞ്ഞെടുക്കുക.", "stream": "മേഖല", "course": "കോഴ്സ്", "view": "കോഴ്സ് വിവരങ്ങൾ കാണുക",
        "f1": "പ്രോഗ്രാമുകൾ", "f2": "കരിയർ മേഖലകൾ", "f3": "സൗജന്യ കൗൺസലിംഗ്", "yes": "ഉണ്ട്",
        "trust": "ഞങ്ങളുടെ വിദ്യാർത്ഥികൾ ജോലി ചെയ്യുന്ന ചില സ്ഥാപനങ്ങൾ", "streams_sub": "ആദ്യ ജോലി മുതൽ സീനിയർ ഇന്റർനാഷണൽ സർട്ടിഫിക്കേഷൻ വരെ — നാല് കരിയർ മേഖലകൾ.",
        "feat_t": "ജനപ്രിയ കോഴ്സുകൾ", "feat_sub": "വിദ്യാർത്ഥികൾ ഏറ്റവും കൂടുതൽ അന്വേഷിക്കുന്ന കോഴ്സുകൾ.", "key": "പ്രധാന വിവരങ്ങൾ", "k_type": "പ്രോഗ്രാം തരം", "k_stream": "മേഖല",
        "k_loc": "സ്ഥലം", "k_cert": "സർട്ടിഫിക്കറ്റ്", "k_fee": "ഫീസും ബാച്ച് തീയതിയും", "k_fee_v": "സൗജന്യ കൗൺസലിംഗിൽ സ്ഥിരീകരിക്കും", "k_couns": "കരിയർ കൗൺസലിംഗ്", "k_couns_v": "സൗജന്യം",
        "t_dip": "ഡിപ്ലോമ പ്രോഗ്രാം", "t_intl": "ഇന്റർനാഷണൽ സർട്ടിഫിക്കേഷൻ", "t_short": "ഷോർട്ട് കോഴ്സ്", "overview": "അവലോകനം", "loc_v": "മൂന്നാംകുറ്റി, കൊല്ലം, കേരളം",
        "why_sub": "Ezdan-ൽ പഠിക്കുമ്പോൾ നിങ്ങൾക്ക് ലഭിക്കുന്നത്."},
 "hi": {"kw_t": "कोल्लम में लोकप्रिय कोर्स", "guides": "हमारे स्टूडेंट ब्लॉग पर विस्तृत गाइड", "panel_t": "सही कोर्स खोजें", "panel_p": "विवरण देखने के लिए स्ट्रीम और कोर्स चुनें।", "stream": "स्ट्रीम", "course": "कोर्स", "view": "कोर्स विवरण देखें",
        "f1": "प्रोग्राम", "f2": "करियर स्ट्रीम", "f3": "मुफ़्त काउंसलिंग", "yes": "हाँ",
        "trust": "हमारे छात्र इन जैसी कंपनियों में काम करते हैं", "streams_sub": "पहली नौकरी से सीनियर इंटरनेशनल सर्टिफिकेशन तक — चार करियर स्ट्रीम।",
        "feat_t": "लोकप्रिय कोर्स", "feat_sub": "छात्र सबसे ज़्यादा इन कोर्स के बारे में पूछते हैं।", "key": "मुख्य जानकारी", "k_type": "प्रोग्राम प्रकार", "k_stream": "स्ट्रीम",
        "k_loc": "स्थान", "k_cert": "सर्टिफिकेट", "k_fee": "फीस और बैच तारीखें", "k_fee_v": "मुफ़्त काउंसलिंग में पक्की होती हैं", "k_couns": "करियर काउंसलिंग", "k_couns_v": "मुफ़्त",
        "t_dip": "डिप्लोमा प्रोग्राम", "t_intl": "इंटरनेशनल सर्टिफिकेशन", "t_short": "शॉर्ट कोर्स", "overview": "परिचय", "loc_v": "मूनमकुट्टी, कोल्लम, केरल",
        "why_sub": "Ezdan में पढ़ने पर आपको क्या मिलता है।"},
}
_F = "https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@600;700;800&family=Source+Sans+3:wght@400;600;700"
FONTS = {"en": _F + "&display=swap", "ml": _F + "&family=Noto+Sans+Malayalam:wght@400;600;700&display=swap", "hi": _F + "&family=Noto+Sans+Devanagari:wght@400;600;700&display=swap"}
STREAM_ICON = {"safety": "helmet", "engg": "gauge", "mgmt": "box", "intl": "globe"}

ICONS = {
 "helmet": '<path d="M4 17h16M6 17v-3a6 6 0 0 1 12 0v3M10 8V6h4v2"/>',
 "flame": '<path d="M12 3c1 4 5 5 5 10a5 5 0 0 1-10 0c0-3 2-4 2-7 1 1 2 2 3 4 0-3 0-5 0-7z"/>',
 "cross": '<path d="M9 3h6v6h6v6h-6v6H9v-6H3V9h6z"/>',
 "pipe": '<path d="M3 8h8v8h10M3 12h4M17 12v8"/><circle cx="11" cy="8" r="2"/>',
 "gauge": '<path d="M4 16a8 8 0 1 1 16 0"/><path d="M12 16l4-5"/>',
 "beam": '<path d="M3 6h18M3 18h18M7 6v12M17 6v12M7 6l10 12"/>',
 "bolt": '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
 "plan": '<path d="M4 4h16v16H4zM4 10h7v10M11 4v6h9"/>',
 "ruler": '<path d="M3 17L17 3l4 4L7 21zM7 13l2 2M10 10l2 2M13 7l2 2"/>',
 "rig": '<path d="M12 2L6 22M12 2l6 20M8 14h8M9 9h6M4 22h16"/>',
 "box": '<path d="M3 7l9-4 9 4v10l-9 4-9-4zM3 7l9 4 9-4M12 11v10"/>',
 "hospital": '<path d="M4 21V5h16v16M9 21v-5h6v5M10 9h4M12 7v4"/>',
 "star": '<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"/>',
 "cap": '<path d="M2 9l10-5 10 5-10 5zM6 11v5c3 2 9 2 12 0v-5M22 9v6"/>',
 "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
 "wa": '<path d="M4 20l1.3-4A8 8 0 1 1 8 19z"/><path d="M9 9c0 3 3 6 6 6l1-1.5-2-1-1 1c-1-.5-2-1.5-2.5-2.5l1-1-1-2z"/>',
 "phone": '<path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2z"/>',
 "pin": '<path d="M12 21s-7-6.5-7-12a7 7 0 0 1 14 0c0 5.5-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/>',
 "mail": '<path d="M3 5h18v14H3zM3 5l9 8 9-8"/>',
 "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
}
def icon(n, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONS[n]}</svg>'

def lp(lang):  # language path prefix
    return "" if lang == "en" else lang + "/"

def url(lang, path):  # absolute canonical URL; path like "courses/x/"
    return SITE["base"].rstrip("/") + "/" + lp(lang) + path

def rel(depth, lang, path):
    return "../" * depth + lp(lang) + path

def wa_link(lang, topic=""):
    msg = {"en": "Hello Ezdan, I would like details about", "ml": "ഹലോ Ezdan, എനിക്ക് വിവരങ്ങൾ അറിയണം:", "hi": "नमस्ते Ezdan, मुझे जानकारी चाहिए:"}[lang]
    t = f"{msg} {topic or 'your courses'}"
    from urllib.parse import quote
    return f"https://wa.me/{SITE['wa']}?text={quote(t)}"

def stream_name(lang, s): return UI[lang]["s_" + s]

def page(lang, path, title, desc, body, depth, schema=None, active=""):
    u = UI[lang]
    if len(desc) > 160: desc = desc[:157].rsplit(" ", 1)[0] + "…"
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{url(l, path)}">' for l in LANGS)
    alts += f'<link rel="alternate" hreflang="x-default" href="{url("en", path)}">'
    sw = "".join(
        f'<a href="{rel(depth, l, path)}" lang="{l}" hreflang="{l}"' + (' aria-current="true"' if l == lang else '') + f'>{LANG_NAME[l]}</a>'
        for l in LANGS)
    nav = [("", u["nav_home"], "home"), ("courses/", u["nav_courses"], "courses"), ("courses/#intl", u["nav_intl"], "intl"),
           ("blog/", BLOG_UI[lang]["nav"], "blog"), ("about/", u["nav_about"], "about"), ("contact/", u["nav_contact"], "contact")]
    navh = "".join(f'<a href="{rel(depth, lang, p)}"' + (' aria-current="page"' if k == active else '') + f'>{E(t)}</a>' for p, t, k in nav)
    sch = f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>' if schema else ""
    css = "../" * depth + "assets/site.css"
    js = "../" * depth + "assets/site.js"
    year = date.today().year
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url(lang, path)}">
{alts}
<meta property="og:type" content="website"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url(lang, path)}"><meta property="og:site_name" content="{SITE['name']}"><meta property="og:image" content="{SITE['base'].rstrip('/')}/assets/og.png">
<meta name="theme-color" content="#15181d">
<link rel="alternate" type="application/rss+xml" title="Ezdan Blog" href="{SITE['base'].rstrip('/')}/{lp(lang)}blog/feed.xml">
<link rel="icon" href="{'../'*depth}assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{FONTS[lang]}" rel="stylesheet">
<link rel="stylesheet" href="{css}">
{sch}
</head>
<body class="l-{lang}">
<a class="skip" href="#main">{u['skip']}</a>
<div class="topbar"><div class="wrap">
<span class="addr">{icon('pin','ic sm')} {SITE['street']}, {SITE['city']}</span><a class="addr" href="mailto:{SITE['email']}">{icon('mail','ic sm')} {SITE['email']}</a>
<a href="tel:{SITE['tel']}">{icon('phone','ic sm')} {SITE['phone']}</a>
<nav class="langs" aria-label="Language">{sw}</nav>
</div></div>
<header class="hdr"><div class="wrap">
<a class="brand" href="{rel(depth, lang, '')}" aria-label="{SITE['name']} – {u['nav_home']}"><img src="{'../'*depth}assets/logo-ezdan.png" alt="Ezdan Institute of Technology" width="101" height="46"></a>
<button class="menu" aria-expanded="false" aria-controls="nav" aria-label="Menu"><svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
<nav id="nav" class="nav" aria-label="Main">{navh}<a class="btn pri" href="{wa_link(lang)}" rel="noopener">{icon('wa')} {u['enquire']}</a></nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="ftr"><div class="wrap cols">
<div><a class="brand" href="{rel(depth, lang, '')}"><img src="{'../'*depth}assets/logo-ezdan-white.png" alt="Ezdan Institute of Technology" width="92" height="42"></a>
<p>{icon('pin','ic sm')} {SITE['street']}, {SITE['city']}, {SITE['region']} {SITE['pin']}</p>
<p>{icon('phone','ic sm')} <a href="tel:{SITE['tel']}">{SITE['phone']}</a> · {icon('mail','ic sm')} <a href="mailto:{SITE['email']}">{SITE['email']}</a></p></div>
<div><h2>{u['nav_courses']}</h2>{''.join(f'<a href="{rel(depth, lang, "courses/#" + s)}">{E(stream_name(lang, s))}</a>' for s in STREAMS)}</div>
<div><h2>{u['tools_title']}</h2><a href="{SITE['finder']}">{u['tool_finder']}</a><a href="{SITE['ladder']}">{u['tool_ladder']}</a><a href="{SITE['cert_hub']}">{u['tool_hub']}</a></div>
<div><h2>{u['follow']}</h2><a href="{SITE['main_site']}">{u['main_site']} · ezdan.org</a><a href="{SITE['blog']}">{u['blog']}</a><a href="{SITE['facebook']}" rel="noopener">Facebook</a><a href="{SITE['instagram']}" rel="noopener">Instagram</a><a href="{SITE['youtube']}" rel="noopener">YouTube</a></div>
</div><div class="wrap legal">© {year} {SITE['name']}. {u['rights']} · <a href="{rel(depth, lang, 'privacy/')}">{u['privacy']}</a></div></footer>
<a class="fab" href="{wa_link(lang)}" aria-label="{u['enquire']}" rel="noopener">{icon('wa')}</a>
<script src="{js}" defer></script>
</body></html>'''

def org_schema():
    return {"@context": "https://schema.org", "@type": ["EducationalOrganization", "LocalBusiness"],
            "@id": SITE["base"].rstrip("/") + "/#org", "name": SITE["name"], "url": SITE["base"].rstrip("/") + "/",
            "logo": SITE["base"].rstrip("/") + "/assets/logo.png", "telephone": SITE["phone"], "email": SITE["email"],
            "address": {"@type": "PostalAddress", "streetAddress": SITE["street"], "addressLocality": SITE["city"],
                        "addressRegion": SITE["region"], "postalCode": SITE["pin"], "addressCountry": "IN"},
            "areaServed": [{"@type": "City", "name": "Kollam"}, {"@type": "State", "name": "Kerala"}], "sameAs": [SITE["main_site"], SITE["facebook"], SITE["instagram"], SITE["youtube"], SITE["blog"]]}

def faq_html(lang, items):
    q = "".join(f'<details><summary>{E(a)}</summary><p>{E(b)}</p></details>' for a, b in items)
    return f'<section class="sec"><div class="wrap narrow"><h2>{UI[lang]["faq"]}</h2><div class="faq">{q}</div></div></section>'

def card(lang, c, depth):
    return f'''<a class="card" href="{rel(depth, lang, 'courses/' + c['slug'] + '/')}" data-s="{c['stream']}">
<span class="ctop"><span class="cic">{icon(c['icon'])}</span><span class="tag">{E(stream_name(lang, c['stream']))}</span></span>
<h3>{E(c['title'])}</h3><p>{E(c['short'][lang])}</p><span class="more">{UI[lang]['details']} {icon('arrow','ic sm')}</span></a>'''

def cta(lang, depth, topic=""):
    u = UI[lang]
    return f'''<section class="cta"><div class="wrap"><div><h2>{u['contact_title']}</h2><p>{u['contact_sub']}</p></div>
<div class="btns"><a class="btn wa big" href="{wa_link(lang, topic)}" rel="noopener">{icon('wa')} {u['enquire']}</a>
<a class="btn ghost big" href="tel:{SITE['tel']}">{icon('phone')} {u['call']} {SITE['phone']}</a></div></div></section>'''

def home(lang):
    u = UI[lang]; v = UI2[lang]; d = 0 if lang == "en" else 1
    counts = {s: sum(1 for c in COURSES if c["stream"] == s) for s in STREAMS}
    streams = "".join(f'''<a class="stream" href="{rel(d, lang, 'courses/#' + s)}"><span class="sic">{icon(STREAM_ICON[s])}</span>
<h3>{E(u['s_' + s])}</h3><p>{E(u['s_' + s + '_d'])}</p><span class="n">{counts[s]} {u['courses_n']} {icon('arrow','ic sm')}</span></a>''' for s in STREAMS)
    why = "".join(f'<div class="why"><h3>{E(a)}</h3><p>{E(b)}</p></div>' for a, b in u["why"])
    how = "".join(f'<li><b>{E(a)}</b><span>{E(b)}</span></li>' for a, b in u["how"])
    feat = [c for c in COURSES if c["slug"] in ("diploma-in-health-safety-environment-hse", "diploma-in-fire-and-safety", "diploma-in-mep-mechanical-electrical-plumbing",
                                                 "diploma-in-mechanical-ndt-qa-qc", "diploma-in-hospital-administration", "csp-certified-safety-professional")]
    KW = [("Fire and safety course in Kollam", "diploma-in-fire-and-safety"), ("Safety officer course in Kollam", "diploma-in-health-safety-environment-hse"),
          ("CSP course in Kerala", "csp-certified-safety-professional"), ("IOSH Managing Safely in Kollam", "iosh-managing-safely-course"),
          ("NVQ Level 6 health and safety in Kerala", "nvq-level-6-occupational-health-safety"), ("Medical First Aid course", "medical-first-aid-course"),
          ("MEP course in Kollam", "diploma-in-mep-mechanical-electrical-plumbing"), ("NDT and QA/QC course in Kollam", "diploma-in-mechanical-ndt-qa-qc"),
          ("Quantity surveying course in Kollam", "diploma-in-quantity-surveying"), ("Oil and gas course in Kerala", "advanced-diploma-in-oil-and-gas-engineering"),
          ("Logistics course in Kollam", "diploma-in-logistics-and-supply-chain-management"), ("Hospital administration course in Kollam", "diploma-in-hospital-administration")]
    kw_links = "".join(f'<a href="{rel(d, lang, "courses/" + sl + "/")}">{E(t)} {icon("arrow","ic sm")}</a>' for t, sl in KW)
    sopts = "".join(f'<option value="{s}">{E(u["s_" + s])}</option>' for s in STREAMS)
    copts = "".join(f'<option value="{rel(d, lang, "courses/" + c["slug"] + "/")}" data-s="{c["stream"]}">{E(c["title"])}</option>' for c in COURSES)
    body = f'''<section class="hero"><div class="wrap">
<div><p class="eyebrow">{u['hero_kicker']}</p><h1>{E(u['hero_title'])}</h1><p class="lead">{E(u['hero_sub'])}</p>
<div class="btns"><a class="btn pri big" href="{wa_link(lang)}" rel="noopener">{icon('wa')} {u['enquire']}</a><a class="btn ghost big" href="{rel(d, lang, 'courses/')}">{u['hero_cta2']} {icon('arrow','ic sm')}</a></div>
<div class="trust"><b>{v['trust']}</b><span>Yalavarti Projects</span><span>Micron Electricals</span><span>Kalhara Building Concepts</span></div></div>
<form class="panel" id="finder" onsubmit="return false"><h2>{v['panel_t']}</h2><p>{v['panel_p']}</p>
<label for="fs">{v['stream']}</label><select id="fs"><option value="">{u['filter_all']}</option>{sopts}</select>
<label for="fc">{v['course']}</label><select id="fc">{copts}</select>
<button class="btn pri big" id="fgo" type="button">{v['view']} {icon('arrow','ic sm')}</button>
<div class="facts"><div><strong>{len(COURSES)}</strong>{v['f1']}</div><div><strong>{len(STREAMS)}</strong>{v['f2']}</div><div><strong>{v['yes']}</strong>{v['f3']}</div></div></form>
</div></section>
<section class="sec"><div class="wrap"><div class="shead"><div><h2>{u['streams_title']}</h2><p>{v['streams_sub']}</p></div></div><div class="streams">{streams}</div></div></section>
<section class="sec kw"><div class="wrap"><h2>{v['kw_t']}</h2><div class="tools">{kw_links}</div></div></section>
<section class="sec alt"><div class="wrap"><div class="shead"><div><h2>{v['feat_t']}</h2><p>{v['feat_sub']}</p></div><a class="btn ghost" href="{rel(d, lang, 'courses/')}">{u['hero_cta2']} {icon('arrow','ic sm')}</a></div><div class="grid">{''.join(card(lang, c, d) for c in feat)}</div></div></section>
{latest_posts_html(lang, d)}
<section class="sec"><div class="wrap"><div class="shead"><div><h2>{u['why_title']}</h2><p>{v['why_sub']}</p></div></div><div class="whys">{why}</div></div></section>
<section class="sec alt"><div class="wrap"><div class="shead"><div><h2>{u['how_title']}</h2></div></div><ol class="steps">{how}</ol>
<div class="tools"><h3>{u['tools_title']}</h3><a href="{SITE['finder']}">{u['tool_finder']} {icon('arrow','ic sm')}</a><a href="{SITE['ladder']}">{u['tool_ladder']} {icon('arrow','ic sm')}</a><a href="{SITE['cert_hub']}">{u['tool_hub']} {icon('arrow','ic sm')}</a></div></div></section>
{faq_html(lang, u['faq_general'])}
{cta(lang, d)}'''
    faq = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in u["faq_general"]]}
    graph = {"@context": "https://schema.org", "@graph": [ {k: v2 for k, v2 in org_schema().items() if k != "@context"},
             {"@type": "WebSite", "name": SITE["name"], "url": SITE["base"].rstrip("/") + "/", "inLanguage": lang}, faq]}
    return page(lang, "", u["home_title"], u["home_desc"], body, d, graph, "home")

def courses_page(lang):
    u = UI[lang]; d = 1 if lang == "en" else 2
    filt = f'<button class="f on" data-f="all">{u["filter_all"]}</button>' + "".join(f'<button class="f" data-f="{s}">{E(u["s_"+s])}</button>' for s in STREAMS)
    secs = ""
    for s in STREAMS:
        note = f'<p class="note">{E(u["intl_note"])}</p>' if s == "intl" else ""
        secs += f'<section class="grp" id="{s}" data-g="{s}"><h2>{E(u["s_"+s])}</h2><p class="sub">{E(u["s_"+s+"_d"])}</p>{note}<div class="grid">{"".join(card(lang, c, d) for c in COURSES if c["stream"] == s)}</div></section>'
    body = f'''<section class="phead"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="{rel(d, lang, '')}">{u['nav_home']}</a> / {u['nav_courses']}</nav><h1>{E(u['courses_title'])}</h1><p class="lead">{E(u['courses_desc'])}</p>
<div class="filters" role="group">{filt}</div></div></section><div class="wrap" style="padding-bottom:60px">{secs}</div>{cta(lang, d)}'''
    sch = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": url(lang, f"courses/{c['slug']}/"), "name": c["title"]} for i, c in enumerate(COURSES)]}
    return page(lang, "courses/", u["courses_title"], u["courses_desc"], body, d, sch, "courses")

def course_page(lang, c):
    u = UI[lang]; v = UI2[lang]; d = 2 if lang == "en" else 3
    covers = "".join(f"<li>{E(x)}</li>" for x in c["covers"])
    jobs = "".join(f"<li>{E(x)}</li>" for x in c["jobs"])
    extra = f'<p class="extra">{E(c["extra"][lang])}</p>' if c.get("extra") else ""
    note = f'<p class="note">{E(u["intl_note"])}</p>' if c["stream"] == "intl" else ""
    ptype = v["t_intl"] if c["stream"] == "intl" else (v["t_short"] if c["slug"] == "medical-first-aid-course" else v["t_dip"])
    guide = (f'<a href="{SITE["cert_hub"]}">{u["read_guide"]}</a>' if c["stream"] == "intl" else f'<a href="{SITE["finder"]}">{u["tool_finder"]}</a>')
    rel_c = [x for x in COURSES if x["stream"] == c["stream"] and x["slug"] != c["slug"]][:3]
    faqs = [
        ({"en": f"Who can join the {c['title']}?", "ml": f"{c['title']} ആർക്കൊക്കെ ചേരാം?", "hi": f"{c['title']} में कौन शामिल हो सकता है?"}[lang], c["who"][lang]),
        ({"en": "What jobs can I get after this course?", "ml": "ഈ കോഴ്സിന് ശേഷം എന്ത് ജോലികൾ ലഭിക്കും?", "hi": "इस कोर्स के बाद कौन-सी नौकरियाँ मिल सकती हैं?"}[lang], ", ".join(c["jobs"]) + "."),
        ({"en": "What is the fee and duration?", "ml": "ഫീസും കാലാവധിയും എത്ര?", "hi": "फीस और अवधि क्या है?"}[lang], u["verify"]),
        ({"en": "Where are classes held?", "ml": "ക്ലാസുകൾ എവിടെയാണ്?", "hi": "क्लासें कहाँ होती हैं?"}[lang], f"{SITE['street']}, {SITE['city']}, {SITE['region']} {SITE['pin']}. {u['phone']}: {SITE['phone']}."),
    ]
    sx = SEO.get(c["slug"])
    overview_html = (f'<section><h2>{v["overview"]}</h2>' + "".join(f"<p>{E(x)}</p>" for x in sx["about"][lang]) + '</section>') if sx else ""
    if sx: faqs = list(sx["faq"][lang]) + faqs
    syl = (sx or {}).get("syllabus", {}).get(lang)
    if syl: covers = "".join(f"<li><b>{E(a)}</b><br>{E(b)}</li>" for a, b in syl)
    h1 = (sx or {}).get("h1", {}).get(lang, c["title"])
    gl = [(a["title"][lang], rel(d, lang, "blog/" + a["slug"] + "/")) for a in POSTS if c["slug"] in a["courses"]] + GUIDES.get(c["slug"], [])
    guides_html = (f'<section><h2>{v["guides"]}</h2><ul class="glinks">' + "".join(f'<li><a href="{h}">{E(t)} {icon("arrow","ic sm")}</a></li>' for t, h in gl) + '</ul></section>') if gl else ""
    fq = "".join(f'<details><summary>{E(a)}</summary><p>{E(b)}</p></details>' for a, b in faqs)
    body = f'''<section class="phead"><div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="{rel(d, lang, '')}">{u['nav_home']}</a> / <a href="{rel(d, lang, 'courses/')}">{u['nav_courses']}</a> / <a href="{rel(d, lang, 'courses/#' + c['stream'])}">{E(u['s_' + c['stream']])}</a></nav>
<div class="chead"><span class="cic xl">{icon(c['icon'])}</span><div><p class="eyebrow">{E(ptype)}</p><h1>{E(h1)}</h1><p class="lead">{E(c['short'][lang])}</p>{extra}</div></div>
</div></section>
<section class="sec"><div class="wrap cbody">
<div class="cmain">
{overview_html}<section><h2>{u['for_whom']}</h2><p>{E(c['who'][lang])}</p></section>
<section><h2>{u['covers']}</h2><ul class="ticks">{covers}</ul></section>
<section><h2>{u['jobs']}</h2><ul class="ticks">{jobs}</ul></section>
<section><h2>{u['cert']}</h2><p>{E(c['cert'][lang])}</p>{note}<p class="small">{E(u['verify'])} {guide}</p></section>
{guides_html}<section><h2>{u['faq']}</h2><div class="faq">{fq}</div></section>
</div>
<aside class="side"><h2>{v['key']}</h2><dl>
<div><dt>{v['k_type']}</dt><dd>{E(ptype)}</dd></div>
<div><dt>{v['k_stream']}</dt><dd>{E(u['s_' + c['stream']])}</dd></div>
<div><dt>{v['k_loc']}</dt><dd>{v['loc_v']}</dd></div>
<div><dt>{v['k_cert']}</dt><dd>{E(c['cert'][lang])}</dd></div>
<div><dt>{v['k_fee']}</dt><dd>{v['k_fee_v']}</dd></div>
<div><dt>{v['k_couns']}</dt><dd>{v['k_couns_v']}</dd></div>
</dl><div class="acts"><a class="btn wa" href="{wa_link(lang, c['title'])}" rel="noopener">{icon('wa')} {u['enquire']}</a><a class="btn ghost" href="tel:{SITE['tel']}">{icon('phone')} {u['call']} {SITE['phone']}</a></div></aside>
</div></section>
<section class="sec alt"><div class="wrap"><div class="shead"><div><h2>{u['related']}</h2></div></div><div class="grid">{''.join(card(lang, x, d) for x in rel_c)}</div></div></section>
{cta(lang, d, c['title'])}'''
    org = {k: v2 for k, v2 in org_schema().items() if k != "@context"}
    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": "Course", "name": c["title"], "description": c["short"][lang], "inLanguage": lang, "url": url(lang, f"courses/{c['slug']}/"),
         "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "onsite", "location": {"@type": "Place", "name": SITE["name"], "address": {"@type": "PostalAddress", "streetAddress": SITE["street"], "addressLocality": SITE["city"], "addressRegion": SITE["region"], "postalCode": SITE["pin"], "addressCountry": "IN"}}},
         "provider": {"@id": org["@id"], "@type": "EducationalOrganization", "name": SITE["name"], "sameAs": SITE["main_site"]}},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in faqs]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": u["nav_home"], "item": url(lang, "")},
            {"@type": "ListItem", "position": 2, "name": u["nav_courses"], "item": url(lang, "courses/")},
            {"@type": "ListItem", "position": 3, "name": c["title"], "item": url(lang, f"courses/{c['slug']}/")}]}]}
    title = f"{c['title']} in Kollam | Ezdan Institute of Technology" if lang == "en" else f"{c['title']} | Ezdan, {'കൊല്ലം' if lang == 'ml' else 'कोल्लम'}"
    desc = c["short"][lang]
    if lang == "en": desc = (desc + " Free counselling in Kollam.")[:155]
    st = sx or TITLES.get(c["slug"])
    if st: title, desc = st["title"][lang], st["desc"][lang]
    return page(lang, f"courses/{c['slug']}/", title, desc, body, d, graph, "intl" if c["stream"] == "intl" else "courses")

def simple(lang, path, key, title, paras, active, extra=""):
    u = UI[lang]; d = 1 if lang == "en" else 2
    ps = "".join(f"<p>{E(p)}</p>" for p in paras)
    body = f'<section class="phead"><div class="wrap narrow"><nav class="crumbs" aria-label="Breadcrumb"><a href="{rel(d, lang, '')}">{u['nav_home']}</a> / {E(title)}</nav><h1>{E(title)}</h1></div></section><section class="sec"><div class="wrap narrow prose">{ps}{extra}</div></section>' + (cta(lang, d) if key != "privacy" else "")
    return page(lang, path, f"{title} | {SITE['name']}", paras[0][:155], body, d, None, active)

ABOUT_T = {"en": "About Ezdan Institute of Technology, Kollam | Courses & Contact",
           "ml": "Ezdan Institute of Technology, കൊല്ലം: ഞങ്ങളെക്കുറിച്ച്",
           "hi": "Ezdan Institute of Technology, कोल्लम के बारे में"}

def about(lang):
    """About page: intro text, every course by stream, address and FAQs, with organisation schema."""
    u = UI[lang]; d = 1 if lang == "en" else 2
    ps = "".join(f"<p>{E(p)}</p>" for p in u["about_body"])
    lists = "".join(f'<h3>{E(stream_name(lang, s))}</h3><p>{E(u["s_" + s + "_d"])}</p><ul>' + "".join(
        f'<li><a href="{rel(d, lang, "courses/" + c["slug"] + "/")}">{E(c["title"])}</a></li>' for c in COURSES if c["stream"] == s) + "</ul>" for s in STREAMS)
    body = f'''<section class="phead"><div class="wrap narrow"><nav class="crumbs" aria-label="Breadcrumb"><a href="{rel(d, lang, '')}">{u['nav_home']}</a> / {E(u['nav_about'])}</nav><h1>{E(u['about_title'])}</h1></div></section>
<section class="sec"><div class="wrap narrow prose">{ps}
<h2>{u['all_courses']}</h2>{lists}
<h2>{u['address']}</h2><p>{SITE['name']}, {SITE['street']}, {SITE['city']}, {SITE['region']} {SITE['pin']}. <a href="{SITE['maps']}" rel="noopener">{u['directions']}</a></p>
<p>{u['phone']}: <a href="tel:{SITE['tel']}">{SITE['phone']}</a> · {u['email']}: <a href="mailto:{SITE['email']}">{SITE['email']}</a></p></div></section>
{faq_html(lang, u['faq_general'])}{cta(lang, d)}'''
    org = {k: v for k, v in org_schema().items() if k != "@context"}
    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": "AboutPage", "url": url(lang, "about/"), "name": u["about_title"], "inLanguage": lang, "about": {"@id": org["@id"]}}, org,
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": u["nav_home"], "item": url(lang, "")},
            {"@type": "ListItem", "position": 2, "name": u["nav_about"], "item": url(lang, "about/")}]}]}
    return page(lang, "about/", ABOUT_T[lang], u["about_body"][0], body, d, graph, "about")

def contact(lang):
    u = UI[lang]; d = 1 if lang == "en" else 2
    body = f'''<section class="phead"><div class="wrap narrow"><h1>{u['contact_title']}</h1><p class="lead">{u['contact_sub']}</p></div></section>
<section class="sec"><div class="wrap ccards">
<a class="ccard" href="{wa_link(lang)}" rel="noopener">{icon('wa')}<h2>WhatsApp</h2><p>{SITE['phone']}</p></a>
<a class="ccard" href="tel:{SITE['tel']}">{icon('phone')}<h2>{u['phone']}</h2><p>{SITE['phone']}</p></a>
<a class="ccard" href="mailto:{SITE['email']}">{icon('mail')}<h2>{u['email']}</h2><p>{SITE['email']}</p></a>
<a class="ccard" href="{SITE['maps']}" rel="noopener">{icon('pin')}<h2>{u['address']}</h2><p>{SITE['name']}<br>{SITE['street']}, {SITE['city']}, {SITE['region']} {SITE['pin']}</p><span class="more">{u['directions']} {icon('arrow','ic sm')}</span></a>
</div></section>{faq_html(lang, u['faq_general'])}'''
    sch = org_schema()
    return page(lang, "contact/", f"{u['contact_title']} | {SITE['name']}, Kollam", f"{SITE['name']}, {SITE['street']}, {SITE['city']} {SITE['pin']}. {u['phone']}: {SITE['phone']}.", body, d, sch, "contact")

# ---------------- Blog (/blog/) ----------------
BLOG_UI = {
 "en": {"nav": "Blog", "title": "Ezdan Blog", "lead": "Career guides, course explainers and certification advice for students and working professionals in Kerala and the Gulf.",
        "read": "Read article", "courses": "Courses mentioned in this article", "more": "More from the blog", "pub": "Published", "upd": "Updated",
        "min": "min read", "all": "All", "latest": "Latest from our blog", "latest_sub": "Free guides to help you choose the right course and career.",
        "share": "Share this article", "copy": "Copy link", "copied": "Link copied", "by": "By", "rss": "RSS feed", "empty": "New articles are coming soon.",
        "cat": {"careers": "Careers", "safety": "Safety & Fire", "engg": "Engineering & QA/QC", "mgmt": "Management", "intl": "International certifications"}},
 "ml": {"nav": "ബ്ലോഗ്", "title": "Ezdan ബ്ലോഗ്", "lead": "കേരളത്തിലെയും ഗൾഫിലെയും വിദ്യാർത്ഥികൾക്കും ജോലി ചെയ്യുന്നവർക്കും കരിയർ ഗൈഡുകൾ, കോഴ്സ് വിശദീകരണങ്ങൾ, സർട്ടിഫിക്കേഷൻ ഉപദേശങ്ങൾ.",
        "read": "ലേഖനം വായിക്കുക", "courses": "ഈ ലേഖനത്തിൽ പറയുന്ന കോഴ്സുകൾ", "more": "ബ്ലോഗിൽ നിന്ന് കൂടുതൽ", "pub": "പ്രസിദ്ധീകരിച്ചത്", "upd": "പുതുക്കിയത്",
        "min": "മിനിറ്റ് വായന", "all": "എല്ലാം", "latest": "ഞങ്ങളുടെ ബ്ലോഗിൽ നിന്ന് പുതിയത്", "latest_sub": "ശരിയായ കോഴ്സും കരിയറും തിരഞ്ഞെടുക്കാൻ സഹായിക്കുന്ന സൗജന്യ ഗൈഡുകൾ.",
        "share": "ഈ ലേഖനം ഷെയർ ചെയ്യുക", "copy": "ലിങ്ക് കോപ്പി ചെയ്യുക", "copied": "ലിങ്ക് കോപ്പി ചെയ്തു", "by": "എഴുതിയത്", "rss": "RSS ഫീഡ്", "empty": "പുതിയ ലേഖനങ്ങൾ ഉടൻ വരുന്നു.",
        "cat": {"careers": "കരിയർ", "safety": "സേഫ്റ്റി & ഫയർ", "engg": "എഞ്ചിനീയറിംഗ് & QA/QC", "mgmt": "മാനേജ്മെന്റ്", "intl": "ഇന്റർനാഷണൽ സർട്ടിഫിക്കേഷനുകൾ"}},
 "hi": {"nav": "ब्लॉग", "title": "Ezdan ब्लॉग", "lead": "केरल और खाड़ी देशों के छात्रों और कार्यरत प्रोफेशनल्स के लिए करियर गाइड, कोर्स की जानकारी और सर्टिफिकेशन सलाह।",
        "read": "लेख पढ़ें", "courses": "इस लेख में बताए गए कोर्स", "more": "ब्लॉग से और", "pub": "प्रकाशित", "upd": "अपडेट",
        "min": "मिनट पढ़ने का समय", "all": "सभी", "latest": "हमारे ब्लॉग से नया", "latest_sub": "सही कोर्स और करियर चुनने में मदद के लिए मुफ़्त गाइड।",
        "share": "यह लेख शेयर करें", "copy": "लिंक कॉपी करें", "copied": "लिंक कॉपी हुआ", "by": "लेखक", "rss": "RSS फ़ीड", "empty": "नए लेख जल्द आ रहे हैं।",
        "cat": {"careers": "करियर", "safety": "सेफ्टी और फायर", "engg": "इंजीनियरिंग और QA/QC", "mgmt": "मैनेजमेंट", "intl": "इंटरनेशनल सर्टिफिकेशन"}},
}
CAT_ICON = {"careers": "cap", "safety": "helmet", "engg": "gauge", "mgmt": "box", "intl": "globe"}

def load_posts():
    """Blog posts = ARTICLES (tools/articles.py) + one JSON file per post in content/blog/. Newest first."""
    import glob as _g
    posts = [dict(a) for a in ARTICLES]
    for f in sorted(_g.glob(os.path.join(ROOT, "content", "blog", "*.json"))):
        with open(f, encoding="utf-8") as fh: posts.append(json.load(fh))
    seen = set(); out = []
    for p in posts:
        assert p["slug"] not in seen, "duplicate blog slug " + p["slug"]
        seen.add(p["slug"])
        for k in ("title", "desc", "body", "faq"):
            for l in LANGS: assert l in p.get(k, {}), f"post {p['slug']} missing {k}.{l}"
        p.setdefault("category", "careers"); p.setdefault("courses", [])
        if p.get("draft"): continue
        out.append(p)
    return sorted(out, key=lambda p: p["date"], reverse=True)

POSTS = load_posts()

def read_mins(p, lang):
    import re as _re
    words = len(_re.sub(r"<[^>]+>", " ", p["body"][lang]).split())
    return max(1, round(words / 200))

def post_card(lang, p, d):
    b = BLOG_UI[lang]
    return f'''<a class="card" href="{rel(d, lang, "blog/" + p["slug"] + "/")}" data-s="{p["category"]}">
<span class="ctop"><span class="cic">{icon(CAT_ICON.get(p["category"], "cap"))}</span><span class="tag">{E(b["cat"].get(p["category"], ""))} · <time datetime="{p["date"]}">{p["date"]}</time></span></span>
<h3>{E(p["title"][lang])}</h3><p>{E(p["desc"][lang])}</p><span class="more">{b["read"]} · {read_mins(p, lang)} {b["min"]} {icon("arrow","ic sm")}</span></a>'''

def latest_posts_html(lang, d, n=3):
    if not POSTS: return ""
    b = BLOG_UI[lang]
    return (f'<section class="sec"><div class="wrap"><div class="shead"><div><h2>{b["latest"]}</h2><p>{b["latest_sub"]}</p></div>'
            f'<a class="btn ghost" href="{rel(d, lang, "blog/")}">{b["title"]} {icon("arrow","ic sm")}</a></div>'
            f'<div class="grid">{"".join(post_card(lang, p, d) for p in POSTS[:n])}</div></div></section>')

def blog_index(lang):
    u = UI[lang]; b = BLOG_UI[lang]; d = 1 if lang == "en" else 2
    cats = [c for c in b["cat"] if any(p["category"] == c for p in POSTS)]
    filt = (f'<div class="filters" role="group"><button class="f on" data-f="all">{b["all"]}</button>' + "".join(f'<button class="f" data-f="{c}">{E(b["cat"][c])}</button>' for c in cats) + '</div>') if len(cats) > 1 else ""
    cards = "".join(post_card(lang, p, d) for p in POSTS) or f'<p class="lead">{b["empty"]}</p>'
    feed = rel(d, lang, "blog/feed.xml")
    body = f'''<section class="phead"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="{rel(d, lang, "")}">{u["nav_home"]}</a> / {b["nav"]}</nav>
<h1>{E(b["title"])}</h1><p class="lead">{E(b["lead"])}</p>{filt}</div></section>
<section class="sec"><div class="wrap"><div class="grid bloggrid">{cards}</div><p class="small" style="margin-top:28px"><a href="{feed}">{b["rss"]}</a></p></div></section>{cta(lang, d)}'''
    sch = {"@context": "https://schema.org", "@type": "Blog", "name": b["title"], "url": url(lang, "blog/"), "inLanguage": lang,
           "publisher": {"@type": "EducationalOrganization", "name": SITE["name"]},
           "blogPost": [{"@type": "BlogPosting", "headline": p["title"][lang][:110], "url": url(lang, "blog/" + p["slug"] + "/"), "datePublished": p["date"]} for p in POSTS]}
    return page(lang, "blog/", f"{b['title']} – Courses, Careers and Certifications | Kollam", b["lead"], body, d, sch, "blog")

def blog_post(lang, p):
    u = UI[lang]; b = BLOG_UI[lang]; d = 2 if lang == "en" else 3
    from urllib.parse import quote
    link = url(lang, "blog/" + p["slug"] + "/")
    faqs = p["faq"][lang]
    fq = "".join(f'<details><summary>{E(x)}</summary><p>{E(y)}</p></details>' for x, y in faqs)
    faq_html = f'<h2>{u["faq"]}</h2><div class="faq">{fq}</div>' if faqs else ""
    cs = [c for c in COURSES if c["slug"] in p["courses"]]
    courses_html = f'<section class="sec alt"><div class="wrap"><div class="shead"><div><h2>{b["courses"]}</h2></div></div><div class="grid">{"".join(card(lang, c, d) for c in cs)}</div></div></section>' if cs else ""
    more = [x for x in POSTS if x["slug"] != p["slug"]]
    more = sorted(more, key=lambda x: (x["category"] != p["category"],))[:3]
    more_html = f'<section class="sec"><div class="wrap"><div class="shead"><div><h2>{b["more"]}</h2></div></div><div class="grid">{"".join(post_card(lang, x, d) for x in more)}</div></div></section>' if more else ""
    t = quote(p["title"][lang]); lk = quote(link, safe="")
    share = f'''<div class="share"><span>{b["share"]}</span>
<a href="https://wa.me/?text={t}%20{lk}" rel="noopener" target="_blank">WhatsApp</a>
<a href="https://www.facebook.com/sharer/sharer.php?u={lk}" rel="noopener" target="_blank">Facebook</a>
<a href="https://www.linkedin.com/sharing/share-offsite/?url={lk}" rel="noopener" target="_blank">LinkedIn</a>
<button type="button" class="copylink" data-url="{link}" data-done="{E(b["copied"])}">{b["copy"]}</button></div>'''
    upd = f' · {b["upd"]}: <time datetime="{p["updated"]}">{p["updated"]}</time>' if p.get("updated") and p["updated"] != p["date"] else ""
    body = f'''<section class="phead"><div class="wrap narrow"><nav class="crumbs" aria-label="Breadcrumb"><a href="{rel(d, lang, '')}">{u['nav_home']}</a> / <a href="{rel(d, lang, 'blog/')}">{b['nav']}</a> / {E(b["cat"].get(p["category"], ""))}</nav>
<p class="eyebrow">{E(b["cat"].get(p["category"], ""))}</p><h1>{E(p['title'][lang])}</h1>
<p class="small">{b["by"]} {SITE['name']} · {b["pub"]}: <time datetime="{p['date']}">{p['date']}</time>{upd} · {read_mins(p, lang)} {b["min"]}</p></div></section>
<section class="sec"><article class="wrap narrow prose">{p['body'][lang]}
{faq_html}
<p class="small">{E(u['verify'])}</p>{share}</article></section>
{courses_html}{more_html}{cta(lang, d)}'''
    org = {k: v2 for k, v2 in org_schema().items() if k != "@context"}
    graph = [{"@type": "BlogPosting", "headline": p["title"][lang][:110], "description": p["desc"][lang], "inLanguage": lang,
              "datePublished": p["date"], "dateModified": p.get("updated", p["date"]), "mainEntityOfPage": link,
              "image": SITE["base"].rstrip("/") + "/assets/og.png", "articleSection": b["cat"].get(p["category"], ""),
              "author": {"@type": "Organization", "name": SITE["name"], "url": SITE["base"].rstrip("/") + "/"},
              "publisher": {"@id": org["@id"], "@type": "EducationalOrganization", "name": SITE["name"], "logo": {"@type": "ImageObject", "url": SITE["base"].rstrip("/") + "/assets/logo.png"}}},
             {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": u["nav_home"], "item": url(lang, "")},
                {"@type": "ListItem", "position": 2, "name": b["nav"], "item": url(lang, "blog/")},
                {"@type": "ListItem", "position": 3, "name": p["title"][lang], "item": link}]}]
    if faqs: graph.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": x, "acceptedAnswer": {"@type": "Answer", "text": y}} for x, y in faqs]})
    ttl = p["title"][lang] + (" | Ezdan" if len(p["title"][lang]) < 62 else "")
    return page(lang, "blog/" + p["slug"] + "/", ttl, p["desc"][lang], body, d, {"@context": "https://schema.org", "@graph": graph}, "blog")

def blog_feed(lang):
    b = BLOG_UI[lang]
    from email.utils import format_datetime
    from datetime import datetime, timezone
    items = "".join(f'''<item><title>{E(p["title"][lang])}</title><link>{url(lang, "blog/" + p["slug"] + "/")}</link><guid>{url(lang, "blog/" + p["slug"] + "/")}</guid><pubDate>{format_datetime(datetime.fromisoformat(p["date"]).replace(tzinfo=timezone.utc))}</pubDate><description>{E(p["desc"][lang])}</description></item>''' for p in POSTS[:30])
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>{E(b["title"])}</title><link>{url(lang, "blog/")}</link><description>{E(b["lead"])}</description><language>{lang}</language>{items}</channel></rss>'''

def redirect_page(target):
    return f'<!doctype html><html><head><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{target}"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={target}"></head><body><a href="{target}">{target}</a></body></html>'


LASTMOD_FILE = os.path.join(ROOT, "content", "lastmod.json")

def lastmod_dates(pages):
    """Date each URL's <title>, description or <main> content last changed. Google ignores
    <lastmod> values that change on every build, so unchanged pages keep their old date."""
    old = json.load(open(LASTMOD_FILE, encoding="utf-8")) if os.path.exists(LASTMOD_FILE) else {}
    new = {}
    for loc, htm in pages.items():
        parts = re.findall(r"<title>.*?</title>|<meta name=\"description\"[^>]*>|<main.*?</main>", htm, re.S)
        h = hashlib.sha256("".join(parts).encode("utf-8")).hexdigest()[:16]
        new[loc] = old[loc] if old.get(loc, {}).get("hash") == h else {"hash": h, "date": TODAY}
    if os.path.abspath(OUT) == os.path.join(ROOT, "docs"):
        with open(LASTMOD_FILE, "w", encoding="utf-8") as f: json.dump(new, f, indent=0, sort_keys=True)
    return {k: v["date"] for k, v in new.items()}

def write(rel_path, content):
    p = os.path.join(OUT, rel_path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: f.write(content)

def main():
    if os.path.isdir(OUT):
        for n in os.listdir(OUT):
            if n in ("CNAME",): continue
            fp = os.path.join(OUT, n)
            shutil.rmtree(fp) if os.path.isdir(fp) else os.remove(fp)
    os.makedirs(OUT, exist_ok=True)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))
    paths = []
    for lang in LANGS:
        pre = lp(lang)
        u = UI[lang]
        write(pre + "index.html", home(lang)); paths.append("")
        write(pre + "courses/index.html", courses_page(lang)); paths.append("courses/")
        for c in COURSES:
            write(pre + f"courses/{c['slug']}/index.html", course_page(lang, c)); paths.append(f"courses/{c['slug']}/")
        write(pre + "blog/index.html", blog_index(lang)); paths.append("blog/")
        write(pre + "blog/feed.xml", blog_feed(lang))
        for a in POSTS:
            write(pre + f"blog/{a['slug']}/index.html", blog_post(lang, a)); paths.append(f"blog/{a['slug']}/")
        # old /guides/ URLs (18 Dec 2026) redirect to the blog
        write(pre + "guides/index.html", redirect_page(url(lang, "blog/")))
        for a in POSTS:
            if a.get("was_guide"): write(pre + f"guides/{a['slug']}/index.html", redirect_page(url(lang, "blog/" + a["slug"] + "/")))
        write(pre + "about/index.html", about(lang)); paths.append("about/")
        write(pre + "contact/index.html", contact(lang)); paths.append("contact/")
        write(pre + "privacy/index.html", simple(lang, "privacy/", "privacy", u["privacy_title"], u["privacy_body"], "")); paths.append("privacy/")
    uniq = list(dict.fromkeys(paths))
    pages = {}
    for p in uniq:
        for lang in LANGS:
            with open(os.path.join(OUT, lp(lang) + p, "index.html"), encoding="utf-8") as f: pages[url(lang, p)] = f.read()
    mod = lastmod_dates(pages)
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for p in uniq:
        for lang in LANGS:
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{url(l, p)}"/>' for l in LANGS)
            pr = "1.0" if p == "" else ("0.9" if p in ("courses/", "blog/") else "0.8")
            sm.append(f"<url><loc>{url(lang, p)}</loc><lastmod>{mod[url(lang, p)]}</lastmod><priority>{pr}</priority>{alts}</url>")
    sm.append("</urlset>")
    write("sitemap.xml", "\n".join(sm))
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE['base'].rstrip('/')}/sitemap.xml\n")
    write(".nojekyll", "")
    write("d14342c1c4464c19b91cc33c0d5d4aed.txt", "d14342c1c4464c19b91cc33c0d5d4aed")
    write("google8102e75a0d036b6b.html", "google-site-verification: google8102e75a0d036b6b.html")
    write("404.html", page("en", "404/", "Page not found | Ezdan", "Page not found.", f'<section class="phead"><div class="wrap narrow"><h1>Page not found</h1><p class="lead"><a href="{SITE["base"].rstrip("/")}/">Go to the Ezdan home page</a></p></div></section>', 0))
    print(f"Built {len(uniq) * len(LANGS)} pages into {OUT}")

if __name__ == "__main__":
    main()
