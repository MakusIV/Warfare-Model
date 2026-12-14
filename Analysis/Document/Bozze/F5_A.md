# Bozza F5 — Blocco A: decisioni del risolutore (regole DES)

Data: 2026-12-13 · Redattore: oc-writer · Blocco A di 11 · Fonti: i 10 file di `.claude/memory/` elencati nel
compito F5 (sola lettura); come contesto, per sapere che cosa è già documentato altrove,
`Analysis/Document/Stato_Progetto_DES.md` (istantanea 2026-12-09) e `Analysis/Document/Istruzioni_Orchestratore_LLM.md`
§14 (stato al 2026-12-09).

Convenzioni: solo decisioni dell'utente (design, accensioni, valori, perimetri); le scelte dell'analista solo dove
l'utente le ha confermate; le decisioni sostituite restano con la nota "superata da…"; per lo stato delle regole
(interruttore acceso/eliminato, fotografie, numeri di suite) basta il rimando a Stato_Progetto_DES.md e a §14.
"N.d." = data non annotata nei file di memoria; "≤ 2026-09-26" = la scelta non è datata a parte, uso la data della
Proposta/implementazione.

## 1. Voci per Registro_Decisioni.md

### D-5 permanenza e dwell

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| D-5 (origine) | ≤ 2026-09-26 | Opzione 2 della D-5, scelta esplicita dell'utente: `dwell_time_s` per sensore e Pd del risolutore dipendente dalla permanenza nel volume, non solo dalla distanza minima | project_detection_interception_volumes.md | il "se" non si riapre, le Proposte discutono il "come"; motivazione: l'aggiramento puro allungherebbe troppo le rotte e annullare missioni per rilevamento inevitabile sarebbe eccessivo in contesto Guerra Fredda |
| DW-1 | 2026-11-06 | Dwell = periodo di rivisita = 60 / giri al minuto (un giro d'antenna), nessun colpo di conferma | project_dwell_time_d5.md | |
| DW-2 | 2026-11-06 | EWR: "regime normale se citato", altrimenti rotazione più veloce (diversa dalla raccomandazione); AMES-Type-80 = 15 s [S]; 9 EWR col valore di fonte, 5 senza valore | project_dwell_time_d5.md | superata in parte da DW9-10 (2026-11-17); valori per modello nei registri e nella Proposta_Dwell_Time_Rilevamento.md (committata) |
| DW-3 | 2026-11-06 | Legge L1: Pd = min(1, permanenza/dwell) × Pd(d); legge unica per ogni sensore di rilevamento | project_dwell_time_d5.md | l'utente aveva scelto per errore L2 e l'ha corretta; i sensori senza dato restano alla legge attuale |
| DW-4 | 2026-11-06 | Permanenza calcolata nel risolutore dai tratti, non tagliata all'inizio della finestra | project_dwell_time_d5.md | |
| DW-5 | 2026-11-06 | Interruttore `Engagement_Resolver.D5_DWELL_TIME` spento di default, accensione da decidere dopo la verifica | project_dwell_time_d5.md | superata dall'accensione del 2026-11-18 (riga sotto) |
| D-5 accensione | 2026-11-18 | `D5_DWELL_TIME = True` di default (richiesta dell'utente dopo la sonda S-5) | project_dwell_dw9_estensione.md | rimando: Stato_Progetto_DES.md §2; verificato: Engagement_Resolver.py:626 |
| DW-6 | 2026-11-06 | Sì al blocco B: pianificatore con la stessa legge (metriche coerenti), `AVOID_DETECTION` invariato | project_dwell_time_d5.md | |
| DW-7 | 2026-11-06 | Rimandare il blocco C (attraversamento a corda limitata); l'orizzonte radar nel DES è attività separata | project_dwell_time_d5.md | pendente: rimando: Stato_Progetto_DES.md §3 n. 6 e §4 |
| DW-8 | 2026-11-06 | Scenario S32-DWELL: 5 varianti × 4 semi = 20 esecuzioni nuove | project_dwell_time_d5.md | |
| DW-9 (prima forma) | 2026-11-06 | "Solo il meccanismo ora": legge generica per ogni osservatore, valori solo ai 10 EWR; SAM/AAA sono tiratori, nessun valore stimato senza fonte | project_dwell_time_d5.md | superata dalla DW-9 rivista (riga sotto) |
| DW-9 rivista | 2026-11-06 | Dwell per tutti gli asset del DES tranne gli aerei non AWACS (SAM, AAA, navi, TVD, vista, AWACS); stime per confronto [S] con analogo indicato per nome dove manca il dato; dwell solo alla funzione di RICERCA (nessun dwell a inseguimento/tracciamento); vista e TVD con L1 = approssimazione da annotare (legge cumulativa Koopman futura) | project_dwell_time_d5.md | ogni stima marcata [S] nel codice e raccolta nel registro dei dwell stimati |
| linea di design DW-9 | 2026-11-17 | Dwell fisso per sensore, solo ricerca, nessuna dipendenza da distanza/modo/carico; dove la fonte dà un intervallo: regime normale se citato, altrimenti media geometrica degli estremi, banda d'incertezza accanto al valore | project_dwell_dw9_estensione.md | rinvii dichiarati: legge cumulativa (Koopman), orizzonte radar; sostituisce il ripiego "rotazione più veloce" di DW-2 |
| DW9-1 | 2026-11-17 | Buk 9,0 s [S] (banda 4,3-20); Tor 3,0 s FONTE ("all-round view", pagina incollata dall'utente, non "a settore") | project_dwell_dw9_estensione.md | |
| DW9-2 | 2026-11-17 | A2: `dwell_time_s` + chiave documentale `search_model` nel dizionario del sensore | project_dwell_dw9_estensione.md | verificato nei registri, es. Ship_Data.py:508-509 |
| DW9-3 | 2026-11-17 | Shilka 7,3 s [S] (banda 3-18) | project_dwell_dw9_estensione.md | refuso del piano corretto prima dell'esecuzione (18,0 → 7,3) |
| DW9-4 | 2026-11-17 | S-300PS 12 s [S] (analogo 64N6E); Tunguska 1,82 s [S] (analogo Osa) | project_dwell_dw9_estensione.md | |
| DW9-5 | 2026-11-17 | Navi, tutte opzione (a): SPS-49 5 s; Type 054A 2 s; Molniya 7,1 s; SPY-1/Type 346 5 s | project_dwell_dw9_estensione.md | |
| DW9-6 | 2026-11-17 | Vista e TVD 3,2 s [S], con nota di approssimazione | project_dwell_dw9_estensione.md | |
| DW9-7 | 2026-11-17 | AWACS 10 s (A-50, fonte debole) | project_dwell_dw9_estensione.md | |
| DW9-8 | 2026-11-17 | Freya/Wassermann 60 s [S]; AN-FPS-117 10 s [S]; Chain-Home/Mammut/Type 093 senza valore | project_dwell_dw9_estensione.md | assegna un valore a 3 dei 5 EWR rimasti senza in DW-2 |
| DW9-9 | 2026-11-17 | R1: registro dedicato `Registro_Dwell_Stimati.md` + `Test_Dwell_Data.py` con test di completezza | project_dwell_dw9_estensione.md | verificato: entrambi i file esistono |
| DW9-10 | 2026-11-17 | Riallineare i 10 EWR alla regola nuova: cambiano P-37 (10→14,1), 1L13 (10→14,1), P-14 (10→17,3), AMES Type 7 (7,5→30); P-12 resta 6 s (fonte principale, discordanza dichiarata, banda 6-30); Type 80 = 15 s invariato | project_dwell_dw9_estensione.md | supera in parte DW-2 |

### Pd al bordo della portata

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| PB (origine) | 2026-11-19 | Osservazione dell'utente su S36-GRAZE: Pd = 0,5 al bordo della portata giudicata alta (attesi 0,1-0,3) → Proposta_Pd_Bordo_Portata.md | project_dwell_dw9_estensione.md | la convenzione Pd 0,5/0,9 non ha fonte verificata; rimando: Stato_Progetto_DES.md §5 |
| PB-1 | 2026-11-19 | (a) costante unica (non per sensore, non sezione radar del bersaglio) | project_dwell_dw9_estensione.md | ipotesi (b) e (c) rinviate |
| PB-2 | 2026-11-19 | Valore 0,2, STIMA senza fonte (centro dell'intervallo atteso 0,1-0,3) | project_dwell_dw9_estensione.md | pendente la fonte: rimando: Stato_Progetto_DES.md §3 n. 4; verificato: Engagement_Resolver.py:581 |
| PB-3 | 2026-11-19 | (S) la metrica del pianificatore (Air_Route_Manager) segue l'interruttore | project_dwell_dw9_estensione.md | |
| PB-4 | 2026-11-19 | R1: rapporto per famiglie (`Rapporti/PB_Esecuzioni_Cambiate.md`); prima della decisione anche R3, campione di 20 esecuzioni complete prima/dopo | project_dwell_dw9_estensione.md | |
| PB-5 | 2026-11-19 | (i) prima l'utente installa la fotografia da 1219, poi PB | project_dwell_dw9_estensione.md | |
| PB-6 | 2026-11-19 | (A) interruttore fissato spento nei test `Test_Session_Simulator` e S23-HOLD; (B) premessa di S36-GRAZE riscritta | project_dwell_dw9_estensione.md | |
| PB accensione | 2026-11-20 | `PD_EDGE_RECALIBRATION` acceso di default (dopo R1 e R3), valore 0,2 [S] | project_dwell_dw9_estensione.md | rimando: Stato_Progetto_DES.md §2 (716 cambiate su 1219, dopo PB-6); verificato: Engagement_Resolver.py:574 |

### Sensori D-4b/D-4c

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| 17 decisioni §3.1 | 2026-11-04 | Dati sensori D-4b (nucleo di 8 EWR) e D-4c (visivo ZSU-57-2/M163): tutte come raccomandato dal planner, tranne la n. 12 | project_sensori_d4b_d4c.md | dettaglio per singola decisione già nella Proposta_Dati_Sensori_EWR_Visivo.md (committata); le singole scelte non sono enumerate nei file di memoria |
| n. 12 | 2026-11-04 | Reliability radar EWR = stima generica 45/4, NON omessa (unica scelta diversa dalla raccomandazione) | project_sensori_d4b_d4c.md | dubbio chiuso in verifica: nessun effetto sul confronto |
| D-4c (blocco A) | 2026-11-04 | Campo `visual` nel registro (6 km, stima) per ZSU-57-2/M163; `Mobile.D4C_VISUAL_SENSOR` default True; scenario S31-VISUAL | project_sensori_d4b_d4c.md | verificato: Mobile.py:93 |
| G2 | 2026-11-04 | EWR esclusi dalla popolazione globale del combat score, con saturazione in [0,1] | project_sensori_d4b_d4c.md | |
| C-0..C-4 | 2026-11-05 | Siti fissi EWR: tutte come raccomandato; modello A (`Vehicle` immobile con `fixed_site`, 7 siti, FPS-20 escluso, FPS-117 reliability da fonte 2000/0,75, antenne dedotte); limite accettato: immobilità non imposta dal motore (C-4) | project_sensori_d4b_d4c.md | verificato: Vehicle_Data.py:109; dettagli già nella Proposta_Dati_Sensori_EWR_Siti_Fissi.md (committata) |

### FP passaggi in portata propria

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| FP (origine) | 2026-11-06 | Regola vincolante dell'utente: ogni passaggio nel volume PROPRIO dell'osservatore è distinto (permanenza, estrazione, finestra d'ingaggio proprie), mai la somma | project_dwell_time_d5.md | il pianificatore era già giusto (tratti non contigui = attraversamenti distinti) |
| FP (soluzione B) | 2026-11-06 | Una occasione di rilevamento per passaggio, per direzione (non la A minima del solo passaggio con t_cpa); interruttore nuovo a default spento | project_dwell_time_d5.md | |
| FP-1 | 2026-11-07 | B-R: passaggi calcolati nel risolutore dai tratti (ContactWindow/scheduler invariati) | project_fp_decisioni_complete.md | |
| FP-2 | 2026-11-07 | O3: stream separato `pass_rng` per i passaggi successivi al primo | project_fp_decisioni_complete.md | verificato: Session_Simulator.py:737 e :1045 |
| FP-3 | 2026-11-07 | (a) candidato valido fino alla fine del passaggio | project_fp_decisioni_complete.md | |
| FP-4 | 2026-11-07 | (a) CPA del singolo passaggio | project_fp_decisioni_complete.md | |
| FP-5 | 2026-11-08 | (d) R-INT: il lancio è "visto" solo se l'intercettore ha rilevato il lanciatore (rilevamento ≤ t_launch) nel passaggio che contiene t_launch (dopo l'unione FP-10); nessun passaggio = non visto | project_fp_decisioni_complete.md | il piano implementava (a), da riscrivere; difetto preesistente: `_detection_time_of` tiene l'ultimo rilevamento |
| FP-6 | 2026-11-08 | (a) permanenza D-5 = passaggio che contiene il CPA della finestra (a parità il più lungo), mai la somma, senza interruttore nuovo | project_fp_decisioni_complete.md | |
| FP-7 | 2026-11-08 | (a) `Engagement_Resolver.FP_PER_PASS_DETECTION = False`, temporaneo, con criterio di rimozione dichiarato | project_fp_decisioni_complete.md | superata: interruttore eliminato dal 2026-11-13, regola sempre attiva; rimando: Stato_Progetto_DES.md §2; la costante non esiste più nel codice |
| FP-8 (modificata) | 2026-11-08 | Scenario S33: 4 varianti (off/on/cas_off/cas_on) × 5 semi = 20 NEW (tolte le varianti dwell); dwell ZSU in S33 = 2 s [S] (umano+ottica) | project_fp_decisioni_complete.md | |
| FP-9 | 2026-11-08 | (a) pianificatore non toccato, limite dichiarato; metrica cumulativa quando ci sarà un consumatore | project_fp_decisioni_complete.md | nota dell'utente sui 3 criteri di `Air_Route_Manager` |
| FP-10 | 2026-11-08 | (c) passaggi separati da un'uscita ≤ dwell si uniscono (permanenza dal primo inizio all'ultimo fine, CPA del passaggio unito); solo con D-5 accesa e sensori con dwell, senza dwell nessuna unione | project_fp_decisioni_complete.md | motivazione utente: tracciamento predittivo |

### BI bersagli intercettabili

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| D1 | 2026-11-07 | R1-K: metro = diametro ≤ 304,8 mm E massa ≤ 304 kg (inviluppo della famiglia Maverick, fissata False da BI-6); lunghezza esclusa dal metro | project_bi_dati_decisioni.md | zona grigia da approvare a mano |
| D2 | 2026-11-07 | (a) Mistral resta `tactical` con `ad_detectable` False; anomalia da segnalare al manutentore dei registri | project_bi_dati_decisioni.md | |
| D3.1 | 2026-11-07 | (a) Kh-22N `anti_ship` (classe per ruolo, domini {naval}) | project_bi_dati_decisioni.md | anomalia "N = nucleare" vs registro: da aggiungere a §7 della Proposta |
| D3.2 | 2026-11-07 | (a) KD-63/KD-63B restano `cruise` (solo da bombardiere H-6) | project_bi_dati_decisioni.md | |
| D3.3 | 2026-11-07 | (a) Kh-29L/T/TE, Kh-58, Kh-31P `ad_detectable` True (regola 2 del metro) | project_bi_dati_decisioni.md | |
| D4.1 | 2026-11-07 | (a) massa Harpoon = 515,25 kg (FAS, aviolanciato); D_H = 343 mm | project_bi_dati_decisioni.md | |
| D4.2 | 2026-11-07 | (a) valori discordi: 1) verificato dal principale, 2) fonte più specifica, 3) a parità il più vicino al confine; l'altro valore nel commento | project_bi_dati_decisioni.md | |
| D5 | 2026-11-07 | (b) ricerca mirata (oc-researcher V4 Pro) su 6-8 voci, poi verifica del principale | project_bi_dati_decisioni.md | eseguita (M1, 2026-11-07): Kh-25MR 299 kg, RB-05A 305 kg, Kormoran 600 kg/340-344 mm, ecc. |
| D6 | 2026-11-07 | (a) voci senza dati propri: classe per famiglia, nessuna dimensione nel registro; il test 5 salta le voci senza la coppia | project_bi_dati_decisioni.md | |
| voci grigie | 2026-11-07 | AGM-88, Kh-25MP, Kh-25MPU, RB-05A, RB-05E = False (opzione (a) ciascuna); Kh-25MR = False (299 kg < 304, non più grigia) | project_bi_dati_decisioni.md | |
| Kormoran | 2026-11-07 | CONFERMATO True (il planner lo aveva approvato senza conferma esplicita: punto chiuso con l'utente) | project_bi_dati_decisioni.md | |
| P-1 | 2026-11-08 | (a) nave "FF 1135M Rezky" (V_I 12 km, intercettore AK-630) per entrambe le varianti navali, nomi invariati | project_bi_blocco3_punti_aperti.md | |
| rinvio L1 | 2026-11-08 | L1 non si cambia ora (resta la decisione del 2026-09-28); revisione rinviata a una Proposta separata dopo FP | project_bi_blocco3_punti_aperti.md | poi avvenuta: v. tema L1 |
| P-2 | 2026-11-08 | (a) sensore `sea` dichiarato nello scenario: 20 km VALORE DI TEST [S] (l'A-10C non ha sensore marittimo a registro) | project_bi_blocco3_punti_aperti.md | |
| P-3 | 2026-11-08 | (a) asserzione 2 sostituita: meno AGM-65D lanciati a regola accesa che spenta, per seme (sonda: 14 → 8) | project_bi_blocco3_punti_aperti.md | |
| P-4 | 2026-11-08 | (b) 15 test (12 asserzioni + 3 premesse non vacue) | project_bi_blocco3_punti_aperti.md | |
| P-5 | 2026-11-08 | (a) `land_cruise` = configurazione della sonda S-b fissata nella Proposta | project_bi_blocco3_punti_aperti.md | |
| P-6 | 2026-11-08 | Raccomandazioni: asserzioni 3 e 4 per seme, 9 sul totale dei semi; asserzione 11 = (b) `interception_events == ()` nelle sole varianti con domini vuoti | project_bi_blocco3_punti_aperti.md | |
| P-7 | 2026-11-08 | Confermato: SEEDS S35-ADTGT, chiavi S35-ADTGT/\<i\>/\<variante\> | project_bi_blocco3_punti_aperti.md | |
| BI accensione | 2026-12-01 | Accendere (dopo la sonda), in due passi come L1: prima l'accensione, poi la pulizia | project_bi_blocco3_punti_aperti.md | rimando: Stato_Progetto_DES.md §3 n. 1 |
| Q-BA-1 | 2026-12-01 | A: test L1/S19 col Maverick spostati in `TestS19AdTargetRule` a BI spenta esplicita | project_bi_blocco3_punti_aperti.md | |
| Q-BA-2 | 2026-12-01 | Esecutore: des-developer Sonnet high | project_bi_blocco3_punti_aperti.md | |
| Q-BP-1 | 2026-12-03 | A: interruttore `BI_AD_TARGET_RULE` eliminato | project_bi_blocco3_punti_aperti.md | rimando: Stato_Progetto_DES.md §2 e §3 n. 1; la costante non esiste più nel codice |
| Q-BP-2 | 2026-12-03 | (a) varianti `_off` di S35 tolte, nomi `_on` invariati | project_bi_blocco3_punti_aperti.md | |
| Q-BP-3 | 2026-12-03 | (a) `TestS35L1UnseenLauncher` fuori fotografia con `BLIND_FACTOR = 0,0` | project_bi_blocco3_punti_aperti.md | verificato: Test_Session_Scenarios_S35.py:290 e :97 |
| Q-BP-4 | 2026-12-03 | Esecutore: des-developer | project_bi_blocco3_punti_aperti.md | riuseguito con Opus 5.5 high su richiesta dell'utente (Sonnet fermato dai safeguards, nessuna modifica) |

### VA quota nel volume d'ingaggio

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| Q-VA-1 | 2026-12-03 | A: accendere subito la regola VA | project_va_accensione.md | rimando: Stato_Progetto_DES.md §3 n. 2 (accesa, 0 cambiate su 1203) |
| Q-VA-2 | 2026-12-03 | (a) nessun intervento sulle armi di test; correggere Stato_Progetto_DES.md §3 n. 2 (dare portata e fascia NON era un prerequisito) | project_va_accensione.md | correzione fatta; opzione (c) eventualmente nella Proposta dei buchi S34 |
| Q-VA-3 | 2026-12-03 | (a) solo `test_switch_is_on_by_default` come protezione del default | project_va_accensione.md | superata dalla pulizia VA (2026-12-09, interruttore eliminato); rimando: Stato_Progetto_DES.md §3 n. 7 |
| buchi S34 | 2026-12-03 | I buchi di copertura di S34 (limite inferiore, fasce navali, tetto `max_target_z`) vanno in una Proposta SEPARATA (estensione di S34, NEW + fotografia dell'utente), non nella pulizia dell'interruttore | project_va_accensione.md | |
| Q-S34C-1 | 2026-12-04 | A: tre unità nuove S34-FLOOR / S34-NAVAL / S34-CEIL | project_va_accensione.md | verificato: Test_Session_Scenarios_S34.py:316 sgg.; rimando: Istruzioni §14 |
| Q-S34C-2 | 2026-12-04 | Completa: 9 varianti × 4 semi = 36 NEW | project_va_accensione.md | |
| Q-S34C-3 | 2026-12-04 | Default: nessun patch alle armi | project_va_accensione.md | |
| Q-S34C-4 | 2026-12-04 | No qui: portate/fasce fittizie dichiarate alle armi di test = lavoro futuro in Proposta separata; NON migrare gli scenari vecchi ai registri (perderebbero l'isolamento motore/dati) | project_va_accensione.md | rimando: Istruzioni §14 punto 5 |
| Q-S34C-5 | 2026-12-04 | SP-1..SP-7 confermate; chiarimento dell'utente: i dati inventati per le armi FITTIZIE di test non violano la regola delle stime (vale per le armi reali), basta dichiararli valori fittizi | project_va_accensione.md | |
| Q-S34C-6 | 2026-12-04 | Esecutore: des-developer Opus high, branch `ai/des-s34-copertura` | project_va_accensione.md | esecuzione interrotta dai safeguards; completamento poi con oc-developer (rimando: Istruzioni §14) |

### L1 lanciatore come bersaglio

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| L1 (origine) | 2026-09-28 | Regola dell'utente (Proposta_Regole_Allocazione_SAM §7.7): colpi lanciati dentro il V_I dell'intercettore non si intercettano mai, soglia a margine zero | project_bi_blocco3_punti_aperti.md | superata dalla revisione a-e (2026-11-24/25); citazione incoerente fra le fonti (Q1/Q2 vs Q2), v. §3 |
| a | 2026-11-24 | = 2: esclusione CONDIZIONATA, vale solo se il lanciatore è davvero un bersaglio immediato; altrimenti il colpo resta intercettabile (R-INT controlla il tempo) | project_l1_revisione_decisioni.md | |
| c | 2026-11-24 | = 2: "bersaglio immediato" = lanciatore già rilevato dall'intercettore E intercettore con arma con scorta e portata per colpirlo (stessa condizione di L2, `_in_range_at`) | project_l1_revisione_decisioni.md | ripiego "solo rilevato al lancio" approvato ma non raccomandato |
| d | 2026-11-24 | = 2: zona di L1 = raggio dell'arma che intercetta (solo task `Anti_Missile`), non il V_I di tutte le armi antiaeree | project_l1_revisione_decisioni.md | conseguenza accettata: il Burke non intercetta i colpi di un lanciatore già rilevato entro 240 km |
| e | 2026-11-24 | = 1: confronto netto, soglia a margine zero, bordo = dentro, nessuna fascia di transizione, nessuna costante nuova | project_l1_revisione_decisioni.md | confermata dopo un'iniziale scelta 2 |
| regola finale | 2026-11-24 | L'intercettore non intercetta i colpi di un lanciatore solo se (1) il punto di lancio è dentro la zona dell'arma che intercetta E (2) il lanciatore è un suo bersaglio immediato | project_l1_revisione_decisioni.md | verificato: `_may_intercept` Engagement_Resolver.py:3698 |
| Q-L1-1 | 2026-11-25 | Interruttore temporaneo, si decide al blocco 6 | project_l1_revisione_decisioni.md | superato: interruttore eliminato il 2026-11-25; rimando: Stato_Progetto_DES.md §3 n. 3 |
| Q-L1-2 | 2026-11-25 | Accendere dopo il rapporto del blocco 4 | project_l1_revisione_decisioni.md | |
| Q-L1-3 | 2026-11-25 | Prima L1 (con fotografia propria), poi BI | project_l1_revisione_decisioni.md | |
| Q-L1-4 | 2026-11-25 | Scenario S37 che eserciti davvero l'esclusione: non farlo ora | project_l1_revisione_decisioni.md | facoltativo, Proposta separata |
| SD-1..SD-6 | 2026-11-25 | CONFERMATE dall'utente: istante di tiro max(t_ready, t_launch); zona per arma (unione); metodo in `Mobile`; nessun ripiego sul V_I; un solo interruttore; stato del lanciatore dopo il lancio ignorato | project_l1_revisione_decisioni.md | scelte dell'analista confermate; verificato: `interceptor_envelopes` Mobile.py:1139 |
| scelta A (problema 1) | 2026-11-25 | Condizione (2) = SOLO portata e scorta via `_in_range_at`; nessun altro filtro di `_schedule_next` (niente `not_before`, `_is_deferred`, `activity_end`, a terra, `exhausted`) | project_l1_revisione_decisioni.md | verificato: Engagement_Resolver.py:3287 |
| formulazione | 2026-11-25 | Testo da usare: "Se il lanciatore spara da dentro la zona dell'arma e l'intercettore può già colpirlo, è un bersaglio: le sue salve non si intercettano." | project_l1_revisione_decisioni.md | adottata in commenti, test e manuale; la regola "zona = salve non intercettate" senza la condizione (2) è scartata |

### Volumi di rilevamento/intercettazione

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| D-1..D-7 (gruppo) | 2026-09-26 | Richiesta dell'utente: rilevamento e intercettazione dipendono da sistemi spesso distinti → due volumi geometrici separati per lo stesso sito (`ThreatAA`/`DetectionThreat`, `ThreatMode`) | project_detection_interception_volumes.md | le singole D-1..D-7 non sono enumerate nei file di memoria; dettaglio già nella Proposta_Volumi_Rilevamento_Intercettazione.md (committata) |
| D-5 | 2026-09-26 | (già nel tema D-5: opzione 2, Pd dipendente dalla permanenza) | project_detection_interception_volumes.md | v. tema "D-5 permanenza e dwell" |
| D-4b/D-4c | 2026-11-04 | FATTE (dati dei sensori) | project_detection_interception_volumes.md | v. tema "Sensori D-4b/D-4c" |
| D-7 seconda parte | 2026-09-26 | Cueing EWR→SAM e reti di sensori sinergiche: rimandata alla Fase 0 (gerarchia C2); dubbio dichiarato dell'utente sull'efficienza di comunicazione in epoca WWII, a discrezione futura | project_detection_interception_volumes.md | rimando: Stato_Progetto_DES.md §4 (cueing non fatto) |
| D-8 | 2026-09-26 | Firma della Proposta B (rotte d'attacco/quota di sgancio) aggiornata con le due liste di minacce, da fare insieme a quella Proposta, non prima | project_detection_interception_volumes.md | scelta di pianificazione, non esplicitamente confermata dall'utente nei file di memoria |

### Scorta munizioni per arma

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| A1 | 2026-09-26 | Scorta per modello d'arma (`Weapon_Stores.py`, `_stores` primario; `ammunition`/`interceptor_stock` viste calcolate); regola "SAM puro" (`interceptor_shares_ammunition`) eliminata | project_ammunition_per_weapon_stock.md | verificato: Asset/Weapon_Stores.py esiste; conseguenza adottata: S16 alzato a STRIKE_SIZE=16 (raid di 4 assorbito dal porto) |
| A2 | n.d. | Cannone di bordo come arma candidata vera: campo `gun` su 37 modelli di Aircraft_Data.py; AJ/ASJ 37 Viggen lasciato senza `gun` deliberatamente (anomalia dati non risolta) | project_ammunition_per_weapon_stock.md | data non annotata nei file di memoria (commit 8bd69727) |
| A3 | 2026-09-26 | `ShotSpec.stock_per_round`: un colpo di un'arma a raffica consuma più unità di scorta (`GUN_BURST_ROUNDS = 50`) | project_ammunition_per_weapon_stock.md | verificato: Engagement_Resolver.py:729, Fire_Control.py:261 |
| A4 | 2026-09-26 | Filtro per tipo di missione/bersaglio (`MISSION_WEAPON_TASKS`): rimandata all'entità `Mission`, inesistente nel motore | project_ammunition_per_weapon_stock.md | |
| A5 | 2026-09-26 | Criterio di scelta arma: punteggio = Pk / costo^0,5 (`WEAPON_COST_EXPONENT` stima dichiarata, ricalibrabile), non solo Pk massima | project_ammunition_per_weapon_stock.md | verificato: Fire_Control.py:284; noto non corretto: il `cost` dei cannoni è il prezzo dell'arma, non del colpo |
| A6 | 2026-09-26 | Revisione della proposta SAM D+B+F da rifare sopra la scorta per arma; ordine confermato dall'utente: prima A1, poi A6 | project_ammunition_per_weapon_stock.md | |

### Guida concettuale e S36

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| S36 (origine) | 2026-11-18 | Richiesta dell'utente "S34 dentro la fotografia": provare la permanenza breve con i dwell reali (nome S36 perché S34/S35 occupati) | project_dwell_dw9_estensione.md | scenario S36: verificato Test_Session_Scenarios_S36.py:166 (`TestS36Graze`) |
| S36-1..7 | 2026-11-18 | Tutte decise; nota: R2 = voce `detections` nel riassunto SOLO per le unità S36 | project_dwell_dw9_estensione.md | le sigle R1/R2/R3 vanno sempre spiegate all'utente; dettaglio per sigla nella Proposta_Scenari_S34_Permanenza_Breve.md (committata) |
| Q10 | 2026-11-20 | CONFERMATA: formulazione DCS della guida senza "da confermare" (guida e Scaletta) | project_dwell_dw9_estensione.md | verificato: "da confermare" assente da Guida_Concettuale_DES.md |
| [S/D] | 2026-11-20 | RESTA: etichetta "stima scelta dall'utente" nella guida | project_dwell_dw9_estensione.md | verificato: Guida_Concettuale_DES.md:85; rimando: Stato_Progetto_DES.md §5 |
| [B 9.1]/[B 9.2] | 2026-11-20 | RESTANO (Manne, Ahuja; contenuto non letto) | project_dwell_dw9_estensione.md | verificato: Guida_Concettuale_DES.md:860 e :1624; rimando: Stato_Progetto_DES.md §5 |
| frase P-37 | 2026-11-20 | CHIUSA: la guida non nomina il P-37, nulla da decidere | project_dwell_dw9_estensione.md | |

## 2. Righe di copertura per F5_Copertura_Memoria.md

| File | Destinazione |
|---|---|
| project_dwell_time_d5.md | Registro_Decisioni.md: D-5 e dwell (origine D-5 opzione 2, DW-1..DW-9, DW-9 rivista) e FP (origine: passaggi distinti nel volume proprio, soluzione B); stato (accensione, blocchi A/B, sonde) già in Stato_Progetto_DES.md §2 e Istruzioni §14; il "come" è nelle Proposte committate (Dwell_Time, Dwell_Estensione_DW9, Finestre_Per_Passaggio) |
| project_dwell_dw9_estensione.md | Registro_Decisioni.md: D-5 (DW9-1..DW9-10, linea di design, accensione), Pd al bordo (PB-1..PB-6, accensione), Guida e S36 (S36-1..7, Q10, [S/D], [B 9.1]/[B 9.2], P-37); le sezioni RIPRESA/DA FARE/PROSSIME sono superate da Istruzioni §14 e Stato_Progetto_DES.md (non estratte) |
| project_sensori_d4b_d4c.md | Registro_Decisioni.md: Sensori D-4b/D-4c (17 decisioni con l'eccezione n. 12, D-4c, G2) e siti fissi (C-0..C-4); dettaglio per singola decisione già nelle Proposte committate (Dati_Sensori_EWR_Visivo, Dati_Sensori_EWR_Siti_Fissi) |
| project_bi_dati_decisioni.md | Registro_Decisioni.md: BI dati (D1..D6, voci grigie, Kormoran, esito M1); dettaglio dei 52 missili già nelle Proposte BI committate (Dati_Bersagli_Intercettabili, Bersagli_Intercettabili_Difesa_Aerea) |
| project_bi_blocco3_punti_aperti.md | Registro_Decisioni.md: BI blocco 3 (P-1..P-7, rinvio di L1), accensione (decisione + Q-BA-1/2), pulizia (Q-BP-1..4); stato già in Stato_Progetto_DES.md §3 n. 1 e Istruzioni §14 |
| project_fp_decisioni_complete.md | Registro_Decisioni.md: FP (FP-1..FP-10); stato (esecuzione 2026-11-11, interruttore eliminato 2026-11-13) già in Stato_Progetto_DES.md §2 e Istruzioni §16 (glossario FP) |
| project_va_accensione.md | Registro_Decisioni.md: VA (Q-VA-1..3, buchi S34 in Proposta separata) e S34 copertura (Q-S34C-1..6, chiarimento armi fittizie); stato già in Stato_Progetto_DES.md §2, §3 n. 2 e n. 7, e Istruzioni §14 |
| project_l1_revisione_decisioni.md | Registro_Decisioni.md: L1 (origine 2026-09-28, a-e, Q-L1-1..4, SD-1..6, scelta A, formulazione); stato già in Stato_Progetto_DES.md §3 n. 3 |
| project_detection_interception_volumes.md | Registro_Decisioni.md: Volumi (origine due volumi, D-5 opzione 2, D-7 seconda parte, D-8); le singole D-1..D-7 già nella Proposta_Volumi_Rilevamento_Intercettazione.md committata; il principio di design di `AVOID_DETECTION` è là (scelta dell'analista, non voce del registro) |
| project_ammunition_per_weapon_stock.md | Registro_Decisioni.md: Scorta munizioni (A1-A6, ordine A1→A6, Viggen senza `gun`, limiti noti: `cost` cannoni, `Campaign_State` non salva `stores`); dettaglio già nella Proposta_Munizioni_Compatibili_e_Rotte_Attacco.md committata |

## 3. Note del redattore

**Non verificato o non nelle fonti assegnate:**

- La decisione "confronti relativi tra scelte, non previsioni assolute" (utente, 2026-11-19) è in Stato_Progetto_DES.md §1
  ma non in questi 10 file di memoria: probabilmente sta nei riepiloghi di sessione non assegnati a questo blocco. Da
  aggiungere al Registro_Decisioni da altro blocco F5.
- L'accensione/pulizia di FP (interruttore eliminato il 2026-11-13) e le decisioni Q-VP-1..5 della pulizia VA
  (2026-12-09) NON sono nei 10 file di memoria (posteriori alla loro ultima modifica): in questa bozza c'è solo il
  rimando a Stato_Progetto_DES.md §2/§3 e Istruzioni §14. Il registro finale dovrà estrarle da `Proposta_VA_Pulizia.md`
  o dai documenti di stato.
- Q-VA-4 (esecutore della VA) non è annotata come decisione presa nei file di memoria; l'esecuzione risulta con
  des-developer Opus 5.5 high (commit `5140d5e8`): voce non scritta per mancanza di registrazione della decisione.
- Contenuto individuale di D-1..D-7, delle 17 decisioni dei sensori (tranne la n. 12), di C-0..C-4 e di S36-1..7
  (tranne R2): non enumerato nei file di memoria; sta nelle Proposte committate (tutte verificate esistenti in
  `Analysis/Document/`), non rilette in questo compito. Le voci restano a livello di gruppo.
- Data di A2 (cannone): non annotata; solo il commit `8bd69727`. Data della scelta D-5 opzione 2 e della richiesta dei
  due volumi: non annotata a parte; ho usato la data della Proposta/implementazione (2026-09-26).

**Discrepanze interne fra le fonti (segnalate, non risolte):**

- FP-1..FP-4: il corpo della memoria data FP-4 "(2026-11-07)", il frontespizio dello stesso file dice "FP-1..FP-10
  TUTTE decise il 2026-11-08": ho usato la data del corpo; da controllare sulla Proposta FP.
- L1 origine citata come "Proposta_Regole_Allocazione_SAM §7.7 Q1/Q2" in project_l1_revisione_decisioni.md e come
  "§7.7 Q2" in project_bi_blocco3_punti_aperti.md: citazione incoerente, contenuto identico.
- PB: la sonda del blocco 2 dava 752/1219 cambiate, lo stato finale (dopo PB-6, ORC-*/S23-HOLD fissate spente) è
  716/1219 come in Stato_Progetto_DES.md §2: numeri diversi per costruzione, non una contraddizione.

**Contraddizioni con Stato_Progetto_DES.md / §14:**

- Nessuna contraddizione sostanziale trovata. Le differenze sono evoluzioni già riflesse nei documenti di stato e
  annotate come "superata" nelle tabelle: interruttori FP, BI, VA e L1 eliminati dopo la scrittura dei file di memoria
  (Stato §2: al risolutore restano solo `D5_DWELL_TIME` e `PD_EDGE_RECALIBRATION`); suite e fotografie aggiornate
  (rimando, non riportate).

**Verifiche fatte sul codice in questa sessione (tutte confermate):**

- `D5_DWELL_TIME = True` (Engagement_Resolver.py:626); `PD_EDGE_RECALIBRATION = True` (:574);
  `PD_AT_ACQUISITION_RANGE_RECALIBRATED = 0.2` (:581; legge di prima `PD_AT_ACQUISITION_RANGE = 0.5` a :565;
  funzione `pd_at_acquisition_range()` a :1232); `ShotSpec.stock_per_round` (:729); `_may_intercept` (:3698);
  `_in_range_at` (:3287).
- `D4C_VISUAL_SENSOR = True` (Mobile.py:93); `interceptor_envelopes` (Mobile.py:1139); `fixed_site`
  (Vehicle_Data.py:109); `dwell_time_s`/`search_model` nei registri (es. Ship_Data.py:508-509);
  `GUN_BURST_ROUNDS = 50` (Fire_Control.py:261); `WEAPON_COST_EXPONENT = 0.5` (Fire_Control.py:284);
  `pass_rng`/`pass_event_id` (Session_Simulator.py:737 e :1045); `Asset/Weapon_Stores.py` esiste.
- Le costanti `FP_PER_PASS_DETECTION`, `BI_AD_TARGET_RULE`, `VA_ENGAGEMENT_ALTITUDE_BAND`,
  `L1_IMMEDIATE_TARGET_RULE` non esistono più nel codice: restano solo menzioni storiche in docstring/commenti
  (Engagement_Resolver.py:154; Test_Session_Scenarios_S34.py:9; Test_Session_Scenarios_S35.py:4;
  Scenario_Baseline.py:190 e :200) — coerente con Stato_Progetto_DES.md §2.
- Test citati nelle decisioni: `TestS35L1UnseenLauncher` con `BLIND_FACTOR = 0.0`
  (Test_Session_Scenarios_S35.py:290 e :97); `TestS36Graze` (Test_Session_Scenarios_S36.py:166);
  S34-FLOOR/NAVAL/CEIL (Test_Session_Scenarios_S34.py:316 sgg.); `Registro_Dwell_Stimati.md` e `Test_Dwell_Data.py`
  esistono.
- Guida: "da confermare" assente da `Manuale_Motore_DES/Guida_Concettuale_DES.md` (Q10 chiusa); `[S/D]` a :85 e
  `[B 9.1]`/`[B 9.2]` a :860 e :1624 (decisione "[S/D] e [B 9.x] restano" ancora valida).
- Residui segnalati dalle fonti e ancora presenti (da chiudere altrove, rimando: Istruzioni §14 "altri pendenti"):
  commento stantio "le 8 varianti di un seed" in Test_Session_Scenarios_S35.py:215, verificato ancora presente.
