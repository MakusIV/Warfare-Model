---
name: feedback-subagenti-opus-safeguards
description: Subagenti di questo progetto su Opus 5.5 (high esecutore/planner, medium manuale): Sonnet 5.5 e Fable 5.2 bloccati dai safeguards general_harms il 2026-12-03
metadata:
  type: feedback
---

Dal 2026-12-03 i subagenti di Warfare-Model (des-developer, des-planner, des-manual-writer) si lanciano con il modello
**Opus 5.5** (`model: opus`): effort high per esecutore e planner, medium per il manuale. Decisione dell'utente.

**Why:** il 2026-12-03 tre lanci sono stati fermati subito dai safeguards (`general_harms`, falso positivo: il progetto
e' un gestore di campagna per DCS, uso ludico): Sonnet 5.5 su des-developer e des-manual-writer, Fable 5.2 su
des-planner; gli stessi compiti su Opus 5.5 sono andati a buon fine. Request ID: req_011Chec5BCK4LXUdL9mfXw1w,
req_011Chf1GcVpCaL4QJFAgV5kM, req_011Chf4geeohht4zr4DCPNLu. Scopo del progetto scritto in `AGENTS.md` ("Il progetto").
`.claude/settings.json` resta su Sonnet per la sessione principale (scelta dell'utente); se anche questa viene bloccata,
`/model` -> Opus.

**How to apply:** passare `model: "opus"` a ogni Agent di questo progetto; rivalutare con l'utente se Sonnet/Fable
tornano utilizzabili (dopo una sua segnalazione via /feedback). Deroga alla tabella di
[[feedback-model-effort-delegation]] (che indica Sonnet high per des-developer e des-manual-writer).
