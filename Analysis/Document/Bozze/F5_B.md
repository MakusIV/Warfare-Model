# Bozza F5 — Blocco B: design di fondo (motore DES, Missione, bingo, C2, rotte, mappe, DCE, combat power, documentazione)

Data: 2026-12-13 · Redattore: oc-writer · Blocco B di 11 · Fonti: i 13 file di `.claude/memory/` elencati nel
compito F5 (sola lettura). Come contesto, per sapere che cosa è già documentato altrove:
`Analysis/Document/Stato_Progetto_DES.md` (istantanea 2026-12-09) e `Analysis/Document/Istruzioni_Orchestratore_LLM.md`
§3, §5, §7, §14 (stato al 2026-12-09).

Convenzioni: solo decisioni dell'utente sul design di fondo, con la sigla che la fonte usa (quando c'è); le scelte
dell'analista solo dove la fonte dice che l'utente le ha confermate; le decisioni superate restano con la nota
"superata da…"; lo stato (avanzamento fasi, suite, fotografie, interruttori accesi) non è riportato: per quello
valgono `Stato_Progetto_DES.md` e `Istruzioni` §14. "N.d." = data non annotata nella fonte.
"[V]" = verificato in questa sessione sul codice, con `file:riga`.

## 1. Voci per Registro_Decisioni.md

### Architettura del motore DES

Le prime quattro voci sono numerate così nella memoria, senza sigla propria; la memoria non data le singole voci, la
data usata è quella del documento di architettura che le registra.

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| 1 | 2026-09-21 | I 10.000 asset sono solo un limite superiore teorico, non un carico da simulare | project_virtual_session_engine_design.md:48-53 | n.d. singola: data del documento (2026-09-21) |
| 2 | 2026-09-21 | La sessione è riproducibile dal seed e l'ordine di risoluzione degli eventi fa parte del contratto: salvare il solo seed non basta | project_virtual_session_engine_design.md:50-52 | [V] `session_seed`/`session_rng` con SHA-256 su JSON canonico: Utility/Session_Rng.py:70 e :105 |
| 3 | 2026-09-21 | Perdite e danni sono per singolo asset | project_virtual_session_engine_design.md:52 | [V] `Asset.apply_damage` Asset/Asset.py:212; `resolve_hit` Logic/Damage_Model.py:155 |
| 4 | 2026-09-21 | Il budget di calcolo di una sessione può arrivare a minuti | project_virtual_session_engine_design.md:53 | |
| DES | 2026-09-21 | Il motore è un DES a coda eventi con scheduling analitico dei contatti e quattro strati (contratto, scheduler, risolutore, applicazione dello stato); il tick a 1 ms non è usabile come motore primario e la sola risoluzione probabilistica non dice quando due forze si incontrano | project_virtual_session_engine_design.md:20-46 | scelta dell'analista fatta propria dal lavoro delle fasi 0-7; conferma esplicita dell'utente non annotata; dettaglio in `Architettura_esecuzione_sessioni_virtuali_ANALISI.md` (committato) |
| Lanchester | 2026-09-21 | Un modello a rapporto di forze (`calcFightResult`) resta fallback aggregato, mai risolutore primario; coefficienti aggregati eventualmente stimati con un ATCAL interno, non inventati | project_virtual_session_engine_design.md:55-61 | [V] `calcFightResult` esiste ancora: Logic/Tactical_Evaluation.py:251 |
| P1 | 2026-09-23 | Soglia di disingaggio dottrinale per lato e per la forza intera | project_virtual_session_engine_design.md:501-507 | [V] `DISENGAGED` distinto da `DESTROYED`: Logic/Engagement_Resolver.py:646-648; soglie in Context/Doctrine.py:174 |
| R2 | 2026-09-23 | Soglia di shock nella stessa sede e con la stessa granularità della soglia di dottrina | project_virtual_session_engine_design.md:501-507 | vincolo `shock <= erosion` in Doctrine.py:231 |
| R1 | 2026-09-23 | La saturazione dell'intercettazione è una funzione dedicata, non un riuso della potenza antiaerea | project_virtual_session_engine_design.md:501-507 | [V] `salvo_interceptors` Block/Military.py:652, `salvo_interception_capacity` :717 |
| R3 | 2026-09-23 | Munizioni per asset con rifornimento fuori perimetro | project_virtual_session_engine_design.md:501-507 | superata in parte da A1 (2026-09-26, scorta per arma, blocco A): `interceptor_stock` è oggi una vista su `_stores`, Mobile.py:163-173 e :987-995 |
| R4 | 2026-09-23 | Congelamento della salva: una salva lanciata non viene mai riscritta, solo annullata prima del lancio | project_virtual_session_engine_design.md:505-507 | |
| S12-S18 | 2026-09-23 | Batteria scenari estesa da S1-S11 a S1-S18: i 7 nuovi proposti (S12 decapitazione C2, S13 FARP, S14 Production, S15 Urban/ROE, S16 installazione navale, S17 scala gerarchica, S18 rete Transport) sono tutti accettati | project_virtual_session_engine_design.md:583-604 | "Plotone"/"Avamposto" non esistono come `mil_category` distinte: Stronghold copre il concetto (stessa fonte) |
| Disingaggio | 2026-09-23 | Solo le forze `Military` vere possono disingaggiarsi; ogni altro `Block` reale combatte fino alla fine | project_virtual_session_engine_design.md:639-644 | [V] `_can_disengage` Logic/Engagement_Resolver.py:1845 |
| N forze | 2026-09-23 | Una forza in contatto sovrapposto con più forze va risolta in una sola run con stato continuo (esempio concreto confermato dall'utente); il disingaggio è per-forza, non un flag globale | project_virtual_session_engine_design.md:802-817 | [V] `extra_forces` e `broken_forces`: Logic/Engagement_Resolver.py:267-268 e :1982 |
| Limiti Fase 6 | 2026-09-23 | Accettati come limiti dichiarati, non da correggere: una forza disingaggiata resta disponibile per altri ingaggi nella stessa sessione; le salve in volo a fine sessione estendono `t_end` invece di essere troncate | project_virtual_session_engine_design.md:822-825 | |

### Struttura della Missione (F0-F9)

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| Piano F0-F9 | 2026-10-05 | Approvato il piano della Missione con le fasi F0-F9 come scritte in `Piano_Implementazione_Missione.md` | project_mission_structure_decisions.md:37-46 | dettaglio delle fasi nel Piano committato (il §5 è registro di avanzamento: rimando) |
| Q1 | 2026-10-05 | Approvate le fasi e il loro ordine | project_mission_structure_decisions.md:48-49 | |
| Q2 | 2026-10-05 | Rimuovere `routes`/`starts`/`speeds` da `run_session`, ma solo a migrazione completa | project_mission_structure_decisions.md:48-49 | [V] la firma attuale è `run_session(order, forces_a, forces_b, ...)`: Logic/Session_Simulator.py:2190 |
| Q3 | 2026-10-05 | La salva su area va in una proposta separata, dentro la F7 | project_mission_structure_decisions.md:48-49 | |
| Q4 | 2026-10-05 | F0-F2 con agenti in parallelo | project_mission_structure_decisions.md:48-49 | scelta di metodo di esecuzione, non di design |
| D3 | 2026-10-05 | Operazione (facoltativa, blocchi diversi) ⊃ Missione (asset di UN blocco, ruoli, direttive, una rotta di riferimento con offset per asset); la missione è l'unità d'ingaggio, il blocco resta l'unità di appartenenza | project_mission_structure_decisions.md:10-13 | [V] `Mission`/`Operation` (Command/Mission_Types.py:923 e :1197) e `MissionForce` (Logic/Mission_Adapter.py:1649) |
| N2 | 2026-10-05 | `MissionWaypoint` CONTIENE un `Waypoint` (la Route resta geometrica); ETA pianificata nella missione ed effettiva nell'esito; azione "attendi"; solo condizioni pre-calcolabili | project_mission_structure_decisions.md:14-15 | [V] Command/Mission_Types.py:667 |
| N2.a | 2026-10-05 | Scelta C: unica raccomandazione non applicata come proposta | project_mission_structure_decisions.md:9 | contenuto di C NON descritto nella fonte: v. §3; il codice marca `WaypointRole`/`ActionKind` come "(N2.a)", Mission_Types.py:107-128 |
| N3 | 2026-10-05 | Livello comune Attacco/Trasporto/Posizionamento/Supporto, con i task propri di aria (più AWACS/Tanker/Transport), terra (più Fire_Support/Movement/Recon/Supply) e mare (più Patrol/Escort/Shore_Bombardment/Transport); bersaglio = asset/gruppo, punto/area, zona o nessuno, con provenienza (osservato+istante o stimato) | project_mission_structure_decisions.md:16-19 | rinomina `Retrait` → `Retreat` fatta nella stessa fase (stessa fonte, :19) |
| N1 | 2026-10-05 | Rimandata all'adapter | project_mission_structure_decisions.md:29 | |
| N3.f = B | 2026-10-05 | Due assi (postura invariata + tipo di missione) con tabella di compatibilità tipo → posture; i nuovi tipi non stanno sulla scala ordinata di `Ground_Action`/`Sea_Task` | project_mission_structure_decisions.md:31-35 | [V] `MISSION_TYPE_POSTURES` Context/Context.py:552-558, con "CONFERMATI DALL'UTENTE il 2026-10-05 (N3.f = B)" :556 |
| Ruoli | 2026-10-05 | I RUOLI sono posizioni nella formazione (aria lead/element_lead/wingman, terra lead/main/rear, mare lead/main/screen); strike/SEAD/scorta sono TIPI di missione; loadout e `AttackProfile` per asset | project_mission_structure_decisions.md:55-60 | [V] `FORMATIONS` Command/Mission_Types.py:241-243 |
| D2 | 2026-10-05 | Criteri pre-calcolabili e "fine di attività" senza cambio di rotta per i criteri di stato; criteri dichiarati nella missione; RTB sempre nella rotta aerea; esito per missione (completata/abortita+motivo/fallita/distrutta) e per asset; esito dell'Operazione da regola dichiarata | project_mission_structure_decisions.md:20-22 | [V] `MissionOutcome`/`OperationOutcome` Mission_Types.py:1290 e :1359 |
| D1 | 2026-10-05 | Presenti fermi prima della partenza e dopo la fine (postura di fine missione); i non impegnati sono presenti come bersagli; posizione persistente fra sessioni | project_mission_structure_decisions.md:23-24 | |
| D4 | 2026-10-05 | Sessioni disgiunte, durata parametro (default 2 h, max 4 h), missioni troppo lunghe rifiutate; fra sessioni solo processi di campagna; attività lunghe = sequenza di missioni con ordine permanente | project_mission_structure_decisions.md:25-26 | |
| D5 | 2026-10-05 | Rifornimento in volo solo vincolo di pianificazione, consumo anche nel tempo; rifornimento terra/mare fra sessioni | project_mission_structure_decisions.md:28-29 | |
| D6 | 2026-10-05 | Asset "pronto da t" con turnaround per classe (ricerca dedicata) e riparazione funzione del danno, anche per terra e mare | project_mission_structure_decisions.md:27-28 | |
| Missioni per blocco/asset | 2026-10-05 | Un blocco può avere più missioni nella stessa sessione, un asset una sola | project_mission_structure_decisions.md:60 | |
| F4a | 2026-10-05 | Missione alla velocità del più lento (regola A dell'utente) | project_mission_structure_decisions.md:72-73 | [V] `check_mission_speed` Logic/Mission_Adapter.py:1163 |
| F4b | 2026-10-08 | Missioni dello stesso blocco ingaggiano e disingaggiano separatamente | project_mission_structure_decisions.md:73-79 | [V] `MissionForce` Mission_Adapter.py:1649, `MissionForce.unassigned` :1720 |
| Punto 2 (F4b+) | 2026-10-11 | Ripartizione del fuoco = dominio di coordinamento blocco OPPURE Operazione (unione transitiva, residuo incluso; opzione D); saturazione e ripartizione contano le salve del dominio, tetto per tiratore e L2 invariati, condivisione istantanea | project_mission_structure_decisions.md:84-89 | [V] `coordination_domains` Logic/Mission_Adapter.py:1751; `coordination_of` in Engagement_Resolver.py:1982 |
| Punto 3 (F4b+) | 2026-10-11 | Rilevamenti condivisi = opzione B: `seen_by`+`identified_by` condivisi nello stesso dominio, istantanei, nessun cueing del tiro | project_mission_structure_decisions.md:87-89 | cueing rinviato con la Fase 0 C2/AWACS |
| S3/S5 | 2026-10-11 | Test riprogettati: S3 frazione persa + rapporto di scambio con soglia statistica con stealth; S5 default = maggioranza al 1° strato + invarianti, variante a erosione dichiarata | project_mission_structure_decisions.md:90-92 | stato delle unità e dei numeri: rimando, `Istruzioni` §14 |
| Postura nell'esito | 2026-10-11 | La postura entra nell'esito di forza con la F5, non prima | project_mission_structure_decisions.md:105-106 | [V] `SessionOutcome.postures` Command/Session_Types.py:420 e :444 |
| F8 | 2026-10-21 | Decisioni 17-27 della sessione/campagna come raccomandate; F8d (logistica) esclusa | project_mission_structure_decisions.md:114 | elenco individuale non riprodotto nella memoria: sta in `Proposta_F8_Sessione_Campagna.md` (committata); logistica ancora aperta in Stato_Progetto_DES.md §4 |

### Bingo carburante e rientri (G0-G5)

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| Carburante (unità) | 2026-09-23 | Il carburante si misura come frazione del carico pieno [0,1], non in kg, perché solo gli aerei hanno una capacità di serbatoio nei registri | project_virtual_session_engine_design.md:564-569 | decisione di design nata fuori dal briefing e confermata dall'utente (stessa fonte) |
| Carburante (aerei) | 2026-09-23 | Consumo degli aerei dal range del loadout assegnato con fattore 2× dichiarato (il range è un raggio andata+ritorno); assegnare un loadout fa il pieno | project_virtual_session_engine_design.md:559-569 | |
| Carburante (navi) | 2026-09-23 | Navi a propulsione nucleare: carburante `None` (non modellato) | project_virtual_session_engine_design.md:570-571 | |
| Carburante (registri) | 2026-09-23 | `fuel_efficiency` dei registri non è un tasso di consumo e non si usa | project_virtual_session_engine_design.md:571-573 | |
| Bingo (nuovo modello) | 2026-10-15 | Approvato il modello a piano G0-G5: riserva = 5 min alla massima spinta; soglia = resto della rotta + riserva; classificazione per geometria; alberi di decisione per trasferimento e per combattimento | project_bingo_reverse_route_decision.md:24-51 | proposta dell'utente, approvata (stessa fonte) |
| F6-B2bis | 2026-10-15 | La regola 1,2 × ritorno si committa come passo intermedio e sarà sostituita; la meccanica di rientro a ritroso si riusa; "stessa base" = stesso blocco base o punti entro 3 km | project_bingo_reverse_route_decision.md:11-22 | [V] `BINGO_RETURN_FACTOR = 1.2` Logic/Fuel_Model.py:603; `AIR_BASE_AREA_RADIUS_M = 3_000.0` Mission_Adapter.py:387 |
| G1 (strada A) | 2026-10-15 | La riserva è "5 minuti alla massima spinta militare", stima non tarata (F-16C ~12%, F-15C ~8%, A-10C ~5% del carburante interno); ripiego sul regime `'max'` del loadout quando il dato manca | project_bingo_reverse_route_decision.md:24-36 | i valori di `emergency` del registro sono numericamente da spinta militare: arretrato, non corretto |
| G2 | 2026-10-16 | Trasferimento = task Transport (categoria TRANSPORT); tutto il resto, AWACS e Tanker compresi, segue la regola di combattimento; un'opzione di rientro è raggiungibile se il residuo basta per il solo percorso (la riserva si può consumare); G2 si applica solo alla partenza | project_bingo_reverse_route_decision.md:66-73 | senza base raggiungibile: base più vicina e regole F6-A; campo "equipaggio recuperato" nell'esito |
| Regimi | 2026-10-16 | `emergency` = massima spinta possibile per un tempo limitato dall'asset; regola futura = `emergency` per min(`DISENGAGE_TIME`, `speed_data['emergency']['time']`), poi `combat` | project_bingo_reverse_route_decision.md:53-60 | non implementata finché `time` del registro non è corretto; [V] `DISENGAGE_TIME = 300.0` Fuel_Model.py:1038 |
| G3 | 2026-10-17 | Esaurimento in ingaggio (contatore a zero, l'aereo prosegue) accettato fino al G4; il limite "un solo consumo d'ingaggio per sessione" si risolve nel G4; la regola WW2 futura vale anche per la riserva G1; etichetta `'engagement'` in `FuelEvent.regime` confermata | project_bingo_reverse_route_decision.md:74-79 | |
| G4 (proposta) | 2026-10-17 | Approvata la proposta G4: G4a episodi d'ingaggio (finestre unite se condividono una forza e si sovrappongono entro `EPISODE_GAP` = 300 s; un solo consumo d'ingaggio per episodio) e G4b ri-pianificazione a fine episodio | project_bingo_reverse_route_decision.md:80-87 | [V] `G4_EPISODES`/`G4_REPLAN` Session_Simulator.py:884 e :894; `EPISODE_GAP = FM.DISENGAGE_TIME` :929 |
| G4a+G4b | 2026-10-17 | Approvati con l'uscita di scena senza basi: l'aereo comparso in volo senza basi del lato ripercorre la rotta fino al punto di comparsa ed esce di scena (`BINGO_EXIT`); alla partenza restano le regole F6-A | project_bingo_reverse_route_decision.md:88-90 | [V] `G4_OFF_SCENE_EXIT` Session_Simulator.py:900; `BINGO_EXIT` Fuel_Model.py:1251 |
| G5 | 2026-10-18 | Approvato: S26 riorganizzato (stessi risultati) e S27-DOUBLE doppio ingaggio (siti terrestri a tiro del marcatore, NON intercettori aerei: limite dichiarato); proposte rinviate alla prossima fotografia: togliere S26 `switch_off`, rinominare `reverse_off` | project_bingo_reverse_route_decision.md:93 | stato e fotografie: rimando, `Istruzioni` §14 |
| B2 (pendenti) | 2026-10-15 | Restano da confermare: validatore fuori da `run_session`, nessuna salva dopo il bingo; resta da decidere F6-B3 (S24-GLIDE con bingo di default) | project_bingo_reverse_route_decision.md:96-98 | pendenti, non decisioni prese; non risultano in Stato_Progetto_DES.md §3 |

### Gerarchia C2 e modello temporale della campagna

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| DCS/sintetico (framing) | 2026-09-08 | La campagna distingue due sorgenti di evento: sessioni DCS real-time giocate e sessioni sintetiche che estrapolano il numero realistico di asset | project_campaign_temporal_model_dcs_vs_synthetic.md:11-23 | il frammento resta valido; la domanda aperta sulla struttura a turni del lato sintetico è **superata** da project_c2_hierarchy_design.md (2026-09-17: la sessione è l'unità, esecuzione interleaved); il draft Igo-Ugo Blue/Red (:30-38) resta solo sfondo |
| C2 (gerarchia) | 2026-09-17 | Due livelli: un `C2_Manager` globale per lato (2 in un conflitto a due) e un `C2_Region_Manager` per coppia (lato, regione), con la stessa forma a 5 funzioni | project_c2_hierarchy_design.md:32-36 | [V] nessuno dei due esiste: `Command/` ha solo i 5 moduli di tipi (glob `Command/*.py`) |
| C2 (targeting) | 2026-09-17 | Il C2 regionale propone la lista bersagli, quello globale approva, cancella o modifica; il ciclo di richiesta di modifica all'indietro è "da valutare", non deciso | project_c2_hierarchy_design.md:36 | resta aperto (stessa fonte, :76) |
| C2 (indirizzo) | 2026-09-17 | Indirizzo strategico per regione e per dominio (aria/terra/mare) verso Attack/Maintain/Defense/Retreat, guidato da morale, perdite per tipo e ruolo, produzione e riserve | project_c2_hierarchy_design.md:38-39 | |
| Sessione (discriminante) | 2026-09-17 | DCS vs virtuale si distingue dalla presenza/assenza di slot di giocatori umani (binario, operativo), non dal numero di asset | project_c2_hierarchy_design.md:42-43 | |
| Sessione (cadenza) | 2026-09-23 | Dopo ogni sessione DCS il motore esegue 6 sessioni virtuali prima/dopo la sessione successiva | project_c2_hierarchy_design.md:44 | il "3" dello stesso diagramma (rapporto 3:6) non è stato riconfermato: non usarlo come dato |
| Sessione (offset) | 2026-09-17 | Lo scarto fra sessione DCS e sessioni virtuali è di 1-2 ore | project_c2_hierarchy_design.md:45 | corregge il "1-20 h" letto dal PDF: la fonte dichiara l'errore |
| Sessione (esecuzione) | 2026-09-17 | Esecuzione interleaved e guidata dal giocatore: alla sua uscita la campagna chiede se chiudere in anticipo le missioni residue, esegue le sessioni virtuali dovute e aggiorna tutto lo stato prima di procedere | project_c2_hierarchy_design.md:46 | sostituisce il calendario pre-costruito `Session_Mission_Planner.build_session_calendar()` |
| Ciclo C2 | 2026-09-17 | Il ciclo analisi → piano prima e analisi dopo gira prima e dopo OGNI sessione, non una volta per unità di tempo | project_c2_hierarchy_design.md:47 | |
| Sessione (condivisa) | 2026-09-17 | Una sessione contiene le missioni di entrambi i lati; il nascondimento dei dati del lato nemico nella sessione condivisa è rinviato | project_c2_hierarchy_design.md:48 | |
| Persistenza (chiave) | 2026-09-18 | Il `mission_id` di primo livello di `Campaign_State` si rinomina `session_id`; `mission_id` scende a identificare la singola missione dentro la sessione; migrazione insieme al pacchetto `Command/`, non prima | project_c2_hierarchy_design.md:63-65 | **non implementata**: Campaign_State.py:143-176 usa ancora `mission_id` come chiave di primo livello [V] |
| Theater_Session_Manager | 2026-09-18 | Arbitro di campagna deliberatamente "dumb": assembla la sessione, decide tipo e istante, lancia il ciclo C2 simmetrico, possiede `session_id`, aggiorna lo stato dopo la sessione, sarà il punto del futuro fog-of-war | project_c2_hierarchy_design.md:67-74 | non esiste nel codice [V]; dottrina e targeting restano nei C2 di lato |
| Stato post-sessione | 2026-09-23 | Dopo ogni sessione, DCS o virtuale, la campagna aggiorna il proprio stato (perdite e consumi inclusi) e riarma gli asset prima della pianificazione della successiva | project_c2_hierarchy_design.md:73 | parole dell'utente citate nella fonte; non implementato (manca l'arbitro) |
| Cleanup | 2026-09-17 | Approvato il cleanup: cancellare `Context/Coalition.py`, eliminare `CommandControl` da `Scenario_Manager` estraendone prima il docstring, rinominare/eliminare `Manager.py` per liberare il nome `C2_Manager`, aggiornare la wiki c2-planner | project_c2_hierarchy_design.md:50-54 | **non eseguito**: esistono ancora Coalition.py, `CommandControl` (Logic/Scenario_Manager.py:27) e Source/Manager.py [V] (v. §3) |

### Modello di rotta unico

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| Q1.1 | 2026-09-22 | `DataType.Route`/`Edge`/`Waypoint` è l'unico modello di rotta del dominio (conferma della decisione di agosto 2026) | project_route_model_unification_plan.md:31-36 | [V] `travelTimeToEdge`/`positionAtTime`: DataType/Route.py:102 e :111; la Q1 è anche in project_virtual_session_engine_design.md:174-188 |
| Q1.2 | 2026-09-22 | I modelli interni ai due Route Manager restano stato di lavoro privato dell'algoritmo di ricerca e non escono mai dal loro modulo | project_route_model_unification_plan.md:37-42 | |
| Q1.3 | 2026-09-22 | La conversione avviene in un solo punto, l'uscita pubblica del path-finding, in direzione unica interno → canonico (nessun adattatore bidirezionale) | project_route_model_unification_plan.md:43-44 | [V] `Logic/Route_Adapter.py:106` e :200 |
| Q1.4 | 2026-09-22 | `Air_Route_Manager.Route` è duplicazione pura e sparisce; `Ground_Route_Manager.Waypoint`/`Edge` restano perché sono un grafo, non una rotta | project_route_model_unification_plan.md:45-47 | |
| Fase 1 (frontiera) | 2026-09-22 | `Logic/Route_Adapter.py` + `RoutePlanner.calcCanonicalRoute` + `NavigationGraph.find_canonical_route` come uniche uscite pubbliche; `Edge` robusto ai segmenti degeneri (salita verticale) | project_route_model_unification_plan.md:51-80 | [V] Air_Route_Manager.py:1545 e Ground_Route_Manager.py:123 |
| Fasi 2-5 (piano) | 2026-09-22 | Piano: migrare `visualizer.py` al tipo canonico, collegare la pianificazione a `Military.air_defense_threats()`, rendere private le classi interne, `Contact_Scheduler` consuma solo il canonico | project_route_model_unification_plan.md:82-113 | la fonte si ferma alla Fase 1: stato delle fasi 2-5 non aggiornato (v. §3); [V] il ponte esiste: Block/Military.py:552 |
| Sistema di riferimento | n.d. | Resta aperto: piano cartesiano locale per teatro vs coordinate geodetiche | project_route_model_unification_plan.md:115-118 | non è una decisione presa; il tipo canonico usa `Point3D` in metri e non prende posizione |
| `calcLength` | 2026-09-22 | Chiuso: il commento era il bug, il codice resta invariato (distanza 3D anche per il ground) | project_virtual_session_engine_design.md:460-469 | |
| Superata (Route locale Air) | 2026-08-21 | "Lato aereo: tenere le classi locali di `Air_Route_Manager`" | project_fase2_design_decisions.md:29-38 e :59 | **superata da Q1 (2026-09-22)**: le classi locali restano solo come stato privato della ricerca |

### Modulo mappe

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| Mappe (perimetro) | 2026-09-29 | Realizzare un modulo di gestione mappe dalla documentazione DCS fornita dall'utente, come base per volumi effettivi (morfologia del terreno) e per il calcolo delle rotte | project_map_module_plan.md:11-19 | [V] la fonte è in repo: `Analysis/Document/Documentazione e Guida Mappe DCS World.docx`; il file dichiara di non averlo ancora letto |
| Mappe (ordine) | 2026-09-29 | Non iniziare il modulo mappe prima che siano definiti con l'utente i dettagli del calcolo delle rotte: ordine 1) rotte, 2) mappe, 3) volumi con terreno e rotte | project_map_module_plan.md:21-24 | vincolo esplicito: pertanto il tema resta fermo finché il pianificatore è aperto |
| Mappe (servizio comune) | 2026-10-18 | Perimetro esteso: informazioni orografiche e topografiche come servizio comune a DES, adapter/API verso DCS e altri simulatori, logica tattica e strategica, pianificatore delle missioni e delle rotte | project_map_module_plan.md:26-33 | motivo dichiarato: oggi il DES usa solo distanza 3D su `position.z`, senza modello del terreno né linea di vista |

### DCE e adapter DCS

La fonte di questo tema (`project_dce_analysis.md`, 2026-09-18) **non registra decisioni dell'utente**: riporta
conclusioni verificate sul codice di DCE e raccomandazioni dell'analisi. Le righe sono quindi etichettate V (vincolo
verificato) e R (raccomandazione), non D. Nessuna conferma dell'utente è annotata nel file.

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| V-DCE-1 | 2026-09-18 | DCE non gira dentro DCS: gira in `luae.exe` lanciato da `.bat`; dentro DCS resta solo `EventsTracker.lua`, che a `S_EVENT_MISSION_END` scrive 3 file | project_dce_analysis.md:20-26 | vincolo di architettura dell'adapter |
| V-DCE-2 | 2026-09-18 | DCE non usa il `debrief.log` nativo (ne ha copiato lo schema); il `debrief.log` reale è molto più ricco (stato finale di ogni unità, `linked_event_id` con la catena shot→hit→kill→score) | project_dce_analysis.md:27-46 | dettaglio già in `documentazione_dcs/ANALISI_DCE.md` §2.5 |
| V-DCE-3 | 2026-09-18 | Il `.miz` è l'interfaccia principale di scrittura verso DCS: lo stato vive fuori e va iniettato rigenerando la missione; un'unità non è istanziabile in stato intermedio | project_dce_analysis.md:47-49 | |
| V-DCE-4 | 2026-09-18 | I warehouse sono accessibili via scripting da DCS 2.8.8; la nebbia è runtime da 2.9.10; le nuvole restano solo nel `.miz` | project_dce_analysis.md:50-55 | corregge un'annotazione precedente dell'analisi |
| V-DCE-5 | 2026-09-18 | Il `Mission State Save` nativo (DCS 2.9.14.8222) è il primo punto da chiarire prima di progettare la pipeline di persistenza | project_dce_analysis.md:56-60 | non approfondito nella fonte |
| V-DCE-6 | 2026-09-18 | L'ambiente Hooks non è sandboxato e persiste fra missioni, ma non vede gli eventi di combattimento: serve un'architettura ibrida Mission Scripting + Hooks | project_dce_analysis.md:61-65 | |
| V-DCE-7 | 2026-09-18 | Il punto fragile di DCE è l'identità: rigenerando il `.miz` cambiano i mission ID, quindi per Warfare-Model serve un ID di dominio stabile trasportato nel nome in posizione parsabile | project_dce_analysis.md:66-69 | coerente con `DamageEvent.source_id`/`target_id` di dominio |
| R-DCE-1 | 2026-09-18 | Usare entrambi i canali di raccolta: `debrief.log` (che non riporta lo scenery distrutto) più uno script in-missione | project_dce_analysis.md:45-46 | raccomandazione, non decisione registrata |
| R-DCE-2 | 2026-09-18 | Valutare `pydcs` prima di scrivere codice di generazione `.miz` (scrive `mission.version = 20`, i file reali misurati sono 22 e 23) | project_dce_analysis.md:89-95 | raccomandazione |
| R-DCE-3 | 2026-09-18 | Tre parti di DCE da riusare come riferimento: `DC_Weather.lua` (meteo sinottico), `DC_Tactical.commander()`/`airDirective()` (forma dell'indirizzo strategico), `camp_triggers` (DSL di eventi di campagna) | project_dce_analysis.md:74-87 | raccomandazione; il primo sostituirebbe il placeholder `Logic/Meteo_Analysis.py` |

### Combat power e priorità

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| Combat power (aereo) | 2026-09-11 | Un blocco aereo ha un solo aggregato di combat power replicato su tutti i task (i task aerei sono ruoli, non posture esclusive); si usa `combat_score`/`get_aircraft_combat_score`, mai `combat_score_target_effectiveness` | project_priority_calc_combat_power_redesign.md:54-58 | proposta dell'analista sovrascritta dall'utente con questo vincolo (stessa fonte) |
| Priorità per categoria | 2026-09-11 | Priorità separate per `mil_category`: `get_blocks_by_criteria(mil_category=...)` più `get_priority_lists_by_mil_category` | project_priority_calc_combat_power_redesign.md:70-90 | confrontare una Company con una Division sulla stessa scala non è tatticamente significativo |
| Urban | 2026-09-11 | `Urban` è un blocco logistico/strategico a tutti gli effetti (produce `hr`, incide sul morale): classificazione intenzionale, cornice Douhet | project_priority_calc_combat_power_redesign.md:40-42 | era un diff non attribuito: l'utente ha confermato che era una sua modifica |
| #4 (geometria) | 2026-08-21 | `Cylinder` è il modello geometrico delle minacce antiaeree; un modello più accurato è un upgrade futuro; `Threat`/`Sphere`/`Hemisphere`/`Volume` sono deprecati | project_fase2_design_decisions.md:40-41 | |
| #2 (blocchi) | 2026-08-21 | Riscrivere `Production`/`Storage`/`Transport`/`Urban` sul modello di `Military.py`, con il modello logistico dichiarato (`Resource_Manager`, `Payload` con `hs`/`hc`/`hb`) | project_fase2_design_decisions.md:18-27 | [V] le 4 classi sono state riscritte (project_virtual_session_engine_design.md:646-653) |
| #1 (Structure) | 2026-08-21 | `Structure` resta in roadmap e va sviluppato, non deprecato | project_fase2_design_decisions.md:15-16 | |
| Scoperta 3 | 2026-09-15 | Aggiungere `physical_characteristics` per modello anche agli Aircraft (inversione della proposta dell'analista, richiesta dall'utente); il popolamento dati non è rimandabile | project_fase2_recon_combat_power_plan.md:26-35 | [V] `AIRCRAFT_PHYSICAL_CHARACTERISTICS` Asset/Aircraft_Data.py:3628 e Context.py:134 |
| Q1 (bucket) | 2026-09-16 | La dimensione fisica resta nel bucket di calibrazione `(asset_type, dimensione)` come proxy statistico; `min_samples = 3` | project_fase2_recon_combat_power_plan.md:56-60 | [V] `min_samples` in Context/Combat_Power_Estimation.py:125 |
| Q2 (efficiency) | 2026-09-16 | Quando l'efficienza del bersaglio è ignota si usa `1.0` (ipotesi prudenziale: sottostimare il nemico rilevato è peggio) | project_fase2_recon_combat_power_plan.md:62 | |
| Q6 (stima) | 2026-09-16 | Stima istantanea per ciclo, nessun accumulo né decadimento; `get_recon_reports` chiamato una sola volta per sweep | project_fase2_recon_combat_power_plan.md:70 | |
| Q7 (Neutral) | 2026-09-16 | Neutral non è mai osservatore e mai bersaglio militare; può comparire come osservato solo se chiamato esplicitamente fuori dal ciclo di priorità | project_fase2_recon_combat_power_plan.md:72 | guard primario in `update_military_priorities`; il guard è poi sparito da `build_recon_cp_snapshot` (project_region_tactical_refactor_plan.md:117) |
| `use_recon` | 2026-09-16 | Catena fog-of-war completa con default `False` ovunque; attivarla nel ciclo di simulazione reale è una decisione applicativa separata | project_fase2_recon_combat_power_plan.md:157-159 | |
| AAA in due liste | 2026-09-16 | Rimuovere `AAA` dalla lista `tc.ARMORED` di `TARGET_CLASSIFICATION`: resta solo in `AIR_DEFENSE` | project_fase2_recon_combat_power_plan.md:78 | richiesta esplicita dell'utente; non si complica la classificazione per il caso ZSU |
| Q3 (SAM/AAA/EWR) | 2026-09-22 | Il combat power 0 di SAM/AAA/EWR è la definizione (la tabella misura fuoco e manovra terra-terra), non un bug; la potenza antiaerea mancante è una dimensione separata `Military.air_defense_power()` in [0,1] con aggregazione `1 - prod(1 - d_i)`, NON confrontabile con la combat power | project_virtual_session_engine_design.md:225-247 | [V] Block/Military.py:613; la costante 3 è documentata in `GROUND_COMBAT_EFFICACY` (stessa fonte :226-230) |
| SEAD | 2026-09-22 | Nel ramo `target_cp <= 0`, solo per attaccante aereo, la priorità legge `air_defense_power` e mappa [0,1] → [0.1, 10.0]; attaccanti terra e mare restano al floor 0.1 | project_virtual_session_engine_design.md:440-455 | [V] Logic/Tactical_Evaluation.py:759-766; la memoria non annota una conferma esplicita dell'utente (v. §3) |
| `MIN_EFFECTIVE_HIT_DAMAGE` | 2026-09-22 | Confermata la costante 1: un colpo a segno ha sempre un effetto minimo, anche contro infrastrutture con `destroy_capacity` quasi nulla | project_virtual_session_engine_design.md:456-459 | [V] Logic/Damage_Model.py:86 |

### Refactoring Region (analizzatore/valutatore)

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| Premessa | 2026-09-16 | Le 16 funzioni di carattere strategico/tattico di `Region.py` vanno spostate nei moduli dedicati, lasciando in `Region` solo le 8 di stato/orchestrazione, in vista di analizzatore, valutatore e pianificatore | project_region_tactical_refactor_plan.md:11-13 | proposta dell'utente; verifica dell'analista: nessuna delle 16 ha bisogno di `Region` (:17-21) |
| 1 | 2026-09-16 | Due moduli tattici separati: `Tactical_Analysis.py` (8 funzioni di analisi, leggero) e `Tactical_Evaluation.py` esteso (7 funzioni di scoring, pesante), con import lazy del secondo da `Region` | project_region_tactical_refactor_plan.md:37-40 | motivo misurato: costo di import di `Aircraft_Data`; [V] Tactical_Analysis.py esiste e non usa `lru_cache` (:232) |
| 2 | 2026-09-16 | Nuovo `Context/Doctrine.py` per `DEFAULT_WEIGHT_PRIORITY_TARGET` e il suo validatore | project_region_tactical_refactor_plan.md:40 | [V] Context/Doctrine.py:16 e :32 |
| 3 | 2026-09-16 | In `Strategical_Evaluation.py` eliminare il codice-esempio morto e trasformare gli 11 stub in `NotImplementedError` (documentano l'architettura voluta) | project_region_tactical_refactor_plan.md:41 | [V] Logic/Strategical_Evaluation.py:35 sgg. |
| 4 | 2026-09-16 | La fase del nucleo di scoring ha un test di caratterizzazione numerica prima/dopo, oltre alla copertura dei test spostati | project_region_tactical_refactor_plan.md:42 | |
| Caching | 2026-09-16 | Eliminare tutte le `@lru_cache` dalle funzioni spostate, per avere contesti di valutazione isolati (what-if) | project_region_tactical_refactor_plan.md:57-63 | raccomandazione del piano adottata, non richiesta esplicitamente dall'utente (stessa fonte, :44-46) |
| Non costruiti | 2026-09-16 | Analizzatore di informazioni, valutatore/decisore e pianificatore di missioni restano fuori: il refactoring predispone la separazione, non li implementa | project_region_tactical_refactor_plan.md:139-141 | [V] nessun `Strategical_Analysis.py`; stub `NotImplementedError` in Strategical_Evaluation.py |

### Documentazione (atlante dei diagrammi, guida concettuale)

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| Manualetto | 2026-09-23 | Al termine dello sviluppo del motore, un manualetto Markdown che spieghi architettura generale e di dettaglio e includa tutti i diagrammi utili (UML e non solo testo): quattro strati, flusso dati, sequenze della coda eventi, classi di dominio, perché delle scelte (DES vs tick, salva di Hughes, RNG seedato) | project_virtual_session_engine_design.md:764-777 | realizzato nel `Manuale_Motore_DES/` (capitoli 02-11c), che segue la struttura a strati; la fonte non fissa posizione né struttura finale e non rimanda al manuale in modo esplicito |
| Manualetto (modello) | 2026-09-23 | Per quel lavoro: Sonnet con effort alto, non un agente Opus | project_virtual_session_engine_design.md:779-782 | **superata**: dal 2026-12-05 in Warfare-Model non si usano modelli Claude (`Istruzioni` §9.1); il deliverable resta valido, il vincolo di modello no |
| Atlante (impianto) | 2026-10-29 | Integrare nel manuale DES diagrammi a livelli progressivi (classi, strutture dati, metodi, chiamate, interazione fra moduli), perimetro = tutto il core DES, non solo il pilota | project_atlante_diagrammi_manuale_des.md:11-12 | [V] il capitolo esiste: Manuale_Motore_DES/11_Atlante_Diagrammi.md |
| Atlante (Mermaid) | 2026-10-29 | Solo Mermaid, niente Java/PlantUML/Node sulle macchine del progetto: nessun renderer, la sintassi la verifica l'utente in Obsidian | project_atlante_diagrammi_manuale_des.md:12 | vincolo operativo esplicito; vale anche per i diagrammi futuri |
| Atlante (forma) | 2026-10-29 | `classDiagram` selettivi più una tabella completa con `:riga`; atlante come capitolo nuovo; nessuna colonna "Livello" nell'Elenco (riscriverebbe 56 righe) | project_atlante_diagrammi_manuale_des.md:12 | |
| Atlante (scala) | 2026-10-29 | Scala L0-L4: L0 contesto, L1 architettura (grafo reale degli import), L2 moduli (classi/API + tabella), L3 interazione (sequenze), L4 algoritmo (i D1-D56 esistenti, intatti) | project_atlante_diagrammi_manuale_des.md:14-15 | la fonte non dice se la scala è una decisione dell'utente: la tratto come impianto concordato |
| Atlante (limiti) | 2026-10-30 | Valutati i «Limiti e domande» degli atlanti: `target_destroyed` su POINT/AREA solo documentato; rimandati provenienza del turnaround in `ReadyRecord`, unicità di `session_id` nel ledger, normalizzazione di `SessionOutcome`, consolidamento di `_domain_id`/`_TIME_EPS` | project_atlante_diagrammi_manuale_des.md:22 | decisioni dell'utente su un lavoro già eseguito: rimando allo stato in `Istruzioni` §14 |
| Atlante (strumenti) | 2026-10-29 | Il pilota usa uno strumento di inventario in sola lettura (`_strumenti/inventario.py`: `--dipendenze`, `--chiamate`, `--controlla`, poi `--tabella` e `--copertura`) | project_atlante_diagrammi_manuale_des.md:18 | [V] il file esiste: Manuale_Motore_DES/_strumenti/inventario.py |
| Guida concettuale | 2026-11-20 | Restano le etichette `[S/D]` e i riferimenti `[B 9.1]`/`[B 9.2]`; assente la formula "da confermare" | project_dwell_dw9_estensione.md (via blocco A) | **già nel blocco A** (`F5_A.md`, tema "Guida concettuale e S36", voci Q10, `[S/D]`, `[B 9.1]/[B 9.2]`): non duplicata qui; rimando: Stato_Progetto_DES.md §5 |

## 2. Righe di copertura per F5_Copertura_Memoria.md

| File | Destinazione |
|---|---|
| project_virtual_session_engine_design.md | Registro_Decisioni.md: Architettura del motore DES (voci 1-4, DES, Lanchester, P1/R1/R2/R3/R4, S12-S18, disingaggio, N forze, limiti Fase 6), modello di rotta (Q1, `calcLength`), bingo/carburante (unità frazione, 2×, navi, `fuel_efficiency`), Documentazione (manualetto); dettaglio tecnico delle fasi 1-7 già in `Architettura_esecuzione_sessioni_virtuali_ANALISI.md` e nel manuale; avanzamento fasi e suite superati da `Istruzioni` §14 e Stato_Progetto_DES.md |
| project_mission_structure_decisions.md | Registro_Decisioni.md: Struttura della Missione (piano F0-F9, Q1-Q4, D1-D6, N1-N3, N2.a, N3.f=B, ruoli, missioni per blocco/asset, F4a, F4b, punti 2-3, S3/S5, postura, F8); dettaglio delle fasi e delle decisioni F8 17-27 già in `Piano_Implementazione_Missione.md`, `Proposta_Struttura_Missione_Decisioni.md`, `Proposta_F8_Sessione_Campagna.md`, `F4_Differenze_Scenari.md` |
| project_bingo_reverse_route_decision.md | Registro_Decisioni.md: Bingo carburante e rientri (modello G0-G5, F6-B2bis, G1, G2, regimi, G3, G4, G4a+G4b, G5, B2 pendenti); stato (approvazioni, fotografie 770→918) superato da `Istruzioni` §14; dettaglio G4 in `Proposta_G4_Ri_scheduling.md` |
| project_c2_hierarchy_design.md | Registro_Decisioni.md: Gerarchia C2 e modello temporale (C2 gerarchia/targeting/indirizzo, sessione discriminante/cadenza/offset/esecuzione/condivisa, ciclo C2, chiave `session_id`, Theater_Session_Manager, stato post-sessione, cleanup); TASK 1 e TASK 2 sono lavoro fatto (stato: codice) e non voci di design; dettaglio Fase A già nel codice (`Region.build_info_report`, `Command_Types.RegionInfoReport`) |
| project_campaign_temporal_model_dcs_vs_synthetic.md | **superato**: la domanda centrale (struttura a turni del lato sintetico) è risolta da project_c2_hierarchy_design.md (2026-09-17: la sessione è l'unità temporale, esecuzione interleaved); resta solo il framing DCS/sintetico (2026-09-08), registrato in una riga della Gerarchia C2 |
| project_route_model_unification_plan.md | Registro_Decisioni.md: Modello di rotta unico (Q1.1-Q1.4, Fase 1, piano fasi 2-5, sistema di riferimento aperto); il "come" è in `Logic/Route_Adapter.py` e nel manuale (capitolo 04); stato delle fasi 2-5 non aggiornato nella memoria |
| project_map_module_plan.md | Registro_Decisioni.md: Modulo mappe (perimetro 2026-09-29, ordine dei lavori, perimetro esteso 2026-10-18); il .docx sorgente è in `Analysis/Document/`, non letto |
| project_dce_analysis.md | Registro_Decisioni.md: DCE e adapter DCS (V-DCE-1..7, R-DCE-1..3) **come vincoli e raccomandazioni, non decisioni**; l'analisi completa è già in `documentazione_dcs/ANALISI_DCE.md` e `COMPRENSIONE_PERSISTENZA_DCS.md` (committati): qui solo le conclusioni di design |
| project_fase2_design_decisions.md | Registro_Decisioni.md: Modello di rotta (#3 del 2026-08-21, superata da Q1) e Combat power e priorità (#1 `Structure`, #2 blocchi, #4 `Cylinder`); #5 superata (`get_region_intelligence_efficiency` eliminata); #6/#7 sospese dall'utente; #8/#9 sono pulizie fatte (stato: codice) |
| project_fase2_recon_combat_power_plan.md | Registro_Decisioni.md: Combat power e priorità (Scoperta 3, Q1, Q2, Q6, Q7, `use_recon`, AAA in due liste); incidente di affidabilità della sessione 2026-09-16 (:15-17) e le fasi 1-5 (:74-159) sono lavoro fatto, non voci di design: rimando al codice (`Context/Combat_Power_Estimation.py`, `Logic/Tactical_Analysis.py`) |
| project_priority_calc_combat_power_redesign.md | Registro_Decisioni.md: Combat power e priorità (aggregato aereo unico, priorità per `mil_category`, `Urban` intenzionale); Fase 0/Fase 1 sono correzioni fatte (stato: codice); la domanda aperta sull'azione per ground/sea è stata chiusa dalla Fase 2 del piano recon (:77) |
| project_region_tactical_refactor_plan.md | Registro_Decisioni.md: Refactoring Region (premessa, decisioni 1-4, caching, componenti non costruiti); l'avanzamento 8/8 e i commit sono lavoro fatto: rimando al codice (`Logic/Tactical_Analysis.py`, `Context/Doctrine.py`) |
| project_atlante_diagrammi_manuale_des.md | Registro_Decisioni.md: Documentazione (impianto a livelli, solo Mermaid, forma del capitolo, scala L0-L4, limiti 2026-10-30, strumento di inventario); i D57-D129, i commit e il push sono stato: rimando a `Manuale_Motore_DES/11*` e `Istruzioni` §14 |

## 3. Note del redattore

**Non verificato, non nelle fonti, o dubbi:**

- **Date non annotate.** Le quattro decisioni iniziali del motore (memoria `project_virtual_session_engine_design.md`
  :48-53) non hanno data propria: ho usato il 2026-09-21, data del documento di architettura. Lo stesso per la
  "premessa" del refactoring Region (ho usato il 2026-09-16, data della sessione) e per N3.f = B, che il frontespizio
  della memoria colloca al 2026-10-05 mentre il corpo non lo data.
- **N2.a = C**: la memoria dice che è l'unica raccomandazione non applicata come proposta, ma **non descrive il
  contenuto di C**. La voce resta senza contenuto tecnico; va recuperata da `Piano_Implementazione_Missione.md` o dalla
  Proposta della Missione, non rilette in questo compito. Nel codice `WaypointRole` e `ActionKind` citano "(N2.a)" ma il
  riferimento non basta a ricostruire la scelta.
- **Decisioni F8 17-27**: la memoria registra solo "come raccomandate, F8d esclusa"; l'elenco individuale non è nel file.
  Non ho riprodotto le singole voci, che stanno in `Proposta_F8_Sessione_Campagna.md` (committata).
- **DCE**: nessuna decisione dell'utente è registrata in `project_dce_analysis.md`. Il tema è coperto con vincoli
  verificati (V) e raccomandazioni (R), dichiarati come tali nella tabella; se il registro vuole solo decisioni, il tema
  va lasciato fuori o marcato "nessuna decisione".
- **SEAD (2026-09-22)**: la memoria, prima di chiudere i tre punti aperti, scriveva "resta da fare in Fase 4 (SEAD), da
  confermare con l'utente"; poi lo riporta come "FATTO". La conferma esplicita dell'utente **non è annotata**. La voce è
  in tabella, ma con questa riserva.
- **Scala L0-L4 dell'atlante**: la fonte elenca le scelte confermate dell'utente e, separatamente, "la scala dei
  livelli"; non è scritto che la scala sia stata decisa dall'utente. L'ho trattata come impianto concordato.
- **Stato delle fasi 2-5 dell'unificazione del modello di rotta**: `project_route_model_unification_plan.md` si ferma
  alla Fase 1 (2026-09-22) e non risulta aggiornato. Non ho verificato se le fasi successive siano state eseguite: il
  codice mostra la frontiera (`Route_Adapter`, `calcCanonicalRoute`, `find_canonical_route`) e le classi interne ancora
  presenti, ma questo non basta a dire a che punto sia il piano.
- **Pendenti del bingo**: "validatore fuori da `run_session`", "nessuna salva dopo il bingo" (scelte B2) e "F6-B3
  S24-GLIDE" sono dichiarati **da confermare/decidere**, non decisi, e non compaiono in `Stato_Progetto_DES.md` §3:
  segnalati, non risolti.
- **Sistema di riferimento delle rotte** (piano cartesiano locale vs coordinate geodetiche): dichiarato aperto sia in
  `project_route_model_unification_plan.md`:115-118 sia in `ARCHITETTURA_CORE_AGNOSTICO.md` §8 (citato dalla fonte):
  nessuna decisione.
- **Modulo mappe**: la fonte dichiara che il `.docx` non è stato letto (e non lo ho letto io): nessun dettaglio tecnico
  del modulo è ricavabile da questa memoria.

**Contraddizioni e decisioni non tracciate (segnalate, non risolte):**

- **Cleanup C2 approvato ma non eseguito.** La decisione del 2026-09-17/18 prevede la cancellazione di
  `Context/Coalition.py`, l'eliminazione di `CommandControl` e la rinomina/eliminazione di `Manager.py`. Oggi:
  `Context/Coalition.py` esiste ancora e importa con percorsi rotti (`from Dynamic_War_Manager.Source.Block import
  Block`, Coalition.py:5), `Code/Dynamic_War_Manager/Source/Manager.py` esiste ancora. Non è una contraddizione con
  `Stato_Progetto_DES.md` (che non ne parla), ma una decisione presa e non tracciata in nessuno dei due documenti di stato.
- **`mission_id` → `session_id`**: deciso il 2026-09-18, non implementato (`Campaign_State.py:143-176` usa ancora
  `mission_id` come chiave di primo livello; `Target_Status_History.py` idem). La decisione non compare in
  `Stato_Progetto_DES.md` §3 né in `Istruzioni` §14: possibile buco di tracciamento.
- **`interceptor_stock` e scorta condivisa dei SAM puri** (2026-09-23): la memoria del motore le dà per fatte; la
  decisione A1 del 2026-09-26 (blocco A) le sostituisce con la scorta per arma, e in `Mobile.py` la vecchia regola
  `interceptor_shares_ammunition` sopravvive solo come commento storico (:163-173). Le due fonti non si contraddicono
  (una è posteriore), ma chi legge la sola memoria del motore ricava uno stato superato: per questo ogni riga R3 e
  "scorta condivisa" porta la nota di superamento.
- **Modello per il manualetto**: la memoria del 2026-09-23 prescrive Sonnet effort alto; `Istruzioni` §9.1 dice che dal
  2026-12-05 in Warfare-Model non si usano modelli Claude. Il deliverable resta, il vincolo di modello è superato.
- **Cadenza 3:6**: lo stesso file dichiara che solo il "6" è stato riconfermato e che il "3" non è stato richiesto di
  nuovo. La riga riporta solo i 6; chi userà il registro non deve trattare il rapporto 3:6 come dato.
- Nessuna contraddizione sostanziale trovata fra le decisioni di questo blocco e `Stato_Progetto_DES.md` / `Istruzioni`
  §14. Le differenze sono evoluzioni già annotate altrove (interruttori F7/F8 accesi, F8 eseguita, atlante A-C
  completato, fotografie e suite aggiornate): per lo stato vale il rimando, non questi file di memoria.

**Verifiche fatte sul codice in questa sessione (tutte confermate):**

- Motore e RNG: `session_seed`/`session_rng` (Utility/Session_Rng.py:70, :105, SHA-256 a :100); `SessionOrder`
  (Command/Session_Types.py:223), `SessionOutcome` (:400) con `postures` (:420, :444), `interception_events` (:442),
  `final_positions` (:446), `assemble_session_outcome` (:582); `run_session` (Logic/Session_Simulator.py:2190).
- Danno: `Asset.apply_damage` (Asset/Asset.py:212); `MIN_EFFECTIVE_HIT_DAMAGE = 1` (Logic/Damage_Model.py:86);
  `resolve_hit` (:155), `build_damage_event` (:206), `apply_damage_event` (:252); soglia distruzione citata a
  Damage_Model.py:40.
- Disingaggio e N forze: `DISENGAGED`/`FORCE_OUTCOMES` (Logic/Engagement_Resolver.py:646-648), `_can_disengage` (:1845),
  `extra_forces` (:1982 e :267-268), `coordination_of` (:1982).
- Potenza antiaerea e SEAD: `air_defense_power` (Block/Military.py:613), `air_defense_threats` (:552),
  `salvo_interceptors` (:652), `salvo_interception_capacity` (:717); ramo SEAD (Logic/Tactical_Evaluation.py:759-766);
  `calcFightResult` (:251).
- Munizioni: `_stores` e vista `interceptor_stock` (Asset/Mobile.py:163-173, :987-995), `consume_interceptor_stock`
  (:1037).
- Missione: enum e dataclass (Command/Mission_Types.py:91-199, :455, :609, :667, :725, :795, :923, :1197, :1290,
  :1359); `FORMATIONS` (:241-243); `MISSION_TYPE_POSTURES` con la conferma dell'utente scritta nel commento
  (Context/Context.py:552-558).
- Adapter della missione: `MITER_LIMIT = 2.0` (Logic/Mission_Adapter.py:346), `AIR_BASE_AREA_RADIUS_M = 3_000.0`
  (:387), `check_mission_speed` (:1163), `MissionForce` (:1649), `MissionForce.unassigned` (:1720),
  `check_mission_fuel` (:1449), `coordination_domains` (:1751).
- Carburante e bingo: `BINGO_RESERVE = 0.10` (Logic/Fuel_Model.py:597), `BINGO_RETURN_FACTOR = 1.2` (:603),
  `DISENGAGE_TIME = 300.0` (:1038), `disengagement_reserve` (:1094), `bingo_decision` (:1487), `BINGO_EXIT` (:1251);
  interruttori `F6_BINGO`/`F6_BINGO_REVERSE_ROUTE`/`F6_BINGO_DISENGAGE_RESERVE` (Logic/Session_Simulator.py:845, :855,
  :866), `G4_EPISODES` (:884), `G4_REPLAN` (:894), `G4_OFF_SCENE_EXIT` (:900), `EPISODE_GAP` (:929).
- Rotte: `travelTime`/`travelTimeToEdge`/`positionAtTime` (DataType/Route.py:98, :102, :111); `route_type_from_path_types`
  (Logic/Route_Adapter.py:49), `to_canonical_route` (:106), `ground_path_to_route` (:200); `build_threat_aa`
  (Logic/Air_Route_Manager.py:579), `calcCanonicalRoute` (:1545); `find_canonical_route`
  (Logic/Ground_Route_Manager.py:123).
- Combat power e priorità: `estimated_model_score`/`build_estimated_combat_power_table`/
  `estimate_combat_power_from_asset_summary` e `min_samples` (Context/Combat_Power_Estimation.py:120, :155, :178, :125);
  `AIRCRAFT_SIZE_CATEGORY` (Context/Context.py:134), `AIRCRAFT_PHYSICAL_CHARACTERISTICS` (Asset/Aircraft_Data.py:3628,
  getter :3788), `combat_aggregate` (:904), `get_aircraft_combat_score` (:3818).
- Refactoring Region: `Tactical_Analysis` senza `lru_cache` (Logic/Tactical_Analysis.py:232), funzioni di modulo (:33,
  :54, :93, :142, :186, :197, :221, :263); `DEFAULT_WEIGHT_PRIORITY_TARGET` e validatore (Context/Doctrine.py:16, :32),
  `DEFAULT_DISENGAGEMENT_THRESHOLDS` (:174), `validate_disengagement_thresholds` (:231), `get_disengagement_thresholds`
  (:281).
- C2 non costruita: `Command/` contiene solo `Attack_Types.py`, `Campaign_Types.py`, `Command_Types.py`,
  `Mission_Types.py`, `Session_Types.py`, `__init__.py` (glob `Command/*.py`); nessun `C2_Manager.py`,
  `C2_Region_Manager.py`, `Theater_Session_Manager.py`, `Session.py`, `Session_Mission_Planner.py`; nessun
  `Context/Theater.py`, nessun `Logic/Strategical_Analysis.py`; `Strategical_Evaluation.py` solleva
  `NotImplementedError` (:35 sgg.).
- Cleanup C2 non eseguito: `Context/Coalition.py` e `Code/Dynamic_War_Manager/Source/Manager.py` esistono ancora;
  la chiave di primo livello di `Campaign_State` è ancora `mission_id` (Campaign_State.py:143-176).
- Documentazione: `Manuale_Motore_DES/11_Atlante_Diagrammi.md`, `11a_Atlante_Risolutore.md`,
  `11b_Atlante_Missione_Carburante.md`, `11c_Atlante_Porte_Campagna.md` e `_strumenti/inventario.py` esistono; la fonte
  delle mappe (`Documentazione e Guida Mappe DCS World.docx`) è in `Analysis/Document/`.
- File di analisi citati come rimando, tutti esistenti: `Architettura_esecuzione_sessioni_virtuali_ANALISI.md`,
  `documentazione_dcs/ANALISI_DCE.md`, `documentazione_dcs/COMPRENSIONE_PERSISTENZA_DCS.md`,
  `Piano_Implementazione_Missione.md`, `Proposta_Struttura_Missione_Decisioni.md`, `Proposta_G4_Ri_scheduling.md`,
  `Proposta_F8_Sessione_Campagna.md`, `F4_Differenze_Scenari.md`.
