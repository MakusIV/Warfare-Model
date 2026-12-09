# Revisione VA_Pulizia — oc-reviewer

- **Agente / modello**: `oc-reviewer` / GLM-5.3
- **Branch esaminato**: `ai/oc-va-pulizia` (HEAD `f10d70ea`) · **base**: `analysis/dce-dcs-persistence`
  (HEAD `1aeafa05`, piano; ultimo commit di codice `1427a60e`, come da precondizione §4.0)
- **Piano**: `Analysis/Document/Proposta_VA_Pulizia.md` · **rapporto esaminato**:
  `Rapporti/Rapporto_VA_Pulizia_oc-developer.md` · **data revisione**: 2026-12-09

## 1. Giudizio in una riga

LAVORO FEDELE AL PIANO E VERIFICATO: nessun problema di codice trovato; i due scostamenti
dichiarati dal rapporto (§3.1 e §3.2) sono reali, sono difetti interni del piano, non
dell'esecuzione, e sono stati gestiti correttamente (istruzione primaria applicata alla lettera,
scostamento documentato, sostanza verificata per altra via). Numeri del rapporto tutti confermati.

## 2. Problemi trovati (ordinati per gravita')

### 2.1 (Media — decisione per l'orchestratore, non un difetto del codice) Incoerenza interna del piano §4.5.4

- **Dove**: `Proposta_VA_Pulizia.md:668` (controllo "0 occorrenze") vs i testi prescritti A1
  (`Engagement_Resolver.py:154`), C1 (`Test_Session_Scenarios_S34.py:9`), C9
  (`Scenario_Baseline.py:200`).
- **Scenario**: §4.5.4 chiede `grep -rn "VA_ENGAGEMENT_ALTITUDE_BAND" Code/` → 0 occorrenze, ma i
  testi A1/C1/C9 che il piano impone alla lettera conservano il nome come menzione storica
  ("l'interruttore ... e' stato eliminato con Proposta_VA_Pulizia.md"). Il grep dà **3 occorrenze**,
  tutte e sole quelle storiche prescritte dal piano stesso.
- **Verifica fatta**: letti i tre docstring nel codice (corrispondono parola per parola ai testi
  A1/C1/C9); cercato ogni uso funzionale del nome: 0 `patch.object`, 0 letture di costante, 0 test
  che la usano. `altitude_band` → 0 occorrenze in `Code/`; "VA spento/VA SPENTO" → 0 occorrenze.
- **Correzione suggerita**: nessuna modifica al codice. L'orchestratore dichiara assorbito lo
  scostamento (il controllo valido e' "0 occorrenze **funzionali**") oppure, se preferisce l'azzeramento
  totale del nome, lo chiede in un follow-up minimo (3 righe di docstring). La prima via e' coerente
  con lo scopo dichiarato del grep (completezza funzionale della rimozione).

### 2.2 (Media — difetto del piano, non dell'esecuzione) Il metodo di lettura delle righe `MISSING` di §4.5.3 non funziona

- **Dove**: `Proposta_VA_Pulizia.md:655` vs `Scenario_Baseline.py:1065` e `verifica.sh`.
- **Scenario**: `verifica.sh confronto` passa `--summary`; a `Scenario_Baseline.py:1065` il main
  stampa `summarize_differences(...)` INVECE delle righe dettagliate di `compare()` (le `MISSING`
  sono costruite solo a `:920`): il `grep -E '^(CHANGED|NEW|MISSING|ERROR)' .ai-run/confronto.log`
  prescritto dal piano non produce nulla. Il piano lo aveva pure anticipato al contrario
  ("le righe `MISSING` si leggono nel log", §4.5.3 nota).
- **Verifica fatta (indipendente da quella dell'esecutore)**: conteggio diretto delle chiavi nei
  JSON — baseline `scenario_baseline.json` **1239** chiavi `runs`, cattura
  `.ai-run/confronto_capture.json` **1223**; le 16 chiavi in più sono esattamente
  `S34-BAND/S34-BAND-{0..3}/{level,climb,descend,late_descend}_off` (16 nel baseline, 0 nella
  cattura); le 16 `_on` sono tutte presenti nella cattura e nell'elenco `UNCHANGED (1223)`; nessuna
  riga `CHANGED`/`NEW`/`ERROR`; `confronto.rc` = 1 (atteso fino alla fotografia nuova, Q-VP-5 (ii)).
  1239 − 1223 = 16 = righe di differenza: le differenze sono tutte e sole le `MISSING` attese.
- **Correzione suggerita**: nessuna modifica al codice. Se l'orchestratore vuole le righe esplicite
  (utile per la verifica del merge), lanci un confronto mirato senza `--summary` o con
  `--only 'S34-BAND'`; per il futuro, il piano-tipo dei lavori successivi non prescriva il grep sul
  log quando `verifica.sh` usa `--summary`.

### 2.3 (Bassa) Micro-deviazione non elencata nelle "scelte minori" del rapporto

- **Dove**: `Code/Dynamic_War_Manager/Source/Logic/Fire_Control.py:865-866` (A10).
- **Scenario**: il piano A10 diceva "seconda e terza riga invariate" dopo la sostituzione della
  prima riga del commento di `shot_spec_for`; l'esecutore ha anche tolto la parola orfana
  "acceso." dall'inizio della seconda riga (residuo della frase sostituita). Scelta obbligata dalla
  grammatica (lasciarla avrebbe prodotto un commento privo di senso), ma il rapporto §4 non la elenca.
- **Correzione suggerita**: nessuna; solo trasparenza. Eventuale nota nel rapporto.

### 2.4 (Informativa) I tempi citati dal rapporto non coincidono con gli ESITI attuali (log rigenerati dopo)

- **Dove**: `Rapporto_VA_Pulizia_oc-developer.md` §6 vs `.ai-run/suite.log` / `.ai-run/confronto.log`.
- **Scenario**: il rapporto (2026-12-08) cita `Ran 4987 tests in 615.306s` e `16 difference lines
  (516.8 s)`; i log presenti in `.ai-run/` sono stati rigenerati il 2026-12-09 (12:56–13:14,
  probabilmente dal passaggio QA: esiste il non tracciato `QA_VA_Pulizia_oc-qa.md`) e mostrano
  591.655 s e 506.0 s. **Tutti i numeri sostanziali coincidono**: `Ran 4987 tests`, `OK
  (skipped=7)`, `UNCHANGED (1223)`, `compared 1223 runs: 16 difference lines`, exit 1, S17 non
  fallito. I secondi sono rumore di macchina, non un'inesattezza del rapporto.
- **Correzione suggerita**: nessuna.

Nessun altro problema: il diff tocca esattamente i 5 file previsti più il rapporto; niente al di
fuori del piano; nessun interruttore estraneo toccato (`D5_DWELL_TIME`, `PD_EDGE_RECALIBRATION`,
F7/F8 intatti); nessun adapter toccato (core indifferente al simulatore); nessuna estrazione RNG
aggiunta/tolta/spostata (il diff del motore contiene solo rimozioni di rami morti e docstring);
nessuna costante nuova; la fotografia NON e' stata installata (`scenario_baseline.json` invariato
nel diff e nell'albero); le sonde storiche NON sono state toccate (Q-VP-4 (a) rispettata).

## 3. Aderenza al piano, punto per punto

Verificato sul diff `analysis/dce-dcs-persistence...ai/oc-va-pulizia`, file per file:

- **Blocco A (A1-A8, `Engagement_Resolver.py`)**: docstring del modulo riscritto col testo esatto
  di A1 (ultima frase "Nessuna estrazione nuova ne' spostata." senza "in nessuno dei due stati");
  costante e commento di 11 righe tolti con UNA sola riga vuota fra `D5_DWELL_TIME` e
  `# Domini di difesa aerea...` (A2); docstring `ShotSpec` 4 righe come A3; blocco `__init__` come
  A4 (commento riscritto, via `self.altitude_band`, resta `fire_control_knows_altitudes`);
  docstring `_call_fire_control` come A5; `_range_entry` come A6; `_band_of` corpo nuovo identico
  ad A7 (controllo "tre campi tutti None" conservato, chiave R-1 del piano rispettata);
  `_altitudes_at` come A8 (ramo morto e "a VA spento, " tolti, firma invariata).
- **Blocco A (A9-A12, `Fire_Control.py`)**: solo docstring/commenti, testi identici ai prescribed;
  nessuna riga eseguibile cambia.
- **Blocco B (B1-B6, `Test_Engagement_Resolver.py`)**: docstring classe come B1; `_run` senza
  `switch`/patch come B2; tolti `test_switch_is_on_by_default` e
  `test_off_band_ignored_three_args_and_no_altitudes` (B3); 10 chiamate senza `switch=True` (B4,
  conteggio verificato nel diff); costruttore diretto dedentato senza patch (B5, resta `with
  patch(_ER_LOGGER)`); docstring B6 aggiornata. Nessun residuo (`switch=`, `VA_ENGAGEMENT`,
  `altitude_band`: 0 occorrenze nel file).
- **Blocco C (C1-C10)**: docstring modulo/tabella/copertura come C1 (la scelta minore di lasciare
  "Nel piano" in coda alla riga 4 e' grammaticalmente corretta ed e' dichiarata in §4 del
  rapporto); via `import sys` e `ER_MODULE` (C2, nessun residuo nel file); `VARIANT_SPEC` 4 voci
  nella forma S35 e nell'ordine vincolante `level_on, climb_on, descend_on, late_descend_on` (C3);
  `run_variant` senza patch, corpo dedentato, spia invariata (C4); 5 test tolti come da elenco C5;
  `test_level_on_osa_fires_in_band` inserito subito dopo `test_climb_on_osa_never_fires` col testo
  e le asserzioni esatti di C6 (C6); "Acceso: " tolto dai 3 docstring superstiti (C7); sezione
  copertura come C8; docstring VA di `Scenario_Baseline.py` come C9; voce `UNITS` con i 4 nomi
  nell'ordine vincolante e commenti come C10 (le 16 chiavi `_on` della fotografia restano
  identiche: confermato dall'elenco `UNCHANGED`).
- **Struttura dei commit**: A+B insieme (`10fce653`, 3 file), poi C (`68187acc`, 2 file), poi i
  commit del rapporto — come da §4.1/§4.3. L'albero e' pulito (l'unico file non tracciato e' il
  rapporto QA, non dell'esecutore).

## 4. Veridicita' del rapporto dell'esecutore

| Dichiarazione (rapporto §6) | Verifica | Esito |
|---|---|---|
| `Ran 385 tests · OK` (Test_Engagement_Resolver) | rieseguito da me (`.direnv/python-3.12/bin/python3 -m unittest ...`) | ✓ `Ran 385 tests, OK` |
| `Ran 16 tests · OK` (Test_Session_Scenarios_S34) | rieseguito da me | ✓ `Ran 16 tests, OK` |
| Suite `Ran 4987 tests · OK (skipped=7)` | `.ai-run/suite.log` (righe 17308/17310) | ✓ (log del 2026-12-09, v. §2.4) |
| Confronto `UNCHANGED (1223)` · `compared 1223 runs: 16 difference lines` · exit 1 | `.ai-run/confronto.log:1187-1188`, `confronto.rc`=1 | ✓ |
| 16 `MISSING` = solo `S34-BAND/*/_off`, 0 CHANGED/NEW/ERROR | conteggio diretto sui JSON: baseline 1239 chiavi, cattura 1223, 16 `_off` solo nel baseline, 16 `_on` presenti | ✓ |
| grep §4.5.4: `VA_ENGAGEMENT_ALTITUDE_BAND` 3 occorrenze storiche; `altitude_band` 0; "VA spento" 0 | rieseguito | ✓ identico |
| `wc -l`: 4634 / 1217 / 4997 / 620 / 1076 | rieseguito | ✓ identico |
| `git diff --stat 1aeafa05 HEAD` (escluso rapporto): 5 file, +107/−193; per-file 44/17/24/66/149 | rieseguito | ✓ identico |
| Precondizioni §4.0 (commit `1427a60e`, 387/20 OK, grep nei 5 file) | commit verificato su base; i conteggi pre-lavoro non sono più riproducibili dai log (sovrascritti), ma sono coerenti con 385=387−2 e 16=20−5+1 | ✓ coerente |
| Fotografia NON installata; sonde NON toccate | diff (nessun file in `Test/baseline/` o `Rapporti/Sonde_*`) | ✓ |

Non ho trovato alcuna dichiarazione non verificata o inesatta.

## 5. Copertura dei test

Test richiesti dal piano: **tutti presenti e verdi** (verificati eseguendo i due moduli):
`Test_Engagement_Resolver` 385 (classe `TestEngagementAltitude` 13 = 15−2); `Test_Session_Scenarios_S34`
16 (`TestS34AltitudeBand` 5 = 9−5+1; FLOOR 3, NAVAL 4, CEIL 4 invariati); suite 4987 `OK (skipped=7)`.

- **Priorita' alta**: nessuna. I 7 test tolti sono l'oggetto stesso del lavoro (decisioni
  Q-VP-1=A e Q-VP-3=(a) dell'utente): provavano uno stato ("VA spenta") che il piano dichiara
  comportamento sbagliato e che non esiste più.
- **Priorita' media**: nessuna. Il test nuovo C6 non e' debole: asserisce salve non vuote per
  TUTTI e 4 i semi, quota relativa in [25, 5000] m e distanza 3D ≤ 10000 m + 1e-6 per ogni salva
  (non un semplice "non solleva eccezioni"). Il percorso `band=None` (quello che il test rimosso
  `test_off_band_ignored_three_args_and_no_altitudes` toccava indirettamente) resta coperto da
  `test_engagement_intervals_band` (`Test_Engagement_Resolver.py:2360-2361`) e dall'intero corpus
  pre-VA (centinaia di test con `ShotSpec` senza campi di quota), come previsto da R-1 del piano.
- **Priorita' bassa**: il confronto dello stream RNG `level_off`/`level_on`
  (`test_level_engagement_stream_is_unchanged_by_the_switch`, rimosso) non ha sostituto diretto;
  il piano lo dichiara privo di oggetto (§2.3: non esiste più uno stato alternativo da confrontare)
  e il determinismo resta coperto da `test_late_descend_on_is_reproducible`. Nota solo per la
  tracciabilita', non richiede azione.
- Le 4 esecuzioni `level_on` della fotografia ora sono lette da un test (C6), come da Q-VP-3 (a):
  la raccomandazione (b) del piano ("toglierli e basta") non e' stata seguita a buon diritto.

## 6. Cosa ho controllato e limiti della revisione

**Controllato direttamente**: diff completo dei 5 file contro la base (testo per testo contro A1-A12,
B1-B6, C1-C10); precondizione `git log -1 -- Code/` = `1427a60e` sulla base; conteggio occorrenze
dei tre grep di §4.5.4; `wc -l` dei 5 file; `git diff --stat`; struttura dei commit WIP;
esecuzione dei due moduli di test mirati (385 e 16, OK); lettura degli ESITI correnti in
`.ai-run/`; verifica indipendente delle 16 differenze per conteggio delle chiavi nei due JSON
(1239 vs 1223, `_off` 16/0, `_on` 16); assenza di residui (`sys`, `ER_MODULE`, `switch`, costante,
`altitude_band`) nei file toccati; assenza di modifiche fuori piano (sonde, fotografia, documenti
di stato, interruttori estranei, adapter); coerenza dei docstring riscritti con i testi prescritti;
meccanismo `--summary` citato dallo scostamento §3.2 (letto `Scenario_Baseline.py:900-941,
1023-1076`).

**Limiti**: non ho rieseguito la suite completa ne' il confronto con `verifica.sh` (i log
presenti, rigenerati oggi da un altro passaggio, li attestano gia'; avrei solo duplicato ~20 minuti
senza aggiungere informazione); i conteggi pre-lavoro del rapporto (387/20) e i suoi tempi in
secondi non sono più riproducibili (log sovrascritti) — verificati solo per coerenza interna; la
rottura attesa delle sonde storiche (`probe_va_par.py`, `probe_variants.py`, `probe_s34.py`) e'
dedotta dal diff (attributi/chiavi rimossi), non rieseguita, come nel piano; non ho letto il
rapporto `QA_VA_Pulizia_oc-qa.md` (compito di altro agente).

**Conclusioni per l'orchestratore**: il lavoro e' pronto per la verifica di merge; restano in
carico all'orchestratore le decisioni di §2.1 (menzioni storiche del nome: consigliato assorbire)
e §2.2 (eventuale confronto esplicito senza `--summary` per leggere le 16 righe `MISSING` prima del
merge), poi i passi già previsti dal piano §4.9 (fotografia nuova da 1223 installata solo
dall'utente, documenti di stato, note ai LEGGIMI delle sonde, manuale in blocco separato).
