---
name: tema-studio
description: I temi di Claude Code con i colori dello studio (blu notte o rosso su nero). Usala per "metti il tema dello studio", "tema rosso", "cambia i colori di Claude", "togli l'aspetto Pleyades".
---

# Tema dello studio

## Scegliere il tema
1. In Claude Code (terminale): scrivi `/theme` e scegli «Pleyades Studio» o «Pleiad Fire Red», oppure una tinta
   «Pleiadi Viola / Verde / Oro / Ciano».
2. Vale per quel computer; per tornare indietro, `/theme` e un tema di base.

## Il look di prima
Intro, salvaschermo, terminale nero, prompt e colori di Windows non si mettono più (22/12: solo ciò che è funzionale).
Chi li ha ancora: `pleyades-cli aspetto --togli` rimette tutto com'era, parole della rotella comprese.

## Cambiare i colori
I temi sono in `themes/` di questo plugin (`name`, `base`, `overrides`: nome del colore → `#rrggbb`). I colori
blu vengono dal marchio dello studio: se cambia il marchio, cambiali qui insieme. Un colore nuovo per sé solo:
`/theme` → «New custom theme» (resta sul proprio computer).

## Insidie
- Tema non nell'elenco di `/theme` → plugin installato con Claude aperto → `/reload-plugins`.
- Colori invariati nell'app desktop di Claude → i temi valgono solo nel terminale → lì si usano i colori dell'app.
