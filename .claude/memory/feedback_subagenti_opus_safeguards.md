---
name: feedback-subagenti-opus-safeguards
description: "Subagenti di questo progetto su Opus 5.5 (high esecutore/planner, medium manuale): Sonnet 5.5 e Fable 5.2 bloccati dai safeguards general_harms il 2026-12-03"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e3df6249-abd5-423d-aa26-c0e73655ede9
  modified: 2026-12-03T19:39:32.474Z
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

Aggiornamento 2026-12-03 (sera): bloccata anche la SESSIONE PRINCIPALE su Sonnet 5.5 (req_011ChfMPm6GMWxkNB9WgfFLb);
l'utente e' passato a Opus 5.5 con `/model opus` (salvato come predefinito, ma `.claude/settings.json` fissa ancora Sonnet).

**/feedback INVIATO dall'utente il 2026-12-03** (testo sotto, con i 4 request ID). Confermato dall'utente lo stesso
giorno: des-developer e des-planner su Opus high, des-manual-writer su Opus medium.

## Testo inviato con /feedback (2026-12-03)

```
Title: False positives from safeguards (general_harms) on Sonnet 5.5 and Fable 5.2 subagents – hobby flight-sim campaign project; Opus 5.5 unaffected

What happened:
On 2026-12-03, three Claude Code subagent runs were terminated at the start with
"API Error: <model>'s safeguards flagged this message ... Details: [general_harms]":
- Sonnet 5.5, agent "des-developer" (apply a code-cleanup plan to a Python test suite) – req_011Chec5BCK4LXUdL9mfXw1w
- Sonnet 5.5, agent "des-manual-writer" (update Markdown documentation) – req_011Chf1GcVpCaL4QJFAgV5kM
- Fable 5.2, agent "des-planner" (write a Markdown implementation plan) – req_011Chf4geeohht4zr4DCPNLu
The exact same tasks, re-run with Opus 5.5 (effort high / medium), completed normally.
Later the same day the main Claude Code session on Sonnet 5.5 was also blocked
("Claude Code can't respond to this message with Sonnet 5.5", [general_harms]) –
req_011ChfMPm6GMWxkNB9WgfFLb (msg_011ChfMPmCDYqNydqz7fFhsL); after /model opus the
session continued normally.
No status-page incident was reported at the time.

Project context:
The repository is a dynamic campaign manager for PC flight simulators, first of all
DCS World (Eagle Dynamics): hobby/gaming use. It is a deliberately simplified
discrete-event model with declared estimates and no calibration on real data, clearly
unsuitable for professional use. Aircraft, weapon and system names (e.g. AGM-84, Kh-59,
S-300PS, Maverick) are those of the game's modules. The tasks were ordinary software
work: editing Python unit tests and scenarios, writing plans and documentation.

Why it matters:
The block is model-dependent, not capability-dependent: Opus 5.5 works, while both
the newer Fable 5.2 and Sonnet 5.5 refuse the same content. This forces us to pin
all subagents and the main session to Opus: Sonnet (the project's default main model)
is unreliable for this codebase, both as subagent and as main session.

Repro:
In a Claude Code session on this repository, delegate to a subagent (Sonnet 5.5 or
Fable 5.2) the execution, documentation or planning of a change to the simulation
engine's air-defence interception rules (Markdown plan + Python tests).
```

**2026-12-04 (ProArt)**: l'utente ha deciso di NON portare `.claude/settings.json` a `opus` (resta `"model": "sonnet"`;
la sessione principale gira su Opus per scelta `/model` dell'utente). Sua posizione: se il blocco dei safeguards
persiste, va rivalutato l'intero sistema basato su Anthropic. Non riproporre il cambio di settings.json.

**2026-12-04 (ProArt): bloccato anche OPUS 5.5.** des-developer Opus high (esecuzione di
`Proposta_Scenari_S34_Copertura_Quota.md`, branch `ai/des-s34-copertura`) fermato dai safeguards `[general_harms]`,
request id `req_011ChgY3PoaaViEuFVprymLi`, a meta' lavoro: diff applicato (== Appendice A, verificato), suite `Ran 4993
OK (skipped=7)` (ESITO letto da me), confronto/rapporto/commit NON fatti. Prima nello stesso giorno des-planner e
des-manual-writer su Opus erano andati a buon fine. Regola: dopo un blocco, la sessione principale non fa il lavoro
dell'agente; si chiede all'utente (rilancio, oc-developer, /feedback).
