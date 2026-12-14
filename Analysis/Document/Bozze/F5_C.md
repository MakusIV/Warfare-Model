# Bozza F5 — Blocco C: fatti di sottosistema, registri, ambiente, documentazione

Data: 2026-12-14 · Redattore: oc-writer · Blocco C di 11 · Fonti: i 13 file di `.claude/memory/` elencati nel
compito F5 (sola lettura). Per la decisione del 2026-08-21 sulle 9 domande di design di fase 2 ho letto anche
`project_fase2_design_decisions.md` e `project_session_2026_08_21_summary.md` (indicati da
`project_module_audit.md`). Come contesto: `Analysis/Document/Istruzioni_Orchestratore_LLM.md` §3, §5, §7, §14
e `Analysis/Document/Stato_Progetto_DES.md` (istantanee 2026-12-09).

Convenzioni: `[V]` = verificato in questa sessione sul codice (con `file:riga`) o sul file di documento indicato;
`rimando: ...` = già coperto altrove; `superata da ...`; `rinviata dall'utente`; `n.d.` = data non annotata nella
fonte. Per `project_ship_weapon_scoring.md` e `project_key_modules.md` la data usata è quella di ultima modifica
del file (frontmatter), indicata come tale.

## 1. Voci per Registro_Decisioni.md

### Convenzioni dei registri e degli asset (asset_type/category, punteggi armi)

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| Conv. asset_type/category | 2026-09-15 | `asset_type` = classe generale (`Ground_Vehicle_Asset_Type`/`Sea_Asset_Type`/`Air_Asset_Type`); `category` = sottoclasse granulare dove esiste (oggi solo Vehicle: chiavi interne di `GROUND_MILITARY_VEHICLE_ASSET`; `isCommandControl` resta su `category`); Ship/Aircraft senza sottovocabolario | project_vehicle_asset_type_category_conflict.md:21-36 | [V] `Asset.py:71-74` (conversione Enum in `__init__`), `:168-172` (setter `asset_type`); `Vehicle.py:262-299` predicati su `asset_type`, `:302` `isCommandControl` su `category`; `Military.py:361` usa `asset_type`; `Context.py:742/:989/:1136` enum, `:1093` `GROUND_MILITARY_VEHICLE_ASSET`, `:1001`/`:1177` dict AIR/SEA piatti. Nota: `Context.classify_asset_dimension` oggi ricava la dimensione da `physical_characteristics` e usa `asset_type` solo nel gate `valid_asset_types` (`Context.py:304-339`), non il ramo descritto nella memoria (`:76-82`, v. §3) |
| Estensione a Ship e Aircraft | 2026-09-15 | Normalizzazione estesa a tutte e tre le classi Mobile (Vehicle, Ship, Aircraft) su richiesta dell'utente, dopo verifica | project_vehicle_asset_type_category_conflict.md:11-19, :62-84 | [V] `Ship.py`/`Aircraft.py` predicati e `set_combat_power`/`air_combat_power` su `asset_type`; `Context.py:301` (v. nota precedente); test aggiornati (non rieseguiti in questo compito) |
| Punteggi armi navali | 2026-08-16 (data del file) | `score = accuracy × destroy_capacity`; `accuracy` = specializzazione dell'arma, `destroy_capacity` = fragilità del bersaglio se colpito (non la destinazione d'uso dell'arma); ordine atteso dai documenti: `Soft > Armored > ship > Structure > Hard` | project_ship_weapon_scoring.md:11-19 | [V] formula `Ship_Weapon_Data.py:932-966`; template `_EFF_ASM_ANTISHIP_SUBSONIC` `:256`, `_EFF_ASM_SUPERSONIC` `:334`, `_EFF_ASM_SUPERSONIC_HEAVY` `:376`, `_EFF_NAVAL_GUN_76MM` `:493`, `_EFF_CIWS` `:717`; principio già in `Analysis/Modules/02_Asset_Ground_Naval.md:90`; discrepanza del commento dei cannoni navali (`Ship_Weapon_Data.py:492` dice `Soft > Armored > ship > Hard > Structure`): v. §3; test `Test_Ship_Weapon_Data.py:1026, :1348, :1360` |

### Ambiente e macchine

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| Macchine attive | 2026-10-20 | Nel protocollo restano ProArt P16 e VM osboxes; il Notebook non è citato; Game_PC (RTX 3090) solo per Ollama/`oc-helper` e conversioni pdf2md, non macchina di sviluppo | project_dev_environment.md:33-36 | rimando: `Istruzioni` §5; le tre macchine originali (`:12`) sono superate da questo aggiornamento |
| Hook di sincronizzazione | 2026-08-25 | `SessionStart` in `.claude/settings.json` esegue `.claude/hooks/check_git_sync.sh`: `git fetch` e segnala se il branch è indietro, mai pull automatico | project_dev_environment.md:25-26 | [V] i due file esistono (glob); comando con percorso assoluto `/home/marco/Sviluppo/Warfare-Model/.claude/hooks/check_git_sync.sh` in `.claude/settings.json:14`; rimando: `Istruzioni` §5 |
| Hook git | 2026-10-20 | Su ogni macchina, dopo `git pull`: `git config core.hooksPath .githooks` (attenzione allo spazio; verifica `git config --get core.hooksPath`); attivi solo con `MULTILLM_AGENT` | project_dev_environment.md:35-36 | rimando: `Istruzioni` §5 e §8; non è codice, nessuna verifica di codice |
| Python per macchina | 2026-06-28 | ProArt: direnv 2.37.1 + Python 3.12.13, `.direnv/python-3.12/`; `venv/` del repo su ProArt rotto; VM/Notebook: `venv/` classico | project_dev_environment.md:28-31 | rimando: `Istruzioni` §5 (sulla VM osboxes oggi `python3` di sistema, niente venv); la scheda Notebook è superata; dettaglio direnv/venv rotto già in §5 |

### Persistenza di campagna

Nessuna decisione dell'utente nei 13 file di questo blocco; i file di persistenza contengono fatti (v. §3) e una
riserva (in "File riservati e decisioni di pulizia"). La decisione `mission_id` → `session_id` (2026-09-18) è già nel
blocco B (`project_c2_hierarchy_design.md`).

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| — | — | Nessuna decisione dell'utente in questi 13 file (solo fatti di sottosistema) | project_campaign_persistence.md:11-28 | rimando: `mission_id` → `session_id` in `F5_B.md`; fatti già in `Analysis/Modules/05_Context_State.md:53-72` e manuale cap. 7 §7.13 / 8 §7.13 |

### Priorità aerea e loadout

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| Priorità aerea target-specific (origine) | 2026-09-11 | La priorità di una base aerea che attacca un bersaglio specifico usa il miglior loadout effettivamente disponibile con `combat_score_target_effectiveness`, non `combat_score` | project_air_priority_target_specific_loadout.md:11-17 | richiesta dell'utente 2026-09-11; implementata e committata 2026-09-12 (`ed4d74d5`); [V] `Aircraft_Data.combat_score_target_effectiveness` `:888`, `best_loadout_against_target` `:927`, `combat_aggregate_against_target` `:972`; i nomi `Region._*` della memoria sono superati dal refactoring Region del 2026-09-16 (v. §3) |
| Item 8 — rinvio indefinito | 2026-09-12 | Propagazione di `route_length`/`route_speed` in `combat_score_target_effectiveness` rinviata INDEFINITAMENTE dall'utente: la priorità dipende solo da velocità del veicolo e distanza (`time_to_intercept`), portata delle armi non modellata; non riaprire se non lo chiede l'utente | project_air_priority_target_specific_loadout.md:158-164 | **rinviata dall'utente** (indefinitamente); [V] default `route_length = 0.0`, `route_speed = 1.0` in `_loadout_target_effectiveness` (`Aircraft_Data.py:584`) e `_loadout_target_effectiveness_by_distribution` (`:593`); `combat_score_target_effectiveness` (`:888`) chiama `combat_score_eval` (`:789`) senza passarli |
| Item 8 — metà distribuzione pesata | 2026-09-12 | Implementata la metà "distribuzione pesata" al posto della soglia di copertura (0,85): ogni classe/dimensione del profilo contribuisce per la sua quota reale; aggiunta `combat_score_target_effectiveness_by_distribution` che preserva gli altri componenti dello score | project_air_priority_target_specific_loadout.md:166-201 | [V] `Logic/Tactical_Analysis.py:142` (ex `Region._profile_to_weapon_distribution`), `Aircraft_Data.py:892`; la versione list-based resta intatta; commit `ed4d74d5`; la conferma esplicita dell'utente è annotata per il rinvio dell'altra metà (v. §3) |
| Solution A — deduplicazione classificazione | 2026-09-14 | Estrarre una funzione condivisa per la regola asset → (classe, dimensione): `Context.classify_asset_dimension(asset, valid_asset_types=None)` usata da `Block.get_recognition_report` e dal produttore ground-truth; scartata la rilettura tramite `get_recognition_report(efficiency=1.0)` | project_air_priority_target_specific_loadout.md:246-268 | scelta dell'utente fra due soluzioni (scelta: estrazione della funzione condivisa); [V] `Context.py:301`, chiamata da `Block.py:629` e `Logic/Tactical_Analysis.py:244` |
| No-visibility nel report | 2026-09-14 | `get_target_report` restituisce `None` quando il conteggio grezzo degli asset operativi è zero (nessuna visibilità, non "profilo a zero"); `target_affinity` resta neutro 1.0 | project_air_priority_target_specific_loadout.md:270-288 | punto 3 della lista dell'utente (2026-09-14); [V] `Logic/Tactical_Analysis.py:107-118`; neutro `Logic/Tactical_Evaluation.py:595-619`; la regola "invisibile → bassa priorità" e il suo ambito sono in `feedback_no_visibility_low_priority.md`, fuori dai 13 file (v. §3) |
| Ambito tabella diagnostica | 2026-09-12 | La tabella diagnostica `print_target_affinity_scenarios()` copre solo `target_affinity` (non `_calc_surface_priority`, Ground_Base/Naval_Base, rami logistico/civile) | project_air_priority_target_specific_loadout.md:203-226 | scelta esplicita dell'utente fra tre opzioni; [V] `Test/Test_Region.py:1022` (`STAMPA_TARGET_AFFINITY = False`), `:1060`, `:1124`; estensione solo se l'utente la chiederà |

### Documentazione (guida concettuale, manuale)

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| Richiesta guida concettuale | 2026-11-19 | Documento per un responsabile di progetto non esperto di programmazione: struttura, funzionamento, caratteristiche e LIMITI del DES, senza codice, con letteratura e rimandi ai capitoli/paragrafi del manuale; Markdown con diagrammi Mermaid; lunghezza decisa dalla chiarezza | project_guida_concettuale_des.md:11 | flusso A (scaletta + bibliografia verificata) → B (stesura) → C (verifica) approvato (`:13`); stato attuale superato: guida scritta e verificata a campione (`Stato_Progetto_DES.md` §1/§5, v. §3) |
| Q1 | 2026-11-19 | Titolo `Guida_Concettuale_DES.md`, data e commit del manuale in testa, aggiornata da `des-manual-writer` | project_guida_concettuale_des.md:22 | superata in parte: dal 2026-12-05 non si usano agenti Claude (`Istruzioni` §9.1), quindi il vettore "des-manual-writer" non è più valido; titolo e intestazione restano |
| Q2 | 2026-11-19 | Le formule restano e sono parte centrale (legge di Pd, saturazione, regola di permanenza...), spiegate nel testo e non in riquadri facoltativi | project_guida_concettuale_des.md:23 | |
| Q3 | 2026-11-19 | Nel testo descrizioni piane; sigle di progetto (D-5, BI, VA, FP...) nella tabella di corrispondenza | project_guida_concettuale_des.md:24 | |
| Q4 | 2026-11-19 | Ripristinare la §1.1 del capitolo 1 (sparita) prima della fase B | project_guida_concettuale_des.md:25 | fatta: sezione ripristinata il 2026-11-19 in `Manuale_Motore_DES/02_Scopo_e_Motivazioni.md:39-41` |
| Q5 | 2026-11-19 | Descrivere "1103 installata, 1219 in attesa" | project_guida_concettuale_des.md:25 | i numeri 1103/1219 sono superati (`Stato_Progetto_DES.md` §1 al 2026-12-09: fotografia da 1223); resta il modo di dire |
| Q6 | 2026-11-19 | Fonti primarie; le secondarie solo come indicazioni | project_guida_concettuale_des.md:25 | |
| Q7 | 2026-11-19 | I pianificatori di rotta e d'attacco vanno DESCRITTI bene (non solo citati): sezione propria nella scaletta, manuale cap. 7 §7.8-§7.9 | project_guida_concettuale_des.md:26 | [V] la guida ha la sezione 9 "Attorno al motore: i pianificatori di rotta e d'attacco" (`Manuale_Motore_DES/Guida_Concettuale_DES.md:2007`) |
| Q8 | 2026-11-19 | La guida dice che oggi il motore serve per confronti relativi con repliche e che non c'è validazione su dati reali | project_guida_concettuale_des.md:25 | già in `Stato_Progetto_DES.md` §1 (decisione dell'utente 2026-11-19) |
| Q9 | 2026-11-19 | La sezione 12 (decisioni aperte) va in un documento di stato separato | project_guida_concettuale_des.md:25 | realizzata: `Stato_Progetto_DES.md` (documento separato) |
| Q10 | 2026-11-19 | Risposta "ok" ambigua: la formulazione del rapporto con le sessioni DCS giocate va riconfermata prima della stesura | project_guida_concettuale_des.md:25 | superata dalla conferma del 2026-11-20 (riga sotto) |
| Q10 (conferma) | 2026-11-20 | Confermata la formulazione DCS della guida senza "da confermare" (guida e scaletta) | project_guida_concettuale_des.md:15 (aggiornamento; via `project_dwell_dw9_estensione.md`) | già nel blocco A (`F5_A.md`, voce Q10) e in `Stato_Progetto_DES.md` §5; [V] "da confermare" assente in `Guida_Concettuale_DES.md` (grep) |
| Q11 | 2026-11-19 | Lunghezza completa con riassunto iniziale | project_guida_concettuale_des.md:25 | |

### File riservati e decisioni di pulizia

Le nove domande di design di fase 2 del 2026-08-21 sono richiamate qui tutte; #1-#4 sono già nel blocco B
(rimando) e sono riportate per completezza.

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| Fase 2 #1 | 2026-08-21 | `Structure.py` resta in roadmap e va sviluppato, non deprecato (ambito non ancora specificato) | project_fase2_design_decisions.md:15-16; project_module_audit.md:44 | rimando: già in `F5_B.md` (Combat power e priorità); [V] `Asset/Structure.py:26` esiste |
| Fase 2 #2 | 2026-08-21 | `Production`/`Storage`/`Transport`/`Urban` da riscrivere sul modello di `Military.py`, con `Resource_Manager` e `Payload` (`goods`/`energy`/`hr`/`hc`/`hs`/`hb`) | project_fase2_design_decisions.md:18-27 | rimando: già in `F5_B.md`; [V] le quattro classi esistono (`Block/Production.py:17`, `Storage.py:17`, `Transport.py:17`, `Urban.py:17`); la firma di `Production.__init__` non ha più il parametro `block` (`Block/Production.py:26-35`); stato della riscrittura: `F5_B.md` |
| Fase 2 #3 | 2026-08-21 | `DataType.Route`/`Edge`/`Waypoint` canonici per le rotte di terra; `Air_Route_Manager` tiene le sue classi locali | project_fase2_design_decisions.md:29-69 | superata in parte da Q1 (2026-09-22, `F5_B.md`): le classi locali Air restano solo stato privato della ricerca; già in `F5_B.md` (Modello di rotta unico); [V] `DataType/Route.py:16`, `Edge.py:15`, `Waypoint.py:10`; `Logic/Air_Route_Manager.py:890, :940, :989` |
| Fase 2 #4 | 2026-08-21 | `Cylinder` è il modello geometrico attuale delle minacce AA; `Threat`/`Sphere`/`Hemisphere`/`Volume` deprecati per ora; geometria più realistica = upgrade futuro | project_fase2_design_decisions.md:40-41 | rimando: già in `F5_B.md` (Combat power e priorità); [V] `Asset/Mobile.py:1483` (`air_defense_volume` restituisce `Cylinder`); `DataType/Cylinder.py` esiste |
| Fase 2 #5 | 2026-08-21 | `Military.get_c2_efficiency()` è l'unica metrica comando/intelligenza; `Military.intelligence()` resta non implementato; eliminata `Region.get_region_intelligence_efficiency()` e i suoi 2 test | project_module_audit.md:39-40; project_fase2_design_decisions.md:43-44 | [V] `Block/Military.py:515` `get_c2_efficiency`, `:840` `intelligence` commentato; `Context/Region.py:822` `get_c2_efficiency`, `get_region_intelligence_efficiency` assente (grep); già in `Analysis/Modules/00_Sintesi.md:73` |
| Fase 2 #6 | 2026-08-21 | `Manager.py` vs `Scenario_Manager.CommandControl`: lasciato in sospeso | project_fase2_design_decisions.md:71-72; project_session_2026_08_21_summary.md:29 | **rinviata dall'utente**; [V] `Source/Manager.py:20` e `Logic/Scenario_Manager.py:27` esistono |
| Fase 2 #7 | 2026-08-21 | `Coalition.py`: lasciato in sospeso | project_fase2_design_decisions.md:73; project_module_audit.md:17 | **rinviata dall'utente**; [V] `Context/Coalition.py:28` esiste; il cleanup C2 del 2026-09-17 ne approva la cancellazione ma non è eseguito (`F5_B.md`, v. §3) |
| Fase 2 #8 | 2026-08-21 | `Classi.py` eliminato (zero riferimenti verificati) | project_fase2_design_decisions.md:74; project_session_2026_08_21_summary.md:31 | [V] `DataType/Classi.py` assente (glob); già in `Analysis/Modules/00_Sintesi.md:76` |
| Fase 2 #9 | 2026-08-21 | `visualizer.py` tenuto e aggiornato: lavora con `ThreatAA`/`Cylinder`/`Route` reali, backend matplotlib con fallback; serve a verificare scenari di `Test_Air_Route_Manager.py` | project_fase2_design_decisions.md:75-83 | [V] `Utility/visualizer.py:18` (fallback backend), `:50` `Space`, `:60` `add_threat`, `:68` `add_route`, `:76` `savefig`; già in `Analysis/Modules/00_Sintesi.md:77` |
| Riserva `Rinomina_Campaign_State.py` | 2026-08-16 | NON cancellare `Context/Rinomina_Campaign_State.py`: riservato per riuso futuro deciso dall'utente; scopo/nome futuro non specificati; chiedere prima di toccarlo | project_rinomina_campaign_state.md:11-17; project_module_audit.md:17 | [V] `Context/Rinomina_Campaign_State.py:95` classe `Campaign_State`; già in `Istruzioni` §3 e `Analysis/Modules/05_Context_State.md:118-133`; v. anche `project_campaign_persistence.md:28` |
| Pulizia file morti | 2026-08-16 | Eliminati `Region old.py`, `Military copy.py`, `Resource_Manager old.py`, `Hemisphere2.py`; `Rinomina_Campaign_State.py` fu poi ripristinato; `Coalition.py` lasciato su richiesta dell'utente (indeciso) | project_module_audit.md:17 | [V] i quattro file non esistono più (glob in `Source/`); `Coalition.py` esiste (`Context/Coalition.py:28`); v. anche `project_rinomina_campaign_state.md:13` |
| Scelta Fase 1 | 2026-08-17 | L'utente sceglie la Fase 1: applicare i fix meccanici di `00_Sintesi.md` (import morti, `FAST_ATTACK`, Logger, refuso, `get_vehicle_scores`/`checkParam`...) | project_module_audit.md:19-33 | decisione di metodo, non di design; esito e stato in `Analysis/Modules/00_Sintesi.md` e git; numeri suite della memoria superati (rimando a `Istruzioni` §14) |

## 2. Righe di copertura per F5_Copertura_Memoria.md

| File | Destinazione |
|---|---|
| project_key_modules.md | già in `Analysis/Modules/02` (`Vehicle_Data`, `Ground_Weapon_Data`), 01, 04 e `Istruzioni` §3; inventario dei test e numeri test superati (rimando a `Istruzioni` §3.2/§14); `STAMPA` e bug `get_vehicle_scores` superati dal codice e ancora vecchi in `Analysis/Modules/02` (v. §3); inventario PDF in `out/` e `Vehicle_Data.CATEGORY` in §3 (destinazione da decidere) |
| project_dev_environment.md | Registro_Decisioni.md: Ambiente e macchine (macchine attive 2026-10-20, hook di sincronizzazione 2026-08-25, `core.hooksPath` 2026-10-20, Python per macchina); già in `Istruzioni` §5, §8, §13; le tre macchine con Notebook sono superate dall'aggiornamento 2026-10-20 (v. §3) |
| project_aircraft_data_facts.md | già in `Analysis/Modules/01` (score non limitato a [0,1], bug `get_list_of_aircrafts`/BLA3, liste per `get_weapon_score_target`, API `Aircraft_Loadouts`); fatti residui in §3 (`AIRCRAFT_ROLE`, Tu-95MS/Tu-160, correzioni storiche, nota mock logger); la nota "circular import unresolved" è superata dalla Fase 1 (v. §3) |
| project_ship_weapon_scoring.md | Registro_Decisioni.md: Convenzioni dei registri e degli asset (criteri d'ordine e formule); principio già in `Analysis/Modules/02_Asset_Ground_Naval.md:90`; valori dei template e test rinominati in §3; nessun'altra sezione |
| project_mra_state.md | già in `Analysis/Modules/08` (`Air_Resources_Assigner` API, direttive, `_REFERENCE_COST_K`, `_reduce_target_data`, rinomina e bug import) e 05 (rimozione riferimento morto); fatti residui in §3 (`derating_factor`/`total_cost`, condizione quota, tabelle output); stato al 2026-03-14 e numeri test superati; riserva `Rinomina_Campaign_State` in Registro_Decisioni (File riservati) |
| project_campaign_persistence.md | già in `Analysis/Modules/05` (§`CampaignState`, §`TargetStatusHistory`) e manuale cap. 7 §7.13 / 8 §7.13; fatti residui in §3 (ex `Campaign_History`, rimozione `Block.get_status_report`, default di `get_recognition_report`); nessuna decisione utente nel file (v. Persistenza di campagna; `mission_id` → `session_id` già in `F5_B.md`) |
| project_asset_military_2026_05_22.md | già in `Analysis/Modules/03` (`Mobile`/`Military`, `fire_range`), 06 (`combat_state`, `get_c2_efficiency`), 05 (`_get_region_average_metric`, `get_recon_reports`) e manuale 7/8 per `air_defense_volume`/`min_altitude`; fatti residui in §3 (`Ship.model`, dati quota/task dei registri, GUNS `Anti_Air`); numeri test 2026-05-22 superati |
| project_uml_generation.md | **superato**: il 2026-10-29 l'utente ha deciso solo Mermaid e nessun Java/PlantUML (`F5_B.md`, `project_atlante_diagrammi_manuale_des.md:12`); i 15 sorgenti `.plantuml` in `Analysis/UML/` (incluso `Tactical_Evaluation.plantuml`, 2026-03-16) restano storia; il workflow PlantUML non è più in vigore |
| project_air_priority_target_specific_loadout.md | Registro_Decisioni.md: Priorità aerea e loadout (origine 2026-09-11, rinvio indefinito item 8 2026-09-12, metà distribuzione pesata, Solution A 2026-09-14, no-visibility fix, ambito tabella diagnostica); fatti residui in §3 (`WEAPON_TARGET_CLASS_MAP`, disponibilità loadout, `best_loadout_against_target`/`combat_aggregate_against_target`, fix e diagnostica); note di commit/stato superate (rimando a `Istruzioni` §14); intestazione "Not implemented" superata dal corpo (v. §3) |
| project_vehicle_asset_type_category_conflict.md | Registro_Decisioni.md: Convenzioni dei registri e degli asset (`asset_type` classe generale vs `category` granulare, 2026-09-15; estensione Ship/Aircraft); fatti residui in §3 (nessuna factory viva, `loadAssetDataFromContext` rotto in Ship/Aircraft, ramo Logistico/`checkParam` Vehicle invariato); il tema non è in `Analysis/Modules` (documenti di agosto), v. §3 |
| project_module_audit.md | Registro_Decisioni.md: File riservati e decisioni di pulizia (9 domande fase 2 #1-#9 del 2026-08-21, #5, #6/#7 rinvii, #8/#9; riserva `Rinomina_Campaign_State`; pulizia file morti; scelta Fase 1); già in `Analysis/Modules/00_Sintesi.md` (sintesi autorevole; decisioni segnate in loco) e `Istruzioni` §3; esito Fase 1 e numeri suite superati (rimando a `00_Sintesi.md`, git, `Istruzioni` §14); dettagli Fase 1 non ripetuti |
| project_guida_concettuale_des.md | Registro_Decisioni.md: Documentazione (richiesta guida, Q1-Q11 del 2026-11-19, conferma Q10 del 2026-11-20); aggiornamento 2026-11-20 (`[S/D]`, `[B 9.1]`/`[B 9.2]`, P-37) già nel blocco A (`F5_A.md`) e in `Stato_Progetto_DES.md` §5; stato fasi A/B/C e file committati superato da `Stato_Progetto_DES.md` §1/§5 e `Istruzioni` §14; §1.1 del manuale ripristinata (`02_Scopo_e_Motivazioni.md:39-41`, v. §3) |
| project_rinomina_campaign_state.md | Registro_Decisioni.md: File riservati e decisioni di pulizia (riserva 2026-08-16, NON cancellare); già in `Istruzioni` §3 e `Analysis/Modules/05_Context_State.md:118-133` (classe vecchia `Campaign_State` e motivo della riserva); nessun altro fatto nuovo |

## 3. Note del redattore

**Fatti di sottosistema NON già in `Istruzioni` §3/§5, manuale DES o `Analysis/Modules` (destinazione da decidere;
al massimo una riga ciascuno, con il file di memoria di origine).**

- `project_key_modules.md`: inventario dei PDF in `out/` (19 file trovati con glob, inclusi `MRA_Scenario_Tables.pdf`, `Aircraft_Combat_Scores.pdf`, `Ship_Scores.pdf` non elencati dalla memoria) — non elencato altrove.
- `project_key_modules.md`: `Vehicle_Data.CATEGORY` è derivato dai valori di `Ground_Vehicle_Asset_Type` (`Vehicle_Data.py:48`), non hardcoded; non trovato nei documenti committati.
- `project_dev_environment.md`: `.claude/settings.json:14` usa il percorso assoluto `/home/marco/Sviluppo/Warfare-Model/.claude/hooks/check_git_sync.sh` nel comando dell'hook `SessionStart` (lo script si autolocalizza via `BASH_SOURCE`); non menzionato in `Istruzioni` §5.
- `project_aircraft_data_facts.md`: `AIRCRAFT_ROLE = [e.value for e in Air_Asset_Type]` (`Aircraft_Data.py:36`) e `Air_Asset_Type.FIGHTER_BOMBER = 'Fighter_Bomber'` (`Context.py:991`); non nei documenti committati.
- `project_aircraft_data_facts.md`: Tu-95MS `Strategic Strike` con `Kh-55` ×6 (`Aircraft_Loadouts.py:3493-3506`) e Tu-160 `Strategic Strike` con `Kh-101` 6+6 (`Aircraft_Loadouts.py:3549-3562`); `Kh-55`/`Kh-101` in `Aircraft_Weapon_Data.py:3177` e `:3255`; non nei documenti committati.
- `project_aircraft_data_facts.md`: correzione del bug di accumulo score (ora `dim_score` per tipo×dimensione, `Aircraft_Loadouts.py:3925-3928`) e chiamate con liste `[target_type]`/`[target_dimension]` (`:3927`, `:3956`): storia non riportata nei documenti committati.
- `project_ship_weapon_scoring.md`: valori numerici dei template navali corretti e test rinominati (`Ship_Weapon_Data.py:256, :334, :376, :493, :548, :603, :658, :717`; `Test_Ship_Weapon_Data.py:1026, :1348, :1360`): non elencati in `Analysis/Modules/02` (che cita il solo principio a `:90`).
- `project_mra_state.md`: `derating_factor = 1.0 - reduction_ratio_missions` e campo `total_cost` nell'entry (`Air_Resources_Assigner.py:974-982`), condizione di quota `lo.altitude_min <= req.altitude_min` (`:150`), tabelle a terminale/PDF in `Test_Air_Resources_Assigner.py:2281, :2297, :2332, :2384` e `out/MRA_Scenario_Tables.pdf`: non nei documenti committati.
- `project_campaign_persistence.md`: nomenclatura storica `Campaign_History.py`/`CampaignHistory` e rimozione di `Block.get_status_report()` (grep senza occorrenze in `Code/.../Source/`; i chiamanti usano `get_recognition_report`), più `TargetStatusHistory` con `get_recognition_report(region_c2_recon_efficiency=1.0)` (`Target_Status_History.py:18`): non nei documenti committati.
- `project_asset_military_2026_05_22.md`: `Ship.__init__` ha parametro `model` e `self._model` (`Ship.py:33, :37`) per `Ship_Data._registry`; `Ground_Weapon_Data` ha `min_altitude`/`max_altitude` m AGL (es. `:2263-2264`) e `task` lista su tutte le armi (`GROUND_WEAPON_TASK['Anti_Air'] = 'Anti_Air'`, `Context.py:367-369`); `Ship_Weapon_Data` GUNS tutti con `Anti_Air` in `task` (`:1476-1546`) → esclusi da `combat_range` (`Mobile.py:1601`): non nei documenti committati in questa forma.
- `project_air_priority_target_specific_loadout.md`: `Context.WEAPON_TARGET_CLASS_MAP` mappa 26→12 classi (Helibase/Airport/Heliport → Airbase; Generic + classi Logistic → Structure) e `get_weapon_target_class` solleva `ValueError` per classe sconosciuta (`Context.py:1879-1933`): non nei documenti committati.
- `project_air_priority_target_specific_loadout.md`: disponibilità loadout a 3 filtri — `Context.LOADOUT_DOCTRINE = {}` e `get_doctrine_loadouts` (`Context.py:2075, :2078`), `Air_Resources_Assigner.get_available_loadouts` (`:368`), `Military.weapons_availability` default `None` (`Military.py:105, :120`) e wrapper `get_available_loadouts` (`:277`): non nei documenti committati.
- `project_air_priority_target_specific_loadout.md`: `Aircraft_Data.best_loadout_against_target` e `combat_aggregate_against_target` con firma a distribuzione (`Aircraft_Data.py:927, :972`) e `combat_score_target_effectiveness_by_distribution` (`:892`): non nei documenti committati.
- `project_air_priority_target_specific_loadout.md`: fix no-visibility in `get_target_report` (conteggio grezzo zero → `None`, `Logic/Tactical_Analysis.py:107-118`) e tabella diagnostica `print_target_affinity_scenarios` spenta di default (`Test_Region.py:1022, :1060, :1124`): non nei documenti committati; la regola completa "invisibile → bassa priorità" e il suo ambito sono in `feedback_no_visibility_low_priority.md` (fuori dai 13 file).
- `project_air_priority_target_specific_loadout.md`: l'analisi raccomanda di non introdurre un parametro task in `calc_air_priority` e di massimizzare sui task con loadout disponibili (`:29`): raccomandazione, non decisione; non verificato che sia stata adottata.
- `project_vehicle_asset_type_category_conflict.md`: nessuna factory viva costruisce `Vehicle`/`Ship`/`Aircraft` dai registri e il campo `category` dei record modello non è collegato ad `asset_type` alla costruzione; `Ship.loadAssetDataFromContext` e `Aircraft.loadAssetDataFromContext` ramo Military iterano `asset_data[self.asset_type]` senza `.items()` su dict piatti (`Ship.py:71`, `Aircraft.py:102`) — difetto preesistente non corretto; non nei documenti committati.
- `project_vehicle_asset_type_category_conflict.md`: il ramo Logistico di `Vehicle.loadAssetDataFromContext` (`Vehicle.py:138-140`) e `Vehicle.checkParam` (`:155`) sono rimasti sulla vecchia convenzione, non toccati dalla normalizzazione (`:50-56`): non nei documenti committati.
- `project_module_audit.md`: `Analysis/Modules/00_Sintesi.md` è la sintesi autorevole dello stato dei moduli (11 doc, ~57 file; `project_module_audit.md:11-13`) e riassume la Fase 1 (`00_Sintesi.md:90`): `Istruzioni` §3 cita solo la cartella `Analysis/Modules/`.
- `project_guida_concettuale_des.md`: la §1.1 del capitolo 1 è stata ripristinata il 2026-11-19 (`02_Scopo_e_Motivazioni.md:39-41`); "da confermare" è assente da `Guida_Concettuale_DES.md` (grep): entrambi superati/fatti, non nuovi fatti.

**Affermazioni non verificate o dubbie (segnalate, non risolte).**

- `project_key_modules.md:25-26`: `STAMPA = True` e il bug di validazione di `get_vehicle_scores` sono superati dal codice
  attuale: `Vehicle_Data.py:5423` ha `STAMPA = False` e `:5397-5402` valida elemento per elemento; `Analysis/Modules/02_Asset_Ground_Naval.md:49-54`
  riporta ancora il bug vecchio (riga 4646) — documento di agosto, superato dal fix.
- `project_key_modules.md:28` (e `Analysis/Modules/05:79`): il ciclo di import `Aircraft↔Aircraft_Data↔Aircraft_Loadouts↔Aircraft_Weapon_Data↔Aircraft`
  è dato come irrisolto; la Fase 1 (`project_module_audit.md:22`) ha rimosso gli import morti di `Aircraft` da
  `Ground_Weapon_Data`/`Aircraft_Weapon_Data` (verificato con grep: nessun import di `Aircraft` in quei due file). La nota è superata.
- `project_aircraft_data_facts.md:17`: la nota sul mock del logger (`Aircraft_Weapon_Data.logger` con `logger.debug` non
  implementato in `Logger`) non è verificata nello stato attuale: i moduli usano `Logger(...).logger`, cioè un
  `logging.Logger` standard (`Aircraft_Data.py:32`, `Aircraft_Weapon_Data.py:13`), mentre la classe `LoggerClass.Logger`
  non definisce `debug` (`LoggerClass.py:7-61`).
- `project_ship_weapon_scoring.md:13`: l'ordine dichiarato `Soft > Armored > ship > Structure > Hard` non coincide con il
  commento dei cannoni navali in `Ship_Weapon_Data.py:492` (`Soft > Armored > ship > Hard > Structure`) né con i valori di
  `_EFF_NAVAL_GUN_76MM` (`Hard` dc 0.03 a `:500` > `Structure` dc 0.010 a `:503`); il commento ASM a `:255` torna invece
  `Soft > Armored > ship > Structure > Hard`. Non ho verificato il prodotto `accuracy × destroy_capacity` su tutti i
  template né su tutte le dimensioni: la discrepanza resta da dirimere.
- `project_mra_state.md:39`: la nota "con un solo target, weight=1.0 → `qty = round(qty*ratio*2)`" non corrisponde al codice
  attuale: con un solo target `weight = priority / max(1, total_priority_weight) = 1` e `multiplier = ratio + weight*(1-ratio) = 1`
  (`Air_Resources_Assigner.py:237-240`), quindi la quantità resta invariata per qualsiasi `ratio`, non solo 0,5.
- `project_vehicle_asset_type_category_conflict.md:76-82`: la memoria dice che il ramo Aircraft di
  `Context.classify_asset_dimension` legge `asset_type`; il codice attuale ricava la dimensione da
  `get_physical_characteristics()` per tutte e quattro le classi e usa `asset_type` solo nel gate `valid_asset_types`
  (`Context.py:304-339`) — cambiamento successivo (Fase 3-bis, v. `F5_B.md` "Scoperta 3").
- `project_air_priority_target_specific_loadout.md`: i nomi `Region._target_affinity`, `Region._profile_to_weapon_distribution`,
  `Region._target_profile_from_block`, `Region.get_target_report` sono superati dal refactoring Region del 2026-09-16
  (`F5_B.md`): oggi sono `Logic/Tactical_Evaluation.py:589` (`target_affinity`, costanti `:586`), `Logic/Tactical_Analysis.py:142`
  (`profile_to_weapon_distribution`), `:221` (`target_profile_from_block`), `:93` (`get_target_report`), senza `@lru_cache`.
  Anche l'intestazione `:13` ("Not implemented") è superata dal corpo (implementato e committato `ed4d74d5`).
- `project_module_audit.md:42-44`: dice "8 of 9 design decisions still open" elencando `Classi.py`, `visualizer.py`,
  `Coalition.py` ecc.; lo stesso giorno `project_fase2_design_decisions.md` e `Analysis/Modules/00_Sintesi.md:69-77` registrano
  tutte e 9 le risposte (#1-#4, #5, #8, #9 chiuse; #6 e #7 sospese). `project_fase2_design_decisions.md:85` conserva a sua
  volta "1 still genuinely open (#3)" mentre `:59` e `00_Sintesi.md:71` danno #3 risolta lo stesso giorno (commit `60335b5e`).
- `project_guida_concettuale_des.md:17`: lo stato del 2026-11-19 (fase A fatta, B/C da fare) è superato: `Stato_Progetto_DES.md` §1
  (2026-12-09) dà la guida scritta e verificata a campione; i numeri Q5 1103/1219 sono superati dalla fotografia da 1223 (§1).
- `project_dev_environment.md:12`: le tre macchine con Notebook sono superate dall'aggiornamento del 2026-10-20 (`:33-36`) e da
  `Istruzioni` §5 (ProArt P16, VM osboxes, Game_PC solo per Ollama/pdf2md).
- `project_mra_state.md:19` e `project_key_modules.md:31-45`: gli elenchi di test e i conteggi (test, PDF) sono datati
  (2026-03-14 / 2026-06-28 / 2026-05-22) e superati dalla suite attuale; rimando a `Istruzioni` §3.2/§14 e `Stato_Progetto_DES.md` §1.

**Contraddizioni fra la memoria e `Stato_Progetto_DES.md` / `Istruzioni_Orchestratore_LLM.md` (segnalate, non risolte).**

- Nessuna contraddizione sostanziale trovata. Le differenze sono evoluzioni già riflesse nei documenti di stato:
  macchine/protocollo (Notebook non più citato), stato della guida e numeri di fotografia, interruttori e chiusure successive.
- Segnalo invece due contrasti memoria-vs-codice/memoria-vs-memoria: (1) `project_module_audit.md` / `project_fase2_design_decisions.md`
  lasciano `Coalition.py` "in sospeso" (#7), ma `project_c2_hierarchy_design.md` (2026-09-17, già in `F5_B.md`) approva un cleanup che
  lo cancella e non è stato eseguito (`Context/Coalition.py:28` esiste ancora); (2) `project_aircraft_data_facts.md`/
  `Analysis/Modules/05` danno il ciclo di import come irrisolto, mentre la Fase 1 ha rimosso gli import morti (v. sopra).
- Il manuale DES letto non nomina `target_affinity`, `LOADOUT_DOCTRINE`, `WEAPON_TARGET_CLASS_MAP`, `weapons_availability` né
  `get_available_loadouts` (grep senza risultati): i fatti del §3 restano senza destinazione documentale; non è una
  contraddizione, ma una lacuna da decidere.

**Verifiche fatte sul codice in questa sessione (tutte confermate, salvo dove indicato).**

- Asset/Context: `Asset.py:71-74, :168-172`; `Vehicle.py:262-299, :302`; `Ship.py:33, :37, :71`; `Aircraft.py:102`;
  `Military.py:361`; `Context.py:301-341`, `:367-369`, `:742/:989/:1136`, `:1001/:1093/:1177`, `:1879-1933`, `:2075-2078`.
- Registri e score: `Vehicle_Data.py:48, :5397-5402, :5423`; `Ship_Weapon_Data.py:256, :334, :376, :493, :548, :603, :658, :717,
  :932-966, :1476-1546`; `Aircraft_Data.py:36, :584, :593, :789, :888, :892, :927, :972, :1049, :1125`; `Aircraft_Loadouts.py:3925-3928`,
  `:3493-3506`, `:3549-3562`; `Aircraft_Weapon_Data.py:3177, :3255`; `Test_Ship_Weapon_Data.py:1026, :1348, :1360`.
- Persistenza e blocchi: `Campaign_State.py:17, :141-390`; `Target_Status_History.py:13, :18, :99-249`; `Rinomina_Campaign_State.py:95-133`;
  `Block/Block.py:495, :629`; `Block/Military.py:515, :840`; `Logic/Tactical_Analysis.py:93, :107-118, :142, :186, :221, :244`;
  `Logic/Tactical_Evaluation.py:586, :589, :595-619`.
- Risorse aeree e priorità: `Logic/Air_Resources_Assigner.py:91-100, :131-150, :204-241, :368, :757, :974-982`; `Block/Military.py:105,
  :120, :277`; `Test_Air_Resources_Assigner.py:2281, :2297, :2332, :2384`; `Test_Region.py:1022, :1060, :1124`.
- File/strumenti: `Context/Coalition.py:28`; `Source/Manager.py:20`; `Logic/Scenario_Manager.py:27`; `DataType/Route.py:16`, `Edge.py:15`,
  `Waypoint.py:10`; `Logic/Air_Route_Manager.py:890, :940, :989`; `Asset/Structure.py:26`; `Block/Production.py:17, :26-35`, `Storage.py:17`,
  `Transport.py:17`, `Urban.py:17`; `Utility/visualizer.py:18, :50, :60, :68, :76`; `DataType/Classi.py` assente; `.claude/settings.json:14`
  e `.claude/hooks/check_git_sync.sh` presenti; 15 file `.plantuml` in `Analysis/UML/`; 19 PDF in `out/`.
- Test: `Test_Ship_Weapon_Data.py`, `Test_Air_Resources_Assigner.py`, `Test_Region.py` non rieseguiti in questo compito (solo lettura).
