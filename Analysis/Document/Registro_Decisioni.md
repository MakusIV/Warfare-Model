# Registro delle decisioni dell'utente

> **Creato il 2026-12-14** (ProArt, fase di unione della F5) riportando nei documenti del repo il contenuto ancora
> utile dei 105 file della memoria di Claude (`.claude/memory/`, archivio in sola lettura dal 2026-12-13). Fonti:
> bozze `F5_A.md`..`F5_K.md` e `F5_Note_Unione.md` (tutte in `Analysis/Document/Bozze/`).
>
> **Scopo**: una voce sola per ogni decisione dell'utente (design, accensioni, valori, perimetri); le decisioni
> superate RESTANO con la nota «superata da…»; le scelte dell'analista solo dove la fonte dice che l'utente le ha
> confermate; le voci marcate **[D da confermare]** sono decisioni recuperate in F5 non ancora riconfermate.
>
> **Come si aggiorna**: lo scrive solo l'orchestratore dopo aver verificato il lavoro; le voci chiuse si barrano,
> non si cancellano; lo stato corrente (interruttori, suite, fotografie) NON sta qui: sta in
> `Stato_Progetto_DES.md` e `Istruzioni_Orchestratore_LLM.md` §14. Etichette: `[V]` verificato sul codice o sul
> documento indicato; `[S]` stima dichiarata; `[D]` decisione che spetta all'utente; «n.d.» = data non annotata.

---

## 1. Architettura del motore DES

Fonti: `F5_B.md` §1 «Architettura del motore DES» (base) e `F5_G.md` §1 «Motore DES: soglie di disingaggio e
modello a salva» e «Motore DES: decisioni di Fase 4-7» (voci non già in B; P1/R1/R2/R3/R4 di G sono deduplicate
nelle righe di B).

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| 1 | 2026-09-21 | I 10.000 asset sono solo un limite superiore teorico, non un carico da simulare | project_virtual_session_engine_design.md:48-53 | n.d. singola: data del documento (2026-09-21) |
| 2 | 2026-09-21 | La sessione è riproducibile dal seed e l'ordine di risoluzione degli eventi fa parte del contratto: salvare il solo seed non basta | project_virtual_session_engine_design.md:50-52 | [V] `session_seed`/`session_rng` con SHA-256 su JSON canonico: `Utility/Session_Rng.py:70` e `:105` |
| 3 | 2026-09-21 | Perdite e danni sono per singolo asset | project_virtual_session_engine_design.md:52 | [V] `Asset.apply_damage` `Asset/Asset.py:212`; `resolve_hit` `Logic/Damage_Model.py:155` |
| 4 | 2026-09-21 | Il budget di calcolo di una sessione può arrivare a minuti | project_virtual_session_engine_design.md:53 | |
| DES | 2026-09-21 | Il motore è un DES a coda eventi con scheduling analitico dei contatti e quattro strati (contratto, scheduler, risolutore, applicazione dello stato); il tick a 1 ms non è usabile come motore primario e la sola risoluzione probabilistica non dice quando due forze si incontrano | project_virtual_session_engine_design.md:20-46 | scelta dell'analista fatta propria dal lavoro delle fasi 0-7; conferma esplicita dell'utente non annotata; dettaglio in `Architettura_esecuzione_sessioni_virtuali_ANALISI.md` (committato) |
| Lanchester | 2026-09-21 | Un modello a rapporto di forze (`calcFightResult`) resta fallback aggregato, mai risolutore primario; coefficienti aggregati eventualmente stimati con un ATCAL interno, non inventati | project_virtual_session_engine_design.md:55-61 | [V] `calcFightResult` esiste ancora: `Logic/Tactical_Evaluation.py:251` |
| P1 | 2026-09-23 | Soglia di disingaggio dottrinale per lato e per la forza intera; vive in `Context/Doctrine.py` come parametro dottrinale di lato, non C2 per-sessione né profilo d'asset | project_virtual_session_engine_design.md:501-507; project_session_2026_09_23_summary.md:37-40 | [V] `DISENGAGED` distinto da `DESTROYED`: `Logic/Engagement_Resolver.py:646-648`; `DISENGAGEMENT_EROSION`/`DISENGAGEMENT_SHOCK` `Context/Doctrine.py:132-133`, `DEFAULT_DISENGAGEMENT_THRESHOLDS` `:174`, `get_disengagement_thresholds` `:281` |
| R2 | 2026-09-23 | Soglia di shock nella stessa sede e con la stessa granularità (per forza intera) della soglia di dottrina | project_virtual_session_engine_design.md:501-507; project_session_2026_09_23_summary.md:66-68 | [V] `validate_disengagement_thresholds` e vincolo `shock <= erosion` `Context/Doctrine.py:231-243` |
| R1 | 2026-09-23 | La saturazione dell'intercettazione è una funzione dedicata, non un riuso della potenza antiaerea; valore numerico non inventato (calibrazione futura ATCAL interno o dichiarazione utente) | project_virtual_session_engine_design.md:501-507; project_session_2026_09_23_summary.md:60-65 | [V] `salvo_interceptors` `Block/Military.py:652`, `salvo_interception_capacity` `:717`, separati da `air_defense_power` `:613` |
| R3 | 2026-09-23 | Munizioni per asset con rifornimento fuori perimetro (contatore aggregato, non per arma) | project_virtual_session_engine_design.md:501-507; project_session_2026_09_23_summary.md:69-73 | **superata in parte da A1** (2026-09-26, scorta per arma, §10): `interceptor_stock` è oggi una vista su `_stores`, `Asset/Mobile.py:163-173` e `:987-995` |
| R4 | 2026-09-23 | Congelamento della salva: una salva lanciata non viene mai riscritta, solo annullata prima del lancio; payload congelato all'istante di fuoco (niente ricalcolo retroattivo) | project_virtual_session_engine_design.md:505-507; project_session_2026_09_23_summary.md:74-76 | [V] `Salvo` frozen: `Logic/Engagement_Resolver.py:808-809` |
| R4b | 2026-09-23 | Il re-scheduling delle finestre di contatto dopo un cambio di rotta a ingaggio in corso è rimandato al primo consumatore reale (probabilmente un ordine di ritirata C2); riguarda lo strato 1 (`Contact_Scheduler.py`), non la Fase 4 | project_session_2026_09_23_summary.md:77-79 | |
| DIS-forza | 2026-09-23 | Il disingaggio scatta per forza intera, non per singolo asset (granularità distinta da «perdite per singolo asset») | project_session_2026_09_23_summary.md:41-43 | [V] esito `DISENGAGED` distinto da `DESTROYED`: `Logic/Engagement_Resolver.py:646-648` |
| DIS-fallback | 2026-09-23 | `Logic/Tactical_Evaluation.calcFightResult` non viene toccato per ora: resta il fallback aggregato così com'è fino a dopo la Fase 4 | project_session_2026_09_23_summary.md:44-45 | [V] `calcFightResult` esiste: `Logic/Tactical_Evaluation.py:251` |
| DIS-batteria | 2026-09-23 | Gli scenari S1-S11 sono confermati batteria ufficiale, ma solo per la Fase 7: nessun test anticipato in Fase 4 | project_session_2026_09_23_summary.md:46-47 | |
| P2 | 2026-09-23 | P2 (bersaglio futuro per un'eventuale riscrittura di `calcFightResult`, matrice CADEM + coefficienti solo da ATCAL interno) resta una nota di orientamento, nessuna azione ora | project_session_2026_09_23_summary.md:48-49 | |
| S12-S18 | 2026-09-23 | Batteria scenari estesa da S1-S11 a S1-S18: i 7 nuovi proposti (S12 decapitazione C2, S13 FARP, S14 Production, S15 Urban/ROE, S16 installazione navale, S17 scala gerarchica, S18 rete Transport) sono tutti accettati | project_virtual_session_engine_design.md:583-604 | «Plotone»/«Avamposto» non esistono come `mil_category` distinte: Stronghold copre il concetto (stessa fonte) |
| Disingaggio | 2026-09-23 | Solo le forze `Military` vere possono disingaggiarsi; ogni altro `Block` reale combatte fino alla fine | project_virtual_session_engine_design.md:639-644 | [V] `_can_disengage` `Logic/Engagement_Resolver.py:1845` |
| F4-1 | 2026-09-23 | Ripartizione del fuoco fra tiratori: passare a round-robin semplice (era: nessun coordinamento) | project_session_2026_09_23_summary.md:118 | implementato: `Engagement_Resolver._engaged_shooters`/`_schedule_next` (`:145-147`) |
| F4-2 | 2026-09-23 | `salvo_window` lasciato a 0 (raccomandato) | project_session_2026_09_23_summary.md:119 | |
| F4-3 | 2026-09-23 | Munizioni degli aerei derivate ORA dal loadout assegnato (nuovo concetto di loadout dell'istanza `Aircraft`) | project_session_2026_09_23_summary.md:120-122 | [V] `Aircraft.assigned_loadout` `Asset/Aircraft.py:171-176`, `ammunition_from_registry` `Asset/Mobile.py:948`, `load_ammunition_from_registry` `:974`; v. A1 (§10) |
| F4-4 | 2026-09-23 | Ordine dei colpi intercettati: lasciare com'è (raccomandato) | project_session_2026_09_23_summary.md:123 | |
| F4-5 | 2026-09-23 | Pd degradata da meteo/notte: collegarla ORA a `Logic/Meteo_Analysis` (era: rimandare) | project_session_2026_09_23_summary.md:124-125 | [V] `get_meteo_conditions` `Logic/Meteo_Analysis.py:56`, `weather_detection_factor` `Logic/Engagement_Resolver.py:1402`, `meteo_detection_factor` `:1469`, stime `NIGHT_DETECTION_FACTOR = 0.7` e `ADVERSE_WEATHER_DETECTION_FACTOR = 0.8` `:599-600` |
| F4-6 | 2026-09-23 | Soglia P1 a conteggio minimo per categoria critica: non implementare, solo frazione (raccomandato) | project_session_2026_09_23_summary.md:126-127 | |
| F4-altri | 2026-09-23 | Gli altri 5 punti aperti (selezione arma dai registri, denominatore soglie, `interceptable` per-arma, interpretazione shoot-look-shoot, conflitto potenziale su `Doctrine.py` con `feature/c2-doctrine-per-side-fase-a`) non richiedevano decisione quel giorno | project_session_2026_09_23_summary.md:128-131 | scelte già coerenti o lavoro di fase successiva |
| F5-scope | 2026-09-23 | Fase 5 con scope completo, incluso il carburante (che non aveva lavoro pregresso) | project_session_2026_09_23_summary.md:164-166 | |
| N forze | 2026-09-23 | Una forza in contatto sovrapposto con più forze va risolta in una sola run con stato continuo (esempio concreto confermato dall'utente); il disingaggio è per-forza, non un flag globale | project_virtual_session_engine_design.md:802-817; project_session_2026_09_23_summary.md:196-211 | [V] `extra_forces` e `broken_forces`: `Logic/Engagement_Resolver.py:267-268`, `:452`, `:2090` |
| F6-1 | 2026-09-23 | Bug `Military.id` casuale (`Utility.setId`): fix con parametro opzionale `id: Optional[str] = None` in `Block.__init__`/`Military.__init__` (retrocompatibile, comportamento invariato se assente) | project_session_2026_09_23_summary.md:190-195 | [V] `Block/Block.py:76, :109-111`; `Block/Military.py:69` |
| F6-2 | 2026-09-23 | Ingaggi sovrapposti che condividono una forza: risolverli ORA in un'unica run a N forze (componenti connesse con union-find), non accettarli come limite; `broken_forces` per-forza invece di flag globale | project_session_2026_09_23_summary.md:196-211 | [V] `extra_forces` e `broken_forces`: `Logic/Engagement_Resolver.py:267-268`, `:452`, `:2090` |
| Limiti Fase 6 | 2026-09-23 | Accettati come limiti dichiarati, non da correggere: una forza disingaggiata resta disponibile per altri ingaggi nella stessa sessione; le salve in volo a fine sessione estendono `t_end` invece di essere troncate | project_virtual_session_engine_design.md:822-825; project_session_2026_09_23_summary.md:199-202 | |
| F7-interc | 2026-09-23 | Ricalibrazione dell'intercettazione: `interceptor_stock` → `InterceptionEvent` → pool condiviso per i SAM puri, confermato da una verifica sui registri richiesta dall'utente | project_session_2026_09_23_summary.md:247-251 | il pool condiviso per i SAM puri è **superato** da A1 (2026-09-26, scorta per arma: `Asset/Weapon_Stores.py:1-20`) |

---

## 2. Carburante e bingo (F5-1/F5-2/F5-3, F6-A/B, G0-G5)

Fonti: `F5_B.md` §1 «Bingo carburante e rientri (G0-G5)» (base) e `F5_E.md` §1 «Carburante e bingo (F6, G)» (voci
F6-A, F6-B1 e integrazioni); F5-1/F5-2/F5-3 di G unite alle righe di B equivalenti.

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| F5-1 (Carburante: unità) | 2026-09-23 | Il carburante si misura come frazione del carico pieno [0,1], non in kg, perché solo gli aerei hanno una capacità di serbatoio nei registri | project_virtual_session_engine_design.md:564-569; project_session_2026_09_23_summary.md:173-176 | decisione di design nata fuori dal briefing e confermata dall'utente; [V] `FUEL_FULL = 1.0` `Asset/Mobile.py:282`, vincolo `[0, FUEL_FULL]` `:1300-1301` |
| F5-2 (Carburante: aerei) | 2026-09-23 | Consumo degli aerei dal range del loadout assegnato con fattore 2× dichiarato (il range è un raggio andata+ritorno); assegnare un loadout fa il pieno | project_virtual_session_engine_design.md:559-569; project_session_2026_09_23_summary.md:174-176 | [V] `AIRCRAFT_RADIUS_TO_DISTANCE_FACTOR = 2.0` `Asset/Aircraft.py:46` |
| F5-3 (Carburante: navi) | 2026-09-23 | Navi a propulsione nucleare: carburante `None` (non modellato) | project_virtual_session_engine_design.md:570-571; project_session_2026_09_23_summary.md:176 | [V] `NUCLEAR_ENGINE_TYPES = ('nuclear',)` `Asset/Mobile.py:297` e ritorno `None` `:1394` |
| Carburante (registri) | 2026-09-23 | `fuel_efficiency` dei registri non è un tasso di consumo e non si usa | project_virtual_session_engine_design.md:571-573 | |
| Bingo (nuovo modello) | 2026-10-15 | Approvato il modello a piano G0-G5: riserva = 5 min alla massima spinta; soglia = resto della rotta + riserva; classificazione per geometria; alberi di decisione per trasferimento e per combattimento | project_bingo_reverse_route_decision.md:24-51; project_session_2026_10_15_summary.md:18 | proposta dell'utente, approvata (stessa fonte) |
| F6-B2bis | 2026-10-15 | La regola 1,2 × ritorno si committa come passo intermedio e sarà sostituita; la meccanica di rientro a ritroso si riusa; «stessa base» = stesso blocco base o punti entro 3 km; rientro lungo la rotta a ritroso fino al DEPARTURE (partenza in volo: fino al punto di comparsa, poi base più vicina); missione ad anello = via più breve; divert escluso | project_bingo_reverse_route_decision.md:11-22; project_session_2026_10_15_summary.md:15-17 | [V] `BINGO_RETURN_FACTOR = 1.2` `Logic/Fuel_Model.py:603`; `AIR_BASE_AREA_RADIUS_M = 3_000.0` `Logic/Mission_Adapter.py:387` |
| G1 (strada A) | 2026-10-15 | La riserva è «5 minuti alla massima spinta militare» (`DISENGAGE_TIME` 300 s), stima non tarata (F-16C ~12%, F-15C ~8%, A-10C ~5% del carburante interno); ripiego sul regime `'max'` del loadout quando il dato manca; validatore del minimo `check_mission_fuel` | project_bingo_reverse_route_decision.md:24-36; project_session_2026_10_15_summary.md:19-20 | i valori di `emergency` del registro sono numericamente da spinta militare: arretrato, non corretto; [V] `DISENGAGE_TIME = 300.0` `Logic/Fuel_Model.py:1038`, `check_mission_fuel` `Logic/Mission_Adapter.py:1449` |
| G2 | 2026-10-16 | Trasferimento = task Transport (categoria TRANSPORT); tutto il resto, AWACS e Tanker compresi, segue la regola di combattimento; un'opzione di rientro è raggiungibile se il residuo basta per il solo percorso (la riserva si può consumare); G2 si applica solo alla partenza; soglia = resto rotta fino al LAND + riserva di disimpegno; basi alternative entro `ALTERNATE_BASE_MAX_OFFSET` 3000 m; `crew_recovered` nell'esito | project_bingo_reverse_route_decision.md:66-73; project_session_2026_10_15_summary.md:21-31; project_session_2026_10_16_summary.md:14-16 | senza base raggiungibile: base più vicina e regole F6-A; [V] `ALTERNATE_BASE_MAX_OFFSET = 3_000.0` `Logic/Fuel_Model.py:1242`, `F6_BINGO_DISENGAGE_RESERVE` `Logic/Session_Simulator.py:866` |
| Regimi | 2026-10-16 | `emergency` = massima spinta possibile per un tempo limitato dall'asset; regola futura = `emergency` per min(`DISENGAGE_TIME`, `speed_data['emergency']['time']`), poi `combat`; regimi cruise / combat-military / emergency, durata limitata dell'emergenza, WW2 < 5 min | project_bingo_reverse_route_decision.md:53-60; project_session_2026_10_16_summary.md:17-18 | non implementata finché `time` del registro non è corretto; [V] `DISENGAGE_TIME = 300.0` `Logic/Fuel_Model.py:1038` |
| G3 | 2026-10-17 | Esaurimento in ingaggio (contatore a zero, l'aereo prosegue) accettato fino al G4; il limite "un solo consumo d'ingaggio per sessione" si risolve nel G4; la regola WW2 futura vale anche per la riserva G1; etichetta `'engagement'` in `FuelEvent.regime` confermata; consumo di 5 minuti alla massima spinta militare all'istante di ogni ingaggio (sostituisce la sovrastima «tutto il movimento a `max`» della F6-A) | project_bingo_reverse_route_decision.md:74-79; project_session_2026_10_16_summary.md:19-30; project_session_2026_10_17_summary.md:11-13 | [V] `G3_ENGAGEMENT_FUEL = True` `Logic/Session_Simulator.py:875` |
| G4 (proposta) | 2026-10-17 | Approvata la proposta G4: G4a episodi d'ingaggio (finestre unite se condividono una forza e si sovrappongono entro `EPISODE_GAP` = 300 s; un solo consumo d'ingaggio per episodio) e G4b ri-pianificazione a fine episodio | project_bingo_reverse_route_decision.md:80-87 | [V] `G4_EPISODES`/`G4_REPLAN` `Logic/Session_Simulator.py:884` e `:894`; `EPISODE_GAP = FM.DISENGAGE_TIME` `:929` |
| G4a+G4b | 2026-10-17 | Approvati con l'uscita di scena senza basi: l'aereo comparso in volo senza basi del lato ripercorre la rotta fino al punto di comparsa ed esce di scena (`BINGO_EXIT`); alla partenza restano le regole F6-A; rientro forzato dopo il disingaggio con la regola di combattimento; erosione/shock della soglia di rottura per episodio | project_bingo_reverse_route_decision.md:88-90; project_session_2026_10_17_summary.md:23-50 | [V] `G4_OFF_SCENE_EXIT` `Logic/Session_Simulator.py:900`; `BINGO_EXIT` `Logic/Fuel_Model.py:1251` |
| G5 | 2026-10-18 | Approvato: S26 riorganizzato (stessi risultati) e S27-DOUBLE doppio ingaggio (siti terrestri a tiro del marcatore, NON intercettori aerei: limite dichiarato); proposte rinviate alla prossima fotografia: togliere S26 `switch_off`, rinominare `reverse_off` | project_bingo_reverse_route_decision.md:93; project_session_2026_10_18_summary.md:8-10 | stato e fotografie: rimando, `Istruzioni` §14 |
| F6-A regola di esaurimento | 2026-10-12 | Terra/mare fermi nel punto di esaurimento (presenti, bersagli); aereo: a bingo in rotta torna indietro → ABORTED (F6-B); a secco con base raggiungibile in planata → ABORTED; a secco senza base → DESTROYED | project_session_2026_10_11_summary.md:78-87 | rimando: `Piano_Implementazione_Missione.md:292,333` (riga F6-A); [V] `F6_FUEL_PER_LEG`/`F6_FUEL_CONSTRAINT` `Logic/Session_Simulator.py:822-823`, `GLIDE_RATIO = 10.0` `Logic/Fuel_Model.py:161` (STIMA) |
| F6-A cambi accettati | 2026-10-12 | Accettate 38 esecuzioni esistenti cambiate nel solo carburante e 126 nella forma di `fuel_events` | project_session_2026_10_11_summary.md:82-83 | rimando: `Piano_Implementazione_Missione.md:292` (riga F6-A) |
| F6-B1 stato di missione unico | 2026-10-12 | Stato unico DESTROYED > COMPLETED > ABORTED (motivo; solo se OGNI superstite ha chiuso per carburante/munizioni/danno) > FAILED, confermato dall'utente; postura `destroyed` accettata (429 esecuzioni cambiate nel solo campo `postures`) | project_session_2026_10_11_summary.md:89-93 | rimando: `Piano_Implementazione_Missione.md:293,333` (riga F6-B1); [V] `Logic/Session_Simulator.py:2150-2171`, `F6_END_CRITERIA` `:834`, `F6_DESTROYED_POSTURE` `:835` |
| B2 (pendenti) | 2026-10-15 | Restano da confermare: validatore fuori da `run_session`, nessuna salva dopo il bingo; resta da decidere F6-B3 (S24-GLIDE con bingo di default) | project_bingo_reverse_route_decision.md:96-98 | pendenti, non decisioni prese; F6-B3 è poi stata chiusa senza cambi con la decisione 26 del 2026-10-21 (§3); il validatore fuori `run_session` è poi divenuto decisione 17 (§3) |

---

## 3. Struttura della Missione e piano F0-F9

Fonti: `F5_B.md` §1 «Struttura della Missione (F0-F9)» (base); `F5_E.md` §1 per le sole voci non già in B (F4c,
F5-A, F5-B, F5-C orbita, TOT per missione, Zone CAP DCE); `F5_F.md` §1 «F8 sessione e campagna» per il dettaglio
delle decisioni 17-27, F8d e F8-R.

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| Piano F0-F9 | 2026-10-05 | Approvato il piano della Missione con le fasi F0-F9 come scritte in `Piano_Implementazione_Missione.md` | project_mission_structure_decisions.md:37-46; project_session_2026_10_05_summary.md:21-25 | dettaglio delle fasi nel Piano committato (il §5 è registro di avanzamento: rimando) |
| Q1 | 2026-10-05 | Approvate le fasi e il loro ordine | project_mission_structure_decisions.md:48-49 | |
| Q2 | 2026-10-05 | Rimuovere `routes`/`starts`/`speeds` da `run_session`, ma solo a migrazione completa | project_mission_structure_decisions.md:48-49 | [V] la firma attuale è `run_session(order, forces_a, forces_b, ...)`: `Logic/Session_Simulator.py:2190` |
| Q3 | 2026-10-05 | La salva su area va in una proposta separata, dentro la F7 | project_mission_structure_decisions.md:48-49 | |
| Q4 | 2026-10-05 | F0-F2 con agenti in parallelo | project_mission_structure_decisions.md:48-49 | scelta di metodo di esecuzione, non di design |
| D3 | 2026-10-05 | Operazione (facoltativa, blocchi diversi) ⊃ Missione (asset di UN blocco, ruoli, direttive, una rotta di riferimento con offset per asset); la missione è l'unità d'ingaggio, il blocco resta l'unità di appartenenza | project_mission_structure_decisions.md:10-13 | [V] `Mission`/`Operation` (`Command/Mission_Types.py:923` e `:1197`) e `MissionForce` (`Logic/Mission_Adapter.py:1649`) |
| N2 | 2026-10-05 | `MissionWaypoint` CONTIENE un `Waypoint` (la Route resta geometrica); ETA pianificata nella missione ed effettiva nell'esito; azione "attendi"; solo condizioni pre-calcolabili | project_mission_structure_decisions.md:14-15 | [V] `Command/Mission_Types.py:667` |
| N2.a | 2026-10-05 | Scelta C: unica raccomandazione non applicata come proposta | project_mission_structure_decisions.md:9 | contenuto di C NON descritto nella fonte (v. `F5_B.md` §3); il codice marca `WaypointRole`/`ActionKind` come "(N2.a)", `Command/Mission_Types.py:107-128` |
| N3 | 2026-10-05 | Livello comune Attacco/Trasporto/Posizionamento/Supporto, con i task propri di aria (più AWACS/Tanker/Transport), terra (più Fire_Support/Movement/Recon/Supply) e mare (più Patrol/Escort/Shore_Bombardment/Transport); bersaglio = asset/gruppo, punto/area, zona o nessuno, con provenienza (osservato+istante o stimato) | project_mission_structure_decisions.md:16-19 | rinomina `Retrait` → `Retreat` fatta nella stessa fase (stessa fonte, :19) |
| N1 | 2026-10-05 | Rimandata all'adapter | project_mission_structure_decisions.md:29 | |
| N3.f = B | 2026-10-05 | Due assi (postura invariata + tipo di missione) con tabella di compatibilità tipo → posture; i nuovi tipi non stanno sulla scala ordinata di `Ground_Action`/`Sea_Task` | project_mission_structure_decisions.md:31-35 | [V] `MISSION_TYPE_POSTURES` `Context/Context.py:552-558`, con "CONFERMATI DALL'UTENTE il 2026-10-05 (N3.f = B)" `:556` |
| Ruoli | 2026-10-05 | I RUOLI sono posizioni nella formazione (aria lead/element_lead/wingman, terra lead/main/rear, mare lead/main/screen); strike/SEAD/scorta sono TIPI di missione; loadout e `AttackProfile` per asset | project_mission_structure_decisions.md:55-60 | [V] `FORMATIONS` `Command/Mission_Types.py:241-243` |
| D2 | 2026-10-05 | Criteri pre-calcolabili e "fine di attività" senza cambio di rotta per i criteri di stato; criteri dichiarati nella missione; RTB sempre nella rotta aerea; esito per missione (completata/abortita+motivo/fallita/distrutta) e per asset; esito dell'Operazione da regola dichiarata | project_mission_structure_decisions.md:20-22 | [V] `MissionOutcome`/`OperationOutcome` `Command/Mission_Types.py:1290` e `:1359` |
| D1 | 2026-10-05 | Presenti fermi prima della partenza e dopo la fine (postura di fine missione); i non impegnati sono presenti come bersagli; posizione persistente fra sessioni | project_mission_structure_decisions.md:23-24 | |
| D4 | 2026-10-05 | Sessioni disgiunte, durata parametro (default 2 h, max 4 h), missioni troppo lunghe rifiutate; fra sessioni solo processi di campagna; attività lunghe = sequenza di missioni con ordine permanente | project_mission_structure_decisions.md:25-26 | |
| D5 | 2026-10-05 | Rifornimento in volo solo vincolo di pianificazione, consumo anche nel tempo; rifornimento terra/mare fra sessioni | project_mission_structure_decisions.md:28-29 | |
| D6 | 2026-10-05 | Asset "pronto da t" con turnaround per classe (ricerca dedicata) e riparazione funzione del danno, anche per terra e mare | project_mission_structure_decisions.md:27-28 | |
| Missioni per blocco/asset | 2026-10-05 | Un blocco può avere più missioni nella stessa sessione, un asset una sola | project_mission_structure_decisions.md:60 | |
| F4a | 2026-10-05 | Missione alla velocità del più lento (regola A dell'utente); chi vuole velocità diverse usa missioni separate | project_mission_structure_decisions.md:72-73; project_session_2026_10_05_summary.md:21-26 | [V] `check_mission_speed` `Logic/Mission_Adapter.py:1163` |
| F4b | 2026-10-08 | Missioni dello stesso blocco ingaggiano e disingaggiano separatamente, senza un'Operazione che le leghi | project_mission_structure_decisions.md:73-79; project_session_2026_10_08_summary.md:18-20 | [V] `MissionForce` `Logic/Mission_Adapter.py:1649`, `MissionForce.unassigned` `:1720` |
| Punto 2 (F4b+) | 2026-10-11 | Ripartizione del fuoco = dominio di coordinamento blocco OPPURE Operazione (unione transitiva, residuo incluso; opzione D); saturazione e ripartizione contano le salve del dominio, tetto per tiratore e L2 invariati, condivisione istantanea | project_mission_structure_decisions.md:84-89 | [V] `coordination_domains` `Logic/Mission_Adapter.py:1751`; `coordination_of` in `Logic/Engagement_Resolver.py:1982` |
| Punto 3 (F4b+) | 2026-10-11 | Rilevamenti condivisi = opzione B: `seen_by`+`identified_by` condivisi nello stesso dominio, istantanei, nessun cueing del tiro | project_mission_structure_decisions.md:87-89 | cueing rinviato con la Fase 0 C2/AWACS |
| S3/S5 | 2026-10-11 | Test riprogettati: S3 frazione persa + rapporto di scambio con soglia statistica con stealth; S5 default = maggioranza al 1° strato + invarianti, variante a erosione dichiarata; terzo strato solo informativo | project_mission_structure_decisions.md:90-92; project_session_2026_10_11_summary.md:27-29 | stato delle unità e dei numeri: rimando, `Istruzioni` §14 |
| Postura nell'esito | 2026-10-11 | La postura entra nell'esito di forza con la F5, non prima (anche per i blocchi senza missioni), con una sola rigenerazione della fotografia | project_mission_structure_decisions.md:105-106; project_session_2026_10_11_summary.md:117-121 | [V] `SessionOutcome.postures` `Command/Session_Types.py:420` e `:444` |
| F4c | 2026-10-11 | Aereo senza missione = A TERRA, bersaglio di superficie passivo (insieme `grounded` della sessione, keyword `target_grounded`, classe `Soft`); terra/mare senza missione in postura `Defense` dichiarata, tiro invariato; scenari S21/S21R | project_session_2026_10_11_summary.md:30-32 | rimando: `Piano_Implementazione_Missione.md:288,330` (dev. 11); [V] `TARGET_GROUNDED_KEYWORD` `Logic/Engagement_Resolver.py:1869`, `grounded_schedule` `Logic/Mission_Adapter.py:1054` |
| F5-A | 2026-10-12 | Aereo a terra dopo la fine della rotta SOLO su una base vera (LAND su base), altrimenti esce dalla scena come prima finché la F6 non porta il rientro | project_session_2026_10_11_summary.md:40-48 | rimando: `Piano_Implementazione_Missione.md:289,332` (dev. 13) |
| F5-B (approvazione cambi) | 2026-10-12 | Accettati i cambi di S6-0 e S6-2 (flotta presente in `Defense` dopo l'arrivo); postura `destroyed` rimandata a F6 (poi accettata con F6-B1) | project_session_2026_10_11_summary.md:50-55 | rimando: `Piano_Implementazione_Missione.md:290`; [V] `F5_PRESENCE = True` `Logic/Mission_Adapter.py:406`, `AIR_BASE_AREA_RADIUS_M = 3_000.0` `:387` (stima) |
| F5-C orbita | 2026-10-12 | L'approssimazione di F5-C (presenza ferma nel punto) va bene per ora; il raffinamento (distanza di riferimento / zona) si valuterà dopo | project_session_2026_10_11_summary.md:70-71 | rimando: `Piano_Implementazione_Missione.md:291` (riga F5-C); [V] `F5_WAITS = True` `Logic/Mission_Adapter.py:407` |
| TOT per missione | 2026-10-12 | TOT per missione, NON d'Operazione: rimossi `Operation.tot` e `operation_tots` (F5-C), resta `Mission.tot` | project_session_2026_10_11_summary.md:61-67 | rimando: `Piano_Implementazione_Missione.md:291` (riga F5-C) e commit `03d77640`; [V] `Mission.tot` `Command/Mission_Types.py:963`, `Logic/Mission_Adapter.py:213` |
| Zone CAP DCE | 2026-10-12 | Meccanismo DCE delle zone CAP rimandato: l'utente deve rivedere il codice DCE e i `.miz` iniziali (l'ipotesi «rotta di un aereo non partecipante usata come zona» non è emersa dai file in repo) | project_session_2026_10_11_summary.md:72-76 | riaperto il 2026-10-13 (`project_session_2026_10_13_summary.md:47`; la citazione «10_15:50» di F5_G è imprecisa); non risulta in Stato §3 |
| F8 | 2026-10-21 | Decisioni 17-27 della sessione/campagna come raccomandate; F8d (logistica) esclusa | project_mission_structure_decisions.md:114 | elenco individuale qui sotto (righe 17-27, F8d, F8-R); logistica ancora aperta in Stato §4; dettaglio in `Proposta_F8_Sessione_Campagna.md` |
| 17 | 2026-10-21 | Validatore di sessione chiamato fuori da `run_session` (A1), dal conduttore di campagna e dal futuro pianificatore; `run_session` lascia solo un warning per le missioni oltre la fine | project_session_2026_10_21_summary.md:17-21 | raccomandata; rimando: `Proposta_F8_Sessione_Campagna.md:345-346`; [V] `validate_session`/`check_session` `Logic/Session_Validator.py:36,231` |
| 18 | 2026-10-21 | Contenuto del validatore: controlli 1-5, sessione aperta rifiutata, fine missione = arrivo all'ultimo punto piano con le attese, missioni sul posto ammesse; carburante B1 (G1 **e** bingo a priori) | project_session_2026_10_21_summary.md:17-21 | raccomandata; rimando: `Proposta_F8_Sessione_Campagna.md:347-349` |
| 19 | 2026-10-21 | Prontezza: registro di campagna C1, controllo a inizio sessione (D6.a), turnaround dal rientro (`movement_ends`); tabelle ora provvisorie, ricerca F8-R in parallelo | project_session_2026_10_21_summary.md:17-21 | rimando: `Proposta_F8_Sessione_Campagna.md:350-352`; valori sostituiti da F8-R (riga sotto); [V] `Logic/Readiness.py:172`, `Command/Campaign_Types.py:341` |
| 20 | 2026-10-21 | Riparazione: D1 lineare nel danno, a gradino, sommata al turnaround; risorse della base non modellate; `repair_time`/`t2r` non usato | project_session_2026_10_21_summary.md:17-21 | rimando: `Proposta_F8_Sessione_Campagna.md:353-354`; [V] `REPAIR_TIME_FULL_S` `Context/Context.py:1034` |
| 21 | 2026-10-21 | Riarmo e rifornimento: E1 dai registri alla fine del turnaround, senza logistica | project_session_2026_10_21_summary.md:17-21 | rimando: `Proposta_F8_Sessione_Campagna.md:355`; v. riga F8d |
| 22 | 2026-10-21 (riconf. 2026-10-22) | Posizione persistente: F1 (esito + funzione separata); aereo `off_scene` invariato, aereo in volo con warning, `CampaignState.restore(restore_position=False)` di default | project_session_2026_10_21_summary.md:17-21 | non commentata il 2026-10-21, riconfermata come raccomandata il 2026-10-22 (`Proposta_F8_Sessione_Campagna.md:343` [V]; 10_22 non la cita); [V] `Context/Campaign_State.py:337` |
| 23 | 2026-10-21 | Stato «in corso»: G1 con `F8_IN_PROGRESS`; default **True**, eccezione dichiarata alla regola dei default di AGENTS.md (cambia solo l'esito di missione di S22-E3 semi 3-4 e `test_route_cut_by_the_session_end_fails`; la fotografia non lo registra) | project_session_2026_10_21_summary.md:17-21 | rimando: `Proposta_F8_Sessione_Campagna.md:337-339,358-362`; [V] `F8_IN_PROGRESS = True` `Logic/Session_Simulator.py:923`; Stato §2 lo elenca fra le regole F7/F8 accese |
| 24 | 2026-10-21 | Esito dell'Operazione: H1 con la tabella delle regole | project_session_2026_10_21_summary.md:17-21 | rimando: `Proposta_F8_Sessione_Campagna.md:340,363`; [V] `operation_outcome` `Command/Session_Types.py:528` |
| 25 | 2026-10-21 (riconf. 2026-10-22) | Sessioni disgiunte: la successiva parte non prima della fine EFFETTIVA della precedente (`SessionOutcome.t_end`, salve in volo comprese) | project_session_2026_10_21_summary.md:17-21 | non commentata il 2026-10-21, riconfermata il 2026-10-22 (`Proposta_F8_Sessione_Campagna.md:343` [V]) |
| 26 | 2026-10-21 | F6-B3 chiusa senza cambi (I1: una riga di docstring in S24-GLIDE) | project_session_2026_10_21_summary.md:17-21; project_session_2026_10_23_summary.md:8-9 | rimando: `Proposta_F8_Sessione_Campagna.md:341,367-368`; `Piano_Implementazione_Missione.md:307` (F6-B3 chiusa); il limite residuo 22 del Piano `:440-441` è testo stantio da ripulire |
| 27 | 2026-10-21 | `final_positions`, `movement_ends` e `operation_outcomes` NON registrati nella fotografia in questa fase (li verificano i test) | project_session_2026_10_21_summary.md:17-21 | rimando: `Proposta_F8_Sessione_Campagna.md:342,369-372`; [V] assenti da `Test/Scenario_Baseline.py` (grep vuoto) |
| F8d logistica (esclusa) | 2026-10-21 | F8d (logistica) **non si realizza**: riparazione, riarmo e rifornimento senza risorse della base; resta limite dichiarato; futuro richiesto dall'utente: farli dipendere dalle risorse della base (struttura logistica `Block/Production.py`, `Block/Storage.py`, `Block/Transport.py`, `Component/Resource_Manager.py`) | project_session_2026_10_21_summary.md:21-25 | **ancora valida** (riletta più volte: 10_27, 10_29, 11_04, 11_05); rimando: `Stato_Progetto_DES.md:90-97` (§4 «Logistica (F8d) non fatta») e `Istruzioni_Orchestratore_LLM.md:590-594`; [V] `Component/Resource_Manager.py:43` e `:432` (`run_management_cycle`) |
| F8-R (D1-D5) | 2026-10-23 | Ricerca turnaround/riparazione applicata: valori di `Context/Context.py` presi dalla ricerca (in parte ancora STIME: mare 48 h indicativa, `Context/Context.py:1031`; riparazione 24 h aria/terra, 72 h mare in porto `:1034-1037`) | project_session_2026_10_23_summary.md:16 | «D1-D5 approvate dall'utente» è in `Piano_Implementazione_Missione.md:308`, non nei file di memoria; ricerca `Ricerca_Turnaround_Riparazione.md` §8 (`:99`); F-35 ~3 h verificata in pagina, «Bomber 4-5 h» e formula RAND non riverificati (`Context/Context.py:1019,1022`) |

---

## 4. Gerarchia C2 e modello temporale della campagna

Fonti: `F5_B.md` §1 «Gerarchia C2 e modello temporale della campagna»; integrazione del chiarimento «TASK 2 C2»
da `F5_Note_Unione.md` §1 punto 11; integrata la voce J-2 da `F5_J.md` §1.

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| DCS/sintetico (framing) | 2026-09-08 | La campagna distingue due sorgenti di evento: sessioni DCS real-time giocate e sessioni sintetiche che estrapolano il numero realistico di asset | project_campaign_temporal_model_dcs_vs_synthetic.md:11-23 | il frammento resta valido; la domanda aperta sulla struttura a turni del lato sintetico è **superata** da `project_c2_hierarchy_design.md` (2026-09-17: la sessione è l'unità, esecuzione interleaved); il draft Igo-Ugo Blue/Red (:30-38) resta solo sfondo |
| C2 (gerarchia) | 2026-09-17 | Due livelli: un `C2_Manager` globale per lato (2 in un conflitto a due) e un `C2_Region_Manager` per coppia (lato, regione), con la stessa forma a 5 funzioni | project_c2_hierarchy_design.md:32-36 | [V] nessuno dei due esiste: `Command/` ha solo i 5 moduli di tipi (glob `Command/*.py`) |
| C2 (targeting) | 2026-09-17 | Il C2 regionale propone la lista bersagli, quello globale approva, cancella o modifica; il ciclo di richiesta di modifica all'indietro è "da valutare", non deciso | project_c2_hierarchy_design.md:36 | resta aperto (stessa fonte, :76) |
| C2 (indirizzo) | 2026-09-17 | Indirizzo strategico per regione e per dominio (aria/terra/mare) verso Attack/Maintain/Defense/Retreat, guidato da morale, perdite per tipo e ruolo, produzione e riserve | project_c2_hierarchy_design.md:38-39 | |
| J-2 | 2026-09-17 | Un vettore di priorità **per azione** (Attack, Defense, Maintain, Retreat) per blocchi di terra e mare è lo stesso concetto dell'«indirizzo strategico» del design C2; va implementato insieme al design C2, non separatamente | feedback_combat_power_action_selection.md:17-19 | non implementato: [V] nessun simbolo C2/indirizzo strategico nel core; `Istruzioni` §14:592-593 dà la «gerarchia C2, mai iniziata» come pendente; la memoria chiede di non implementare il vettore multi-azione senza discutere lo scope |
| TASK 2 C2 (chiarimento) | 2026-12-14 (chiarimento F5) | Le due dizioni sono entrambe vere e riferiscono cose diverse: la Fase A del C2 è nel codice (`Region.build_info_report` `Context/Region.py:862`, `RegionInfoReport`, `Meteo_Analysis`) [V], mentre la gerarchia C2 vera (`C2_Manager`, `C2_Region_Manager`, `Theater_Session_Manager`) non esiste e `Stato_Progetto_DES.md` §3 n. 8 parla di quella | F5_Note_Unione.md §1 n. 11 | da precisare la dizione in sede di aggiornamento di Stato/Istruzioni; i dubbi ripetuti in 10_21, 10_22, 10_27, 10_29 sono chiariti così |
| Sessione (discriminante) | 2026-09-17 | DCS vs virtuale si distingue dalla presenza/assenza di slot di giocatori umani (binario, operativo), non dal numero di asset | project_c2_hierarchy_design.md:42-43 | |
| Sessione (cadenza) | 2026-09-23 | Dopo ogni sessione DCS il motore esegue 6 sessioni virtuali prima/dopo la sessione successiva | project_c2_hierarchy_design.md:44 | il "3" dello stesso diagramma (rapporto 3:6) non è stato riconfermato: non usarlo come dato |
| Sessione (offset) | 2026-09-17 | Lo scarto fra sessione DCS e sessioni virtuali è di 1-2 ore | project_c2_hierarchy_design.md:45 | corregge il "1-20 h" letto dal PDF: la fonte dichiara l'errore |
| Sessione (esecuzione) | 2026-09-17 | Esecuzione interleaved e guidata dal giocatore: alla sua uscita la campagna chiede se chiudere in anticipo le missioni residue, esegue le sessioni virtuali dovute e aggiorna tutto lo stato prima di procedere | project_c2_hierarchy_design.md:46 | sostituisce il calendario pre-costruito `Session_Mission_Planner.build_session_calendar()` |
| Ciclo C2 | 2026-09-17 | Il ciclo analisi → piano prima e analisi dopo gira prima e dopo OGNI sessione, non una volta per unità di tempo | project_c2_hierarchy_design.md:47 | |
| Sessione (condivisa) | 2026-09-17 | Una sessione contiene le missioni di entrambi i lati; il nascondimento dei dati del lato nemico nella sessione condivisa è rinviato | project_c2_hierarchy_design.md:48 | |
| Persistenza (chiave) | 2026-09-18 | Il `mission_id` di primo livello di `Campaign_State` si rinomina `session_id`; `mission_id` scende a identificare la singola missione dentro la sessione; migrazione insieme al pacchetto `Command/`, non prima | project_c2_hierarchy_design.md:63-65 | **non implementata**: `Context/Campaign_State.py:143-176` usa ancora `mission_id` come chiave di primo livello, `Context/Target_Status_History.py:24` idem [V] |
| Theater_Session_Manager | 2026-09-18 | Arbitro di campagna deliberatamente "dumb": assembla la sessione, decide tipo e istante, lancia il ciclo C2 simmetrico, possiede `session_id`, aggiorna lo stato dopo la sessione, sarà il punto del futuro fog-of-war | project_c2_hierarchy_design.md:67-74 | non esiste nel codice [V]; dottrina e targeting restano nei C2 di lato |
| Stato post-sessione | 2026-09-23 | Dopo ogni sessione, DCS o virtuale, la campagna aggiorna il proprio stato (perdite e consumi inclusi) e riarma gli asset prima della pianificazione della successiva | project_c2_hierarchy_design.md:73 | parole dell'utente citate nella fonte; non implementato (manca l'arbitro) |
| Cleanup | 2026-09-17 | Approvato il cleanup: cancellare `Context/Coalition.py`, eliminare `CommandControl` da `Scenario_Manager` estraendone prima il docstring, rinominare/eliminare `Manager.py` per liberare il nome `C2_Manager`, aggiornare la wiki c2-planner | project_c2_hierarchy_design.md:50-54 | **non eseguito**: esistono ancora `Context/Coalition.py` (con import rotto a `Coalition.py:5`: `from Dynamic_War_Manager.Source.Block import Block`, senza prefisso `Code.` [V]), `CommandControl` (`Logic/Scenario_Manager.py:27`) e `Code/Dynamic_War_Manager/Source/Manager.py` [V] |

---

## 5. Modello di rotta unico e mappe

Fonti: `F5_B.md` §1 «Modello di rotta unico» e «Modulo mappe».

### Modello di rotta unico

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| Q1.1 | 2026-09-22 | `DataType.Route`/`Edge`/`Waypoint` è l'unico modello di rotta del dominio (conferma della decisione di agosto 2026) | project_route_model_unification_plan.md:31-36 | [V] `travelTimeToEdge`/`positionAtTime`: `DataType/Route.py:102` e `:111`; la Q1 è anche in `project_virtual_session_engine_design.md:174-188` |
| Q1.2 | 2026-09-22 | I modelli interni ai due Route Manager restano stato di lavoro privato dell'algoritmo di ricerca e non escono mai dal loro modulo | project_route_model_unification_plan.md:37-42 | |
| Q1.3 | 2026-09-22 | La conversione avviene in un solo punto, l'uscita pubblica del path-finding, in direzione unica interno → canonico (nessun adattatore bidirezionale) | project_route_model_unification_plan.md:43-44 | [V] `Logic/Route_Adapter.py:106` e `:200` |
| Q1.4 | 2026-09-22 | `Air_Route_Manager.Route` è duplicazione pura e sparisce; `Ground_Route_Manager.Waypoint`/`Edge` restano perché sono un grafo, non una rotta | project_route_model_unification_plan.md:45-47 | |
| Fase 1 (frontiera) | 2026-09-22 | `Logic/Route_Adapter.py` + `RoutePlanner.calcCanonicalRoute` + `NavigationGraph.find_canonical_route` come uniche uscite pubbliche; `Edge` robusto ai segmenti degeneri (salita verticale) | project_route_model_unification_plan.md:51-80 | [V] `Logic/Air_Route_Manager.py:1545` e `Logic/Ground_Route_Manager.py:123` |
| Fasi 2-5 (piano) | 2026-09-22 | Piano: migrare `visualizer.py` al tipo canonico, collegare la pianificazione a `Military.air_defense_threats()`, rendere private le classi interne, `Contact_Scheduler` consuma solo il canonico | project_route_model_unification_plan.md:82-113 | la fonte si ferma alla Fase 1: stato delle fasi 2-5 non aggiornato; [V] il ponte esiste: `Block/Military.py:552` |
| Sistema di riferimento | n.d. | Resta aperto: piano cartesiano locale per teatro vs coordinate geodetiche | project_route_model_unification_plan.md:115-118 | non è una decisione presa; il tipo canonico usa `Point3D` in metri e non prende posizione |
| `calcLength` | 2026-09-22 | Chiuso: il commento era il bug, il codice resta invariato (distanza 3D anche per il ground) | project_virtual_session_engine_design.md:460-469 | |
| Superata (Route locale Air) | 2026-08-21 | "Lato aereo: tenere le classi locali di `Air_Route_Manager`" | project_fase2_design_decisions.md:29-38 e :59 | **superata da Q1 (2026-09-22)**: le classi locali restano solo come stato privato della ricerca |

### Modulo mappe

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| Mappe (perimetro) | 2026-09-29 | Realizzare un modulo di gestione mappe dalla documentazione DCS fornita dall'utente, come base per volumi effettivi (morfologia del terreno) e per il calcolo delle rotte | project_map_module_plan.md:11-19 | [V] la fonte è in repo: `Analysis/Document/Documentazione e Guida Mappe DCS World.docx`; il file dichiara di non averlo ancora letto |
| Mappe (ordine) | 2026-09-29 | Non iniziare il modulo mappe prima che siano definiti con l'utente i dettagli del calcolo delle rotte: ordine 1) rotte, 2) mappe, 3) volumi con terreno e rotte | project_map_module_plan.md:21-24 | vincolo esplicito: pertanto il tema resta fermo finché il pianificatore è aperto |
| Mappe (servizio comune) | 2026-10-18 | Perimetro esteso: informazioni orografiche e topografiche come servizio comune a DES, adapter/API verso DCS e altri simulatori, logica tattica e strategica, pianificatore delle missioni e delle rotte | project_map_module_plan.md:26-33 | motivo dichiarato: oggi il DES usa solo distanza 3D su `position.z`, senza modello del terreno né linea di vista |

---

## 6. DCE e adapter DCS

Fonte: `F5_B.md` §1 «DCE e adapter DCS». La fonte (`project_dce_analysis.md`, 2026-09-18) **non registra decisioni
dell'utente**: riporta conclusioni verificate sul codice di DCE e raccomandazioni dell'analisi. Le righe sono
quindi etichettate V (vincolo verificato) e R (raccomandazione), non D. Nessuna conferma dell'utente è annotata nel
file.

| Codice | Data | Decisione (una riga) | Fonte | Note |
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

---

## 7. Combat power, priorità, ricognizione

Fonti: `F5_B.md` §1 «Combat power e priorità»; `F5_G.md` §1 voce Q2 (contratto danno); `F5_J.md` §1 voce J-1.
La sezione «File riservati e decisioni di pulizia» di `F5_C.md` è in §30.

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| Combat power (aereo) | 2026-09-11 | Un blocco aereo ha un solo aggregato di combat power replicato su tutti i task (i task aerei sono ruoli, non posture esclusive); si usa `combat_score`/`get_aircraft_combat_score`, mai `combat_score_target_effectiveness` | project_priority_calc_combat_power_redesign.md:54-58 | proposta dell'analista sovrascritta dall'utente con questo vincolo (stessa fonte) |
| Priorità per categoria | 2026-09-11 | Priorità separate per `mil_category`: `get_blocks_by_criteria(mil_category=...)` più `get_priority_lists_by_mil_category` | project_priority_calc_combat_power_redesign.md:70-90 | confrontare una Company con una Division sulla stessa scala non è tatticamente significativo |
| Urban | 2026-09-11 | `Urban` è un blocco logistico/strategico a tutti gli effetti (produce `hr`, incide sul morale): classificazione intenzionale, cornice Douhet | project_priority_calc_combat_power_redesign.md:40-42 | era un diff non attribuito: l'utente ha confermato che era una sua modifica |
| #4 (geometria) | 2026-08-21 | `Cylinder` è il modello geometrico delle minacce antiaeree; un modello più accurato è un upgrade futuro; `Threat`/`Sphere`/`Hemisphere`/`Volume` sono deprecati | project_fase2_design_decisions.md:40-41 | |
| #2 (blocchi) | 2026-08-21 | Riscrivere `Production`/`Storage`/`Transport`/`Urban` sul modello di `Military.py`, con il modello logistico dichiarato (`Resource_Manager`, `Payload` con `hs`/`hc`/`hb`) | project_fase2_design_decisions.md:18-27 | [V] le 4 classi sono state riscritte (`project_virtual_session_engine_design.md:646-653`) |
| #1 (Structure) | 2026-08-21 | `Structure` resta in roadmap e va sviluppato, non deprecato | project_fase2_design_decisions.md:15-16 | |
| Scoperta 3 | 2026-09-15 | Aggiungere `physical_characteristics` per modello anche agli Aircraft (inversione della proposta dell'analista, richiesta dall'utente); il popolamento dati non è rimandabile | project_fase2_recon_combat_power_plan.md:26-35 | [V] `AIRCRAFT_PHYSICAL_CHARACTERISTICS` `Asset/Aircraft_Data.py:3628` e `Context/Context.py:134` |
| Q1 (bucket) | 2026-09-16 | La dimensione fisica resta nel bucket di calibrazione `(asset_type, dimensione)` come proxy statistico; `min_samples = 3` | project_fase2_recon_combat_power_plan.md:56-60 | [V] `min_samples` in `Context/Combat_Power_Estimation.py:125` |
| Q2 (efficiency) | 2026-09-16 | Quando l'efficienza del bersaglio è ignota si usa `1.0` (ipotesi prudenziale: sottostimare il nemico rilevato è peggio) | project_fase2_recon_combat_power_plan.md:62 | |
| Q6 (stima) | 2026-09-16 | Stima istantanea per ciclo, nessun accumulo né decadimento; `get_recon_reports` chiamato una sola volta per sweep | project_fase2_recon_combat_power_plan.md:70 | |
| Q7 (Neutral) | 2026-09-16 | Neutral non è mai osservatore e mai bersaglio militare; può comparire come osservato solo se chiamato esplicitamente fuori dal ciclo di priorità | project_fase2_recon_combat_power_plan.md:72 | guard primario in `update_military_priorities`; il guard è poi sparito da `build_recon_cp_snapshot` (`project_region_tactical_refactor_plan.md:117`) |
| `use_recon` | 2026-09-16 | Catena fog-of-war completa con default `False` ovunque; attivarla nel ciclo di simulazione reale è una decisione applicativa separata | project_fase2_recon_combat_power_plan.md:157-159 | |
| AAA in due liste | 2026-09-16 | Rimuovere `AAA` dalla lista `tc.ARMORED` di `TARGET_CLASSIFICATION`: resta solo in `AIR_DEFENSE` | project_fase2_recon_combat_power_plan.md:78 | richiesta esplicita dell'utente; non si complica la classificazione per il caso ZSU |
| Q3 (SAM/AAA/EWR) | 2026-09-22 | Il combat power 0 di SAM/AAA/EWR è la definizione (la tabella misura fuoco e manovra terra-terra), non un bug; la potenza antiaerea mancante è una dimensione separata `Military.air_defense_power()` in [0,1] con aggregazione `1 - prod(1 - d_i)`, NON confrontabile con la combat power | project_virtual_session_engine_design.md:225-247; project_session_2026_09_22_summary.md:30-31 | [V] `Block/Military.py:613`; la costante 3 è documentata in `GROUND_COMBAT_EFFICACY` (stessa fonte :226-230) |
| Q2 (contratto danno) | 2026-09-22 | Contratto del danno fissato: `accuracy` = P(colpo a segno), `destroy_capacity` = P(distruzione\|colpo); esiti KILL/DAMAGE/MISS; `MIN_EFFECTIVE_HIT_DAMAGE = 1`; soglia `Destroyed` resta `health <= 15`; `Asset.apply_damage(health_delta)` unico punto di calo; `DamageEvent` con provenienza; nessuna estrazione casuale interna | project_session_2026_09_22_summary.md:29-30; project_virtual_session_engine_design.md:190-224 | [V] `Asset.apply_damage` `Asset/Asset.py:212`, `resolve_hit` `Logic/Damage_Model.py:155`, `MIN_EFFECTIVE_HIT_DAMAGE = 1` `:86` |
| SEAD | 2026-09-22 | Nel ramo `target_cp <= 0`, solo per attaccante aereo, la priorità legge `air_defense_power` e mappa [0,1] → [0.1, 10.0]; attaccanti terra e mare restano al floor 0.1 | project_virtual_session_engine_design.md:440-455; project_session_2026_09_22_summary.md:34-35 | [V] `Logic/Tactical_Evaluation.py:759-766`; la memoria non annota una conferma esplicita dell'utente (F5_B §3) |
| `MIN_EFFECTIVE_HIT_DAMAGE` | 2026-09-22 | Confermata la costante 1: un colpo a segno ha sempre un effetto minimo, anche contro infrastrutture con `destroy_capacity` quasi nulla | project_virtual_session_engine_design.md:456-459; project_session_2026_09_22_summary.md:34-35 | [V] `Logic/Damage_Model.py:86` |
| J-1 | 2026-09-17 (data del file) | Nel rapporto di combat power che guida la priorità d'**attacco** usare il task specifico `'Attack'` della forza (`GROUND_ACTION['Attack']` / `Sea_Task.ATTACK.value`), non una somma o media su tutti i task; per l'aria il mapping è lasciato esplicito, senza indovinare | feedback_combat_power_action_selection.md:11-15 | [V] implementato in `Logic/Tactical_Evaluation.py:715-717`: `own_action = None if force_type == 'air' else ('Attack' if is_attack else 'Defense')`; `representative_combat_power` (`Logic/Tactical_Analysis.py:197-218`): per `air` ignora l'azione e prende il primo task (`:212-214`), per ground/sea usa l'azione specifica se data, altrimenti somma per compatibilità (`:215-218`); `Block/Military.py:204-256` somma gli asset (`:238`), mai media; il "mapping aria irrisolto" della memoria è stato risolto così nel codice; per il bersaglio: max(`Defense`,`Maintain`) ground / `Defense` sea / azione ignorata air (`Tactical_Evaluation.py:729-751`) |

---

## 8. Priorità aerea e loadout

Fonti: `F5_C.md` §1 «Priorità aerea e loadout» e `F5_J.md` §1 voci J-3/J-4.

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| Priorità aerea target-specific (origine) | 2026-09-11 | La priorità di una base aerea che attacca un bersaglio specifico usa il miglior loadout effettivamente disponibile con `combat_score_target_effectiveness`, non `combat_score` | project_air_priority_target_specific_loadout.md:11-17 | richiesta dell'utente 2026-09-11; implementata e committata 2026-09-12 (`ed4d74d5`); [V] `Aircraft_Data.combat_score_target_effectiveness` `:888`, `best_loadout_against_target` `:927`, `combat_aggregate_against_target` `:972`; i nomi `Region._*` della memoria sono superati dal refactoring Region del 2026-09-16 |
| Item 8 — rinvio indefinito | 2026-09-12 | Propagazione di `route_length`/`route_speed` in `combat_score_target_effectiveness` rinviata INDEFINITAMENTE dall'utente: la priorità dipende solo da velocità del veicolo e distanza (`time_to_intercept`), portata delle armi non modellata; non riaprire se non lo chiede l'utente | project_air_priority_target_specific_loadout.md:158-164 | **rinviata dall'utente** (indefinitamente); [V] default `route_length = 0.0`, `route_speed = 1.0` in `_loadout_target_effectiveness` (`Aircraft_Data.py:584`) e `_loadout_target_effectiveness_by_distribution` (`:593`); `combat_score_target_effectiveness` (`:888`) chiama `combat_score_eval` (`:789`) senza passarli |
| Item 8 — metà distribuzione pesata | 2026-09-12 | Implementata la metà "distribuzione pesata" al posto della soglia di copertura (0,85): ogni classe/dimensione del profilo contribuisce per la sua quota reale; aggiunta `combat_score_target_effectiveness_by_distribution` che preserva gli altri componenti dello score | project_air_priority_target_specific_loadout.md:166-201 | [V] `Logic/Tactical_Analysis.py:142` (ex `Region._profile_to_weapon_distribution`), `Aircraft_Data.py:892`; la versione list-based resta intatta; commit `ed4d74d5`; la conferma esplicita dell'utente è annotata per il rinvio dell'altra metà |
| Solution A — deduplicazione classificazione | 2026-09-14 | Estrarre una funzione condivisa per la regola asset → (classe, dimensione): `Context.classify_asset_dimension(asset, valid_asset_types=None)` usata da `Block.get_recognition_report` e dal produttore ground-truth; scartata la rilettura tramite `get_recognition_report(efficiency=1.0)` | project_air_priority_target_specific_loadout.md:246-268 | scelta dell'utente fra due soluzioni; [V] `Context/Context.py:301`, chiamata da `Block/Block.py:629` e `Logic/Tactical_Analysis.py:244` |
| No-visibility nel report | 2026-09-14 | `get_target_report` restituisce `None` quando il conteggio grezzo degli asset operativi è zero (nessuna visibilità, non "profilo a zero"); `target_affinity` resta neutro 1.0 | project_air_priority_target_specific_loadout.md:270-288 | punto 3 della lista dell'utente (2026-09-14); [V] `Logic/Tactical_Analysis.py:107-118`; neutro `Logic/Tactical_Evaluation.py:595-619`; la regola "invisibile → bassa priorità" e il suo ambito sono in `feedback_no_visibility_low_priority.md` (voci J-3/J-4 sotto) |
| J-3 | 2026-09-14 | Un bersaglio **senza visibilità / senza report** va mappato a priorità **BASSA**, non alta: l'assenza di ricognizione è un segnale che le risorse erano spese altrove; non gonfiarlo | feedback_no_visibility_low_priority.md:11-26 | [V] implementato via `recon_cp_snapshot`: bersaglio assente dallo snapshot = `target_cp` 0.0 (`Logic/Tactical_Evaluation.py:729-735`), che produce `combat_power_ratio = 0.1` (`:754-768`); snapshot in `Logic/Tactical_Analysis.py:54-90`; `Region.update_military_priorities(use_recon=False)` di default (`Context/Region.py:668`) e chiamato senza `use_recon` in `run_resource_management_cycle` (`:747`); `get_target_report` torna `None` se non c'è visibilità (`Tactical_Analysis.py:103-118`); test `Test_Tactical_Evaluation.py:1033-1042`; nota: per l'attaccante `air` con `target_cp<=0` il codice usa `air_defense_power()` (`:757-766`) |
| J-4 | 2026-09-14 | `_target_affinity` resta **neutrale** (profilo bersaglio vuoto → moltiplicatore 1.0): la policy "nessuna visibilità → priorità bassa" non lo tocca, perché risponde a un'altra domanda | feedback_no_visibility_low_priority.md:28-33 | [V] oggi `Logic/Tactical_Evaluation.target_affinity` (`:589-648`), torna 1.0 per stesso lato, blocco non aereo, profilo vuoto, distribuzione vuota o nessun aereo operativo (`:595-619`); entra come fattore moltiplicativo in `calculate_priority` (`:773, :777, :780`); test `Test_Tactical_Evaluation.py:610-658`; il nome `Region._target_affinity` è superato dal refactor del 2026-09-16 |
| Ambito tabella diagnostica | 2026-09-12 | La tabella diagnostica `print_target_affinity_scenarios()` copre solo `target_affinity` (non `_calc_surface_priority`, Ground_Base/Naval_Base, rami logistico/civile) | project_air_priority_target_specific_loadout.md:203-226 | scelta esplicita dell'utente fra tre opzioni; [V] `Test/Test_Region.py:1022` (`STAMPA_TARGET_AFFINITY = False`), `:1060`, `:1124`; estensione solo se l'utente la chiederà |

---

## 9. Convenzioni dei registri e degli asset

Fonte: `F5_C.md` §1 «Convenzioni dei registri e degli asset (asset_type/category, punteggi armi)».

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| Conv. asset_type/category | 2026-09-15 | `asset_type` = classe generale (`Ground_Vehicle_Asset_Type`/`Sea_Asset_Type`/`Air_Asset_Type`); `category` = sottoclasse granulare dove esiste (oggi solo Vehicle: chiavi interne di `GROUND_MILITARY_VEHICLE_ASSET`; `isCommandControl` resta su `category`); Ship/Aircraft senza sottovocabolario | project_vehicle_asset_type_category_conflict.md:21-36 | [V] `Asset/Asset.py:71-74` (conversione Enum in `__init__`), `:168-172` (setter `asset_type`); `Asset/Vehicle.py:262-299` predicati su `asset_type`, `:302` `isCommandControl` su `category`; `Block/Military.py:361` usa `asset_type`; `Context/Context.py:742/:989/:1136` enum, `:1093` `GROUND_MILITARY_VEHICLE_ASSET`, `:1001`/`:1177` dict AIR/SEA piatti. Nota: `Context.classify_asset_dimension` oggi ricava la dimensione da `physical_characteristics` e usa `asset_type` solo nel gate `valid_asset_types` (`Context/Context.py:304-339`), non il ramo descritto nella memoria |
| Estensione a Ship e Aircraft | 2026-09-15 | Normalizzazione estesa a tutte e tre le classi Mobile (Vehicle, Ship, Aircraft) su richiesta dell'utente, dopo verifica | project_vehicle_asset_type_category_conflict.md:11-19, :62-84 | [V] `Asset/Ship.py`/`Asset/Aircraft.py` predicati e `set_combat_power`/`air_combat_power` su `asset_type`; `Context/Context.py:301`; test aggiornati (non rieseguiti in F5) |
| Punteggi armi navali | 2026-08-16 (data del file) | `score = accuracy × destroy_capacity`; `accuracy` = specializzazione dell'arma, `destroy_capacity` = fragilità del bersaglio se colpito (non la destinazione d'uso dell'arma); ordine atteso dai documenti: `Soft > Armored > ship > Structure > Hard` | project_ship_weapon_scoring.md:11-19 | [V] formula `Asset/Ship_Weapon_Data.py:932-966`; template `_EFF_ASM_ANTISHIP_SUBSONIC` `:256`, `_EFF_ASM_SUPERSONIC` `:334`, `_EFF_ASM_SUPERSONIC_HEAVY` `:376`, `_EFF_NAVAL_GUN_76MM` `:493`, `_EFF_CIWS` `:717`; principio già in `Analysis/Modules/02_Asset_Ground_Naval.md:90`; discrepanza aperta del commento dei cannoni navali (`Ship_Weapon_Data.py:492` dice `Soft > Armored > ship > Hard > Structure`): v. §32 n. 8; test `Test_Ship_Weapon_Data.py:1026, :1348, :1360` |

---

## 10. Scorta munizioni per arma (A1-A6)

Fonte: `F5_A.md` §1 «Scorta munizioni per arma» (fonte più ricca; le voci A1/A2/A6 ripetute in G/H sono
deduplicate qui; la riga A6 del 2026-09-26 è distinta dalle regole SAM del 2026-09-28 in §11).

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| A1 | 2026-09-26 | Scorta per modello d'arma (`Asset/Weapon_Stores.py`, `_stores` primario; `ammunition`/`interceptor_stock` viste calcolate); regola "SAM puro" (`interceptor_shares_ammunition`) eliminata | project_ammunition_per_weapon_stock.md | [V] `Asset/Weapon_Stores.py` esiste; conseguenza adottata: S16 alzato a STRIKE_SIZE=16 (raid di 4 assorbito dal porto) |
| A2 | n.d. | Cannone di bordo come arma candidata vera: campo `gun` su 37 modelli di `Asset/Aircraft_Data.py`; AJ/ASJ 37 Viggen lasciato senza `gun` deliberatamente (anomalia dati non risolta) | project_ammunition_per_weapon_stock.md | data non annotata nei file di memoria (commit `8bd69727`) |
| A3 | 2026-09-26 | `ShotSpec.stock_per_round`: un colpo di un'arma a raffica consuma più unità di scorta (`GUN_BURST_ROUNDS = 50`) | project_ammunition_per_weapon_stock.md | [V] `Logic/Engagement_Resolver.py:729`, `Logic/Fire_Control.py:261` |
| A4 | 2026-09-26 | Filtro per tipo di missione/bersaglio (`MISSION_WEAPON_TASKS`): rimandata all'entità `Mission`, inesistente nel motore | project_ammunition_per_weapon_stock.md | |
| A5 | 2026-09-26 | Criterio di scelta arma: punteggio = Pk / costo^0,5 (`WEAPON_COST_EXPONENT` stima dichiarata, ricalibrabile), non solo Pk massima | project_ammunition_per_weapon_stock.md | [V] `Logic/Fire_Control.py:284`; noto non corretto: il `cost` dei cannoni è il prezzo dell'arma, non del colpo |
| A6 | 2026-09-26 | Revisione della proposta SAM D+B+F da rifare sopra la scorta per arma; ordine confermato dall'utente: prima A1, poi A6 | project_ammunition_per_weapon_stock.md | le regole SAM del 2026-09-28 sono in §11 |

---

## 11. Regole SAM (A6 = D + F + L) e dottrina di tiro (OV-1..3)

Fonte: `F5_H.md` §1 «Regole SAM (A6, D4 KMGU)» e «Dottrina di tiro e soglia di rottura». La voce SAM-L1 di H non è
duplicata qui perché rivista in §14; D4-KMGU e ARMI-DCS sono in §17.

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| SAM-D | 2026-09-28 | Regola D: un asset intercetta un'arma autonoma solo con un'arma **dichiarata capace** (task `Anti_Missile`); D-AM1 Osa e Stinger **No**, D-AM2 CIWS navali intercettori con quote e `rounds_per_mount`, D-AM3 il 9M311 è trattato come M1; task su Tor, Buk, S-300PS, Tunguska (missile e cannone), Gepard | project_session_2026_09_28_summary.md:87-95; Proposta_Dati_Anti_Missile.md:93-105,126-145 | [V] task `Anti_Missile` in `Context/Context.py:373-374`; assegnazioni `Asset/Ground_Weapon_Data.py:2314,2567,2663,2711,2727`; `Asset/Mobile.py:200-201,208,229,1218`; filtro in `Block/Military.py:652,687`; **ristretta in parte** dalla regola BI del 2026-11-07 (§22) |
| SAM-F | 2026-09-28 | Regola accessoria F: ordine di consumo degli intercettori fra asset (prima i soli cannoni, poi per id); dentro l'asset l'ordine era già cannoni poi missili | project_session_2026_09_28_summary.md:87-95; Proposta_Dati_Anti_Missile.md:134-136; Proposta_Regole_Allocazione_SAM.md:329,384 | [V] `Asset/Weapon_Stores.py:242` (`interceptor_rank`); `Logic/Engagement_Resolver.py:2250,2302`; `Block/Military.py:674,711` |
| SAM-A6 | 2026-09-28 | A6 approvata come **D + F + L** (B riserva eliminata; C ripresa come L senza previsione della rotta). Regole dottrinali dell'utente: priorità massima, per tempo e numero di armi, all'aereo che ha lanciato un'arma A2G se è entro il raggio d'intercettazione; sono bersagli leciti solo le armi autonome lanciate da **fuori** dalla zona d'intercettazione e solo se l'intercettore è capace. Q1 zona = V_I del singolo intercettore; Q2 colpi lanciati dentro la zona mai intercettati; Q3 classe di priorità + distribuzione fra lanciatori con tempo di valutazione/assegnazione; Q4 prelazione sì; Q5 lanciatore già rilevato; Q6 un solo task `Anti_Missile` | project_session_2026_09_28_summary.md:45-72; Proposta_Regole_Allocazione_SAM.md:303-311,413-437 | [V] `_may_intercept` `Logic/Engagement_Resolver.py:3698`; **ristretta** dalla regola BI del 2026-11-07 (§22) |
| SAM-L2 | 2026-09-28 | L2: i lanciatori A2G contro la forza del tiratore, a portata, passano davanti a ogni altro bersaglio; **dentro** la classe resta la copertura (`_engaged_shooters`), così più lanciatori si ripartiscono fra le difese; salva normale della fire control | project_session_2026_09_28_summary.md:59-67; Proposta_Regole_Allocazione_SAM.md:347-352,420-428,479-482 | [V] `_schedule_next` `Logic/Engagement_Resolver.py:2761` |
| SAM-L3 | 2026-09-28 | L3: alla prima salva A2G di un aereo, i tiratori che lo hanno a portata annullano il lancio programmato (contatore di generazione) e **ridecidono dopo il proprio `refire_interval`** (tempo di valutazione e assegnazione, senza costanti nuove); la prima stesura ridecideva subito e due lanciatori simultanei non venivano ripartiti | project_session_2026_09_28_summary.md:59-67; Proposta_Regole_Allocazione_SAM.md:354-358,429-435,483-494 | [V] `_register_launcher` `Logic/Engagement_Resolver.py:3311`, `_on_decide` `:3363`; limite dichiarato: legame C2 fra unità non modellato (Fase 0 C2) |
| SAM-S19 | 2026-09-28 | Scenario persistente S19 Air_Defence (Strela sorvolo/standoff, Tor arretrato/avanzato); la riproduzione Strela/Buk diventa test persistente | project_session_2026_09_28_summary.md:77-85; Proposta_Regole_Allocazione_SAM.md:439-460 | [V] `Test/Test_Session_Scenarios_S19_Air_Defence.py:130`; il vecchio nome `TestLauncherInsideInterceptionZone` non esiste più (v. §32 n. 22), `TestLauncherPriority` in `Test/Test_Engagement_Resolver.py:2102` |
| OV-1 | 2026-09-29 | Overkill, regola C: saturazione del bersaglio per la forza a `P_cov >= 0,9`, unica per lato in `Context/Doctrine.py`; ambito forza intera | project_session_2026_09_29_summary.md:34-37; Proposta_Overkill_Tiro.md:105-130 | [V] `FIRE_KILL_THRESHOLD = 0.9`, `DEFAULT_FIRE_DOCTRINE` per lato `Context/Doctrine.py:335-344`; uso in `Logic/Engagement_Resolver.py:2809` e `_coverage` `:2983` |
| OV-2 | 2026-09-29 | Overkill, tetto per tiratore e bersaglio **"due missili, poi guarda"** (`max_rounds_in_flight = 2`); una salva non si spezza (parte intera anche se supera il tetto); i lanciatori L2 sono esenti dalla saturazione ma non dal tetto | project_session_2026_09_29_summary.md:34-37; Proposta_Overkill_Tiro.md:112-120,132-139 | [V] `FIRE_MAX_ROUNDS_IN_FLIGHT` e valore 2 `Context/Doctrine.py:325,336,339`; `_blocked` `Logic/Engagement_Resolver.py:3000` |
| OV-3 | 2026-09-29 | Overkill, dettagli accettati: salve in volo possibili bersagli di intercettazione **ignorate** nella stima; quando tutti i bersagli sono saturi il tiratore aspetta il primo impatto previsto e ridecide, mai prima del prossimo istante di tiro | Proposta_Overkill_Tiro.md:113-114,118-120,138-139 | [V] `_wait` `Logic/Engagement_Resolver.py:3015`; esiti misurati (salve sprecate 0 in S19 e S1) in `Proposta_Overkill_Tiro.md:141-159`, non rieseguiti oggi |

---

## 12. Soglia di rottura stocastica (RB-1..RB-7)

Fonte: `F5_G.md` §1 «Regole SAM e soglia di rottura» (fonte più ricca); il dettaglio RWR di `F5_H.md` è aggiunto
alla nota di RB-7 (la voce RB-RWR di H è deduplicata).

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| RB-1 | 2026-09-29 | Tempra estratta una volta per forza e per ingaggio; logit-normale con mediana 0,30 e σ = 0,5 | Proposta_Soglia_Rottura_Stocastica.md:431-436; project_session_2026_09_29_summary.md:19-25 | [V] `Context/Doctrine.py:92-127`; approvata |
| RB-2 | 2026-09-29 | Morale come ingresso al risolutore (None = neutro, α = 0,3), non letto da `Block.morale` | Proposta_Soglia_Rottura_Stocastica.md:433 | D9: correggere `Block.morale` più avanti |
| RB-3 | 2026-09-29 | D4 (rapporto di forze a conteggio puro) **respinta**: un Kub non vale un Buk e la potenza di SAM/AAA non è nella combat power; adottata l'efficacia antiaerea come aerei abbattuti attesi E(N): riferimento A-10 (`Aircraft_Attacker` med), 200 m/s, attraversamento lungo il diametro, tabella dai registri + correzioni opzionali, scala κ = 2 per le forze aeree, conteggio con SAM puri a peso 0 per terra/mare | Proposta_Soglia_Rottura_Stocastica.md:434-439; project_session_2026_09_29_summary.md:24-25 | [V] `Context/Air_Defense_Efficacy.py:330,356,400` |
| RB-4 | 2026-09-29 | Fuoco senza risposta γ = 0,3; postura P = 1,2; shock con minimo 2 perdite e soglia 2/3 · B(t) | Proposta_Soglia_Rottura_Stocastica.md:441-443 | |
| RB-5 | 2026-09-29 | Flusso casuale separato per la tempra (`temper_event_id`), così le estrazioni di rilevamento/danno non si spostano | Proposta_Soglia_Rottura_Stocastica.md:444; project_session_2026_09_29_summary.md:19-21 | [V] `Logic/Session_Simulator.py:1032`, `Logic/Engagement_Resolver.py:1981,4100-4119` |
| RB-6 | 2026-09-29 | Armi dello stesso sistema di puntamento non indipendenti (tempo-canale condiviso); fuoco senza risposta valutato con l'RWR di ogni aereo per categoria SAM; minaccia percepita sulla scorta di dotazione stimata, non residua; classificazione SAM per sistema missilistico da `classificazione_sam_1950_2000.md` | Proposta_Soglia_Rottura_Stocastica.md:445-448; project_session_2026_09_29_summary.md:30-42 | richieste/decisioni dell'utente, implementate; [V] `Asset/Aircraft_Rwr_Data.py:39-51`, `Context/Air_Defense_Efficacy.py:237` |
| RB-7 | 2026-09-29 | Dati RWR: SPO-15 rileva lo Shilka (verificato dall'utente in DCS); SPO-10 = 4 quadranti, «SAM» generico, solo tracciamento; SPO-15 = 8 settori, 3 classi; proposte della ricerca su F-14A, C-17A, Tu-95MS, Viggen | Proposta_Soglia_Rottura_Stocastica.md:449; project_session_2026_09_29_summary.md:37-42 | [V] `Asset/Aircraft_Rwr_Data.py:25-27,64,68,165-187` (65 aerei: classi distinte, modalità ricerca/tracciamento/guida, settori, EWR); limiti: settori e modalità non usati dal modello fino a R-CLS; la voce RB-RWR di `F5_H.md` è questa stessa decisione |

---

## 13. R-INT e R-CLS (RWR)

Fonte: `F5_H.md` §1 «R-INT e R-CLS (RWR)».

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| RINT-1 | 2026-09-30 | R-INT: l'intercettazione richiede traccia del colpo + tempo di reazione (`t_traccia + τ <= t_impact`); τ differenziato: lancio osservato (l'intercettore aveva già rilevato il lanciatore) → VAL+COM+ATT, colpo scoperto all'ingresso nel raggio aereo → RIV+VAL+COM+ATT | project_session_2026_09_30_summary.md:18-24; Proposta_Intercettazione_Reazione.md:94-103 | [V] `_in_time` `Logic/Engagement_Resolver.py:3842`, `_round_track_time` `:3804`, `_air_detection_range` `:3787`, `_detection_time_of` `:3728`; test `TestInterceptionReaction` `Test/Test_Engagement_Resolver.py:2010` |
| RINT-2 | 2026-09-30 | R-INT, scelte confermate: rilevamento del colpo **deterministico** (geometria, nessuna estrazione RNG) e rilevamento **per asset** fino alla Fase 0 C2; tempo di volo nullo → mai intercettato; una Pd sul colpo in futuro andrà su flusso RNG separato e solo con un dato RCS | project_session_2026_09_30_summary.md:19-24,50-51; Proposta_Intercettazione_Reazione.md:94-103 | [V] nessun RNG in `_in_time`/`_round_track_time` (`Logic/Engagement_Resolver.py:3804-3842`); misura S19 invariata su 16 seed in `Proposta_Intercettazione_Reazione.md:116-121` |
| RCLS-1 | 2026-09-30 | R-CLS: quando l'emettitore è percepito **solo** dall'RWR, la minaccia è stimata sulla **media** del catalogo della sua classe RWR (classe più fine della formazione) nel dominio terra/mare; se un sensore della forza lo identifica, E(N) esatta | project_session_2026_09_30_summary.md:25-31; Proposta_Uso_Classi_Settori_RWR.md:102-106,108-125 | [V] `default_rwr_catalogue` `Context/Air_Defense_Efficacy.py:683`, `class_threat_weight` `:706`, `rwr_class_of` `:652`; `rwr_class` e `rwr_catalogue` in `Logic/Engagement_Resolver.py:2005,2029,2429-2462`; test `TestRwrClassThreat` `Test/Test_Air_Defense_Efficacy.py:270` |
| RCLS-2 | 2026-09-30 | R-CLS, rinvii e agganci: settori, `ewr` e `confidence` rimandati al modulo rotte/evasione e al SEAD; `rwr_catalogue` è parametro di `resolve_engagement`, futuro inventario del nemico via campo `users` | project_session_2026_09_30_summary.md:30-33,50-51; Proposta_Uso_Classi_Settori_RWR.md:102-106 | [V] parametro `rwr_catalogue=None` in `Logic/Engagement_Resolver.py:1982,2005` |

---

## 14. L1: lanciatore come bersaglio

Fonte: `F5_A.md` §1 «L1 lanciatore come bersaglio» (completa della revisione a-e, regola finale, SD-1..6, scelta
A, formulazione, Q-L1-1..4). La voce SAM-L1 del 2026-09-28 (`F5_H.md`) è rivista da questa e non è duplicata.

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| L1 (origine) | 2026-09-28 | Regola dell'utente (Proposta_Regole_Allocazione_SAM §7.7): colpi lanciati dentro il V_I dell'intercettore non si intercettano mai, soglia a margine zero | project_bi_blocco3_punti_aperti.md | superata dalla revisione a-e (2026-11-24/25); regola 2026-09-28: intercettabile solo arma autonoma, con capacità D e punto di lancio fuori dal V_I (bordo = dentro), allocazione per salva [V] `_may_intercept` `Logic/Engagement_Resolver.py:3698`; citazione incoerente fra le fonti (Q1/Q2 vs Q2), v. `F5_A.md` §3 |
| a | 2026-11-24 | = 2: esclusione CONDIZIONATA, vale solo se il lanciatore è davvero un bersaglio immediato; altrimenti il colpo resta intercettabile (R-INT controlla il tempo) | project_l1_revisione_decisioni.md | |
| c | 2026-11-24 | = 2: "bersaglio immediato" = lanciatore già rilevato dall'intercettore E intercettore con arma con scorta e portata per colpirlo (stessa condizione di L2, `_in_range_at`) | project_l1_revisione_decisioni.md | ripiego "solo rilevato al lancio" approvato ma non raccomandato |
| d | 2026-11-24 | = 2: zona di L1 = raggio dell'arma che intercetta (solo task `Anti_Missile`), non il V_I di tutte le armi antiaeree | project_l1_revisione_decisioni.md | conseguenza accettata: il Burke non intercetta i colpi di un lanciatore già rilevato entro 240 km |
| e | 2026-11-24 | = 1: confronto netto, soglia a margine zero, bordo = dentro, nessuna fascia di transizione, nessuna costante nuova | project_l1_revisione_decisioni.md | confermata dopo un'iniziale scelta 2 |
| regola finale | 2026-11-24 | L'intercettore non intercetta i colpi di un lanciatore solo se (1) il punto di lancio è dentro la zona dell'arma che intercetta E (2) il lanciatore è un suo bersaglio immediato | project_l1_revisione_decisioni.md | [V] `_may_intercept` `Logic/Engagement_Resolver.py:3698` |
| Q-L1-1 | 2026-11-25 | Interruttore temporaneo, si decide al blocco 6 | project_l1_revisione_decisioni.md | superato: interruttore eliminato il 2026-11-25; rimando: `Stato_Progetto_DES.md` §3 n. 3 |
| Q-L1-2 | 2026-11-25 | Accendere dopo il rapporto del blocco 4 | project_l1_revisione_decisioni.md | |
| Q-L1-3 | 2026-11-25 | Prima L1 (con fotografia propria), poi BI | project_l1_revisione_decisioni.md | |
| Q-L1-4 | 2026-11-25 | Scenario S37 che eserciti davvero l'esclusione: non farlo ora | project_l1_revisione_decisioni.md | facoltativo, Proposta separata |
| SD-1..SD-6 | 2026-11-25 | CONFERMATE dall'utente: istante di tiro max(t_ready, t_launch); zona per arma (unione); metodo in `Mobile`; nessun ripiego sul V_I; un solo interruttore; stato del lanciatore dopo il lancio ignorato | project_l1_revisione_decisioni.md | scelte dell'analista confermate; [V] `interceptor_envelopes` `Asset/Mobile.py:1139` |
| scelta A (problema 1) | 2026-11-25 | Condizione (2) = SOLO portata e scorta via `_in_range_at`; nessun altro filtro di `_schedule_next` (niente `not_before`, `_is_deferred`, `activity_end`, a terra, `exhausted`) | project_l1_revisione_decisioni.md | [V] `Logic/Engagement_Resolver.py:3287` |
| formulazione | 2026-11-25 | Testo da usare: "Se il lanciatore spara da dentro la zona dell'arma e l'intercettore può già colpirlo, è un bersaglio: le sue salve non si intercettano." | project_l1_revisione_decisioni.md | adottata in commenti, test e manuale; la regola "zona = salve non intercettate" senza la condizione (2) è scartata |

---

## 15. Volumi di rilevamento e intercettazione

Fonte: `F5_A.md` §1 «Volumi di rilevamento/intercettazione»; integrata la voce M-5 da `F5_G.md` §1 (rimando).

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| D-1..D-7 (gruppo) | 2026-09-26 | Richiesta dell'utente: rilevamento e intercettazione dipendono da sistemi spesso distinti → due volumi geometrici separati per lo stesso sito (`ThreatAA`/`DetectionThreat`, `ThreatMode`) | project_detection_interception_volumes.md | le singole D-1..D-7 non sono enumerate nei file di memoria; dettaglio già nella `Proposta_Volumi_Rilevamento_Intercettazione.md` (committata) |
| D-5 | 2026-09-26 | (già nel tema D-5: opzione 2, Pd dipendente dalla permanenza) | project_detection_interception_volumes.md | v. §18 |
| D-4b/D-4c | 2026-11-04 | FATTE (dati dei sensori) | project_detection_interception_volumes.md | v. §20 |
| D-7 seconda parte | 2026-09-26 | Cueing EWR→SAM e reti di sensori sinergiche: rimandata alla Fase 0 (gerarchia C2); dubbio dichiarato dell'utente sull'efficienza di comunicazione in epoca WWII, a discrezione futura | project_detection_interception_volumes.md | rimando: `Stato_Progetto_DES.md` §4 (cueing non fatto) |
| D-8 | 2026-09-26 | Firma della Proposta B (rotte d'attacco/quota di sgancio) aggiornata con le due liste di minacce, da fare insieme a quella Proposta, non prima | project_detection_interception_volumes.md | scelta di pianificazione, non esplicitamente confermata dall'utente nei file di memoria |
| M-5 (rimando) | 2026-09-26 | `AVOID_DETECTION` aggira il rilevamento ma attraversa l'intercettazione con corda limitata se necessario: **mai assumere** che evitare il rilevamento eviti automaticamente l'intercettazione; verificare sempre sui valori dichiarati | project_session_2026_09_26_summary.md:80-83 | rimando: voce completa in §16 (convenzioni della Missione); [V] `ThreatMode.AVOID_DETECTION` `Logic/Air_Route_Manager.py:48-50,62-63`, avviso senza volumi di rilevamento `:1412-1413`, tratto di intercettazione `:1813` |

---

## 16. Convenzioni della Missione (M-1..M-6), regola antiaerea B1 e CONVENZIONE-NEB

Fonti: `F5_G.md` §1 «Convenzioni della Missione (2026-09-26)» (fonte più ricca; `F5_H.md` ha solo il rimando);
`F5_H.md` §1 «Regola antiaerea (B1)» e la voce CONVENZIONE-NEB (recuperata fuori dai temi del compito H). Le voci
M-3 e M-4 sono unite con B-B5 e B-B4 di H (entrambe le date).

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| M-1 | 2026-09-26 | Una sessione = al più una missione per asset (mai ripetuta); rifornimento in volo dentro la missione; rientro a terra per rifornire = fine missione + missione nuova successiva | project_session_2026_09_26_summary.md:70-73 | verificata coerente nel nucleo col motore, richiede l'entità `Mission` (allora inesistente); oggi `Mission` esiste (§3) |
| M-2 | 2026-09-26 | Una minaccia non evitabile in prossimità del target va accettata (non blocca l'attacco), anche se il pericolo lì supera quello tollerato altrove sulla rotta | project_session_2026_09_26_summary.md:74-76 | principio già applicato nel fix Bug2 di `Air_Route_Manager` e riconfermato per il design dei volumi; [V] `extractTerminalThreats`/`applyTerminalThreatsDanger` `Logic/Air_Route_Manager.py:1644-1652` |
| M-3 = B-B5 | 2026-09-26/27 | Direzione d'attacco libera/ottimizzata dall'algoritmo (non imposta dal C2, per ora) | project_session_2026_09_26_summary.md:77-78; project_session_2026_09_27_summary.md:14-33; Proposta_Munizioni_Compatibili_e_Rotte_Attacco.md:10 | [V] `plan_attack_profile` in `Logic/Weapon_Delivery.py:657` (la scelta del candidato non è stata riletta riga per riga) |
| M-4 = B-B4 | 2026-09-26/27 | Profili di sgancio: tutti e tre ammessi (livellato/picchiata/cabrata), anche se solo il livellato ha oggi una formula balistica pronta; un solo modello balistico vettoriale nel vuoto + fattori drag dichiarati (low 0,9/1,05; high 0,5/1,3); `glide_ratio` e `standoff_range_km` come casi speciali; drag selezionabile: finestra `low_drag` se la quota ci sta, altrimenti `high_drag` | project_session_2026_09_26_summary.md:78-79; project_session_2026_09_27_summary.md:20-22; Proposta_Munizioni_Compatibili_e_Rotte_Attacco.md:6-11 | [V] `DRAG_FACTORS` `Logic/Weapon_Delivery.py:123-125`, finestra per quota `:334` |
| M-5 | 2026-09-26 | `AVOID_DETECTION` aggira il rilevamento ma attraversa l'intercettazione con corda limitata se necessario: **mai assumere** che evitare il rilevamento eviti automaticamente l'intercettazione (anche se per i SAM tipici è quasi sempre vero); verificare sempre sui valori dichiarati | project_session_2026_09_26_summary.md:80-83 | regola di design già in `project_detection_interception_volumes.md:28-34`; [V] `ThreatMode.AVOID_DETECTION` `Logic/Air_Route_Manager.py:48-50,62-63`, avviso senza volumi di rilevamento `:1412-1413`, tratto di intercettazione `:1813` |
| M-6 | 2026-09-26 | Criterio di scelta dell'arma: compromesso Pk/costo (non solo Pk massima); formula esatta lasciata all'implementatore, dichiarata e ricalibrabile | project_session_2026_09_26_summary.md:84-85 | [V] `preference_score = Pk / costo ** WEAPON_COST_EXPONENT` `Logic/Fire_Control.py:59-64,708-711`; `WEAPON_COST_EXPONENT` `:263-282` |
| AA-B1 | 2026-09-24 | Un aereo è in linea di massima un bersaglio `Soft`; l'attacker CAS dedicato (A-10, Su-25; **non** un F-16, che è fighter-bomber) ≈ `Armored` se non ci sono incongruenze evidenti a parità d'arma, altrimenti Soft; Fighter e Fighter_Bomber con valori inferiori all'attacker; Bomber/Heavy_Bomber classificazione inferiore o uguale al fighter (più strutturati ma più grandi e meno manovrabili) | project_session_2026_09_24_summary.md:28-33; Proposta_Efficacia_Antiaerea.md:17-38 | [V] classi `AIR_TARGET_CLASSES` e mappatura in `Context/Context.py:1957-1985`, `get_air_target_class` `:1988`; chiavi `Aircraft`/`Aircraft_Attacker`/`Aircraft_Heavy`/`Helicopter*` nei template `Asset/Ground_Weapon_Data.py:297-309,350-362,403-415,566-572`; lettura della classe nel fire control `Logic/Fire_Control.py:548-561` |
| AA-B1-tab | 2026-09-24 | Tabelle da aggiornare: `AMMO_TARGET_EFFECTIVENESS`, `_EFF_AA_CANNON*`, `_EFF_SAM_*` in `Ground_Weapon_Data.py` e gli analoghi in `Ship_Weapon_Data.py`; l'accuracy contro aerei va definita a parte (le righe Soft/Armored dei SAM sono accuratezze contro terra) | project_session_2026_09_24_summary.md:33-36 | [V] `Asset/Ground_Weapon_Data.py:111,314,367,530,585,640`; righe aeree nei template `:297-309` ecc.; incrocio arma-bersaglio in `Logic/Fire_Control.py:599` |
| AA-B1-mod | 2026-09-24 | Eccezioni per modello e campi nuovo registro: `ground_fire_armored` (solo cellule CAS corazzate) e `air_target_class` (override per modello); Su-24M, Su-24MR confermato dall'utente, MiG-25RB come fighter | project_session_2026_09_24_summary.md:46 | [V] `Asset/Aircraft_Data.py:97` (campi opzionali), `:123-136`; `ground_fire_armored: True` per A-10/Su-25 ecc. `:1729` ecc.; `air_target_class: AIR_TARGET_CLASS_AIRCRAFT` per MiG-25RB `:2696` e Su-24M/MR `:2920,2958` (commenti con data 2026-09-24) |
| AA-B1-stato | 2026-09-24 | B1+B2 fatti e verificati: righe aeree nei template, `Context.get_air_target_class`, campi in `Aircraft_Data`, `Logic/Fire_Control.py`, test S19 | project_session_2026_09_24_summary.md:46 | [V] i simboli esistono come sopra; nota: l'intestazione di `Proposta_Efficacia_Antiaerea.md:3` dice ancora «PROPOSTA, in attesa» (§32 n. 21) |
| CONVENZIONE-NEB | 2026-09-25 | **[D da confermare]** Nebbia di guerra: `unseen_factor` modulato dall'efficienza di ricognizione dell'osservatore (`UNSEEN_DETECTION_FACTOR = 0.5`, `RECON_EFFICIENCY_FOG_RELIEF = 0.5`), aggregazione su più `Military` dello stesso lato **il massimo** (non la media) | project_session_2026_09_25_summary.md:23-30 | [V] `Logic/Engagement_Resolver.py:614-615,1506,1546,1584-1659`; `Logic/Tactical_Analysis.py:54` (`build_recon_cp_snapshot`); decisione recuperata in F5 fuori dai temi del compito H e non ancora riconfermata |

**Limiti segnalati (non decisioni):** in `project_session_2026_09_25_summary.md:33-44` restano non verificati il
bug di `Region.get_blocks_by_criteria` con `category='Military'`, la nebbia «debole» perché `get_recognition_report`
produce sempre un report per ogni `Military` nemica e l'uso di `random` globale nella sola istantanea
pre-sessione; `Block/Military.py:464` chiama `is_helibase()` senza definizione in `Source/` [V grep].

---

## 17. Bombe e rotte d'attacco

Fonte: `F5_H.md` §1 «Bombe e rotte d'attacco (B1-B6 della Proposta B)» e `F5_H.md` §1 «Regole SAM (A6, D4 KMGU)»
per D4-KMGU e ARMI-DCS; la regressione A-10C viene da `F5_E.md` con la correzione di `F5_Note_Unione.md` §1 n. 5.
Le voci `B-B4` e `B-B5` sono unite a `M-4` e `M-3` in §16 (entrambe le date): qui non duplicate.

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| PORT-1 | 2026-09-24 | Controllo di portata nel motore: `ShotSpec.max_range` opzionale, tiro rimandato all'ingresso in portata (`not_before`), il tiratore può ingaggiare altri bersagli; geometria isolata in `engagement_intervals` / `engagement_intervals_without_legs`, punto d'aggancio per i volumi (D); `Fire_Control` riempie `max_range`; corretto bug velocità ASM (m/s, non Mach) | project_session_2026_09_24_summary.md:51-54 | [V] `ShotSpec.max_range` `Logic/Engagement_Resolver.py:728`, `engagement_intervals` `:1922`, `engagement_intervals_without_legs` `:1955`, `not_before` `:1796,2860`; riempimento in `Logic/Fire_Control.py:120-125,837`; `09_24:51` diceva «NON committato al momento della scrittura», oggi il codice c'è |
| B-DATI | 2026-09-26 | B1 (dati `release` delle bombe, finestra di rilascio: quota/velocità/angolo/resistenza): D1-D3 e D5 approvate e scritte per 29/32 bombe; 3 KGBU sospese (D4, poi chiusa il 2026-09-28 → 31 voci) | project_session_2026_09_26_summary.md:42-43; Proposta_Dati_Rilascio_Bombe.md:373-420,454-470 | [V] blocco `release` in `Asset/Aircraft_Weapon_Data.py:5391` e lettura in `Logic/Weapon_Delivery.py:14-15,123-125,228-267`; nota: intestazione `Proposta_Dati_Rilascio_Bombe.md:3` ancora «in attesa» (§32 n. 21) |
| B-B2 | 2026-09-27 | B2: il pianificatore d'attacco vale per **tutte** le missioni (DCS e virtuali) | project_session_2026_09_27_summary.md:23-24; Proposta_Munizioni_Compatibili_e_Rotte_Attacco.md:6-10,617-618 | [V] `plan_attack_profile` `Logic/Weapon_Delivery.py:657` |
| B-B3 | 2026-09-27 | B3 sostituita dalla D-8 della proposta volumi: due liste di minacce nella firma di `plan_attack_profile` e `t_lancio = max(t_in V_I, t_contatto V_R + acquisition) + min_fire_time` | project_session_2026_09_27_summary.md:23-24; Proposta_Munizioni_Compatibili_e_Rotte_Attacco.md:6-10; Proposta_Volumi_Rilevamento_Intercettazione.md:652-653 | [V] `ThreatExposure` `Command/Attack_Types.py:35`; `plan_attack_profile` `Logic/Weapon_Delivery.py:657` |
| B-B6 | 2026-09-27 | B6 subito: il DES ricava `max_range` (gittata obliqua) e `time_of_flight` delle bombe da `Weapon_Delivery.bomb_engagement_estimate`, quota = z tiratore − z bersaglio, velocità = `attack.speed` del loadout; fuori finestra si porta al valore ammesso più vicino | project_session_2026_09_27_summary.md:16-19; Proposta_Munizioni_Compatibili_e_Rotte_Attacco.md:6-10,624-625 | [V] `bomb_engagement_estimate` `Logic/Weapon_Delivery.py:343`; uso in `Logic/Fire_Control.py:834-854`; test `TestFireControlBombRelease` `Test/Test_Fire_Control.py:583`; nessuno scenario cambiò esito perché gli aerei volano a 5000 m (`09_27:32-33`) |
| B-SCOST | 2026-09-27 | Scostamenti/limiti dichiarati: tratto d'attacco con l'intervallo analitico `_segment_cylinder_interval` e non `route_threat_windows` (sympy troppo lento); geometria picchiata/cabrata solo nella balistica; sfera DES senza distanza minima; aerei sotto il `min_altitude` della bomba «alzati» dal DES (clamp) | project_session_2026_09_27_summary.md:37-41; Proposta_Munizioni_Compatibili_e_Rotte_Attacco.md:16-19 | [V] `plan_attack_profile` usa le finestre analitiche in `Logic/Weapon_Delivery.py:657` (dettaglio non riletto riga per riga); `route_threat_windows` senza consumatori di produzione per `09_27:38-39` non riverificato oggi |
| D4-KMGU | 2026-09-28 | D4 chiusa: l'utente ha verificato in DCS che nessuna arma si chiama KGBU e che il dispenser è il KMG-2F/2B (KMGU-2), che resta sul pilone; `KGBU-2AO`/`KGBU-2PTAB` → `KMGU-2AO`/`KMGU-2PTAB`, `KGBU-96r` eliminata (doppione), `weight` 525, `dispenser: True` a livello di voce, `release` solo level 30-1000 m / 500-1100 km/h / drag high; nessuna logica dedicata (gittata ~0,7 km da 200 m) | project_session_2026_09_28_summary.md:38-44; Proposta_Dati_Rilascio_Bombe.md:454-468 | [V] `Asset/Aircraft_Weapon_Data.py:7936,7945,8004,8013`; voci in `Aircraft_Weapon_Data.py:239-240`; test `Test_Weapon_Delivery.py:172` |
| ARMI-DCS | 2026-09-28 | Seconda ricerca con schema esatto: 4 AAM, 12 ASM, 23 bombe inserite nei registri DCS (+ righe `_WEAPON_PARAM_TYPE`); Kh-22/Kh-58U non inseriti (alias), Kh-41 320 kg, KD-20 ricostruito, classi di efficienza ereditate, LS-6 planante con standoff (10, 60), Mk-84 AIR drag selezionabile; correzioni documentate in `Ricerca_Armi_DCS_2026_09_28/README.md` | project_session_2026_09_28_summary.md:97-103 | [V] voci `Kh-41`, `KD-20`, `LS-6*`, `Mk-84 AIR*` in `Asset/Aircraft_Weapon_Data.py:197-204,248-250,256-257,4220,5208,9046`; `'release'` e standoff nelle bombe `:5391,6386,6453,6520`; il conteggio 4/12/23 non è stato ricontato nel registro |
| A-10C `self_escort_capability` (decisione 8 F7) | 2026-10-18 | Flag `self_escort_capability = True` sui loadout con AIM-9M (verifica dell'utente in DCS), passo separato dopo l'approvazione F7a; S28 `self_defence` diventa caso positivo (4 esecuzioni cambiate) | project_session_2026_10_18_summary.md:19-21,30-34 | **correzione (Note_Unione §1 n. 5)**: i 5 loadout sono **3 dell'A-10C** (`Asset/Aircraft_Loadouts.py:1679,1713,1746`, blocco da `:1672`) e **2 dell'A-10C II** (`:1784,1818`, blocco da `:1777`) [V], non «5 loadout A-10C II»; «Low Level Bomb Run senza AIM-9» corrisponde oggi a un loadout **A-20G Havoc** (`Asset/Aircraft_Loadouts.py:1850-1855` [V]), frase stantia da non riportare come A-10C; rimando: `Piano_Implementazione_Missione.md:482-484`, `F4_Differenze_Scenari.md` «Correzione dati A-10C», commit `3cbb4226` |

---

## 18. D-5: permanenza e dwell

Fonte: `F5_A.md` §1 «D-5 permanenza e dwell» e «Guida concettuale e S36» (S36 appartiene a questo tema); la
ricerca dwell D1-D4 aggiunta da `F5_F.md` §1.

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| D-5 (origine) | ≤ 2026-09-26 | Opzione 2 della D-5, scelta esplicita dell'utente: `dwell_time_s` per sensore e Pd del risolutore dipendente dalla permanenza nel volume, non solo dalla distanza minima | project_detection_interception_volumes.md | il "se" non si riapre, le Proposte discutono il "come"; motivazione: l'aggiramento puro allungherebbe troppo le rotte e annullare missioni per rilevamento inevitabile sarebbe eccessivo in contesto Guerra Fredda |
| DW-1 | 2026-11-06 | Dwell = periodo di rivisita = 60 / giri al minuto (un giro d'antenna), nessun colpo di conferma | project_dwell_time_d5.md | |
| DW-2 | 2026-11-06 | EWR: "regime normale se citato", altrimenti rotazione più veloce (diversa dalla raccomandazione); AMES-Type-80 = 15 s [S]; 9 EWR col valore di fonte, 5 senza valore | project_dwell_time_d5.md | superata in parte da DW9-10 (2026-11-17); valori per modello nei registri e nella `Proposta_Dwell_Time_Rilevamento.md` (committata) |
| DW-3 | 2026-11-06 | Legge L1: Pd = min(1, permanenza/dwell) × Pd(d); legge unica per ogni sensore di rilevamento | project_dwell_time_d5.md | l'utente aveva scelto per errore L2 e l'ha corretta; i sensori senza dato restano alla legge attuale |
| DW-4 | 2026-11-06 | Permanenza calcolata nel risolutore dai tratti, non tagliata all'inizio della finestra | project_dwell_time_d5.md | |
| DW-5 | 2026-11-06 | Interruttore `Engagement_Resolver.D5_DWELL_TIME` spento di default, accensione da decidere dopo la verifica | project_dwell_time_d5.md | superata dall'accensione del 2026-11-18 (riga sotto) |
| D-5 accensione | 2026-11-18 | `D5_DWELL_TIME = True` di default (richiesta dell'utente dopo la sonda S-5) | project_dwell_dw9_estensione.md | rimando: `Stato_Progetto_DES.md` §2; [V] `Engagement_Resolver.py:626` |
| DW-6 | 2026-11-06 | Sì al blocco B: pianificatore con la stessa legge (metriche coerenti), `AVOID_DETECTION` invariato | project_dwell_time_d5.md | |
| DW-7 | 2026-11-06 | Rimandare il blocco C (attraversamento a corda limitata); l'orizzonte radar nel DES è attività separata | project_dwell_time_d5.md | pendente: rimando: `Stato_Progetto_DES.md` §3 n. 6 e §4 |
| DW-8 | 2026-11-06 | Scenario S32-DWELL: 5 varianti × 4 semi = 20 esecuzioni nuove | project_dwell_time_d5.md | |
| DW-9 (prima forma) | 2026-11-06 | "Solo il meccanismo ora": legge generica per ogni osservatore, valori solo ai 10 EWR; SAM/AAA sono tiratori, nessun valore stimato senza fonte | project_dwell_time_d5.md | superata dalla DW-9 rivista (riga sotto) |
| DW-9 rivista | 2026-11-06 | Dwell per tutti gli asset del DES tranne gli aerei non AWACS (SAM, AAA, navi, TVD, vista, AWACS); stime per confronto [S] con analogo indicato per nome dove manca il dato; dwell solo alla funzione di RICERCA (nessun dwell a inseguimento/tracciamento); vista e TVD con L1 = approssimazione da annotare (legge cumulativa Koopman futura) | project_dwell_time_d5.md | ogni stima marcata [S] nel codice e raccolta nel registro dei dwell stimati |
| linea di design DW-9 | 2026-11-17 | Dwell fisso per sensore, solo ricerca, nessuna dipendenza da distanza/modo/carico; dove la fonte dà un intervallo: regime normale se citato, altrimenti media geometrica degli estremi, banda d'incertezza accanto al valore | project_dwell_dw9_estensione.md | rinvii dichiarati: legge cumulativa (Koopman), orizzonte radar; sostituisce il ripiego "rotazione più veloce" di DW-2 |
| DW9-1 | 2026-11-17 | Buk 9,0 s [S] (banda 4,3-20); Tor 3,0 s FONTE ("all-round view", pagina incollata dall'utente, non "a settore") | project_dwell_dw9_estensione.md | |
| DW9-2 | 2026-11-17 | A2: `dwell_time_s` + chiave documentale `search_model` nel dizionario del sensore | project_dwell_dw9_estensione.md | verificato nei registri, es. `Asset/Ship_Data.py:508-509` |
| DW9-3 | 2026-11-17 | Shilka 7,3 s [S] (banda 3-18) | project_dwell_dw9_estensione.md | refuso del piano corretto prima dell'esecuzione (18,0 → 7,3) |
| DW9-4 | 2026-11-17 | S-300PS 12 s [S] (analogo 64N6E); Tunguska 1,82 s [S] (analogo Osa) | project_dwell_dw9_estensione.md | |
| DW9-5 | 2026-11-17 | Navi, tutte opzione (a): SPS-49 5 s; Type 054A 2 s; Molniya 7,1 s; SPY-1/Type 346 5 s | project_dwell_dw9_estensione.md | |
| DW9-6 | 2026-11-17 | Vista e TVD 3,2 s [S], con nota di approssimazione | project_dwell_dw9_estensione.md | |
| DW9-7 | 2026-11-17 | AWACS 10 s (A-50, fonte debole) | project_dwell_dw9_estensione.md | |
| DW9-8 | 2026-11-17 | Freya/Wassermann 60 s [S]; AN-FPS-117 10 s [S]; Chain-Home/Mammut/Type 093 senza valore | project_dwell_dw9_estensione.md | assegna un valore a 3 dei 5 EWR rimasti senza in DW-2 |
| DW9-9 | 2026-11-17 | R1: registro dedicato `Registro_Dwell_Stimati.md` + `Test_Dwell_Data.py` con test di completezza | project_dwell_dw9_estensione.md | verificato: entrambi i file esistono |
| DW9-10 | 2026-11-17 | Riallineare i 10 EWR alla regola nuova: cambiano P-37 (10→14,1), 1L13 (10→14,1), P-14 (10→17,3), AMES Type 7 (7,5→30); P-12 resta 6 s (fonte principale, discordanza dichiarata, banda 6-30); Type 80 = 15 s invariato | project_dwell_dw9_estensione.md | supera in parte DW-2 |
| S36 (origine) | 2026-11-18 | Richiesta dell'utente "S34 dentro la fotografia": provare la permanenza breve con i dwell reali (nome S36 perché S34/S35 occupati) | project_dwell_dw9_estensione.md | scenario S36: verificato `Test/Test_Session_Scenarios_S36.py:166` (`TestS36Graze`) |
| S36-1..7 | 2026-11-18 | Tutte decise; nota: R2 = voce `detections` nel riassunto SOLO per le unità S36 | project_dwell_dw9_estensione.md | le sigle R1/R2/R3 vanno sempre spiegate all'utente; dettaglio per sigla nella `Proposta_Scenari_S34_Permanenza_Breve.md` (committata) |
| Ricerca dwell (bozze D1-D4) | 2026-11-08 | Ricerche dwell passata 2: bozze `Ricerca_Dwell_Passata2_D1..D4_oc-researcher.md` in `Analysis/Document/Bozze/`; D1, D3, D4 coerenti a campione; D2 5 valori su 8 confermati, 3 NON verificati (Buk 9S18, Tor GlobalSecurity, 64N6E; GlobalSecurity risponde 403) da tenere `[S]` o chiedere le frasi all'utente | project_session_2026_11_07_summary.md:127,136-137 | esito di ricerca, non decisione di design; le scelte DW-9 sono sopra; i 3 valori D2 sono anche tra i pendenti non tracciati |

---

## 19. Pd al bordo della portata (PB)

Fonte: `F5_A.md` §1 «Pd al bordo della portata».

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| PB (origine) | 2026-11-19 | Osservazione dell'utente su S36-GRAZE: Pd = 0,5 al bordo della portata giudicata alta (attesi 0,1-0,3) → `Proposta_Pd_Bordo_Portata.md` | project_dwell_dw9_estensione.md | la convenzione Pd 0,5/0,9 non ha fonte verificata; rimando: `Stato_Progetto_DES.md` §5 |
| PB-1 | 2026-11-19 | (a) costante unica (non per sensore, non sezione radar del bersaglio) | project_dwell_dw9_estensione.md | ipotesi (b) e (c) rinviate |
| PB-2 | 2026-11-19 | Valore 0,2, STIMA senza fonte (centro dell'intervallo atteso 0,1-0,3) | project_dwell_dw9_estensione.md | pendente la fonte: rimando: `Stato_Progetto_DES.md` §3 n. 4; verificato: `Logic/Engagement_Resolver.py:581` |
| PB-3 | 2026-11-19 | (S) la metrica del pianificatore (Air_Route_Manager) segue l'interruttore | project_dwell_dw9_estensione.md | |
| PB-4 | 2026-11-19 | R1: rapporto per famiglie (`Rapporti/PB_Esecuzioni_Cambiate.md`); prima della decisione anche R3, campione di 20 esecuzioni complete prima/dopo | project_dwell_dw9_estensione.md | |
| PB-5 | 2026-11-19 | (i) prima l'utente installa la fotografia da 1219, poi PB | project_dwell_dw9_estensione.md | |
| PB-6 | 2026-11-19 | (A) interruttore fissato spento nei test `Test_Session_Simulator` e S23-HOLD; (B) premessa di S36-GRAZE riscritta | project_dwell_dw9_estensione.md | |
| PB accensione | 2026-11-20 | `PD_EDGE_RECALIBRATION` acceso di default (dopo R1 e R3), valore 0,2 [S] | project_dwell_dw9_estensione.md | rimando: `Stato_Progetto_DES.md` §2 (716 cambiate su 1219, dopo PB-6); verificato: `Logic/Engagement_Resolver.py:574` |

---

## 20. Sensori D-4b/D-4c e siti fissi

Fonte: `F5_A.md` §1 «Sensori D-4b/D-4c».

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| 17 decisioni §3.1 | 2026-11-04 | Dati sensori D-4b (nucleo di 8 EWR) e D-4c (visivo ZSU-57-2/M163): tutte come raccomandato dal planner, tranne la n. 12 | project_sensori_d4b_d4c.md | dettaglio per singola decisione già nella `Proposta_Dati_Sensori_EWR_Visivo.md` (committata); le singole scelte non sono enumerate nei file di memoria |
| n. 12 | 2026-11-04 | Reliability radar EWR = stima generica 45/4, NON omessa (unica scelta diversa dalla raccomandazione) | project_sensori_d4b_d4c.md | dubbio chiuso in verifica: nessun effetto sul confronto |
| D-4c (blocco A) | 2026-11-04 | Campo `visual` nel registro (6 km, stima) per ZSU-57-2/M163; `Mobile.D4C_VISUAL_SENSOR` default True; scenario S31-VISUAL | project_sensori_d4b_d4c.md | verificato: `Asset/Mobile.py:93` |
| G2 | 2026-11-04 | EWR esclusi dalla popolazione globale del combat score, con saturazione in [0,1] | project_sensori_d4b_d4c.md | |
| C-0..C-4 | 2026-11-05 | Siti fissi EWR: tutte come raccomandato; modello A (`Vehicle` immobile con `fixed_site`, 7 siti, FPS-20 escluso, FPS-117 reliability da fonte 2000/0,75, antenne dedotte); limite accettato: immobilità non imposta dal motore (C-4) | project_sensori_d4b_d4c.md | verificato: `Asset/Vehicle_Data.py:109`; dettagli già nella `Proposta_Dati_Sensori_EWR_Siti_Fissi.md` (committata) |

---

## 21. FP: passaggi in portata propria

Fonte: `F5_A.md` §1 «FP passaggi in portata propria» (FP-1..FP-10); accensione e pulizia da `F5_F.md` §1
(la voce FP-5 ripetuta in F è già in questa tabella e non è duplicata).

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| FP (origine) | 2026-11-06 | Regola vincolante dell'utente: ogni passaggio nel volume PROPRIO dell'osservatore è distinto (permanenza, estrazione, finestra d'ingaggio proprie), mai la somma | project_dwell_time_d5.md | il pianificatore era già giusto (tratti non contigui = attraversamenti distinti) |
| FP (soluzione B) | 2026-11-06 | Una occasione di rilevamento per passaggio, per direzione (non la A minima del solo passaggio con t_cpa); interruttore nuovo a default spento | project_dwell_time_d5.md | |
| FP-1 | 2026-11-07 | B-R: passaggi calcolati nel risolutore dai tratti (`ContactWindow`/scheduler invariati) | project_fp_decisioni_complete.md | |
| FP-2 | 2026-11-07 | O3: stream separato `pass_rng` per i passaggi successivi al primo | project_fp_decisioni_complete.md | verificato: `Logic/Session_Simulator.py:737` e `:1045` |
| FP-3 | 2026-11-07 | (a) candidato valido fino alla fine del passaggio | project_fp_decisioni_complete.md | |
| FP-4 | 2026-11-07 | (a) CPA del singolo passaggio | project_fp_decisioni_complete.md | |
| FP-5 | 2026-11-08 | (d) R-INT: il lancio è "visto" solo se l'intercettore ha rilevato il lanciatore (rilevamento ≤ t_launch) nel passaggio che contiene t_launch (dopo l'unione FP-10); nessun passaggio = non visto | project_fp_decisioni_complete.md | il piano implementava (a), da riscrivere; difetto preesistente: `_detection_time_of` tiene l'ultimo rilevamento |
| FP-6 | 2026-11-08 | (a) permanenza D-5 = passaggio che contiene il CPA della finestra (a parità il più lungo), mai la somma, senza interruttore nuovo | project_fp_decisioni_complete.md | |
| FP-7 | 2026-11-08 | (a) `Engagement_Resolver.FP_PER_PASS_DETECTION = False`, temporaneo, con criterio di rimozione dichiarato | project_fp_decisioni_complete.md | superata: interruttore eliminato dal 2026-11-13, regola sempre attiva; rimando: `Stato_Progetto_DES.md` §2; la costante non esiste più nel codice |
| FP-8 (modificata) | 2026-11-08 | Scenario S33: 4 varianti (off/on/cas_off/cas_on) × 5 semi = 20 NEW (tolte le varianti dwell); dwell ZSU in S33 = 2 s [S] (umano+ottica) | project_fp_decisioni_complete.md | |
| FP-9 | 2026-11-08 | (a) pianificatore non toccato, limite dichiarato; metrica cumulativa quando ci sarà un consumatore | project_fp_decisioni_complete.md | nota dell'utente sui 3 criteri di `Air_Route_Manager` |
| FP-10 | 2026-11-08 | (c) passaggi separati da un'uscita ≤ dwell si uniscono (permanenza dal primo inizio all'ultimo fine, CPA del passaggio unito); solo con D-5 accesa e sensori con dwell, senza dwell nessuna unione | project_fp_decisioni_complete.md | motivazione utente: tracciamento predittivo |
| FP accensione | 2026-11-12 | «FP ok, accendiamo l'interruttore»: `FP_PER_PASS_DETECTION = True` di default, dopo la spiegazione delle 44 esecuzioni cambiate | project_session_2026_11_07_summary.md:60,73-77 | **superata dalla pulizia del 2026-11-13**: regola sempre attiva senza interruttore; rimando: `Stato_Progetto_DES.md:63`, `Proposta_FP_Pulizia_Interruttore.md`; [V] la costante non esiste più nel codice (grep vuoto) |
| U-1 | 2026-11-12 | Pulizia FP: tolte le varianti `off`/`cas_off` di S33 | project_session_2026_11_07_summary.md:44 | rimando: `Proposta_FP_Pulizia_Interruttore.md:233-234`; [V] varianti attuali solo `on`, `cas_on` (`Test/Test_Session_Scenarios_S33.py:48-51`) |
| U-2 | 2026-11-12 | Pulizia FP: `ValueError` se una direzione con ≥2 passaggi arriva senza `pass_rng` | project_session_2026_11_07_summary.md:44 | rimando: `Proposta_FP_Pulizia_Interruttore.md:235-236`; [V] `pass_rng` passato sempre (`Logic/Session_Simulator.py:737,2799`) |
| U-3 | 2026-11-12 | La fotografia nuova si installa **solo dall'utente**, copiando `.ai-run/confronto_capture.json` dopo il controllo delle 10 MISSING | project_session_2026_11_07_summary.md:44,51 | regola confermata oggi: `Istruzioni_Orchestratore_LLM.md:225-226`, `AGENTS.md:35` |

---

## 22. BI: bersagli intercettabili dalle difese aeree

Fonti: `F5_A.md` §1 «BI bersagli intercettabili» (D1..D6, voci grigie, Kormoran, P-1..P-7, accensione/Q-BA/Q-BP) e
`F5_F.md` §1 «BI (BI-1..BI-12)» e «BI blocco 3 esecutore». La voce FP-5 di F non è duplicata (è in §21).

| Codice | Data | Decisione (una riga) | Fonte | Note |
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
| rinvio L1 | 2026-11-08 | L1 non si cambia ora (resta la decisione del 2026-09-28); revisione rinviata a una Proposta separata dopo FP | project_bi_blocco3_punti_aperti.md | poi avvenuta: v. §14 |
| P-2 | 2026-11-08 | (a) sensore `sea` dichiarato nello scenario: 20 km VALORE DI TEST [S] (l'A-10C non ha sensore marittimo a registro) | project_bi_blocco3_punti_aperti.md | |
| P-3 | 2026-11-08 | (a) asserzione 2 sostituita: meno AGM-65D lanciati a regola accesa che spenta, per seme (sonda: 14 → 8) | project_bi_blocco3_punti_aperti.md | |
| P-4 | 2026-11-08 | (b) 15 test (12 asserzioni + 3 premesse non vacue) | project_bi_blocco3_punti_aperti.md | |
| P-5 | 2026-11-08 | (a) `land_cruise` = configurazione della sonda S-b fissata nella Proposta | project_bi_blocco3_punti_aperti.md | |
| P-6 | 2026-11-08 | Raccomandazioni: asserzioni 3 e 4 per seme, 9 sul totale dei semi; asserzione 11 = (b) `interception_events == ()` nelle sole varianti con domini vuoti | project_bi_blocco3_punti_aperti.md | |
| P-7 | 2026-11-08 | Confermato: SEEDS S35-ADTGT, chiavi S35-ADTGT/&lt;i&gt;/&lt;variante&gt; | project_bi_blocco3_punti_aperti.md | |
| BI accensione | 2026-12-01 | Accendere (dopo la sonda), in due passi come L1: prima l'accensione, poi la pulizia | project_bi_blocco3_punti_aperti.md | rimando: `Stato_Progetto_DES.md` §3 n. 1 |
| Q-BA-1 | 2026-12-01 | A: test L1/S19 col Maverick spostati in `TestS19AdTargetRule` a BI spenta esplicita | project_bi_blocco3_punti_aperti.md | |
| Q-BA-2 | 2026-12-01 | Esecutore: des-developer Sonnet high | project_bi_blocco3_punti_aperti.md | |
| Q-BP-1 | 2026-12-03 | A: interruttore `BI_AD_TARGET_RULE` eliminato | project_bi_blocco3_punti_aperti.md | rimando: `Stato_Progetto_DES.md` §2 e §3 n. 1; la costante non esiste più nel codice |
| Q-BP-2 | 2026-12-03 | (a) varianti `_off` di S35 tolte, nomi `_on` invariati | project_bi_blocco3_punti_aperti.md | |
| Q-BP-3 | 2026-12-03 | (a) `TestS35L1UnseenLauncher` fuori fotografia con `BLIND_FACTOR = 0,0` | project_bi_blocco3_punti_aperti.md | verificato: `Test/Test_Session_Scenarios_S35.py:290` e `:97` |
| Q-BP-4 | 2026-12-03 | Esecutore: des-developer | project_bi_blocco3_punti_aperti.md | riuseguito con Opus 5.5 high su richiesta dell'utente (Sonnet fermato dai safeguards, nessuna modifica) |
| BI-1 | 2026-11-07 | Criterio di ammissibilità C+F: categoria della munizione + flag `ad_detectable` per le difese navali | project_session_2026_11_07_summary.md:164 | rimando: `Proposta_Bersagli_Intercettabili_Difesa_Aerea.md:575-593` |
| BI-2 | 2026-11-07 | (a) la categoria vince: i cruise tattici da cacciabombardiere (Kh-59/59M, KD-63/63B) sono bersagli anche delle difese terrestri | project_session_2026_11_07_summary.md:164 | rimando: `Proposta_Bersagli_Intercettabili_Difesa_Aerea.md:595-617` |
| BI-3 | 2026-11-07 | (a) missili antiradiazione (ARM) esclusi per le difese terrestri; per le navali vale `ad_detectable` | project_session_2026_11_07_summary.md:164 | rimando: `Proposta_Bersagli_Intercettabili_Difesa_Aerea.md:619-636` |
| BI-4 | 2026-11-07 | (a) bombe mai bersaglio (anche guidate e plananti): restringe la regola del 2026-09-28 | project_session_2026_11_07_summary.md:164 | rimando: `Proposta_Bersagli_Intercettabili_Difesa_Aerea.md:639-657` |
| BI-5 | 2026-11-07 | (a) «terrestre»/«navale» per classe dell'intercettore (`Ship` = navale, ogni altro = terrestre) | project_session_2026_11_07_summary.md:164 | rimando: `Proposta_Bersagli_Intercettabili_Difesa_Aerea.md:659-676` |
| BI-6 | 2026-11-07 | (a) «uso» per i missili tattici contro navi, con la famiglia Maverick (AGM-65D/K, RB-75T) fissa «piccola»: `ad_detectable` False contro ogni difesa | project_session_2026_11_07_summary.md:164 | rimando: `Proposta_Bersagli_Intercettabili_Difesa_Aerea.md:678-709`; il «metro del Maverick» per gli altri missili è nel blocco 0 (D1) |
| BI-7 | 2026-11-07 | (a) flag `ad_detectable` per missile con due ancore (Maverick False, Harpoon True); default se manca il dato: `anti_ship`/`cruise` True, `arm`/`tactical` False [S] | project_session_2026_11_07_summary.md:164 | rimando: `Proposta_Bersagli_Intercettabili_Difesa_Aerea.md:711-743` |
| BI-8 | 2026-11-07 | (a) comportamento precedente per le armi non a registro (`test:*`, `weapon=None`) | project_session_2026_11_07_summary.md:164 | rimando: `Proposta_Bersagli_Intercettabili_Difesa_Aerea.md:745-767` |
| BI-9 | 2026-11-07 | (a) W1 + `Engagement_Resolver.BI_AD_TARGET_RULE = False`: la fire control dichiara in `ShotSpec` i domini AD (`intercept_domains`), il risolutore filtra per dominio dell'intercettore | project_session_2026_11_07_summary.md:164 | confermata dopo la spiegazione di W1; rimando: `Proposta_Bersagli_Intercettabili_Difesa_Aerea.md:477-508,768-788`; [V] `intercept_domains` `Logic/Engagement_Resolver.py:730`; superata dalla pulizia 2026-12-03 (Q-BP-1) |
| BI-10 | 2026-11-07 | (a) scenario S35-ADTGT (nome scelto per non usare S34), 4 geometrie × spento/acceso × 4 semi = 32 esecuzioni nuove; aggiunta la quarta geometria `naval_maverick` | project_session_2026_11_07_summary.md:164 | rimando: `Proposta_Bersagli_Intercettabili_Difesa_Aerea.md:790-815`; nelle varianti navali la nave è la `FF 1135M Rezky` (P-1, 2026-11-08); [V] varianti `_on` in `Test/Test_Session_Scenarios_S35.py:59-64`; le varianti `_off` sono state tolte con la pulizia del 2026-12-03 (Q-BP-2) |
| BI-11 | 2026-11-07 | (a) prima eseguire la Proposta BI, poi riproporre FP-5 in dettaglio con esempi | project_session_2026_11_07_summary.md:163-165 | **superata**: FP-5 decisa il 2026-11-08 (opzione (d), §21), prima della fine della BI (`Proposta_Bersagli_Intercettabili_Difesa_Aerea.md:817-831`) |
| BI-12 | 2026-11-07 | (a) il criterio di dimensione vale solo per le difese navali; per le terrestri contano solo le categorie (`cruise`, `ballistic`): Kh-29 e Kh-58 non sono bersagli dei terrestri | project_session_2026_11_07_summary.md:164 | rimando: `Proposta_Bersagli_Intercettabili_Difesa_Aerea.md:835-860`; limite dichiarato da riportare nel cap. 9 del manuale; [V] `AD_SIZE_GATED_NAVAL = frozenset({'anti_ship', 'arm', 'tactical'})` `Logic/Fire_Control.py:301,819` |
| BI blocco 3 esecutore | 2026-11-08 | Esecutore del blocco 3: `oc-developer` (scelta dell'utente), non `des-developer` | project_session_2026_11_07_summary.md:138 | dettaglio P-1..P-7 sopra; esito e merge in `Piano_Implementazione_Missione.md` (riga BI) |

---

## 23. VA: quota nel volume d'ingaggio

Fonti: `F5_A.md` §1 «VA quota nel volume d'ingaggio»; `F5_F.md` §1 «VA (VA-1..VA-8r)»; Q-VP-1..6 da
`Proposta_VA_Pulizia.md:230-235` (decisione 2026-12-08, eseguita il 2026-12-09, merge `82e1d6a2`, fotografia
`699bce46`).

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| Q-VA-1 | 2026-12-03 | A: accendere subito la regola VA | project_va_accensione.md | rimando: `Stato_Progetto_DES.md` §3 n. 2 (accesa, 0 cambiate su 1203) |
| Q-VA-2 | 2026-12-03 | (a) nessun intervento sulle armi di test; correggere `Stato_Progetto_DES.md` §3 n. 2 (dare portata e fascia NON era un prerequisito) | project_va_accensione.md | correzione fatta; opzione (c) eventualmente nella Proposta dei buchi S34 |
| Q-VA-3 | 2026-12-03 | (a) solo `test_switch_is_on_by_default` come protezione del default | project_va_accensione.md | superata dalla pulizia VA (2026-12-09, interruttore eliminato); rimando: `Stato_Progetto_DES.md` §3 n. 7 |
| buchi S34 | 2026-12-03 | I buchi di copertura di S34 (limite inferiore, fasce navali, tetto `max_target_z`) vanno in una Proposta SEPARATA (estensione di S34, NEW + fotografia dell'utente), non nella pulizia dell'interruttore | project_va_accensione.md | |
| Q-S34C-1 | 2026-12-04 | A: tre unità nuove S34-FLOOR / S34-NAVAL / S34-CEIL | project_va_accensione.md | verificato: `Test/Test_Session_Scenarios_S34.py:316` sgg.; rimando: `Istruzioni` §14 |
| Q-S34C-2 | 2026-12-04 | Completa: 9 varianti × 4 semi = 36 NEW | project_va_accensione.md | |
| Q-S34C-3 | 2026-12-04 | Default: nessun patch alle armi | project_va_accensione.md | |
| Q-S34C-4 | 2026-12-04 | No qui: portate/fasce fittizie dichiarate alle armi di test = lavoro futuro in Proposta separata; NON migrare gli scenari vecchi ai registri (perderebbero l'isolamento motore/dati) | project_va_accensione.md | rimando: `Istruzioni` §14 punto 5 |
| Q-S34C-5 | 2026-12-04 | SP-1..SP-7 confermate; chiarimento dell'utente: i dati inventati per le armi FITTIZIE di test non violano la regola delle stime (vale per le armi reali), basta dichiararli valori fittizi | project_va_accensione.md | |
| Q-S34C-6 | 2026-12-04 | Esecutore: des-developer Opus high, branch `ai/des-s34-copertura` | project_va_accensione.md | esecuzione interrotta dai safeguards; completamento poi con oc-developer (rimando: `Istruzioni` §14) |
| VA-1 | 2026-11-07 | Volume d'ingaggio = sfera ∩ fascia di quota (portata 3D, quota relativa minima/massima) | project_session_2026_11_07_summary.md:165 | rimando: `Proposta_Allineamento_Volumi_DES_Pianificatore.md:364-366,602-606` |
| VA-2 | 2026-11-07 | (d) filtro di quota della fire control ricalcolato alla quota dell'istante di tiro, quota passata dal risolutore (keyword `altitudes`) | project_session_2026_11_07_summary.md:165 | non la (a) raccomandata; rimando: `Proposta_Allineamento_Volumi_DES_Pianificatore.md:446-467,608-612`; [V] `ALTITUDES_KEYWORD = 'altitudes'` `Logic/Engagement_Resolver.py:1873`, chiamata `:3231-3268` |
| VA-2.1 | 2026-11-07 | (i) rinvio della decisione se fuori fascia ma un'arma entrerà in fascia più tardi nella finestra | project_session_2026_11_07_summary.md:165 | rimando: `Proposta_Allineamento_Volumi_DES_Pianificatore.md:469-493,614-622` |
| VA-3 | 2026-11-07 | (b) tetto assoluto `max_target_z` in `ShotSpec` e applicato nel tempo anche per le armi d'aereo | project_session_2026_11_07_summary.md:165 | non la (a) raccomandata; rimando: `Proposta_Allineamento_Volumi_DES_Pianificatore.md:510-537,624-626`; [V] `max_target_z` `Logic/Engagement_Resolver.py:733` |
| VA-4 | 2026-11-07 | (a) cilindro del pianificatore invariato (involucro conservativo del volume del DES) | project_session_2026_11_07_summary.md:165 | rimando: `Proposta_Allineamento_Volumi_DES_Pianificatore.md:368-386,628-631` |
| VA-5 | 2026-11-07 | Separare rilevamento e ingaggio: qui solo l'ingaggio; rilevamento non sferico in Proposta successiva | project_session_2026_11_07_summary.md:165 | rimando: `Proposta_Allineamento_Volumi_DES_Pianificatore.md:496-508,633-638` |
| VA-6 | 2026-11-07 | (a) `_own_intervals` unico punto del volume proprio di rilevamento, dentro il blocco 1 di FP | project_session_2026_11_07_summary.md:165 | rimando: `Proposta_Allineamento_Volumi_DES_Pianificatore.md:387-425,640-644`; [V] `Logic/Engagement_Resolver.py:2510` |
| VA-7 | 2026-11-07 | Interruttore `Engagement_Resolver.VA_ENGAGEMENT_ALTITUDE_BAND = False` letto dal risolutore; nessun tipo «volume» generale | project_session_2026_11_07_summary.md:165 | rimando: `Proposta_Allineamento_Volumi_DES_Pianificatore.md:539-555,646-649`; superato dalla pulizia 2026-12-09 (Q-VP-1) |
| VA-8 | 2026-11-07 | Scenario S34-BAND a 6 varianti × 4 semi, «da rivedere se VA-2 (d) cambia le attese» | project_session_2026_11_07_summary.md:165 | **sostituita da VA-8r** (`Proposta_Allineamento_Volumi_DES_Pianificatore.md:651-653`) |
| VA-8r | 2026-11-07 | Scenario rivisto: S34-BAND a 8 varianti × 4 semi = 32 esecuzioni nuove, incl. `late_descend_off`/`late_descend_on` | project_session_2026_11_07_summary.md:165 | rimando: `Proposta_Allineamento_Volumi_DES_Pianificatore.md:654-660`; [V] varianti `late_descend_*` in `Test/Test_Session_Scenarios_S34.py:25,88,96` |
| Q-VP-1 | 2026-12-08 | **A**: eliminare l'interruttore `VA_ENGAGEMENT_ALTITUDE_BAND` (regola sempre attiva) | Proposta_VA_Pulizia.md:230-235 | eseguita il 2026-12-09: merge `82e1d6a2`, fotografia `699bce46`; rimando: `Stato_Progetto_DES.md` §2 e §3 n. 7 |
| Q-VP-2 | 2026-12-08 | **(a)**: togliere le 16 varianti `_off` di S34-BAND (16 `MISSING`) | Proposta_VA_Pulizia.md:230-235 | eseguita il 2026-12-09 (merge `82e1d6a2`, fotografia `699bce46`) |
| Q-VP-3 | 2026-12-08 | **(a)**: sostituire i test di confronto `level` con `test_level_on_osa_fires_in_band` (suite 4987) | Proposta_VA_Pulizia.md:230-235 | eseguita il 2026-12-09 (merge `82e1d6a2`, fotografia `699bce46`) |
| Q-VP-4 | 2026-12-08 | **(a)**: tenere le sonde come documenti storici con note nei LEGGIMI applicate dall'orchestratore | Proposta_VA_Pulizia.md:230-235 | eseguita il 2026-12-09 (merge `82e1d6a2`, fotografia `699bce46`) |
| Q-VP-5 | 2026-12-08 | **(ii)**: cattura nuova con `--capture` dopo il merge, lanciata e installata dall'utente (non la copia di `.ai-run/confronto_capture.json`) | Proposta_VA_Pulizia.md:230-235 | eseguita/installata il 2026-12-09 (merge `82e1d6a2`, fotografia `699bce46`) |
| Q-VP-6 | 2026-12-08 | Manuale DES in blocco separato dopo la fotografia nuova (chi lo aggiorna si decide con l'utente) | Proposta_VA_Pulizia.md:230-235 | eseguita la pulizia il 2026-12-09 (merge `82e1d6a2`, fotografia `699bce46`) |

---

## 24. Difetto 26 (D26-1..6)

Fonte: `F5_F.md` §1 «Difetto 26 (D26-1..6)».

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| D26-1 | 2026-10-29 | Correzione in `readiness_after_session` (opzione A), non in `with_readiness` (romperebbe `apply_campaign_processes`) | project_session_2026_10_29_difetto26_summary.md:12; project_session_2026_10_29_summary.md:14-16 | [V] `Logic/Readiness.py:172,295`, `Command/Campaign_Types.py:341`; dettaglio `Proposta_Difetto26_Readiness_Ledger.md:206` |
| D26-2 | 2026-10-29 | Nessun interruttore per la correzione | project_session_2026_10_29_difetto26_summary.md:12 | motivazione: allineamento a un contratto già deciso; eccezione motivata alla regola dei default (Proposta §3 punto 2) |
| D26-3 | 2026-10-29 | 3b: il record concluso di un asset assente resta nel registro e si applica al suo ritorno (senza interruttore) | project_session_2026_10_29_difetto26_summary.md:12 | `project_session_2026_10_29_summary.md:17` descriveva 3b come «conservare»; [V] test `Test/Test_Session_Scenarios_S30.py:531` |
| D26-4 | 2026-10-29 | Registrare S30-ABSENT nella fotografia | project_session_2026_10_29_difetto26_summary.md:12; project_session_2026_10_29_summary.md:18 | [V] `Test/Scenario_Baseline.py:435-436`; `Test/Test_Session_Scenarios_S30.py:445`; oggi la fotografia la installa solo l'utente (`Istruzioni_Orchestratore_LLM.md:225-226`), non la sessione principale come nel 2026-10-29 |
| D26-5 | 2026-10-29 | Pulizia docstring P1-P10 nello stesso branch con commit separato; P11-P15 restano ai proprietari | project_session_2026_10_29_difetto26_summary.md:12; project_session_2026_10_29_summary.md:19 | `10_29d:18`: `des-developer` non committa, per il commit separato si è lavorato in due fasi con la sessione principale che committava fra l'una e l'altra |
| D26-6 | 2026-10-29 | Esecutore: `des-developer` (Sonnet high), **non** `oc-developer` come raccomandato nel piano | project_session_2026_10_29_difetto26_summary.md:12; project_session_2026_10_29_summary.md:20 | scelta dell'utente; branch `ai/cc-difetto26`; `des-developer` non committa (v. D26-5) |

---

## 25. LLM locale: rinvio

Fonte: `F5_G.md` §1 «LLM locale nel motore (rinviato)». Il dato di riproducibilità è 17,6% di risposte
byte-identiche (Qwen2.5-7B, temperatura 0, fra seed).

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| LLM-1 | 2026-09-23 | Ruolo dell'LLM locale nel motore **rimandato** (non rifiutato, non accettato): «per il momento non consideriamo LLM nel motore»; nessuna delle 4 opzioni (R1 regola generale, R2 esclusioni, R3 debrief narrativo, R4 uso offline in progettazione) è formalizzata, R3 non entra nel backlog; la pagina wiki resta `proposed`, non `superseded` | project_session_2026_09_23_summary.md:51-58 | impatto nullo su Fase 4: `Engagement_Resolver.py` nasce comunque in forma chiusa (`09_23:57-58`) |
| LLM-analisi | 2026-09-22 | Esito dell'analisi (proposta, poi rimandata): **per evento** e **per decisione dottrinale a runtime** respinti per budget di calcolo e riproducibilità; **debrief narrativo a valle** e **uso offline a tempo di progettazione** ammessi | project_session_2026_09_22_summary.md:41-48 | dato citato: Qwen2.5-7B ha il 17,6% di risposte byte-identiche a temperatura 0 fra seed |

---

## 26. Gerarchia militare (F0-D1..D9)

Fonte: `F5_G.md` §1 «Gerarchia militare (9 decisioni aperte)». **Nota**: questa «Fase 0» è l'analisi della
gerarchia militare (`Analisi_Gerarchia_Unita_Militari.md`, 2026-09-25), NON la F0 del piano Missione (§3). Tutte
restano **APERTE** al 2026-12-14 (pendenti: `Stato_Progetto_DES.md:88` §3 n. 8; `Istruzioni_Orchestratore_LLM.md:593`).

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| F0-D1 | 2026-09-25 | **APERTA**: scala massima dello scenario per lato (proposta: settore di Corpo come tetto con asset 1:1) | Analisi_Gerarchia_Unita_Militari.md:391; project_session_2026_09_25_summary.md:81-83; project_session_2026_09_26_summary.md:108-109 | pendente |
| F0-D2 | 2026-09-25 | **APERTA**: numero di livelli intermedi `Formation` (proposta: 1 obbligatorio, il 2° attivabile per scenario) | Analisi_Gerarchia_Unita_Militari.md:392 | pendente |
| F0-D3 | 2026-09-25 | **APERTA**: significato di `Region` (proposta: settore di Corpo/Armata, `echelon` del `C2_Region_Manager` per lato) | Analisi_Gerarchia_Unita_Militari.md:393 | pendente |
| F0-D4 | 2026-09-25 | **APERTA**: Battaglione come missione effimera o nodo persistente (proposta: missione effimera) | Analisi_Gerarchia_Unita_Militari.md:394 | pendente |
| F0-D5 | 2026-09-25 | **APERTA**: `Formation` a cavallo di più `Region` (proposta: vietato nella v1) | Analisi_Gerarchia_Unita_Militari.md:395 | pendente |
| F0-D6 | 2026-09-25 | **APERTA**: latenza delle proposte e ciclo di negoziazione (proposta: misto) | Analisi_Gerarchia_Unita_Militari.md:396 | pendente |
| F0-D7 | 2026-09-25 | **APERTA**: riarmo globale per asset o tramite scorta della `Formation` (proposta: globale nella v1) | Analisi_Gerarchia_Unita_Militari.md:397 | pendente |
| F0-D8 | 2026-09-25 | **APERTA**: etichette di livello in `MILITARY_CATEGORY['Ground_Base']` (proposta: mantenerle come taglia dell'unità atomica, deprecare `Brigade`/`Division`/`Regiment`) | Analisi_Gerarchia_Unita_Militari.md:398 | pendente |
| F0-D9 | 2026-09-25 | **APERTA**: profilo di autorità NATO/PdV simmetrico o asimmetrico (proposta: asimmetrico, stime dichiarate) | Analisi_Gerarchia_Unita_Militari.md:399 | pendente |

---

## 27. F7: politiche d'armi e fuoco su posizione

Fonte: `F5_E.md` §1 «F7 politiche d'armi e fuoco su posizione». La decisione 8 F7 (A-10C
`self_escort_capability`) è in §17 con la correzione dei loadout.

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| F7a decisioni 1-14, 16 | 2026-10-18 | Accettate tutte le raccomandazioni: tabella `MISSION_WEAPON_POLICY` così com'è, ROE di default `weapon_free` (B1), due strati (politica d'armi + `TargetRules`); decisione 15 (F7b) rimandata; F7a non tocca i registri | project_session_2026_10_18_summary.md:18-21 | rimando: `Proposta_F7_Bersagli_Filtro_Armi.md:296-350` §4 (committata `4f6fa196`) e `Piano_Implementazione_Missione.md:445-485` (dev. 23); [V] `MISSION_WEAPON_POLICY` `Context/Context.py:662`, `F7_WEAPON_POLICY`/`F7_TARGET_RULES` `Logic/Session_Simulator.py:909-910` |
| F7a `return_fire` | 2026-10-18 | `return_fire` ri-valutato al lancio nemico nello stesso episodio; l'ingresso in zona resta un limite dichiarato | project_session_2026_10_18_summary.md:26 | rimando: `Piano_Implementazione_Missione.md:451-456` (dev. 23) e `F4_Differenze_Scenari.md` «F7a» |
| F7a `priority_designated` | 2026-10-18 | Aerei: all'andata NESSUN tiro sulle opportunità (il sorvolo di una colonna non distoglie dalla missione); dopo l'attacco opportunità ammesse, precedenza al designato solo se rilevato e a portata | project_session_2026_10_18_summary.md:27-28 | rimando: `Piano_Implementazione_Missione.md:456-464` (dev. 23); [V] `ROE_PRIORITY_DESIGNATED` `Logic/Engagement_Resolver.py:671` |
| F7a fine attacco (waypoint ATTACK effettivo) | 2026-10-18 | Fine dell'attacco valutata sul raggiungimento/superamento EFFETTIVO del waypoint ATTACK lungo la rotta reale (ritardi, attese, replan), non sull'ETA pianificata; vale anche per gli aggiornamenti futuri | project_session_2026_10_18_summary.md:28-30 | rimando: `Piano_Implementazione_Missione.md:460-463` (dev. 23); [V] `attack_point` `Logic/Mission_Adapter.py:1948`, `TargetRules.attack_point` `Logic/Engagement_Resolver.py:1010` |
| F7b decisione 15 (a-g) | 2026-10-20 | Tutte come raccomandate: solo terra e mare; raggio letale 0,25 m/mm con ripiego 25 m (STIMA); dispersione minima 50 m (STIMA); niente fuoco amico; nessuna intercettazione (armi `missile` escluse); un solo evento all'impatto; nessun effetto dottrinale sul lato colpito | project_session_2026_10_20_summary.md:16-21 | rimando: `Proposta_F7_Bersagli_Filtro_Armi.md:302-305` §4 (commit `40c2813a`) e `Piano_Implementazione_Missione.md:487-508` (dev. 24); [V] `Logic/Area_Fire.py:91,95,98`, `FIRE_AT_POINT_ACTION` `Command/Mission_Types.py:315`, `F7_AREA_FIRE` `Logic/Session_Simulator.py:917`, `AREA_FIRE_EVENT = 1` `:798` |
| F7b scelte minori accettate | 2026-10-20 | Estrazioni per colpo (2 per il punto d'impatto, poi 1 per ogni nemico a segno in ordine di id); aereo in volo mai colpito, aereo a terra bersaglio di superficie; istante d'impatto ordinato con l'arma preferita senza scorta; nemico = altro schieramento (`block_owner`) | project_session_2026_10_20_summary.md:22-24 | rimando: `Piano_Implementazione_Missione.md:488-508` (dev. 24) e `F4_Differenze_Scenari.md` «F7b» |

---

## 28. Core indifferente al simulatore

Fonte: `F5_J.md` §1 voci J-5/J-6; voce «Originali DCS tracciati» dal chiarimento di `F5_Note_Unione.md` §1 n. 4
(vince lo stato, commit `3cbb4226`).

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| J-5 | 2026-09-18 | Il core Python modella tutti gli aspetti del dominio ed è **indifferente al simulatore** (DCS è uno fra i possibili, dietro moduli di interfaccia); deve poter gestire una campagna con sole sessioni sintetiche; ordine di lavoro: contratto porte → risolutore sintetico → campagna senza simulatore → adapter DCS | feedback_core_simulator_agnostic.md:8-37 | già in `AGENTS.md` §Regole tecniche vincolanti:47-48 e `Istruzioni` §1:44-46, §7:254; documento `Analysis/Document/documentazione_dcs/ARCHITETTURA_CORE_AGNOSTICO.md`; manuale `02_Scopo_e_Motivazioni.md` §1.4:287-309; [V] il contratto esiste (`Command/Session_Types.py:4-18, :223, :400`); nessun simbolo `SyntheticResolver` trovato in `Code/` (grep) e nessun adapter DCS nell'albero Python (manuale 02:305-309; `Istruzioni` §1:42-43); **residuo `unitId` [V]**: `Asset/Asset.py:410,580` e `Asset/Mobile.py:404,1921-1922` (lettura di dict legacy/DCS nei metodi di caricamento); da decidere se eccezione voluta o residuo da spostare nell'adapter |
| J-6 | 2026-10-05 | La documentazione DCS (Mission Editor, `.miz`, foto) è solo uno **spunto** per individuare i dati necessari; mai modellare un'entità di dominio sulla forma di un pannello o tabella DCS: quando DCS e dominio divergono vince il dominio; i moduli di conversione/interfaccia vengono dopo il DES | feedback_core_simulator_agnostic.md:53-60 | già nei documenti committati: `Proposta_Struttura_Missione_Decisioni.md:27-28` e `Analisi_Informazioni_Missione.md:9`; manuale `03_Strato0_Contratto_Porte.md` §2.6:436 («uno spunto per gli elenchi») |
| Originali DCS tracciati | 2026-10-05 (memoria) / stato dal 2026-10-18 | La memoria dell'utente diceva gli originali nella cartella `Analysis/Document/documentazione missioni dcs/` (PDF, foto, `.miz`) NON tracciati per scelta dell'utente, con sintesi in `Analisi_Informazioni_Missione.md`; **vince lo stato**: il commit `3cbb4226` (2026-10-18) ha aggiunto quei file a git | project_session_2026_10_05_summary.md:16-19; project_session_2026_10_11_summary.md:16,143-144; F5_Note_Unione.md §1 n. 4 | **contraddetta dallo stato reale**: oggi quei file SONO tracciati [V `git show --stat`]; la decisione è cambiata senza annotazione in memoria; nota coerente: già il 2026-09-18 (09_18) l'utente aveva scelto di versionare i deliverable e i `.miz` di `documentazione_dcs/` |

---

## 29. Ambiente e lavoro di progetto

Fonti: `F5_D.md` §1 (decisioni di ambiente/processo), `F5_C.md` §1 «Ambiente e macchine» e «Documentazione»,
`F5_B.md` §1 «Documentazione», `F5_A.md` §1 «Guida concettuale e S36» (voci guida), `F5_F.md` §1 «Altre»
(esecutori, criterio blocchi, oc-researcher), decisione «confronti relativi» da `Stato_Progetto_DES.md:20` (non
coperta dai blocchi A-K).

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| confronti relativi | 2026-11-19 | Il motore serve per **confronti relativi tra scelte, con repliche**, non per previsioni assolute; nessuna taratura su dati reali | Stato_Progetto_DES.md:20 | decisione dell'utente (citata in `Stato_Progetto_DES.md` §1); non coperta dai blocchi A-K di F5 |
| D-OSS-2026-08-17 | 2026-08-17 | Obsidian installato nativamente su ProArt P16 (Ubuntu/WSL2); `Analysis/` resta tracciato in git al suo percorso, nessun symlink e nessun untracking | project_analysis_symlink_decision.md:3,11,17 | scelta "Option C"; scartate Option A (untrack + symlink, rischiava di cancellare `Analysis/` sulle altre macchine) e Option B (`\\wsl.localhost\`); installazione sulle altre macchine "non fatta" al 2026-08-17 (`:19`) |
| D-WIKI-2026-08-20 | 2026-08-20 | `WIKI_LLM_SIMULATION` è unito in `Analysis/WIKI_LLM_SIMULATION/` dentro Warfare-Model, senza storia git del vecchio repo, con riorganizzazione incrementale successiva | project_wiki_llm_simulation_merge.md:11,14,17,19 | commit `9f62e0bb`; repo GitHub `MakusIV/WIKI_LLM_SIMULATION` cancellato dall'utente; conseguenza visibile in `Istruzioni_Orchestratore_LLM.md:94` |
| D-WIKI-RETE-2026-11-08 | 2026-11-08 | La ricerca generale sulla rete multistrato (logistica/militare) va nel wiki `WIKI_LLM_SIMULATION`, NON in una Proposta; non iniziare prima del via dell'utente | project_wiki_rete_multistrato_nota.md:3,8-10 | già riflessa in `Stato_Progetto_DES.md:115` (§5 punto 5) e in `Istruzioni_Orchestratore_LLM.md:595-596` |
| D-TEST-2026-08-20 | 2026-08-20 | I 22 test di `GPT_TestModule` in `Test_Air_Route_Manager.py` non sono duplicati da eliminare: coprono casi limite voluti dell'algoritmo e non vanno toccati né giudicati duplicati | project_test_air_route_manager_mismatches.md:11,17,53 | correzione dell'utente in una memoria altrimenti chiusa (fix `9460733c`); ambito limitato a quel file di test |
| Macchine attive | 2026-10-20 | Nel protocollo restano ProArt P16 e VM osboxes; il Notebook non è citato; Game_PC (RTX 3090) solo per Ollama/`oc-helper` e conversioni pdf2md, non macchina di sviluppo | project_dev_environment.md:33-36 | rimando: `Istruzioni` §5; le tre macchine originali (`:12`) sono superate da questo aggiornamento |
| Hook di sincronizzazione | 2026-08-25 | `SessionStart` in `.claude/settings.json` esegue `.claude/hooks/check_git_sync.sh`: `git fetch` e segnala se il branch è indietro, mai pull automatico | project_dev_environment.md:25-26 | [V] i due file esistono; comando con percorso assoluto `/home/marco/Sviluppo/Warfare-Model/.claude/hooks/check_git_sync.sh` in `.claude/settings.json:14`; rimando: `Istruzioni` §5 |
| Hook git | 2026-10-20 | Su ogni macchina, dopo `git pull`: `git config core.hooksPath .githooks` (attenzione allo spazio; verifica `git config --get core.hooksPath`); attivi solo con `MULTILLM_AGENT` | project_dev_environment.md:35-36 | rimando: `Istruzioni` §5 e §8; non è codice |
| Python per macchina | 2026-06-28 | ProArt: direnv 2.37.1 + Python 3.12.13, `.direnv/python-3.12/`; `venv/` del repo su ProArt rotto; VM/Notebook: `venv/` classico | project_dev_environment.md:28-31 | rimando: `Istruzioni` §5 (sulla VM osboxes oggi `python3` di sistema, niente venv); la scheda Notebook è superata; dettaglio direnv/venv rotto già in §5 |
| Manualetto | 2026-09-23 | Al termine dello sviluppo del motore, un manualetto Markdown che spieghi architettura generale e di dettaglio e includa tutti i diagrammi utili (UML e non solo testo): quattro strati, flusso dati, sequenze della coda eventi, classi di dominio, perché delle scelte (DES vs tick, salva di Hughes, RNG seedato) | project_virtual_session_engine_design.md:764-777 | realizzato nel `Manuale_Motore_DES/` (capitoli 02-11c), che segue la struttura a strati; la fonte non fissa posizione né struttura finale |
| Manualetto (modello) | 2026-09-23 | Per quel lavoro: Sonnet con effort alto, non un agente Opus | project_virtual_session_engine_design.md:779-782 | **superata**: dal 2026-12-05 in Warfare-Model non si usano modelli Claude (`Istruzioni` §9.1); il deliverable resta valido, il vincolo di modello no |
| Atlante (impianto) | 2026-10-29 | Integrare nel manuale DES diagrammi a livelli progressivi (classi, strutture dati, metodi, chiamate, interazione fra moduli), perimetro = tutto il core DES, non solo il pilota | project_atlante_diagrammi_manuale_des.md:11-12 | [V] il capitolo esiste: `Manuale_Motore_DES/11_Atlante_Diagrammi.md` |
| Atlante (Mermaid) | 2026-10-29 | Solo Mermaid, niente Java/PlantUML/Node sulle macchine del progetto: nessun renderer, la sintassi la verifica l'utente in Obsidian | project_atlante_diagrammi_manuale_des.md:12 | vincolo operativo esplicito; vale anche per i diagrammi futuri |
| Atlante (forma) | 2026-10-29 | `classDiagram` selettivi più una tabella completa con `:riga`; atlante come capitolo nuovo; nessuna colonna "Livello" nell'Elenco (riscriverebbe 56 righe) | project_atlante_diagrammi_manuale_des.md:12 | |
| Atlante (scala) | 2026-10-29 | Scala L0-L4: L0 contesto, L1 architettura (grafo reale degli import), L2 moduli (classi/API + tabella), L3 interazione (sequenze), L4 algoritmo (i D1-D56 esistenti, intatti) | project_atlante_diagrammi_manuale_des.md:14-15 | la fonte non dice se la scala è una decisione dell'utente: impianto concordato |
| Atlante (limiti) | 2026-10-30 | Valutati i «Limiti e domande» degli atlanti: `target_destroyed` su POINT/AREA solo documentato; rimandati provenienza del turnaround in `ReadyRecord`, unicità di `session_id` nel ledger, normalizzazione di `SessionOutcome`, consolidamento di `_domain_id`/`_TIME_EPS` | project_atlante_diagrammi_manuale_des.md:22 | decisioni dell'utente su un lavoro già eseguito: rimando allo stato in `Istruzioni` §14 |
| Atlante (strumenti) | 2026-10-29 | Il pilota usa uno strumento di inventario in sola lettura (`_strumenti/inventario.py`: `--dipendenze`, `--chiamate`, `--controlla`, poi `--tabella` e `--copertura`) | project_atlante_diagrammi_manuale_des.md:18 | [V] il file esiste: `Manuale_Motore_DES/_strumenti/inventario.py` |
| Richiesta guida concettuale | 2026-11-19 | Documento per un responsabile di progetto non esperto di programmazione: struttura, funzionamento, caratteristiche e LIMITI del DES, senza codice, con letteratura e rimandi ai capitoli/paragrafi del manuale; Markdown con diagrammi Mermaid; lunghezza decisa dalla chiarezza | project_guida_concettuale_des.md:11 | flusso A (scaletta + bibliografia verificata) → B (stesura) → C (verifica) approvato (`:13`); stato attuale superato: guida scritta e verificata a campione (`Stato_Progetto_DES.md` §1/§5) |
| Q1 | 2026-11-19 | Titolo `Guida_Concettuale_DES.md`, data e commit del manuale in testa, aggiornata da `des-manual-writer` | project_guida_concettuale_des.md:22 | superata in parte: dal 2026-12-05 non si usano agenti Claude (`Istruzioni` §9.1), quindi il vettore "des-manual-writer" non è più valido; titolo e intestazione restano |
| Q2 | 2026-11-19 | Le formule restano e sono parte centrale (legge di Pd, saturazione, regola di permanenza...), spiegate nel testo e non in riquadri facoltativi | project_guida_concettuale_des.md:23 | |
| Q3 | 2026-11-19 | Nel testo descrizioni piane; sigle di progetto (D-5, BI, VA, FP...) nella tabella di corrispondenza | project_guida_concettuale_des.md:24 | |
| Q4 | 2026-11-19 | Ripristinare la §1.1 del capitolo 1 (sparita) prima della fase B | project_guida_concettuale_des.md:25 | fatta: sezione ripristinata il 2026-11-19 in `Manuale_Motore_DES/02_Scopo_e_Motivazioni.md:39-41` |
| Q5 | 2026-11-19 | Descrivere "1103 installata, 1219 in attesa" | project_guida_concettuale_des.md:25 | i numeri 1103/1219 sono superati (`Stato_Progetto_DES.md` §1 al 2026-12-09: fotografia da 1223); resta il modo di dire |
| Q6 | 2026-11-19 | Fonti primarie; le secondarie solo come indicazioni | project_guida_concettuale_des.md:25 | |
| Q7 | 2026-11-19 | I pianificatori di rotta e d'attacco vanno DESCRITTI bene (non solo citati): sezione propria nella scaletta, manuale cap. 7 §7.8-§7.9 | project_guida_concettuale_des.md:26 | [V] la guida ha la sezione 9 "Attorno al motore: i pianificatori di rotta e d'attacco" (`Manuale_Motore_DES/Guida_Concettuale_DES.md:2007`) |
| Q8 | 2026-11-19 | La guida dice che oggi il motore serve per confronti relativi con repliche e che non c'è validazione su dati reali | project_guida_concettuale_des.md:25 | già in `Stato_Progetto_DES.md` §1 (decisione dell'utente 2026-11-19, riga «confronti relativi» sopra) |
| Q9 | 2026-11-19 | La sezione 12 (decisioni aperte) va in un documento di stato separato | project_guida_concettuale_des.md:25 | realizzata: `Stato_Progetto_DES.md` (documento separato) |
| Q10 | 2026-11-19 | Risposta "ok" ambigua: la formulazione del rapporto con le sessioni DCS giocate va riconfermata prima della stesura | project_guida_concettuale_des.md:25 | superata dalla conferma del 2026-11-20 (riga sotto) |
| Q10 (conferma) | 2026-11-20 | CONFERMATA: formulazione DCS della guida senza "da confermare" (guida e Scaletta) | project_guida_concettuale_des.md:15 (aggiornamento; via project_dwell_dw9_estensione.md) | [V] "da confermare" assente da `Guida_Concettuale_DES.md` (grep); rimando: `Stato_Progetto_DES.md` §5 |
| Q11 | 2026-11-19 | Lunghezza completa con riassunto iniziale | project_guida_concettuale_des.md:25 | |
| [S/D] | 2026-11-20 | RESTA: etichetta "stima scelta dall'utente" nella guida | project_dwell_dw9_estensione.md | verificato: `Manuale_Motore_DES/Guida_Concettuale_DES.md:85`; rimando: `Stato_Progetto_DES.md` §5 |
| [B 9.1]/[B 9.2] | 2026-11-20 | RESTANO (Manne, Ahuja; contenuto non letto) | project_dwell_dw9_estensione.md | verificato: `Manuale_Motore_DES/Guida_Concettuale_DES.md:860` e `:1624`; rimando: `Stato_Progetto_DES.md` §5 |
| frase P-37 | 2026-11-20 | CHIUSA: la guida non nomina il P-37, nulla da decidere | project_dwell_dw9_estensione.md | |
| Esecutori VA e FP | 2026-11-10 | `oc-developer` per VA e FP | project_session_2026_11_07_summary.md:110 | dettaglio esecuzioni in `Piano_Implementazione_Missione.md` e `Rapporti/Costi_Deleghe.md` |
| Criterio blocchi piccoli | 2026-11-10 | Per FP si provano blocchi più piccoli; se meno costosi e con tempi di verifica accettabili diventano criterio di default per i soli lavori `oc`; verifica parziale per blocco (test mirati + `Scenario_Baseline --compare --only`), suite/confronto completi a fine task; AGENTS.md non toccato | project_session_2026_11_07_summary.md:110 | rimando: `Istruzioni_Orchestratore_LLM.md:239-241` e §10.1 `:400`; [V] opzione `--only` `Test/Scenario_Baseline.py:1031`; costi in `Rapporti/Costi_Deleghe.md`; il verdetto sul criterio era lasciato alla decisione dell'utente nei feedback I (`F5_I.md` §4) |
| oc-researcher (modello) | 2026-11-07 | Nuovo agente `oc-researcher` (unico con accesso al web, scrive solo `Bozze/Ricerca_*_oc-researcher.md`); modello scelto **DeepSeek V4.1 Flash high** dopo prova su 3 missili (AGM-65D, AGM-84A, Kh-22N) contro GLM 5.3 e V4 Pro: qualità pari o migliore e costo inferiore | project_session_2026_11_07_summary.md:158 | [V] modello in `.opencode/livelli/go.json:12` e `or.json:12` (`deepseek-v4.1-flash#high`), `Istruzioni_Orchestratore_LLM.md:321`; permessi `.opencode/agents/oc-researcher.md:8-9,40-41`; costi della prova in `Rapporti/Costi_Deleghe.md` |
| ORCH-REG | 2026-12-16 | (i) `Registro_Decisioni.md` lo aggiorna l'orchestratore dopo ogni decisione dell'utente in sessione, con data e codice; (ii) i file riservati (`AGENTS.md`, `opencode.json`, `.opencode/`, `.githooks/`) si modificano solo per mano dell'utente, sul testo esatto proposto dall'orchestratore; (iii) il Registro si legge in consultazione mirata (grep su tema o codice), non completo a ogni avvio | sessione 2026-12-16 (`Istruzioni_Orchestratore_LLM.md:549-555`, commit `97b30acc`) | applicate il 2026-12-16 dall'utente [V]: riga in `AGENTS.md:60`, permesso e nota nel file agente; questo Registro ne e' la prima applicazione |
| ORCH-PUSH | 2026-12-17 | L'orchestratore **propone** `git push` a ogni commit e lo esegue **solo dopo conferma esplicita dell'utente in chat**; se la conferma non arriva, avvisa che il push resta a carico dell'utente. Permessi bash del solo `oc-orchestratore` a `ask` | sessione 2026-12-17 (questa conversazione) | [V] `.opencode/agents/oc-orchestratore.md:53,70` (`ask`) e testo `:139-142`; i due `deny` in `opencode.json:24,35` restano per gli altri agenti; da appurare al primo push se `ask` dell'agente prevale sul `deny` di progetto |

---

## 30. File riservati e decisioni di pulizia

Fonte: `F5_C.md` §1 «File riservati e decisioni di pulizia». #1-#4 sono già in §7 e §5 (qui riportate per
completezza con rimando).

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| Fase 2 #1 | 2026-08-21 | `Structure.py` resta in roadmap e va sviluppato, non deprecato (ambito non ancora specificato) | project_fase2_design_decisions.md:15-16; project_module_audit.md:44 | rimando: già in §7; [V] `Asset/Structure.py:26` esiste |
| Fase 2 #2 | 2026-08-21 | `Production`/`Storage`/`Transport`/`Urban` da riscrivere sul modello di `Military.py`, con `Resource_Manager` e `Payload` (`goods`/`energy`/`hr`/`hc`/`hs`/`hb`) | project_fase2_design_decisions.md:18-27 | rimando: già in §7; [V] le quattro classi esistono (`Block/Production.py:17`, `Storage.py:17`, `Transport.py:17`, `Urban.py:17`); la firma di `Production.__init__` non ha più il parametro `block` (`Block/Production.py:26-35`) |
| Fase 2 #3 | 2026-08-21 | `DataType.Route`/`Edge`/`Waypoint` canonici per le rotte di terra; `Air_Route_Manager` tiene le sue classi locali | project_fase2_design_decisions.md:29-69 | **superata in parte da Q1** (2026-09-22, §5): le classi locali Air restano solo stato privato della ricerca; [V] `DataType/Route.py:16`, `Edge.py:15`, `Waypoint.py:10`; `Logic/Air_Route_Manager.py:890, :940, :989` |
| Fase 2 #4 | 2026-08-21 | `Cylinder` è il modello geometrico attuale delle minacce AA; `Threat`/`Sphere`/`Hemisphere`/`Volume` deprecati per ora; geometria più realistica = upgrade futuro | project_fase2_design_decisions.md:40-41 | rimando: già in §7; [V] `Asset/Mobile.py:1483` (`air_defense_volume` restituisce `Cylinder`); `DataType/Cylinder.py` esiste |
| Fase 2 #5 | 2026-08-21 | `Military.get_c2_efficiency()` è l'unica metrica comando/intelligenza; `Military.intelligence()` resta non implementato; eliminata `Region.get_region_intelligence_efficiency()` e i suoi 2 test | project_module_audit.md:39-40; project_fase2_design_decisions.md:43-44 | [V] `Block/Military.py:515` `get_c2_efficiency`, `:840` `intelligence` commentato; `Context/Region.py:822` `get_c2_efficiency`, `get_region_intelligence_efficiency` assente (grep); già in `Analysis/Modules/00_Sintesi.md:73` |
| Fase 2 #6 | 2026-08-21 | `Manager.py` vs `Scenario_Manager.CommandControl`: lasciato in sospeso | project_fase2_design_decisions.md:71-72; project_session_2026_08_21_summary.md:29 | **rinviata dall'utente**; [V] `Source/Manager.py:20` e `Logic/Scenario_Manager.py:27` esistono |
| Fase 2 #7 | 2026-08-21 | `Coalition.py`: lasciato in sospeso | project_fase2_design_decisions.md:73; project_module_audit.md:17 | **rinviata dall'utente**; [V] `Context/Coalition.py:28` esiste; il cleanup C2 del 2026-09-17 ne approva la cancellazione ma non è eseguito (§4) |
| Fase 2 #8 | 2026-08-21 | `Classi.py` eliminato (zero riferimenti verificati) | project_fase2_design_decisions.md:74; project_session_2026_08_21_summary.md:31 | [V] `DataType/Classi.py` assente (glob); già in `Analysis/Modules/00_Sintesi.md:76` |
| Fase 2 #9 | 2026-08-21 | `visualizer.py` tenuto e aggiornato: lavora con `ThreatAA`/`Cylinder`/`Route` reali, backend matplotlib con fallback; serve a verificare scenari di `Test_Air_Route_Manager.py` | project_fase2_design_decisions.md:75-83 | [V] `Utility/visualizer.py:18` (fallback backend), `:50` `Space`, `:60` `add_threat`, `:68` `add_route`, `:76` `savefig`; già in `Analysis/Modules/00_Sintesi.md:77` |
| Riserva `Rinomina_Campaign_State.py` | 2026-08-16 | NON cancellare `Context/Rinomina_Campaign_State.py`: riservato per riuso futuro deciso dall'utente; scopo/nome futuro non specificati; chiedere prima di toccarlo | project_rinomina_campaign_state.md:11-17; project_module_audit.md:17 | [V] `Context/Rinomina_Campaign_State.py:95` classe `Campaign_State`; già in `Istruzioni` §3 e `Analysis/Modules/05_Context_State.md:118-133`; v. anche `project_campaign_persistence.md:28` |
| Pulizia file morti | 2026-08-16 | Eliminati `Region old.py`, `Military copy.py`, `Resource_Manager old.py`, `Hemisphere2.py`; `Rinomina_Campaign_State.py` fu poi ripristinato; `Coalition.py` lasciato su richiesta dell'utente (indeciso) | project_module_audit.md:17 | [V] i quattro file non esistono più (glob in `Source/`); `Context/Coalition.py:28` esiste; v. anche `project_rinomina_campaign_state.md:13` |
| Scelta Fase 1 | 2026-08-17 | L'utente sceglie la Fase 1: applicare i fix meccanici di `00_Sintesi.md` (import morti, `FAST_ATTACK`, Logger, refuso, `get_vehicle_scores`/`checkParam`...) | project_module_audit.md:19-33 | decisione di metodo, non di design; esito e stato in `Analysis/Modules/00_Sintesi.md` e git; numeri suite della memoria superati (rimando a `Istruzioni` §14) |

---

## 31. Refactoring Region

Fonte: `F5_B.md` §1 «Refactoring Region (analizzatore/valutatore)».

| Codice | Data | Decisione (una riga) | Fonte | Note |
|---|---|---|---|---|
| Premessa | 2026-09-16 | Le 16 funzioni di carattere strategico/tattico di `Region.py` vanno spostate nei moduli dedicati, lasciando in `Region` solo le 8 di stato/orchestrazione, in vista di analizzatore, valutatore e pianificatore | project_region_tactical_refactor_plan.md:11-13 | proposta dell'utente; verifica dell'analista: nessuna delle 16 ha bisogno di `Region` (:17-21) |
| 1 | 2026-09-16 | Due moduli tattici separati: `Tactical_Analysis.py` (8 funzioni di analisi, leggero) e `Tactical_Evaluation.py` esteso (7 funzioni di scoring, pesante), con import lazy del secondo da `Region` | project_region_tactical_refactor_plan.md:37-40 | motivo misurato: costo di import di `Aircraft_Data`; [V] `Tactical_Analysis.py` esiste e non usa `lru_cache` (:232) |
| 2 | 2026-09-16 | Nuovo `Context/Doctrine.py` per `DEFAULT_WEIGHT_PRIORITY_TARGET` e il suo validatore | project_region_tactical_refactor_plan.md:40 | [V] `Context/Doctrine.py:16` e `:32` |
| 3 | 2026-09-16 | In `Strategical_Evaluation.py` eliminare il codice-esempio morto e trasformare gli 11 stub in `NotImplementedError` (documentano l'architettura voluta) | project_region_tactical_refactor_plan.md:41 | [V] `Logic/Strategical_Evaluation.py:35` sgg. |
| 4 | 2026-09-16 | La fase del nucleo di scoring ha un test di caratterizzazione numerica prima/dopo, oltre alla copertura dei test spostati | project_region_tactical_refactor_plan.md:42 | |
| Caching | 2026-09-16 | Eliminare tutte le `@lru_cache` dalle funzioni spostate, per avere contesti di valutazione isolati (what-if) | project_region_tactical_refactor_plan.md:57-63 | raccomandazione del piano adottata, non richiesta esplicitamente dall'utente (stessa fonte, :44-46) |
| Non costruiti | 2026-09-16 | Analizzatore di informazioni, valutatore/decisore e pianificatore di missioni restano fuori: il refactoring predispone la separazione, non li implementa | project_region_tactical_refactor_plan.md:139-141 | [V] nessun `Strategical_Analysis.py`; stub `NotImplementedError` in `Strategical_Evaluation.py` |

---

## 32. Contraddizioni memoria-vs-stato dirimate in F5

Elenco breve dei 25 contrasti di `F5_Note_Unione.md` §1, con l'esito (vince lo stato reale; le scelte che
richiedono una decisione dell'utente sono segnalate). Riferimenti `:riga` riverificati.

1. **Cleanup C2 (2026-09-17/18) approvato, mai eseguito**: `Context/Coalition.py` esiste con import rotto
   (`Coalition.py:5`: `from Dynamic_War_Manager.Source.Block import Block`, senza prefisso `Code.`), `Source/Manager.py`
   esiste, `CommandControl` a `Logic/Scenario_Manager.py:27` [V]. Decisione non tracciata in Stato §3 né in
   Istruzioni §14; da aggiungere come pendente con la decisione presa (§4).
2. **`mission_id` → `session_id` (2026-09-18) non implementata** [V]: `Context/Campaign_State.py:143-176` e
   `Context/Target_Status_History.py:24` usano ancora `mission_id` come chiave di primo livello; la memoria la
   rinviava al pacchetto `Command/` (mai iniziato: solo i 5 moduli di tipi).
3. **Scorta condivisa dei SAM puri (2026-09-23) superata da A1 (2026-09-26)** [V]: `Asset/Mobile.py:158-176` dichiara
   eliminata `interceptor_shares_ammunition`; oggi la scorta è per modello d'arma (`Asset/Weapon_Stores.py`).
4. **Originali DCS «non tracciati per scelta dell'utente» contraddetti dal commit `3cbb4226`** (2026-10-18) [V]: oggi
   `.miz`, foto e PDF di `documentazione missioni dcs/` sono tracciati; già il 2026-09-18 l'utente aveva scelto di
   versionare i deliverable e i `.miz` di `documentazione_dcs/` (§28).
5. **«5 loadout A-10C II»**: in codice i 5 loadout con AIM-9M e `self_escort_capability = True` sono **3 dell'A-10C**
   (`Asset/Aircraft_Loadouts.py:1679,1713,1746`, blocco da `:1672`) e **2 dell'A-10C II** (`:1784,1818`, blocco da
   `:1777`) [V]; «Low Level Bomb Run senza AIM-9» corrisponde oggi a un loadout **A-20G Havoc**
   (`Asset/Aircraft_Loadouts.py:1850-1855` [V]), frase stantia da non riportare come A-10C (§17).
6. **F6-B3 / S24-GLIDE**: chiusa il 2026-10-23 come «I1: solo docstring» [V `Piano_Implementazione_Missione.md:307`,
   S24 dichiara volutamente `EndCriteria(bingo=False)`, commit `3fb25089`]; il punto «limiti residui 22» del Piano
   `:440-441` è testo stantio da ripulire.
7. **`testCalcFightResult` instabile**: non più un punto aperto: stabilizzato con `random.seed(30)` in
   `Test/Test_Tactical_Evaluation.py:339` (F8c, commit `3fb25089`) [V]; la produzione `calcFightResult` usa ancora
   `random` globale (`Logic/Tactical_Evaluation.py:13,339-361`) ma è il fallback Lanchester, fuori dal percorso DES.
8. **Punteggi armi navali**: la memoria dichiara l'ordine `Soft > Armored > ship > Structure > Hard` e i commenti ASM
   lo seguono (`Asset/Ship_Weapon_Data.py:255`), ma i template dei CANNONI navali hanno commento
   `Soft > Armored > ship > Hard > Structure` (`:492`) e valori coerenti con l'inversione (Hard dc 0,03/0,05/0,07 a
   `:500-502` > Structure dc 0,010/0,018 a `:503+`) [V]; deviazione preesistente, non coperta dalla correzione del
   2026-08-16 (che modificò solo `Armored.dc` dei GUNS); da annotare, candidata AGENTS/manuale (proposta J punto 7).
9. **Formula single-target MRA (memoria 2026-03-14) superata dal codice**: con un solo target
   `weight = priority / max(1, total) = 1` e `multiplier = ratio + 1·(1-ratio) = 1`, quantità invariata per qualunque
   ratio [V `Logic/Air_Resources_Assigner.py:237-240`]; la memoria diceva `qty = round(qty*ratio*2)`.
10. **Ciclo di import `Aircraft` e bug `get_vehicle_scores`/`STAMPA` superati** (Fase 1 2026-08-17 e fix successivi):
    `Aircraft_Weapon_Data` non importa `Aircraft` [V]; `Asset/Vehicle_Data.py:5423` `STAMPA = False` e validazione
    elemento per elemento `:5397-5402` [V]; le note vecchie restano in `Analysis/Modules/02` (documento di agosto).
11. **«Dubbio TASK 2 C2»**: le due dizioni sono entrambe vere e riferiscono cose diverse: la Fase A del C2 è nel
    codice (`Region.build_info_report` `Context/Region.py:862`, `RegionInfoReport`, `Meteo_Analysis`) [V], mentre la
    gerarchia C2 vera (`C2_Manager`, `C2_Region_Manager`, `Theater_Session_Manager`) non esiste e Stato §3 n. 8 parla
    di quella; da precisare la dizione in Stato/Istruzioni (§4).
12. **`confronto.log` e `AGENTS.md:37`**: le memorie 10_29d/11_07 dicono che il log NON contiene righe
    `CHANGED`/`NEW` (solo `UNCHANGED (N)` e `compared N runs: K difference lines`); `AGENTS.md:37` invece consiglia
    `grep -E '^(CHANGED|NEW)' .ai-run/confronto.log`; `tools/ai/verifica.sh:49` passa `--quiet --summary`. Correzione
    proposta in `Rapporti/Rapporto_F5_Proposte_AGENTS_oc-writer.md`.
13. **`websearch` in `oc-researcher`**: la memoria (11_07:158) diceva «NON disponibile in OpenCode»; oggi il permesso
    c'è (`.opencode/agents/oc-researcher.md`), ma spesso non dà risultati: si usa `webfetch` (anche su pagine
    DuckDuckGo HTML).
14. **`feedback_venv` contraddittorio al proprio interno**: prima riga («VM e macchine con venv classico») contro
    l'aggiornamento 2026-10-20 («osboxes NON ha né venv né .direnv»); vince l'aggiornamento, già riflesso in
    `Istruzioni` §5.
15. **Comando «tipico» `--tests-only`**: non implementato in tutti i `Test_*.py` (manca in
    `Test/Test_Ship_Weapon_Data.py`, `Test/Test_Aircraft_Weapon_Data.py`, `Test/Test_Ground_Weapon_Data.py`
    nonostante le docstring) [V]; il comando ufficiale resta
    `<python> -m unittest Code.Dynamic_War_Manager.Source.Test.Test_<Nome>`.
16. **Mapping aria per il combat power «unresolved» (memoria 2026-09-17)**: risolto nel codice diversamente — per
    `air` l'azione è ignorata (`Logic/Tactical_Evaluation.py:716`, primo task dell'aggregato in
    `Logic/Tactical_Analysis.py:212-214`) [V].
17. **`-m` con `--command`**: memoria 10_21m «sempre ignorato» — vale solo per OpenCode 1.x; con OpenCode 2 e `oc` il
    `-m` prevale (`Istruzioni` §15:612).
18. **Suite/confronto lanciati da chi**: memoria 10_22 «li lancia la sessione principale in background»; oggi li
    esegue l'esecutore (flusso `AGENTS.md`) e l'orchestratore li RIESEGUE in verifica; dizione storica.
19. **F8-R «rinviata perché nessun agente OpenCode ha il web»** (memorie 10_22/10_23): superata dall'arrivo di
    `oc-researcher` (2026-11-07).
20. **Elenco macchine con «Notebook»** (memorie di agosto): superato da ProArt/osboxes/Game_PC (aggiornamento 10_20
    e `Istruzioni` §5).
21. **Intestazioni «in attesa» di tre Proposte** (`Proposta_Efficacia_Antiaerea.md:3`, `Proposta_Dati_Rilascio_Bombe.md:3`,
    `Proposta_Munizioni_Compatibili_e_Rotte_Attacco.md`) stantie rispetto a lavori implementati e verificati (B1+B2 del
    2026-09-24, dati release 2026-09-26/28, Proposta A/B) [V]; le Proposte non si toccano in F5: annotare come storia o
    proporre una piccola pulizia documentale a parte.
22. **`TestLauncherInsideInterceptionZone`**: la classe non esiste più (restano `TestInterceptionReaction` a
    `Test/Test_Engagement_Resolver.py:2010` e `TestLauncherPriority` a `:2102`; il vecchio nome solo in commenti) [V];
    non citare il vecchio nome come esistente.
23. **Comando permessi**: memoria `reference_permessi_agenti_push.md` «`opencode debug agent <nome>`» contro
    `Istruzioni` §9.2:337 «`oc debug agents` (JSON)»; `AGENTS.md` non contiene comandi `debug` [V grep]; da
    uniformare con la forma del documento corrente.
24. **UML/PlantUML** (memoria `project_uml_generation.md`): superato dalla decisione «solo Mermaid, nessun renderer»
    del 2026-10-29; i 15 `.plantuml` in `Analysis/UML/` restano storia.
25. **`GPT_TestModule`**: decisione del 2026-08-20 valida (non duplicato, casi limite voluti, D-TEST-2026-08-20 in §29);
    nessun contrasto, solo da non confondere con la risoluzione `9460733c`.
