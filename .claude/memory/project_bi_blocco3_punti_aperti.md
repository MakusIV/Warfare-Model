---
name: project-bi-blocco3-punti-aperti
description: "BI blocco 3 (S35-ADTGT) FATTO e mergiato il 2026-11-08 sera (fa6bc1d8): suite 4844, confronto 1061:52; P-1..P-7 tutte decise (Rezky); revisione di L1 rinviata"
metadata:
  node_type: memory
  type: project
  originSessionId: d0d9b932-e306-486c-9769-a70c6d43bb97
  modified: 2026-12-01T14:35:56.106Z
---

## RIPRESA (osboxes 2026-12-03) — PULIZIA BI FATTA e MERGIATA (`93d0967b`), fotografia nuova da 1203 DA INSTALLARE (solo l'utente)

Decisioni: Q-BP-1 = A (interruttore eliminato), Q-BP-2 = (a) (varianti `_off` di S35 tolte, nomi `_on` invariati),
Q-BP-3 = (a) `TestS35L1UnseenLauncher` fuori fotografia con `BLIND_FACTOR = 0.0`, Q-BP-4 = des-developer.
Esecuzione: primo tentativo des-developer Sonnet 5.5 fermato da errore API (safeguards, nessuna modifica); rieseguito
con des-developer Opus 5.5 high su richiesta dell'utente: commit `a9b0d30a` su `ai/des-bi-pulizia`, nessuno scostamento.
Verificato da me: codice == diff Appendice A (numstat identici, 8 file); suite `Ran 4981` OK (skipped=7, 1333 s);
confronto UNCHANGED 1203 + `--against` = esattamente 16 MISSING `_off` di S35 (seed 0-3), 0 NEW/DIFF/ERROR; cattura in
`.ai-run/confronto_capture.json`. Merge `93d0967b` nel branch di lavoro, NON pushato. Diagrammi D24/D5/D85 in Obsidian: OK.
FOTOGRAFIA DA 1203 INSTALLATA dall'utente (`402da00b`, IDENTICAL 1203). Documenti di progetto (`e386fe24`) e manuale+guida
(des-manual-writer Opus 5.5 medium, `81131f57`, righe ricontrollate) FATTI; PUSHATO a fine lavoro. BI CHIUSA.
Aperti minori: commento stantio `Test_Session_Scenarios_S35.py:215` ("8 varianti", ora 4) da correggere in un prossimo
intervento sul codice; nota "eseguito" in `Proposta_BI_Accensione.md` §7 e `Proposta_Bersagli_Intercettabili_Difesa_Aerea.md`
solo su richiesta (des-planner); diagramma D76 cambiato (campo tolto) da riprovare in Obsidian.
Sonnet 5.5 come subagente e' stato fermato 2 volte dai safeguards (`general_harms`) su questi temi: l'utente ha indicato
Opus (high per l'esecutore, medium per il manuale) come alternativa.

## (superata) RIPRESA (osboxes 2026-12-01, sera) — BI ACCESA e MERGIATA (`b7a76cb2`), fotografia nuova DA INSTALLARE (solo l'utente)

Utente: accendere (dopo la sonda), due passi come L1 (accensione ora, pulizia dopo). `Proposta_BI_Accensione.md`
(des-planner Opus high, `3d365041`): Q-BA-1 = A (test L1/S19 col Maverick spostati in `TestS19AdTargetRule` a BI spenta
esplicita), Q-BA-2 = des-developer Sonnet high. Esecuzione su `ai/des-bi-accensione` (`b03e611e` codice, `e0ea20d0`
rapporto), NESSUNO scostamento. Verificato da me: codice = diff dell'Appendice A (confronto ordinato), unica riga
eseguibile `BI_AD_TARGET_RULE = True`; suite `Ran 4991` 0 falliti (parallela, 613 s; verifica.sh dell'esecutore: OK
skipped=7); confronto 7 CHANGED identiche alla sonda, 1212 UNCHANGED; cattura ufficiale `.ai-run/confronto_capture.json`
== mia cattura parallela (IDENTICAL 1219). Merge `b7a76cb2` nel branch di lavoro, NON pushato.
FOTOGRAFIA NUOVA INSTALLATA dall'utente e committata (`1b1d8251`): cambiano solo le 7 S19AD, confronto con la mia cattura IDENTICAL 1219 (l'autorizzazione valeva solo per questa). FATTI anche: documenti di progetto (`3df11df7`), manuale e guida (des-manual-writer, `eb3af82b`, righe ricontrollate da me; diagrammi D24, D5, D85 da provare in Obsidian), bozze guida A-D archiviate (`38e18805`).
**Proposta di pulizia SCRITTA** (des-planner Opus high, `Analysis/Document/Proposta_BI_Pulizia_Interruttore.md`, 1609 righe, committata a fine sessione 2026-12-01; da me verificato SOLO `git apply --check` del diff dell'Appendice A: OK, 8 file +242/-299). Dichiarato dal planner (provato su copia, NON rieseguito da me): suite `Ran 4981` OK (-12 test +2), confronto `UNCHANGED (1203)` + 16 MISSING (S35 `_off`), 0 CHANGED/NEW; fotografia nuova da 1203 (solo l'utente). Domande da presentare UNA PER VOLTA: **Q-BP-1** eliminare l'interruttore (racc. si'); **Q-BP-2** varianti `_off` di S35 (racc. (a) toglierle, nomi `_on` invariati, 16 MISSING; (b) rinominare 32 MISSING+16 NEW; (c) lasciarle 16 CHANGED); **Q-BP-3** copertura L1 con armi ammesse (racc. (a) classe nuova `TestS35L1UnseenLauncher` fuori fotografia con Type 054A/AGM-84A e S-300PS/Kh-59, sotto-domanda `BLIND_FACTOR` 0,0 racc. vs 0,3; (b) 8 NEW in fotografia; (c) solo unitari); limite: il ramo "rilevato dentro la zona -> non intercettato" resta solo unitario; **Q-BP-4** esecutore (racc. des-developer Sonnet high). Prima di presentarle: leggere §3 della Proposta e ricontrollare a campione il piano. Vecchio elenco (superato in parte): (2) documenti §4.8 della Proposta (Stato_Progetto_DES righe `:37`/`:49` inesatte, F4, Piano §5; manuale via des-manual-writer); (3) Proposta di pulizia dell'interruttore (§7 della Proposta: S35 `_off`, test a BI spenta, copertura L1 con arma ammessa).
**Decisioni Q-BP (2026-12-03, osboxes):** Q-BP-1 = A (interruttore eliminato), Q-BP-2 = (a) (varianti _off di S35 tolte, nomi _on invariati, 16 MISSING). Diagrammi D24/D5/D85 provati in Obsidian: OK. Q-BP-3 = (a) classe TestS35L1UnseenLauncher fuori fotografia, BLIND_FACTOR = 0,0. Q-BP-4 = des-developer (Sonnet high), branch ai/des-bi-pulizia. Tutte le Q-BP decise.

## (superata) RIPRESA (osboxes 2026-12-01) — sonda di ACCENSIONE BI FATTA, in attesa della decisione dell'utente

Sonda della sessione principale su `740bd668` (regola accesa solo in memoria, 4 processi, osboxes): 1219 esecuzioni,
**7 CHANGED / 1212 UNCHANGED / 0 NEW**: le 6 `S19AD/S19-*/tor_rear` (Tor 6 -> 0 intercettazioni, spara agli A-10C,
Maverick lanciati 14 -> 8, Blue-CAS `destroyed` in 2 semi) + `S19-4/tor_forward_ifv_only` (effetto di L1 rivista).
40 coppie escluse, solo AGM-65D (S19AD 23; S35 17 nelle sole varianti `_on`, chiavi S35 invariate). Suite accesa:
`Ran 4991`, 4 falliti (default dell'interruttore + 3 test S19 che asseriscono "il Tor ferma i Maverick", fra cui
l'unico caso di scenario della L1 rivista con armi dei registri). Rapporto `Analysis/Document/Rapporti/BI_Esecuzioni_Cambiate.md`
e script in `Rapporti/Sonde_BI_Accensione/` (NON committati al momento della scrittura). PROSSIMO: l'utente legge il
rapporto e decide l'accensione; poi Proposta di accensione (des-planner: default True, 4 test, docstring, confronto
atteso = le 7), esecuzione, fotografia nuova (SOLO l'utente), pulizia dell'interruttore (criterio: eliminarlo), manuale.

## Storico

Il 2026-11-08 le sonde del planner (commit 551f774b) hanno mostrato che il blocco 3 BI e' in contraddizione col codice: Burke (V_I 240 km) + regola L1 = nessuna intercettazione navale; l'asserzione 2 (piu' danni ai BMP) e' falsa (distrutti in ogni caso, cambiano Maverick lanciati 14->8 e perdite Blue). Precondizione 5 di BI §5.0 vieta l'esecuzione finche' P-1..P-7 sono APERTI. Esecutore previsto: oc-developer (scelta dell'utente), branch `ai/oc-bi-blocco3` da creare dopo le decisioni.

**Decise (2026-11-08):**
- **P-1 = (a)**: nave `'FF 1135M Rezky'` (V_I 12 km, intercettore AK-630) per entrambe le varianti navali; nomi delle varianti invariati.
- **L1 non si cambia ora**: l'utente ritiene L1 da rivedere ("dopo"), ma e' una sua decisione del 2026-09-28 (Proposta_Regole_Allocazione_SAM §7.7 Q2: colpi lanciati dentro V_I non si intercettano mai). Rivedere in una Proposta separata dopo FP; S35 si rivede insieme alla fotografia. L'utente confondeva L1 con R-INT (rilevamento/tempo di reazione), che e' un'altra regola.

- **P-2 = (a)**: sensore `sea` dichiarato nello scenario con `F.Unit(..., sensors={'sea': 20_000})`, 20 km VALORE DI TEST [S] (l'A-10C non ha sensore marittimo a registro; il numero non entra nelle asserzioni).
- **P-3 = (a)**: asserzione 2 sostituita da 'meno AGM-65D lanciati a regola accesa che spenta, per seme' (sonda: 14 -> 8); NON verificato che valga per ogni seme: fermata dell'esecutore se non regge, legata a P-6.
- **P-4 = (b)**: 15 test (12 asserzioni + 3 premesse non vacue: lanci AGM-65D, Kh-59, AGM-84A in ogni variante), suite attesa 4844 [S].
- **P-5 = (a)**: `land_cruise` = configurazione della sonda S-b fissata nella Proposta (2 Su-34 'Anti-Ship' da (-150 km,0,6000 m) fino a x=-60 km e ritorno, missione Strike, Kh-59, `Oil_Tank` (category 'Farp') in (0,0) ristretto con `Target.asset_ids`, ROE only_designated, Buk a 1 km dal deposito nella stessa forza; risultato [V]: 4 Kh-59, 2 intercettazioni, identici off/on).
- **P-6 = raccomandazioni**: asserzioni 3 e 4 PER SEME, 9 sul TOTALE dei 4 semi (fermata se 3/4 non reggono in un seme); asserzione 11 = (b): `interception_events == ()` nelle sole varianti con domini vuoti (`land_tactical_on`, `naval_maverick_on`), come TestS19AdTargetRule :275.

- **P-7 = confermato**: `SEEDS = [f'S35-ADTGT-{index}' for index in range(4)]`, chiavi `S35-ADTGT/S35-ADTGT-<i>/<variante>`.

**TUTTE LE DECISIONI P-1..P-7 PRESE (2026-11-08).**

**STATO INTERROTTO (limite d'uso):** il des-planner (agentId a8db9f84b43203a3f, fermato con TaskStop) stava riscrivendo BI §5.4/§5.0 con le decisioni; la Proposta BI ha MODIFICHE PARZIALI (committate come WIP il 2026-11-08 sera) (§5 e §5.0 riscritti a meta', non verificate). Per riprendere: SendMessage al planner (o nuovo des-planner) con il compito '.ai-run/compito_planner_BI_blocco3_decisioni.txt', rileggere il diff parziale (`git diff Analysis/Document/Proposta_Bersagli_Intercettabili_Difesa_Aerea.md`), completare §5.4.1->'Decisioni', §5.0 (togliere la precondizione 5), §6.1, §8; poi commit, branch `ai/oc-bi-blocco3`, compito per oc-developer (V4 Pro 0813), suite/confronto lanciati dal principale.

**Why:** evitare uno scenario su regola contestata; criterio utente sugli interruttori (vedi [[feedback-interruttori-criterio]]).
**How to apply:** presentare un punto per volta (vedi [[feedback-presentazione-decisioni]]); dopo P-1..P-7 far aggiornare §5.4 al des-planner, committare, poi creare il branch e preparare il compito per oc-developer.


**FATTO (2026-11-08 sera):** oc-developer (V4 Pro 0813, Baidu, 47 richieste, 0,1823 $) ha eseguito il blocco 3 sul branch `ai/oc-bi-blocco3`; verificato dal principale (file S35 identico al piano, suite `Ran 4844 OK (skipped=7)`, confronto `UNCHANGED (1009)` e `compared 1061 runs: 52 difference lines`, 32 chiavi S35 e 20 S32); merge `fa6bc1d8`. Il branch `ai/oc-bi-blocco3` si puo' cancellare con l'ok dell'utente. Prossimo: BI blocco 4 (documenti), poi VA 1-2, FP 1-2.
