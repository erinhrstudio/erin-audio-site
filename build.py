#!/usr/bin/env python3
"""Genera le pagine del sito ERIN Audio / ERIN Soundlab.

Ogni pagina ha testo in italiano (data-it) e inglese (data-en); la lingua si
cambia con il tasto IT/EN (site.js). Lancia `python3 build.py` dopo ogni modifica:
scrive i file .html nella stessa cartella.
"""
from pathlib import Path

OUT = Path(__file__).parent
EMAIL = "erinhrstudio@proton.me"


def t(it, en, tag="span", cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-it>{it}</{tag}><{tag}{c} data-en>{en}</{tag}>'


NAV = [
    ("plugin.html", "Plugin", "Plugins"),
    ("freeware.html", "Freeware e demo", "Freeware &amp; demos"),
    ("shop.html", "Shop", "Shop"),
    ("tutorial.html", "Tutorial", "Tutorials"),
    ("about.html", "Chi siamo", "About"),
    ("support.html", "Supporto", "Support"),
]

ICON = {
    "wave": '<svg viewBox="0 0 48 48"><path d="M2 24h8l4-10 6 22 6-30 6 26 4-8h10"/></svg>',
    "sliders": '<svg viewBox="0 0 48 48"><path d="M12 6v36M24 6v36M36 6v36"/><rect x="7" y="12" width="10" height="6" rx="2"/><rect x="19" y="28" width="10" height="6" rx="2"/><rect x="31" y="18" width="10" height="6" rx="2"/></svg>',
    "infinity": '<svg viewBox="0 0 48 48"><path d="M24 24c-5-7-9-10-14-10a10 10 0 0 0 0 20c5 0 9-3 14-10s9-10 14-10a10 10 0 0 1 0 20c-5 0-9-3-14-10z"/></svg>',
    "bolt": '<svg viewBox="0 0 48 48"><path d="M28 3 10 28h13l-3 17 18-26H25z"/></svg>',
    "play": '<svg viewBox="0 0 48 48"><rect x="4" y="10" width="40" height="28" rx="8"/><path d="m20 18 10 6-10 6z"/></svg>',
    "insta": '<svg viewBox="0 0 48 48"><rect x="8" y="8" width="32" height="32" rx="9"/><circle cx="24" cy="24" r="7"/><circle cx="34" cy="14" r="1.5"/></svg>',
    "note": '<svg viewBox="0 0 48 48"><path d="M27 6v24a8 8 0 1 1-6-7.7M27 6c2 6 7 9 13 9"/></svg>',
    "mail": '<svg viewBox="0 0 48 48"><rect x="5" y="10" width="38" height="28" rx="4"/><path d="m6 12 18 14 18-14"/></svg>',
}


def page(name, title_it, title_en, body, desc_it):
    links = "".join(
        f'<a href="{h}"{" aria-current=page" if h == name else ""}>{t(i, e)}</a>' for h, i, e in NAV
    )
    return f"""<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title_it} · ERIN Soundlab</title>
<meta name="description" content="{desc_it}">
<meta property="og:title" content="ERIN Soundlab · {title_en}">
<meta property="og:description" content="{desc_it}">
<meta property="og:image" content="img/og.jpg">
<link rel="icon" href="img/erin-soundlab.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Oswald:wght@400;500;700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
<script src="site.js" defer></script>
</head>
<body>
<header class="nav">
  <div class="wrap">
    <a class="brand" href="index.html" aria-label="ERIN Soundlab"><img src="img/erin-soundlab.png" alt="" width="52" height="52"><span>ERIN<br><small>SOUNDLAB</small></span></a>
    <button class="burger" type="button" aria-label="Menu" aria-expanded="false"><i></i><i></i><i></i></button>
    <nav class="links">{links}</nav>
    <div class="lang" role="group" aria-label="Lingua / Language">
      <button type="button" data-set-lang="it" aria-pressed="true">IT</button>
      <button type="button" data-set-lang="en" aria-pressed="false">EN</button>
    </div>
  </div>
</header>
<main>
{body}
</main>
{SOCIAL}
<footer>
  <div class="wrap">
    <a class="brand small" href="index.html"><img src="img/erin-soundlab.png" alt="" width="36" height="36">ERIN AUDIO · ERIN SOUNDLAB</a>
    <nav>{links}</nav>
    <span>© <span class="yr">2026</span> · <a href="mailto:{EMAIL}">{EMAIL}</a> · {t("Fatto in Italia", "Made in Italy")}</span>
  </div>
</footer>
</body>
</html>
"""


SOCIAL = f"""<section class="social">
  <div class="wrap">
    <div>
      <h2>{t("Resta connesso", "Stay connected")}</h2>
      <p>{t("Tutorial, demo, aggiornamenti e nuovi plugin: scrivici per entrare nella lista della beta. I canali YouTube, Instagram e TikTok arrivano presto.",
            "Tutorials, demos, updates and new plugins: write to us to join the beta list. YouTube, Instagram and TikTok channels are coming soon.")}</p>
    </div>
    <div class="soc">
      <a href="mailto:{EMAIL}?subject=ERIN%20Soundlab%20beta">{ICON["mail"]}<span>Email</span></a>
      <span class="soon">{ICON["play"]}<span>YouTube</span></span>
      <span class="soon">{ICON["insta"]}<span>Instagram</span></span>
      <span class="soon">{ICON["note"]}<span>TikTok</span></span>
    </div>
  </div>
</section>"""

PLUGINS = [
    dict(id="pf2", name="PF2 Parametric Fuzz", img="img/pf2-clean.jpg", tag="Fuzz · EQ", badge=("Nuovo", "New"),
         it="Filtro parametrico a valvola che diventa fuzz: modo Clean per scolpire il tono, Dirty per farlo urlare.",
         en="A valve parametric filter that turns into a fuzz: Clean mode to sculpt your tone, Dirty to make it scream."),
    dict(id="verb", name="ERIN Verb", img="img/verb.jpg", tag="Reverb", badge=("Beta", "Beta"),
         it="Riverbero a convoluzione e ibrido con 16 stanze progettate con l'acustica fisica, in una carrozzeria anni '50.",
         en="Convolution and hybrid reverb with 16 rooms designed with physical acoustics, in a 1950s chassis."),
]


def plugin_card(p):
    return f"""<article class="card">
  <a href="plugin.html#{p['id']}"><img src="{p['img']}" alt="{p['name']}" loading="lazy" width="1437" height="1096"></a>
  <div class="body">
    <div class="row"><span class="tag">{p['tag']}</span><span class="badge">{t(*p['badge'])}</span></div>
    <h3>{p['name']}</h3>
    {t(p['it'], p['en'], 'p')}
    <div class="btns"><a class="btn" href="plugin.html#{p['id']}">{t("Scopri", "Discover")} →</a><a class="btn ghost" href="freeware.html#demo">{t("Demo", "Demo")}</a></div>
  </div>
</article>"""


FEATURES = f"""<div class="features">
  <div>{ICON["wave"]}<b>VST3 · AU · Standalone</b>{t("macOS (Windows in arrivo)", "macOS (Windows coming soon)")}</div>
  <div>{ICON["sliders"]}{t("<b>Suono pro</b>workflow semplice", "<b>Pro sound</b>simple workflow")}</div>
  <div>{ICON["infinity"]}{t("<b>Freeware e demo</b>prova prima di comprare", "<b>Freeware &amp; demos</b>try before you buy")}</div>
  <div>{ICON["bolt"]}{t("<b>Fatto da musicisti</b>per musicisti", "<b>Made by musicians</b>for musicians")}</div>
</div>"""

# ---------------------------------------------------------------- home
HOME = f"""<section class="hero">
  <div class="wrap">
    <div class="hero-text">
      <h1>ERIN<br>SOUNDLAB</h1>
      <p class="sub">{t("Plugin audio per musicisti creativi", "Audio plugins for creative musicians")}</p>
      <p class="cats">Fuzz · EQ · Reverb · Utilities</p>
      <div class="btns">
        <a class="btn cream" href="plugin.html">{t("Scopri i plugin", "Discover the plugins")} →</a>
        <a class="btn ghost" href="freeware.html">{t("Download gratuiti", "Free downloads")}</a>
      </div>
    </div>
    <div class="hero-valve"><img src="img/valvola.jpg" alt="" width="720" height="840"></div>
  </div>
</section>

<section class="featured">
  <div class="wrap">
    <h2 class="rule">{t("Plugin in evidenza", "Featured plugin")}</h2>
    <div class="feat-grid">
      <a href="plugin.html#pf2" class="feat-shot"><img src="img/pf2-dirty.jpg" alt="ERIN PF2 Parametric Fuzz" width="1437" height="1096"></a>
      <div>
        <span class="badge">{t("Nuovo", "New")}</span>
        <h3 class="big">PF2<br>Parametric Fuzz</h3>
        {t("Un circuito vero, simulato componente per componente: filtro parametrico a valvola, modo Clean e Dirty, curva di risposta in tempo reale e 16 preset di fabbrica.",
           "A real circuit, simulated component by component: valve parametric filter, Clean and Dirty modes, a live response curve and 16 factory presets.", "p")}
        <div class="btns col">
          <a class="btn cream" href="plugin.html#pf2">{t("Scopri PF2", "Discover PF2")} →</a>
          <a class="btn ghost" href="freeware.html#demo">{t("Demo gratuita", "Free demo")} ↓</a>
        </div>
      </div>
    </div>
    {FEATURES}
  </div>
</section>

<section>
  <div class="wrap">
    <div class="head-row"><h2>{t("Ultimi plugin", "Latest plugins")}</h2><a href="plugin.html">{t("Vedi tutti", "See all")} →</a></div>
    <div class="cards">{"".join(plugin_card(p) for p in PLUGINS)}</div>
  </div>
</section>"""

# ---------------------------------------------------------------- plugin
PF2_FEAT = [
    ("<b>Clean e Dirty</b>: due anime nello stesso pedale, dal boost d'equalizzazione al muro di fuzz.",
     "<b>Clean and Dirty</b>: two souls in one pedal, from EQ boost to a wall of fuzz."),
    ("<b>Gain, Frequency, Height, Bandwidth</b>: picco o notch dove vuoi, con 5 larghezze di banda.",
     "<b>Gain, Frequency, Height, Bandwidth</b>: a peak or a notch wherever you want, with 5 bandwidths."),
    ("<b>Curva in tempo reale</b>: il grafico mostra la risposta del modello mentre giri le manopole.",
     "<b>Live curve</b>: the display shows the model's response while you turn the knobs."),
    ("<b>Strumenti da studio</b>: VU in/out, meter PK/TP/RMS, Input Trim, Auto Level, A/B, undo/redo.",
     "<b>Studio tools</b>: in/out VU, PK/TP/RMS meter, Input Trim, Auto Level, A/B, undo/redo."),
    ("<b>16 preset di fabbrica</b> e interfaccia ridimensionabile in italiano o inglese.",
     "<b>16 factory presets</b> and a resizable interface in Italian or English."),
]
VERB_FEAT = [
    ("<b>Convoluzione o ibrido</b>: coda a convoluzione oppure algoritmica modulata, tarata sulla stessa stanza.",
     "<b>Convolution or hybrid</b>: a convolution tail or a modulated algorithmic one, matched to the same room."),
    ("<b>Reverb Scope</b>: il monitor mostra la risposta vera del preset, con predelay, prime riflessioni e coda.",
     "<b>Reverb Scope</b>: the monitor shows the preset's true response, with predelay, early reflections and tail."),
    ("<b>Pensato per il mix</b>: predelay a tempo, ducking, low/high cut, width, decay per banda.",
     "<b>Built for the mix</b>: tempo-synced predelay, ducking, low/high cut, width, per-band decay."),
    ("<b>Livello costante</b>: tutti i preset suonano allo stesso volume percepito (LUFS).",
     "<b>Consistent level</b>: every preset plays at the same perceived loudness (LUFS)."),
    ("<b>Le tue IR</b>: carica una risposta all'impulso tua; resta salvata nella sessione.",
     "<b>Your own IRs</b>: load your own impulse response; it is saved with the session."),
]
PF2_PRESETS = [("Fuzz classico", "Classic fuzz"), ("Muro di fuzz", "Fuzz wall"), ("Assolo che canta", "Singing lead"),
               ("Fuzz per basso", "Bass fuzz"), ("Ronzio lo-fi", "Lo-fi buzz"), ("Ritmica granulosa", "Gritty rhythm"),
               ("Wah fermo aperto", "Fixed wah, open"), ("Presenza 3 kHz", "Presence 3 kHz"),
               ("Medie scavate", "Scooped mids"), ("Notch anti-rimbombo 200 Hz", "Boom notch 200 Hz")]
VERB_PRESETS = ["Recital Hall", "Concert Hall", "Cathedral", "Brick Hall", "Live Room", "Wood Studio", "Stone Chamber",
                "Velvet Booth", "Close Air", "Gold Plate", "Silver Plate", "Chrome Plate", "Punch Plate", "Coil Tank",
                "Snap Gate", "Backwash"]


def feats(lst):
    return '<ul class="feat">' + "".join(f"<li>{t(i, e)}</li>" for i, e in lst) + "</ul>"


PLUGIN = f"""<section class="page-head">
  <div class="wrap">
    <h1>{t("I plugin", "Plugins")}</h1>
    {t("Niente scorciatoie, niente campioni presi da altri: ogni suono nasce da un modello nostro, verificato con migliaia di test automatici.",
       "No shortcuts, no borrowed samples: every sound comes from a model of our own, checked with thousands of automated tests.", "p", "lead")}
  </div>
</section>

<section id="pf2" class="product">
  <div class="wrap split">
    <div>
      <span class="badge">{t("Nuovo", "New")}</span>
      <h2 class="big"><small>ERIN AUDIO</small>PF2 Parametric Fuzz</h2>
      {t("Un filtro parametrico con valvola che in modo Dirty si trasforma in un fuzz ricco e reattivo al tocco.",
         "A valve parametric filter that turns, in Dirty mode, into a rich fuzz that reacts to your touch.", "p", "lead")}
      {feats(PF2_FEAT)}
      <h3 class="mini">{t("Alcuni preset", "Some presets")}</h3>
      <div class="presets">{"".join(f"<span>{t(i, e)}</span>" for i, e in PF2_PRESETS)}</div>
      <div class="btns"><a class="btn cream" href="shop.html#pf2">{t("Acquista", "Buy")} →</a><a class="btn ghost" href="freeware.html#demo">{t("Demo gratuita", "Free demo")}</a></div>
    </div>
    <div>
      <div class="switch" role="group" aria-label="Mode">
        <button type="button" data-shot="img/pf2-clean.jpg" data-target="pf2-shot" aria-pressed="false">CLEAN</button>
        <button type="button" data-shot="img/pf2-dirty.jpg" data-target="pf2-shot" aria-pressed="true">DIRTY</button>
      </div>
      <img id="pf2-shot" class="shot" src="img/pf2-dirty.jpg" alt="ERIN PF2" width="1437" height="1096">
      <p class="note">VST3 · AU · Standalone — macOS{t(" (Windows in arrivo)", " (Windows coming soon)")}</p>
    </div>
  </div>
</section>

<section id="verb" class="product">
  <div class="wrap split rev">
    <div>
      <img class="shot" src="img/verb.jpg" alt="ERIN Verb" loading="lazy">
      <p class="note">VST3 · AU · Standalone — macOS</p>
    </div>
    <div>
      <span class="badge">Beta</span>
      <h2 class="big"><small>ERIN AUDIO</small>ERIN Verb</h2>
      {t("Ogni preset è una stanza progettata: dimensioni, materiali, pubblico e aria. Il plugin ne calcola le riflessioni e la coda, poi ti lascia mettere le mani su tutto.",
         "Every preset is a designed room: size, materials, audience and air. The plugin computes its reflections and tail, then lets you get your hands on everything.", "p", "lead")}
      {feats(VERB_FEAT)}
      <h3 class="mini">{t("16 stanze", "16 rooms")}</h3>
      <div class="presets amber">{"".join(f"<span>{n}</span>" for n in VERB_PRESETS)}</div>
      <div class="btns"><a class="btn cream" href="shop.html#verb">{t("Acquista", "Buy")} →</a><a class="btn ghost" href="freeware.html#demo">{t("Demo gratuita", "Free demo")}</a></div>
    </div>
  </div>
</section>"""

# ---------------------------------------------------------------- freeware & demo
FREEWARE = f"""<section class="page-head">
  <div class="wrap">
    <h1>{t("Freeware e demo", "Freeware &amp; demos")}</h1>
    {t("Prova i plugin prima di comprarli. Le demo e i primi plugin gratuiti sono in preparazione: lasciaci la tua email e ti avvisiamo appena sono pronti.",
       "Try the plugins before you buy. Demos and the first free plugins are on the way: leave us your email and we'll let you know as soon as they're ready.", "p", "lead")}
  </div>
</section>
<section id="demo">
  <div class="wrap">
    <h2>{t("Demo", "Demos")}</h2>
    <div class="list">
      <div class="item"><img src="img/pf2-clean.jpg" alt="" width="1437" height="1096" loading="lazy"><div><h3>PF2 Parametric Fuzz</h3>{t("Versione di prova completa, con un breve silenzio periodico.", "Full trial version, with a short periodic silence.", "p")}<span class="soon-pill">{t("In arrivo", "Coming soon")}</span></div></div>
      <div class="item"><img src="img/verb.jpg" alt="" loading="lazy"><div><h3>ERIN Verb</h3>{t("Versione di prova completa, con un breve silenzio periodico.", "Full trial version, with a short periodic silence.", "p")}<span class="soon-pill">{t("In arrivo", "Coming soon")}</span></div></div>
    </div>
  </div>
</section>
<section id="freeware">
  <div class="wrap">
    <h2>Freeware</h2>
    {t("Piccoli strumenti gratuiti nati in laboratorio. Il primo arriva presto.", "Small free tools born in the lab. The first one is coming soon.", "p", "lead")}
    <div class="btns"><a class="btn cream" href="mailto:{EMAIL}?subject=Avvisami%20-%20freeware%20e%20demo">{t("Avvisami", "Notify me")} →</a></div>
  </div>
</section>"""

# ---------------------------------------------------------------- shop
def shop_item(p):
    return f"""<article class="card" id="{p['id']}">
  <img src="{p['img']}" alt="{p['name']}" loading="lazy" width="1437" height="1096">
  <div class="body">
    <h3>{p['name']}</h3>
    {t(p['it'], p['en'], 'p')}
    <div class="price">{t("Prezzo al lancio", "Launch price")}: <b>{t("in arrivo", "coming soon")}</b></div>
    <div class="btns"><a class="btn cream" href="mailto:{EMAIL}?subject=Avvisami%20-%20{p['name'].replace(' ', '%20')}">{t("Avvisami al lancio", "Notify me at launch")}</a></div>
  </div>
</article>"""


SHOP = f"""<section class="page-head">
  <div class="wrap">
    <h1>Shop</h1>
    {t("Le licenze si acquisteranno con carta o PayPal: ricevi subito il link per scaricare il plugin e la tua chiave di licenza via email. Una licenza vale per i tuoi computer personali.",
       "Licences will be sold by card or PayPal: you get the download link and your licence key by email straight away. One licence covers your personal computers.", "p", "lead")}
  </div>
</section>
<section>
  <div class="wrap">
    <div class="cards">{"".join(shop_item(p) for p in PLUGINS)}</div>
  </div>
</section>"""

# ---------------------------------------------------------------- tutorial
TUTS = [
    ("pf2-clean.jpg", "PF2: primi passi", "PF2: getting started", "Le manopole, i modi Clean e Dirty, come leggere la curva.", "The knobs, Clean and Dirty modes, how to read the curve."),
    ("pf2-dirty.jpg", "PF2: fuzz per basso e chitarra", "PF2: fuzz for bass and guitar", "Dai preset al tuo suono, con esempi audio.", "From the presets to your own sound, with audio examples."),
    ("verb.jpg", "ERIN Verb: scegliere la stanza", "ERIN Verb: choosing the room", "Sale, lastre e molla: quale usare nel mix.", "Halls, plates and spring: which one to use in a mix."),
]
TUTORIAL = f"""<section class="page-head">
  <div class="wrap">
    <h1>Tutorial</h1>
    {t("Video, guide e workflow per tirare fuori il meglio dai plugin. I primi video arrivano con il lancio, anche sul canale YouTube.",
       "Videos, guides and workflows to get the most out of the plugins. The first videos arrive with the launch, on YouTube too.", "p", "lead")}
  </div>
</section>
<section>
  <div class="wrap">
    <div class="cards three">{"".join(f'<article class="card"><div class="vid"><img src="img/{img}" alt="" loading="lazy" width="1437" height="1096">{ICON["play"]}</div><div class="body"><h3>{t(ti, te)}</h3>{t(di, de, "p")}<span class="soon-pill">{t("In arrivo", "Coming soon")}</span></div></article>' for img, ti, te, di, de in TUTS)}</div>
  </div>
</section>"""

# ---------------------------------------------------------------- about
ABOUT = f"""<section class="page-head about">
  <div class="wrap about-grid">
    <img src="img/erin-soundlab.png" alt="ERIN Soundlab" width="240" height="240">
    <div>
      <h1>{t("Chi siamo", "About")}</h1>
      {t("ERIN Soundlab è il laboratorio dietro ai plugin ERIN Audio: un piccolo studio italiano dove si suona, si saldano pedali e si scrive codice.",
         "ERIN Soundlab is the lab behind the ERIN Audio plugins: a small Italian studio where we play, solder pedals and write code.", "p", "lead")}
    </div>
  </div>
</section>
<section>
  <div class="wrap split">
    <div>
      <h2>{t("Come lavoriamo", "How we work")}</h2>
      {feats([
          ("<b>Da zero</b>: partiamo dagli schemi elettrici e dalle formule dell'acustica, non dai preset di qualcun altro.",
           "<b>From scratch</b>: we start from schematics and the equations of acoustics, not from someone else's presets."),
          ("<b>Verificato</b>: ogni versione passa migliaia di test automatici e la validazione dei plugin prima di uscire.",
           "<b>Verified</b>: every release passes thousands of automated tests and plugin validation before it ships."),
          ("<b>Per musicisti</b>: interfacce che si leggono al volo, in italiano o in inglese.",
           "<b>For musicians</b>: interfaces you can read at a glance, in Italian or English."),
      ])}
    </div>
    <div>
      <h2>{t("Contatti", "Contact")}</h2>
      {t("Per domande, collaborazioni o per entrare nella beta scrivici:", "For questions, collaborations or to join the beta, write to us:", "p", "lead")}
      <div class="btns"><a class="btn cream" href="mailto:{EMAIL}">{EMAIL}</a></div>
    </div>
  </div>
</section>"""

# ---------------------------------------------------------------- support
FAQ = [
    ("Quali sistemi sono supportati?", "Which systems are supported?",
     "macOS (Apple Silicon e Intel) in formato VST3, AU e Standalone. La versione per Windows è in preparazione.",
     "macOS (Apple Silicon and Intel) as VST3, AU and Standalone. The Windows version is on the way."),
    ("Come installo un plugin?", "How do I install a plugin?",
     "Apri l'installer e segui i passaggi: i plugin vanno nelle cartelle standard. Poi riapri la DAW e cerca il produttore \"ERIN Audio\".",
     "Open the installer and follow the steps: the plugins go into the standard folders. Then reopen your DAW and look for the manufacturer \"ERIN Audio\"."),
    ("La DAW non vede il plugin", "My DAW doesn't see the plugin",
     "Fai una nuova scansione dei plugin dalla DAW. In Logic, se l'AU non compare, riavvia il Mac. Se non basta scrivici con il nome della DAW e la versione di macOS.",
     "Rescan the plugins from your DAW. In Logic, if the AU doesn't show up, restart the Mac. If that doesn't help, write to us with your DAW and macOS version."),
    ("Posso cambiare la lingua?", "Can I change the language?",
     "Sì: l'interfaccia è in italiano o in inglese e la scelta resta salvata per tutte le sessioni.",
     "Yes: the interface is in Italian or English and your choice is saved for every session."),
    ("Ho perso la licenza", "I lost my licence",
     "Scrivici dall'email usata per l'acquisto e te la rimandiamo.",
     "Write to us from the email you used to buy and we'll send it again."),
]
SUPPORT = f"""<section class="page-head">
  <div class="wrap">
    <h1>{t("Supporto", "Support")}</h1>
    {t("Domande frequenti e assistenza. Se non trovi la risposta, scrivici: rispondiamo di solito entro due giorni lavorativi.",
       "Frequently asked questions and help. If you can't find the answer, write to us: we usually reply within two working days.", "p", "lead")}
  </div>
</section>
<section>
  <div class="wrap narrow">
    {"".join(f'<details class="faq"><summary>{t(qi, qe)}</summary>{t(ai, ae, "p")}</details>' for qi, qe, ai, ae in FAQ)}
    <div class="btns"><a class="btn cream" href="mailto:{EMAIL}?subject=Supporto%20ERIN">{t("Richiedi assistenza", "Ask for help")} →</a></div>
  </div>
</section>"""

PAGES = [
    ("index.html", "Plugin audio", "Audio plugins", HOME, "ERIN Soundlab: plugin audio per musicisti creativi. ERIN PF2 Parametric Fuzz ed ERIN Verb."),
    ("plugin.html", "Plugin", "Plugins", PLUGIN, "ERIN PF2 Parametric Fuzz ed ERIN Verb: caratteristiche, preset e formati."),
    ("freeware.html", "Freeware e demo", "Freeware & demos", FREEWARE, "Demo gratuite e freeware di ERIN Soundlab."),
    ("shop.html", "Shop", "Shop", SHOP, "Acquista le licenze dei plugin ERIN Audio."),
    ("tutorial.html", "Tutorial", "Tutorials", TUTORIAL, "Video e guide per i plugin ERIN Audio."),
    ("about.html", "Chi siamo", "About", ABOUT, "ERIN Soundlab, il laboratorio dietro ai plugin ERIN Audio."),
    ("support.html", "Supporto", "Support", SUPPORT, "Domande frequenti e assistenza per i plugin ERIN Audio."),
]

if __name__ == "__main__":
    for name, ti, te, body, desc in PAGES:
        (OUT / name).write_text(page(name, ti, te, body, desc), encoding="utf-8")
        print("scritto", name)
