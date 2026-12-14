# F5 — Note per la fase di unione (dall'orchestratore, dopo la verifica dei blocchi A-K)

Data: 2026-12-14 (ProArt). Nessun commit: le bozze F5_A..F5_K sono in `Bozze/` non tracciate;
questo file raccoglie ciò che ho verificato di persona nelle verifiche A-K perché non vada perso
in fase di unione. Etichette: [V] = verificato da me su codice/git; «memoria» = file di
`.claude/memory/`; «bozza X» = `Analysis/Document/Bozze/F5_X.md`.

## 1. Contrasti memoria-vs-stato reale (dirimibili: vince lo stato, da annotare nel Registro)

1. **Cleanup C2 (2026-09-17/18) approvato, MAI eseguito** [V]: `Context/Coalition.py` esiste con
   import rotto (`from Dynamic_War_Manager.Source.Block import Block`, riga 5, senza prefisso
   `Code.`), `Source/Manager.py` esiste, `CommandControl` a `Logic/Scenario_Manager.py:27`.
   Decisione non tracciata in Stato §3 né in Istruzioni §14. (Bozza B; vedi anche §2 pendenti.)
2. **`mission_id` → `session_id` (2026-09-18) non implementata** [V]: `Campaign_State.py:143-176`
   e `Target_Status_History.py:24` usano ancora `mission_id` come chiave di primo livello; la
   memoria stessa la dichiara rinviata alla costruzione del pacchetto `Command/` (mai iniziata:
   `Command/` ha solo i 5 moduli di tipi). (Bozza B.)
3. **Scorta condivisa dei SAM puri (2026-09-23) superata da A1 (2026-09-26)** [V]: commento storico
   in `Mobile.py:158-176` dichiara eliminata `interceptor_shares_ammunition`; oggi la scorta è per
   modello d'arma (`Weapon_Stores.py`). (Bozza B, richiamata in H.)
4. **Originali DCS «non tracciati per scelta dell'utente»** (memoria 10_05/10_11) **contraddetti
   dal commit `3cbb4226`** (2026-10-18) che ha aggiunto a git `.miz`, foto e PDF della cartella
   `documentazione missioni dcs/` [V `git show --stat`]. La decisione è cambiata senza annotazione
   in memoria; vince lo stato: oggi quei file SONO tracciati. Nota coerente: già il 2026-09-18
   (09_18) l'utente aveva scelto di versionare i deliverable e i `.miz` di `documentazione_dcs/`.
   (Bozza E.)
5. **«5 loadout A-10C II» (memoria 10_18)**: in codice i 5 loadout con AIM-9M e
   `self_escort_capability = True` sono **3 dell'A-10C** (`Aircraft_Loadouts.py:1679,1713,1746`,
   blocco che inizia a `:1672`) e **2 dell'A-10C II** (`:1784,1818`, blocco da `:1777`) [V].
   Inoltre «Low Level Bomb Run senza AIM-9» nel Piano/F4 corrisponde oggi a un loadout A-20G
   Havoc, non A-10C: frase stantia. (Bozza E.)
6. **F6-B3 / S24-GLIDE**: chiusa il 2026-10-23 come «I1: solo docstring» [V `Piano:307`, S24
   dichiara volutamente `EndCriteria(bingo=False)`, commit `3fb25089` «docstring di S24 (F6-B3
   chiusa)»]; il punto «limiti residui 22» del Piano `:440-441` è testo stantio da ripulire.
   (Bozze E ed F.)
7. **`testCalcFightResult` instabile**: NON più un punto aperto: stabilizzato con
   `random.seed(30)` in `Test_Tactical_Evaluation.py:339` (F8c, commit `3fb25089`) [V]. La
   produzione `calcFightResult` usa ancora `random` globale (`Tactical_Evaluation.py:13,339-361`)
   ma è il fallback Lanchester, fuori dal percorso DES. (Bozza E, §4.)
8. **Punteggi armi navali**: la memoria dichiara l'ordine `Soft > Armored > ship > Structure > Hard`
   e i commenti ASM lo seguono (`Ship_Weapon_Data.py:255`), ma i template dei CANNONI navali hanno
   commento `Soft > Armored > ship > Hard > Structure` (`:492`) e valori coerenti con
   l'inversione (Hard dc 0,03/0,05/0,07 a `:500-502` > Structure dc 0,010/0,018 a `:503+`) [V].
   Deviazione preesistente, non coperta dalla correzione del 2026-08-16 (che modificò solo
   Armored.dc dei GUNS). Da annotare; vedi anche il criterio come proposta AGENTS (§4).
9. **Formula single-target MRA (memoria 2026-03-14) superata dal codice**: con un solo target
   `weight = priority / max(1, total) = 1` e `multiplier = ratio + 1·(1-ratio) = 1`, quantità
   invariata per qualunque ratio [V `Air_Resources_Assigner.py:237-240`]; la memoria diceva
   `qty = round(qty*ratio*2)`, invariata solo a ratio 0,5. (Bozza C.)
10. **Ciclo di import `Aircraft` e bug `get_vehicle_scores`/`STAMPA`**: superati (Fase 1 2026-08-17
    e fix successivi): `Aircraft_Weapon_Data` non importa `Aircraft` [V], `Vehicle_Data.py:5423`
    `STAMPA = False` e validazione elemento per elemento `:5397-5402` [V]. Le note vecchie restano
    in `Analysis/Modules/02` (documento di agosto). (Bozze C ed E.)
11. **«Dubbio TASK 2 C2»**: le due dizioni sono entrambe vere e riferiscono cose diverse: la Fase A
    del C2 È nel codice (`Region.build_info_report` `Region.py:862`, `RegionInfoReport`,
    `Meteo_Analysis`) [V], mentre la gerarchia C2 vera (`C2_Manager`, `C2_Region_Manager`,
    `Theater_Session_Manager`) non esiste e Stato §3 n. 8 parla di quella. Da precisare la dizione
    in sede di aggiornamento di Stato/Istruzioni. (Bozze F e B.)
12. **`confronto.log` e `AGENTS.md:37`**: le memorie 10_29d/11_07 dicono che il log NON contiene
    righe `CHANGED`/`NEW` (solo `UNCHANGED (N)` e `compared N runs: K difference lines`); AGENTS.md
    invece consiglia `grep -E '^(CHANGED|NEW)' .ai-run/confronto.log`. `verifica.sh` passa
    `--quiet --summary`. Correzione da proporre in `F5_Proposte_AGENTS.md` (AGENTS.md non si tocca).
    (Bozza F.)
13. **`websearch` in `oc-researcher`**: la memoria (11_07:158) diceva «NON disponibile in OpenCode»;
    oggi il permesso c'è (`.opencode/agents/oc-researcher.md`) ma spesso non dà risultati: si usa
    `webfetch` (anche su pagine DuckDuckGo HTML). Da scrivere con questa precisazione. (Bozze F/K.)
14. **`feedback_venv` contraddittorio al proprio interno**: prima riga («VM e macchine con venv
    classico») contro l'aggiornamento 2026-10-20 («osboxes NON ha né venv né .direnv»). Vince
    l'aggiornamento; già riflesso in Istruzioni §5. (Bozza J.)
15. **Comando «tipico» `--tests-only`**: non implementato in tutti i `Test_*.py` (manca in
    `Test_Ship_Weapon_Data.py`, `Test_Aircraft_Weapon_Data.py`, `Test_Ground_Weapon_Data.py`
    nonostante le docstring) [V]; il comando ufficiale resta
    `<python> -m unittest Code.Dynamic_War_Manager.Source.Test.Test_<Nome>`. (Bozza J.)
16. **Mapping aria per il combat power «unresolved» (memoria 2026-09-17)**: risolto nel codice
    diversamente — per `air` l'azione è ignorata (`Tactical_Evaluation.py:716`, primo task
    dell'aggregato in `Tactical_Analysis.py:212-214`) [V]. (Bozza J.)
17. **`-m` con `--command`**: memoria 10_21m «sempre ignorato» — vale solo per OpenCode 1.x; con
    OpenCode 2 e `oc` il `-m` prevale (Istruzioni §15/:612). (Bozza I.)
18. **Suite/confronto lanciati da chi**: memoria 10_22 «li lancia la sessione principale in
    background»; oggi li esegue l'esecutore (flusso AGENTS.md) e l'orchestratore li RIESEGUE in
    verifica. Dizione storica. (Bozza I.)
19. **F8-R «rinviata perché nessun agente OpenCode ha il web»** (memorie 10_22/10_23): superata
    dall'arrivo di `oc-researcher` (2026-11-07). (Bozza F; già in D.)
20. **Elenco macchine con «Notebook»** (memorie di agosto): superato da ProArt/osboxes/Game_PC
    (aggiornamento 10_20 e Istruzioni §5). (Bozze C/D.)
21. **Intestazioni «in attesa» di tre Proposte** (Efficacia_Antiaerea `:3`, Dati_Rilascio_Bombe
    `:3`, Munizioni_Compatibili) stantie rispetto a lavori implementati e verificati (B1+B2 del
    2026-09-24, dati release 2026-09-26/28, Proposta A/B) [V]. Le Proposte non si toccano in F5:
    annotare come storia o proporre una piccola pulizia documentale a parte. (Bozza H.)
22. **`TestLauncherInsideInterceptionZone`**: la classe non esiste più (restano
    `TestInterceptionReaction` `:2010` e `TestLauncherPriority` `:2102`; il vecchio nome solo in
    commenti) [V]. Non citare il vecchio nome come esistente. (Bozza H.)
23. **Comando permessi**: memoria `reference_permessi_agenti_push` «`opencode debug agent <nome>`»
    vs Istruzioni §9.2:337 «`oc debug agents` (JSON)»; AGENTS.md non contiene comandi `debug`
    [V grep]. Da uniformare nella voce di §17 con la forma del documento corrente. (Bozza K.)
24. **UML/PlantUML** (memoria `project_uml_generation`): superato dalla decisione «solo Mermaid,
    nessun renderer» del 2026-10-29; i 15 `.plantuml` in `Analysis/UML/` restano storia. (Bozza D.)
25. **`GPT_TestModule`**: decisione del 2026-08-20 valida (NON duplicato, casi limite voluti);
    nessun contrasto, solo da non confondere con la risoluzione `9460733c`. (Bozze D/E.)

## 2. Pendenti NON tracciati in Stato §3 / Istruzioni §14 (da aggiungere in sede di unione)

- **Lacune di test F8** [V grep: nessun test per `MISSION_SPEED` né caso positivo
  `MISSION_START_INVALID` in `Test_Session_Validator`; `final_positions` di un aereo uscito di
  scena non provato]: citate ripetutamente dalle memorie 10_27/10_29/11_04/11_05, assenti da
  Stato/§14. (Bozze F/G.)
- **Bug `Military.is_helibase()`**: chiamata a `Block/Military.py:464`, nessuna definizione in
  tutto `Source/` [V grep]; segnalato da 09_25 e 09_29, mai corretto né tracciato.
- **Scelte meteo 2026-09-18 aperte** (09_18): dove vive lo stato sinottico, seed o snapshot per la
  riproducibilità, soglia `adverse_weather` che pesi nebbia/visibilità e non le nuvole (in DCS le
  nuvole non bloccano la LOS dell'IA). `Meteo_Analysis.py:56` è ancora il placeholder
  deterministico [V]. (Bozza G.)
- **Cleanup C2 non eseguito** (contrasto 1): da aggiungere come pendente CON la decisione presa
  (se/come/quando eseguirlo spetta all'utente).
- **Zone CAP DCE**: rimandato dall'utente (10_11:72-76, riaperto 10_13:47: deve rivedere il codice
  DCE e i `.miz` iniziali); non in Stato §3. Nota: la citazione «10_15:50» della bozza G è
  imprecisa (10_15 non riprende le zone CAP). (Bozza G.)
- **`unitId` residuo nel core** [V `Asset/Asset.py:410,580`, `Asset/Mobile.py:404,1921-1922`]:
  il vincolo core-agnostico vieta gli ID del simulatore; da decidere se eccezione voluta (metodi
  di caricamento legacy/DCS) o residuo da spostare nell'adapter. Il controllo automatico
  (`Test_Session_Validation.py:162`) copre solo gli import `lupa/zipfile/minizip`. (Bozza J.)
- **CONVENZIONE-NEB (2026-09-25)**: decisione utente su `unseen_factor` modulato
  dall'efficienza di ricognizione (`UNSEEN_DETECTION_FACTOR = 0.5`,
  `RECON_EFFICIENCY_FOG_RELIEF = 0.5`) e aggregazione «massimo» [V ER:614+]: recuperata dal
  redattore H fuori dai temi del compito; da confermare come voce del Registro. Limiti dichiarati
  in 09_25:33-44 (bug `get_blocks_by_criteria` con `category='Military'`; nebbia «debole»).
- **D2 dwell, 3 valori non verificati** (Buk 9S18, Tor GlobalSecurity, 64N6E; GlobalSecurity
  risponde 403): restare [S] o chiedere le frasi all'utente. (Bozze F/A.)
- **FPS-117**: verifica della categoria esatta nell'editor DCS (solo utente) e discrepanza di
  portata 330 vs 461 km (due definizioni diverse; portata effettiva in DCS sconosciuta). (Bozza K.)
- **PDF Sabin «Modelling Time in Wargames»**: mai salvato nel repo; da ri-scaricare in `RAW/`
  (bucket 1, fonte primaria — NON in `RAW/web/` come scritto nel compito K) prima di un uso serio;
  con esso il trasferimento dei contenuti concettuali della memoria nel wiki
  (`wiki/entities/philip-sabin.md` stantia) e la riduzione dei file di memoria a rimandi
  (housekeeping previsto da `reference_wiki_llm_simulation`). (Bozza K.)
- **Decisioni F8 n. 22/25**: «da confermare» residuo in `Piano §5:434-435` benché riconfermate il
  2026-10-22 (`Proposta_F8:343`) [V]: chiarire in unione. (Bozza F.)
- **Anomalie dati 2026-09-24/26 non corrette** (09_24: Harpoon con righe contro carri, URK-5 fra i
  SAM navali, 9M331/9M37M fra gli ATGM, MERAD terrestre con missili SHORAD; 09_26: AJ/ASJ 37
  Viggen `gun_rounds` senza cannone): mai riversate; candidate alla segnalazione «22+ incoerenze
  dei registri» già pendente. (Bozza H.)
- Già noto in §14:533 (ripreso qui per completezza): decisioni non coperte dai blocchi A-K da
  raccogliere in unione — «confronti relativi» del 2026-11-19 (Stato §1) e Q-VP-1..6 della
  pulizia VA (in `Proposta_VA_Pulizia.md`).

## 3. Riferimenti `:riga` da riverificare in fase di unione

- Bozza D: «Istruzioni §15 `:605`» per il worktree — la riga vera è `:604`.
- Bozza E: «`10_15:50`» per le zone CAP è imprecisa (vedi §2).
- Bozza F: «`10_22:25`» per la riconferma delle decisioni 22/25: la fonte giusta è
  `Proposta_F8_Sessione_Campagna.md:343` [V]; 10_22 non le cita.
- Bozza J: `AIR_TARGET_CLASSES` citato a `Context.py:1951`, vera `:1957`; scostamenti di poche
  righe su citazioni vicine — regola generale: riverificare i `:riga` delle bozze quando si
  copiano nei documenti finali (come già fatto nei campioni).
- Bozza K: `Istruzioni §17:661` (fonte di Stato: `.claude/memory/MEMORY.md`) e `:675`
  (reference_permessi fra le «memorie chiave»), più `§0:25-26` e `§13:490-503`: da riscrivere con
  l'archiviazione della memoria (già previsto dal piano F5, §14 punto 4).
- Bozza E: la nota su `Aircraft_Loadouts.py` «Low Level Bomb Run» (Piano/F4) corrisponde oggi a un
  loadout A-20G: frase da non riportare come fosse A-10C.

## 4. Appunti per `Rapporti/F5_Proposte_AGENTS.md` (proposte, AGENTS.md non si tocca)

Dalla bozza I (con fonte):
- P1 interruttore temporaneo con criterio di rimozione scritto nella Proposta, niente test sulle
  combinazioni scartate (già pendente in Istruzioni §11 punto 4).
- P2 nessuna scrittura/commit nel repo mentre un esecutore lavora (memoria compresa).
- P3 un'affermazione sul codice è fatto solo se letta (`file:riga`) o eseguita; i numeri di
  test/confronto solo letti dall'ESITO.
- P4 acronimi con significato tra parentesi e glossario in testa alle Proposte.
- P5 verifica parziale per blocco (allineare il punto 4 del flusso esecutori di AGENTS.md:107).
- P6 deroga a modello/livello in riga dedicata e confermata, mai ereditata al passo successivo.

Dalla bozza J:
- motivo e pattern mixin per le classi base dei test (discovery che istanzia la base);
- i 4 logger dei test di combat score e `_all_loggers_mocked`; `patch(...).start()` quando il mock
  deve attraversare l'import; flag/menu dei `Test_*.py` NON generali (comando ufficiale `-m
  unittest`); convenzione PDF delle tabelle (matplotlib+PdfPages, RdYlGn); isolamento
  registri/`sys.modules` (patch.dict in setUpModule/tearDownModule, stub di classe, ordine
  d'import di `Scenario_Fixtures`); divieti core espliciti (`lupa/zipfile/minizip`,
  `timer.getTime()`/model time) oltre a `Test_Session_Validation.py:162`;
- criterio punteggi armi navali (accuracy × destroy_capacity; dc dalla resistenza del bersaglio,
  non dalla destinazione d'uso; ordine atteso `Soft > Armored > ship > Structure > Hard`) — NON
  documentato nel manuale [V grep]: candidato AGENTS o manuale.

Dalla bozza F/K:
- correzione di `AGENTS.md:37` su `confronto.log` (le righe CHANGED/NEW non ci sono: usare il
  confronto con `--against` della cattura o `--only`); NB: AGENTS.md dice anche che l'elenco
  completo è nel log: la parte utile del log è il riepilogo `compared N runs: K difference lines`;
- forma del comando permessi da uniformare (`oc debug agents`, Istruzioni §9.2:337).

Nota: il piano F5 prevede che le proposte vadano in `Rapporti/F5_Proposte_AGENTS.md` con le fonti;
AGENTS.md resta dell'utente e non si modifica.

## 5. Appunti operativi per l'unione (dedupliche e struttura)

- Dedupliche note: P1/R1-R4, Fase 5/6, Q1/Q3 compaiono in B, G (e H); A6 in G, H, A; convenzioni
  2026-09-26 (M-1..M-6) in G e H; motore 2026-09-23 in B/G/H; FP/BI/VA in A con richiami in F.
  Il Registro_Decisioni deve avere una voce sola per decisione, con la fonte più ricca e i
  rimandi.
- Sessioni oc-writer usate (modello effettivo [V da `oc session export`]:
  `deepseek-v4.1-flash#high` su `opencode-go` per tutte):
  A `ses_d8f7a286effe2L6p5kGonJB271` (sessione 2026-12-13: modello effettivo glm-5.3, NON quello
  previsto: v. §14), B `ses_d8f6675e5ffeWPXJIxivLFKL4b` (2026-12-13, deepseek-v4.1-flash#high),
  C `ses_d8af97a2cffeW308OiVeOrbyjm`, D `ses_d8ad25167ffdiDaquJGeOoTmfp`,
  E `ses_d8a67a439ffe8A8tks3g7LbzZx`, F `ses_d8a5538bbffed5dAKc8gXigtI1`,
  G `ses_d8a46c459ffeGqPK80OCOHwnC0`, H `ses_d8a2a3882ffe2pMSoRACbzu34q`,
  I `ses_d8a04cc28ffeWf5Nr4AWesHwez`, J `ses_d89eae675ffeojvFLMQWKisw5i`,
  K `ses_d89e0d918ffedVTTUturth4dWm` (2026-12-14). Nessun costo a consumo (Go); i costi delle
  bozze A/B (2026-12-13) sono da registrare in `Costi_Deleghe.md` in sede di commit finale.
- Copertura: le bozze A-K dichiarano una riga per file per ciascuno dei 105 file di memoria
  (104 tematici + `MEMORY.md` e `archivio_indice_dettagliato.md` come indici): in unione controllare
  che siano esattamente 105 righe, una per file, nomi esatti (`ls .claude/memory`).
- Prodotto finale previsto (§14 punto 4): `Registro_Decisioni.md` (NUOVO), Istruzioni §15/§17/§0/§13,
  `Rapporti/F5_Copertura_Memoria.md`, `Rapporti/F5_Proposte_AGENTS.md`; poi cancellare le bozze
  `F5_*`, UN SOLO commit dei soli file in `Analysis/Document/`, messaggio «F5: memoria di Claude
  riportata nei documenti (...)», niente push se non su richiesta.
- Prima del commit: decidere con l'utente i punti di §2 che implicano scelte (cleanup C2 se/come,
  `unitId`, CONVENZIONE-NEB come voce, testo stantio da pulire: Piano `:440-441`, intestazioni
  Proposte «in attesa», AGENTS.md `:37` via proposta).
