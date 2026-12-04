#!/usr/bin/env python3
"""Genera le pagine del sito ERIN Soundlab (plugin ERIN Audio).

Ogni testo si scrive in italiano e inglese con t(it, en); tedesco e giapponese
vengono da i18n.py (chiave = testo inglese). `python3 build.py` genera una copia
del sito per lingua: italiano nella radice, poi en/, de/, ja/ (con hreflang),
così Google indicizza ogni lingua separatamente.
"""
import os, re, subprocess, sys
from pathlib import Path

LANG_ONLY = os.environ.get("ERIN_LANG")   # impostata da build.py stesso per ogni lingua

OUT = Path(__file__).parent
EMAIL = "erinhrstudio@proton.me"
BASE = "https://erinhrstudio.github.io/erin-audio-site/"   # indirizzo pubblico (cambialo se colleghi un dominio)

# Link esterni: lascia "" finché non esistono (il sito mostra "in arrivo").
SOCIAL = {"youtube": "https://www.youtube.com/@erinhrstudio", "instagram": "https://www.instagram.com/erin.soundlab/", "tiktok": "https://www.tiktok.com/@erinhrstudio"}
HANDLE = {"youtube": "@erinhrstudio", "instagram": "@erin.soundlab", "tiktok": "@erinhrstudio"}
SHOP_LINK = {"pf2": "", "verb": "", "impact": "", "neon": ""}      # link di acquisto del negozio esterno
DEMO_LINK = {"pf2": "", "verb": "", "impact": "", "neon": ""}      # link di download delle demo
PRICE = {"pf2": "", "verb": "", "impact": "", "neon": ""}          # es. "€ 49" — vuoto = "prezzo in arrivo"
FREE_LINK = {"tuna": "", "crackle": ""}  # (facoltativo) link diretto; vuoto = pulsante verso download.html#<plugin>
# File da scaricare per la pagina download.html: per i plugin a pagamento sono le demo,
# per i freeware la versione completa. Vuoto = "in arrivo".
DL = {
    "pf2":     {"mac": "", "win": "", "ver": ""},
    "verb":    {"mac": "", "win": "", "ver": ""},
    "impact":  {"mac": "", "win": "", "ver": ""},
    "neon":    {"mac": "", "win": "", "ver": ""},
    "crackle": {"mac": "", "win": "", "ver": "0.1.0"},
    "tuna":    {"mac": "", "win": "", "ver": "0.2.0"},
}


from i18n import DE, JA   # traduzioni tedesco e giapponese, chiave = testo inglese

LANGS = ["it", "en", "de", "ja"]


def t(it, en, tag="span", cls=""):
    """Testo nelle 4 lingue; DE e JA vengono da i18n.py (se mancano resta l'inglese)."""
    c = f' class="{cls}"' if cls else ""
    texts = {"it": it, "en": en, "de": DE.get(en, en), "ja": JA.get(en, en)}
    if LANG_ONLY:
        return f'<{tag}{c}>{texts[LANG_ONLY]}</{tag}>'
    return "".join(f'<{tag}{c} data-{l} lang="{l}">{texts[l]}</{tag}>' for l in LANGS)


def tx(it, en):
    """Testo semplice (senza tag) nella lingua della pagina, per title e meta."""
    l = LANG_ONLY or "it"
    return {"it": it, "en": en, "de": DE.get(en, en), "ja": JA.get(en, en)}[l]


def lang_dir(l):
    return "" if l == "it" else l + "/"


NAV = [
    ("index.html", "Home", "Home"),
    ("plugin.html", "Plugin", "Plugins"),
    ("freeware.html", "Freeware", "Freeware"),
    ("download.html", "Download", "Download"),
    ("tutorial.html", "Tutorial", "Tutorials"),
    ("shop.html", "Shop", "Shop"),
    ("about.html", "Chi siamo", "About"),
]
NAV_ACTIVE = {"pf2.html": "plugin.html", "verb.html": "plugin.html", "impact.html": "plugin.html", "neon.html": "plugin.html", "tuna.html": "freeware.html", "crackle.html": "freeware.html", "support.html": "about.html"}

I = {  # icone SVG a tratto
    "wave": '<path d="M2 24h8l4-10 6 22 6-30 6 26 4-8h10"/>',
    "dial": '<circle cx="24" cy="24" r="17"/><path d="M24 24l8-8"/><path d="M24 7v4M41 24h-4M7 24h4"/>',
    "layers": '<path d="m24 6 18 9-18 9-18-9z"/><path d="m6 24 18 9 18-9M6 33l18 9 18-9"/>',
    "gear": '<circle cx="24" cy="24" r="7"/><path d="M24 4v6M24 38v6M4 24h6M38 24h6M10 10l4 4M34 34l4 4M38 10l-4 4M14 34l-4 4"/>',
    "sliders": '<path d="M12 6v36M24 6v36M36 6v36"/><rect x="7" y="12" width="10" height="6" rx="2"/><rect x="19" y="28" width="10" height="6" rx="2"/><rect x="31" y="18" width="10" height="6" rx="2"/>',
    "infinity": '<path d="M24 24c-5-7-9-10-14-10a10 10 0 0 0 0 20c5 0 9-3 14-10s9-10 14-10a10 10 0 0 1 0 20c-5 0-9-3-14-10z"/>',
    "bolt": '<path d="M28 3 10 28h13l-3 17 18-26H25z"/>',
    "download": '<path d="M24 6v24M14 20l10 10 10-10M8 34v8h32v-8"/>',
    "flask": '<path d="M18 5h12M20 5v13L8 40a3 3 0 0 0 3 4h26a3 3 0 0 0 3-4L28 18V5"/><path d="M13 32h22"/>',
    "cart": '<path d="M3 7h7l5 25h24l4-17H13"/><circle cx="18" cy="40" r="3"/><circle cx="36" cy="40" r="3"/>',
    "play": '<rect x="4" y="10" width="40" height="28" rx="8"/><path d="m20 18 10 6-10 6z"/>',
    "insta": '<rect x="8" y="8" width="32" height="32" rx="9"/><circle cx="24" cy="24" r="7"/><circle cx="34" cy="14" r="1.5"/>',
    "note": '<path d="M27 6v24a8 8 0 1 1-6-7.7M27 6c2 6 7 9 13 9"/>',
    "mail": '<rect x="5" y="10" width="38" height="28" rx="4"/><path d="m6 12 18 14 18-14"/>',
    "monitor": '<rect x="4" y="7" width="40" height="27" rx="3"/><path d="M16 42h16M24 34v8"/><path d="M10 21h6l3-6 4 12 3-6h12"/>',
    "ab": '<path d="M6 36 13 12h2l7 24M9 28h10M28 12h7a6 6 0 0 1 0 12h-7zM28 24h8a6 6 0 0 1 0 12h-8z"/>',
    "apple": '<path d="M32 25c0-5 4-7 4-7-2-3-6-4-8-3-3 1-4 1-6 0-4-1-10 2-10 10 0 9 6 17 9 17 2 0 3-1 5-1s3 1 5 1c3 0 6-6 7-9 0 0-6-2-6-8zM27 10c2-2 3-5 2-7-2 0-5 2-6 4-1 2-1 4 0 5 2 0 3-1 4-2z"/>',
    "check": '<path d="m8 25 10 10 22-22"/>',
    "search": '<circle cx="21" cy="21" r="13"/><path d="m31 31 11 11"/>',
    "arrow": '<path d="M6 24h34M28 12l12 12-12 12"/>',
    "lang": '<circle cx="24" cy="24" r="18"/><path d="M6 24h36M24 6c6 6 6 30 0 36M24 6c-6 6-6 30 0 36"/>',
    "keys": '<rect x="4" y="10" width="40" height="28" rx="3"/><path d="M14 10v28M24 10v28M34 10v28"/><path d="M11 10v16h6V10M21 10v16h6V10M31 10v16h6V10"/>',
    "undo": '<path d="M16 14 6 24l10 10"/><path d="M6 24h24a12 12 0 0 1 0 24"/>',
}


def ic(name, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 48 48" aria-hidden="true">{I[name]}</svg>'


# ------------------------------------------------------------------ dati plugin
PLUGINS = {
    "pf2": dict(
        page="pf2.html", name="PF2", sub="Parametric Fuzz", full="PF2 Parametric Fuzz", cat="distortion",
        cat_l=("Distorsione · EQ", "Distortion · EQ"), badge=("Nuovo", "New"),
        shot="img/pf2-dirty.jpg", shot2="img/pf2-clean.jpg", w=1437, h=1096,
        short=("Fuzz parametrico a valvola: modo Clean per scolpire il tono, Dirty per farlo urlare.",
               "Valve parametric fuzz: Clean mode to sculpt your tone, Dirty to make it scream."),
        lead=("Un circuito vero, simulato componente per componente: un filtro parametrico a valvola che in modo Dirty diventa un fuzz ricco e reattivo al tocco.",
              "A real circuit, simulated component by component: a valve parametric filter that turns, in Dirty mode, into a rich fuzz that reacts to your touch."),
        checks=[("Modi Clean e Dirty", "Clean and Dirty modes"), ("Filtro parametrico a valvola", "Valve parametric filter"),
                ("Curva di risposta in tempo reale", "Live response curve"), ("VST3 / AU / Standalone", "VST3 / AU / Standalone")],
        icons=[("wave", "Modello del circuito", "Circuit model"), ("sliders", "Gain, Frequency<br>Height, Bandwidth", "Gain, Frequency<br>Height, Bandwidth"),
               ("monitor", "Curva in<br>tempo reale", "Live<br>curve"), ("ab", "A/B, undo<br>e redo", "A/B, undo<br>and redo"),
               ("lang", "Interfaccia<br>IT / EN", "IT / EN<br>interface"), ("apple", "macOS<br>VST3 · AU · Standalone", "macOS<br>VST3 · AU · Standalone")],
        story=("Carattere, controllo, creatività", "Character, control, creativity",
               "PF2 nasce dallo schema di un fuzz parametrico a valvola, ricostruito e simulato nota per nota. In modo Clean è un equalizzatore a picco o a notch con il colore della valvola; in modo Dirty lo stesso filtro guida il fuzz, così sposti la frequenza e il suono cambia carattere, dal wah fermo al muro di distorsione.",
               "PF2 comes from the schematic of a valve parametric fuzz, rebuilt and simulated note by note. In Clean mode it's a peak or notch equaliser with the colour of the valve; in Dirty mode the same filter drives the fuzz, so as you move the frequency the sound changes character, from fixed wah to a wall of distortion."),
        feats=[("Modi Clean e Dirty", "Clean and Dirty modes"),
               ("Controlli Gain, Frequency, Height e Bandwidth (5 larghezze)", "Gain, Frequency, Height and Bandwidth controls (5 widths)"),
               ("Picco o notch sulla frequenza che vuoi", "Peak or notch at any frequency"),
               ("Curva di risposta del modello in tempo reale", "Live model response curve"),
               ("VU in/out, meter PK / TP / RMS, Input Trim", "In/out VU, PK / TP / RMS meter, Input Trim"),
               ("Auto Level e Bypass", "Auto Level and Bypass"),
               ("A/B, undo/redo, 16 preset di fabbrica", "A/B, undo/redo, 16 factory presets"),
               ("Interfaccia ridimensionabile in italiano o inglese", "Resizable interface in Italian or English")],
        details=[("img/pf2-d-valvola.jpg", "Valvola accesa", "Glowing valve"), ("img/pf2-d-bandwidth.jpg", "5 larghezze di banda", "5 bandwidths"),
                 ("img/pf2-d-mode.jpg", "Clean o Dirty", "Clean or Dirty"), ("img/pf2-d-curva.jpg", "Risposta del modello", "Model response")],
        presets=[("Fuzz classico", "Classic fuzz"), ("Muro di fuzz", "Fuzz wall"), ("Assolo che canta", "Singing lead"),
                 ("Fuzz per basso", "Bass fuzz"), ("Ronzio lo-fi", "Lo-fi buzz"), ("Ritmica granulosa", "Gritty rhythm"),
                 ("Wah fermo aperto", "Fixed wah, open"), ("Presenza 3 kHz", "Presence 3 kHz"),
                 ("Medie scavate", "Scooped mids"), ("Notch anti-rimbombo 200 Hz", "Boom notch 200 Hz")],
    ),
    "verb": dict(
        page="verb.html", name="ERIN", sub="Verb", full="ERIN Verb", cat="reverb",
        cat_l=("Riverbero", "Reverb"), badge=("Beta", "Beta"),
        shot="img/verb.jpg", shot2=None, w=1536, h=1024,
        short=("Riverbero a convoluzione e ibrido: 16 stanze progettate con l'acustica fisica.",
               "Convolution and hybrid reverb: 16 rooms designed with physical acoustics."),
        lead=("Ogni preset è una stanza progettata: dimensioni, materiali, pubblico e aria. Il plugin ne calcola riflessioni e coda, poi ti lascia mettere le mani su tutto.",
              "Every preset is a designed room: size, materials, audience and air. The plugin computes its reflections and tail, then lets you get your hands on everything."),
        checks=[("Convoluzione o ibrido", "Convolution or hybrid"), ("16 stanze, lastre e molla", "16 rooms, plates and spring"),
                ("Reverb Scope in tempo reale", "Live Reverb Scope"), ("VST3 / AU / Standalone", "VST3 / AU / Standalone")],
        icons=[("layers", "16 stanze<br>progettate", "16 designed<br>rooms"), ("infinity", "Convoluzione<br>o ibrido", "Convolution<br>or hybrid"),
               ("monitor", "Reverb<br>Scope", "Reverb<br>Scope"), ("sliders", "Ducking, width<br>low/high cut", "Ducking, width<br>low/high cut"),
               ("ab", "A/B, undo<br>e redo", "A/B, undo<br>and redo"), ("apple", "macOS<br>VST3 · AU · Standalone", "macOS<br>VST3 · AU · Standalone")],
        story=("Stanze vere, calcolate", "Real rooms, computed",
               "Le stanze di ERIN Verb non vengono da registrazioni di altri: sono progettate con l'acustica fisica, dalla geometria ai materiali fino all'assorbimento dell'aria. Ne escono riflessioni e code credibili, con lo stesso volume percepito su tutti i preset, pronte per il mix.",
               "ERIN Verb's rooms don't come from other people's recordings: they're designed with physical acoustics, from geometry to materials to air absorption. The result is believable reflections and tails, at the same perceived loudness on every preset, ready for the mix."),
        feats=[("Convoluzione o coda ibrida modulata", "Convolution or modulated hybrid tail"),
               ("Reverb Scope con predelay, prime riflessioni e coda", "Reverb Scope with predelay, early reflections and tail"),
               ("Predelay a tempo, ducking, width, low/high cut", "Tempo-synced predelay, ducking, width, low/high cut"),
               ("Decay per banda (bassi e alti)", "Per-band decay (lows and highs)"),
               ("Livello costante su tutti i preset (LUFS)", "Constant level on every preset (LUFS)"),
               ("Carica le tue risposte all'impulso", "Load your own impulse responses"),
               ("A/B, undo/redo, preset utente", "A/B, undo/redo, user presets"),
               ("Interfaccia ridimensionabile anni '50", "Resizable 1950s interface")],
        details=[("img/verb-d-scope.jpg", "Reverb Scope", "Reverb Scope"), ("img/verb-d-manopole.jpg", "Sei manopole per il mix", "Six knobs for the mix"),
                 ("img/verb-d-valvola.jpg", "Clic sulla valvola = Power", "Click the valve = Power"), ("img/verb-d-barra.jpg", "Preset, A/B, Extra", "Presets, A/B, Extra")],
        presets=[(n, n) for n in ["Recital Hall", "Concert Hall", "Cathedral", "Brick Hall", "Live Room", "Wood Studio", "Stone Chamber",
                                  "Velvet Booth", "Close Air", "Gold Plate", "Silver Plate", "Chrome Plate", "Punch Plate", "Coil Tank",
                                  "Snap Gate", "Backwash"]],
    ),
    "impact": dict(
        page="impact.html", name="Impact", sub="Adaptive Clipper", full="ERIN Impact", short_name="Impact", cat="dynamics",
        cat_l=("Dinamica · Clipper", "Dynamics · Clipper"), badge=("Nuovo", "New"),
        shot="img/impact.jpg", shot2=None, w=1774, h=887,
        short=("Clipper stereo a soglia adattiva: ogni transiente perde la stessa quantità di picco, forte o piano che sia.",
               "Adaptive-threshold stereo clipper: every transient loses the same amount of peak, loud or soft."),
        lead=("Più volume senza schiacciare il groove. Impact Lock segue ogni colpo e ne taglia il picco della quantità che scegli, Body Guard protegge i bassi e il soffitto True Peak tiene l'uscita sotto controllo.",
              "More loudness without flattening the groove. Impact Lock follows every hit and trims its peak by the amount you choose, Body Guard protects the low end and the True Peak ceiling keeps the output in check."),
        checks=[("Impact Lock: soglia adattiva per transiente", "Impact Lock: per-transient adaptive threshold"), ("Hard, Soft, Clean e Tube", "Hard, Soft, Clean and Tube"),
                ("Oversampling fino a 16× e soffitto True Peak", "Up to 16× oversampling and True Peak ceiling"), ("VST3 / AU / Standalone", "VST3 / AU / Standalone")],
        icons=[("bolt", "Impact Lock<br>adattivo", "Adaptive<br>Impact Lock"), ("wave", "Hard, Soft<br>Clean, Tube", "Hard, Soft<br>Clean, Tube"),
               ("layers", "Oversampling<br>da 1× a 16×", "Oversampling<br>1× to 16×"), ("dial", "Soffitto<br>True Peak", "True Peak<br>ceiling"),
               ("sliders", "Body Guard<br>e Auto Gain", "Body Guard<br>and Auto Gain"), ("apple", "macOS<br>VST3 · AU · Standalone", "macOS<br>VST3 · AU · Standalone")],
        story=("Il picco giusto, colpo per colpo", "The right peak, hit by hit",
               "Un clipper normale taglia tutto sopra la stessa soglia: i colpi forti perdono tanto, quelli piano niente. ERIN Impact riconosce ogni transiente e sposta la soglia insieme a lui, così ogni colpo perde più o meno gli stessi dB e la dinamica del groove resta viva. L'oversampling a fase lineare e l'antialiasing tengono pulite le alte frequenze, e Delta ti fa sentire esattamente cosa stai togliendo.",
               "A normal clipper cuts everything above the same threshold: loud hits lose a lot, soft ones nothing. ERIN Impact recognises every transient and moves the threshold with it, so each hit loses about the same number of dB and the groove's dynamics stay alive. Linear-phase oversampling and antialiasing keep the highs clean, and Delta lets you hear exactly what you're taking away."),
        feats=[("Impact Lock: soglia adattiva per ogni transiente", "Impact Lock: adaptive threshold for every transient"),
               ("Modi Hard, Soft, Clean e Tube", "Hard, Soft, Clean and Tube modes"),
               ("Oversampling a fase lineare 1×, 2×, 4×, 8×, 16× con antialiasing", "Linear-phase oversampling 1×, 2×, 4×, 8×, 16× with antialiasing"),
               ("Soffitto Off, Sample o True Peak", "Ceiling Off, Sample or True Peak"),
               ("Body Guard per i bassi, con frequenza da 40 a 300 Hz", "Body Guard for the low end, from 40 to 300 Hz"),
               ("Auto Gain a volume percepito, Delta e Bypass", "Loudness-matched Auto Gain, Delta and Bypass"),
               ("Mix, Softness e passa-alto", "Mix, Softness and high-pass filter"),
               ("Meter del clipping in dB e true peak in uscita", "Clipping meter in dB and true peak output")],
        details=[("img/impact-d-meter.jpg", "Meter del clipping", "Clipping meter"), ("img/impact-d-modi.jpg", "Hard, Soft, Clean, Tube", "Hard, Soft, Clean, Tube"),
                 ("img/impact-d-character.jpg", "Mix, Softness, Body Guard", "Mix, Softness, Body Guard"), ("img/impact-d-ceiling.jpg", "Soffitto Sample o True Peak", "Sample or True Peak ceiling")],
        presets_title=("Modi e soffitto", "Modes and ceiling"),
        presets=[("Hard", "Hard"), ("Soft", "Soft"), ("Clean", "Clean"), ("Tube", "Tube"), ("Oversampling 1×–16×", "Oversampling 1×–16×"),
                 ("Soffitto Off", "Ceiling Off"), ("Soffitto Sample", "Sample ceiling"), ("Soffitto True Peak", "True Peak ceiling")],
    ),
    "neon": dict(
        page="neon.html", name="Neon", sub="Analog Poly Synth", full="ERIN Neon", short_name="Neon", cat="synth",
        cat_l=("Strumenti · Synth", "Instruments · Synth"), badge=("Nuovo", "New"),
        shot="img/neon.jpg", shot2=None, w=1774, h=887,
        short=("Synth analogico polifonico dal suono anni '80: pad, arpeggi e sequenze synthwave, con un'anima rock.",
               "Polyphonic analog synth with an '80s sound: synthwave pads, arpeggios and sequences, with a rock soul."),
        lead=("Il primo strumento ERIN Audio. Oscillatori e filtro dal carattere analogico, arpeggiatore e sequencer a tempo con la DAW, chorus, eco a nastro e una sezione ROCK con overdrive, fuzz e ottava.",
              "The first ERIN Audio instrument. Oscillators and a filter with analog character, an arpeggiator and sequencer synced to your DAW, chorus, tape echo and a ROCK section with overdrive, fuzz and octave."),
        checks=[("Synth polifonico fino a 16 voci", "Polyphonic synth, up to 16 voices"), ("Arpeggiatore e sequencer a 16 passi", "Arpeggiator and 16-step sequencer"),
                ("Sezione ROCK e GESTO registrabile", "ROCK section and recordable GESTO"), ("VST3 / AU / Standalone", "VST3 / AU / Standalone")],
        icons=[("keys", "Fino a<br>16 voci", "Up to<br>16 voices"), ("wave", "Classico o<br>a due oscillatori", "Classic or<br>dual-oscillator"),
               ("sliders", "Arp e sequencer<br>a 16 passi", "Arp and<br>16-step sequencer"), ("bolt", "ROCK: OD<br>FUZZ, OCT", "ROCK: OD<br>FUZZ, OCT"),
               ("layers", "52 preset<br>in 12 categorie", "52 presets<br>in 12 categories"), ("apple", "macOS<br>VST3 · AU · Standalone", "macOS<br>VST3 · AU · Standalone")],
        story=("Notti al neon", "Neon nights",
               "ERIN Neon nasce per i suoni delle colonne sonore anni '80: pad larghi che respirano, arpeggi che corrono a tempo, bassi in sequenza e lead d'ottava. Ogni voce ha la sua piccola deriva analogica, e il motore POLY classico somma saw, pulse e sub da un solo oscillatore come i polifonici d'epoca. Poi la sezione ROCK lo spinge altrove: overdrive, fuzz e ottava prima del chorus o dopo gli effetti, con i bassi puliti in parallelo. Il NEON SCOPE mostra la forma d'onda e il filtro sopra una città al neon.",
               "ERIN Neon is made for the sounds of '80s soundtracks: wide breathing pads, arpeggios running in time, sequenced basses and octave leads. Every voice has its own touch of analog drift, and the classic POLY engine sums saw, pulse and sub from a single oscillator like the polysynths of the era. Then the ROCK section pushes it somewhere else: overdrive, fuzz and octave before the chorus or after the effects, with clean lows in parallel. The NEON SCOPE shows the waveform and the filter over a neon city."),
        feats=[("2 oscillatori con hard sync, sub e rumore, o motore POLY classico", "2 oscillators with hard sync, sub and noise, or classic POLY engine"),
               ("Filtro a 4 poli con risonanza e saturazione, passa-alto a 4 posizioni", "4-pole filter with resonance and saturation, 4-position high-pass"),
               ("Arpeggiatore e sequencer a 16 passi a tempo, con swing", "Tempo-synced arpeggiator and 16-step sequencer, with swing"),
               ("Ombra, Bordone, Muta e Lock per arpeggi che cambiano", "Shadow, Drone, Mutate and Lock for evolving arpeggios"),
               ("ROCK: overdrive, fuzz e ottava, leva ±12 semitoni, accordo power", "ROCK: overdrive, fuzz and octave, ±12 semitone whammy, power chord"),
               ("Chorus I / II, eco a nastro ping-pong, molla o sala, pompa a tempo", "Chorus I / II, ping-pong tape echo, spring or hall, tempo-synced pump"),
               ("GESTO: una manopola che apre tutto, registrabile in loop di 2 battute", "GESTO: one knob that opens everything up, recordable as a 2-bar loop"),
               ("VINTAGE, preset utente, A/B, interfaccia in italiano o inglese", "VINTAGE, user presets, A/B, interface in Italian or English")],
        details=[("img/neon-d-scope.jpg", "NEON SCOPE", "NEON SCOPE"), ("img/neon-d-arp.jpg", "Arpeggiatore e sequencer", "Arpeggiator and sequencer"),
                 ("img/neon-d-rock.jpg", "ROCK e SPACE", "ROCK and SPACE"), ("img/neon-d-gesto.jpg", "GESTO registrabile", "Recordable GESTO")],
        presets_title=("52 preset in 12 categorie", "52 presets in 12 categories"),
        presets=[("Pad", "Pads"), ("Arpeggi", "Arpeggios"), ("Sequenze", "Sequences"), ("Bassi", "Basses"), ("Lead", "Leads"), ("Keys", "Keys"),
                 ("Brass", "Brass"), ("Droni", "Drones"), ("Rock", "Rock"), ("FX", "FX"), ("Poly classico", "Classic poly"), ("Vintage", "Vintage")],
    ),
    "tuna": dict(
        page="tuna.html", name="TUNA", sub="Precision Tuner", full="ERIN TUNA", short_name="TUNA", cat="utility", free=True,
        cat_l=("Utility · Accordatore", "Utility · Tuner"), badge=("Gratis", "Free"),
        shot="img/tuna.jpg", shot2=None, w=1774, h=887,
        short=("Accordatore cromatico di precisione per chitarra, basso e ukulele, con accordature alternative.",
               "Precision chromatic tuner for guitar, bass and ukulele, with alternate tunings."),
        lead=("Precisione entro 0,5 cent, risposta in meno di 200 ms e l'audio che passa intatto. Mettilo all'inizio della catena e accorda senza uscire dalla DAW.",
              "Accurate to within 0.5 cents, responds in under 200 ms, and your audio passes through untouched. Put it first in the chain and tune without leaving your DAW."),
        checks=[("Cromatico, chitarra, basso, ukulele", "Chromatic, guitar, bass, ukulele"), ("Accordature alternative", "Alternate tunings"),
                ("Mute e nota di riferimento", "Mute and reference tone"), ("macOS e Windows", "macOS and Windows")],
        icons=[("dial", "Precisione<br>entro 0,5 cent", "Within<br>0.5 cent"), ("bolt", "Risposta<br>sotto 200 ms", "Responds<br>under 200 ms"),
               ("layers", "19 accordature<br>pronte", "19 ready-made<br>tunings"), ("sliders", "Calibrazione<br>La4 430–450 Hz", "A4 calibration<br>430–450 Hz"),
               ("lang", "Interfaccia IT / EN<br>C D E o Do Re Mi", "IT / EN interface<br>C D E or Do Re Mi"), ("monitor", "macOS · Windows<br>VST3 · AU · Standalone", "macOS · Windows<br>VST3 · AU · Standalone")],
        story=("Accordato, subito", "In tune, right away",
               "TUNA legge la nota con un'analisi di periodicità fatta su misura per gli strumenti a corda: trova la fondamentale anche sulle corde basse del basso a cinque corde, tiene ferma la lancetta e non si lascia ingannare dalle armoniche. Nei modi per strumento ti indica la corda più vicina dell'accordatura scelta.",
               "TUNA reads the note with a periodicity analysis built for stringed instruments: it finds the fundamental even on the low strings of a five-string bass, keeps the needle steady and isn't fooled by harmonics. In the instrument modes it shows you the nearest string of the tuning you picked."),
        feats=[("Modi Chromatic, Guitar, Bass e Ukulele", "Chromatic, Guitar, Bass and Ukulele modes"),
               ("Drop D, mezzo tono sotto, DADGAD, Open G/D/E, 7 corde, basso 4/5/6 corde e altre", "Drop D, half step down, DADGAD, Open G/D/E, 7 strings, 4/5/6-string bass and more"),
               ("Lancetta ±50 cent, nota, ottava, frequenza e scarto", "±50 cent needle, note, octave, frequency and offset"),
               ("Precisione entro 0,5 cent da B0 a C8", "Accurate to within 0.5 cents from B0 to C8"),
               ("Mute per accordare in silenzio", "Mute for silent tuning"),
               ("Nota di riferimento per accordare a orecchio", "Reference tone for tuning by ear"),
               ("Calibrazione del La4 da 430 a 450 Hz", "A4 calibration from 430 to 450 Hz"),
               ("Interfaccia ridimensionabile in italiano o inglese", "Resizable interface in Italian or English")],
        details=[("img/tuna-d-display.jpg", "Lancetta ±50 cent", "±50 cent needle"), ("img/tuna-d-mode.jpg", "Modi e calibrazione", "Modes and calibration"),
                 ("img/tuna-d-input.jpg", "Sensibilità d'ingresso", "Input sensitivity"), ("img/tuna-d-pesce.jpg", "Grafica originale", "Original artwork")],
        presets_title=("Accordature", "Tunings"),
        presets=[("Standard", "Standard"), ("Drop D", "Drop D"), ("Mezzo tono sotto", "Half step down"), ("Un tono sotto", "Whole step down"),
                 ("Drop C", "Drop C"), ("DADGAD", "DADGAD"), ("Open G", "Open G"), ("Open D", "Open D"), ("Open E", "Open E"),
                 ("Chitarra 7 corde", "7-string guitar"), ("Basso 4, 5 e 6 corde", "4, 5 and 6-string bass"),
                 ("Ukulele G alto e G basso", "Ukulele high G and low G"), ("Ukulele baritono", "Baritone ukulele")],
        req=("macOS: VST3, AU, Standalone<br>Windows 10/11: VST3, Standalone", "macOS: VST3, AU, Standalone<br>Windows 10/11: VST3, Standalone"),
    ),
    "crackle": dict(
        page="crackle.html", name="Vinyl", sub="Crackle", full="ERIN Vinyl Crackle", short_name="Vinyl Crackle", cat="lofi", free=True,
        cat_l=("Lo-fi · Texture", "Lo-fi · Texture"), badge=("Gratis", "Free"),
        shot="img/crackle.jpg", shot2=None, w=1774, h=887,
        short=("Rumore di superficie di vinile, gommalacca, nastro e radio AM, generato in tempo reale.",
               "Surface noise of vinyl, shellac, tape and AM radio, generated in real time."),
        lead=("Crackle, fruscio, pop, wow & flutter e quattro stadi d'invecchiamento: tutto generato in tempo reale, senza un solo campione registrato, così non suona mai come un loop.",
              "Crackle, hiss, pops, wow & flutter and four stages of ageing: all generated in real time, without a single recorded sample, so it never sounds like a loop."),
        checks=[("Vinile, gommalacca, nastro, radio AM", "Vinyl, shellac, tape, AM radio"), ("Quattro stadi d'invecchiamento", "Four ageing stages"),
                ("Nessun campione registrato", "No recorded samples"), ("macOS e Windows", "macOS and Windows")],
        icons=[("sliders", "4 supporti<br>diversi", "4 different<br>media"), ("wave", "Crackle, hiss<br>e pop", "Crackle, hiss<br>and pops"),
               ("dial", "Wow<br>& flutter", "Wow<br>& flutter"), ("infinity", "Procedurale<br>senza campioni", "Procedural<br>no samples"),
               ("layers", "Vinile che gira<br>e VU", "Spinning record<br>and VU"), ("monitor", "macOS · Windows<br>VST3 · AU · Standalone", "macOS · Windows<br>VST3 · AU · Standalone")],
        story=("Il suono del tempo", "The sound of time",
               "Ogni supporto ha il suo carattere: il vinile con i graffi che tornano a ogni giro, la gommalacca ruggente dei 78 giri, il nastro con fruscio chiaro e dropout, la radio AM che svanisce e torna. Il cursore AGE porta tutto da un disco quasi nuovo a uno consumato, e il vinile al centro gira a tempo con il motore.",
               "Every medium has its own character: vinyl with scratches that come back on every turn, the roaring shellac of 78s, tape with bright hiss and dropouts, AM radio that fades away and comes back. The AGE slider takes everything from an almost new record to a worn-out one, and the record in the middle spins in time with the engine."),
        feats=[("Tipi Vinile, Gommalacca, Nastro e Radio AM", "Vinyl, Shellac, Tape and AM Radio types"),
               ("Crackle, Hiss e Pop regolabili", "Adjustable Crackle, Hiss and Pop"),
               ("Graffi fissi che tornano a ogni giro del disco", "Fixed scratches that return on every turn of the record"),
               ("Wow & flutter realistici", "Realistic wow & flutter"),
               ("AGE in quattro stadi: banda, difetti e saturazione", "Four-stage AGE: bandwidth, defects and saturation"),
               ("Stereo, Mix, Tone e Output", "Stereo, Mix, Tone and Output"),
               ("Vinile animato e VU meter", "Animated record and VU meter"),
               ("Interfaccia ridimensionabile in italiano o inglese", "Resizable interface in Italian or English")],
        details=[("img/crackle-d-disco.jpg", "Il vinile gira con il suono", "The record spins with the sound"), ("img/crackle-d-type.jpg", "Quattro supporti", "Four media"),
                 ("img/crackle-d-age.jpg", "AGE da I a IV", "AGE from I to IV"), ("img/crackle-d-vu.jpg", "VU meter", "VU meter")],
        presets_title=("Supporti", "Media"),
        presets=[("Vinile 33⅓", "Vinyl 33⅓"), ("Gommalacca 78", "Shellac 78"), ("Nastro", "Tape"), ("Radio AM", "AM radio")],
        req=("macOS: VST3, AU, Standalone<br>Windows 10/11: VST3, Standalone", "macOS: VST3, AU, Standalone<br>Windows 10/11: VST3, Standalone"),
    ),
}


def ext(url, label_html, cls, fallback_href):
    """Pulsante verso un link esterno, o verso la pagina interna finché il link non c'è."""
    return f'<a class="{cls}" href="{url or fallback_href}">{label_html}</a>'


def price(k):
    if PLUGINS[k].get("free"):
        return t("Gratis", "Free", "b")
    return f'<b>{PRICE[k]}</b>' if PRICE[k] else t("Prezzo in arrivo", "Price coming soon", "b")


def free_dl(k, label_html, cls):
    """Download di un freeware; finché il link non c'è, una email per riceverlo."""
    p = PLUGINS[k]
    return ext(FREE_LINK[k], label_html, cls, "download.html#" + k)


def side_btn(k, cls):
    """Secondo pulsante: demo per i plugin a pagamento, download per i gratuiti."""
    if PLUGINS[k].get("free"):
        return free_dl(k, t("Scarica gratis", "Free download") + " " + ic("download", "ic sm"), cls)
    return ext(DEMO_LINK[k], t("Demo gratuita", "Free demo") + " " + ic("download", "ic sm"), cls, "download.html#" + k)


# ------------------------------------------------------------------ cornice
def social_links(cls="soc"):
    out = []
    for k, ico, name in (("youtube", "play", "YouTube"), ("instagram", "insta", "Instagram"), ("tiktok", "note", "TikTok")):
        if SOCIAL[k]:
            out.append(f'<a href="{SOCIAL[k]}" target="_blank" rel="noopener">{ic(ico)}<span>{name}</span></a>')
        else:
            out.append(f'<span class="soon" title="In arrivo / Coming soon">{ic(ico)}<span>{name}</span></span>')
    return f'<div class="{cls}">' + "".join(out) + "</div>"


NEWSLETTER = f"""<section class="newsletter">
  <div class="wrap">
    <div>
      <h2>{t("Resta aggiornato", "Stay updated")}</h2>
      {t("Nuovi plugin, versioni, tutorial e offerte esclusive.", "New plugins, releases, tutorials and exclusive offers.", "p")}
    </div>
    <form class="nl" data-mail="{EMAIL}">
      {ic("mail")}<input type="email" required placeholder="Email" aria-label="Email">
      <button type="submit">{t("Iscriviti", "Subscribe")}</button>
    </form>
    {social_links()}
  </div>
</section>"""


def page(name, title_it, title_en, body, desc):
    active = NAV_ACTIVE.get(name, name)
    links = "".join(f'<a href="{h}"{" aria-current=page" if h == active else ""}>{t(i, e)}</a>' for h, i, e in NAV)
    flinks = "".join(f'<a href="{h}">{t(i, e)}</a>' for h, i, e in [
        ("support.html", "Supporto", "Support"), ("support.html#faq", "FAQ", "FAQ"),
        ("licenze.html", "Licenze", "Licences"), ("support.html#aggiornamenti", "Aggiornamenti", "Updates"),
        ("privacy.html", "Privacy", "Privacy")])
    lang = LANG_ONLY or "it"
    file = "" if name == "index.html" else name
    url = BASE + lang_dir(lang) + file
    seo = SEO.get(name)
    title = tx(*seo[:2]) if seo else tx(title_it, title_en)
    desc = (tx(*seo[2:]) if seo else desc).replace('"', "&quot;")
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{BASE}{lang_dir(l)}{file}">\n' for l in LANGS)
    alts += f'<link rel="alternate" hreflang="x-default" href="{BASE}en/{file}">'
    root = "" if lang == "it" else "../"
    langlinks = "".join(f'<a href="{root}{lang_dir(l)}{name if name != "index.html" else ""}" hreflang="{l}" lang="{l}"'
                        f'{" aria-current=true" if l == lang else ""}{" title=日本語" if l == "ja" else ""}>{l.upper()}</a>' for l in LANGS)
    if name == "index.html":
        langlinks = langlinks.replace(f'href="{root}"', f'href="{root or "./"}"')
    ld = LDJSON.get(name, "")
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · ERIN Soundlab</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
{alts}
<meta name="theme-color" content="#0c0a0e">
<meta property="og:type" content="website">
<meta property="og:site_name" content="ERIN Soundlab">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title} · ERIN Soundlab">
<meta property="og:locale" content="{ {"it": "it_IT", "en": "en_US", "de": "de_DE", "ja": "ja_JP"}[lang] }">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{BASE}img/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{BASE}img/og.jpg">
<link rel="icon" href="img/logo-erin-v2.png">
<link rel="preload" href="fonts/oswald-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="fonts/fonts.css">
<link rel="stylesheet" href="style.css">
<script src="site.js" defer></script>
{ld}
</head>
<body>
<header class="top">
  <div class="wrap">
    <a class="logo" href="index.html" aria-label="ERIN Soundlab"><img src="img/logo-erin-v2.png" alt="ERIN Soundlab" width="240" height="240"></a>
    <div class="top-main">
      <div class="top-line">
        <a class="wordmark" href="index.html">ERIN SOUNDLAB</a>
        <span class="tagline">Audio plugins for creative musicians</span>
        <div class="top-tools">
          <nav class="lang" aria-label="Lingua / Language">{langlinks}</nav>
          <a class="cart" href="download.html" aria-label="Download" title="Download">{ic("download")}</a>
          <button class="burger" type="button" aria-label="Menu" aria-expanded="false"><i></i><i></i><i></i></button>
        </div>
      </div>
      <nav class="links">{links}</nav>
    </div>
  </div>
</header>
<main>
{body}
</main>
{NEWSLETTER}
<footer>
  <div class="wrap">
    <a class="foot-brand" href="index.html"><img src="img/logo-erin-v2.png" alt="" width="64" height="64"><span><b>ERIN SOUNDLAB</b><small>Audio plugins for creative musicians</small></span></a>
    <nav>{flinks}</nav>
    {social_links("soc small")}
  </div>
  <div class="wrap legal">© <span class="yr">2026</span> ERIN Audio · <a href="mailto:{EMAIL}">{EMAIL}</a> · {t("Fatto in Italia", "Made in Italy")}</div>
</footer>
</body>
</html>
"""


def page_head(it, en, lead_it, lead_en, crumb=None):
    c = ""
    if crumb:
        c = f'<div class="crumb"><a href="plugin.html">{t("Plugin", "Plugins")}</a> › {crumb}</div>'
    return f"""<section class="page-head">
  <div class="wrap">{c}
    <h1>{t(it, en)}</h1>
    {t(lead_it, lead_en, "p", "lead")}
  </div>
</section>"""


# ------------------------------------------------------------------ home
def slide(k, p, first):
    checks = "".join(f"<li>{ic('check')}{t(i, e)}</li>" for i, e in p["checks"])
    return f"""<div class="slide{' on' if first else ''}" data-slide>
  <a class="slide-shot" href="{p['page']}"><img src="{p['shot']}" alt="{p['full']}" width="{p['w']}" height="{p['h']}"{'' if first else ' loading="lazy"'}></a>
  <div class="slide-text">
    <h3 class="pname">{p['name']}<small>{p['sub']}</small></h3>
    {t(*p['short'], "p")}
    <ul class="checks">{checks}</ul>
    <a class="btn teal" href="{p['page']}">{t("Scopri", "Discover")} {p.get('short_name') or (p['name'] if k == 'pf2' else 'Verb')} {ic("arrow", "ic sm")}</a>
    {side_btn(k, "btn ghost")}
  </div>
</div>"""


CATS = f"""<div class="cats">
  <a href="plugin.html?cat=synth">{ic("keys")}{t("Synth<br>& strumenti", "Synths<br>& instruments")}</a>
  <a href="plugin.html?cat=distortion">{ic("wave")}{t("Distorsione<br>& fuzz", "Distortion<br>& fuzz")}</a>
  <a href="plugin.html?cat=dynamics">{ic("bolt")}{t("Dinamica<br>& clipper", "Dynamics<br>& clipping")}</a>
  <a href="plugin.html?cat=reverb">{ic("layers")}{t("Riverbero<br>& spazio", "Reverb<br>& space")}</a>
  <a href="plugin.html?cat=lofi">{ic("dial")}{t("Lo-fi<br>& texture", "Lo-fi<br>& texture")}</a>
  <a href="plugin.html?cat=utility">{ic("gear")}{t("Utility<br>& strumenti", "Utilities<br>& tools")}</a>
</div>"""

TILES = f"""<div class="tiles">
  <a href="freeware.html">{ic("download")}<span><b>{t("Download gratuiti", "Free downloads")}</b>{t("Plugin gratuiti e utility", "Free plugins and utilities")}</span></a>
  <a href="download.html">{ic("flask")}<span><b>Download</b>{t("Demo e freeware", "Demos and freeware")}</span></a>
  <a href="shop.html">{ic("cart")}<span><b>Shop</b>{t("Licenze e versioni complete", "Licences and full versions")}</span></a>
  <svg class="tile-wave" viewBox="0 0 300 60" aria-hidden="true"><path d="M0 30h40l6-6 6 12 6-20 6 28 6-34 6 40 6-44 6 46 6-40 6 30 6-22 6 16 6-10 6 6h120"/></svg>
</div>"""


def plugin_card(k, p):
    return f"""<article class="pcard" data-cat="{p['cat']}">
  <a href="{p['page']}" class="pimg"><img src="{p['shot2'] or p['shot']}" alt="{p['full']}" loading="lazy" width="{p['w']}" height="{p['h']}"><span class="badge">{t(*p['badge'])}</span></a>
  <div class="body">
    <div class="ptitle"><h3>{p['full']}</h3><span class="price">{price(k)}</span></div>
    {t(*p['short'], "p")}
    <div class="pbtns">{card_btns(k, p)}</div>
  </div>
</article>"""


def card_btns(k, p):
    if p.get("free"):
        return (free_dl(k, ic("download", "ic sm") + t("Scarica gratis", "Free download"), "btn teal sm")
                + f'<a class="btn ghost sm" href="{p["page"]}">Info</a>')
    return (ext(SHOP_LINK[k], ic("cart", "ic sm") + t("Acquista", "Buy"), "btn teal sm", "shop.html#" + k)
            + ext(DEMO_LINK[k], ic("download", "ic sm") + "Demo", "btn ghost sm", "download.html#" + k)
            + f'<a class="btn ghost sm" href="tutorial.html">{ic("play", "ic sm")}Video</a>')


ORDER = ["neon", "impact", "pf2", "verb", "crackle", "tuna"]
PAID = [k for k in ORDER if not PLUGINS[k].get("free")]
FREE = [k for k in ORDER if PLUGINS[k].get("free")]
ALL_CARDS = "".join(plugin_card(k, PLUGINS[k]) for k in ORDER)

SOON_CARD = f"""<article class="pcard soon-card"><div>{ic("infinity")}{t("Altri plugin<br>in arrivo", "More plugins<br>coming soon")}</div></article>"""

def fcard(k, ico, name, a, b):
    return (f'<a class="fcard" href="{SOCIAL[k]}" target="_blank" rel="noopener">{ic(ico)}<b>{name}</b><span class="handle">{HANDLE[k]}</span>'
            f'<div class="thumbs"><img src="{a}" alt="" loading="lazy"><img src="{b}" alt="" loading="lazy"></div></a>')


HOME = f"""<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-left">
      <div class="kicker">ERIN SOUNDLAB</div>
      <h1>{t("Plugin audio<br>per musicisti<br>creativi", "Audio plugins<br>for creative<br>musicians")}</h1>
      {t("ERIN Soundlab è il laboratorio dove nascono i plugin ERIN Audio: circuiti modellati componente per componente, stanze calcolate con l'acustica fisica e ora anche un synth, per chitarristi, bassisti, producer e sound designer.",
         "ERIN Soundlab is the lab where ERIN Audio plugins are born: circuits modelled component by component, rooms computed with physical acoustics and now a synth too, for guitarists, bassists, producers and sound designers.", "p", "hero-p")}
      {CATS}
    </div>
    <div class="hero-right">
      <h2 class="rule">{t("Plugin in evidenza", "Featured plugin")}</h2>
      <div class="carousel" data-carousel>
        {"".join(slide(k, PLUGINS[k], i == 0) for i, k in enumerate(ORDER))}
        <div class="car-nav"><button type="button" data-prev aria-label="Precedente">‹</button><span class="dots">{"".join('<i class="on"></i>' if i == 0 else '<i></i>' for i in range(len(ORDER)))}</span><button type="button" data-next aria-label="Successivo">›</button></div>
      </div>
    </div>
  </div>
</section>
<section class="band">
  <div class="wrap">{TILES}</div>
</section>
<section class="feats-row">
  <div class="wrap">
    <div class="features">
      <div>{ic("monitor")}<b>VST3 · AU · Standalone</b>{t("macOS · Windows per i freeware", "macOS · Windows for the freeware")}</div>
      <div>{ic("layers")}<b>{t("Qualità da studio", "Studio quality")}</b>{t("modelli verificati", "verified models")}</div>
      <div>{ic("sliders")}<b>{t("Controllo creativo", "Creative control")}</b>{t("e workflow semplice", "and simple workflow")}</div>
      <div>{ic("infinity")}<b>{t("Freeware e demo", "Freeware &amp; demos")}</b>{t("prova prima di comprare", "try before you buy")}</div>
      <div>{ic("bolt")}<b>{t("Per musicisti", "For musicians")}</b>{t("producer e sound designer", "producers and sound designers")}</div>
    </div>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="head-row"><h2 class="hline">{t("I nostri plugin", "Our plugins")}</h2><a href="plugin.html">{t("Vedi tutti", "See all")} {ic("arrow", "ic sm")}</a></div>
    <div class="pgrid two">{ALL_CARDS}</div>
  </div>
</section>
<section class="follow">
  <div class="wrap">
    <div class="head-row"><h2 class="hline">Follow the lab</h2><span class="muted-caps">{t("Entra nella community ERIN Soundlab", "Enter the ERIN Soundlab community")}</span></div>
    <div class="fgrid">
      {fcard("tiktok", "note", "TikTok", "img/pf2-d-valvola.jpg", "img/pf2-d-mode.jpg")}
      {fcard("youtube", "play", "YouTube", "img/pf2-d-curva.jpg", "img/verb-d-scope.jpg")}
      {fcard("instagram", "insta", "Instagram", "img/verb-d-valvola.jpg", "img/pf2-d-bandwidth.jpg")}
    </div>
  </div>
</section>"""


# ------------------------------------------------------------------ pagina prodotto
def buy_box(k, p):
    if p.get("free"):
        note = t("Gratis per sempre, nessuna registrazione. <a href=\"licenze.html#freeware\">Licenza</a>", "Free forever, no sign-up. <a href=\"licenze.html#freeware\">Licence</a>", "p", "small")
        return free_dl(k, ic("download", "ic sm") + t("Scarica gratis", "Free download"), "btn teal wide") + note
    return (ext(SHOP_LINK[k], ic("cart", "ic sm") + t("Acquista ora", "Buy now"), "btn teal wide", "shop.html#" + k)
            + f'<div class="or">{t("oppure", "or")}</div>'
            + ext(DEMO_LINK[k], ic("download", "ic sm") + t("Scarica la demo gratuita", "Download the free demo"), "btn ghost wide", "download.html#" + k)
            + t("Demo completa, con un breve silenzio periodico.", "Full demo, with a short periodic silence.", "p", "small"))


def product_page(k):
    p = PLUGINS[k]
    icons = "".join(f"<div>{ic(n)}{t(i, e)}</div>" for n, i, e in p["icons"])
    feats = "".join(f"<li>{ic('check')}{t(i, e)}</li>" for i, e in p["feats"])
    details = "".join(f'<figure><img src="{src}" alt="{p['full']}: {tx(i, e)}" loading="lazy" width="480" height="360"><figcaption>{t(i, e)}</figcaption></figure>' for src, i, e in p["details"])
    presets = "".join(f"<span>{t(i, e)}</span>" for i, e in p["presets"])
    switch = ""
    if p["shot2"]:
        switch = f"""<div class="switch" role="group" aria-label="Mode">
        <button type="button" data-shot="{p['shot2']}" data-target="shot-{k}" aria-pressed="false">CLEAN</button>
        <button type="button" data-shot="{p['shot']}" data-target="shot-{k}" aria-pressed="true">DIRTY</button></div>"""
    s_it, s_en, st_it, st_en = p["story"]
    return f"""<section class="prod-hero">
  <div class="wrap">
    <div class="crumb"><a href="plugin.html">{t("Plugin", "Plugins")}</a> › {t(*p['cat_l'])} › {p['full']}</div>
    <div class="ph-grid">
      <div>
        <span class="badge">{t(*p['badge'])}</span>
        <h1 class="pname huge">{p['name']}<small>{p['sub']}</small></h1>
        <div class="brush"></div>
        {t(*p['lead'], "p", "lead")}
        <div class="btns">
          {"" if p.get("free") else '<a class="btn cream" href="#audio">' + ic("play", "ic sm") + t("Ascolta il demo", "Listen to the demo") + '</a>'}
          {side_btn(k, "btn ghost")}
        </div>
      </div>
      <div>{switch}<img id="shot-{k}" class="shot" src="{p['shot']}" alt="{p['full']}" width="{p['w']}" height="{p['h']}"></div>
    </div>
    <div class="features six">{icons}</div>
  </div>
</section>
<section>
  <div class="wrap pd-grid">
    <div class="pd-main">
      <div class="pd-cols">
        <div>
          <h2>{t(s_it, s_en)}</h2>
          {t(st_it, st_en, "p", "muted")}
          <h3 class="mini" id="audio">{t("Audio demo", "Audio demo")}</h3>
          <div class="player">{ic("play")}<span>{t("Gli esempi audio arrivano presto", "Audio examples coming soon") if p.get("free") else t("Gli esempi audio arrivano con il lancio", "Audio examples arrive with the launch")}</span><svg class="mini-wave" viewBox="0 0 200 30" aria-hidden="true"><path d="M0 15h20l3-5 3 10 3-12 3 14 3-16 3 18 3-14 3 10 3-6 3 4h30l3-8 3 12 3-14 3 16 3-10 3 6h70"/></svg></div>
        </div>
        <div>
          <h2 class="amber">{t("Caratteristiche principali", "Key features")}</h2>
          <ul class="checks big">{feats}</ul>
        </div>
      </div>
      <h2 class="mt">{t("In evidenza", "Highlights")}</h2>
      <div class="details">{details}</div>
      <h3 class="mini">{t(*p.get("presets_title", ("Preset", "Presets")))}</h3>
      <div class="presets">{presets}</div>
    </div>
    <aside>
      <div class="buybox" id="buy">
        <h3>{p['full']}</h3>
        <div class="bigprice">{price(k)}</div>
        {buy_box(k, p)}
      </div>
      <div class="reqbox">
        <h3>{ic("monitor", "ic sm")}{t("Requisiti di sistema", "System requirements")}</h3>
        {t(*p["req"], "p") if p.get("req") else '<p>macOS (Apple Silicon / Intel)<br>' + t("Formati", "Formats") + ': VST3, AU, Standalone<br>' + t("Windows: in arrivo", "Windows: coming soon") + '</p>'}
      </div>
    </aside>
  </div>
</section>"""


# ------------------------------------------------------------------ catalogo
PLUGIN = page_head("Plugin", "Plugins", "Strumenti audio per producer, chitarristi e sound designer.",
                   "Audio tools for producers, guitarists and sound designers.") + f"""
<section class="tight">
  <div class="wrap">
    <div class="filters" role="group" aria-label="Filtro">
      <button type="button" data-filter="all" aria-pressed="true">{t("Tutti", "All")}</button>
      <button type="button" data-filter="synth" aria-pressed="false">Synth</button>
      <button type="button" data-filter="distortion" aria-pressed="false">{t("Distorsione", "Distortion")}</button>
      <button type="button" data-filter="dynamics" aria-pressed="false">{t("Dinamica", "Dynamics")}</button>
      <button type="button" data-filter="lofi" aria-pressed="false">Lo-fi</button>
      <button type="button" data-filter="reverb" aria-pressed="false">{t("Riverbero", "Reverb")}</button>
      <button type="button" data-filter="utility" aria-pressed="false">Utility</button>
    </div>
    <div class="pgrid two">{ALL_CARDS}</div>
    {t("Nessun plugin in questa categoria, per ora: è in preparazione.", "No plugins in this category yet: it's in the works.", "p", "empty-msg muted")}
  </div>
</section>"""

# ------------------------------------------------------------------ freeware / demo
FREEWARE = page_head("Freeware", "Freeware", "Strumenti di qualità, gratis, per il tuo studio: per macOS e Windows.",
                     "Quality tools, free, for your studio: for macOS and Windows.") + f"""
<section class="tight">
  <div class="wrap">
    <div class="pgrid two">{"".join(plugin_card(k, PLUGINS[k]) for k in FREE)}</div>
  </div>
</section>"""

DEMO = page_head("Demo", "Demos", "Prova i plugin completi prima di comprarli: tutte le funzioni, con un breve silenzio periodico.",
                 "Try the full plugins before you buy: every feature, with a short periodic silence.") + f"""
<section class="tight">
  <div class="wrap narrow">
    {"".join(f'<div class="row-item"><img src="{p["shot"]}" alt="" loading="lazy" width="{p["w"]}" height="{p["h"]}"><div><h3>{p["full"]}</h3>{t(*p["short"], "p")}</div>' + (f'<a class="btn teal sm" href="{DEMO_LINK[k]}">{ic("download", "ic sm")}Demo</a>' if DEMO_LINK[k] else f'<span class="soon-pill">{t("In arrivo", "Coming soon")}</span>') + '</div>' for k, p in PLUGINS.items() if not p.get("free"))}
  </div>
</section>"""

# ------------------------------------------------------------------ licenze
VST3_MIT = """MIT License

Copyright (c) 2025, Steinberg Media Technologies GmbH

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the \"Software\"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE."""

FREE_EULA = [
    ("1. Concessione", "1. Grant",
     "ERIN Audio ti concede gratuitamente il diritto non esclusivo di installare e usare i freeware ERIN Audio (oggi ERIN TUNA ed ERIN Vinyl Crackle) su tutti i tuoi computer, per uso personale e professionale.",
     "ERIN Audio grants you, free of charge, the non-exclusive right to install and use ERIN Audio freeware (currently ERIN TUNA and ERIN Vinyl Crackle) on all your computers, for personal and professional use."),
    ("2. La tua musica è tua", "2. Your music is yours",
     "Puoi usare i plugin in brani, produzioni, concerti, video e lavori commerciali senza pagare nulla e senza citarci (anche se ci fa piacere).",
     "You can use the plugins in songs, productions, live shows, videos and commercial work without paying anything and without crediting us (although we'd love it)."),
    ("3. Cosa non puoi fare", "3. What you can't do",
     "Non puoi vendere, noleggiare o ridistribuire i plugin o i loro installer, ad esempio su altri siti o in raccolte, né modificarli, decompilarli o rimuovere le note di copyright. Per condividerli, condividi il link a questo sito.",
     "You may not sell, rent or redistribute the plugins or their installers, for example on other websites or in bundles, nor modify, decompile them or remove copyright notices. To share them, share the link to this site."),
    ("4. Proprietà", "4. Ownership",
     "I plugin, il loro codice, i suoni generati dai modelli e la grafica restano di proprietà di ERIN Audio. Questa licenza non trasferisce alcun diritto oltre a quelli descritti qui.",
     "The plugins, their code, the sounds generated by their models and the artwork remain the property of ERIN Audio. This licence transfers no rights beyond those described here."),
    ("5. Nessuna garanzia", "5. No warranty",
     "I freeware sono forniti \"così come sono\", senza garanzie di alcun tipo. Nei limiti consentiti dalla legge, ERIN Audio non risponde di danni derivanti dal loro uso, compresa la perdita di dati o di lavori. Restano salvi i diritti che la legge riconosce ai consumatori.",
     "The freeware is provided \"as is\", without warranty of any kind. To the extent permitted by law, ERIN Audio is not liable for damages arising from its use, including loss of data or work. Your statutory consumer rights are not affected."),
    ("6. Legge applicabile", "6. Governing law",
     "Questa licenza è regolata dalla legge italiana. Usando i plugin accetti queste condizioni; se non le accetti, disinstallali.",
     "This licence is governed by Italian law. By using the plugins you accept these terms; if you don't, uninstall them."),
]

LICENZE = page_head("Licenze", "Licences", "Le condizioni d'uso dei plugin e i componenti di terzi che usano.",
                    "The terms of use of the plugins and the third-party components they use.") + f"""
<section class="tight">
  <div class="wrap narrow prose">
    <h2 id="freeware">{t("Licenza dei freeware", "Freeware licence")}</h2>
    {"".join(f"<h3>{t(hi, he)}</h3>" + t(pi, pe, "p") for hi, he, pi, pe in FREE_EULA)}
    <h2 id="plugin">{t("Plugin a pagamento", "Paid plugins")}</h2>
    {t("La licenza dei plugin a pagamento (ERIN Neon, ERIN Impact, PF2 ed ERIN Verb) è personale e vale per i tuoi computer; le condizioni complete arrivano con l'apertura del negozio e saranno pubblicate qui.",
       "The licence for the paid plugins (ERIN Neon, ERIN Impact, PF2 and ERIN Verb) is personal and covers your computers; the full terms come with the shop launch and will be published here.", "p")}
    <h2 id="terzi">{t("Componenti di terzi", "Third-party components")}</h2>
    {t("I plugin ERIN Audio sono costruiti con il framework JUCE, usato secondo la licenza JUCE 8 (livello Starter), e includono il kit di sviluppo VST 3, distribuito con la licenza MIT riportata qui sotto. VST è un marchio registrato di Steinberg Media Technologies GmbH.",
       "ERIN Audio plugins are built with the JUCE framework, used under the JUCE 8 licence (Starter tier), and include the VST 3 SDK, distributed under the MIT licence reproduced below. VST is a registered trademark of Steinberg Media Technologies GmbH.", "p")}
    <pre class="licence-text">{VST3_MIT}</pre>
    <p class="muted small-left">{t("Ultimo aggiornamento: 2 dicembre 2026", "Last updated: 2 December 2026")}</p>
  </div>
</section>"""

# ------------------------------------------------------------------ download
def dl_btn(k, os_key):
    p, url = PLUGINS[k], DL[k][os_key]
    name = "macOS" if os_key == "mac" else "Windows"
    icon = ic("apple" if os_key == "mac" else "monitor", "ic sm")
    label = name if p.get("free") else t(f"Demo per {name}", f"Demo for {name}")
    if url:
        return f'<a class="btn teal sm" href="{url}">{icon}{label}</a>'
    return f'<span class="btn ghost sm off">{icon}{label} · {t("in arrivo", "coming soon")}</span>'


def dl_item(k):
    p = PLUGINS[k]
    ver = DL[k]["ver"]
    kind = t("Gratis · versione completa", "Free · full version") if p.get("free") else t("Demo completa, con un breve silenzio periodico", "Full demo, with a short periodic silence")
    req = t(*p["req"]) if p.get("req") else t("macOS: VST3, AU, Standalone · Windows: in arrivo", "macOS: VST3, AU, Standalone · Windows: coming soon")
    return f"""<article class="dl-item" id="{k}">
  <a href="{p['page']}"><img src="{p['shot']}" alt="{p['full']}" loading="lazy" width="{p['w']}" height="{p['h']}"></a>
  <div>
    <h3>{p['full']}{f' <small>v{ver}</small>' if ver else ''}</h3>
    <p class="dl-kind">{kind}</p>
    <div class="dl-btns">{dl_btn(k, "mac")}{dl_btn(k, "win")}</div>
    <p class="dl-req">{req}</p>
  </div>
</article>"""


DOWNLOAD = page_head("Download", "Download", "Tutti i download in un posto: le demo dei plugin e i freeware completi, per macOS e Windows.",
                     "Every download in one place: plugin demos and the full freeware, for macOS and Windows.") + f"""
<section class="tight">
  <div class="wrap narrow">
    <nav class="dl-jump">{"".join(f'<a href="#{k}">{PLUGINS[k]["full"]}</a>' for k in ORDER)}</nav>
    {"".join(dl_item(k) for k in ORDER)}
    {t("Dopo il download apri l'installer e segui i passaggi, poi riapri la DAW e cerca il produttore \"ERIN Audio\". Problemi? Guarda il <a href=\"support.html\">Supporto</a>.",
       "After downloading, open the installer and follow the steps, then reopen your DAW and look for the manufacturer \"ERIN Audio\". Trouble? See <a href=\"support.html\">Support</a>.", "p", "muted")}
  </div>
</section>"""

DEMO_REDIRECT = '<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=download.html"><link rel="canonical" href="download.html"><title>Download</title><a href="download.html">Download</a>'

# ------------------------------------------------------------------ tutorial
TUTS = [
    ("img/pf2-d-curva.jpg", "PF2: dal pulito al distrutto", "PF2: from subtle to destroyed"),
    ("img/pf2-d-mode.jpg", "Il fuzz nel mix: consigli pratici", "Fuzz in the mix: practical tips"),
    ("img/verb-d-scope.jpg", "ERIN Verb: scegliere la stanza", "ERIN Verb: choosing the room"),
]
TUTORIAL = page_head("Tutorial", "Tutorials", "Consigli, approfondimenti ed esempi reali con i plugin ERIN Soundlab. I primi video arrivano con il lancio.",
                     "Tips, deep dives and real-world examples with ERIN Soundlab plugins. The first videos arrive with the launch.") + f"""
<section class="tight">
  <div class="wrap">
    <div class="tut-main"><img src="img/pf2-dirty.jpg" alt="" width="1437" height="1096"><div class="tut-over"><h2>{t("PF2: guida completa<br>e sound design", "PF2 walkthrough<br>&amp; sound design")}</h2>{ic("play", "ic playbig")}<span class="soon-pill">{t("In arrivo", "Coming soon")}</span></div></div>
    <div class="tut-grid">{"".join(f'<figure><div class="vid"><img src="{src}" alt="" loading="lazy" width="480" height="360">{ic("play", "ic playmid")}</div><figcaption>{t(i, e)}</figcaption></figure>' for src, i, e in TUTS)}</div>
  </div>
</section>"""

# ------------------------------------------------------------------ shop
def shop_item(k, p):
    return f"""<article class="pcard" id="{k}">
  <a class="pimg" href="{p['page']}"><img src="{p['shot']}" alt="{p['full']}" loading="lazy" width="{p['w']}" height="{p['h']}"></a>
  <div class="body">
    <div class="ptitle"><h3>{p['full']}</h3><span class="price">{price(k)}</span></div>
    {t(*p['short'], "p")}
    <div class="pbtns">{ext(SHOP_LINK[k], ic("cart", "ic sm") + t("Acquista ora", "Buy now"), "btn teal sm", "mailto:" + EMAIL + "?subject=Avvisami%20al%20lancio%20-%20" + p['full'].replace(' ', '%20'))}<a class="btn ghost sm" href="{p['page']}">Info</a></div>
  </div>
</article>"""


SHOP = page_head("Shop", "Shop", "Paghi con carta o PayPal e ricevi subito via email il link per scaricare e la tua chiave di licenza. Finché il negozio non apre, il pulsante Acquista ti avvisa al lancio.",
                 "Pay by card or PayPal and get the download link and your licence key by email straight away. Until the shop opens, the Buy button notifies you at launch.") + f"""
<section class="tight">
  <div class="wrap">
    <div class="pgrid two">{"".join(shop_item(k, PLUGINS[k]) for k in PAID)}</div>
    <div class="shop-notes">
      <div>{ic("download")}<b>{t("Download immediato", "Instant download")}</b></div>
      <div>{ic("undo")}<b>{t("Aggiornamenti gratuiti", "Free updates")}</b></div>
      <div>{ic("check")}<b>{t("Pagamento sicuro", "Secure payment")}</b></div>
    </div>
  </div>
</section>"""

# ------------------------------------------------------------------ about / support
ABOUT = f"""<section class="about-hero">
  <div class="wrap about-grid">
    <div class="about-img"><img src="img/valvola.jpg" alt="" width="720" height="840"></div>
    <div>
      <h1>{t("Chi è ERIN Soundlab", "About ERIN Soundlab")}</h1>
      <div class="brush"></div>
      {t("ERIN Soundlab è un marchio indipendente di plugin audio, creato da musicisti per musicisti. È il mio laboratorio di sviluppo, nato dalla passione per il suono, la sperimentazione e la produzione musicale.",
         "ERIN Soundlab is an independent audio plugin brand, made by musicians for musicians. It's my development lab, born from a passion for sound, experimentation and music production.", "p", "lead")}
      {t("L'obiettivo è costruire strumenti creativi e con carattere, attenti al suono, facili da usare e con un'estetica ispirata all'hardware analogico. Ogni plugin parte dagli schemi elettrici e dalle formule dell'acustica, e passa migliaia di test automatici prima di uscire.",
         "The goal is to build creative tools with character, focused on sound, easy to use and with an aesthetic inspired by analog hardware. Every plugin starts from schematics and the equations of acoustics, and passes thousands of automated tests before release.", "p", "lead")}
      <div class="btns"><a class="btn cream" href="mailto:{EMAIL}">{ic("mail", "ic sm")}{EMAIL}</a></div>
      {social_links()}
    </div>
  </div>
</section>"""

FAQ = [
    ("Quali sistemi sono supportati?", "Which systems are supported?",
     "macOS (Apple Silicon e Intel) in formato VST3, AU e Standalone. I freeware ERIN TUNA ed ERIN Vinyl Crackle sono anche per Windows 10/11 (VST3 e Standalone); per gli altri plugin la versione Windows è in preparazione.",
     "macOS (Apple Silicon and Intel) as VST3, AU and Standalone. The free ERIN TUNA and ERIN Vinyl Crackle also run on Windows 10/11 (VST3 and Standalone); the Windows version of the other plugins is on the way."),
    ("Come installo un plugin?", "How do I install a plugin?",
     "Apri l'installer e segui i passaggi: i plugin vanno nelle cartelle standard. Poi riapri la DAW e cerca il produttore \"ERIN Audio\".",
     "Open the installer and follow the steps: the plugins go into the standard folders. Then reopen your DAW and look for the manufacturer \"ERIN Audio\"."),
    ("La DAW non vede il plugin", "My DAW doesn't see the plugin",
     "Fai una nuova scansione dei plugin dalla DAW. Su Mac, in Logic, se l'AU non compare riavvia il Mac. Su Windows controlla che la DAW cerchi i VST3 nella cartella C:\\Program Files\\Common Files\\VST3. Se non basta scrivici con il nome della DAW e la versione del sistema operativo.",
     "Rescan the plugins from your DAW. On Mac, in Logic, if the AU doesn't show up, restart the Mac. On Windows, make sure your DAW scans the C:\\Program Files\\Common Files\\VST3 folder. If that doesn't help, write to us with your DAW and operating system version."),
    ("Posso cambiare la lingua?", "Can I change the language?",
     "Sì: l'interfaccia è in italiano o in inglese e la scelta resta salvata per tutte le sessioni.",
     "Yes: the interface is in Italian or English and your choice is saved for every session."),
]
SUPPORT = page_head("Supporto", "Support", "Domande frequenti, licenza e aggiornamenti. Se non trovi la risposta scrivici: rispondiamo di solito entro due giorni lavorativi.",
                    "FAQ, licence and updates. If you can't find the answer, write to us: we usually reply within two working days.") + f"""
<section class="tight">
  <div class="wrap narrow">
    <h2 id="faq">FAQ</h2>
    {"".join(f'<details class="faq"><summary>{t(qi, qe)}</summary>{t(ai, ae, "p")}</details>' for qi, qe, ai, ae in FAQ)}
    <h2 id="licenza" class="mt">{t("Licenza", "Licence")}</h2>
    {t("I freeware sono gratis per sempre: le condizioni sono nella pagina <a href=\"licenze.html\">Licenze</a>.", "The freeware is free forever: the terms are on the <a href=\"licenze.html\">Licences</a> page.", "p")}
    {t("Una licenza è personale e vale per i tuoi computer. Se perdi la chiave, scrivici dall'email usata per l'acquisto e te la rimandiamo.",
       "A licence is personal and covers your own computers. If you lose your key, write to us from the email you bought with and we'll resend it.", "p", "muted")}
    <h2 id="aggiornamenti" class="mt">{t("Aggiornamenti", "Updates")}</h2>
    {t("Gli aggiornamenti della stessa versione principale sono gratuiti: li annunciamo nella newsletter e li trovi nell'area download del negozio.",
       "Updates within the same major version are free: we announce them in the newsletter and you'll find them in the shop's download area.", "p", "muted")}
    <div class="btns"><a class="btn cream" href="mailto:{EMAIL}?subject=Supporto%20ERIN">{ic("mail", "ic sm")}{t("Richiedi assistenza", "Ask for help")}</a></div>
  </div>
</section>"""

PRIVACY = page_head("Privacy", "Privacy", "Come trattiamo i tuoi dati, in breve e in chiaro.", "How we handle your data, short and clear.") + f"""
<section class="tight">
  <div class="wrap narrow prose">
    <h2>{t("Chi è il titolare", "Who is responsible")}</h2>
    {t(f"Il titolare del trattamento è ERIN Audio / ERIN Soundlab. Per qualsiasi richiesta sui tuoi dati scrivi a <a href=\"mailto:{EMAIL}\">{EMAIL}</a>.",
       f"The data controller is ERIN Audio / ERIN Soundlab. For any request about your data write to <a href=\"mailto:{EMAIL}\">{EMAIL}</a>.", "p")}
    <h2>{t("Cosa raccogliamo", "What we collect")}</h2>
    {t("Questo sito non usa cookie di profilazione né strumenti di statistica. Ricorda solo la lingua che scegli, salvata nel tuo browser. I caratteri sono ospitati su questo sito: nessun servizio esterno riceve i tuoi dati.",
       "This site uses no tracking cookies or analytics. It only remembers the language you pick, stored in your browser. Fonts are hosted on this site: no external service receives your data.", "p")}
    {t("Se ci scrivi o ti iscrivi alla newsletter, usiamo la tua email solo per risponderti e mandarti le novità di ERIN Soundlab. Puoi chiedere in ogni momento di essere cancellato.",
       "If you write to us or subscribe to the newsletter, we use your email only to reply and to send you ERIN Soundlab news. You can ask to be removed at any time.", "p")}
    <h2>{t("Acquisti", "Purchases")}</h2>
    {t("I pagamenti e le licenze sono gestiti dal negozio esterno indicato al momento dell'acquisto, che tratta i dati di pagamento secondo la propria informativa. Noi riceviamo solo nome, email e prodotto acquistato.",
       "Payments and licences are handled by the external shop shown at checkout, which processes payment data under its own policy. We only receive your name, email and the product you bought.", "p")}
    <h2>{t("I tuoi diritti", "Your rights")}</h2>
    {t("Puoi chiedere di vedere, correggere o cancellare i tuoi dati, e puoi rivolgerti al Garante per la protezione dei dati personali.",
       "You can ask to see, correct or delete your data, and you can complain to the Italian data protection authority (Garante).", "p")}
    <p class="muted small-left">{t("Ultimo aggiornamento: 28 novembre 2026", "Last updated: 28 November 2026")}</p>
  </div>
</section>"""

PAGES = [
    ("index.html", "Plugin audio per musicisti creativi", "Audio plugins for creative musicians", HOME, "ERIN Soundlab: plugin audio per musicisti creativi. ERIN Neon, ERIN Impact, PF2 Parametric Fuzz, ERIN Verb e i freeware ERIN TUNA ed ERIN Vinyl Crackle."),
    ("plugin.html", "Plugin", "Plugins", PLUGIN, "I plugin ERIN Audio: ERIN Neon, ERIN Impact, PF2 Parametric Fuzz, ERIN Verb, ERIN Vinyl Crackle ed ERIN TUNA."),
    ("neon.html", "ERIN Neon", "ERIN Neon", product_page("neon"), "ERIN Neon: synth analogico polifonico anni '80 con arpeggiatore, sequencer e sezione ROCK."),
    ("impact.html", "ERIN Impact", "ERIN Impact", product_page("impact"), "ERIN Impact: clipper stereo a soglia adattiva per transiente con soffitto True Peak."),
    ("pf2.html", "PF2 Parametric Fuzz", "PF2 Parametric Fuzz", product_page("pf2"), "PF2 Parametric Fuzz: fuzz parametrico a valvola con modi Clean e Dirty."),
    ("verb.html", "ERIN Verb", "ERIN Verb", product_page("verb"), "ERIN Verb: riverbero a convoluzione e ibrido con 16 stanze progettate."),
    ("crackle.html", "ERIN Vinyl Crackle", "ERIN Vinyl Crackle", product_page("crackle"), "ERIN Vinyl Crackle: rumore di vinile, gommalacca, nastro e radio AM, gratis per macOS e Windows."),
    ("tuna.html", "ERIN TUNA", "ERIN TUNA", product_page("tuna"), "ERIN TUNA: accordatore cromatico di precisione per chitarra, basso e ukulele, gratis per macOS e Windows."),
    ("freeware.html", "Freeware", "Freeware", FREEWARE, "Plugin gratuiti di ERIN Soundlab: ERIN TUNA ed ERIN Vinyl Crackle."),
    ("download.html", "Download", "Download", DOWNLOAD, "Download delle demo e dei freeware ERIN Audio per macOS e Windows."),
    ("tutorial.html", "Tutorial", "Tutorials", TUTORIAL, "Video e guide per i plugin ERIN Audio."),
    ("shop.html", "Shop", "Shop", SHOP, "Acquista le licenze dei plugin ERIN Audio."),
    ("about.html", "Chi siamo", "About", ABOUT, "ERIN Soundlab, il laboratorio dietro ai plugin ERIN Audio."),
    ("licenze.html", "Licenze", "Licences", LICENZE, "Licenza dei freeware ERIN Audio e componenti di terzi."),
    ("privacy.html", "Privacy", "Privacy", PRIVACY, "Informativa privacy del sito ERIN Soundlab."),
    ("support.html", "Supporto", "Support", SUPPORT, "FAQ, licenza e aggiornamenti dei plugin ERIN Audio."),
]

# ------------------------------------------------------------------ SEO: titoli, descrizioni, dati strutturati
SEO = {  # pagina: (titolo it, titolo en, descrizione it, descrizione en) — de/ja da i18n.py
    "index.html": ("Plugin audio per musicisti creativi", "Audio plugins for creative musicians",
        "ERIN Soundlab crea plugin audio VST3, AU e Standalone per chitarristi e producer: il synth ERIN Neon, il clipper ERIN Impact, PF2 Parametric Fuzz, ERIN Verb e i freeware ERIN TUNA e Vinyl Crackle.",
        "ERIN Soundlab makes VST3, AU and Standalone audio plugins for guitarists and producers: the ERIN Neon synth, the ERIN Impact clipper, PF2 Parametric Fuzz, ERIN Verb and the free ERIN TUNA and Vinyl Crackle."),
    "plugin.html": ("Plugin audio VST3 e AU", "VST3 and AU audio plugins",
        "Tutti i plugin ERIN Audio: synth anni '80, clipper adattivo, fuzz parametrico a valvola, riverbero a convoluzione, rumore vinile lo-fi e accordatore. VST3, AU e Standalone.",
        "All ERIN Audio plugins: '80s synth, adaptive clipper, valve parametric fuzz, convolution reverb, lo-fi vinyl noise and a tuner. VST3, AU and Standalone."),
    "neon.html": ("ERIN Neon: synth analogico polifonico anni '80 (VST3, AU)", "ERIN Neon: '80s analog polyphonic synth (VST3, AU)",
        "ERIN Neon è un synth polifonico dal suono anni '80 per pad, arpeggi e sequenze synthwave, con arpeggiatore, sequencer, sezione ROCK e 52 preset. VST3, AU, Standalone.",
        "ERIN Neon is a polyphonic synth with an '80s sound for synthwave pads, arpeggios and sequences, with arpeggiator, sequencer, ROCK section and 52 presets. VST3, AU, Standalone."),
    "impact.html": ("ERIN Impact: clipper adattivo per transienti (VST3, AU)", "ERIN Impact: adaptive transient clipper (VST3, AU)",
        "ERIN Impact è un clipper stereo a soglia adattiva per transiente: modi Hard, Soft, Clean e Tube, oversampling fino a 16× e soffitto True Peak. VST3, AU, Standalone.",
        "ERIN Impact is a stereo clipper with a per-transient adaptive threshold: Hard, Soft, Clean and Tube modes, up to 16× oversampling and a True Peak ceiling. VST3, AU, Standalone."),
    "pf2.html": ("PF2 Parametric Fuzz: plugin fuzz a valvola (VST3, AU)", "PF2 Parametric Fuzz: valve fuzz plugin (VST3, AU)",
        "PF2 è un fuzz parametrico a valvola simulato componente per componente: modo Clean per scolpire il tono, Dirty per un fuzz ricco e reattivo. VST3, AU, Standalone.",
        "PF2 is a valve parametric fuzz simulated component by component: Clean mode to sculpt your tone, Dirty for a rich, touch-sensitive fuzz. VST3, AU, Standalone."),
    "verb.html": ("ERIN Verb: riverbero a convoluzione e ibrido (VST3, AU)", "ERIN Verb: convolution and hybrid reverb (VST3, AU)",
        "ERIN Verb è un riverbero a convoluzione e ibrido con 16 stanze, lastre e molla progettate con l'acustica fisica, Reverb Scope e ducking. VST3, AU, Standalone.",
        "ERIN Verb is a convolution and hybrid reverb with 16 rooms, plates and spring designed with physical acoustics, plus Reverb Scope and ducking. VST3, AU, Standalone."),
    "crackle.html": ("ERIN Vinyl Crackle: plugin gratuito di rumore vinile e lo-fi", "ERIN Vinyl Crackle: free vinyl noise and lo-fi plugin",
        "Plugin gratuito di rumore di superficie: vinile, gommalacca, nastro e radio AM con crackle, fruscio, wow & flutter e invecchiamento. Per macOS e Windows.",
        "Free surface noise plugin: vinyl, shellac, tape and AM radio with crackle, hiss, wow & flutter and ageing. For macOS and Windows, VST3, AU and Standalone."),
    "tuna.html": ("ERIN TUNA: accordatore gratuito per chitarra, basso e ukulele", "ERIN TUNA: free tuner plugin for guitar, bass and ukulele",
        "Accordatore cromatico gratuito in plugin: chitarra, basso e ukulele, accordature alternative, nota di riferimento e mute. VST3, AU, Standalone per Mac e Windows.",
        "Free chromatic tuner plugin: guitar, bass and ukulele, alternate tunings, reference tone and mute. VST3, AU and Standalone for Mac and Windows."),
    "freeware.html": ("Plugin gratuiti VST3 e AU", "Free VST3 and AU plugins",
        "Plugin gratuiti di ERIN Soundlab per macOS e Windows: l'accordatore ERIN TUNA e il generatore di rumore vinile ERIN Vinyl Crackle.",
        "Free plugins from ERIN Soundlab for macOS and Windows: the ERIN TUNA tuner and the ERIN Vinyl Crackle vinyl noise generator."),
    "download.html": ("Download di demo e freeware", "Download demos and freeware",
        "Scarica le demo dei plugin ERIN Audio e i freeware completi per macOS e Windows: ERIN Neon, ERIN Impact, PF2, ERIN Verb, ERIN Vinyl Crackle ed ERIN TUNA.",
        "Download ERIN Audio plugin demos and the full freeware for macOS and Windows: ERIN Neon, ERIN Impact, PF2, ERIN Verb, ERIN Vinyl Crackle and ERIN TUNA."),
}

def _app(k, os_list):
    p = PLUGINS[k]
    d = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": p["full"],
         "applicationCategory": "MultimediaApplication", "applicationSubCategory": "Audio plugin",
         "operatingSystem": os_list, "url": BASE + p["page"], "image": BASE + p["shot"],
         "description": SEO[p["page"]][3], "author": {"@type": "Organization", "name": "ERIN Audio"}}
    if p.get("free"):
        d["offers"] = {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}
    return d

def _ld(obj):
    import json
    return f'<script type="application/ld+json">{json.dumps(obj, ensure_ascii=False)}</script>'

LDJSON = {
    "index.html": _ld({"@context": "https://schema.org", "@type": "Organization", "name": "ERIN Soundlab", "alternateName": "ERIN Audio",
                       "url": BASE, "logo": BASE + "img/logo-erin-v2.png", "email": EMAIL, "sameAs": [v for v in SOCIAL.values() if v]}),
    "neon.html": _ld(_app("neon", "macOS")), "impact.html": _ld(_app("impact", "macOS")),
    "pf2.html": _ld(_app("pf2", "macOS")), "verb.html": _ld(_app("verb", "macOS")),
    "crackle.html": _ld(_app("crackle", "macOS, Windows")), "tuna.html": _ld(_app("tuna", "macOS, Windows")),
}


def page404():
    html = page("404.html", "Pagina non trovata", "Page not found", page_head("Pagina non trovata", "Page not found", "Questa pagina non esiste. Torna alla home o guarda i plugin.", "This page doesn't exist. Go back home or browse the plugins.") + f'<section class="tight"><div class="wrap"><div class="btns"><a class="btn cream" href="{BASE}">Home</a><a class="btn ghost" href="{BASE}plugin.html">Plugin</a></div></div></section>', "Pagina non trovata")
    # la 404 può essere servita a qualsiasi profondità: percorsi assoluti
    return re.sub(r'(src|href)="(?!https?:|mailto:|#|/)([^"]+)"', lambda m: f'{m.group(1)}="{BASE}{m.group(2)}"', html)


def fix_paths(html):
    """Le copie in en/ de/ ja/ prendono immagini, CSS e JS dalla radice."""
    html = re.sub(r'(src|href|data-shot)="(img/|fonts/|style\.css|site\.js)', r'\1="../\2', html)
    html = re.sub(r'srcset="([^"]+)"', lambda m: 'srcset="' + re.sub(r'(^|, )img/', r'\1../img/', m.group(1)) + '"', html)
    return html


def opt_images(html):
    """Immagini leggere: WebP al posto di JPG/PNG e una versione da 800 px per i telefoni."""
    html = html.replace('<img src="img/logo-erin-v2.png" alt="ERIN Soundlab" width="240" height="240">',
                        '<img src="img/logo-erin-v2-320.webp" alt="ERIN Soundlab" width="240" height="240" fetchpriority="high">')
    html = html.replace('<img src="img/logo-erin-v2.png" alt="" width="64" height="64">',
                        '<img src="img/logo-erin-v2-160.webp" alt="" width="64" height="64" loading="lazy">')
    def img(m):
        attr, path, ext = m.group(1), m.group(2), m.group(3)
        if not (OUT / f"{path}.webp").exists():
            return m.group(0)
        out = f'{attr}="{path}.webp"'
        if attr == "src" and (OUT / f"{path}-800.webp").exists():
            out += f' srcset="{path}-800.webp 800w, {path}.webp 1600w" sizes="(max-width: 760px) 100vw, 50vw"'
        return out
    return re.sub(r'(src|data-shot)="(img/[\w-]+)\.(jpg|png)"', img, html)


def write_lang_pages():
    lang = LANG_ONLY
    d = OUT / lang_dir(lang)
    d.mkdir(exist_ok=True)
    for name, ti, te, body, desc in PAGES:
        html = opt_images(page(name, ti, te, body, desc))
        if lang != "it":
            html = fix_paths(html)
        (d / name).write_text(html, encoding="utf-8")
    print("scritte", len(PAGES), "pagine in", lang_dir(lang) or "radice", f"({lang})")


if __name__ == "__main__":
    if LANG_ONLY:
        write_lang_pages()
        sys.exit(0)
    for l in LANGS:
        subprocess.run([sys.executable, __file__], env={**os.environ, "ERIN_LANG": l}, check=True)
    today = __import__("datetime").date.today().isoformat()
    urls = ""
    for n, *_ in PAGES:
        f = "" if n == "index.html" else n
        alt = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{BASE}{lang_dir(l)}{f}"/>' for l in LANGS)
        for l in LANGS:
            urls += f"  <url><loc>{BASE}{lang_dir(l)}{f}</loc><lastmod>{today}</lastmod>{alt}</url>\n"
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + urls + "</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
    os.environ["ERIN_LANG"] = "it"
    (OUT / "404.html").write_text(subprocess.run([sys.executable, "-c", "import build; print(build.page404(), end='')"], env={**os.environ, "ERIN_LANG": "it"}, capture_output=True, text=True, cwd=OUT, check=True).stdout, encoding="utf-8")
    (OUT / "demo.html").write_text(DEMO_REDIRECT, encoding="utf-8")
    print("scritti sitemap.xml (con hreflang), robots.txt, 404.html, demo.html")
