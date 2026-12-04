# Sito ERIN Soundlab / ERIN Audio

Sito statico in italiano, inglese, tedesco e giapponese che presenta i plugin ERIN Audio
(ERIN Neon, ERIN Impact, ERIN PF2 Parametric Fuzz, ERIN Verb e i freeware ERIN TUNA ed ERIN Vinyl Crackle). Pubblicato con GitHub Pages dal branch `main`.

- Pagine: home, plugin (con filtri), ERIN Neon, ERIN Impact, PF2, ERIN Verb, ERIN TUNA, ERIN Vinyl Crackle, freeware, demo, tutorial, shop, chi siamo, supporto.
- `i18n.py` contiene le traduzioni DE e JA (chiave = testo inglese).
- `build.py` genera tutte le pagine `.html` (testi IT/EN, menu, piè di pagina):
  modifica lì i testi e lancia `python3 build.py`.
- `style.css` e `site.js` sono condivisi; `img/` contiene le schermate dei plugin.
- Vendita licenze, demo e download: negozio esterno. Quando i link esistono, inseriscili in
  `SHOP_LINK`, `DEMO_LINK`, `PRICE` e `SOCIAL` in cima a `build.py` e rigenera.
