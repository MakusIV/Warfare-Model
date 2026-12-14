# Rapporto F5 — Proposte di modifica ad AGENTS.md

Data: 2026-12-14 (ProArt, fase di unione della F5). Redattore: `oc-writer`.

**Scopo**: raccogliere in un unico documento le proposte di modifica a `AGENTS.md` emerse dalla F5 (bozze
`F5_I.md` §2, `F5_J.md` §3, `F5_F.md` §4, `F5_K.md` §3 e `F5_Note_Unione.md` §4). **`AGENTS.md` è dell'utente e non
si modifica**: ogni decisione e applicazione spetta all'utente. Le righe di `AGENTS.md` citate sono quelle lette il
2026-12-14 e vanno riverificate prima dell'applicazione. Le fonti (memoria di Claude o bozza F5) sono citate per
ogni proposta.

---

## 1. Proposte P1-P6 (da `F5_I.md` §2)

### P1 — Interruttore temporaneo con criterio di rimozione e niente test sulle combinazioni scartate

- **Fonte**: `feedback_interruttori_criterio.md:8-11`; già pendente in `Istruzioni_Orchestratore_LLM.md:461`
  (§11 punto 4: «scrivere questo criterio in `AGENTS.md` (decisione dell'utente)»).
- **Testo proposto** (dopo `AGENTS.md:45-46`, nella sezione «Regole tecniche vincolanti»):
  «Ogni regola nuova del motore nasce spenta (default = comportamento precedente) ed è dichiarata **temporanea**
  nella Proposta con il criterio di rimozione. Si tiene solo se lo stato precedente è un'**alternativa valida** (due
  modelli entrambi legittimi); si **elimina** se la regola nuova sostituisce una soluzione sbagliata o superata. La
  criticità dei dati (stime) non è un motivo per tenerlo. Niente test sulle combinazioni scartate; una rimozione per
  volta, con fotografia nuova decisa dall'utente.»
- **Perché**: combinazioni come FP spenta + D-5 accesa sono stati che nel modello voluto non dovrebbero esistere, ma
  costringono a descriverli, testarli e confrontarli (esempio: rilievo bloccante della revisione su FP-6); la
  fotografia e i test non devono trascinare stati che la logica scarta (`feedback_interruttori_criterio.md:9-10`).

### P2 — Non scrivere né committare nel repo mentre un esecutore lavora

- **Fonte**: `feedback_oc_blocchi_piccoli_verifica_parziale.md:21`; già regola dell'orchestratore in
  `Istruzioni_Orchestratore_LLM.md:72,418,611`.
- **Testo proposto** (sezione «Proprietà dei file» o flusso esecutori):
  «Mentre un esecutore lavora sul proprio branch, nessun altro agente modifica o committa file nel repo, nemmeno
  documenti o memoria: si aspetta la fine dell'esecuzione.»
- **Perché**: il 2026-11-11 un commit di memoria è caduto durante il sotto-blocco FP 1C (ordine dei commit ok,
  nessun danno, ma contro la regola); oggi il checkout è condiviso e l'esecutore ha un branch proprio
  (`feedback_oc_blocchi_piccoli_verifica_parziale.md:21`; `AGENTS.md:65,101`).

### P3 — Fatti sul codice solo se letti o eseguiti; numeri solo dall'ESITO

- **Fonte**: `feedback_presentazione_decisioni.md:14`; `feedback_model_effort_delegation.md:105-108`. Già in
  `Istruzioni_Orchestratore_LLM.md:426-428,480`; `AGENTS.md:34-35` copre solo i numeri dall'ESITO e `AGENTS.md:119`
  dichiarare i test eseguiti.
- **Testo proposto** (sezione «Regole tecniche vincolanti»):
  «Un'affermazione su un comportamento del codice è un fatto solo se il codice è stato letto (`file:riga`) o il
  comportamento è stato eseguito; altrimenti va dichiarata come deduzione. I numeri di test/confronto si riportano
  letti dall'ESITO, mai stimati.»
- **Perché**: 2026-11-07 affermazioni sul codice non lette; nelle prove F4 del 2026-12-07 due orchestratori su tre
  hanno dichiarato come fatti valori non eseguiti e sbagliati (`feedback_model_effort_delegation.md:104-108`;
  `Istruzioni_Orchestratore_LLM.md:427-428`).

### P4 — Acronimi con significato tra parentesi, glossario nelle Proposte, «scelta utente:»

- **Fonte**: `feedback_presentazione_decisioni.md:11-13`. Già per l'orchestratore in
  `Istruzioni_Orchestratore_LLM.md:471-479` (§12).
- **Testo proposto** (regole comuni per chi scrive documenti/rapporti/risposte):
  «Ogni sigla di progetto (DES, CPA, FP, BI, VA, SAM, ...) va accompagnata dal significato tra parentesi alla prima
  comparsa in ogni documento e risposta; un glossario va messo in testa a ogni Proposta. Le decisioni dell'utente si
  annotano accanto a "scelta utente:" nel documento della Proposta.»
- **Perché**: l'utente non conosce in dettaglio i moduli del DES (finestra, passaggio, candidato) e la memoria del
  glossario scritto a memoria del 2026-11-07 (`feedback_presentazione_decisioni.md:11-14`). La regola «decisioni una
  per volta» resta dell'orchestratore in `Istruzioni_Orchestratore_LLM.md:474-479`.

### P5 — Verifica parziale per blocco (allineamento del punto 4 del flusso esecutori)

- **Fonte**: `feedback_oc_blocchi_piccoli_verifica_parziale.md:8,12,17,22`; già in
  `Istruzioni_Orchestratore_LLM.md:239-241` (§6), mentre `AGENTS.md:107` dice solo «Esegui suite e confronto con
  `tools/ai/verifica.sh`».
- **Testo proposto** (punto 4 del flusso obbligatorio, `AGENTS.md:107`):
  «Nei lavori divisi in blocchi: per blocco esegui i test dei moduli toccati e vicini; suite e confronto completi
  solo a fine lavoro. Il confronto parziale `Scenario_Baseline --compare --only` è negato all'agente: lo esegue
  l'orchestratore.»
- **Perché**: le suite/confronto completi costano tempo (sulla VM osboxes ~40 minuti per giro) e il contesto cresce
  col lavoro; la verifica per blocco riduce costi e attese (`feedback_oc_blocchi_piccoli_verifica_parziale.md:8,12,22`).
  Nota: la memoria lascia alla decisione dell'utente il verdetto sul criterio (`:12,22`), `Istruzioni:239-241` lo dà
  come pratica corrente (`F5_I.md` §4).

### P6 — Deroga a modello/livello in riga dedicata e confermata

- **Fonte**: `feedback_model_effort_delegation.md:93-97`; modello assegnato dal livello in `AGENTS.md:68-73`.
- **Testo proposto** (regole comuni, sezione agenti OpenCode):
  «Ogni scostamento dal modello assegnato dal livello (o uso di un'alternativa con `-m`) va proposto in una riga
  dedicata `compito -> agente, modello, motivo` e confermato dall'utente; non va infilato in una domanda su altro né
  esteso al passo successivo senza nuova conferma.»
- **Perché**: G4a e G4b lanciati a effort high senza conferma esplicita (`feedback_model_effort_delegation.md:93-97`);
  `AGENTS.md:92-93` chiede la conferma del lancio, ma non vieta di ereditare lo scostamento.

---

## 2. Otto punti tecnici (da `F5_J.md` §3)

1. **Classi base dei test: motivo e pattern mixin.** In `AGENTS.md` c'è già il divieto di ereditare da
   `unittest.TestCase` (`AGENTS.md:51`, `Istruzioni` §7:258); manca il motivo (la discovery istanzia anche la base
   con `_CFG={}` vuoto → `KeyError`) e la forma concreta (classe base senza `TestCase`, sottoclasse con ereditarietà
   multipla `(_Base, unittest.TestCase)` e `_CFG` per configurazione). *Fonte:* `feedback_test_base_class.md:7-19`.
   *[V]:* esempio già presente in `Test_Air_Resources_Assigner.py:2055-2068` (docstring) e `:2185-2212`.
2. **Test: i 4 logger dei test di combat score e durata dei mock.** Per i test di combat score non basta il logger
   del modulo sotto test: mockare anche `Aircraft_Weapon_Data.logger` e `Aircraft_Loadouts.logger` (e
   `Ground_Weapon_Data.logger` nella catena): `Test_Aircraft_Data.py:79-82` definisce i quattro path e `:2294-2300`
   espone il context manager `_all_loggers_mocked()`. Quando il mock deve attraversare l'import o l'intero ciclo di
   vita del test, usare `p = patch(...); p.start()` (poi stop in `tearDown`) invece di `with patch(...)`.
   *Fonte:* `feedback_test_patterns.md:11-13, :17`. *[V]:* `Test_Aircraft_Data.py:79-82, :2294-2300`;
   `Test_Mobile.py:140-141` (patch avviato e tenuto); `Scenario_Fixtures.py:184-204` (`LOGGER_TARGETS`,
   `start_logger_patches`).
3. **Test: comando ufficiale `-m unittest` e flag/menu dei `Test_*.py`.** I file `Test_*.py` dei registri aprono un
   menu interattivo se lanciati direttamente e non tutti implementano `--tests-only`/`--tables-only` nonostante la
   docstring: verificato che mancano in `Test_Ship_Weapon_Data.py:1786-1787` (solo `_interactive_menu`),
   `Test_Aircraft_Weapon_Data.py:2757-2758` e `Test_Ground_Weapon_Data.py:1939-1940` [V], mentre ci sono in
   `Test_Aircraft_Data.py:3426-3434`, `Test_Ship_Data.py:1683-1691`, `Test_Aircraft_Loadouts.py:2644-2651`,
   `Test_Vehicle_Data.py:2322-2329`, `Test_Air_Resources_Assigner.py:2979-2986`; `Test_Mobile.py:2425-2431` ha solo
   `--tests-only`. Proposta: confermare il comando ufficiale
   `<python> -m unittest Code.Dynamic_War_Manager.Source.Test.Test_<Nome>` e aggiungere che i flag/menu dei singoli
   file non sono una regola generale (non fidarsi dei flag dichiarati nella docstring). *Fonte:*
   `feedback_test_patterns.md:14, :16`. *[V]:* righe citate; il manuale `09_Validazione.md` non documenta
   `--tests-only` (grep senza risultati).
4. **Test: convenzione PDF delle tabelle.** Convenzione già in uso: matplotlib + `PdfPages`, una pagina per
   categoria, heatmap `RdYlGn`; PDF generati solo dalle tabelle (`--tables-only` o menu), non dall'import.
   *Fonte:* `feedback_test_patterns.md:15`. *[V]:* `Test_Ship_Data.py:1368-1398, :1433`;
   `Test_Aircraft_Loadouts.py:1022-1081`; cartella d'uscita `out/` in `Istruzioni` §3:101. Proposta di riga breve in
   `AGENTS.md` (o nel manuale di validazione).
5. **Test: isolamento dei registri e residui del ciclo di import.** La memoria descrive due workaround per il ciclo
   `Aircraft/Vehicle/Ship`: stub di classe con `mock.__class__ = _Vehicle` + bypass del setter `Block.assets` con
   `_assets`, e pre-iniezione di moduli finti in `sys.modules`. Oggi il ciclo `Aircraft` non c'è più, ma i due
   pattern restano nel codice e vanno regolati: (a) **non** iniettare moduli finti in `sys.modules` a livello di
   modulo; usare `patch.dict(sys.modules, ...)` avviato in `setUpModule` e fermato in `tearDownModule` (es.
   `Test_Mobile.py:42-85`); (b) lo stub di classe va bene per i controlli sul nome nella gerarchia (`validate_class`
   usa i nomi della MRO: `Utility.py:950-955`) e per costruire mock (`Test_Military.py:19-24, :54-56`); il bypass di
   `Block.assets` con `_assets` salta la validazione `isinstance Asset` del setter (`Block.py:356-363`, uso a
   `Test_Military.py:241`); (c) con moduli registrati su percorsi doppi l'`assertIsInstance` può fallire: verificare
   il nome della classe (`Test_Mobile.py:36-38, :201`); (d) nei file che importano le classi reali mantenere l'ordine
   d'import di `Scenario_Fixtures.py:143-155` (`Military` prima delle classi di asset, commento "ciclo noto").
   *Fonte:* `feedback_circular_import_workaround.md:15-21`. *[V]:* righe citate.
6. **Core: elenco esplicito dei divieti nel codice del core.** `Istruzioni` §1:45-46 già vieta ID, stringhe di tipo,
   unità e funzioni DCS nel core; mancano in `AGENTS.md` e in `Istruzioni` i divieti di `lupa`/`zipfile`/`minizip` e
   di `timer.getTime()`/model time. Proposta: aggiungerli alla riga «Core indifferente al simulatore» di
   `AGENTS.md` (con fonte `feedback_core_simulator_agnostic.md:26-28`). *[V]:*
   `Test_Session_Validation.py:162` definisce `_FORBIDDEN_IMPORTS = ('lupa', 'zipfile', 'minizip')` e `:231` lo
   controlla; il controllo automatico copre solo quegli import, non gli ID nei dati.
7. **Punteggi delle armi navali (candidato AGENTS o manuale).** La regola «`score = accuracy × destroy_capacity`;
   `accuracy` = specializzazione dell'arma, `destroy_capacity` = fragilità del bersaglio se colpito (non la
   destinazione d'uso dell'arma); ordine atteso dai documenti: `Soft > Armored > ship > Structure > Hard`» sta in
   `project_ship_weapon_scoring.md:11-19` (è già in `Registro_Decisioni.md` §9 e §32 n. 8). Il manuale DES non
   contiene il criterio (grep: contiene solo la formula `accuracy × destroy_capacity` in
   `05_Strato2_Risolutore_Ingaggio.md:962, :1084, :1615, :2229`, `06_Strato3_Applicazione_Stato.md:52-60`,
   `11c_Atlante_Porte_Campagna.md:913`): candidato `AGENTS.md` o manuale. *[V]:* formula
   `Ship_Weapon_Data.py:932-966` (`score += accuracy * destroy_capacity` a `:963`); commenti d'ordine
   `:255, :333, :375, :492, :547, :602, :657, :716`; discrepanza non risolta del commento cannoni (`:492`:
   `Hard > Structure`; valori `_EFF_NAVAL_GUN_76MM` Hard dc 0.03 a `:500` > Structure dc 0.010 a `:503`), già
   segnalata in `F5_C.md:147-151` e `F5_Note_Unione.md` §1 n. 8.
8. **Nota sul residuo `unitId` nel core (da decidere).** Il vincolo core-agnostico vieta gli ID del simulatore, ma
   `unitId` è ancora letto in `Asset/Asset.py:410,580` e `Asset/Mobile.py:404,1921-1922` [V] (dict legacy/DCS nei
   metodi di caricamento). Da decidere: eccezione voluta per i metodi di caricamento legacy/DCS, oppure residuo da
   spostare nell'adapter. Il controllo automatico (`Test_Session_Validation.py:162`) copre solo gli import
   `lupa`/`zipfile`/`minizip`, non gli ID nei dati. *Fonte:* `feedback_core_simulator_agnostic.md:26-28`;
   `F5_J.md` §5; `F5_Note_Unione.md` §1 n. 11 e §2.

---

## 3. Correzione di `AGENTS.md:37` su `confronto.log`

- **Testo attuale (`AGENTS.md:37`)**: «L'ESITO del confronto mostra solo il riepilogo (righe accorciate): l'elenco
  completo delle esecuzioni identiche/cambiate/nuove e' in `.ai-run/confronto.log` (cercalo con
  `grep -E '^(CHANGED|NEW)'`).»
- **Contraddizione verificata**: `tools/ai/verifica.sh:49` passa `--quiet --summary` al confronto; il riepilogo di
  `summarize_differences` (`Code/Dynamic_War_Manager/Source/Test/Scenario_Baseline.py:992-1018`) elenca solo le
  chiavi in comune, non le righe `NEW`/`MISSING`, e `.ai-run/confronto.log` contiene solo il riepilogo (righe
  `UNCHANGED (N)` e `compared N runs: K difference lines`), **non** righe `CHANGED`/`NEW`. Lo confermano le memorie
  `project_session_2026_10_29_difetto26_summary.md:19` e `project_session_2026_11_07_summary.md:186`, e
  `F5_F.md` §4 / `F5_K.md` §3 / `F5_Note_Unione.md` §1 n. 12.
- **Testo proposto** (sostituisce la frase di `AGENTS.md:37`): «L'ESITO del confronto mostra solo il riepilogo
  (`compared N runs: K difference lines`; il log `.ai-run/confronto.log` contiene il riepilogo, non l'elenco delle
  righe `CHANGED`/`NEW`). Per i nomi delle esecuzioni nuove o mancanti confrontare le chiavi di
  `.ai-run/confronto_capture.json` con la fotografia (`Test/baseline/scenario_baseline.json`) oppure usare
  `Scenario_Baseline --compare --only` (lo esegue l'orchestratore).»
- **Fonte**: `F5_F.md` §4 (contraddizione `.ai-run/confronto.log` e `CHANGED`/`NEW`, con `[V]` su
  `tools/ai/verifica.sh:49` e `Scenario_Baseline.py:992-1018`); `F5_K.md` §3; `F5_Note_Unione.md` §1 n. 12, §4.
  `AGENTS.md` non si tocca qui.

---

## 4. Comando dei permessi: uniformare alla forma del documento corrente

- **Problema**: la memoria (`reference_permessi_agenti_push.md:22`) cita `opencode debug agent <nome>` e la riporta
  come «già in AGENTS.md»; in `AGENTS.md` non compare nessun comando `debug` [V grep], mentre
  `Istruzioni_Orchestratore_LLM.md` §9.2:337 riporta `oc debug agents` (JSON, plurale e forma breve).
- **Proposta**: nell'eventuale riga di `AGENTS.md` o di `Istruzioni` §17 usare la forma del documento corrente
  `oc debug agents` (JSON), senza ricopiare la forma vecchia della memoria. *Fonte:* `F5_K.md` §3;
  `F5_Note_Unione.md` §1 n. 23, §4; `reference_permessi_agenti_push.md:22`.

---

## 5. Riepilogo dei punti che richiedono una decisione dell'utente

- P1-P6: testo e opportunità delle aggiunte a `AGENTS.md`.
- Punto 5: nota tecnica «verifica parziale per blocco» (P5) allineata a `AGENTS.md:107`, con il limite che la
  memoria lasciava alla decisione dell'utente.
- Punto 7: destinazione del criterio dei punteggi delle armi navali (`AGENTS.md` o manuale DES), da abbinare alla
  discrepanza aperta `Hard`/`Structure` dei cannoni navali (`Ship_Weapon_Data.py:492` contro `:500-503`).
- Punto 8: residuo `unitId` nel core (`Asset/Asset.py:410,580`, `Asset/Mobile.py:404,1921-1922`): eccezione voluta
  o spostamento nell'adapter.
- Correzione di `AGENTS.md:37` (§3) e forma del comando permessi (§4).
