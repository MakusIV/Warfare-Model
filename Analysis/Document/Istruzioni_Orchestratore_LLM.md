# Istruzioni per l'orchestratore LLM di Warfare-Model

> **Istantanea del 2026-12-04** (ProArt, branch `analysis/dce-dcs-persistence`, HEAD `ce16b117`). Scritta dalla
> sessione principale Claude Code (Opus 5.5) su richiesta dell'utente, per consentire a un orchestratore LLM, Claude o
> non-Claude, di capire il progetto e riprenderne la gestione. Le sezioni 1-13 descrivono regole e struttura, che
> cambiano di rado. La **sezione 14 (stato attuale)** invecchia in pochi giorni: prima di agire va riscontrata con
> `git log`, con `Stato_Progetto_DES.md` e con la memoria (§13).
>
> Gerarchia delle fonti, in caso di conflitto: **istruzioni dell'utente nella conversazione** > `AGENTS.md` >
> `CLAUDE.md` (per Claude Code) > questo documento > memoria. Questo documento non sostituisce `AGENTS.md`: lo riassume e
> lo completa con il "come si lavora" che finora stava solo nella memoria di Claude.
>
> **Aggiornamento F4 (2026-12-07, ProArt)**: niente agenti Claude come alternative (§9.1, §9.3, §10); regola del
> branch `ai/oc-*` dal branch di lavoro (§10.3); attese di `verifica.sh` con una sola chiamata lunga (§6).
>
> **Aggiornamento F3 (2026-12-06, ProArt)**: OpenCode 2 e l'agente `oc-orchestratore` (§9.2) possono fare da
> orchestratore: `oc` nel repo lo apre di default. Aggiornati §9.2-§9.4, §10.3-§10.4, §13, §14 (in testa), §15.

---

## 0. Ordine di lettura per chi riprende

1. Questo documento, per intero.
2. `AGENTS.md` (regole comuni a tutti gli agenti) e `CLAUDE.md` (regole della sola sessione Claude Code).
3. `Analysis/Document/Stato_Progetto_DES.md` (stato per l'utente: interruttori, decisioni aperte, tarature).
4. `Analysis/Document/Registro_Decisioni.md` in **consultazione mirata** (grep sul tema o sul codice della
   decisione, es. `grep -i "c2"`) quando serve una decisione storica, **non** in lettura completa all'avvio
   (decisione dell'utente del 2026-12-16: il Registro e' ~846 righe e cresce).
5. `git status`, `git log --oneline -15`, `git branch -a`: lo stato reale prevale su qualsiasi documento.
6. Solo quando servono: il manuale del motore (`Analysis/Document/Manuale_Motore_DES/Manuale_Motore_DES.md`, indice) e
   la Proposta in corso.

La memoria di Claude (`.claude/memory/`, 105 file) è un **archivio in sola lettura dal 2026-12-13**: si può
consultare come fonte storica, ma il suo contenuto ancora utile è stato riportato nel `Registro_Decisioni.md` e
in questo documento (F5, 2026-12-14); le fonti dello stato sono §14, `Stato_Progetto_DES.md` e
`Registro_Decisioni.md`, non più la memoria.

---

## 1. Il progetto

- **Che cos'è**: un gestore di campagna dinamica per simulatori di volo da PC, primo fra tutti **DCS World** (Eagle
  Dynamics). **Uso ludico**: il modello è volutamente semplificato, con stime dichiarate e nessuna taratura su dati
  reali. Non è adatto a un uso professionale. I nomi di aerei, armi e sistemi (AGM-65, 9M33, S-300PS, CV-59...) sono
  quelli dei moduli del simulatore.
- **Cuore attuale del lavoro**: il **motore DES** (*discrete event simulation*, simulazione a eventi discreti) che
  risolve le **sessioni virtuali**, cioè i turni della campagna giocati senza simulatore. Il motore riceve un ordine di
  sessione (`SessionOrder`) e restituisce un esito (`SessionOutcome`). Lo stesso contratto vale per una sessione giocata
  in DCS, ma l'adattatore DCS e il chiamante di produzione del ciclo di campagna **non esistono ancora**.
- **Vincolo architetturale portante**: il core è **indifferente al simulatore**. Se si cancella l'adapter DCS, la
  campagna deve girare con sole sessioni sintetiche. Nel core non entrano mai ID, stringhe di tipo, unità o funzioni di
  DCS; la rappresentazione DCS appartiene all'adapter.
- **Repo**: pubblico su GitHub (`git@github.com:MakusIV/Warfare-Model.git`), usato da più macchine sincronizzate con git
  (§5). Lingua di lavoro: **italiano** (documenti, messaggi, commit). Commenti e docstring seguono lo stile e la lingua
  del codice circostante.
- **L'utente** decide il design, le accensioni delle regole, le fotografie nuove, i push e le spese. Non conosce in
  dettaglio i moduli interni del DES: le decisioni vanno spiegate (§12).

---

## 2. Il ruolo dell'orchestratore (il "regista")

L'orchestratore è la **sessione principale**: dialoga con l'utente, smista il lavoro agli agenti, verifica, integra,
tiene aggiornati stato e memoria. Di norma **non** scrive codice di produzione né piani lunghi: li delega.

**Cosa fa**
- Trasforma una richiesta dell'utente in un compito per l'agente giusto (§9) e lo propone in **una riga**:
  `compito -> agente, modello, motivo`. **Attende la conferma** prima di ogni lancio.
- Presenta all'utente le decisioni aperte di una Proposta **una per volta** (§12) e le registra.
- Prepara le deleghe (commit del piano, branch `ai/<agente>-<tema>`), lancia o fa lanciare gli agenti.
- **Verifica di persona** il lavoro di ogni agente prima di integrarlo (§10.4): mai fidarsi del solo rapporto.
- Fa i merge nel branch di lavoro, aggiorna documenti di stato e memoria, committa. **Propone `git push` a ogni
  commit e lo esegue solo dopo conferma esplicita dell'utente in chat** (ORCH-PUSH, 2026-12-17).

**Cosa non fa**
- Non installa mai una fotografia nuova (`Test/baseline/scenario_baseline.json`): la installa **solo l'utente**.
- Non prende decisioni di design al posto dell'utente; non accende o spegne regole senza decisione.
- Non modifica il working tree mentre un esecutore lavora (nemmeno la memoria: i file della memoria sono nel repo).
- Non lavora in un git worktree (§7).
- Se un agente viene fermato da un blocco del fornitore del modello (§9.5), **non completa lui il lavoro
  dell'agente**: riferisce all'utente e propone come proseguire.
- Non modifica `AGENTS.md`, `.opencode/`, `opencode.json`, `.githooks/`, `tools/ai/` se l'utente non lo chiede.

---

## 3. Mappa del repository

Root: `/home/marco/Sviluppo/Warfare-Model` (stesso percorso su tutte le macchine).

| Percorso | Contenuto |
|---|---|
| `AGENTS.md` | regole comuni a tutti gli agenti (dell'utente; sola lettura per gli agenti) |
| `CLAUDE.md` | regole della sola sessione Claude Code (importa `AGENTS.md`) |
| `Code/Dynamic_War_Manager/Source/` | codice Python del core (sotto) |
| `Code/Dynamic_War_Manager/Source/Test/` | test `unittest` (88 file), fabbrica di scenari, strumento di non regressione |
| `Code/Dynamic_War_Manager/Source/Test/baseline/scenario_baseline.json` | **la fotografia** di non regressione (oggi 1203 esecuzioni, commit `402da00b`) |
| `Code/Persistence/Source/` | lettura/scrittura delle missioni DCS (`DCS_Data_Management.py`, `DCS_Mission_Dictionary.py`...): materiale da adapter, fuori dal core |
| `Analysis/Document/` | documenti di progetto: Proposte, stato, piano, rapporti, ricerche (sotto) |
| `Analysis/Document/Manuale_Motore_DES/` | manuale del motore DES, atlante dei diagrammi, guida concettuale |
| `Analysis/WIKI_LLM_SIMULATION/` | wiki concettuale (teoria della simulazione bellica); `RAW/` = fonti, con conversioni `<nome>_pdf2md/` |
| `Analysis/DCE Files/`, `Analysis/Modules/`, `Analysis/UML/` | analisi di DCE (progetto LUA di riferimento), moduli, diagrammi UML |
| `.claude/` | memoria di Claude (`memory/`), agenti Claude (`agents/`), hook (`hooks/`), `settings.json` |
| `.opencode/agents/`, `.opencode/commands/`, `opencode.json` | agenti e comandi OpenCode, permessi |
| `.githooks/` | `pre-commit`, `commit-msg` (attivi solo per gli agenti non-Claude, §8) |
| `tools/ai/verifica.sh` | **unico** modo ufficiale di eseguire suite e confronto (§6) |
| `.ai-run/` | log, catture, uscite delle sonde (ignorata da git) |
| `out/` | PDF di tabelle generate dai test dei registri |
| `venv/`, `.direnv/` | ambienti Python per macchina (§5) |

### 3.1 Il codice del core (`Code/Dynamic_War_Manager/Source/`)

| Pacchetto | Moduli principali | Ruolo |
|---|---|---|
| `Logic/` | `Session_Simulator.py` (orchestratore della sessione, interruttori F7/F8), `Contact_Scheduler.py` (contatti analitici CPA/TCPA, intervalli in sfera e in fascia), `Engagement_Resolver.py` (catena dello scontro, regole D-5, VA, Pd al bordo), `Fire_Control.py` (scelta dell'arma, fascia di quota), `Damage_Model.py`, `Fuel_Model.py`, `Readiness.py`, `Area_Fire.py`, `Weapon_Delivery.py`, `Session_Campaign.py`, `Session_Validator.py`, `Mission_Adapter.py`, `Route_Adapter.py`; pianificatori `Air_Route_Manager.py`, `Ground_Route_Manager.py`, `Air_Resources_Assigner.py`; valutazioni `Tactical_Evaluation.py`, `Strategical_Evaluation.py`, `Tactical_Analysis.py`, `Meteo_Analysis.py` | logica del motore DES e pianificatori |
| `Asset/` | registri: `Aircraft_Data.py`, `Aircraft_Weapon_Data.py`, `Aircraft_Loadouts.py`, `Aircraft_Rwr_Data.py`, `Ground_Weapon_Data.py`, `Ship_Data.py`, `Ship_Weapon_Data.py`, `Vehicle_Data.py`, `Weapon_Stores.py`; classi `Asset.py`, `Mobile.py`, `Aircraft.py`, `Vehicle.py`, `Ship.py`, `Structure.py` | dati di aerei, armi, veicoli, navi (nomi dei moduli DCS) |
| `Command/` | `Mission_Types.py`, `Session_Types.py` (contratto `SessionOrder`/`SessionOutcome`), `Campaign_Types.py`, `Command_Types.py`, `Attack_Types.py` | tipi di dominio |
| `Context/` | `Campaign_State.py`, `Region.py`, `Coalition.py`, `Doctrine.py`, `Combat_Power_Estimation.py`, `Air_Defense_Efficacy.py`, `Reaction_Profile.py`, `Target_Status_History.py`, `Logistic_Lines.py` | stato di campagna e contesto (`Rinomina_Campaign_State.py`: **non cancellare**) |
| `Block/` | `Block.py`, `Military.py`, `Production.py`, `Storage.py`, `Transport.py`, `Urban.py` | blocchi territoriali |
| `DataType/` | `Route.py`, `Edge.py`, `Waypoint.py`, `Sphere.py`, `Cylinder.py`, `Volume.py`, `Threat.py`... | tipi geometrici e di rotta (modello di rotta unico) |
| `Utility/` | `Session_Rng.py` (**l'unico RNG ammesso nel DES**), `LoggerClass.py`, `Utility.py` | supporto |

### 3.2 I test (`Code/Dynamic_War_Manager/Source/Test/`)

- `Test_<Modulo>.py`: test unitari per modulo. Suite completa oggi: **4993 test** su `analysis/dce-dcs-persistence`
  (OK, 7 saltati; dopo il merge di S34 copertura quota del 2026-12-06).
- `Scenario_Fixtures.py`: fabbrica di scenari, fire control "di test" per ruolo (`SHOTS`, armi fittizie `test:sam`,
  `test:aaa`, `test:aam`, righe ~804-813, senza portate né fasce) e fire control dei registri reali.
- `Test_Session_Scenarios_S*.py`: batteria di scenari **S1-S36**. Ogni scenario è diviso in **unità** (es.
  `S34-BAND`), con **varianti** e **semi** dell'RNG di sessione; ogni combinazione è un'**esecuzione** della fotografia.
- `Scenario_Baseline.py`: strumento di non regressione. Elenco `UNITS` (ordine di esecuzione; le cinque unità S36
  devono restare **in coda**: `Test_Session_Scenarios_S36.py:853-857`), cattura e confronto (§6).
- Descrizione completa: manuale, capitolo `09_Validazione.md` (§8.1 fabbrica, §8.4 batteria S1-S36, §8.7 fotografia,
  §8.14 S32-S36).

### 3.3 I documenti (`Analysis/Document/`)

| Documento | Che cos'è | Chi lo scrive |
|---|---|---|
| `Proposta_*.md` (34 oggi) | **piani di intervento**: problema, alternative, decisioni aperte, piano eseguibile, esito atteso, spesso il diff completo in appendice. Sono il **contratto** dell'esecutore | `oc-planner` |
| `Stato_Progetto_DES.md` | stato per l'utente: interruttori, decisioni aperte, tarature, documentazione residua | sessione principale |
| `Piano_Implementazione_Missione.md` | piano storico per fasi F0-F9 dell'entità Missione; **§5 = registro di avanzamento** (una riga per lavoro chiuso) | sessione principale |
| `F4_Differenze_Scenari.md` | registro delle differenze della fotografia, una sezione per lavoro (es. "BI accesa", "VA") | sessione principale |
| `Rapporti/Rapporto_<tema>_<agente>.md` | rapporto dell'esecutore, da `Rapporti/TEMPLATE.md` | l'esecutore |
| `Rapporti/Revisione_*`, `Rapporti/Diagnosi_*` | revisioni e diagnosi | `oc-reviewer`, `oc-debugger` |
| `Rapporti/*_Esecuzioni_Cambiate.md`, `*_Esecuzioni_Nuove.md` | analisi delle esecuzioni cambiate prima di una fotografia nuova | planner o sessione principale |
| `Rapporti/Sonde_<tema>/` | script di sonda (uscite in `.ai-run/`) | planner |
| `Rapporti/Costi_Deleghe.md` | registro dei costi reali delle deleghe OpenCode | sessione principale |
| `Bozze/` | bozze (`oc-writer`), ricerche web `Bozze/Ricerca_*_oc-researcher.md` | `oc-writer`, `oc-researcher` |
| `Ricerca_*.md`, `Registro_Dwell_Stimati.md` | ricerche di dati, registro delle stime | vari |
| `Manuale_Motore_DES/` | manuale in capitoli `02`-`11c`, indice `Manuale_Motore_DES.md`, `Guida_Concettuale_DES*.md`, `Archivio/` | da decidere con l'utente (fino al 2026-12-04 `des-manual-writer`, Claude, non più usato) |

Il manuale porta **note di aggiornamento datate in testa** ai file. I riferimenti `file:riga` sono verificati solo
nelle sezioni toccate da ogni aggiornamento: altrove si cerca il simbolo per nome.

---

## 4. Il motore DES in breve (per orientarsi)

- **Sessione virtuale**: una finestra di tempo in cui missioni aeree, difese terrestri e navali, sensori e bersagli
  interagiscono. Il motore usa una coda di eventi; i contatti si calcolano analiticamente (punto e tempo di massimo
  avvicinamento, CPA/TCPA, ed entrate/uscite da sfere e fasce di quota) invece che a passi di tempo.
- **Catena dello scontro**: rilevamento (sensori, probabilità di scoperta Pd, permanenza nel volume) → decisione di tiro
  (fire control: scelta dell'arma; risolutore: istante di lancio, rinvii) → salve → danni → carburante, prontezza,
  esito della missione.
- **Riproducibilità**: ogni estrazione casuale passa dall'RNG di sessione (`Utility/Session_Rng.py`); l'ordine delle
  estrazioni fa parte del comportamento. Per questo una modifica innocua può cambiare molte esecuzioni della fotografia.
- **Regole nuove dietro interruttore**: costanti booleane di modulo (es. `Engagement_Resolver.VA_ENGAGEMENT_ALTITUDE_BAND`)
  il cui default riproduce il comportamento precedente. Ciclo di vita in §11. Stato degli interruttori: `Stato_Progetto_DES.md` §2.
- **Fotografia** (*baseline*): per ogni esecuzione di scenario, una forma deterministica dell'esito. Il confronto dice
  quali esecuzioni sono **identiche**, **cambiate** (CHANGED), **nuove** (NEW) o **mancanti** (MISSING). Ogni Proposta
  dichiara l'esito atteso del confronto; uno scostamento è un motivo di fermata.
- **Stime dichiarate**: quasi tutti i numeri del modello (portate, Pd, dwell, soglie) sono stime. Nel codice e nei
  rapporti ogni stima è dichiarata come tale; le etichette dei documenti sono **[V]** verificato, **[M]** misurato,
  **[S]** stima, **[I]** inferito, **[D]** decisione dell'utente.

Per i dettagli: manuale, capitoli 03 (contratto delle porte), 04 (scheduler e contatti), 05 (risolutore d'ingaggio),
06 (applicazione dello stato), 07 (orchestratore `Session_Simulator`, tabella degli interruttori in §6.21), 09
(validazione), 10 (limiti, estensioni, divergenze manuale/codice in §9.6).

---

## 5. Ambiente e macchine

| Macchina | Uso | Python |
|---|---|---|
| **ProArt P16** (WSL2, Ubuntu, hostname `ProArtMarco`) | macchina principale, con GPU | direnv: `.direnv/python-3.12/bin/python3` (il `venv/` del repo su questa macchina è **rotto**: non usarlo) |
| **VM osboxes** (Ubuntu nativo, senza GPU) | seconda macchina di sviluppo | `python3` di sistema (3.10.12): **niente** `venv/` né `.direnv/` |
| **Game_PC** (RTX 3090, in LAN, acceso su richiesta) | solo modelli locali (Ollama, per `oc-helper`) e conversioni PDF (`lan-tools`/pdf2md) | non è una macchina di sviluppo |

- `tools/ai/verifica.sh` sceglie da solo l'interprete (direnv > venv funzionante > python3 di sistema) e lo stampa
  nell'ESITO. Per un singolo test, dalla root: `<python> -m unittest Code.Dynamic_War_Manager.Source.Test.Test_<Nome>`.
- **Sincronizzazione**: tutto passa da git. Fine sessione = commit (e push su richiesta); inizio sessione sull'altra
  macchina = `git pull`. L'hook `SessionStart` di Claude (`.claude/hooks/check_git_sync.sh`) fa `git fetch` e segnala
  se il branch è indietro, senza mai fare pull.
- **Hook git**: su ogni macchina `git config core.hooksPath .githooks` (verifica: `git config --get core.hooksPath` →
  `.githooks`).
- **Branch di lavoro**: `analysis/dce-dcs-persistence` (424 commit avanti a `main`, fermo al 2026-09-18). Gli
  esecutori lavorano su branch `ai/oc-<tema>`, creati dal branch di lavoro attuale (§10.3), poi si fa il merge nel
  branch di lavoro (i branch `ai/des-<tema>` degli agenti Claude sono storia). Il merge su `main` non è mai stato chiesto: non proporlo di iniziativa.
- **Repo collegato** `~/Sviluppo/ai-multimodel` (dell'utente; non modificarlo senza ok): lanciatori in `bin/` (`oc`,
  `claude-local`, `claude-or`, `claude-alt`, installati in `~/.local/bin/`), guida `docs/Guida_Uso_Agenti.md`, piano
  `docs/Piano_Implementazione_Multi-LLM.md`, valutazione dei ruoli `docs/Valutazione_Ruoli_DeepSeek.md`, script dei
  prezzi `scripts/prezzi_fornitori.py`, registro delle prove `registro_pilota.md`.

---

## 6. Verifiche: suite, confronto, sonde

**Sempre con `tools/ai/verifica.sh`**, in background, **mai suite e confronto in parallelo tra loro**. `start` avvia e
ritorna subito; `wait <secondi>` non avvia nulla, attende la fine fino a quel limite (predefinito 100) e stampa
l'`ESITO`, oppure `IN CORSO` allo scadere. L'intestazione dello script spiega azioni, uscite e attese.

```
bash tools/ai/verifica.sh suite start        bash tools/ai/verifica.sh suite wait 3600
bash tools/ai/verifica.sh confronto start    bash tools/ai/verifica.sh confronto wait 3600
bash tools/ai/verifica.sh <job> status       (come wait, senza attendere)
```

- **Attese (F4, §4.6 punto 3 del piano OpenCode)**: una sola chiamata `wait 3600` per lavoro, con il parametro
  `timeout` dello strumento bash a `3900000`. Ogni chiamata rimanda al modello tutto il contesto: nel pilota V5
  13 `wait` brevi dell'orchestratore e 6 dello sviluppatore sono costati milioni di token letti dalla cache.
  OpenCode 2 non interrompe un comando scaduto: lo sposta in background e notifica la fine (non rilanciarlo).
  3600 è un tetto, non una durata: `wait` ritorna appena il lavoro finisce, e il margine serve alle macchine lente
  (VM osboxes, suite ~21 minuti).
  OpenCode 1.x (VM osboxes, limite di 10 minuti): `wait 540` con `timeout` `600000`. A mano: `wait 3600`.
- Tempi: suite ~10 minuti sul ProArt (616 s il 2026-12-04), confronto ~9 (517 s il 2026-12-06); sulla VM suite
  ~21 minuti e confronto ~17.
- Log in `.ai-run/suite.log` e `.ai-run/confronto.log`. L'ESITO del confronto mostra solo il riepilogo: l'elenco
  completo si legge con `grep -E '^(CHANGED|NEW|MISSING)' .ai-run/confronto.log`.
- **Riportare sempre i numeri letti dall'ESITO** (`Ran N tests`, `OK`/`FAILED`, `compared N runs`), mai stimati.
- Il confronto **non installa mai** la fotografia. Una fotografia nuova si cattura e si installa **solo per mano
  dell'utente**, dopo che ha letto le esecuzioni cambiate o nuove.

**Strumento diretto** (per sonde e confronti parziali; non sostituisce `verifica.sh` per le verifiche ufficiali):

```
<python> -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline --capture out.json
<python> -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline --compare Code/Dynamic_War_Manager/Source/Test/baseline/scenario_baseline.json
<python> -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline --compare <json> --only 'S34'
<python> -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline --compare <a.json> --against <b.json> [--summary] [--ignore postures|actual_etas|fuel_events]
```

- **Sonde veloci**: un processo per unità di scenario (`multiprocessing` fork; esempi in
  `Rapporti/Sonde_BI_Accensione/`, `Rapporti/Sonde_S34_Copertura/`). Sulla VM la cattura scende da ~17 a ~10 minuti.
- **Verifica parziale per blocco** (lavori lunghi): solo i moduli di test toccati e vicini, e il confronto `--only`
  sugli scenari vicini; suite e confronto completi solo a fine lavoro. `oc-developer` **non** può lanciare
  `Scenario_Baseline --compare --only`: il confronto parziale lo fa la sessione principale.

---

## 7. Regole tecniche vincolanti (da `AGENTS.md`)

- **Mai lavorare in un git worktree**: import assoluti + PYTHONPATH fanno eseguire ai test il codice del checkout
  principale, con esiti falsi. Se uno strumento crea un worktree (es. un agente "remoto" che ripiega in locale), fermarsi
  e controllare `git worktree list`.
- Import sempre con il percorso completo: `from Code.Dynamic_War_Manager.Source.X.Y import Z`.
- **Determinismo**: nel DES solo l'RNG di sessione, mai il modulo `random` globale; non cambiare l'ordine delle
  estrazioni se il piano non lo dice.
- Ogni regola nuova del motore sta dietro un interruttore con default = comportamento precedente.
- Core indifferente al simulatore (§1).
- **Mai spacciare valori inventati per dati tarati**: ogni costante stimata è dichiarata come stima, nel codice
  (commento) e nel rapporto. Precisazione dell'utente (2026-12-04): la regola riguarda le **armi e i sistemi reali**;
  i valori delle armi fittizie di test (`test:*`) possono essere inventati, purché dichiarati come valori fittizi di test.
- Test: le classi base condivise **non** ereditano da `unittest.TestCase`; il logger si mocka come negli altri test,
  es. `patch("Code.Dynamic_War_Manager.Source.Asset.XXX.logger", MagicMock())`.
- Agenti esecutori: niente `git push`, `git stash`, `git reset --hard`, switch di altri branch, `git config`,
  installazione di pacchetti, `git add -A` (si aggiungono i file per nome: nella root ci sono cartelle non tracciate
  dell'utente, es. `Analysis/WIKI_LLM_SIMULATION/RAW/...`).

---

## 8. Proprietà dei file (chi scrive cosa)

| File | Scrive | Gli altri |
|---|---|---|
| `.claude/` (memoria, agenti, hook), `CLAUDE.md` | solo Claude Code con modello Claude | leggono se il compito lo cita |
| `AGENTS.md`, `.opencode/`, `opencode.json`, `.githooks/`, `tools/ai/` | l'utente (o Claude su sua richiesta) | sola lettura |
| `Analysis/Document/Proposta_*.md` | l'agente che pianifica | sola lettura: è il contratto |
| `Analysis/Document/Registro_Decisioni.md` | **l'orchestratore**, dopo ogni decisione dell'utente in sessione (con data e codice, es. `Q-S34C-4`) | sola lettura: è lo storico delle decisioni (decisione dell'utente del 2026-12-16) |
| `Analysis/Document/Rapporti/` | ogni agente il proprio file | — |
| `Analysis/Document/Bozze/` | `oc-writer`; `Bozze/Ricerca_*_oc-researcher.md` solo `oc-researcher` | — |
| `Analysis/Document/Manuale_Motore_DES/` | da decidere con l'utente (prima `des-manual-writer`, non più usato) | sola lettura |
| codice e test | l'esecutore, **solo sul proprio branch** | — |
| stato del progetto (Stato, Piano §5, F4, memoria), merge | **solo la sessione principale**, dopo la verifica | un esecutore scrive "fatto" solo nel proprio rapporto |

Applicazione tecnica per gli agenti non-Claude: `opencode.json` nega la scrittura dei file riservati e i comandi
pericolosi; l'hook `pre-commit` (attivo quando `MULTILLM_AGENT` è impostata, cioè sotto `oc`, `claude-local`,
`claude-or`) rifiuta i commit fuori da `ai/*` o sui file riservati; `commit-msg` aggiunge il trailer `AI-Agent:`. Gli
agenti Claude (`des-*`, storia) avevano questi limiti **solo come istruzione** nel testo (il `des-manual-writer` ha usato
`sed -i` e script Python contro l'istruzione, il 2026-12-04).

---

## 9. Agenti, modelli e comandi

### 9.1 Agenti Claude Code (`.claude/agents/`): **storia, non più usati**

Dal 2026-12-05 in Warfare-Model non si usano modelli Claude (decisione dell'utente: i controlli di sicurezza di
Anthropic bloccano i nomi di armi reali anche in un gioco, §9.5; piano `ai-multimodel/docs/Piano_OpenCode_Harness.md`).
**Non proporli come alternative**: il livello più alto (L4) è un frontier non-Anthropic su
OpenRouter, sempre su scelta dell'utente: **GPT-6.1 Terra** (`openrouter/openai/gpt-6.1-terra`), **GPT-6.2 Sol**
(`openrouter/openai/gpt-6.2-sol`, al massimo 3 turni) per i compiti più complessi; GLM-5.4 su Go solo se la riserva
della settimana ha margine (scelta dell'utente del 2026-12-07, dopo la prova di tolleranza). La tabella resta come storia.

| Agente | Compito | Modello in uso (deroga dal 2026-12-03, §9.5) |
|---|---|---|
| `des-planner` | analisi e **Proposta** con piano eseguibile senza altre decisioni; può eseguire sonde; non tocca il codice | Opus 5.5 high |
| `des-developer` | esegue una Proposta approvata su `ai/des-<tema>`, test, `verifica.sh`, rapporto, commit sul branch | Opus 5.5 high |
| `des-manual-writer` | manuale DES e guida concettuale (solo `Manuale_Motore_DES/`) | Opus 5.5 medium |


### 9.2 Agenti OpenCode (`.opencode/agents/`; abbonamento OpenCode Go, crediti OpenRouter o modello locale)

I modelli li assegna il **livello** scelto al lancio (`.opencode/livelli/<livello>.json`), non il file dell'agente:
`oc` = `oc --livello go` (abbonamento Go, costo fisso, riserva condivisa), `oc --livello or` (OpenRouter, a consumo, con
il routing per costo). La tabella completa, con chi scrive cosa, è in `AGENTS.md`.

| Agente | `oc` (Go) | `oc --livello or` | Comando |
|---|---|---|---|
| `oc-orchestratore` (primary, predefinito) | GLM-5.3 low | GLM-5.3 low | `oc` nel repo |
| `oc-explorer` | DeepSeek V4.1 Flash low | V4.1 Flash low | `/esplora <domanda>` |
| `oc-planner` | Qwen4 Max high | DeepSeek V4 Pro 0813 high | `/piano <richiesta>` |
| `oc-developer` | GLM-5.3 high | DeepSeek V4 Pro 0813 high | `/esegui <Proposta>` |
| `oc-qa` | DeepSeek V4 Pro high | GLM-5.3 high | `/qa <branch> <Proposta>` |
| `oc-reviewer` | Qwen4 Max high | GLM-5.3 high | `/rivedi <branch> <Proposta>` |
| `oc-debugger` | DeepSeek V4 Pro high | V4 Pro 0813 high | `/diagnosi <sintomo>` |
| `oc-writer` | DeepSeek V4.1 Flash high | V4.1 Flash high | `/bozza <tema>` |
| `oc-researcher` | DeepSeek V4.1 Flash high | V4.1 Flash high | `/ricerca <tema e compito>` |
| `oc-helper` | Qwen3.8 27B locale su Game_PC | idem | — |

- L'**utente** lancia gli agenti in un terminale nel repo (TUI `oc` e poi il comando, oppure
  `oc run --command <comando> <argomenti>`); l'orchestratore OpenCode li lancia come **sotto-agenti** (ogni lancio
  chiede l'approvazione nella TUI, tranne `oc-explorer`). Un sotto-agente lavora in background: l'orchestratore
  riceve l'esito quando finisce e non deve controllarlo a intervalli.
- Per un altro modello: `oc run --agent <agente> -m <provider/modello> "<compito>"`, oppure
  `oc run --command <comando> -m <provider/modello> <argomenti>` (`oc` espande il comando: `-m` prevale). Il modello
  deve stare negli ammessi (`ai-multimodel/opencode/livelli/ammessi.txt` e `.opencode/livelli/ammessi.txt`).
- Su Go i modelli DeepSeek richiedono la regione **Global** nella console di OpenCode (Privacy → Regions): con "Europa e
  USA" Go li rifiuta con un errore 400 (trovato il 2026-12-06).
- Revisione, QA e diagnosi non cambiano il working tree.
- `oc-helper` non è disponibile durante una conversione pdf2md su Game_PC (errore 503 "Pc_GAME occupato").
- OpenCode **2.4.5** sul ProArt (dal 2026-12-06); la VM osboxes resta su 1.x fino alla F7 del piano
  `ai-multimodel/docs/Piano_OpenCode_Harness.md`: lì i livelli e i nuovi agenti non sono ancora verificati.
- Modelli e permessi effettivi, a costo zero: `oc debug agents` (JSON).
- `oc-ui-developer` (agente globale) è disattivato nel progetto; gli agenti OpenCode non leggono
  `Analysis/WIKI_LLM_SIMULATION/RAW/`.

### 9.3 Tabella dei ruoli (primario / alternative; nessun modello Claude, §9.1)

| Ruolo | Primario | Alternative |
|---|---|---|
| regista (orchestratore) | `oc-orchestratore` GLM-5.3 low (Go) | GPT-6 Luna low (Go, `-m opencode-go/gpt-6-luna#low`, famiglia diversa); Hy4 (Go) con riserva. MiniMax M3 escluso (prove del 2026-12-07, piano §4.8) |
| planner difficile | `oc-planner` GLM-5.4 su Go (`-m opencode-go/glm-5.4#high`, solo su decisione dell'utente) | Qwen4 Max high (Go); L4 su OpenRouter su decisione dell'utente (GPT-6.1 Terra; GPT-6.2 Sol se più complesso) |
| planner normale | `oc-planner` Qwen4 Max (Go) | V4 Pro (Go o OpenRouter), MiniMax M4 |
| developer difficile (RNG, interruttori, zone grigie) | `oc-developer` GLM-5.3 high (Go) | V4 Pro 0813 (OpenRouter); GLM-5.4 (Go, su decisione dell'utente) |
| developer normale (piano preciso, diff in appendice) | `oc-developer` GLM-5.3 high (Go) | V4 Pro; MiMo-V2.6-Pro (da provare) |
| QA (completezza) | `oc-qa` V4 Pro (Go) se il developer è GLM | GLM-5.3 se il developer è DeepSeek |
| revisore | `oc-reviewer` Qwen4 Max (Go), famiglia diversa dall'esecutore | GLM-5.3 se l'esecutore era DeepSeek |
| debugger | `oc-debugger` V4 Pro | GLM-5.4 (Go, su decisione), Qwen4 Max |
| writer | `oc-writer` V4.1 Flash (bozze) | `oc-helper`; il manuale si decide con l'utente |
| ricerca di dati | `oc-researcher` V4.1 Flash | gratuiti di Zen, solo dati pubblici |
| esplorazione del codice | `oc-explorer` V4.1 Flash | GLM-5.3-Flash, MiMo-V2.6-Flash |
| lavoro meccanico | `oc-helper` locale | V4.1 Flash (Game_PC spento) |

### 9.4 Costi (deleghe OpenCode)

- **Go** (livello predefinito): costo fisso; conta la **riserva** condivisa da tutti i modelli Go, letta sul cruscotto
  della console di OpenCode prima e dopo la delega (pesi rispetto a GLM-5.3 nel piano, §2.3). Nel registro: fonte
  "Go" e riserva consumata in %.
- **OpenRouter**: fanno fede **solo** i costi di OpenRouter (Logs/Sessions, CSV di Activity): `oc stats` e
  `oc session export` sono stime. Registro: `Rapporti/Costi_Deleghe.md` (data, delega, modello, fornitore, richieste, costo reale, note).
- `bin/oc` sceglie il fornitore più economico sul mix reale di token (`scripts/prezzi_fornitori.py`, file locale
  `~/.local/share/opencode/routing.local.json`, rigenerato ogni 30 minuti). I prezzi dei fornitori cambiano anche
  nell'arco della giornata.
- A ogni delega: dal CSV si calcola il mix reale del modello principale e si lancia
  `python3 ~/Sviluppo/ai-multimodel/scripts/prezzi_fornitori.py --mostra --mix <non_cache>,<cache>,<output>`; si riferisce
  all'utente solo se la testa della graduatoria cambia.
- Ordini di grandezza misurati: un blocco di esecuzione di `oc-developer` 0,2-0,5 $; un lavoro intero diviso in blocchi
  1,2-1,9 $; una revisione GLM 0,4-0,6 $; una ricerca web su V4.1 Flash ~0,03 $. Il costo cresce col contesto
  accumulato: blocchi piccoli e sessioni nuove per blocco.

### 9.5 Blocchi dei controlli di sicurezza dei modelli Anthropic (stato al 2026-12-04)

Storia: è il motivo per cui Warfare-Model non usa più modelli Claude (§9.1). La regola qui sotto vale solo per una
sessione Claude aperta nel repo per manutenzione su richiesta dell'utente.

- Il 2026-12-03 i controlli di sicurezza (`[general_harms]`, falsi positivi: il progetto è un gioco) hanno fermato
  subagenti su Sonnet 5.5 e Fable 5.2 e la sessione principale su Sonnet; su Opus 5.5 gli stessi compiti erano passati.
  L'utente ha inviato un `/feedback` (testo nella memoria `feedback_subagenti_opus_safeguards.md`).
- Il **2026-12-04** è stato bloccato anche **`des-developer` su Opus 5.5** (request ID `req_011ChgY3PoaaViEuFVprymLi`) a
  metà esecuzione. Lo stesso giorno planner e manual-writer su Opus erano andati a buon fine.
- Regola: dopo un blocco, l'orchestratore riferisce all'utente (messaggio e request ID), verifica che cosa l'agente ha
  lasciato (`git status`, `git diff`, processi, `verifica.sh <job> status`), **non completa lui il lavoro** e propone:
  rilancio, passaggio a un agente OpenCode con compito mirato, o pausa per il `/feedback`.
- L'utente ha detto che, se i blocchi persistono, rivaluterà l'intero sistema basato su Anthropic: questo documento
  esiste anche per quel caso.

---

## 10. Ciclo di lavoro standard

### 10.1 Dalla richiesta alla Proposta
1. Capire la richiesta; se tocca il motore, serve una Proposta. Proporre `compito -> agente, modello, motivo` e
   attendere conferma.
2. Il compito del planner contiene: contesto (commit, Proposte precedenti, decisioni già prese), che cosa coprire, che
   cosa non toccare, i vincoli del §7, la richiesta di distinguere [M]/[V]/[S], le decisioni aperte numerate, un piano a
   blocchi piccoli con verifica per blocco, conteggio dei test atteso, esito atteso del confronto e, se possibile, il
   diff completo in appendice verificato con `git apply --check`.
3. Al ritorno: controllare di persona le affermazioni principali sul codice (righe citate, valori dei registri, vincoli
   di test), `git apply --check` dell'appendice, `git diff -- Code` vuoto, nessun processo rimasto attivo.

### 10.2 Decisioni
4. Presentare le decisioni **una per volta** (§12) e registrarle subito in memoria (o dove deciso, §13).
5. Commit della Proposta (e delle sonde) nel branch di lavoro, con le decisioni nel messaggio di commit.

### 10.3 Delega dell'esecuzione
6. `git switch -c ai/oc-<tema>` **dal branch di lavoro attuale** (controllo con `git branch --show-current` prima),
   mai da un branch `ai/*` vecchio o da un WIP: un lavoro già iniziato altrove si porta dentro dopo, con `git merge`
   e la conferma dell'utente. Subito dopo, `.opencode/agents/oc-orchestratore.md` deve esistere: se manca, il branch è
   anteriore alla configurazione degli agenti (pilota V5 del 2026-12-06: la sessione è caduta su Build e
   l'esecutore ha preso il modello del vecchio `.md`). Anche `oc` si ferma all'avvio su un branch così.
7. L'utente lancia `/esegui <Proposta>`, oppure l'orchestratore lancia `oc-developer` come sotto-agente dopo la
   conferma; il compito contiene decisioni prese, branch, verifiche ed esito attesi, regole di fermata, file da non
   toccare, rapporto, commit senza `git add -A`, niente push/merge/stash.
8. Durante l'esecuzione la sessione principale **non tocca il working tree** (memoria compresa).

### 10.4 Verifica prima di integrare (mai fidarsi del solo rapporto)
- `git log --format='%h %s%n%(trailers:key=AI-Agent)' <base>..<branch>`, `git diff --stat <base>..<branch>`,
  `git status`, `git stash list` vuota.
- Diff del codice confrontato con l'appendice della Proposta (righe `+`/`-` identiche) o comunque letto: almeno il
  codice nuovo principale.
- Suite e confronto **rieseguiti** con `verifica.sh` e confrontati con l'esito atteso della Proposta.
- Un comportamento del codice (valore restituito, ramo eseguito) è [V] solo se l'hai eseguito; letto nel codice è
  una deduzione ([I]). Nelle prove F4 del 2026-12-07 due orchestratori su tre hanno dichiarato come fatti valori che
  non avevano eseguito, e sbagliati.
- Nessun file riservato toccato.
- Completezza: rapporto di `oc-qa` (`/qa <branch> <Proposta>`); per i lavori non banali anche `oc-reviewer`.
- Solo OpenCode: modello effettivo della sessione (`oc session list`, `oc session export <id>` → campo `model` dei
  messaggi, da riportare nel messaggio di merge); fornitore e quantizzazione reali dal CSV di Activity di OpenRouter (`provider_name`); costo e
  qualità in `Rapporti/Costi_Deleghe.md`.

### 10.5 Integrazione e chiusura
9. Merge nel branch di lavoro (messaggio: Proposta, agente e modello effettivo).
10. Se il confronto ha esecuzioni nuove o cambiate: rapporto delle esecuzioni (`Rapporti/<tema>_Esecuzioni_*.md`) e
    **fotografia nuova installata dall'utente**.
11. Documenti di stato (sessione principale): `Stato_Progetto_DES.md` (§1-§3), `F4_Differenze_Scenari.md` (sezione del
    lavoro), `Piano_Implementazione_Missione.md` §5 (una riga).
12. Manuale: i punti indicati dalla Proposta (di solito §4.8 o simile) si annotano nelle prossime attività (§14);
    chi aggiorna il manuale si decide con l'utente (niente agenti Claude). Al ritorno di una delega: verifica a
    campione delle righe citate e del diff, poi commit.
13. Memoria aggiornata (§13), commit. `git push`: **proposto a ogni commit, eseguito solo dopo conferma esplicita
    dell'utente in chat** (ORCH-PUSH, 2026-12-17); senza conferma, il push resta a carico dell'utente.

Lavori paralleli: sono sicuri se gli agenti scrivono file diversi (es. planner e manual-writer insieme), mai due
esecuzioni di suite o confronto contemporanee, mai un agente che scrive mentre un esecutore lavora sullo stesso albero.

---

## 11. Interruttori: criterio e ciclo di vita

1. **Nascita**: la regola nuova entra spenta (default = comportamento precedente); scenari di prova con varianti
   `_on`/`_off` che forzano lo stato.
2. **Accensione**: Proposta di accensione, sonda delle esecuzioni cambiate, decisione dell'utente, fotografia nuova se
   cambia qualcosa (es. BI 2026-12-01, VA 2026-12-03).
3. **Pulizia**: l'interruttore si **tiene** solo se lo stato precedente è un'**alternativa valida** (due modelli entrambi
   legittimi); si **elimina** se la regola nuova sostituisce una soluzione sbagliata o superata. La criticità dei dati
   (stime) non è un motivo per tenerlo. La pulizia toglie la costante, i rami morti e le varianti `_off`, con fotografia
   nuova decisa dall'utente. Una rimozione per volta.
4. Pendente: scrivere questo criterio in `AGENTS.md` (decisione dell'utente).

Interruttori oggi (`Stato_Progetto_DES.md` §2): `D5_DWELL_TIME`, `PD_EDGE_RECALIBRATION`,
`F7_WEAPON_POLICY`, `F7_TARGET_RULES`, `F7_AREA_FIRE`, `F8_IN_PROGRESS`: tutti accesi. FP, L1, BI e VA non hanno più
interruttore.

---

## 12. Comunicazione con l'utente

- **Italiano**, frasi chiare, niente gergo interno non spiegato. Ogni sigla (DES, CPA, FP, BI, VA, SAM...) con il
  significato **tra parentesi** alla prima comparsa di ogni risposta e di ogni documento; un glossario in testa a ogni
  Proposta.
- **Decisioni una per volta**. Per ciascuna: che cosa si decide e perché conta, i ruoli in gioco (lanciatore,
  bersaglio, intercettore, osservatore), un **esempio concreto**, opzioni con pro e contro, **una raccomandazione**
  motivata rispetto alla regola voluta dall'utente (non rispetto alla comodità della fotografia). L'utente può anche
  scrivere le scelte nella Proposta accanto a "scelta utente:" (leggerle con grep).
- Spiegare i termini del DES: "finestra" = finestra di contatto; "passaggio" = intervallo nel volume proprio;
  "candidato" = occasione di tiro dell'osservatore contro un bersaglio (non il bersaglio).
- **Mai affermare fatti sul codice non letti**; distinguere ciò che si è verificato da ciò che dichiara un agente.
  Riferire i numeri letti, mai stimati. Se qualcosa è fallito o non è stato eseguito, dirlo.
- Quando l'utente corregge un principio (es. le armi fittizie, §7), accettare la correzione, aggiornare la
  raccomandazione e registrarlo.
- Proposte di delega in una riga `compito -> agente, modello, motivo`, con conferma esplicita.

---

## 13. Stato e memoria

- **Memoria di Claude**: `.claude/memory/` (nel repo, collegata con un symlink a
  `~/.claude/projects/-home-marco-Sviluppo-Warfare-Model/memory/`). 105 file (`MEMORY.md` e
  `archivio_indice_dettagliato.md` sono indici). **Archivio in SOLA LETTURA dal 2026-12-13**: nessun agente la
  scrive più. Con la F5 (2026-12-14) il contenuto ancora utile è stato riportato nei documenti del repo:
  le decisioni in `Registro_Decisioni.md`, le lezioni nel §15, i riferimenti dei `reference_*` nel §17; la
  copertura dell'archivio è in `Rapporti/Rapporto_F5_Copertura_Memoria_oc-writer.md`.
- **Regola vigente** (`CLAUDE.md`, storica): la memoria la scriveva solo una sessione Claude Code con modello
  Claude; le sessioni con backend non-Claude l'avevano disattivata. Oggi non la scrive nessuno: punti di
  ripresa e decisioni stanno nei documenti del repo (decisione [D] del piano OpenCode, §3.5, confermata dalla
  F5): la **§14 di questo documento** (ripresa, prossime attività), `Stato_Progetto_DES.md` (interruttori,
  decisioni, pendenti) e `Registro_Decisioni.md` (storico delle decisioni). Fuori da un branch `ai/*` l'hook
  `pre-commit` lascia committare all'orchestratore solo file in `Analysis/Document/`.
- Il **Registro_Decisioni.md lo aggiorna l'orchestratore** dopo ogni decisione dell'utente in sessione, con data e
  codice (decisione dell'utente del 2026-12-16); i file riservati (`AGENTS.md`, `opencode.json`, `.opencode/`,
  `.githooks/`, `tools/ai/`) si modificano solo per mano dell'utente, sul testo esatto proposto dall'orchestratore.
- Che cosa si registra a ogni passo: decisioni dell'utente (con data e codice della decisione, es. `Q-S34C-4 = no`),
  commit e merge, esiti verificati (suite, confronto), che cosa non è stato verificato, prossime attività in ordine,
  lezioni sul modo di lavorare (con il perché).
- Non si registra ciò che git o i documenti già contengono, né il contenuto restituito da servizi esterni.
- Le note di ripresa hanno sempre la **data assoluta** e la **macchina**; quelle superate si marcano "(superata)".

---

## 14. Stato attuale (2026-12-14, ProArt, F5 fase di unione completata) e prossime attività

### RIPRESA (2026-12-17, ProArt) — file riservati APPLICATI, push proposto con conferma

**File riservati: tutto applicato e verificato [V, 2026-12-17]**
- `AGENTS.md:60` e `.opencode/agents/oc-orchestratore.md` (permesso `Registro_Decisioni.md` e nota della
  consultazione mirata): modifiche del 2026-12-16 applicate dall'utente.
- **Push (decisione ORCH-PUSH, 2026-12-17, Registro §29)**: l'orchestratore propone `git push` a ogni commit e
  lo esegue solo dopo conferma esplicita dell'utente in chat; permessi bash del solo agente orchestratore a
  `ask` (`:53,70`), testo nuovo a `:139-142`; i due `deny` in `opencode.json:24,35` restano per gli altri
  agenti. **Appurato [V, 2026-12-17]**: l'`ask` del file agente prevale sul `deny` di progetto; primo push
  eseguito (`d86168eb..e8452e62`). Le modifiche riservate e i documenti di stato sono stati committati
  dall'utente in `e8452e62` (i documenti ORCH-REG/ORCH-PUSH erano in staging: il messaggio del commit non li
  menziona, dizione incompleta accettata). Il file non tracciato `Analysis/Document/Untitled 1.odt` va ignorato
  (decisione dell'utente 2026-12-17).

**PROBLEMA RIENTRATO (nota per l'utente, 2026-12-17):** la riapertura di una sessione precedente NON avviene con
`oc-orchestratore` (OpenCode Go, GLM-5.3 low) ma con **DeepSeek V4 Pro 0813** (OpenRouter). Per riprendere il
lavoro: chiudere questa sessione e aprirne una nuova con `oc` nel repo (apre di default `oc-orchestratore` sul
livello go), poi verificare `git branch --show-current` → `analysis/dce-dcs-persistence` e la presenza di
`.opencode/agents/oc-orchestratore.md`.

La F5 è chiusa: unione committata (messaggio «F5: memoria di Claude riportata nei documenti...», `5323a7af`) e
**passo 3 lato Claude fatto il 2026-12-15/16 dall'utente** [V, commit `4c883ffd`: `CLAUDE.md` ridotto a un rimando
ad `AGENTS.md` con la nota di memoria in sola lettura dal 2026-12-13; ramo 1 commit avanti su origin, push
dell'utente]. Le bozze `Bozze/F5_A.md`..`F5_K.md` + `F5_Note_Unione.md` RESTANO in `Bozze/` perché Registro,
rapporti e §15 le citano come fonte. La memoria di Claude è archivio in sola lettura dal 2026-12-13.

**Decisioni sull'orchestrazione prese il 2026-12-16** (per rendere autosufficiente il contesto OpenCode):
(i) `Registro_Decisioni.md` lo aggiorna l'orchestratore dopo ogni decisione dell'utente, con data e codice;
(ii) i file riservati (`AGENTS.md`, `opencode.json`, `.opencode/`, `.githooks/`) si modificano solo per mano
dell'utente, sul testo esatto proposto dall'orchestratore; (iii) il Registro si legge in consultazione mirata
per tema, non completo a ogni avvio. Per (i) restano da applicare, a mano dell'utente: la riga nella tabella di
proprietà di `AGENTS.md`, il permesso di scrittura e la riga di avvio nel file dell'orchestratore
(`.opencode/agents/oc-orchestratore.md`).

**Restano aperte (una per volta, decisioni dell'utente; i dettagli sono in Stato §3):**
1. **cleanup C2** (approvato il 2026-09-17, mai eseguito [V]): se/come/quando eseguirlo (Stato §3 n. 12);
2. **`unitId` residuo nel core** [V]: eccezione voluta (caricamento legacy/DCS) o da spostare nell'adapter
   (Stato §3 n. 15);
3. **CONVENZIONE-NEB** come voce del Registro: marcata [D da confermare] (Stato §3 n. 16);
4. **testi stantii** (Stato §3 n. 21): `Piano:440-441`, intestazioni «in attesa» di tre Proposte,
   «Low Level Bomb Run» nel Piano/F4; con loro eventualmente la correzione `AGENTS.md:37` su `confronto.log`
   già proposta in `Rapporti/Rapporto_F5_Proposte_AGENTS_oc-writer.md` (AGENTS.md si tocca solo su tua
   decisione).


**Fatto e pushato**
- **Pilota S34 copertura quota COMPLETATO e MERGIATO** (2026-12-06, merge nel branch di lavoro
  `analysis/dce-dcs-persistence`): tre unita' di test con armi reali (S34-FLOOR/NAVAL/CEIL, 36 esecuzioni NEW)
  che chiudono i buchi di prova della VA, da `Proposta_Scenari_S34_Copertura_Quota.md` (decisioni Q-S34C-1..6).
  Codice nel WIP `8b969e93` (Appendice A applicata da `des-developer` Opus, interrotto dai safeguards il
  2026-12-04); completamento (confronto, rapporto `Rapporto_S34_Copertura_Quota_oc-developer.md`, commit
  `fc04f411`) da `oc-developer` GLM-5.3 high (Go); QA di completezza doppia (`QA_S34_Copertura_Quota_oc-qa.md`
  GLM-5.3 low, fuori tabella ruoli perche' la TUI era aperta senza livello, e `QA_S34_Copertura_Quota_oc-qa_v4pro.md`
  DeepSeek V4 Pro high, verifica indipendente), entrambe COMPLETO. Verifica del principale: suite `Ran 4993
  OK (skipped=7)` e confronto `UNCHANGED (1203)` + `compared 1239 runs: 36 difference lines` (36 NEW nelle
  tre unita', 0 CHANGED, 0 MISSING) **rieseguiti di persona** prima del merge. Documenti aggiornati
  (Stato §1-§2, F4 sezione "S34 copertura quota", Piano §5 riga, Costi_Deleghe).
- **Fotografia nuova da 1239** installata dall'utente il 2026-12-07 (`1427a60e`); confronto di conferma
  `compared 1239 runs: IDENTICAL` (518,4 s, exit code 0). Il manuale NON e' stato aggiornato (decisione dell'utente
  2026-12-06: in Warfare-Model non si usano agenti Claude; il manuale si decide dopo).
- **Pulizia dell'interruttore VA COMPLETATA E MERGIATA** (2026-12-09, merge `82e1d6a2` nel branch di lavoro,
  `Proposta_VA_Pulizia.md`, decisioni Q-VP-1..6 dell'utente): costante e rami morti eliminati dal risolutore,
  varianti `_off` di S34-BAND tolte (UNITS solo `_on`), 7 test tolti e 1 nuovo (`test_level_on_osa_fires_in_band`).
  Esecuzione `oc-developer` GLM-5.3 high (Go); QA `oc-qa` DeepSeek V4 Pro high COMPLETO (rieseguiti da lui: suite
  `Ran 4987 OK (skipped=7)`, confronto `UNCHANGED (1223)` con le 16 MISSING attese); revisione `oc-reviewer`
  GLM-5.3 high senza problemi di codice. Le 3 menzioni storiche del nome restano nei docstring (scostamento §4.5.4
  del piano assorbito con decisione dell'utente). **Fotografia nuova da 1223** installata dall'utente il 2026-12-09
  (`699bce46`); confronto di conferma `IDENTICAL` (1223).

**Lezioni del pilota** (F4-V5): verificare il modello effettivo della sessione DELL'ESEUTTORE con
`oc session export` (il campo `model` va letto dalla sessione del sotto-agente, non dalla propria di
wrapping); un QA lanciato da una TUI aperta senza livello (`opencode` invece di `oc`) gira sul modello
di default effort low, non quello della tabella: controllare sempre il modello prima di fidarsi del
rapporto; il confronto parziale `Scenario_Baseline --compare --against` e' negato agli agenti: il
comando del piano va dato alla sessione principale.

**Prossime attività, in ordine** (proporre e attendere conferma per ciascuna)
1. ~~Fotografia nuova da 1239~~: **fatta** il 2026-12-07 dall'utente, confronto di conferma `IDENTICAL` (1239).
2. **Ritocchi segnalati** dal manual-writer: in `09_Validazione.md` `TestAirDefenceTargetRule` 12 → 9 e
   `Test_Engagement_Resolver.py` 376 → 382 test definiti; commento stantio a `Engagement_Resolver.py:1928`
   ("Oggi c'e' solo la SFERA"). Da eseguire con agenti OpenCode quando si decide il manuale.
3. **Manuale DES**: da decidere con l'utente (niente agenti Claude in Warfare-Model); blocco separato
   (Q-VP-6 della pulizia VA). Punti da toccare per la pulizia VA (catalogati in `Proposta_VA_Pulizia.md`
   §4.9 punto 5, righe indicative da riverificare): riquadro VA e sezione dedicata in
   `02_Scopo_e_Motivazioni.md`, `05_Strato2_Risolutore_Ingaggio.md` (tabella regole, campi `ShotSpec`,
   estensione `altitudes`, §4.37), `07_Orchestratore_Session_Simulator.md` (§6.21: interruttori del
   risolutore scendono a D-5 e PB), `08_Supporto_Trasversale.md` (§7.7), `09_Validazione.md` (tabella
   unita': S34-BAND 4 varianti × 4 semi = 16; storia; conteggio suite), `10_Limiti_Estensioni_Divergenze.md`
   (§9.1), `11a_Atlante_Risolutore.md` (costanti, R1, campo `altitude_band` di D76, messaggi D73/D83/D132),
   `Guida_Concettuale_DES.md`. Stato finale da scrivere: regola VA senza interruttore, stato spento solo
   come storia. Con questi anche i ritocchi del punto 2.
4. ~~**Pulizia dell'interruttore VA**~~: **fatta** il 2026-12-09 (merge `82e1d6a2`, fotografia nuova da 1223
   `699bce46`). Restano le note ai LEGGIMI delle sonde storiche fatte; sonde ora documenti storici
   (rieseguibili solo sul codice fino a `1427a60e`).
5. **Futuro deciso**: Proposta separata per dare portate e fasce fittizie dichiarate alle armi di test
   (`Scenario_Fixtures.py:804-813`), cosi' che le regole agiscano anche negli scenari vecchi (fino a 263
   esecuzioni cambiate anche a VA spenta, a blocchi, fotografia nuova). **Non** migrare gli scenari vecchi
   ai registri reali; nuovi scenari con armi reali man mano che le regole lo richiedono.

**Altri pendenti** (`Stato_Progetto_DES.md` §3-§5): fonte per la Pd al bordo 0,2; passaggio del rilevamento fra
sessioni; D-5 nella scelta della rotta; eliminare o tenere gli interruttori D-5 e PB (VA chiusa il
2026-12-09); chiamante di
produzione del ciclo di campagna (gerarchia C2, mai iniziata); logistica F8d; orizzonte radar; prova dei
diagrammi Mermaid in Obsidian (utente; anche D76 e D15); commento stantio
`Test_Session_Scenarios_S35.py:215` ("8 varianti"); nota wiki sulla rete multistrato (attende il via
dell'utente); file non tracciati dell'utente (`Analysis/WIKI_LLM_SIMULATION/RAW/Logistica/`,
`.../The Theater-Level Campaign Model_pdf2md/`, `.../modelli decisionali/`): non toccarli.

---

## 15. Trappole note

| Trappola | Che cosa fare |
|---|---|
| Worktree (anche creato da uno strumento "remoto") | mai; controllare `git worktree list` |
| `venv/` sul ProArt rotto; niente venv sulla VM | lasciar scegliere `verifica.sh`; per i test singoli usare l'interprete che stampa |
| Suite e confronto in parallelo | mai; uno dopo l'altro |
| Agente che committa con `git add -A` | aggiungere i file per nome; controllare `git status` dopo |
| Agente che usa `git stash` o `sed -i` contro le istruzioni | controllare `git stash list` vuota e il diff |
| Rapporto con numeri arrotondati o non eseguiti | rieseguire suite e confronto di persona |
| Modifiche al repo (anche memoria) mentre un esecutore lavora | aspettare la fine dell'esecutore |
| `oc run --command ... -m` | con OpenCode 2 e `oc` il `-m` prevale; con OpenCode 1.x (osboxes) è ignorato: usare `--agent ... -m` |
| Modelli DeepSeek su Go con errore 400 "hosted outside Europe and the United States" | regione Global nella console di OpenCode (§9.2), oppure `oc --livello or` |
| Due orchestratori (Claude e `oc-orchestratore`) sullo stesso albero | mai insieme |
| `oc-developer` e `Scenario_Baseline --compare --only` | negato: lo fa la sessione principale |
| Ordine di `UNITS` | le cinque unità S36 devono restare in coda |
| `Vehicle_Data.py` con `STAMPA=True` | all'import stampa tabelle e genera PDF |
| Game_PC occupato da pdf2md | `oc-helper` non disponibile (503) |
| Proposta con date nei commenti del diff | se la delega parte un altro giorno, decidere se aggiornarle |
| Controlli di sicurezza del fornitore del modello | §9.5: riferire, non completare il lavoro dell'agente |
| Push | proposto a ogni commit, eseguito solo dopo conferma esplicita in chat (ORCH-PUSH 2026-12-17); se bloccato, l'utente usa `! git push` |
| Rapporto dell'esecutore che tace un intoppo superato | guardare anche il log della sessione / `oc session export` dell'esecutore, non solo il rapporto; verificare che non restino processi o residui | perché: nel pilota 2026-10-19 l'incidente (tool che uccideva `verifica.sh`, poi corretto con `setsid`) si vedeva solo nel log (F5_I, `feedback_model_effort_delegation`) |
| Compito lungo per un esecutore | dare solo le righe pertinenti del piano (`sed -n`) e un budget di passi; sessioni nuove per blocco | perché: il contesto cresce col lavoro e l'ultimo terzo di una sessione lunga costa quasi la metà (VA blocco 1: 129 richieste, 1,399 $; FP in 5 sotto-blocchi: 41-65 richieste ciascuno) |
| Deroga a modello/livello | in una riga DEDICATA con motivo e conferma; mai dentro una domanda su altro, mai estesa al passo successivo | perché: G4a/G4b furono lanciati a effort high senza conferma esplicita (F5_I P6) |
| PDF del manuale DCS e figure | renderizzare le pagine in PNG con pymupdf e far controllare TUTTE le figure; tabelle lunghe con `page.find_tables()`, non Docling | perché: il tool Read non apre i PDF, `pdftoppm` può mancare, Docling perde righe sulle tabelle lunghe (F5_E) |
| Deduzioni dal manuale DCS | quando l'utente le contesta, verificarle su un `.miz` reale; il file reale vince anche su fonti web e ricerche (es. SPO-15/Shilka contro la ricerca; warehouse da 2.8.8) | perché: il manuale 2020 è superato su alcuni punti e le fonti web sono datate (F5_E/G/H) |
| Test al limite statistico | misurare PRIMA su molti seed la metrica giusta (frazione, non numero assoluto) e scegliere asserzioni con margine; la costante di scenario è una stima, mai tarata sul risultato | perché: asserzioni senza margine falliscono ai semi rari (F5_E) |
| Componenti non riproducibili nel DES | prima di accoglierli (LLM o altro) misurare la riproducibilità: la sessione è riproducibile da seed e l'ordine delle estrazioni è contratto (Qwen2.5-7B: 17,6% di risposte byte-identiche a temperatura 0) | perché: un componente non deterministico rompe la fotografia (F5_G) |
| Agenti di ricerca (web o dati) | dare lo schema esatto e la tabella già confrontata; i numeri si controllano uno per uno; le conclusioni da fonti deboli si filtrano contro i dati veri e le prove in DCS dell'utente | perché: la prima ricerca sulle armi DCS sbagliò confronto, schema e numeri; la seconda, con schema esatto, fu usabile (F5_H) |
| Attesa che ridecide a istante fisso | deve rispettare il proprio ciclo di tiro; il tempo di valutazione precede la decisione, non solo il tiro | perché: con tempo di volo nullo si produce un ciclo infinito; la prima stesura di L3 non ripartiva i lanciatori simultanei (F5_H) |
| Distanze nei test del risolutore | misurarle, non stimarle | perché: un `expectedFailure` stava per essere scritto su un caso che era invece un lancio da fuori zona (F5_H) |
| Ricalcolo automatico dei riferimenti `:riga` | sempre seguito da una rilettura a campione | perché: il ricalcolo con la mappa del diff ha prodotto doppioni e righe prima giuste rovinate; sono testo generato e possono derivare (F5_F) |
| Compiti con perimetro di file esplicito | un pezzo per volta e perimetro dichiarato; i riferimenti residui fuori perimetro li sistema l'orchestratore dopo ogni pezzo | perché: l'agente non vede i file fuori dal perimetro (F5_F) |
| Agente che notifica «completato» con una sonda in background | controllare con `pgrep -af probe_suite\|unittest\|verifica` prima di lanciare un'altra verifica; sonde lunghe in `nohup` con file di esito | perché: due verifiche in parallelo si falsano a vicenda (F5_F) |
| Permessi degli agenti OpenCode | `deny`, mai `ask`, per i comandi vietati; `oc` sempre dalla root del repo con percorsi relativi; gli agenti non scrivono in `/tmp` né eseguono script Python liberi | perché: un permesso `ask` rifiutato o un percorso sbagliato CHIUDE la sessione dell'agente (F5_F) |
| `pkill -f <nome>` | il pattern può matchare la propria riga di comando e uccidere la shell corrente: usare il PID | perché: successo più volte (F5_F/H) |
| Modello effettivo e costi | leggerli da `oc session export` della sessione DELL'ESECUTORE (campo `model`) e dai CSV OpenRouter; la somma dei `cost` dell'export conta più volte e non va usata | perché: i rapporti degli agenti possono citare il modello sbagliato (F5_F) |

---

## 16. Glossario essenziale

| Sigla / termine | Significato |
|---|---|
| DES | *discrete event simulation*, simulazione a eventi discreti: il motore delle sessioni virtuali |
| CPA / TCPA | *closest point of approach* / tempo del massimo avvicinamento: base dei contatti analitici |
| Pd | probabilità di scoperta di un sensore |
| D-5 | regola della permanenza nel volume (*dwell*): un bersaglio che resta troppo poco nel volume non viene scoperto (`D5_DWELL_TIME`) |
| PB | Pd al bordo della portata ricalibrata a 0,2, stima senza fonte (`PD_EDGE_RECALIBRATION`) |
| FP | rilevamento per passaggio nella portata propria (regola senza interruttore dal 2026-11-13) |
| BI | bersagli intercettabili dalle difese aeree: una difesa aerea ferma solo i colpi che il suo dominio può considerare bersagli (senza interruttore dal 2026-12-03) |
| VA | quota nel volume d'ingaggio: volume = sfera ∩ fascia di quota dell'arma, valutato nel tempo (senza interruttore dal 2026-12-09) |
| L1 | regola del risolutore d'ingaggio sul lanciatore come bersaglio immediato della difesa dai missili (rivista e senza interruttore dal 2026-11-25) |
| F0-F9 | fasi del piano della Missione (`Piano_Implementazione_Missione.md`) |
| G0-G5 | lavori sul *bingo* carburante e sulle rotte di rientro |
| S1-S36 | serie di scenari di prova del DES |
| Unità / variante / seme / esecuzione | gruppo di scenari nella fotografia / configurazione dentro l'unità / seme dell'RNG / una combinazione catturata |
| Fotografia (baseline) | `Test/baseline/scenario_baseline.json`: esiti di riferimento di tutte le esecuzioni |
| IDENTICAL / CHANGED / NEW / MISSING | esiti del confronto per esecuzione |
| ESITO | riga finale di `verifica.sh` da cui si leggono i numeri |
| Proposta | piano di intervento `Proposta_*.md`, contratto dell'esecutore |
| Rapporto / Revisione / Diagnosi | documenti degli agenti in `Rapporti/` |
| Sonda | script di misura del planner (`Rapporti/Sonde_*`), uscite in `.ai-run/` |
| Interruttore | costante booleana di modulo che attiva una regola nuova (§11) |
| [V] [M] [S] [I] [D] | verificato, misurato, stima, inferito, decisione dell'utente |
| Fire control di test / dei registri | scelta dell'arma con la tabella fittizia `SHOTS` / con i registri d'arma reali |

---

## 17. Riferimenti rapidi

- Regole: `AGENTS.md`, `CLAUDE.md`, `opencode.json`, `.opencode/agents/*.md`, `.opencode/commands/*.md`,
  `.claude/agents/*.md`, `.githooks/pre-commit`, `.githooks/commit-msg`.
- Verifiche: `tools/ai/verifica.sh`, `Code/Dynamic_War_Manager/Source/Test/Scenario_Baseline.py`,
  `Code/Dynamic_War_Manager/Source/Test/Scenario_Fixtures.py`.
- Stato: `Analysis/Document/Stato_Progetto_DES.md`, `Analysis/Document/Piano_Implementazione_Missione.md` §5,
  `Analysis/Document/F4_Differenze_Scenari.md`, `Analysis/Document/Registro_Decisioni.md` (storico delle decisioni).
- Proposte recenti: `Proposta_VA_Accensione.md`, `Proposta_Scenari_S34_Copertura_Quota.md`,
  `Proposta_BI_Pulizia_Interruttore.md`, `Proposta_L1_Pulizia_Interruttore.md`, `Proposta_Pd_Bordo_Portata.md`,
  `Proposta_Dwell_Estensione_DW9.md`.
- Modelli dei rapporti: `Analysis/Document/Rapporti/TEMPLATE.md`; costi: `Analysis/Document/Rapporti/Costi_Deleghe.md`.
- Manuale: `Analysis/Document/Manuale_Motore_DES/Manuale_Motore_DES.md` (indice), `09_Validazione.md` (test e
  fotografia), `10_Limiti_Estensioni_Divergenze.md` (limiti e divergenze), `Guida_Concettuale_DES.md` (per un
  responsabile di progetto).
- Sistema multi-LLM: `~/Sviluppo/ai-multimodel/docs/Guida_Uso_Agenti.md` (procedura di delega §6, comandi §7,
  Claude Code con modello non-Claude §8, Game_PC §9).
- **Archivio della memoria di Claude** (`.claude/memory/`, 105 file, sola lettura dal 2026-12-13): contenuto
  riportato in `Registro_Decisioni.md` (decisioni), §15 (lezioni) e nei due rapporti F5
  (`Rapporti/Rapporto_F5_Copertura_Memoria_oc-writer.md`, `Rapporti/Rapporto_F5_Proposte_AGENTS_oc-writer.md`);
  consultabile come fonte storica, mai come fonte dello stato.
- Riferimenti conservati dall'archivio (voci dei `reference_*`, F5 bozza K):
  - `reference_dcs_attivi_fps117.md`: FPS-117 = unità EWR attiva `GROUND_UNIT` (gruppo `vehicle` del `.miz`),
    coerente con la scelta «Vehicle immobile + `fixed_site`» del blocco C dei sensori; il documento Google AI Mode
    NON è fonte primaria. Aperti: verifica della categoria esatta nell'editor DCS (solo utente) e discrepanza di
    portata 330 vs 461 km (due definizioni diverse; portata effettiva in DCS sconosciuta).
  - `reference_philip_sabin_simulating_war.md`: riferimento metodologico (Philip Sabin, framework
    Force/Space/Time/Command, struttura a turni Igo-Ugo) per domande di design su tempo e comando, non per API
    del codice. Archiviazione: contenuto concettuale in attesa di trasferimento nel wiki
    (`wiki/entities/philip-sabin.md` stantia); il PDF «Modelling Time in Wargames» va riscaricato in `RAW/`
    (bucket 1, NON in `RAW/web/`) prima di un uso serio.
  - `reference_wiki_llm_simulation.md`: confini memoria/wiki (consultare entrambi per le domande di design,
    nessuno prevale; il wiki non referenzia la memoria di progetto); procedura di trasferimento ricerca → wiki a
    3 bucket: fonti primarie → `RAW/` + `ingesta`, fonti secondarie/web → snapshot completo in `RAW/web/` una
    pagina per file SEMPRE (mai il solo URL), analisi già sintetizzate → `wiki/analyses/`. `RAW/` è dell'utente e
    negato agli agenti OpenCode.
  - `reference_permessi_agenti_push.md`: stato dei permessi degli agenti in `opencode.json` e
    `.opencode/agents/*.md` (rimando: per i permessi effettivi `oc debug agents`, forma corrente, §9.2); rischio
    del varco `python3 -c` (esecuzione arbitraria) se mai venisse riabilitato; push solo su richiesta esplicita.
  - `reference_istruzioni_orchestratore.md`: rimando puro a questo documento; impegno a tenere aggiornato il §14
    a ogni chiusura di lavoro importante (già in `AGENTS.md`) e le sezioni 9-11 se cambiano regole/agenti/modelli.
