# Stato del progetto DES — decisioni aperte e tarature da fare

> **Istantanea del 2026-11-24** (aggiornata il 2026-12-01 per la BI accesa e il 2026-12-03 per la pulizia
> dell'interruttore BI e per la VA accesa: §1, §2, §3 n. 1, 2 e 7; il 2026-12-06 per la S34 copertura
> quota: §1 e §2; il **2026-12-09** per la pulizia dell'interruttore VA: §1, §2, §3 n. 7; il **2026-12-14**
> per la F5: §3 con i pendenti recuperati dall'archivio della memoria di Claude, ora in sola lettura), branch
> `analysis/dce-dcs-persistence`. Questo documento **invecchia in pochi
> giorni**: va riletto con la data in testa e aggiornato quando una decisione viene presa. Non fa parte della
> [Guida concettuale](Manuale_Motore_DES/Guida_Concettuale_DES.md), che lo cita soltanto (sezione 12.9).
> Fonte dei contenuti: Manuale DES, capitolo 9 (§9.1, §9.3, §9.4, §9.6) e memoria di progetto; nessun numero di questo
> documento è stato rieseguito oggi (suite e confronto sono quelli dichiarati nell'ultima sessione, sotto).
> Etichette: **[V]** verificato sul codice o con una prova rieseguibile; **[S]** stima dichiarata, senza fonte o non tarata;
> **[D]** decisione che spetta all'utente.

## 1. In una pagina

- **Il motore è completo nella struttura** (eventi, geometria, catena dello scontro, riproducibilità) e coperto da una
  suite di **4981 test** (OK, 7 saltati) e da una **fotografia di non regressione di 1203 esecuzioni** [V, ultima
  esecuzione del 2026-12-03: suite 4981 OK; fotografia nuova dopo la pulizia della BI, identica alla cattura di verifica].
- **I numeri che lo alimentano sono in buona parte stime** dichiarate: nessuna taratura su dati reali o storici è stata
  fatta. Oggi il motore serve per **confronti relativi tra scelte, con repliche**, non per previsioni assolute (decisione
  dell'utente, 2026-11-19).
- **Non esiste ancora un collegamento di produzione** fra il motore e la campagna o DCS: il motore risolve sessioni
  sintetiche; il contratto di ingresso/uscita è lo stesso per una sessione giocata, ma manca l'adattatore DCS e manca chi
  chiama il ciclo di campagna.
- **Lavoro chiuso di recente**: permanenza nel volume (D-5) accesa e provata con i dati reali; probabilità di scoperta al
  bordo della portata ricalibrata a 0,2 e accesa (2026-11-20); manuale DES allineato al codice; guida concettuale scritta e
  verificata a campione.
- **Aggiornamento 2026-12-01**: regola BI (bersagli intercettabili dalle difese aeree) accesa, fotografia nuova da 1219
  (`1b1d8251`), suite 4991 OK; resta spenta la sola VA fra le regole nuove.
- **Aggiornamento 2026-12-03**: interruttore della BI eliminato (regola sempre attiva, merge `93d0967b`); suite **4981**
  OK (7 saltati), fotografia nuova da **1203** esecuzioni (`402da00b`, tolte le 16 varianti `_off` di S35).
- **Aggiornamento 2026-12-03 (sera)**: regola VA (quota nel volume d'ingaggio) **accesa di default**
  (`Proposta_VA_Accensione.md`, merge `08c87ff1`): suite **4982** OK (7 saltati), confronto con la fotografia
  `IDENTICAL` (1203), nessuna fotografia nuova. Tutte le regole nuove sono ora accese.
- **Aggiornamento 2026-12-06**: **S34 copertura quota** (`Proposta_Scenari_S34_Copertura_Quota.md`, decisioni
  Q-S34C-1..6): tre unita' di test con armi reali dei registri (S34-FLOOR limite inferiore, S34-NAVAL fasce
  navali, S34-CEIL tetto `max_target_z`) che chiudono i buchi di prova della VA. Suite **4993** OK (7 saltati),
  confronto **1203 identiche + 36 NEW** nelle sole tre unita' (0 cambiate, 0 mancanti), come atteso. Esecuzione
  pilota completa con agenti OpenCode (`oc-developer` GLM-5.3 high + QA `oc-qa` DeepSeek V4 Pro high, COMPLETO).
  **Fotografia nuova da 1239 esecuzioni installata da te il 2026-12-07** (`1427a60e`); confronto di conferma
  `compared 1239 runs: IDENTICAL` (exit code 0).
- **Aggiornamento 2026-12-09**: **interruttore della VA eliminato** (`Proposta_VA_Pulizia.md`, merge `82e1d6a2`):
  la regola è sempre attiva, tolte le 16 varianti `_off` di S34-BAND. Suite **4987** OK (7 saltati); confronto
  **1223 identiche + 16 mancanti** (le `_off` attese, 0 cambiate/nuove); **fotografia nuova da 1223** esecuzioni
  installata da te il 2026-12-09 (`699bce46`), conferma `compared 1223 runs: IDENTICAL`. Esecuzione con agenti
  OpenCode (developer GLM-5.3 high, QA DeepSeek V4 Pro high COMPLETO, revisione GLM-5.3 high senza problemi di
  codice). Le 3 menzioni storiche del nome nei docstring restano, per tracciabilità.
- **Che cosa serve da te**: le decisioni della sezione 3 (fonte per lo 0,2, passaggio del
  rilevamento fra sessioni, ordine di priorità del lavoro dati) e la prova dei diagrammi in Obsidian (sezione 5).

## 2. Interruttori delle regole: chi è acceso e chi no

Un **interruttore** è un'opzione nel codice che attiva o disattiva una regola; la regola nuova nasce con il comportamento
precedente come default e si accende solo con una decisione esplicita (accenderla cambia la fotografia di non regressione).

| Interruttore | Regola | Stato | Note |
|---|---|---|---|
| `D5_DWELL_TIME` | permanenza nel volume (D-5): un bersaglio che attraversa il volume per troppo poco tempo non viene scoperto | **ACCESO** dal 2026-11-18 | dati `dwell_time_s` per 53 modelli, 24 stime [S] |
| `PD_EDGE_RECALIBRATION` | probabilità di scoperta al bordo della portata a **0,2** (prima 0,5) | **ACCESO** dal 2026-11-20 | 0,2 è una **stima senza fonte** [S], scelta dell'utente; cambiate 716 esecuzioni su 1219 |
| `VA_ENGAGEMENT_ALTITUDE_BAND` | quota nel volume d'ingaggio (VA): l'ingaggio vale solo se il bersaglio è nella fascia di quota dell'arma | **ELIMINATO il 2026-12-09** (`Proposta_VA_Pulizia.md`, merge `82e1d6a2`) | regola sempre attiva, accesa dal 2026-12-03 (0 esecuzioni cambiate su 1203); con la pulizia tolte le 16 varianti `_off` di S34-BAND (confronto 1223 identiche + 16 mancanti), suite 4987 OK, fotografia nuova da 1223 (`699bce46`, conferma IDENTICAL) |
| `F7_WEAPON_POLICY`, `F7_TARGET_RULES`, `F7_AREA_FIRE`, `F8_IN_PROGRESS` | politica d'armi per missione, regole di bersaglio, fuoco su posizione, stato «in corso» | **ACCESI** | decisioni delle fasi F7/F8, 2026-10 |

Il rilevamento per passaggio nella portata propria (FP) non ha più interruttore dal 2026-11-13: è una regola sempre attiva.
Lo stesso per i **bersagli intercettabili dalle difese aeree (BI)**: accesa il 2026-12-01 (7 esecuzioni cambiate su 1219,
tutte S19AD, `Rapporti/BI_Esecuzioni_Cambiate.md`), interruttore `BI_AD_TARGET_RULE` **ELIMINATO il 2026-12-03**
(`Proposta_BI_Pulizia_Interruttore.md`, merge `93d0967b`): una difesa aerea ferma solo i colpi che il suo dominio
(terrestre o navale) può considerare bersagli; la classificazione delle armi resta una stima [S]. Fotografia nuova da 1203
(`402da00b`: tolte le 16 varianti `_off` di S35).
Lo stesso per la **quota nel volume d'ingaggio (VA)**: accesa il 2026-12-03 (0 esecuzioni cambiate su 1203,
`Proposta_VA_Accensione.md`, merge `08c87ff1`), interruttore `VA_ENGAGEMENT_ALTITUDE_BAND` **ELIMINATO il
2026-12-09** (`Proposta_VA_Pulizia.md`, merge `82e1d6a2`): la regola è sempre attiva, tolte le 16 varianti `_off`
di S34-BAND; suite 4987 OK (7 saltati), fotografia nuova da 1223 esecuzioni (`699bce46`), confronto di conferma
`IDENTICAL` (1223). Gli interruttori del risolutore scendono a due: `D5_DWELL_TIME` e `PD_EDGE_RECALIBRATION`.
Pendente: la **politica sugli interruttori** (criterio già scritto in memoria: si tengono solo se lo stato precedente è
un'alternativa valida, si eliminano se sostituiti) con una regola da scrivere in `AGENTS.md` **[D]**.

## 3. Decisioni aperte che spettano a te

| # | Decisione | Perché conta | Effetto | Prerequisito |
|---|---|---|---|---|
| 1 | ~~**Accendere BI**~~ | | **CHIUSA (2026-12-01)**: regola ACCESA (`Proposta_BI_Accensione.md`, merge `b7a76cb2`); 7 esecuzioni cambiate (le 6 S19AD `tor_rear`: il Tor non ferma più i Maverick e spara agli A-10C; `S19-4/tor_forward_ifv_only`), fotografia nuova da 1219 installata (`1b1d8251`), suite 4991 OK. **Pulizia FATTA il 2026-12-03** (`Proposta_BI_Pulizia_Interruttore.md`, merge `93d0967b`): interruttore eliminato, varianti `_off` di S35 tolte, L1 rivista provata con armi ammesse in `TestS35L1UnseenLauncher` (fuori dalla fotografia); suite 4981 OK, confronto 1203 identiche + 16 mancanti, fotografia nuova da 1203 (`402da00b`) | nessuno |
| 2 | ~~**Accendere VA**~~ | | **CHIUSA (2026-12-03)**: regola ACCESA (`Proposta_VA_Accensione.md`, Q-VA-1 = A, Q-VA-2 = (a), Q-VA-3 = (a); `5140d5e8`, merge `08c87ff1`); 0 esecuzioni cambiate (1203 identiche), suite 4982 OK, nessuna fotografia nuova. **Correzione**: dare portata e fascia alle armi di test **non era un prerequisito** (la regola non agisce sulla fire control di test, che non dichiara le quote); per ora nessun intervento (Q-VA-2 (a)). Aperti: Proposta separata sui buchi di copertura di S34 (limite inferiore di quota, fasce delle armi navali, tetto `max_target_z` delle armi d'aereo), poi pulizia dell'interruttore | nessuno |
| 3 | ~~**Rivedere L1**~~ | | **CHIUSA (2026-11-25)**: regola rivista ACCESA e senza interruttore (`Proposta_L1_Pulizia_Interruttore.md`, merge `bbaa61c1`); 6 esecuzioni cambiate all'accensione, fotografia nuova da 1219 installata (`79e500e9`), pulizia a confronto `IDENTICAL`, suite 4991 OK | nessuno |
| 4 | **Fonte per la Pd al bordo (0,2)** | oggi è il centro dell'intervallo che ti aspettavi, non un dato | restare a 0,2 con stima dichiarata, oppure una costante per sensore o la dipendenza dalla sezione radar del bersaglio (ipotesi rinviate) | una fonte (letteratura o prove) |
| 5 | **Passaggio del rilevamento fra sessioni** | oggi un bersaglio che attraversa due sessioni consecutive ha due estrazioni indipendenti: la legge non è additiva [V, sonde del 2026-11-19] | una memoria del passaggio sarebbe una Proposta separata con interruttore | nessuna regola proposta oggi |
| 6 | **D-5 nella scelta della rotta** | il pianificatore di rotta non «vede» la permanenza: la legge non accorcia le rotte | Proposta separata (attraversamento a corda limitata) | Proposta da scrivere |
| 7 | **Eliminare o tenere gli interruttori** `D5_DWELL_TIME`, `PD_EDGE_RECALIBRATION`, ~~`VA_ENGAGEMENT_ALTITUDE_BAND`~~ | stato precedente valido come alternativa? | **VA CHIUSA (2026-12-09)**: interruttore eliminato (`Proposta_VA_Pulizia.md`, merge `82e1d6a2`; Q-VP-1=A, Q-VP-2=(a), Q-VP-3=(a), Q-VP-4=(a), Q-VP-5=(ii)); suite 4987 OK, confronto 1223 identiche + 16 mancanti, fotografia nuova da 1223 (`699bce46`). Restano **D-5 e PB** da decidere | criterio degli interruttori |
| 8 | **Chiamante di produzione del ciclo di campagna** (pianificatore / C2) | senza, il validatore e il conduttore di campagna girano solo nei test | Proposta di perimetro | gerarchia C2 (Fase 0 mai iniziata) |
| 9 | **Lacune di test della F8** [V grep] | citate più volte dalla memoria, mai tracciate: nessun test per `MISSION_SPEED`, nessun caso positivo `MISSION_START_INVALID` in `Test_Session_Validator`, `final_positions` di un aereo uscito di scena non provato | test mirati da aggiungere | nessuno |
| 10 | **Bug `Military.is_helibase()`** [V] | chiamata a `Block/Military.py:464`, nessuna definizione in tutto `Source/` (grep) | correggere o rimuovere la chiamata | nessuno |
| 11 | **Scelte meteo 2026-09-18 aperte** | dove vive lo stato sinottico, seed o snapshot per la riproducibilità, soglia `adverse_weather` che pesi nebbia/visibilità e non le nuvole (in DCS le nuvole non bloccano la LOS dell'IA); `Meteo_Analysis.py:56` è ancora il placeholder deterministico [V] | Proposta separata | nessuna |
| 12 | **Cleanup C2 non eseguito** [V] | approvato il 2026-09-17 (`Registro_Decisioni.md` §4): cancellare `Context/Coalition.py` (import rotto `:5` [V]), eliminare `CommandControl` da `Scenario_Manager.py:27`, rinominare/eliminare `Source/Manager.py`; se/come/quando eseguirlo | decisione dell'utente | nessuno |
| 13 | **`mission_id` → `session_id` non implementata** [V] | decisa il 2026-09-18 (`Registro_Decisioni.md` §4): `Campaign_State.py:143-176` e `Target_Status_History.py:24` usano ancora `mission_id` di primo livello; migrazione legata al pacchetto `Command/` | decisione di priorità | pacchetto Command/ esteso |
| 14 | **Zone CAP DCE** | rimandato dall'utente (2026-10-12, riaperto 10-13): deve rivedere il codice DCE e i `.miz` iniziali | definizione del meccanismo | verifica dell'utente su DCE |
| 15 | **`unitId` residuo nel core** [V] | il vincolo core-agnostico vieta gli ID del simulatore: `Asset/Asset.py:410,580`, `Asset/Mobile.py:404,1921-1922`; da decidere se eccezione voluta (caricamento legacy/DCS) o residuo da spostare nell'adapter | decisione dell'utente | nessuno |
| 16 | **CONVENZIONE-NEB (2026-09-25) da confermare** | nebbia di guerra (`UNSEEN_DETECTION_FACTOR = 0.5`, aggregazione «massimo») recuperata in F5 come voce del Registro marcata [D da confermare]; limiti dichiarati: bug `get_blocks_by_criteria` con `category='Military'`, nebbia «debole» | conferma come voce | nessuno |
| 17 | **D2 dwell: 3 valori non verificati** | Buk 9S18, Tor GlobalSecurity (risponde 403), 64N6E: restare [S] o chiedere le frasi all'utente | fonti o conferma | nessuno |
| 18 | **FPS-117** | verifica della categoria esatta nell'editor DCS (solo utente) e discrepanza di portata 330 vs 461 km (due definizioni) | tua verifica in DCS | nessuno |
| 19 | **PDF Sabin «Modelling Time in Wargames»** | mai salvato nel repo; da riscaricare in `RAW/` (bucket 1, NON `RAW/web/`) prima di un uso serio; con esso trasferimento dei contenuti concettuali nel wiki (v. Istruzioni §17) | tua azione | nessuno |
| 20 | **Anomalie dati 2026-09-24/26 non corrette** | Harpoon con righe contro carri, URK-5 fra i SAM navali, 9M331/9M37M fra gli ATGM, MERAD terrestre con missili SHORAD, AJ/ASJ 37 Viggen `gun_rounds` senza cannone: candidate alla segnalazione «22+ incoerenze dei registri» già pendente (§4) | inserirle nell'elenco §9.6 del manuale | nessuno |
| 21 | **Testi stantii da pulire** [V] | `Piano:440-441` dà ancora aperto il limite 22 (F6-B3 chiusa il 2026-10-23, `Piano:307`); intestazioni «in attesa» di tre Proposte (Efficacia_Antiaerea `:3`, Dati_Rilascio_Bombe `:3`, Munizioni_Compatibili); «Low Level Bomb Run» nel Piano/F4 corrisponde a un loadout A-20G (`Aircraft_Loadouts.py:1850`), non A-10C | piccola pulizia documentale (le Proposte non si toccano senza decisione) | tua decisione |
| 22 | **Punteggi armi navali: discrepanza cannoni** [V] | ordine atteso `Soft > Armored > ship > Structure > Hard`, ma il commento dei template CANNON dice `Hard > Structure` (`Ship_Weapon_Data.py:492`) e i valori sono coerenti con l'inversione (`:500-503`); da dirimere (il criterio è candidato AGENTS/manuale: `Rapporto_F5_Proposte_AGENTS_oc-writer.md`) | correzione o commento | tua decisione |

## 4. Tarature e dati da fare (non sono decisioni di design)

| Tema | Stato | Note |
|---|---|---|
| **Fonti per le 24 stime di dwell** | registro dedicato `Registro_Dwell_Stimati.md` | 24 dei 43 modelli aggiunti dalla DW-9 sono stime [S]; vista e TVD (3,2 s) approssimati |
| **Fonti per i periodi di rivisita** | 24 stime | registro dedicato |
| **Soglia di rottura** (processo ATCAL) e dati di consumo d'emergenza | stime [S] | taratura da fare; regola WW2 per emergenze sotto 5 minuti |
| **Logistica (F8d)** | non fatta | consumo delle scorte del blocco e dipendenza di riarmo/riparazione dalle risorse della base; oggi rifornimento «senza logistica» con tempi stimati |
| **Orizzonte radar e curva portata-quota** | attività separate | senza orizzonte radar nel DES la legge di permanenza non accorcia le rotte |
| **Dati registri**: 22 o più incoerenze note (§9.6), metrica FP-9, costo del blocco B della pulizia FP | da chiudere | elenco in §9.6 del manuale |
| **Sensori fuori fotografia**: Shilka, Gepard, Osa, Tunguska, Roland, Kub, M163, Strela-1, Chaparral, M6, altri EWR e navi, E-2D, A-50 | non provati con i dwell reali | estendibile con la voce `detections` della fotografia, se vuoi |
| **Cueing EWR→SAM e reti di sensori** | non fatto | richiede la gerarchia C2 |
| **Revisione dei pianificatori satellite** (rotta, attacco): `MissionAsset.attack_profile` non collegato al motore | non fatto | oggi il motore legge solo l'arma designata, non quota né profilo |

## 5. Documentazione: cosa resta

1. **Prova dei 32 diagrammi Mermaid in Obsidian** — la fai tu. Il diagramma D15 è stato modificato e non è mai stato
   renderizzato.
2. **Guida concettuale**: per tua decisione del 2026-11-20 restano i riferimenti `[S/D]` e `[B 9.1]`/`[B 9.2]` (Manne,
   Ahuja: contenuto non letto); la bibliografia ha voci «non verificate» (ISBN Hughes 3a ed., Taylor 1983,
   DoDI 5000.61, Pd 0,5/0,9 come convenzione di portata radar).
3. **Manuale DES**: capitoli 1-3 e 5, e §4.35-§4.37, non riletti dopo gli ultimi cambi; i riferimenti `:riga` a
   `Session_Simulator.py` nel capitolo 6 sono ancora a `fa5fbf1e`.
4. ~~**File di lavoro** `Guida_Concettuale_DES_ParteA/B/C/D.md`~~: **archiviati il 2026-12-01** in
   `Manuale_Motore_DES/Archivio/` (decisione dell'utente).
5. **Nota wiki sulla rete multistrato** (logistica/militare): nessuna azione prima del tuo via.
6. Voci **39-41 di §9.6** (divergenze manuale/codice del 2026-11-20): corrette nel testo.

## 6. Come leggere questo documento

- Una voce **chiusa** non compare più: per lo storico, Manuale DES §9.4 e §9.6.
- «**Decisione**» significa che la scelta è tua e cambia il comportamento del motore; «**taratura**» significa che manca un
  dato o una fonte, non una scelta di design.
- Prima di una nuova delega a un agente OpenCode vale la regola di `CLAUDE.md`: proposta in una riga e conferma.
