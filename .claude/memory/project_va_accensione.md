---
name: project-va-accensione
description: "RIPRESA 2026-12-04: S34 copertura quota WIP su ai/des-s34-copertura (safeguards); VA: accensione della regola VA (quota nel volume d'ingaggio): Proposta scritta (9f0e4f71), Q-VA-1 = A decisa il 2026-12-03, restano Q-VA-2..4; buchi di copertura S34 in Proposta separata"
metadata:
  node_type: memory
  type: project
  originSessionId: e3df6249-abd5-423d-aa26-c0e73655ede9
  modified: 2026-12-03T21:34:57.753Z
---

## RIPRESA (fine sessione ProArt 2026-12-04) — LEGGERE PER PRIMO
**Fatto oggi**: manuale VA (`a657e8b9`); Proposta `Proposta_Scenari_S34_Copertura_Quota.md` + sonde + decisioni
Q-S34C-1..6 (`0a0dea5d`); esecuzione su `ai/des-s34-copertura` INTERROTTA: des-developer Opus fermato dai safeguards
(`req_011ChgY3PoaaViEuFVprymLi`). Commit WIP `8b969e93` (sessione principale, su richiesta dell'utente): diff == Appendice
A (396 righe +/-), suite `Ran 4993 OK (skipped=7)` (ESITO letto da me). PUSHATI entrambi i branch.
**PROSSIMO (in ordine, proporre e attendere conferma)**:
1. Completare l'esecuzione S34 su `ai/des-s34-copertura`: confronto (`verifica.sh confronto`, atteso 1203 identiche +
   36 NEW in S34-FLOOR/NAVAL/CEIL, 0 CHANGED/MISSING), rapporto `Rapporti/Rapporto_S34_Copertura_Quota_<agente>.md`,
   commit. Mia raccomandazione: oc-developer con compito mirato (`oc run --agent oc-developer "<compito>"`, testo da
   preparare), oppure rilancio des-developer Opus (rischio blocco). Il principale NON fa il lavoro dell'agente bloccato.
2. Verifica CLAUDE.md (diff, codice nuovo, suite e confronto rieseguiti), merge in `analysis/dce-dcs-persistence`;
   fotografia nuova da 1239 SOLO l'utente; poi documenti (Stato, F4, Piano §5) e manuale (S34 nuove unita').
3. Ritocchi segnalati dal manual-writer: 09 `TestAirDefenceTargetRule` 12 -> 9, `Test_Engagement_Resolver` 376 -> 382;
   commento stantio `Engagement_Resolver.py:1928` ("Oggi c'e' solo la SFERA").
4. Pulizia dell'interruttore VA (Proposta separata, Proposta_VA_Accensione §7).
5. Futuro (deciso Q-S34C-4): Proposta separata per portate/fasce FITTIZIE dichiarate alle armi di test.
6. Safeguards: anche Opus bloccato; l'utente valuta di rivalutare il sistema basato su Anthropic; `/feedback` con il
   request ID da proporre (v. [[feedback-subagenti-opus-safeguards]]).

## AGGIORNAMENTO ProArt 2026-12-04 (dettaglio)
Punto 1 FATTO: manuale DES aggiornato per la VA accesa (des-manual-writer Opus medium), commit `a657e8b9`, NON pushato.
Verificato a campione da me: diff di 05 (§4.37), righe `:638`, `:2098`, `:3469`, `:3479`, `:3510`, `:1935`,
`Fire_Control.py:650`, `TestEngagementAltitude` 15, `Test_Engagement_Resolver.py` 382 `test_`. L'agente ha usato
sed/python3 su 05 (regola infranta, esito nel diff, pulito). Divergenze segnalate NON corrette: 09 dice
`TestAirDefenceTargetRule` 12 (sono 9) e Test_Engagement_Resolver 376 definiti (sono 382); commento stantio
`Engagement_Resolver.py:1928` ("Oggi c'e' solo la SFERA"). Punto 2: Proposta SCRITTA (des-planner Opus high), file
`Analysis/Document/Proposta_Scenari_S34_Copertura_Quota.md` (non committato; sonde in `Rapporti/Sonde_S34_Copertura/`,
uscite `.ai-run/s34cov/`). Racc.: S34-FLOOR/NAVAL/CEIL, 9 varianti x 4 semi = 36 NEW, 0 CHANGED, suite 4993, S34 20 test;
unita' dopo S34-BAND (S36 deve restare in coda, `Test_Session_Scenarios_S36.py:857`); opzione (c) di Q-VA-2 NON qui.
Verificato da me: `git apply --check` dell'Appendice A OK (2 file +395/-1, solo test), `git diff -- Code` vuoto, valori
dei registri (9M33 25-5000, RIM-7M 15-6000, Mk-15 0-1500, AIM-9M 18 km, AIM-54A-MK47 24,8 km). Decisioni Q-S34C-1..6
da presentare UNA PER VOLTA (**Q-S34C-6 = des-developer Opus high**, branch `ai/des-s34-copertura`; **Q-S34C-1 = A** tre unita' nuove, **Q-S34C-2 = completa** 9 varianti/36 NEW, **Q-S34C-3 = default** (nessun patch), **Q-S34C-4 = no qui**, **Q-S34C-5 = SP-1..SP-7 confermate**
(utente: i dati inventati per le armi FITTIZIE di test non violano la regola sulle stime, che vale per le armi reali;
basta dichiararli valori fittizi. LAVORO FUTURO deciso: Proposta separata per dare portate/fasce fittizie dichiarate a
`test:sam/aaa/aam` di `Scenario_Fixtures.py:804-813` (fino a 263 cambiate anche a VA spenta, fotografia nuova, a blocchi);
NON migrare gli scenari vecchi ai registri (perderebbero l'isolamento motore/dati); nuovi scenari con armi reali man mano), utente 2026-12-04).

## RIPRESA (ProArt 2026-12-03 sera) — superata in parte dall'aggiornamento sopra
VA ACCESA: des-developer (Opus 5.5 high) commit `5140d5e8`, merge `08c87ff1` in `analysis/dce-dcs-persistence`.
Verificato da me: diff codice == Appendice A; suite `Ran 4982` `OK (skipped=7)`; confronto `compared 1203 runs:
IDENTICAL`, 0 righe CHANGED/NEW/MISSING; nessuna fotografia nuova. (Il trailer AI-Agent manca, come in tutti i commit
des-developer: l'hook lo mette solo agli agenti OpenCode.) Documenti FATTI (`dab4e470`: Stato, F4 sezione VA, Piano §5).
Sessione CHIUSA e PUSHATA su richiesta dell'utente (2026-12-03 sera).
**PROSSIMO (in ordine, proporre e attendere conferma prima di ogni lancio)**:
1. Manuale DES: des-manual-writer Opus medium, punti elencati in `Proposta_VA_Accensione.md` §4.8 n. 4 (righe
   indicative, da riverificare; anche Guida concettuale e Scaletta). Poi verifica a campione e commit.
2. Proposta separata dei buchi di copertura di S34 (des-planner Opus high): limite inferiore di quota (sotto 25 m del
   9M33), fasce delle armi navali, tetto `max_target_z` delle armi d'aereo; esecuzioni NEW e fotografia nuova (solo
   l'utente la installa). Valutare se includere l'opzione (c) di Q-VA-2 (scenari migrati alla fire control dei registri).
3. Pulizia dell'interruttore VA (Proposta separata, cfr. Proposta_VA_Accensione §7).
Modelli: subagenti sempre Opus (v. [[feedback-subagenti-opus-safeguards]]); sessione principale su Opus (`.claude/
settings.json` fissa ancora Sonnet: chiedere all'utente se portarlo a Opus).

## (superata) RIPRESA (osboxes 2026-12-03, fine sessione)

**Proposta**: `Analysis/Document/Proposta_VA_Accensione.md` (des-planner Opus 5.5 high, commit `9f0e4f71`), rapporto
`Rapporti/VA_Esecuzioni_Cambiate.md`, sonde in `Rapporti/Sonde_VA_Accensione/` (uscite in `.ai-run/va/`, fuori git).
Dichiarato dal planner (NON rieseguito da me): VA accesa in memoria -> confronto `IDENTICAL` 1203 (0 cambiate: fuori da
S34 gli aerei restano alla quota di partenza, 0 scelte d'arma/ingressi/rinvii diversi); suite accesa `Ran 4981` 0
falliti; su copia con il diff: suite `Ran 4982` OK, cattura IDENTICAL. Prerequisito "armi di test" NON necessario
(fire control di test `Scenario_Fixtures.py:924` senza keyword `altitudes`, verificato da me). Verificato da me:
`git apply --check` dell'Appendice A OK (5 file +27/-15; unica riga eseguibile `VA_ENGAGEMENT_ALTITUDE_BAND = True`
+ `test_switch_is_on_by_default`).

**Decisioni**: **Q-VA-1 = A** (accendere ora), utente 2026-12-03. Prima ha chiesto se mancano nella fotografia i test
dei limiti di quota: risposto che S34-BAND (32 esecuzioni, 16 `_on` a interruttore forzato: level/climb/descend/
late_descend) li copre gia' per il TETTO del 9M33 (Osa); **buchi**: limite INFERIORE (sotto 25 m) non provato in
scenario; nessuno scenario per le fasce delle armi NAVALI ne' per il tetto assoluto `max_target_z` delle armi d'AEREO.
Utente: i buchi vanno in una **Proposta SEPARATA** (estensione di S34, esecuzioni NEW + fotografia nuova dell'utente),
non nella pulizia dell'interruttore. **Q-VA-2 = (a)** (utente 2026-12-03, sessione Opus 5.5): nessun intervento sulle
armi di test; correggere `Stato_Progetto_DES.md` §3 n. 2 (non e' un prerequisito); (c) eventualmente in futuro, magari
nella Proposta dei buchi S34. **Q-VA-3 = (a)** (utente 2026-12-03): solo `test_switch_is_on_by_default` (gia' nel
diff dell'Appendice A).

**PROSSIMO (in ordine)**:
1. Presentare UNA PER VOLTA Q-VA-2 (armi di test: racc. (a) nessun intervento, correggere `Stato_Progetto_DES.md` §3
   n. 2 sul prerequisito), Q-VA-3 (protezione del default: racc. (a) `test_switch_is_on_by_default`; (b) scenario fuori
   fotografia; (c) variante in fotografia, 4 NEW), Q-VA-4 (esecutore: planner racc. oc-developer; ATTENZIONE: se
   des-developer, usare Opus, v. [[feedback-subagenti-opus-safeguards]]). Leggere prima §2-§3 della Proposta.
2. Il diff dell'Appendice A ha la data "2026-12-03" nei commenti (SP-1): se la delega parte un altro giorno, chiedere
   all'esecutore di sostituirla (o lasciarla: e' la data della decisione Q-VA-1).
3. Branch `ai/des-va-accensione` o `ai/oc-va-accensione`; verifica come per la BI (diff == appendice, suite 4982,
   confronto IDENTICAL 1203, nessuna fotografia nuova). Poi documenti (§4.8 della Proposta: Stato, F4 con sezione VA/S34
   mai scritta, Piano §5 riga VA mai scritta) e manuale (des-manual-writer su Opus medium).
4. Dopo: Proposta separata dei buchi S34 (des-planner Opus high), poi pulizia dell'interruttore VA.

Altri pendenti: prova dei safeguards sul ProArt e invio del testo /feedback (in [[feedback-subagenti-opus-safeguards]]);
diagramma D76 del manuale da riprovare in Obsidian; commento stantio `Test_Session_Scenarios_S35.py:215` ("8 varianti");
`Analysis/Document/Untitled 1.odt` non tracciato (dell'utente, non toccato). Contesto BI: [[project-bi-blocco3-punti-aperti]].
