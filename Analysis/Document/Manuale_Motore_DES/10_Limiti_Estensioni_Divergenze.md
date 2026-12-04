# Capitolo 9 — Limiti noti, punti di estensione, divergenze codice/wiki

> **Aggiornamento 2026-12-04 (regola VA ACCESA di default; codice `5140d5e8`, merge `08c87ff1`; nessuna fotografia nuova).** `VA_ENGAGEMENT_ALTITUDE_BAND` è **`True`** (`Logic/Engagement_Resolver.py:638`; `Proposta_VA_Accensione.md`, decisioni dell'utente Q-VA-1 = A, Q-VA-2 = (a), Q-VA-3 = (a)). La sezione **«Quota nel volume d'ingaggio (VA)»** di §9.1 è **riscritta nello stato dell'interruttore** (la voce «regola spenta di default, nessun codice di produzione la accende» è storia) e la riga VA della tabella di §9.3 è aggiornata. **Effetto**: 1203 esecuzioni identiche alla fotografia `402da00b`, 0 cambiate, 0 nuove, 0 mancanti; suite `Ran 4982`, `OK (skipped=7)` (+1: `test_switch_is_on_by_default`); numeri **dichiarati** dalla Proposta e dal merge, **non rieseguiti**. Le armi di test senza portata né fascia **non erano un prerequisito** dell'accensione (Proposta §1.5): restano un limite dichiarato e un'attività indipendente. Limiti nuovi o resi visibili dall'accensione: la regola entra in campagna senza uno scenario di default che la eserciti fuori da S34; la copertura di S34 ha buchi noti (limite inferiore di quota, armi navali, tetto delle armi d'aereo), da una Proposta separata; l'interruttore resta nel codice e la sua eliminazione è da pianificare. **Interruttori del risolutore oggi: D-5, PB e VA, tutti `True`** (capitolo 6 §6.21).

> **Aggiornamento 2026-12-03 (regola BI SENZA INTERRUTTORE; codice `a9b0d30a`, merge `93d0967b`; fotografia nuova da 1203 installata dall'utente `402da00b`).** L'interruttore `BI_AD_TARGET_RULE` è **eliminato** (`Proposta_BI_Pulizia_Interruttore.md`, decisione dell'utente Q-BP-1 = A: lo stato spento era una soluzione superata, non un'alternativa valida): la BI è una regola **sempre attiva**, come la FP e la L1. La sezione «Bersagli intercettabili dalle difese aeree (BI)» di §9.1 è riscritta nello **stato finale**; il limite (1) della nota seguente è **risolto** così: i test a BI spenta (`TestS19AdTargetRule`, varianti `_off` di S35) sono **tolti** e il ramo L1 «lanciatore dentro la zona non rilevato: colpi intercettati» ha un test di scenario nuovo con armi che la BI ammette, `TestS35L1UnseenLauncher` (fuori dalla fotografia; fattore di rilevamento 0, **valore di test [S]**); il ramo «lanciatore rilevato dentro la zona: colpi non intercettati» resta ai soli test unitari. **Effetto**: nessuna esecuzione cambiata (1203 identiche), 16 `MISSING` (le `_off`); fotografia nuova da 1203; suite `Ran 4981`, `OK (skipped=7)` (numeri **dichiarati** dai messaggi dei commit, **non rieseguiti**). **Gli interruttori del risolutore sono tre: D-5 e PB `True`, VA `False`.** Toccati: §9.1 (BI, L1 rivista, A6), la riga BI di §9.3, §9.4 (nuova nota). Il resto della nota seguente è storia.
>
> **Aggiornamento 2026-12-01 (regola BI ACCESA di default; codice `b7a76cb2`; fotografia nuova da 1219 installata `1b1d8251`).** La sezione **«Bersagli intercettabili dalle difese aeree (BI)»** di §9.1 è **riscritta nello stato dell'interruttore**: la frase «la regola è spenta di default e nessun codice di produzione la accende» **non vale più**; `Engagement_Resolver.BI_AD_TARGET_RULE` è **`True`** (`:632`; accensione `b03e611e`, merge `b7a76cb2`, `Proposta_BI_Accensione.md`), per decisione dell'utente dopo la lettura di `Rapporti/BI_Esecuzioni_Cambiate.md`; **l'interruttore esiste ancora** e la sua eliminazione sarà una Proposta separata. La regola: **una difesa aerea ferma solo i colpi che il suo dominio può considerare bersagli**; Maverick, ARM, ATGM e bombe guidate non sono bersagli delle difese terrestri; i navali fermano antinave e missili `ad_detectable`; cruise e balistici sono bersagli di entrambi; le armi `test:*` sono fuori dal filtro (BI-8 (a)). **Effetto sulla fotografia da 1219: 7 esecuzioni cambiate** (`S19AD/S19-0..5/tor_rear`, `S19AD/S19-4/tor_forward_ifv_only`), 1212 identiche, 0 nuove, 0 mancanti; fotografia nuova installata dall'utente (`1b1d8251`); suite `Ran 4991`, `OK (skipped=7)` (numeri **dichiarati** dal rapporto dell'esecutore e dal messaggio del merge, **non rieseguiti**). **Gli interruttori del risolutore sono quattro: D-5, PB e BI `True`, VA `False`.** **Limiti nuovi o cambiati** (in §9.1, sezioni BI e L1 rivista): (1) con la BI accesa **la L1 rivista non è più valutata sui Maverick** delle esecuzioni fotografate (il filtro BI viene prima), quindi la sua copertura di scenario con armi dei registri resta **a BI spenta** nei test (`TestS19AdTargetRule` S19-4, varianti `naval_maverick_off` di S35, `land_tactical_off`) e nei test unitari: se l'interruttore sarà eliminato quei test andranno riscritti con un'arma che la BI ammette (cruise o antinave) o abbandonati (Proposta §7); (2) **R-2/R-3** della Proposta di accensione: la copertura a BI spenta dello stesso Tor passa da 6 semi a 1 nel file S19AD (gli altri 4 sono in S35), e la parte «intercetta» di `test_forward_tor_engages_launchers_and_intercepts_only_unseen_ones` è vera a vuoto; (3) la classificazione delle armi e il flag `ad_detectable` sono **stime di progetto [S]** che ora entrano **in ogni sessione con armi dei registri**. I `:riga` di `Engagement_Resolver.py` oltre `:630` si spostano di **+2** (quelli di §9.1 BI e L1 toccati qui sono ricontrollati a `b7a76cb2`).

> **Aggiornamento 2026-11-25 (regola L1 rivista senza interruttore; codice `bbaa61c1`; fotografia nuova da 1219 installata `79e500e9`).** La regola L1 del 2026-09-28 («i colpi lanciati da dentro il V_I dell'intercettore non si intercettano mai») è stata **sostituita** dalla regola rivista, introdotta il 2026-11-24 dietro l'interruttore temporaneo `L1_IMMEDIATE_TARGET_RULE` (blocchi 1-3 a `a1559ad9`, `False`), **acceso il 2026-11-25** (`3bd4058b`; 6 esecuzioni cambiate su 1219) ed **eliminato il 2026-11-25** insieme alla regola del 2026-09-28 con `Proposta_L1_Pulizia_Interruttore.md` (blocchi A `13046d5f`, B `b0e3f813`, C `436a0ef0`, verifica `85c7b8cc`, merge `bbaa61c1`): **«Se il lanciatore spara da dentro la zona dell'arma e l'intercettore può già colpirlo, è un bersaglio: le sue salve non si intercettano.»** (capitolo 4 §4.24, «Regola L1»). Nel codice c'è **una sola regola L1** e nessun interruttore. In questo capitolo: sezione **«Regola L1 rivista»** di §9.1 (limiti R-1..R-6, punti di dottrina aperti **PD-1** e **PD-2**, upgrade futuri **UF-1** e **UF-2**, stato della fotografia), il punto «S35 dipende da L1» (BI) e il paragrafo «Difesa dai missili A6», una riga in §9.3, un aggiornamento in §9.4 e le voci **42-43** di §9.6. **Gli interruttori del risolutore sono ora quattro** (`PD_EDGE_RECALIBRATION` e `D5_DWELL_TIME` `True`, `BI_AD_TARGET_RULE` e `VA_ENGAGEMENT_ALTITUDE_BAND` `False`; FP e L1 eliminati). **Stato verificato:** fotografia installata da 1219 (`79e500e9`), confronto `IDENTICAL` (1219), suite `Ran 4991` `OK` (rapporto `Rapporti/Rapporto_L1_Pulizia_des-developer.md` e messaggio del merge `bbaa61c1`; **non rieseguiti** per questo aggiornamento del manuale). Le 6 esecuzioni cambiate dall'accensione (`S16/S16-3`, `S19AD/S19-4/tor_forward_ifv_only`, `S35-ADTGT/S35-ADTGT-0..3/naval_maverick_off`, tutte con più intercettazioni e meno perdite per il difensore) sono assorbite dalla fotografia nuova (`Rapporti/L1_Esecuzioni_Cambiate.md`).
>
> **Aggiornamento 2026-11-20 (Pd sul bordo della portata ricalibrata e accesa; divergenze manuale/codice, §9.6 voci 34-37 e, a seguire, 39-41; codice `fd2af921`, fotografia `a910dc15`).** (1) La voce «**Pd sul bordo della portata**» di §9.1 (nella sezione «Permanenza nel volume (D-5)») **non è più «da ricalibrare, in attesa di una Proposta»**: la `Proposta_Pd_Bordo_Portata.md` (PB-1..PB-6) è stata eseguita e **l'interruttore `PD_EDGE_RECALIBRATION` è acceso dal 2026-11-20** (decisione dell'utente, `fd2af921`): la Pd al bordo vale **0,2, STIMA senza fonte** (prima 0,5, anch'essa stima), una costante per tutti i sensori. La riga della tabella di §9.4/§9.3 (voce (0ter)) è riscritta. La fotografia nuova da 1219 (`a910dc15`) ha **716 esecuzioni cambiate e 503 identiche** rispetto alla precedente (capitolo 8 §8.7). (2) **Quattro divergenze fra manuale e codice**, emerse dalla stesura della guida concettuale e verificate sul codice attuale, sono corrette o dichiarate: il motore **ricalcola** gittata e tempo di caduta delle bombe invece di leggere il profilo del pianificatore (§9.6 voce 34; capitolo 7 §7.9, D15); il **relitto non è mai riparato** (voce 35; capitolo 5 §5.1); meteo e nebbia di guerra **non sono collegati di default** in nessun percorso di produzione (voce 36; §9.1 «Fog-of-war reale» e tabella di §9.3); la tabella tipo di missione/postura **è letta** da `Mission_Adapter.final_posture` e l'esito d'Operazione **è calcolato** (voce 37; capitolo 2 §2.7, capitolo 6 §6.16, qui sotto). Una quinta (intercettazione certa) **non è una divergenza**: il manuale lo dice già (capitolo 7 §7.5, §9.6 voce 38). **Suite e confronto non rieseguiti** per questo aggiornamento (solo testo; i numeri sono quelli del capitolo 8 §8.7). **I `:riga` di `Engagement_Resolver.py` di questo capitolo** sono quelli di `a389cadb` (le voci storiche), di `a99bb3d4` (la D-5 del 2026-11-18/19) o di `34c4cefd` (la voce Pd del 2026-11-19, `:556`): per ricondurli a `fd2af921` si usa la tabella dello spostamento in capitolo 4 (aggiornamento del 2026-11-20); sono **ricalcolati** solo quelli scritti o ritoccati qui.
>
> **Aggiornamento 2026-11-19 (§9.6, voci 30-33; solo testo, codice `31f81967`).** Dopo il commit `dad7c66f` («commenti stantii», 2026-11-14) le voci **30 e 32 sono CHIUSE**, la **33 è CHIUSA** (docstring di test corretto nel working tree, commit da indicare) e la **31 è chiusa in parte** ((a) chiusa, (b) il docstring di `_Candidate` resta aperto); verificato leggendo il codice attuale. Le voci 1-29 non sono state ricontrollate.

> **Aggiornamento 2026-11-19 (taglio di sessione e sessioni concatenate; nessuna riga di motore cambia, nessuna regola proposta).** Il limite «(2) Taglio di sessione» dei **tre limiti residui** della D-5 (§9.1 «Permanenza nel volume (D-5)») **non è più «NON verificato su sessioni concatenate»**: un passaggio a cavallo di due sessioni ha **due estrazioni indipendenti**, ciascuna con la permanenza tagliata, e la legge `min(1, permanenza / dwell)` non è additiva fra sessioni (esempio: permanenza totale 6,4 s, probabilità di almeno un rilevamento 0,5069 contro 0,7568); **il rilevamento non passa da una sessione alla successiva**; un aereo non può averlo (la missione deve stare nella sessione: `MISSION_BEYOND_SESSION`), terra e mare sì. **Numeri da sonde temporanee fuori dal repo, non rieseguibili dalla suite**; il caso a D-5 spenta (0,7517) è **calcolato, non eseguito**; resta **NON verificato** se la stima del nemico o la ricognizione si alimentano dai rilevamenti della sessione precedente. Nuovi in §9.1, dopo il punto dei tre limiti: la nota «Taglio di sessione e sessioni concatenate», la D-5 come legge **probabilistica** (rilevare con `g < 1` è atteso), **`PD_AT_ACQUISITION_RANGE = 0.5` come stima da ricalibrare** (`Engagement_Resolver.py:556`, nessuna Proposta ancora) *[superato il 2026-11-20: la Proposta c'è ed è eseguita, l'interruttore è acceso, la Pd al bordo vale 0,2; v. la nota qui sopra]* e la **causa del no-salva di S36-GRAZE** (portata del cannone `S-68-57mm`, `range.direct` 4000 m, non il campo `engagement_range` del sensore; docstring corretto in `8fa92710`). Righe ritoccate: §9.3 «Permanenza nel volume (D-5)» (voci (0bis) e (0ter)), §9.4 (stato al 2026-11-19), capitolo 8 §8.14 «S36» (la frase «la ragione non è verificata qui» è sostituita) e capitolo 4 §4.36. Suite e confronto **non rieseguiti** (solo testo).
> **Aggiornamento 2026-11-18 (serie S36, permanenza breve con i dwell reali; codice `ff84e2a4`; nessuna riga del motore cambia).** Il **«limite della fotografia»** della D-5 (voce in §9.1 «Permanenza nel volume (D-5)», scritta la mattina dello stesso giorno) è **riscritto**: le 1103 esecuzioni installate allora non provano ancora la legge con i dwell reali, ma la serie **S36** (5 unità, 29 test, **116 esecuzioni `NEW`**) la prova sulle `Detection`; **la fotografia da 1219 esecuzioni NON era ancora installata il 2026-11-18** (la installa solo l'utente; **installata il 2026-11-19**, `fdb78b86`). Suite `Ran 4961`, `OK (skipped=7)`, confronto 1103 identiche + 116 `NEW`: dichiarati da `F4_Differenze_Scenari.md` (sezione S36), **non rieseguiti**. In §9.1: riscritta la voce «limite della fotografia», aggiunti i **tre limiti residui** (`range_type`, taglio di sessione, pianificatore insensibile alla D-5), la copertura delle voci FP («copertura di sessione ridotta», «numero di estrazioni non visibile») e la riga di §9.3 «Permanenza nel volume (D-5)». Capitolo 8 §8.14 «S36» per il dettaglio.
> **Aggiornamento 2026-11-18 (DW-9 rivista e D-5 accesa di default; codice `a99bb3d4`).** La sezione **«Permanenza nel volume (D-5)»** di §9.1 è **riscritta**: la voce «dwell dichiarato solo per 10 radar EWR; DW-9 aperto» è sostituita dallo stato nuovo (53 modelli con valore, 24 dei 43 nuovi sono stime [S], 3 record senza valore, aerei non AWACS esclusi), dal **rinvio dichiarato** del dwell dipendente da distanza, modo e carico del radar (con i quattro motivi) e dal **limite della fotografia**; **`D5_DWELL_TIME` è ora `True` di default** (`Engagement_Resolver.py:596`), quindi l'elenco «tutti `False`» qui sotto vale per `BI_AD_TARGET_RULE` e `VA_ENGAGEMENT_ALTITUDE_BAND`, non più per la D-5. Ritoccate le righe che davano la D-5 spenta o i dati ai soli 10 EWR: in §9.1 (unione FP-10; «attraversamento a corda limitata»), nella tabella di §9.3 (riga «Permanenza nel volume (D-5)») e nel riepilogo di §9.4. Suite **4925**, `OK (skipped=7)`, confronto **1103 identiche**: numeri dichiarati dal messaggio del commit `a99bb3d4`, **non rieseguiti**. I `:riga` di §9.1-§9.3 a `Engagement_Resolver.py` restano quelli di `a389cadb` salvo dove indicato (**+5** dopo `:595` a `a99bb3d4`).
> **Aggiornamento 2026-11-13 (D-5, BI, VA, FP; codice `a389cadb`).** Tre sezioni nuove in §9.1 dopo quella della BI: **«Rilevamento per passaggio nella portata propria (FP)»** (con il limite storico «una sola estrazione per finestra e direzione» **superato**), **«Permanenza nel volume (D-5)»** (dwell dichiarato solo per i 10 EWR, DW-9 aperto: **superato il 2026-11-18**, v. sotto) e **«Quota nel volume d'ingaggio (VA)»**; i riferimenti `:riga` della sezione BI sono riverificati; §9.3 ha
> tre righe nuove (D-5, VA, FP) e §9.4 un riepilogo. **Interruttori del risolutore: `D5_DWELL_TIME`, `BI_AD_TARGET_RULE`, `VA_ENGAGEMENT_ALTITUDE_BAND`, tutti `False` a `a389cadb` (la D-5 è `True` dal 2026-11-18; **dal 2026-11-20 gli interruttori sono quattro**, con `PD_EDGE_RECALIBRATION` `True`; **dal 2026-12-01 anche `BI_AD_TARGET_RULE` è `True`**, ed è **eliminato il 2026-12-03**; **dal 2026-12-03 anche `VA_ENGAGEMENT_ALTITUDE_BAND` è `True`**: v. le note in testa); `FP_PER_PASS_DETECTION` eliminato il 2026-11-13** (capitolo 6 §6.21). Suite **4914 test, OK (skipped=7)**, fotografia **1103 esecuzioni**, 0 cambiate dalla pulizia: numeri dichiarati dal messaggio del merge `f46e3982` (verificati dalla sessione principale su osboxes), dalla Proposta della pulizia e da `F4_Differenze_Scenari.md`, **non rieseguiti** per questo aggiornamento (capitolo 8 §8.7, §8.14). **Riverificati sul codice in questo aggiornamento**: i `:riga` di §9.1-§9.3 (spostati dall'aumento di `Engagement_Resolver.py`, `Fire_Control.py`, `Session_Simulator.py`, `Air_Route_Manager.py`), il nome e il default dei tre interruttori, i dieci `dwell_time_s` dei registri, i conteggi delle righe dei moduli di §9.4 e la fotografia (1103 chiavi in `runs`).
> **Discrepanze di commento nel codice** (riportate dal manuale, che non le corregge: il codice è sola lettura per questo lavoro). **Stato al 2026-11-19 (`31f81967`):** i commenti di testa di `Asset/Aircraft_Weapon_Data.py:2115` e `Asset/Ship_Weapon_Data.py:1239` e la data «2026-11-xx» della sezione VA del docstring di `Engagement_Resolver` sono **corretti** da `dad7c66f`; il docstring del modulo sulla FP è corretto, quello di `_Candidate` (`:1756`) è ancora incompleto per i passaggi multipli (§9.6, voci 30-32). Il testo che segue, scritto il 2026-11-13, descrive lo stato precedente.
> Il resto del capitolo descrive lo stato indicato nelle note precedenti.
>
> **Aggiornamento 2026-11-05 (blocco C della D-4b: siti EWR fissi, codice `efa8f353`; manuale riverificato a `f33902ba`).** Il punto «**Siti fissi (blocco C della Proposta) non fatti**» di §9.1 è ora **FATTO**: sette radar di installazione fissa (AN-FPS-117, Chain-Home, AMES-Type-7, AMES-Type-80, Wassermann, Mammut, P-14-Lena) sono nel registro `Vehicle_Data` come `Vehicle` **immobile**
> con il marcatore `fixed_site`; l'**AN/FPS-20 è escluso** (fonte contraddittoria 322/407 km, confidenza bassa). Gli EWR sono **15**, i record **79**. Suite **4757 test, OK (skipped=7)**, fotografia **1009 esecuzioni, tutte identiche** (numeri del rapporto dell'esecutore e della sessione principale, **non rieseguiti**). Dati e un marcatore che nessuna regola legge:
> **nessuna regola nuova, nessun interruttore**. Cambiano in questo capitolo: §9.1 («Limiti dei sensori EWR e visivo»: punti aggiornati e **limiti nuovi del blocco C**: immobilità non imposta, copertura angolare, torri non rappresentate, costo di calcolo delle finestre non misurato), §9.3 (due righe), §9.4 (riepilogo) e §9.6 (**voci 28 e 29 ora CHIUSE**, v. sotto).
> Dal 2026-11-04 sono anche cambiati, senza essere riportati qui, i testi di `Logic/Air_Route_Manager.py` (commit `ed8d0fa3`) e i documenti di progetto (`421cf999`): è ciò che chiude le voci 28 e 29.
>
> **Aggiornamento 2026-11-04 (sensori: D-4c `37816355` e D-4b `cbc75634`; manuale riverificato a `b171f6a5`).** La decisione **D-4 (b) e (c) non è più «sospesa»**: ZSU-57-2 e M163-VADS hanno un sensore visivo di ripiego (interruttore `Mobile.D4C_VISUAL_SENSOR`, default acceso) e
> il registro ha otto radar EWR (capitolo 3 §3.5, capitolo 7 §7.8 e §7.12, capitolo 8 §8.13). Suite **4742 test, OK (skipped=7)**, fotografia **1009 esecuzioni** (989 identiche + 20 nuove, S31-VISUAL), numeri dei rapporti degli esecutori, **non rieseguiti**. Cambiano in questo capitolo: §9.1 (il
> punto «Dati di rilevamento mancanti» è ora superato; nuova sezione **«Limiti dei sensori EWR e visivo (D-4b/D-4c)»**; «La Pd non distingue radar da ottico» con il caso del visivo), §9.3 (due righe), §9.4 (riepilogo) e §9.6 (**voci 28-29 nuove**). Il resto del capitolo descrive ancora lo stato a `fa5fbf1e`
> e al 2026-10-29, **non ricontrollato** su questo punto.
>
> **Stato descritto: commit `fa5fbf1e` (2026-10-23; ultimo commit che tocca `Code/`: `dc53af99`).** Il manuale descrive il motore a quel commit, cioè
> dopo le fasi **F0-F8** del piano di implementazione della Missione (la **F8**, sessione e campagna — validatore di sessione, stato di missione
> «in corso» e posizioni nell'esito, prontezza degli asset, conduttore di campagna, posizione persistente, scenario S30 — più i dati F8-R dei tempi di
> turnaround e riparazione) e restano **da fare** la **F9** (documentazione: questo aggiornamento ne è parte) e la **F8d** (logistica, **non** fatta per decisione
> dell'utente). **Dall'aggiornamento a `dcedc541` sono superati**: «le missioni fuori finestra sono ritagliate in silenzio e i controlli di durata sono della F8» (ora
> un warning in `run_session` e un validatore di sessione), «una missione sul posto risulta `FAILED` perché manca lo stato "in corso"» (ora `IN_PROGRESS`), «l'esito di un'`Operation` non
> è calcolato da nessuno» (ora `operation_outcome`), «nessun produttore chiama i validatori del carburante» (ora il validatore di sessione, che a sua volta ha solo test e S30
> come chiamanti), «la posizione non persiste fra sessioni» (ora persiste, ma solo attraverso il conduttore di campagna; per chi chiama `run_session` direttamente resta
> vero), «il rifornimento fra sessioni non esiste» (ora `Readiness`, senza logistica), «F6-B3 aperto» (chiuso senza cambi, I1); **sono nuovi** quelli della sezione «Limiti della
> campagna (F8)» più sotto. **Aggiornamento 2026-10-29 (difetto 26, codice `be8559d7`, docstring `f009eb43`, fotografia `643fff87`)**: `readiness_after_session` riporta i record di prontezza
> degli asset non passati alla sessione e `apply_campaign_processes` conserva il record concluso di un asset assente applicandolo al suo ritorno (nessun interruttore); scenario nuovo
> **S30-ABSENT** (3 esecuzioni); suite **4710 test, OK (skipped=7)**, fotografia **989 esecuzioni** (986 identiche + 3 nuove); le **voci 24, 25, 26 e 27 di §9.6 sono ora CHIUSE**
> (v. «Aggiornamento 2026-10-29» più sotto). *Il resto di questa intestazione descrive lo stato a `dcedc541`, conservato per riferimento:*
>
> **Stato a `dcedc541` (2026-10-20).** Il manuale descriveva il motore a quel commit, cioè dopo le fasi
> F0-F7 del piano di implementazione della Missione (`Analysis/Document/Piano_Implementazione_Missione.md`) e i passi
> G1-G5 del modello di bingo: la fase F4 (F4a regola A, F4b la missione è l'unità d'ingaggio, F4b+ dominio di
> coordinamento, F4b++ difesa di salva per dominio, F4c postura continua), la fase F5 (presenza fuori dalla rotta,
> `grounded` nel tempo, attese WAIT, ETA bloccate, TOT per missione), la fase F6 (carburante per tratto e nel tempo, criteri
> di fine attività e stato di missione, postura `destroyed`, bingo e rientro), i passi G1-G5 (riserva di disimpegno, soglia e
> albero di decisione, consumo in ingaggio, episodi d'ingaggio, ri-pianificazione, uscita di scena, scenari S26-S27) e, **dal
> 2026-10-18/20, la fase F7**: F7a (regole d'ingaggio di missione — bersaglio designato, ROE, armi designate, politica d'armi per
> tipo di missione — con lo scenario S28) e F7b (fuoco su posizione, nuovo modulo `Logic/Area_Fire.py`, terzo tipo di evento di
> sessione, scenario S29). Restano **da fare** le fasi **F8** (sessione e campagna: validatore di sessione, prontezza,
> posizione persistente) e **F9** (documentazione: questo stesso aggiornamento ne è parte), più il **F6-B3** (S24-GLIDE
> dichiara ancora `bingo=False`). Il loro stato è in §9.5. Tutto ciò che il capitolo elenca come "limite" va letto rispetto a
> quel commit. Dall'aggiornamento a `a784a9e7` sono **superati**: «il filtro per tipo di missione/bersaglio (ROE) non esiste»
> (decisione A4, ora F7a), «`ifv_only`/`maverick_only_fire_control` come stand-in di test» (sostituiti dalle regole di missione
> in S19AD), «la salva su area/il bersaglio di posizione stimata non è rappresentabile» (ora il fuoco su posizione della F7b, per
> terra e mare), «`target_destroyed` su `GROUP` solo intero» (ora ristretto da `Target.asset_ids`); sono **nuovi** quelli delle
> sezioni «Regole d'ingaggio di missione (F7a)» e «Fuoco su posizione (F7b)» più sotto. Dall'aggiornamento a `84a47670` erano
> superati: «nessuna presenza prima della partenza né dopo la fine», «nessun `WAIT`», «esito di missione di prima forma /
> nessun `ABORTED`», «`grounded` per tutta la sessione», «la postura non è nell'esito», «un solo `FuelEvent` per asset, nessun
> consumo nel tempo, nessun bingo», «carburante esaurito a metà rotta: l'asset non viene fermato», «re-scheduling dopo un cambio
> di rotta: non esiste» (a livello di sessione) e «il TOT comune dell'Operazione»; nuovi quelli della sezione «Limiti introdotti
> dalle fasi F5, F6 e G1-G5». (Dall'aggiornamento a `533cd1f5` erano già superati «l'unità d'ingaggio è ancora il blocco», «il
> `mission_id` non entra nell'RNG» e «nessuna condivisione dei rilevamenti fra missioni».)

## 9.1 Limiti noti (dichiarati nel codice, non difetti nascosti)

Raccolti dai "Cosa NON fa" dei singoli moduli, già citati nei capitoli precedenti; qui riuniti
per avere un solo punto di riferimento.

### Selezione dell'arma dai registri — fatta (2026-09-24), estesa al cannone di bordo (2026-09-26) e alla gittata delle bombe (2026-09-27)

Aggiornamento rispetto alla stesura iniziale di questo manuale: `fire_control` resta sempre
**iniettata** dal chiamante (`Logic/Engagement_Resolver.py:25-31`, il contratto non è cambiato,
esteso solo per accettare anche una sequenza di opzioni, v. sotto), ma esiste ora
un'implementazione che seleziona davvero l'arma dai registri
(`Logic/Fire_Control.make_registry_fire_control`, capitolo 4, §4.16), consultando
`Ground_Weapon_Data`/`Ship_Weapon_Data`/il loadout assegnato dell'aereo invece di una tabella di
ruoli. Dal 2026-09-26 (decisione A5) non seleziona più solo l'arma a Pk massima: restituisce
**tutte** le armi adatte in ordine di preferenza Pk/costo (`rank_weapons`, capitolo 4, §4.16), e
il risolutore prova le opzioni in ordine, sparando con la prima che ha ancora scorta (v. sotto).
Resta da fare, dichiarato nel modulo stesso (`Logic/Fire_Control.py:191-193`): la modulazione
della Pk con la posizione nell'inviluppo (distanza, aspetto) — i valori restano quelli di
template, indipendenti da dove avviene realmente il tiro nella finestra. (Fino a `a784a9e7` si aggiungeva: «il filtro per
tipo di missione/bersaglio (ROE) non esiste, decisione A4 rimandata»: **superato dalla F7a**, v. oltre.) **Aggiornamento a `533cd1f5`**: l'entità
`Mission` ora esiste (fase F1, capitolo 2 §2.6) e attraversa la porta di sessione (F3), ma **né il
risolutore né la `fire_control` la consultano**: il filtro delle armi per tipo di missione, ruolo
dell'asset e categoria d'arma è la fase F7 — un caccia intercettore sceglierebbe oggi le stesse armi in
missione CAP o in missione strike. Gli scenari lo simulano con stand-in di test (`ifv_only`,
`maverick_only_fire_control` di S19AD, capitolo 8 §8.6). **Aggiornamento a `84a47670`**: la `Mission` è anche la
forza d'ingaggio (F4b), ma il risolutore ne legge solo l'identità e gli asset (capitolo 4 §4.27): niente tipo di
missione, ruoli, bersaglio o regole; resta valido tutto quanto scritto qui sopra. **Aggiornamento a `dcedc541` (F7a)**: il filtro
c'è, in due strati — la politica d'armi per tipo di missione come *involucro* della `fire_control`
(`Fire_Control.restrict_by_policy`, capitolo 4 §4.33) e le regole di bersaglio nel risolutore (`TargetRules`, §4.32), che
continua a **non leggere la `Mission`**; i due stand-in di S19AD sono stati sostituiti dalle regole di missione (capitolo 8
§8.6). Restano valide le altre voci: modulazione della Pk con la posizione nell'inviluppo, terra e mare senza vincoli d'arma.

**Risolto rispetto alla stesura precedente di questo manuale — il cannone di bordo è ora candidato**
(decisione A2, 2026-09-26, commit `8bd69727`, v. capitolo 4 §4.16bis): campo `gun` di
`Aircraft_Data` (37 modelli) più `get_aircraft_gun_rounds` per la ripartizione proporzionale di un
armamento misto, propria voce di scorta e candidatura in `_candidate_weapons`. Il filtro per tipo di missione (A4) è
dalla F7a l'involucro `restrict_by_policy` (che toglie per esempio il cannone a un CAP contro il suolo, capitolo 4 §4.16bis); l'AJ/ASJ 37 Viggen resta senza `gun` per un'anomalia
dei dati (`gun_rounds` nel loadout ma nessun cannone interno proprio nel registro per quella
variante — v. capitolo 4 §4.16bis).

**Risolto in parte rispetto alla stesura precedente — le bombe hanno ora gittata e tempo di caduta
reali** (decisione B6, 2026-09-27, commit `6754bf1c`, v. capitolo 4 §4.20): per le 29 bombe su 32
con dati di rilascio (`AIR_WEAPONS['BOMBS'][...]['release']`, commit `4ddbb089`), `shot_spec_for`
non produce più `max_range = None` contro un bersaglio di superficie, ma la gittata obliqua e il
tempo di caduta dalla balistica di `Logic/Weapon_Delivery.bomb_engagement_estimate`, alla quota
tiratore−bersaglio e alla velocità `attack` del loadout. **Risolto il 2026-09-28 (decisione D4)**: le tre
KGBU-2AO/2PTAB/96r senza dati di rilascio erano un dispenser KMGU-2 mal identificato; ora `KMGU-2AO` e
`KMGU-2PTAB` hanno dati di rilascio (KGBU-96r è eliminata) e, dopo l'aggiunta di 23 bombe DCS
(`0df5ddf9`), **tutte le 54 bombe** del registro hanno il campo `release` (capitolo 7 §7.12): nessuna bomba
produce più `max_range = None` per mancanza di dato. Restano, dichiarati nel modulo `Weapon_Delivery` (v. capitolo 7,
§7.9): la geometria della picchiata/cabrata non entra nel tratto valutato per la gittata (solo
nella balistica); la sfera di portata del DES non ha distanza minima; quota e velocità fuori dalla
finestra di rilascio sono portate (clampate) al bordo ammesso invece di far fallire il tiro, come
fa l'IA di DCS. Negli scenari di validazione (capitolo 8) il ruolo di `fire_control` è ancora
coperto anche da `Scenario_Fixtures.make_fire_control`, dichiarato esplicitamente come tabella di
ruoli non calibrata, per gli scenari che non hanno bisogno di una selezione reale dai registri.

### Scorta munizioni indifferenziata per arma — **risolta** (2026-09-26, decisione A1/A3, commit `1d0c1127`)

Aggiornamento rispetto alla stesura iniziale di questo manuale: fino a questa data la scorta di
un asset era **un contatore scalare aggregato** (`Mobile.ammunition`, decisione R3 del
2026-09-23) che sommava armi eterogenee — bombe, missili, colpi di cannone — in un solo intero.
La fire control sceglieva un'arma specifica per nome, ma il risolutore consumava sempre lo stesso
scalare aggregato, **indipendentemente** da quale arma avesse davvero sparato: un A-10 con 4
Maverick reali a bordo ne lanciava 642 nella simulazione, pagati dai colpi del cannone nello
stesso contatore; un BMP-2 con 4 missili Konkurs poteva lanciarne 252. Non era un limite
dichiarato nella stesura iniziale di questo manuale (il capitolo 4, §4.4, descriveva
semplicemente il contatore aggregato come lo stato dell'epoca), ma un difetto di modello
verificato e corretto (`Analysis/Document/Proposta_Munizioni_Compatibili_e_Rotte_Attacco.md §1`).

**Risoluzione**: la scorta **per modello d'arma** (`Mobile._stores`, nuovo modulo
`Asset/Weapon_Stores.py`) è ora lo stato primario; `ammunition`/`interceptor_stock` sono viste
calcolate su di essa; `Fire_Control` dichiara l'arma in ogni `ShotSpec.weapon` e il risolutore
consuma la voce di quell'arma, non più l'aggregato (v. capitolo 4, §4.19, e capitolo 7, §7.6, per
il dettaglio completo). La regola del "SAM puro" (`interceptor_shares_ammunition`) non serve più
ed è stata eliminata: la condivisione fra fuoco offensivo e intercettazione sulla stessa voce di
scorta è ora per costruzione, per qualunque asset con armi AD modellate per arma.

**Limiti noti che RESTANO, non corretti da questo lavoro**:

- Il **cannone di bordo** degli aerei — risolto separatamente il 2026-09-26 (decisione A2, commit
  `8bd69727`, v. sopra e capitolo 4 §4.16bis): ha ora una propria voce di scorta ed è candidato
  della fire control.
- ~~Il **filtro per tipo di missione/bersaglio** (ROE) non esiste (decisione A4 rimandata alla fase F7)~~ — **superato dalla F7a**
  (`9f87a3ad`, 2026-10-18): la politica d'armi per tipo di missione è un involucro della fire control (capitolo 4 §4.33) e le regole di
  bersaglio (ROE, bersaglio e armi designate) sono lette dal risolutore (§4.32); restano i limiti della sezione «Regole d'ingaggio di
  missione (F7a)» più sotto. L'ordine di preferenza delle armi (v. §4.16) non cambia: l'involucro lo filtra soltanto.
- La **scelta dell'arma precede il controllo di portata** (v. capitolo 4, §4.17): il risolutore
  fissa prima la prima opzione della fire control che ha ancora scorta, e solo su quella applica
  il controllo di portata (§4.17). Se l'opzione preferita ha scorta ma è fuori portata, il
  candidato è rimandato o esaurito **anche se** un'opzione meno preferita della stessa
  `fire_control` sarebbe già in portata — il tiratore non "scende" alla seconda opzione per
  motivi di portata, solo per motivi di scorta esaurita. Non corretto: richiederebbe che la
  scelta dell'arma conoscesse la geometria della finestra prima di essere fissata.
- La **taratura della formula Pk/costo** (`WEAPON_COST_EXPONENT = 0.5`, decisione A5) resta una
  stima di principio confermata dall'utente, non un valore calibrato — v. capitolo 4, §4.16.

### Fog-of-war reale — collegato al rilevamento (2026-09-25) come fabbrica del fattore, non di default (precisazione 2026-11-20), "debole", e con un bug a monte

Aggiornamento rispetto alla stesura iniziale: il fog-of-war informativo di livello C2
(`Context/Region`/`Logic/Tactical_Analysis`, `recon_cp_snapshot`, `use_recon`, la policy "non
visto → priorità bassa" di `feedback_no_visibility_low_priority`) **è ora collegato** al
rilevamento del motore, tramite `region_recon_detection_factor` (capitolo 4, §4.18): la stessa
istantanea di ricognizione che alimenta le priorità di targeting (`build_recon_cp_snapshot`) è
usata anche per costruire il `detection_factor` iniettato in `resolve_engagement`. Le due nozioni
di "visibilità" — geometrica (nel raggio di un sensore, ciò che `Contact_Scheduler` calcola) e
informativa (confermata dal C2) — sono quindi collegate per la Pd, restando comunque due
meccanismi distinti (l'informativa non decide *se* un sensore rileva, solo *quanto* è probabile
che lo faccia). **Precisazione del 2026-11-20 (verificata sul codice a `fd2af921`): «collegato» significa che la fabbrica esiste e che il motore accetta il fattore, non che una sessione lo usi.** `run_session(detection_factor=None)` (`Session_Simulator.py:2197`) lo inoltra com'è a `resolve_engagement` (`:2807`) e, con `None`, il risolutore non applica nessun fattore ambientale (`Engagement_Resolver.py:2361`: il fattore resta 1,0, salvo la permanenza D-5). **Nessun codice di produzione costruisce o passa un fattore**: `meteo_detection_factor`, `weather_detection_factor_fn`, `recon_detection_factor_fn`, `region_recon_detection_factor` e `combine_detection_factors` sono chiamati solo dai test e dagli scenari (ricerca `grep` sull'albero `Code/`, escluso `Test/`: ne restano le sole definizioni nel risolutore e un cenno nel docstring di `Mission_Adapter.py:115`); il conduttore di campagna inoltra soltanto i `**run_kwargs` del chiamante (`Session_Campaign.py:147`). Quindi **meteo e nebbia di guerra non sono collegati di default**: chi non li passa esplicitamente ottiene il comportamento di prima (§4.18 lo dice per il risolutore; qui si precisa per le sessioni). Un fattore di ricognizione **calcolato** dalla `Region` e passato alla sessione dal chiamante è provato dagli scenari (S9R, capitolo 8).

**Limite noto, dichiarato, non corretto — la nebbia è "debole"**: `Block.get_recognition_report`
produce sempre un report con `block_id` per **ogni** `Military` nemica selezionata nella regione
(`Block/Block.py:504-521`: `block_id` non è condizionato da `report_item_probability`, a
differenza di `position`/`dimension`/`efficiency`, che possono risultare `None`). Di conseguenza
`unseen` (bersaglio "non visto") oggi scatta **solo per condizioni strutturali** — blocco fuori
regione, non `Military`, categoria non mappata da `Context.MILITARY_CATEGORY_TO_FORCE`, o asset
bersaglio senza blocco — non per un criterio più stringente come `position is None` nel report
stesso. È una scelta **deliberata** per restare fedele alla ricetta già esistente di
`Region.update_military_priorities` (stessa istantanea, stesso significato di "visto"), non un
bug: ma il risultato è che la nebbia di guerra copre oggi meno casi di quanto il nome
suggerirebbe. Un criterio più stringente è un'estensione futura (v. §9.3).

**Bug trovato durante l'implementazione (2026-09-25), non corretto**:
`Region.get_blocks_by_criteria(category='Military')` (`Context/Region.py:291-301`) scarta
`Military` **reali** la cui `category` non è esattamente la stringa `'Military'` — comune nelle
fixture di test che non la impostano esplicitamente (default `''`). La causa è la struttura
`if`/`elif`/`elif`/`elif`: la prima condizione (`category == 'Military' and not
isinstance(block, Military)`) è pensata per "lasciare passare" una vera `Military` quando è
**falsa**, ma essendo un `elif` e non un `else` indipendente, Python valuta comunque l'ultimo
ramo della catena (`elif block.category != category: continue`) anche quando il blocco È una
`Military` — e lo scarta se il suo attributo `category` non vale letteralmente `'Military'`.
Impatta ogni chiamante che filtra per `category='Military'`, **incluse** `side_recon_efficiency`
(§4.18) e `Region.get_recon_reports` — quindi potenzialmente sia la nebbia di guerra sia
`update_military_priorities` (già esistente, non introdotto da questo lavoro). Non corretto:
tocca chiamanti esistenti al di fuori del perimetro di questo lavoro, da decidere a parte (v.
memoria di progetto `project_session_2026_09_25_summary.md`).

### Re-scheduling delle finestre di contatto dopo un cambio di rotta — fatto dal G4b a livello di sessione, non nel risolutore

Se un asset cambia rotta durante una finestra di contatto già calcolata dallo scheduler, la finestra va invalidata e
ricalcolata. **Dentro `resolve_engagement` questo meccanismo non esiste ancora**, e il docstring del risolutore lo dice
(`Logic/Engagement_Resolver.py:461-464`, R4 seconda parte: «il nuovo instradamento e il ricalcolo delle finestre di contatto
non li fa questo modulo: dal G4b li fa la sessione»): una forza che si disingaggia è **solo segnalata** nell'esito della run (`ForceOutcome.outcome =
DISENGAGED`). **Dal G4b lo fa però l'orchestratore, fra un episodio e il successivo** (capitolo 6 §6.20): gli aerei di
missione interessati sono ri-pianificati (bingo, esaurimento in ingaggio, rientro forzato dopo il disingaggio, uscita di
scena), i loro tratti sono sostituiti e i contatti non ancora risolti sono ricalcolati con `schedule_contacts(only_assets=)`.
Resta **non fatto** per le forze **terrestri e navali** che si disingaggiano (restano passive sulla rotta, G4a), per un
cambio di rotta *durante* un episodio (la decisione è alla fine dell'episodio) e per le condizioni su eventi
(`Activation.ON_EVENT`). V. §9.2 per la divergenza fra questo comportamento e il testo originale della decisione.

### La Pd non distingue radar da ottico

`weather_detection_factor` applica un fattore di degradazione **unico** a qualunque sensore
abbia prodotto la portata della finestra di contatto, perché la finestra stessa non porta
l'informazione "quale sensore" (`Logic/Engagement_Resolver.py:563-575`, commento e costanti `NIGHT_DETECTION_FACTOR` e `ADVERSE_WEATHER_DETECTION_FACTOR`; `:1375-1422`, `weather_detection_factor`). Un radar non dovrebbe
subire la stessa degradazione notturna di un sensore ottico, ma oggi la subisce comunque, con un
compromesso pesato verso il radar. La discriminazione per tipo di sensore richiede che la
finestra di contatto porti anche il sensore che l'ha prodotta — un cambiamento nello strato 1.
**Dal 2026-11-04 il limite pesa di più per il visivo**: ZSU-57-2 e M163-VADS hanno **solo** il sensore `visual` (capitolo 3 §3.5) e di notte la loro portata di 6 km subisce il fattore unico 0,7, pesato verso il radar, mentre le fonti del dato dicono «tiro notturno
impraticabile» (ZSU) e «solo tempo sereno» (entrambi): il visivo di notte è sovrastimato (v. «Limiti dei sensori EWR e visivo», più sotto).

### Altri limiti dichiarati, minori

- **Ripartizione del fuoco**: round-robin locale per tiratore, sul **dominio di coordinamento** dalla F4b+
  (`_schedule_next`,
  `Logic/Engagement_Resolver.py:2727-2925`), non un'assegnazione ottima arma-bersaglio (nessun
  WTA, nessun peso per valore del bersaglio; la Pk della coppia entra solo nella saturazione della
  dottrina di tiro, §4.25). Dal 2026-09-28/29 il round-robin è preceduto dalla priorità ai lanciatori
  (L2/L3, §4.24) e dal filtro dei bersagli bloccati (§4.25).
- **`salvo_window` di default 0.0**: solo impatti simultanei formano un evento-salva; la finestra
  giusta per raggruppare impatti ravvicinati è un punto aperto di modello, da decidere con la
  taratura (`Logic/Engagement_Resolver.py:4301`, `:4351-4353`).
- **Nessun movimento fisico fra sessioni**: `run_session` non aggiorna `asset.position` a fine
  rotta; una campagna che concatena sessioni vede le forze ripartire dalle posizioni iniziali a
  ogni sessione, a meno che il chiamante non aggiorni le posizioni da sé
  (`Test/Test_Session_Validation.py:281-287`, v. capitolo 8, §8.3).
- ~~**Carburante esaurito a metà rotta**: l'asset non viene fermato sulla rotta~~ — **superato dalla F6-A**: i tratti sono
  troncati al punto di esaurimento e l'asset si ferma, plana o è perso (capitolo 6 §6.17); dal G4b il punto è ricalcolato
  anche dopo un consumo in ingaggio (capitolo 6 §6.20). Resta il limite del vincolo calcolato a monte alla crociera per i
  consumi che il motore non modella (il regime `'max'` di terra/mare coincide con la crociera).
- **`calcFightResult` (fallback aggregato a rapporto di forze) resta invariato**: nessuna delle 7
  fasi lo ha toccato, per scelta esplicita (wiki `decisions/soglie-disingaggio-e-attrito-aggregato`
  §P2); se mai verrà riscritto, il bersaglio dichiarato è una forma eterogenea a matrice di
  letalità incrociata con coefficienti solo da ATCAL interno, mai da tabelle a mano.
- **Sensori 'ground' assenti nei registri** per carri, corazzati, artiglieria semovente, AAA, EWR e per le
  navi (v. capitolo 8, §8.1) (*corretto il 2026-11-20; la frase originale, «nessun sensore `ground` per carri,
  corazzati, artiglieria e per le navi», taceva le eccezioni*): dei **79 veicoli** dei registri solo **4**
  dichiarano un sensore in modo `ground`, tutti `SAM_Small` con un TVD (Strela-1-9P31 8 km, MIM-72G Chaparral
  10 km, 9K35 Strela-10 10 km, M6 Linebacker 12 km di `acquisition_range`: `Asset/Vehicle_Data.py:4070`,
  `:4135`, `:4262`, `:4456`); le **23 navi** hanno `'ground': (False, {})` (nessuna capacità) ma il radar in modo `sea` (23 su 23).
  Senza un'iniezione esplicita, due forze terrestri non si vedono quindi mai (salvo quei 4 SAM, che vedono un
  bersaglio di terra solo a 8-12 km). Non è un bug del motore, è un dato mancante nei registri d'arma che nessun
  chiamante di produzione compensa ancora.
- **Nessun rifornimento nel motore**: né di munizioni né di carburante. È dichiarato materia del
  ciclo di campagna in entrambi i moduli (`Logic/Fuel_Model.py:49`, `:132-133`, wiki
  `decisions/risolutore-ingaggio-salva-fase4` §R3).

### Limiti introdotti o resi evidenti dalle estensioni del 2026-09-28/30 (commit `72c7f7c8`...`a500fdf3`)

**Soglia di rottura stocastica** (capitolo 4 §4.7, §4.21; `Proposta_Soglia_Rottura_Stocastica.md` §8):

- **Coefficienti dichiarati, non tarati**: `erosion = 0.30` è una stima di partenza; dispersione, pesi di
  morale, rapporto di forze, fuoco senza risposta, postura e `shock_min_losses` sono stime senza fonte
  (`Context/Doctrine.py:115-127`), da ricalibrare con ATCAL. I tre lati hanno gli stessi valori.
- **Rottura parziale non modellata**: il disingaggio resta per **forza intera** (decisione P1): una parte
  della forza non può cedere mentre l'altra resiste. Nessun contagio fra forze dello stesso lato né legame C2
  (Fase 0 della gerarchia C2, mai toccata).
- **Il morale non è alimentato**: il risolutore lo riceve come ingresso (`morale_for`); `Block.morale`
  (`Block/Block.py:434-449`) vale `0.0` quando manca il dato e nessun modulo registra gli esiti delle
  missioni. **Nessun chiamante di produzione** passa `morale_for` né `enemy_estimate_for` a `run_session`:
  oggi il fattore di morale è sempre neutro e la stima a priori sempre assente (decisione D9: correggere
  `Block.morale` più avanti).
- **Minaccia percepita sulla scorta di dotazione**: un SAM che ha sparato tutto continua a pesare come se
  fosse carico (decisione dell'utente, 2026-09-29): chi osserva non conosce la scorta residua.
- **Fuoco senza risposta** conta solo la percezione del tiratore, non la capacità di ingaggiarlo; **un
  aereo rileva un SAM con un proprio sensore verso terra (35 modelli su 65) o lo percepisce con l'RWR** (*corretto il 2026-11-20; la
  frase originale, «senza RWR un aereo non percepisce mai i SAM (nessun sensore in modo `ground` nei registri
  aerei)», era falsa*): un SAM è un bersaglio in modo `ground` (`DETECTION_MODE_BY_CLASS['Vehicle']`,
  `Logic/Contact_Scheduler.py:104-109`; `mutual_detection_ranges`, `:1083` e `:1096`) e `Mobile.detection_range`
  (`Asset/Mobile.py:1592`) dà all'aereo il massimo fra i suoi sensori con capacità `ground`: **35 dei 65 modelli
  d'aereo** dei registri hanno un radar (27) o un TVD (24) con `acquisition_range` in modo `ground` (per esempio
  l'F-16C Block 52d: radar 55 km, TVD 95 km); gli altri 30 non hanno un sensore proprio che veda un SAM (resta loro
  l'RWR, capitolo 4 §4.23).

**E(N) e pesi di minaccia** (capitolo 4 §4.22): bersaglio di riferimento fisso (`Aircraft_Attacker` med),
velocità 200 m/s e attraversamento lungo il diametro sono stime dichiarate; `EFFICACY_CORRECTIONS` è vuota;
il peso di superficie è binario (1 o 0, SAM puri a 0) e quello aereo dei caccia è fisso a 1.

**RWR e classi** (capitolo 4 §4.23, capitolo 7 §7.10): settori, `ewr` e `confidence` sono nei dati ma non
consumati da nessun codice (rimandati a rotte/evasione e a un SEAD); la classe RWR pesa con la **media** del
catalogo (può sottostimare); `run_session` non inoltra `rwr_catalogue`; il catalogo di default è l'intero
registro, non l'inventario del nemico (serve la corrispondenza lato → paesi).

**Difesa dai missili A6** (capitolo 4 §4.24): il **legame C2 fra unità non è modellato** (ogni tiratore usa il
proprio profilo di reazione: una batteria integrata assegnerebbe più in fretta di unità indipendenti); Osa e
Stinger non sono intercettori (D-AM1, in attesa di una verifica in DCS di quali unità l'IA fa sparare contro
missili); la regola L1 valuta il **singolo** intercettore (Q1, resta); **dal 2026-11-25** i colpi lanciati da dentro la
zona **non** si intercettano più «mai» (Q2, sostituita): non si intercettano solo se il lanciatore, dentro la zona di una
arma `Anti_Missile` dell'intercettore, è già un suo bersaglio immediato (rilevato e a portata), v. la sezione «Regola L1
rivista» più sotto; il lanciatore deve essere già rilevato dal tiratore per L2/L3 (Q5).

**Dottrina di tiro** (capitolo 4 §4.25): le intercettazioni possibili sono ignorate nella stima di copertura
(stima ottimistica); il tetto "due missili" conta solo i colpi **in volo** dello stesso tiratore; i valori
0.9 e 2 sono stime dichiarate (0.9 scelto dall'utente); la regola è greedy locale, non un'assegnazione ottima.

**R-INT** (capitolo 4 §4.26): tempo di volo dell'intercettore trascurato, RCS del colpo non modellata,
traiettoria rettilinea, rilevamento per asset e non per forza (tutte semplificazioni ottimistiche per la
difesa, dichiarate nella proposta §4).

### Bersagli intercettabili dalle difese aeree (BI, 2026-11-07/08: commit `61df9437`, `0f275d55`, `8ac1b0f7`)

Capitolo 4 §4.24 («Regola BI»). Dichiarati da `Proposta_Bersagli_Intercettabili_Difesa_Aerea.md` §7-§8 e da `Proposta_Dati_Bersagli_Intercettabili.md`; qui verificati sul codice il 2026-11-10 dove si può (**righe riverificate il 2026-11-13 a `a389cadb`**, spostate dalla VA e dalla FP), e segnati come **non verificati** dove dipendono da fonti esterne o da misure già fatte dalla Proposta.

- **La regola è sempre attiva, senza interruttore (dal 2026-12-03).** **Una difesa aerea ferma solo i colpi che il suo
  dominio, terrestre o navale, può considerare bersagli** (`_admissible`, `Logic/Engagement_Resolver.py:3709-3715` a `a9b0d30a`).
  Maverick, ARM, ATGM e bombe guidate non sono bersagli delle difese terrestri (un Tor non ferma i Maverick, come in S19AD
  `tor_rear`); i navali fermano gli antinave e i missili `ad_detectable`; cruise e balistici sono bersagli di entrambi i domini;
  le armi `test:*` sono fuori dal filtro (BI-8 (a)). Non esiste più un modo di spegnerla: la regola dell'utente del 2026-09-28
  sui «bersagli legittimi» (capitolo 4 §4.24) è **ristretta** in ogni sessione con armi dei registri. **Storia**: dal
  2026-11-08 al 2026-12-01 la regola era dietro l'interruttore `BI_AD_TARGET_RULE`, `False` di default (nessun codice di
  produzione lo accendeva; lo fissavano i test con `patch.object`); spento, ogni missile e ogni bomba guidata era un bersaglio
  per ogni intercettore `Anti_Missile`, salvo L1 e R-INT. L'accensione (decisione dell'utente del 2026-12-01 dopo la sonda
  `Rapporti/BI_Esecuzioni_Cambiate.md`, `b03e611e`, merge `b7a76cb2`) cambiò **7 esecuzioni** della fotografia (le sei
  `S19AD/S19-0..5/tor_rear` della sonda B-1 del blocco 2, **più** `S19AD/S19-4/tor_forward_ifv_only`, cambiata in realtà per
  effetto della L1 rivista), assorbite dalla fotografia nuova `1b1d8251`. L'**eliminazione** dell'interruttore (decisione
  Q-BP-1 = A, `Proposta_BI_Pulizia_Interruttore.md`: lo stato spento era una soluzione superata; codice `a9b0d30a`, merge
  `93d0967b`, 2026-12-03) non ha cambiato nessuna esecuzione e ha tolto le varianti `_off` di S35 (16 `MISSING`, fotografia
  nuova da 1203, `402da00b`) e i test a BI spenta (`TestS19AdTargetRule`). Lo stato spento si riproduce solo dalla storia git.
- **Classificazione armi → classe: STIMATA [S], non tarata.** Le 52 voci dei `MISSILES_ASM` (44 aerei, 8 navali) hanno
  `munition_class` e `ad_detectable` scritti con il commento `# STIMA [S]` e la fonte (fonti aperte, con livello di
  confidenza, in `Proposta_Dati_Bersagli_Intercettabili.md`): **32 `True` e 20 `False`** (conteggio eseguendo i registri il
  2026-11-10). Un errore di classe sposta interi scenari: un Kh-59 `tactical` invece di `cruise` cambierebbe `land_cruise` di
  S35. Il **Mistral**, un MANPADS aria-aria presente fra gli `MISSILES_ASM` aerei, resta `tactical` con flag `False`
  (anomalia del registro, decisione D2 (a) della Proposta dati); il **Kh-22N** resta `anti_ship` (D3.1 (a)). Sei voci in
  **zona grigia** sono state approvate dall'utente una per una (AGM-88, Kh-25MP, Kh-25MPU, RB-05A, RB-05E `False`;
  Kormoran, 340 mm contro i 343 mm dell'ancora, `True`). Il **default di classe** `AD_DETECTABLE_DEFAULT`
  (`Logic/Fire_Control.py:302`) è una **stima [S]** (BI-7) ma sui registri veri **non è mai usato**: tutte le 52 voci
  dichiarano il flag. Il **metro del Maverick** (diametro ≤ 304,8 mm **e** massa ≤ 304 kg → `False`; diametro ≥ 343 mm **e**
  massa ≥ 515,25 kg → `True`; lunghezza esclusa) è una scelta di progetto [S], verificata solo da un test dei dati: **8 voci
  non hanno la coppia diametro-massa** (RB-05E, RB-75T, 9M120-F, Kh-65, Kh-555, KD-63B, KD-20, YJ-18, lette nei registri il
  2026-11-10) e sfuggono al controllo di coerenza.
- **Nessun missile balistico a registro, nessun cruise lanciato da terra.** La parte «balistici» della regola
  (`AD_TARGET_DOMAINS['ballistic']`, `Logic/Fire_Control.py:299`) è scritta ma **non è provabile in sessione** finché i
  registri non avranno un'arma di quella classe.
- **Dimensione binaria, nessuna RCS.** Il criterio di dimensione è un **flag** `ad_detectable` (`True`/`False`) per voce, non
  una soglia: il motore non legge né `diameter_mm` né `mass_kg` (nessuna occorrenza fuori dai registri e dai test, ricerca del
  2026-11-10), che sono dati di supporto. **Nessun registro ha un campo RCS** e nessuna è stata trovata per le 52 voci. Ne
  discende che **R-INT** (capitolo 4 §4.26) continua a vedere ogni colpo ammesso come un aereo (stesso raggio di scoperta,
  RCS non modellata): stima ottimistica per la difesa, come già dichiarato sopra per R-INT. Un'estensione futura sarebbe scalare
  il raggio di scoperta del colpo con l'RCS (`Proposta_Intercettazione_Reazione.md`, decisione Q2 del 2026-09-30).
- **Il criterio di dimensione vale solo per le difese navali (decisione BI-12 (a), scelta di progetto [S], incoerenza I-1
  accettata dall'utente il 2026-11-07).** Per le difese terrestri contano solo le classi `cruise` e `ballistic`
  (`AD_SIZE_GATED_NAVAL` = `anti_ship`, `arm`, `tactical`, solo dominio navale: `Logic/Fire_Control.py:300`, commento a
  `:293-297`). Quindi **Kh-29L/T/TE e Kh-58** (e ogni missile `tactical` o `arm`) **non sono mai bersagli delle difese
  terrestri**, anche se di taglia simile al **Kh-59**, che lo è invece perché `cruise` (decisione BI-2): lo stesso missile
  può risultare «visibile» a una nave (flag `True`) e «invisibile» a un Buk. Il registro dà infatti `ad_detectable` `True` a
  Kh-29L, Kh-29T, Kh-29TE e Kh-58 (lette nei registri il 2026-11-10; anche Kh-31P). L'alternativa (BI-12 (b): dimensione
  anche per le terrestri, una riga in `intercept_domains_for`) è stata scartata dall'utente.
- **Armi non a registro e bersagli a tabella.** Una `ShotSpec` senza `intercept_domains` (armi `test:*` di `SHOTS`, o una
  classe di munizione non classificabile) non ha vincoli (decisione BI-8): gli scenari a tabella non vedono mai la regola
  (S2, S6, S11, S16 non cambiarono con l'accensione del 2026-12-01 né con l'eliminazione dell'interruttore).
- **Dominio dell'intercettore, non del bersaglio (BI-5).** `_ad_domain` (`Logic/Engagement_Resolver.py:3702-3707` a `a9b0d30a`) classifica
  per classe dell'intercettore (`Ship` → navale, ogni altro → terrestre): nella **difesa di dominio mista** (una nave che
  difende truppe a terra, un Tor che difende un trasporto navale in porto) conta chi intercetta, non che cosa è attaccato.
- **`capacity` non è filtrata per dominio.** Il conteggio `SalvoResolution.interceptable_rounds` esclude
  le salve a domini dichiarati e vuoti (`:3903-3906` a `a9b0d30a`), ma `capacity` (tetto di Hughes, capitolo 4 §4.5) resta la somma delle disponibilità di
  **tutti** gli intercettori del dominio, anche di quelli che non possono fermare quel colpo.
- **Tempo di volo dei cruise a lungo raggio** (limite **precedente**, reso più visibile dalla regola): `time_of_flight` =
  `ENGAGEMENT_RANGE_FRACTION` (0,5, stima) × portata / velocità (`Logic/Fire_Control.py:238`, `:853`) dà per Kh-55 e Kh-101
  circa 5200 e 11000 s (calcolo dai valori di registro, non eseguito tramite `shot_spec_for`: portata 2500 e 5500 km, velocità 240 e 250 m/s); la Proposta
  dice che R-INT li vede sempre «in tempo» (**non riverificato qui**). Per questo S35 usa il Kh-59 (portata 90 km).
- **S35 dipende ancora da L1, ma per una ragione diversa** (riscritto il 2026-11-25; la regola «prima» non esiste più nel codice). *Prima* (regola del 2026-09-28,
  `Proposta_Regole_Allocazione_SAM.md` §7.7, Q2: i colpi lanciati dentro il V_I dell'intercettore non si intercettano mai) le
  varianti navali funzionavano solo perché la **Rezky** ha un V_I di 12 km, minore della distanza di lancio (con l'Arleigh
  Burke, V_I di 240 km, L1 vietava ogni intercettazione di un lancio da aereo: decisione P-1), con un **margine stretto** in
  `naval_maverick` (nel seme `S35-ADTGT-2` il primo Maverick a circa 12,2 km dalla nave, circa 200 m fuori dal V_I: misura
  della Proposta di allora). *Ora* (regola rivista, la sola esistente dal 2026-11-25) la zona della Rezky è quella dell'**AK-630**, 4 km e
  fascia 0-3000 m (la sua unica arma `Anti_Missile`; i 12 km della SA-N-4 non contano): i Maverick partono a 7,1-14,7 km, nessuno
  dentro la zona e nessuno vicino al bordo (il più vicino a 1,78 volte il raggio, Proposta §1.5 L-2), quindi il **margine
  stretto è sparito**; il **Burke** (zona dell'SM-2, 240 km) sarebbe escluso solo per i lanciatori che vede e può già colpire
  (limite R-4, sotto), mentre i colpi di un lanciatore non visto diventano intercettabili: la scelta della Rezky al posto del
  Burke resta valida. Nelle 4 varianti attuali (`_on`) la L1 non cambia nulla: per i Maverick il filtro di classe viene prima
  di L1, gli AGM-84A e i Kh-59 partono fuori da ogni zona. *Storia:* fino al 2026-12-03 dalla L1 dipendevano le 4 varianti
  `naval_maverick_off` (a BI spenta), tolte con l'interruttore BI. Il caso L1 con armi ammesse dalla BI è ora in
  `TestS35L1UnseenLauncher` (sezione «Regola L1 rivista», sotto). Il sensore `sea` di 20
  km dell'A-10C (`DECLARED_SEA_RANGE_M`, `Test/Test_Session_Scenarios_S35.py:78`) è un **valore di test [S]**, non un dato del
  registro.
- **Commenti di testa dei registri superati — CORRETTI il 2026-11-14 (`dad7c66f`), verificato il 2026-11-19.** I commenti sopra `'MISSILES_ASM'` (`Asset/Aircraft_Weapon_Data.py:2115`,
  `Asset/Ship_Weapon_Data.py:1239`) dicevano che nessuno dei quattro campi «è ancora letto dal motore»: dal blocco 2 il
  motore legge `munition_class` e `ad_detectable` (`Logic/Fire_Control.py:766`, `:818`), non `diameter_mm` né `mass_kg`. Ora i
  commenti lo dicono (§9.6, voce 30).

### Regola L1 rivista (2026-11-24/25; interruttore `L1_IMMEDIATE_TARGET_RULE` acceso il 2026-11-25 ed eliminato il 2026-11-25)

Capitolo 4 §4.24 («Regola L1»). Dichiarata da `Proposta_Revisione_L1_Lanciatore_Bersaglio.md` (§1.5, §2, §4.2, §5, §5.1) e dal
rapporto `Rapporti/L1_Esecuzioni_Cambiate.md`; qui verificata sul codice del `bbaa61c1` (dopo la pulizia; `Engagement_Resolver.py` 4662 righe), e segnata come **non
verificata** dove dipende da misure già fatte dalla Proposta o dalla sonda. **Enunciato (decisione dell'utente, 2026-11-25):**
«Se il lanciatore spara da dentro la zona dell'arma e l'intercettore può già colpirlo, è un bersaglio: le sue salve non si
intercettano.»

- **Nessun interruttore (eliminato il 2026-11-25).** `L1_IMMEDIATE_TARGET_RULE` era un interruttore temporaneo di
  `Logic/Engagement_Resolver.py` (nato `False` il 2026-11-24, `True` dal 2026-11-25): spento riproduceva la regola del 2026-09-28
  (colpo intercettabile solo da fuori dal V_I di `Mobile.air_defense_volume`, nessuna condizione sul lanciatore). Il criterio di
  progetto sugli interruttori (si eliminano se lo stato precedente non è un'alternativa valida) e la fotografia nuova
  installata dall'utente (`79e500e9`) hanno portato alla pulizia (blocco 6 della Proposta di revisione, ripianificato in
  `Proposta_L1_Pulizia_Interruttore.md`): eliminati l'interruttore, `_may_intercept_volume`, `_interception_zone`, `zone_cache` e
  `_may_intercept_revised`, il cui corpo è entrato in `_may_intercept` (`:3727-3755` a `b7a76cb2`; `:3725-3753` a `bbaa61c1`, stesse chiamate nello stesso ordine). Il
  risolutore **non legge più** `Mobile.air_defense_volume`, che resta per il pianificatore di rotta, i blocchi e i riepiloghi
  (capitolo 7 §7.5). **Nessuna estrazione RNG, nessuna costante nuova.** Effetto della pulizia: **0 esecuzioni cambiate**
  (`IDENTICAL` su 1219), perché la regola rivista era già quella accesa.
- **Che cosa è e che cosa non è «bersaglio immediato».** Condizione (2) = rilevato dall'intercettore all'istante del lancio
  **e** ingaggiabile con un'arma con scorta e a portata (`_in_range_at`, scorta e portata, `:3308-3330`). **Non** si applicano gli
  altri filtri di `_schedule_next`: `not_before`, ROE dipendente dal tempo `_is_deferred`, fine attività, intercettore a terra,
  `exhausted`, stato del lanciatore dopo il lancio (capitolo 4 §4.24).
- **Stato della fotografia (sonda del blocco 4, `Rapporti/L1_Esecuzioni_Cambiate.md`).** All'accensione (`3bd4058b`) la
  fotografia da 1219 di allora (`a910dc15`) differiva in **6 esecuzioni** (1213 identiche, 0 `NEW`, 0 `MISSING`): `S16/S16-3`
  (intercettazioni 34 → 44; Red-Port `destroyed` → `held`), `S19AD/S19-4/tor_forward_ifv_only` (il Tor intercetta 2 colpi, 0 prima; 1
  BMP-2 distrutto in meno), `S35-ADTGT/S35-ADTGT-0..3/naval_maverick_off` (intercettazioni della Rezky 2 → 6, 2 → 6, 0 → 4, 2 → 4;
  Red-Navy `destroyed` → `held` in tutte e 4): **tutte con più intercettazioni e meno perdite per il difensore, nessuna
  peggiora**. Sono le stesse 6 di una sonda con L1 spenta del tutto (Proposta §1.5, L-2; il rapporto del blocco 4 dichiara di
  **non** aver ricontrollato l'identità dei valori riga per riga). **La fotografia nuova da 1219 è installata** (`79e500e9`,
  2026-11-25, dall'utente): il confronto dà `IDENTICAL` (1219) sia prima sia dopo la pulizia (`85c7b8cc`). Suite `Ran 4991` `OK`
  (rapporto dell'esecutore e messaggio del merge `bbaa61c1`; **non rieseguita** per questo aggiornamento). **Dal 2026-12-01
  la fotografia è stata la `1b1d8251`** (BI accesa: altre 7 esecuzioni `S19AD` cambiate, v. la sezione BI sopra) e **dal
  2026-12-03 è la `402da00b`** (1203 esecuzioni: tolte le 16 `_off` di S35, fra cui le 4 `naval_maverick_off` di questo
  elenco): l'elenco descrive la `79e500e9`. Con la BI accesa `S19AD/S19-4/tor_forward_ifv_only` torna a **non** avere intercettazioni del Tor
  (i Maverick di `cas1` non sono bersagli di una difesa terrestre).
- **Limite: nessuna delle 1219 esecuzioni fotografate esercita il ramo «bersaglio immediato dentro la zona = non si
  intercetta».** Su 414 coppie (intercettore, salva) valutate, la regola rivista **non ne esclude nessuna**: delle 14 che la
  regola del 2026-09-28 escludeva (sulla traiettoria della regola rivista: S16 6, S19AD 1, S35-ADTGT 7), 6 sono fuori zona e il
  lanciatore non è un bersaglio immediato, 1 è dentro la zona ma il lanciatore non era rilevato, 7 sono bersagli immediati ma fuori
  zona. La fotografia coincide quindi con «nessuna L1»: l'esclusione vera (lanciatore rilevato, a portata e dentro la zona)
  è provata **solo** da test unitari (`Test_Engagement_Resolver.TestL1ImmediateTarget`, con i casi migrati dalla
  `TestLauncherInsideInterceptionZone`, eliminata). Il ramo opposto («lanciatore dentro la zona ma non rilevato: colpi
  intercettati») ha dal 2026-12-03 un test di scenario con armi dei registri ammesse dalla BI, `TestS35L1UnseenLauncher`
  (`Test/Test_Session_Scenarios_S35.py:290`, 2 test, fuori dalla fotografia: AGM-84A contro una Type 054A, Kh-59 contro un
  S-300PS 20 km davanti al deposito; l'intercettore non rileva gli attaccanti per un fattore di rilevamento `BLIND_FACTOR = 0.0`,
  `:97`, **valore di test [S]**). *Storia:* fino al 2026-12-03 i test di scenario della L1 erano `TestS19AdTargetRule` (seme
  `S19-4`, a BI spenta dal 2026-12-01; prima in `TestS19AirDefenceAllocation`) e il 13° test di `TestS35AirDefenceTargets`
  (variante `naval_maverick_off`), tolti con l'interruttore BI; prima ancora `TestS16L1Revised`, `TestS19AdL1ImmediateTarget`,
  `TestS35L1Revised`, eliminate con la pulizia L1. Uno
  scenario che la eserciti (Proposta, Q-L1-4 opzione B: un «S37», ad esempio un Tor con scorta abbondante che vede l'A-10C prima
  del lancio da ~9 km) **non esiste**: la «scoperta per tempistica» di S19AD (il Tor spende i missili sui lanciatori prima)
  lo impedisce negli scenari attuali. La differenza fra «rilevato e a portata» e «solo rilevato» è nulla sulla fotografia.
- **R-1 — Scorta e regole di bersaglio allo stato della risoluzione, non del lancio.** La condizione (2) legge la scorta e le
  regole di bersaglio di missione (designati distrutti, ostili noti) quando la salva si risolve (dopo `salvo_window` e il tempo di
  volo): un intercettore che nel frattempo ha finito i missili sul lanciatore intercetta i colpi rimasti. Coerente con canali e
  scorta di intercettazione, già letti alla risoluzione (`:3949-3985`). Deterministico.
- **R-2 — Rilevamento per asset, non per dominio.** Come R-INT (capitolo 4 §4.26): il lanciatore visto da un'altra unità dello
  stesso dominio non basta per un intercettore che non lo vede (nessun quadro condiviso fino alla Fase 0 C2); è la decisione c = 2.
  Punto di estensione in §9.3 (bersaglio immediato per dominio).
- **R-3 — La regola rivista non è esercitata dalla fotografia**: v. il limite sopra.
- **R-4 — Il caso Burke non è esercitato** da nessuna esecuzione (né prima né dopo): un'esclusione a 240 km (zona dell'SM-2)
  resta possibile per un lanciatore rilevato e alla portata dell'SM-2. Per le navi la cui arma `Anti_Missile` più lunga è anche la
  loro arma antiaerea più lunga (Arleigh Burke, CG-65, Type 052C, Kuznetsov, …) la zona resta quella di prima: conseguenza
  accettata dall'utente (decisione d = 2, Proposta §1.4). Cambia invece per la Rezky, la Grisha, la Molniya (da 12 km, SA-N-4, a 4
  km, AK-630) e per la FFG-46 (da 74 km a 1,5 km, Phalanx): `Mobile.interceptor_envelopes` (`Asset/Mobile.py:1139-1216`).
- **R-5 — Fascia dei CIWS: quote massime di registro marcate «STIMA B».** Phalanx 1500 m, AK-630 e Type-730 3000 m
  (`Asset/Ship_Weapon_Data.py:1564`, `:1580`, `:1596`: «STIMA B: non oltre la portata») decidono se un aereo sopra la nave è
  «dentro» (S16: gli F/A-18C a 6000 m sopra la Molniya, anche entro i 4 km in orizzontale, sono **fuori** dalla zona dell'AK-630).
  Nessuna stima nuova introdotta dalla revisione: le quote sono dati di registro già dichiarati stime.
- **R-6 — Righe di codice del manuale riallineate.** Le citazioni di riga della regola L1 nel capitolo 4 (§4.5, §4.24, §4.26) erano
  già disallineate prima della revisione (`:3019-3042` contro `:3719-3742` al commit `0c7263cd`); sono state riallineate prima per
  i passi toccati dalla revisione e poi di nuovo, il 2026-11-25, sul codice del `bbaa61c1` (il risolutore ha perso 68 righe con la
  pulizia). **Non** tutte le citazioni del capitolo 4 sono state riverificate (v. §9.6, voce 43).
- **Dato mancante = non modellato.** Senza `interceptor_envelopes` (stub, oggetti non `Mobile`, modello ignoto o senza armi
  intercettrici con portata) o senza una posizione, l'intercettore non ha alcun vincolo L1 (`_may_intercept`, `:3739-3744`: `allowed` resta `True`):
  **nessun ripiego** su `air_defense_volume` (reintrodurrebbe la zona di armi che non intercettano).
- **PD-1 (dottrina, APERTO, non deciso) — missile fire-and-forget già in volo.** Uccidere il lanciatore non ferma un missile
  autonomo già partito (Maverick, Harpoon): la priorità al lanciatore ha senso per la salva **successiva**, non per quella in volo.
  Oggi (e con la revisione) un intercettore che ha il lanciatore come bersaglio immediato lascia passare la salva in volo anche
  con canali e scorta liberi. La lettura alternativa (intercettare comunque con la capacità che avanza dopo aver servito il
  lanciatore) era l'opzione scartata di Q2 del 2026-09-28 (`Proposta_Regole_Allocazione_SAM.md` §7.6). Da riportare all'utente con
  esempi, in una Proposta separata, se lo chiede.
- **PD-2 (dottrina, APERTO) — lanciatore abbattuto prima della risoluzione.** Lo stato del lanciatore **dopo** il lancio non entra
  nella condizione (2) (scelta SD-6): se il Tor abbatte l'A-10C prima che i Maverick arrivino, i Maverick restano esclusi per il
  Tor. Lega con PD-1 e con UF-2.
- **UF-1 — upgrade futuro (annotato il 2026-11-25, NON fatto): ROE a tempo nella condizione (2).** Aggiungere `_is_deferred`
  (`Logic/Engagement_Resolver.py:3148`; regole di bersaglio che dipendono dal tempo: `return_fire`, `priority_designated`)
  a `_immediate_target`: un lanciatore che la ROE vieta al difensore di colpire in quel momento **non** sarebbe un bersaglio
  immediato e i suoi colpi resterebbero intercettabili. Più fedele a L2 (che scarta i candidati rimandati prima del pool
  prioritario, `:2899`), ma richiede un ramo e almeno un test in più, e nessuna esecuzione fotografata lo esercita; se adottata
  va dietro un interruttore proprio **spento** (regola di progetto). Oggi la ROE entra solo attraverso la fire
  control (con `only_designated` e un lanciatore non designato la fire control non restituisce niente: non è un bersaglio
  immediato).
- **UF-2 — upgrade futuro (annotato il 2026-11-25, NON fatto): tipo di guida del missile e dipendenza dal lanciatore.** Oggi tutti
  i colpi sono autonomi dopo il lancio (payload congelato, danno all'impatto senza guardare il lanciatore). Per le armi la cui
  guida dipende ancora dal lanciatore, metterlo fuori uso potrebbe far perdere la guida al colpo (e l'esclusione L1 sarebbe allora
  coerente anche per la salva in volo, risolvendo PD-2 da solo; per un colpo autonomo resterebbe PD-1). Dati già presenti
  [verificati il 2026-11-25 dalla Proposta, non rifatti qui]: il campo `'guidance'` sulle voci missilistiche navali
  (`Asset/Ship_Weapon_Data.py`, 25 occorrenze, es. `:1053`, `:1069`); il campo `"seeker"` in `Asset/Aircraft_Weapon_Data.py`
  (43 occorrenze, es. `:991`), che descrive il sensore terminale ma non dice se il colpo dipende dal lanciatore; **nulla** in
  `Asset/Ground_Weapon_Data.py`. Nessun registro ha un campo «dipende dal lanciatore»: andrebbe derivato con una tabella
  dichiarata come scelta di progetto [S] o aggiunto come dato nuovo con fonte o stima dichiarata. Ordine consigliato dalla
  Proposta: dottrina (PD-1/PD-2) → dati di guida nei registri → regola nel motore dietro un interruttore nuovo spento.


### Rilevamento per passaggio nella portata propria (FP, 2026-11-11; regola senza interruttore dal 2026-11-13)

Capitolo 4 §4.35. Dichiarati da `Proposta_Finestre_Per_Passaggio_Portata_Propria.md` §5.2 e da `Proposta_FP_Pulizia_Interruttore.md` §5; qui riletti sul codice a `a389cadb`.

- **Limite STORICO, superato dalla FP: «una sola estrazione per finestra e direzione, anche con più passaggi nel volume minore».** Fino al 2026-11-10 il risolutore faceva **una** estrazione di rilevamento per finestra e direzione, con la distanza minima dell'**intera finestra**, e il candidato al tiro valeva fino alla **fine della finestra** (calcolata sulla portata *maggiore*): l'osservatore con la
  portata minore (un SAM o un'AAA contro un aereo con radar a lungo raggio) che vedeva il bersaglio uscire e rientrare dal proprio volume otteneva una sola occasione di rilevamento, e continuava a sparare **dopo** l'uscita. Era un limite del DES precedente alla D-5 (che anzi lo aggravava sommando le permanenze), segnalato come «permanenza sommata su più passaggi» dalla Proposta D-5 §5.2 (2026-11-06).
  **Superato**: oggi un'estrazione per passaggio, distanza e permanenza del passaggio, candidato fino alla fine del passaggio (capitolo 4 §4.35). Il manuale precedente al 2026-11-13 **non** dichiarava il limite (la Proposta FP §1.7 lo nota): è nato e superato nello stesso aggiornamento.
- **Senza i tratti delle rotte i passaggi non si calcolano.** Una chiamata diretta a `resolve_engagement` senza `legs` fa l'estrazione unica di prima, con il candidato fino a `t_end`, la permanenza D-5 di `_exposure_time` e R-INT con l'**ultimo** rilevamento in lista (limite del ripiego, v. R-INT sotto). **Con i tratti e una direzione a due o più passaggi, `pass_rng` è obbligatorio**: senza,
  `ValueError` (dopo la pulizia del 2026-11-13: prima, con l'interruttore, ricadeva sull'estrazione unica). Nessun chiamante del repository lo incontra (la sessione lo passa sempre); un modulo futuro che chiama `resolve_engagement` con `legs` deve passare uno stream separato.
- **Fine del tiro all'uscita dal volume (FP-3 (a)).** L'osservatore con la portata minore **non lancia salve nuove** dopo la fine del passaggio (unito); una salva **già lanciata** prosegue fino all'impatto (R4). **Non è modellata una guida** che richieda il sensore dopo il lancio. Effetto sulla fotografia: 44 esecuzioni cambiate (capitolo 8 §8.7), tutte con meno salve della difesa.
- **R-INT (FP-5 (d)).** Con i tratti, un lancio fuori da ogni passaggio dell'intercettore sul lanciatore è «non visto» anche se l'intercettore lo aveva rilevato in un passaggio precedente (traccia persa all'uscita dal volume). Senza i tratti resta il difetto latente «ultimo rilevamento in lista». Con `BI_AD_TARGET_RULE` acceso la regola conta solo per i colpi che il filtro BI ammette (cruise e balistici; contro i navali, gli antinave): affermazione della Proposta FP, **non riverificata** sul codice per questo aggiornamento.
- **Passaggi tangenti o ritagliati a durata nulla contano come passaggi** (Pd sul bordo = `p` × fattore, con `p` = 0,2 dal 2026-11-20 e 0,5 con l'interruttore `PD_EDGE_RECALIBRATION` spento; con FP-3 (a) nessun candidato se la reazione non è nulla); con la D-5 la permanenza nulla li annulla. La sonda P-1 ne ha contati **0** nella fotografia di allora (`ZERO_PASSES`).
- **Passaggio diviso da un decollo/atterraggio** (`Contact_Scheduler._pair_windows`, `:1576`, per i tratti a stato costante di `GroundedSchedule`, F5): due finestre, due estrazioni, come prima.
- **Unione dei passaggi (FP-10)** solo nel risolutore e **solo con la D-5 accesa e un dwell dichiarato** (dal 2026-11-18 i 53 modelli con valore, con la D-5 accesa di default). Senza dwell o con la D-5 spenta, un'uscita di pochi secondi crea un passaggio nuovo e un'estrazione in più (per traiettorie sul bordo del volume la Pd cumulativa è **sovrastimata**: esempio della Proposta §2.11, 0,915 contro 0,759, **non riverificato qui**).
- **Finestre e pianificatore restano con la tolleranza numerica** (FP-10, sotto-decisione 2): l'osservatore con la portata *maggiore* riceve ancora **due finestre** (due estrazioni) per un'uscita breve dal volume anche se è ≤ dwell; il pianificatore conta due attraversamenti (`CROSSING_JOIN_TOLERANCE_S` = 1e-6 s, `Air_Route_Manager.py:38`). **Incoerenza dichiarata** fra DES (FP) e finestre/pianificatore.
- **Pianificatore (FP-9 (a))**: `Path.max_detection_probability` è il **peggiore** degli attraversamenti, non la probabilità cumulativa di essere rilevati almeno una volta che il DES dà con più passaggi (due attraversamenti a 0,4: metrica 0,4, DES 0,64: esempio della Proposta §5.2, non riverificato). La metrica cumulativa si aggiungerà quando ci sarà un consumatore.
- **Copertura di sessione ridotta**: la **fotografia non esercita il caso multi-passaggio** (sonda P-0: 0 direzioni a più passaggi su 33 910, dalla Proposta §5.1, non rifatta). Il percorso `_detect_passes`/`pass_rng`/FP-3/FP-4/FP-6/FP-10 è coperto dai test unitari e da **S33-PASSES**, che prova però solo il ramo «nessuna unione, `g = 1`» (dwell di test 2 s [S]); **FP-5 (d) è provata solo dai test unitari**. **L'unione FP-10 effettiva e la permanenza con `g < 1` sono provate, dal 2026-11-18, anche da S36** (S36-PASSES per l'unione, le altre quattro unità per `g < 1`; 116 esecuzioni, `NEW` fino al 2026-11-18 e **nella fotografia installata dal 2026-11-19**: capitolo 8 §8.14 «S36»).
- **Il numero di estrazioni non è visibile nel confronto con le 1103 esecuzioni preesistenti** (le `Detection` non vi sono registrate): lo verificano i test. **Dal 2026-11-18 lo è per le sole unità S36**, la cui voce `detections` registra ogni `Detection` (capitolo 8 §8.7): in S36-PASSES `join_on` ha una estrazione, `join_off` due.
- **Attacchi CAS a più bersagli** (Proposta §1.10): il moto è la spezzata dei punti di missione, nessuna manovra d'attacco generata dal motore; l'ordine degli attacchi lo decidono priorità e portate; la rotta non cambia se i bersagli sono distrutti prima (salvo G4b). Un tratto rettilineo attraversa al più una volta un volume convesso: i passaggi multipli nascono solo da rotte con virate (o, in futuro, da volumi non convessi).
- **Commenti di codice non aggiornati** (stato al 2026-11-19, `31f81967`: il primo punto è **corretto** da `dad7c66f`, il secondo **ancora aperto**; §9.6, voce 31): il docstring del modulo, punto 1 della catena (`Logic/Engagement_Resolver.py:14-20`), diceva che «una sola estrazione per coppia e direzione decide sia se sia a che distanza» (vero **per occasione di rilevamento**, non più per finestra) e ora dice «un'estrazione per coppia, direzione e passaggio nel volume proprio»; il docstring di `_Candidate` (ora `:1756-1762`) dice ancora che `t_cpa` e
  `distance_cpa` «vengono dalla finestra di contatto» (con due o più passaggi vengono dal passaggio, `_detect_passes`).

### Permanenza nel volume (D-5, 2026-11-06; dati estesi dalla DW-9; interruttore `D5_DWELL_TIME` ACCESO di default dal 2026-11-18)

Capitolo 4 §4.36. Dichiarati da `Proposta_Dwell_Time_Rilevamento.md` §5 e da `Proposta_Dwell_Estensione_DW9.md` (§3.4, §5); riletti sul codice a `a99bb3d4`.

- **Stato dei dati (DW-9 rivista).** `dwell_time_s` [s] (periodo di rivisita della **sola funzione di ricerca**) e la chiave documentale `search_model` sono nel dizionario del sensore di **53 modelli**: i 10 EWR già dichiarati (riallineati) e **43 nuovi** (19 di fonte, **24 stime [S]**): 9 SAM/AAA con radar, 6 fra SAM con TVD e AAA a vista (3,2 s), 3 EWR rimasti, 22 navi, 3 AWACS; in totale 13 EWR su 15 con valore (`Asset/Vehicle_Data.py`, `Ship_Data.py`, `Aircraft_Data.py`; elenco e valori in capitolo 4 §4.36). **Tre record senza valore**, ciascuno con il motivo nel test `NO_DWELL`: **Chain-Home** (illuminazione continua), **Mammut** (schiera fissa senza cadenza e senza analogo), **Type 093** (sonar passivo). **Aerei non AWACS esclusi** per decisione dell'utente. Le 24 stime [S] sono elencate, con banda di incertezza e cosa serve per chiuderle, in `Analysis/Document/Registro_Dwell_Stimati.md`.
- **Valore fisso per sensore.** Nessuna dipendenza da distanza, modo o carico del radar. Dove la fonte dà un intervallo: regime normale se citato, altrimenti la media geometrica degli estremi del periodo (DW9-10, che sostituisce la regola DW-2 «rotazione più veloce»): 10 EWR riallineati, 4 valori cambiati (P-37 e 1L13 da 10 a 14,1; AMES Type 7 da 7,5 a 30; P-14 da 10 a 17,3); il **P-12** resta a 6 s (fonte principale, fonte discordante dichiarata nella banda 6-30 s). La **banda di incertezza** sta nel commento del codice e nel registro, non nei dati letti dal motore: **la scelta di un valore dentro la banda pesa poco** (S-1/S-2: dwell uniforme di 10 s a tutti gli osservatori cambia 2 esecuzioni su 1009; S-4: tre passate agli estremi delle bande, 1103 identiche), ma non è misurata sulla campagna.
- **Vista e TVD: APPROSSIMAZIONE.** I 6 record con TVD o vista hanno 3,2 s **stimati [S]** (centrale della banda 1,75-6,0 s di Poe 1974, passata del settore da osservatori a terra): l'occhio non ha un periodo di rivisita ma una probabilità cumulata a ogni colpo d'occhio (Koopman). Da rivedere con una legge cumulativa. Con questo valore `g < 1` solo per permanenze sotto i 3,2 s.
- **Rinvio dichiarato: dwell dipendente da distanza, modo e carico del radar.** Da fare **insieme all'orizzonte radar nel DES e a una legge cumulativa** (Koopman/esponenziale). Motivi della scelta del valore fisso (`Proposta_Dwell_Estensione_DW9.md` §3.4): (a) la distanza è già in `Pd(d)`: un dwell crescente con la distanza la conterebbe due volte; (b) **il motore non ha uno stato di modo del radar** (RWS/TWS non modellati; il parametro `mode` di `detection_dwell_time` è il dominio del bersaglio, non il modo del radar); (c) per i radar meccanici l'intervallo di fonte è geometrico (settore contro giro completo), non di distanza; (d) la sensibilità misurata è bassa nell'intervallo dei sensori reali (sonde S-1, S-2, S-4). Riferimento qualitativo: `Analysis/Document/Dinamica dei Tempi di Aggiornamento Radar - Google Gemini.md`, **senza numeri utilizzabili**. Non rappresenta l'adattività dei radar a scansione elettronica.
- **D-5 accesa di default (decisione dell'utente, commit `ef8f657e`)**: `Engagement_Resolver.D5_DWELL_TIME = True` (`:619` a `fd2af921`, `:596` a `a99bb3d4`); era `False` a `:591` (`a389cadb`) e nessun codice di produzione la accendeva. **L'interruttore resta come alternativa valida** (spento = legge di sola distanza, chiamata di prima). Lo leggono `Session_Simulator.engage` (`:2792`) e `Air_Route_Manager.compute_detection_metrics` (`:1132`): **le metriche di rilevamento del pianificatore cambiano** per ogni minaccia con un sensore che ha il dwell; **non misurato quanto** (la fotografia non esercita il pianificatore con questa metrica: non verificato). Il default non riproduce più «il comportamento precedente» in assoluto, lo riproduce sulle esecuzioni fotografate.
- **Limite della fotografia (da dichiarare con chiarezza; stato al 2026-11-19, dopo la S36 e l'installazione della fotografia da 1219): le 1103 esecuzioni preesistenti IDENTICHE (sonde S-4 e S-5, confronto) non mettono alla prova la legge con i dwell reali; la serie S36 la prova, con le sue 116 esecuzioni, che dal 2026-11-19 sono nella fotografia da 1219 installata (`fdb78b86`).** Delle 93 chiamate con `g < 1` della S-5, **77** hanno `g = 0` ma la Pd era già 0 (bersaglio fuori portata) e **16** sono di S32 con il dwell **di prova** da 600 s; con i dwell reali (1-12 s per i registri, fino a 60 s per alcuni EWR) il bersaglio resta nel volume più di un periodo e `g = 1`. «Identiche» significa che accendere la legge non altera nessuna esecuzione fotografata; **non** che la legge sia stata validata con permanenze brevi **dalle 1103**. **Cosa copre S36** (capitolo 4 §4.36, capitolo 8 §8.14): un osservatore reale con il dwell del registro e un bersaglio con permanenza minore del dwell (leva A passaggio radente, B taglio a fine sessione, C osservatore mobile), sei famiglie di sensori (Strela-10, Tor, Buk, S-300PS, P-37, FFG-46) e l'E-3A, gli estremi della banda di incertezza, l'unione FP-10; le prove sono sulle **`Detection`** (voce `detections` della fotografia, **solo per le cinque unità S36**), perché **con i dwell reali una permanenza minore del dwell non produce mai una salva diversa** (la reazione di ogni tiratore supera il suo dwell: ZSU-57-2 5,1 s contro 3,2 s, Tor 6,5 contro 3,0, Buk 27,1 contro 9,0, S-300PS 28,0 contro 12,0; unica eccezione la Shilka, 5,1 contro 7,3 s, ma a ~20 km, oltre la portata del cannone). **Cosa NON copre**: la voce `detections` vale solo per S36, quindi le altre 1103 esecuzioni **non registrano rilevamenti** (un cambio della legge che non tocca il tiro vi resta invisibile); **restano fuori dalla fotografia con dwell reale** Shilka, Gepard, Osa, Tunguska, Roland, Kub, M163, Strela-1, Chaparral, M6, gli altri EWR, le altre navi, E-2D e A-50 (coperti solo dai test di dati `Test_Dwell_Data`); le **geometrie radenti** di S36 stanno a pochi metri dal bordo del volume (esatte in doppia precisione): un cambio del volume di rilevamento (es. VA-6, un orizzonte radar nel DES) **cambierà le S36**, voluto come guardiano ma da rileggere, e con l'orizzonte le geometrie a 280-400 km (P-37, FFG-46, E-3A) non sarebbero più raggiungibili così; gli A-10C sono in `weapon_hold` e **isolano il rilevamento**: il comportamento CAS reale non è messo alla prova. Portata, dwell e velocità di S36 sono copie dei registri (i dwell di vista, TVD, Buk e S-300PS sono stime [S]: S36 ne verifica l'uso, non la taratura); gli estremi della banda sono **valori di prova**.
- **Tre limiti residui, provati o dichiarati da S36** (Proposta `Proposta_Scenari_S34_Permanenza_Breve.md` §5): (1) **`range_type`**: `registry_dwell_time` chiama `reader(mode)` senza `range_type` (`Engagement_Resolver.py:1350` a `fd2af921`, era `:1307`), quindi legge sempre il dwell del vincitore di **acquisizione**; su un record reale con due sensori a portata aria (F-16C Block 52d, con dwell **di prova** 6,0 s sul radar e 2,0 s sul TVD) vince il TVD (110 contro 70 km: dwell 2,0 s) mentre con `tracking_range` vincerebbe il radar (150 contro 90 km); `test_registry_reader_ignores_the_tracking_winner` (`Test/Test_Dwell_Data.py`) fissa il comportamento attuale e va cambiato insieme al limite; oggi **nessun record con due sensori a portata aria ha un dwell** (affermazione della Proposta §1.5, sonda P-2, e del docstring di `TestDwellOfTwoSensorRecord`; **non rieseguita** per questo aggiornamento; i dwell dichiarati degli aerei sono solo quelli dei 3 AWACS, capitolo 4 §4.36), quindi senza effetto pratico sui dati attuali. È lo stesso limite della voce «Limite residuo: portata e dwell vengono dallo stesso sensore…» qui sotto. (2) **Taglio di sessione** (leva B): quando la sessione finisce con il bersaglio ancora nel volume la permanenza è il tempo rimasto, e la Pd **dipende dalla durata scelta per la sessione** (un bersaglio che entra 1 s prima della fine ha `g` = 0,3125 in S36-CUT); in una campagna a sessioni concatenate **un passaggio a cavallo di due sessioni ha due estrazioni indipendenti, ciascuna con la permanenza tagliata**: proprietà del modello, **verificata il 2026-11-19 con sonde temporanee** (non rieseguibili dalla suite) e **senza proposta di cambio**; dettaglio, numeri e cosa passa fra una sessione e la successiva nel punto «Taglio di sessione e sessioni concatenate» qui sotto. (3) **Pianificatore insensibile alla D-5 nella scelta**: con la D-5 accesa `Path.compute_detection_metrics` riduce `max_detection_probability` per gli attraversamenti brevi, ma la rotta scelta **non cambia**, perché la chiave di scelta (`PathCollection.best_path_key`) non legge la Pd; una regola che usi la Pd sarebbe una **Proposta separata**; 5 test unitari fuori dalla fotografia (`TestDetectionMetricsWithRegistryDwell`, `Test_Threat_AA_Factory.py:550`); nel cilindro a portata piena un attraversamento con Pd > 0 richiede una corda ≥ 2 × quota (altrimenti la sfera 3D dà Pd = 0: divergenza nota cilindro/sfera). Inoltre la tolleranza `places=6` sulla permanenza in S36-FAMILIES e S36-BAND copre l'errore d'arrotondamento della corda, che cresce con la portata (fino a 1,2e-8 s per la FFG-46 a 350 km).
- **Taglio di sessione e sessioni concatenate (limite (2) di sopra; sonde del 2026-11-19, nessuna riga di motore cambia, nessuna regola nuova proposta).** **Provenienza dei numeri**: vengono da **script temporanei fuori dal repo**, scritti per questa verifica, **non rieseguibili dalla suite** e non versionati; quelli marcati «calcolato, non eseguito» non sono usciti da nessuna esecuzione. Le affermazioni sul codice sono lette sui file (`:riga` sotto).
  - **Sessione che finisce con il bersaglio ancora nel volume** (*verificato*, S36-CUT): la permanenza è il tempo rimasto e la Pd dipende dalla durata della sessione (un bersaglio che entra 1 s prima della fine ha `g` = 0,3125).
  - **Un passaggio a cavallo di due sessioni ha due estrazioni indipendenti, ciascuna con la propria permanenza tagliata** (*verificato con sonda*). Sonda di sola Pd (passaggio ZSU-57-2 / A-10C spezzato a metà corda, D-5 accesa): probabilità di **almeno un rilevamento**, sessione unica contro due sessioni. Permanenza totale 3,2 s: 0,5017 contro 0,4388 (due estrazioni con `g` = 0,5); 6,4 s: 0,5069 contro 0,7568 (`g` = 1 in entrambe le metà: **due estrazioni piene invece di una**); 60 s: 0,9220 contro 0,9939. **La legge `min(1, permanenza / dwell)` non è additiva fra sessioni.** Con la D-5 spenta lo spezzamento dava già due estrazioni (0,7517 nel caso da 3,2 s, **calcolato, non eseguito**): il difetto di base non è della D-5, che lo compensa in parte quando le metà sono più corte del dwell.
  - **Quanto può accadere nel ciclo di campagna** (decisioni D4.a, D4.c, D4.d, D4.e, D6; *verificato sul codice*, salvo dove detto). **Aerei**: un passaggio non attraversa due sessioni, perché la missione deve stare nella sessione: `MISSION_BEYOND_SESSION` (`Session_Validator.py:181`, fine pianificata oltre la fine della sessione) è sollevata da `check_session`, che `run_campaign_session` chiama prima di eseguire (`Session_Campaign.py:143`); S36-CUT e la sonda a metà corda descrivono quindi un caso **fuori contratto** (la sessione taglia la rotta). **Terra e mare**: un'attività lunga è una sequenza di missioni, una per sessione; il passaggio a cavallo è possibile, con due estrazioni (*dal progetto D4, non provato con una sonda dedicata*). **Le sessioni dello stesso asset non sono contigue**: il turnaround (D6) rende il mezzo pronto solo ore dopo (nelle sonde da ~22000 a ~65000 s dopo l'inizio della prima sessione, *numeri di sonda*), e un asset non pronto è rifiutato dal validatore (`ViolationCode.ASSET_NOT_READY`, `Session_Validator.py:154`; `ASSET_DESTROYED` a `:145` per un asset distrutto). La durata predefinita di una sessione è 7200 s, il massimo 14400 s (`Command/Campaign_Types.py:42-43`).
  - **Cosa passa da una sessione alla successiva** (sonda con `run_campaign_session`, 6 semi, BMP-2 fermo contro Bradley mobile, armi deboli di prova, **D-5 inattiva perché i due modelli non hanno dwell**; *verificato con sonda*). **Danni e munizioni** restano sugli asset reali; un asset distrutto non può ricevere la missione successiva (`ASSET_DESTROYED`) e non è né tiratore né bersaglio; un asset con salute ≤ 50 (`OPERATIVE_HEALTH_FLOOR`, `Engagement_Resolver.py:643` a `fd2af921`, era `:625`) o non operativo non è impegnato (`:2173-2181` a `fd2af921`, era `:2130-2138`). **La riparazione** si applica a inizio sessione solo se `ready_at <= t_start` (`Readiness.apply_campaign_processes`, `Readiness.py:295`, confronto a `:311`), e `readiness_after_session` (`Readiness.py:172`, ciclo a `:195-257`) registra anche gli asset fermi che hanno consumato o subito danni.
  - **Cosa NON passa: il rilevamento** (*verificato con sonda*). Ogni sessione fa **una estrazione nuova** per coppia osservatore-bersaglio e passaggio, anche se il contatto era appena avvenuto; l'esito può essere asimmetrico (nella sonda, in una sessione 2, un lato rileva e l'altro no). **NON verificato** se la stima del nemico o la ricognizione si alimentano dai rilevamenti della sessione precedente.
  - **Artefatto di cadenza**, dello stesso tipo del numero di sortite per giorno (`Analisi_Modello_Missione_Sessione.md` §2.6 punto 2; riferimento della bozza, *documento non riletto per questo aggiornamento*): osservatore e bersaglio **entrambi fermi** hanno permanenza pari all'intera sessione, quindi `g` = 1 e **una sola estrazione per sessione**; la probabilità di rilevamento nel tempo dipende dalla durata della sessione (D4.b) e dalla cadenza delle sessioni.
  - **Decisione**: lasciare così e dichiarare il limite. Una memoria del passaggio fra sessioni (regola nuova, con interruttore) richiederebbe una **Proposta separata** e non è proposta.
- **Rilevamento con permanenza minore del dwell: è atteso, la D-5 è probabilistica.** La legge è `Pd = min(1, permanenza / dwell) × Pd(d)` (`dwell_factor` moltiplica il fattore passato a `detection_probability`, capitolo 4 §4.2 e §4.36), **non una soglia**: con `g < 1` il rilevamento resta possibile, con probabilità ridotta, e la colonna «rilevato» delle `Detection` è l'esito dell'estrazione (`draw < Pd`), non un taglio sulla permanenza. `g` è letto come la probabilità che almeno un passaggio del fascio cada nella finestra, **nell'ipotesi di fase di scansione casuale e uniforme: non modellata né verificata su dati** (*dichiarato, non verificato*). Con `g` = 1 un «no» è solo sfortuna al sorteggio. Una **regola a soglia netta** (nessun rilevamento con permanenza < dwell) sarebbe una regola nuova, con interruttore e **Proposta separata**. Nota già scritta in `Analysis/Document/Rapporti/S36_Esecuzioni_Nuove.md` (riga «Rilevamento con dwell > permanenza», commit `55c817d4`; riletta per questo aggiornamento).
- **Pd sul bordo della portata = 0,2 dal 2026-11-20 (STIMA senza fonte, decisione dell'utente); era 0,5 (stima, giudicata alta dall'utente).** Interruttore `PD_EDGE_RECALIBRATION = True` (`Engagement_Resolver.py:567`, commento `:560-566`); valore ricalibrato `PD_AT_ACQUISITION_RANGE_RECALIBRATED = 0.2` (`:574`, commento `:569-573`, decisione PB-2: l'utente giudicava 0,5 alta, attesi 0,1-0,3, 0,2 è il centro dell'intervallo); valore di prima `PD_AT_ACQUISITION_RANGE = 0.5` (`:558`, commento `:554-557`), in vigore con l'interruttore spento; funzione d'accesso `pd_at_acquisition_range()` (`:1243`); la legge è in `detection_probability` (`:1258`) e `detection_radius` (`:1291`), capitolo 4 §4.2. **Né 0,5 né 0,2 hanno una fonte**: 0,5 è una convenzione senza fonte verificata («la più prudente fra Pd 0,5 e 0,9», `Guida_Concettuale_DES_Bibliografia.md`, «non verificate»); 0,2 è una scelta dell'utente dentro il suo intervallo atteso. **Vale per ogni sensore** (radar, TVD, vista: la costante è una sola). **Che cosa è stato fatto** (`Proposta_Pd_Bordo_Portata.md`; decisioni lette dal messaggio di `d86d923c`, dal codice e dai commit, la Proposta porta ancora l'intestazione «BOZZA»): PB-1 (a) costante unica più bassa dietro un interruttore, PB-2 0,2, PB-3 la metrica del pianificatore **segue** la stessa legge (test `test_pd_edge_switch_follows_the_des_law`, `Test/Test_Air_Route_Manager.py:2049`; nessuna rotta cambia, la chiave di scelta non legge la Pd), PB-4 rapporto R1 (`Rapporti/PB_Esecuzioni_Cambiate.md`) più campione R3 di 20 esecuzioni scelte a mano (`Rapporti/PB_R3_Campione_Esecuzioni.md`), PB-5 (i) prima la fotografia da 1219 (`fdb78b86`, 2026-11-19), poi la PB, PB-6 (A)+(B) test fissati a spento (`ORC-*`, `S23-HOLD`) e premessa di `S36-GRAZE` riscritta. **Blocchi**: 1 `598af98e` (interruttore e costante, spento), 2 `4fbf8b4b` (sonda con l'interruttore acceso e rapporto R1), 3 `fd2af921` (accensione). **Effetto** (capitolo 8 §8.7): 716 esecuzioni cambiate su 1219 rispetto alla fotografia precedente, **senza un segno sistematico** dell'esito (R3: una forza peggiora in un caso e migliora in un altro); a parità di estrazione si possono solo **perdere** rilevamenti (R1: 1016 su 34 631 in portata, 2,9 %, nessuno guadagnato). **Limiti che restano**: (1) **una sola costante per tutti i sensori**: le ipotesi (b) «una costante per sensore» e (c) «dipendenza dalla sezione radar del bersaglio» sono **rinviate** (Proposta §2.2-§2.3), non scartate; (2) 0,2 è il centro di un intervallo di attesa dell'utente, **non un dato tarato**: la taratura vera richiede una fonte; (3) il **taglio a R** del motore resta, con un salto al bordo da `factor·p` a zero (minore con 0,2); (4) i test `ORC-*` e `S23-HOLD` sono tarati con 0,5 e **non provano la nuova legge** (capitolo 8 §8.7). Collegata a «La Pd non distingue radar da ottico» (sopra) e al rilevamento con `g < 1`. **Docstring di test da completare (segnalato, non toccato qui, il codice di test è sola lettura per questo lavoro):** `Test/Test_Session_Scenarios_S22.py:30` dice «Pd ~0,59 a 4 km», valore che vale **con `p` = 0,5**; con `p` = 0,2 è circa 0,34 (calcolo: `1 − 0,8·(4/4,2)^4`, con il sensore a circa 4,2 km del docstring, **non rieseguito**); il testo andrebbe completato con «(con p = 0,5)». Lo stesso docstring dà «visto in ~93% delle repliche» con tre osservatori: è `1 − (1 − Pd)^3` con Pd = 0,59; con Pd ≈ 0,34 vale circa 0,72 (calcolo, non rieseguito: la frequenza reale dipende dalle estrazioni).
- **Il no-salva di S36-GRAZE dipende dalla portata del cannone, non dal sensore** (*verificato sul codice e con una sonda a 7000 m*). Gli A-10C sono in `weapon_hold` e passano a un CPA di 5,98-6,00 km dalla ZSU-57-2, oltre la portata di tiro dell'arma `S-68-57mm`: `range.direct` = 4000 m (`Asset/Ground_Weapon_Data.py:2262`), che `Fire_Control._air_range_m` (`:433`) sceglie contro un bersaglio aereo e passa a `ShotSpec.max_range` (`Fire_Control.py:836`, `:879`); **non** il campo `engagement_range` del sensore (dello stesso valore, 4 km, secondo il docstring del test). Con una portata di 7000 m `S36-GRAZE-2` e `S36-GRAZE-3` hanno una salva a rilevamento + reazione (259,04 s; *numero di sonda temporanea, non rieseguibile*). Per `casC` e `casD` (permanenza oltre la reazione di 5,1 s) la ragione è quindi la portata d'ingaggio, non la permanenza. Il docstring di `test_premise_no_salvo` (`Test/Test_Session_Scenarios_S36.py:211`, commit `8fa92710`) lo dice; **la frase «la ragione non è verificata qui» del capitolo 8 §8.14 «S36» è superata** (aggiornata).
- **Limite residuo: portata e dwell vengono dallo stesso sensore solo con `range_type = 'acquisition_range'` e se il sensore vincente ha il dwell.** `registry_dwell_time` chiama `observer.detection_dwell_time(mode)` **senza `range_type`** (default `acquisition_range`, `Asset/Mobile.py:98`), mentre `run_session(range_type=...)` può far costruire allo scheduler le finestre con un altro tipo di portata (es. `engagement_range`, `Session_Simulator.py:2194`, `:2413`); e se il sensore con la portata massima non dichiara il dwell, `detection_dwell_time` dà `None` anche se un altro sensore dello stesso record lo ha. Non verificato su una sessione con `range_type` diverso.
- **La forma della legge è una scelta di progetto [S]** con giustificazione geometrica (`min(1, permanenza / dwell)`), non tarata; non modella la conferma M su N (assorbita nella RIV). **Nessuna costante stimata nuova nel motore**: i valori stimati sono dati dei registri, dichiarati come tali (commento di codice, registro, test `DWELL_ESTIMATED`).
- **La D-5 non accorcia le rotte contro gli EWR** (rischio principale, invariato): con periodi di 6-60 s la corda a Pd ridotta è di pochi km (al più 3,75 km a 250 m/s per periodi fino a 15 s). L'effetto «volo basso non visto» richiede l'**orizzonte radar nel DES**, che non c'è (attività separata, **blocco C rimandato**, decisione DW-7: «attraversamento a corda limitata» nel pianificatore, non eseguito).
- **Solo riduzione**: per permanenze lunghe la Pd resta quella della distanza minima (nessun cumulo di scansioni). **Sensore unico per asset**: la permanenza è quella del sensore con la portata massima; un secondo sensore più corto senza dwell non entra. **Permanenza sui tratti, non sullo stato**: l'intervallo che precede l'inizio della finestra conta anche se in quella parte l'osservatore o il bersaglio erano a terra (spinge verso la legge attuale: conservativo).
- **Nessun dwell sul tracciamento dei colpi**: R-INT (`_round_track_time`) scopre un colpo all'ingresso nella portata aerea dell'intercettore, come prima.
- **Pianificatore e DES possono divergere**: il `dwell_time_s` della `DetectionThreat` è quello del sensore col raggio effettivo maggiore (dopo l'orizzonte, `Air_Route_Manager.py:750-751`), il DES usa quello con la portata nominale maggiore; differiscono se un TVD supera un radar dopo l'orizzonte. I 4 SAM con TVD e dwell (Strela-1, Chaparral, Strela-10, M6) hanno il dizionario `radar` **vuoto** (asserito da `test_tvd_and_visual_values`, `Test/Test_Dwell_Data.py`), quindi per loro la divergenza non nasce; **non ho cercato** altri record con TVD e radar insieme. Fixture: `declare_sensor` non dichiara una permanenza.
- **Interazione con la FP**: la permanenza è quella del **passaggio** (mai la somma: era il difetto trovato il 2026-11-06 e corretto da FP-6); l'unione FP-10 richiede dwell dichiarato (limite sopra). **Proprietà dell'unione, provata da S36-PASSES**: la permanenza del passaggio unito è l'**arco intero con l'uscita** (due passaggi da 1 s con uscita di 1 s: 3,0 s, non la somma 2,0 s), e l'unione **toglie un'estrazione** (una `Detection` invece di due).

### Quota nel volume d'ingaggio (VA, 2026-11-10; interruttore `VA_ENGAGEMENT_ALTITUDE_BAND` acceso di default dal 2026-12-03)

Capitolo 4 §4.37. Dichiarati da `Proposta_Allineamento_Volumi_DES_Pianificatore.md` §5.2 e, per l'accensione, da `Proposta_VA_Accensione.md` §1 e §6; riletti sul codice a `a389cadb` e, per le voci sull'accensione, a `5140d5e8`.

- **Regola accesa di default dal 2026-12-03** (`VA_ENGAGEMENT_ALTITUDE_BAND = True`, `:638`; commit `5140d5e8`, merge `08c87ff1`). *Storia:* fino ad allora era spenta (`False`, `:608` a `a389cadb`) e nessun codice di produzione la accendeva: il filtro di quota della fire control restava **statico** sulla posizione di partenza degli asset e il volume d'ingaggio era la sola sfera. L'accensione **non ha cambiato nessuna esecuzione** della fotografia (1203 identiche): fuori da S34 gli aerei restano alla quota di partenza; le varianti di S34-BAND fissano da sé lo stato.
- **Interruttore ancora nel codice** (spento = filtro statico, il comportamento che la VA corregge): la sua eliminazione, con le varianti `_off` di S34 e i test a regola spenta, è da pianificare in una Proposta separata (`Proposta_VA_Accensione.md` §7).
- **Nessuno scenario di default la esercita fuori da S34** (Proposta §6, R-1): nella fotografia la regola agisce solo nelle varianti `_on` di S34-BAND. Esiti diversi da prima sono **attesi** nelle sessioni di campagna con rotte a quota variabile (decolli, salite, discese d'attacco), compresa la gittata delle bombe, che usa la quota di sgancio dell'istante (R-2); il costo in tempo della memoizzazione con le quote non è misurato in campagna (R-3). Il test `test_switch_is_on_by_default` protegge solo il default, non questi effetti.
- **Copertura di S34 incompleta (limite noto, Proposta separata)**: S34-BAND prova il solo **limite superiore** della fascia di un'arma terrestre (9M33 dell'Osa); non prova il **limite inferiore** di quota (per esempio sotto i 25 m minimi del 9M33), le fasce delle **armi navali** né il tetto assoluto `max_target_z` delle **armi d'aereo**.
- **Prima arma con scorta, senza ripiego per la portata**: fuori dal rinvio di quota, se l'arma preferita non entra mai nella propria sfera il candidato si esaurisce anche se un'altra potrebbe ingaggiare (è il limite di §9.1 «la scelta per scorta precede il controllo di portata»).
- **Sfera ∩ fascia è una prima approssimazione**: gli inviluppi reali hanno portata ridotta a bassa quota e vicino al tetto e una zona morta interna (nessun dato nel registro). **Portata minima e cono di silenzio non modellati** (forme non convesse: due intervalli per tratto, tema della Attività D).
- **Riferimento verticale**: quota relativa al tiratore (armi di superficie) o assoluta (armi d'aereo), **senza terreno**; `altitude_reference='AGL'` dei punti di missione non è letto.
- **Pianificatore conservativo** (VA-4 (a)): negli angoli del cilindro vede pericolo dove il DES non spara. **Rilevamento** (VA-5): resta sferico nel DES e cilindrico nel pianificatore; la permanenza D-5 continua a divergere nella forma.
- **Fire control di test non allineata**: le `ShotSpec` di `Scenario_Fixtures.SHOTS` non hanno portata né fascia e non dichiarano `altitudes`: la regola non le tocca, accesa o spenta (nella fotografia producono salve sopra il tetto del cilindro del pianificatore e oltre il raggio: sonda V-0 della Proposta, 523 e 1 238 salve, non rifatta); dar loro portata e fascia cambierebbe la fotografia (attività separata, decisione dell'utente). **Non era un prerequisito dell'accensione** (`Proposta_VA_Accensione.md` §1.5, decisione Q-VA-2 (a)): è un lavoro indipendente dalla regola.
- **Fascia o tetto senza portata**: una `ShotSpec` con fascia o tetto ma `max_range = None` non riceve nessun controllo nel tempo (il rinvio salta le opzioni senza `max_range`): la regola «una disuguaglianza, due istanti» vale lì solo all'istante della fire control. Nei registri terrestri e navali (31 armi con fascia di quota) nessuna manca di portata (verifica della sessione principale riportata dalla Proposta); le armi aria-aria **non** erano state controllate allora. **Aggiornamento 2026-12-03**: `Proposta_VA_Accensione.md` §1.2 n. 2 dichiara il controllo fatto (misurato, non rifatto qui): 16 armi terrestri e 15 navali con fascia e 43 armi d'aereo con tetto (`max_height`) hanno tutte una portata; il caso resta possibile solo per dati futuri.
- **Non verificato dalla Proposta**: il costo in tempo della memoizzazione con le quote all'istante, la qualità dei `max_height` delle armi d'aereo rispetto a fonti esterne, e il rinvio con un ingresso in fascia più breve del passo di campionamento della sonda V-2 (la sonda campionava 40 istanti; il codice usa il calcolo esatto, `altitude_intervals`).
- **Commento di codice con data segnaposto — CORRETTO il 2026-11-14 (`dad7c66f`), verificato il 2026-11-19**: il titolo della sezione «Quota nel volume d'ingaggio» del docstring del modulo (`Logic/Engagement_Resolver.py:145`) ora ha la data «2026-11-10» invece di «2026-11-xx» (§9.6, voce 32).

### Limiti della Missione a `fa5fbf1e` (fasi F0-F8 e G1-G5 fatte, F9 questo aggiornamento)

Ciò che segue è **atteso** dal piano e non un difetto nascosto; v. §9.5 per la mappa fase per fase. (Questa sezione era
«Limiti della Missione a `dcedc541`», prima «a `a784a9e7`» e «a `84a47670`»: sono stati tolti i limiti risolti dalle fasi F5, F6, F7 e F8, elencati
in testa al capitolo.)

- **Il motore consulta della Missione la geometria, l'identità, le attese, i criteri di fine, il bersaglio, la ROE e le armi
  designate**:
  rotta, partenza, velocità e offset di formazione (capitolo 6 §6.10); dalla F4b l'identità della forza d'ingaggio (id,
  blocco, asset, capitolo 4 §4.27); dalla F4b+ l'appartenenza a un'Operazione, **solo** per il dominio di coordinamento
  (`Operation.mission_ids` e `Mission.operation_id`, capitolo 6 §6.13); dalla F5-C le azioni `WAIT`, le ETA bloccate e il TOT
  (capitolo 6 §6.16); dalla F6-B1/B2 i criteri di `EndCriteria` — `winchester`, `damage_threshold`, `target_destroyed`,
  `max_duration_s`, `bingo` — e il bersaglio per `target_destroyed` (capitolo 6 §6.18-6.19); dal G2 il tipo di missione
  (categoria `TRANSPORT` o no) per l'albero del bingo; **dalla F7a** `Mission.target` (con `Target.asset_ids`), `Mission.rules.roe`,
  `MissionAsset.weapons` e il tipo di missione (per la politica d'armi aerea), tutti tradotti da `Mission_Adapter` nelle forme
  `TargetRules` e `WeaponPolicy` (capitolo 6 §6.22); **dalla F7b** le azioni `Fire_At_Point` (capitolo 6 §6.23). **Non sono letti**
  da alcun modulo di `Logic`: i ruoli degli asset (se non per le posizioni della formazione), le regole **diverse dalla ROE**
  (allerta, EMCON, reazione alla minaccia, formazione), `abort_on_threat` e `last_waypoint` di `EndCriteria`
  (verificato con una ricerca nei moduli `Logic/`; il risolutore non legge `mission`: riceve `target_rules`). La `OutcomeRule` dell'Operazione e la
  missione principale **sono lette dalla F8b**, ma da `Command/Session_Types.operation_outcome` (non da `Logic/`), che `run_session` chiama alla fine
  (capitolo 2 §2.4, capitolo 6 §6.24).
- **Esito di missione**: la regola unica `DESTROYED > COMPLETED > ABORTED(motivo) > FAILED` (capitolo 6 §6.11) produce
  tutti gli stati; **non sono prodotti** `THREAT` e `SUPPORT_MISSING` (motivi di aborto) né `THREAT` e `MISSION_ABORTED` (fine
  dell'asset: i gregari che seguono la missione che abortisce, D3.d). ~~Una missione **senza rotta** con asset sopravvissuti
  risulta `FAILED` perché manca lo stato «in corso»; l'esito di un'`Operation` non è calcolato da nessuno~~ — *superato dalla F8b*: lo stato
  `IN_PROGRESS` (interruttore `F8_IN_PROGRESS`, default acceso) sta fra `ABORTED` e `FAILED` (capitolo 6 §6.11) e l'esito d'Operazione è calcolato dalla
  sua regola (capitolo 2 §2.4). Resta vero che un'Operazione vale **per sessione**: gli ordini «permanenti» su più sessioni sono del C2.
- **`Activation.ON_EVENT` è solo dichiarabile**: `mission_start` solleva `ValueError`; condizioni sullo stato e
  re-scheduling guidato da eventi restano fuori piano (N2.d, R4 seconda parte).
- **Missioni fuori finestra** (aggiornato alla F8a): una partenza derivata anteriore all'inizio della sessione è un errore, e una rotta che
  supera la fine è **ancora ritagliata** da `run_session` (E4, `Mission_Adapter.movement_legs`), ma non più in silenzio: `run_session` emette un
  warning (capitolo 6 §6.1) e il **validatore di sessione** la rifiuta con `MISSION_BEYOND_SESSION` (capitolo 6 §6.25). I controlli di durata (default 2 h,
  massimo 4 h, nessuna sessione aperta) sono di `SessionRules` e del validatore, **non** di `run_session`, che accetta ancora sessioni aperte e di
  qualunque durata.
- **Vincolo di sessione**: un asset in **una sola** missione per sessione (un blocco può averne più).
- **Elenchi di prima stesura**: `EMCON_STATES`, `THREAT_REACTIONS`, `FORMATIONS` come nomi generici, e
  `MITER_LIMIT = 2.0` dell'offset di formazione sono stime di progetto (capitolo 2 §2.6, capitolo 6 §6.10);
  la tabella `MISSION_TYPE_POSTURES` è **in parte letta** (*corretto il 2026-11-20; la frase originale, «è solo un dato», non è vera dalla F5*): `Mission_Adapter.final_posture` ne legge la **postura di riferimento** (`Context.postures_for(...)[1]`, `Mission_Adapter.py:1616`; la funzione è a `Context.py:609`) per l'etichetta di postura finale di un asset di terra o mare che è ancora in movimento o in missione sul posto; le **posture ammesse** (`[0]`) non sono lette da nessun modulo di produzione; il secondo stadio "postura → tipi di missione" non esiste (v. §9.6 voce 37).
- **Aircraft**: 13 loadout hanno un task di supporto; ne resta **1 con `tasks` vuoto** (An-30M Recon, volutamente:
  ricognizione fotografica, `Asset/Aircraft_Loadouts.py:3620-3625`; il piano ne ipotizzava 14 da assegnare).
- **Regola A: il limite di velocità è il regime `'max'` generico**, non quello per terreno
  (`speed['off_road']['max']`): gli scenari pianificano oggi i mezzi terrestri al regime nominale su archi
  'offroad'; il vincolo per tipo d'arco va deciso con il modulo mappe. Un asset senza velocità massima nota è
  escluso dal controllo con un warning, non lo blocca (capitolo 6 §6.10).

### Limiti introdotti dalla fase F4 (2026-10-05/11, dichiarati nei docstring e in `F4_Differenze_Scenari.md`)

Sono limiti del **modello** scelti consapevolmente, ciascuno con la fase o la decisione che li riprenderà. (Due sono
stati **superati** dalla F5: `grounded` per tutta la sessione e la postura fuori dall'esito; v. sotto.)

**Dominio di coordinamento (F4b+, F4b++)** — capitolo 4 §4.28-4.29:

- **Nessun cueing del tiro**: un tiratore spara solo ai bersagli che ha rilevato *lui* (i candidati di tiro sono
  per osservatore). Assegnare un bersaglio da un sensore a un tiratore — EWR→SAM, AWACS→caccia,
  scorta→strike — è una funzionalità futura, da proporre a parte con la Fase 0 C2. Anche i tempi R-INT restano
  per intercettore: la percezione condivisa non anticipa la traccia del colpo.
- **Condivisione istantanea, senza latenza né perdite del canale**: un rilevamento, una salva in volo o un
  lanciatore noto a una forza del dominio valgono per tutte dall'istante in cui avvengono. Approssimazione
  dichiarata nei docstring di `Engagement_Resolver` e `Session_Simulator`; data link, voce e C2 non sono
  modellati.
- **Canali di intercettazione condivisi solo nello stesso istante**: due forze del dominio colpite a istanti
  diversi ma ravvicinati (meno di `salvo_window`) ricevono ciascuna i canali pieni, come una forza sola che
  subisce due eventi-salva distinti (`instant_interceptions`, capitolo 4 §4.29).
- **Nessuno scenario esercita la difesa di salva per dominio**: la fotografia è identica (328 su 328) con e senza
  la F4b++; il caso è coperto da stub nel risolutore. Nella prova fuori repository su una variante di S16 le
  corvette non intercettano per la regola R-INT.
- **Un'Operazione con missioni di lati diversi lega solo quelle dello stesso lato** (un dominio per lato, con
  un warning): scelta dichiarata, perché `SessionOrder` non conosce i blocchi e quindi non può vietarla, e
  l'Operazione è un raggruppamento di scopo, non di comando.

**Missione come unità d'ingaggio (F4b)** — capitolo 4 §4.27:

- **Una missione di un solo asset è `DESTROYED` alla prima perdita** (S19, la missione di Strike di un B-52H):
  conseguenza diretta di avere il disingaggio e la distruzione per missione; la stessa perdita non basta a
  rompere il blocco di 5 aerei.
- **Nessun legame fra il disingaggio di una missione e quello della gemella**: il dominio condivide fuoco e
  percezione, non il destino di disingaggio. ~~Un'Operazione non produce un esito comune (nessuno calcola la `OutcomeRule`).~~ *(Superato dalla F8b, corretto il 2026-11-20: il disingaggio resta per missione, ma l'**esito d'Operazione è calcolato**: `Session_Types.operation_outcome` la calcola, `run_session` la chiama a `Session_Simulator.py:3190`; v. capitolo 6 §6.24 e §9.6 voce 37.)*
- **`SessionOrder.committed` resta chiavato per blocco**: non si può impegnare una parte di *una* missione
  indipendentemente dal blocco; vale la restrizione del blocco intersecata con gli asset di ciascuna missione.
- **`morale_for` e `enemy_estimate_for` ricevono la vista di missione** (con `owner_block`), ma nessun chiamante
  di produzione li fornisce.

**Postura continua e aerei a terra (F4c, F5)** — capitolo 4 §4.30, capitolo 6 §6.14-6.15:

- **~~`grounded` vale per tutta la sessione~~** — *superato dalla F5*: `grounded` è un `GroundedSchedule` nel tempo e
  gli aerei con missione sono a terra prima del decollo e dopo l'atterraggio su una base vera (capitolo 3 §3.7). Resta
  «sempre a terra» per gli aerei senza missione.
- **Un aereo a terra resta nella posizione registrata** anche se la quota è di volo (caso `VAL-agn`, sessioni 2-3:
  i 2 A-10C a 3000 m ora non sparano): per chi chiama `run_session` direttamente la posizione non persiste fra sessioni (D1.d; dalla F8c persiste
  solo attraverso il conduttore di campagna, capitolo 6 §6.27) e il motore non porta l'aereo a terra. Un aereo con missione che parte dal parcheggio è a terra nel **primo punto** della rotta, alla
  quota di quel punto: la rotta deve cominciare sulla base.
- **Nessuno shelter/hangar**: un aereo parcheggiato è `'Soft'` come all'aperto.
- **Gli aerei a terra non hanno sensori né RWR**: non contribuiscono alla percezione della base.
- **Una fire control che non dichiara `target_grounded`** classifica gli aerei a terra come gli altri aerei
  (con un warning per run).
- **~~La postura `Defense` ... non entra nell'esito~~** — *superato dalla F5-B*: la postura di ogni asset è in
  `SessionOutcome.postures` (capitolo 2 §2.3). Resta vero che la postura `Defense` delle unità di superficie senza
  missione è **solo dichiarata**: non cambia tiro né rilevamento (nessun ROE «hold fire»).
- **La potatura per blocco dello scheduler conta ancora velocità e portata degli aerei a terra**: è
  conservativa (più coppie di blocchi esaminate, nessun contatto perso), un costo e non un errore (capitolo 3 §3.6).

### Limiti introdotti dalle fasi F5, F6 e G1-G5 (2026-10-11/18, dichiarati nei docstring e in `F4_Differenze_Scenari.md`)

Sono limiti del **modello** scelti consapevolmente o conseguenze di dati non tarati. Quelli che il Piano raccoglie al
§5, deviazione 22, come «limiti residui noti» che il piano G1-G5 si lascia aperti sono marcati con **[dev. 22]**.

**Dati e stime del modello di bingo** (capitolo 5 §5.2):

- **[dev. 22] Dati `speed_data['emergency']` del registro `Aircraft_Data` non tarati.** `consume` è letto in **kg/h** per
  deduzione (unità non documentata; coerente con il regime `sustained` e con dati reali noti) e **sottostima di circa 1/6 il
  consumo a postbruciatore pieno** per i caccia che lo hanno; `time` è di unità ignota e **non è usato**. La riserva di
  disimpegno e il consumo in ingaggio, che ne derivano, restano **STIME**. La correzione del registro (valori di
  `emergency.consume` e `time` dei 66 aerei, distinzione dei motori con postbruciatore) è un arretrato dichiarato dalla
  deviazione 17 del Piano, non fatto.
- **[dev. 22] Regola per gli aerei la cui emergenza dura meno di 5 minuti (Seconda guerra mondiale) NON implementata**:
  «emergenza per `min(300 s, time)`, poi regime `'combat'`» (indicazione dell'utente), in attesa di un `time` affidabile
  (docstring di `Fuel_Model.engagement_fuel_with_source`, capitolo 5 §5.2.8). Va deciso allora se la riserva del G1 la segue.
- **Costanti STIMATE, non tarate**: `DISENGAGE_TIME` = 300 s e `ALTERNATE_BASE_MAX_OFFSET` = 3000 m (decisioni dell'utente);
  `GLIDE_RATIO` = 10 (ordine di grandezza); `BINGO_RESERVE` = 0,10 e `BINGO_RETURN_FACTOR` = 1,2 (solo a interruttori spenti);
  `AIR_BASE_AREA_RADIUS_M` = 3000 m (area di una base per il criterio d'atterraggio: da sostituire con il perimetro reale
  quando arriverà il modulo mappe); `EPISODE_GAP` = `DISENGAGE_TIME`, legato per costruzione.
- **Consumo in ingaggio a scatto**: i 5 minuti di manovra sono consumati nell'istante della prima partecipazione, non
  distribuiti nel tempo né lungo la rotta; il consumo delle soste (attese e orbite) è pari alla **crociera**, anche per il
  loiter (sovrastima per gli aerei) e per terra/mare (sovrastima, nessun dato di consumo da fermo nei registri).

**Pianificazione e validatori:**

- **[dev. 22] I validatori `check_mission_fuel` (minimo di pianificazione) e `check_mission_bingo` (bingo a priori) NON sono
  chiamati da `run_session`**: sono del pianificatore. *Aggiornamento F8a:* li chiama ora il **validatore di sessione** (`Logic/Session_Validator`, capitolo 6 §6.25),
  chiamato a sua volta dal conduttore di campagna (§6.27); **nessun chiamante di produzione** oltre a questa catena, che ha solo test e lo scenario S30 (prima: solo test e S26). Un
  ordine che parte sotto la soglia non è rifiutato dall'esecutore: l'aereo va in bingo alla partenza; è il validatore che lo rifiuta, se qualcuno lo chiama.
- **Idoneità della base non modellata**: qualunque base aerea amica va bene (pista, elicotteri, portaerei); terreno non
  modellato (discesa rettilinea a quota 0, quota = altezza sulla base); la base è la posizione di un asset non aereo di un
  blocco `is_Air_Base()` del lato.

**Comportamento in volo:**

- **[dev. 22] Nessuna salva offensiva dopo il bingo** (scelta della F6-B2): dal rientro l'aereo resta solo bersaglio e
  intercettore, non attacca più nemmeno una minaccia che reincontra sul ritroso.
- **[dev. 22] Decisione presa alla FINE dell'episodio, non a metà**: l'episodio è risolto in blocco con i tratti di prima; il
  rientro a ritroso **ripercorre le minacce dell'andata** (in episodi nuovi, passivo); **nessun rientro per danno** (un aereo
  oltre la soglia di danno della F6-B1 resta passivo sulla rotta); **terra e mare senza bingo** (restano fermi nel punto
  d'esaurimento, nessun consumo d'ingaggio).
- **Uscita di scena sempre al punto di comparsa** (decisione dell'utente), anche se il resto della rotta in avanti fosse più
  corto o portasse fuori dalla zona delle minacce, e **solo dopo un episodio**: alla partenza (G2) un aereo senza basi non
  esce di scena ma segue le regole della F6-A (`BINGO_NO_BASE`).
- **Forza occupata per forza intera, non per asset**: una forza che entra tardi in un episodio lungo è «occupata»
  dall'inizio dell'episodio, e un suo contatto in un altro episodio dentro quell'intervallo è spostato alla fine; un aereo
  ri-pianificato che incontrerebbe una forza ancora occupata in un episodio già risolto la incontra solo dopo la fine di
  quell'episodio.
- **La formazione si può dividere**: le decisioni sul carburante sono per aereo, il rientro forzato per forza; gli aerei di una
  forza disingaggiata ancora a terra (non decollati) a `t_r` non sono ri-pianificati.
- **[dev. 22] G4a: esito degli episodi «vuoti» per finestre di aerei già distrutti**: lo scheduler non le tronca (filtra gli
  asset operativi allo stato corrente, ma le finestre calcolate all'inizio restano).
- **Durante la planata l'aereo è un aereo in volo come gli altri** (può essere ingaggiato e sparare): l'esaurimento non è
  fra i criteri di fine attività.

**Attese, presenza e fine attività:**

- **Orbita senza circuito**: l'aereo è fermo nel punto (errore di posizione pari al raggio del circuito reale, qualche km per
  un caccia); nessuna velocità d'orbita, quindi nessun effetto della cinematica sul rilevamento o sul tiro durante l'attesa.
  Il raffinamento (distanza di riferimento/zona) è da decidere (capitolo 6 §6.16).
- **In ritardo su un'ETA bloccata la missione non accelera** (warning, ETA effettiva); il TOT si applica con le attese: una
  missione con `start_time` troppo tardo non lo rispetta.
- **Bersagli `POINT`/`AREA`/`ZONE`**: `target_destroyed` **non è rappresentabile** (criterio ignorato con un warning;
  decisione 12 della F7a: non c'è nessun asset da distruggere, confermata dalla F7b anche per una missione di fuoco su posizione);
  per un `GROUP` il criterio può invece essere ristretto da `Target.asset_ids`; nel risolutore il bersaglio distrutto vede solo le
  distruzioni della propria run e degli ingaggi già risolti; nessuna latenza di valutazione dei criteri.
- **`abort_on_threat` e `last_waypoint` non letti**; `MISSION_ABORTED`/`THREAT` non prodotti.
- **[dev. 22] F6-B3 CHIUSO (2026-10-23, decisione 26 della F8, I1)**: S24-GLIDE continua a dichiarare `EndCriteria(bingo=False)` (volo che non rientra al bingo: lo scenario
  prova la planata della F6-A); con il bingo di default cambierebbero 24 delle sue esecuzioni e la planata non sarebbe più provata. Il bingo alla partenza è coperto da S26. Il
  docstring di `TestS24DryAircraft` (`Test_Session_Scenarios_S24.py:356-361`) dichiara la scelta e che il validatore di sessione **non** controlla il carburante di una
  missione con `bingo=False`. Costo: nessuna esecuzione cambiata (solo docstring).
- **S27 senza intercettori aerei veri**: il doppio ingaggio è contro siti terrestri con tiro marcatore (storia deterministica,
  nessun danno né disingaggio): non copre il caso con danno e disingaggio in mezzo (capitolo 8 §8.10).
- A fine sessione un aereo ancora in volo sul rientro ha come postura il tipo di missione, non una postura di rientro
  (`_postures_after_bingo`, `:1658-1672`).

### Regole d'ingaggio di missione (F7a, 2026-10-18: decisioni dell'utente, capitolo 4 §4.32-4.33, capitolo 6 §6.22)

Limiti dichiarati nei docstring e in `F4_Differenze_Scenari.md` («F7a»), verificati sul codice:

- **La tabella della politica d'armi è una SCELTA DI PROGETTO, non un dato tarato** (`Context.MISSION_WEAPON_POLICY`, confermata
  dall'utente il 2026-10-18 riga per riga); copre i soli tipi di missione **aerei**: **terra e mare non hanno vincoli d'arma** (valgono
  solo le ROE, che per loro sono tre: `weapon_free`, `return_fire`, `weapon_hold`). Un'arma non a registro (`test:*`) non ha vincoli.
  La tabella non distingue la CAS contro un carro da quella contro una nave. Un'arma *sempre* esclusa da una politica non si
  esaurisce mai e quindi non fa scattare il criterio `winchester`.
- **Designazione geometrica valutata alla prima decisione** (limite dichiarato, non implementato per decisione dell'utente): un
  bersaglio fuori area alla prima valutazione della coppia è escluso come un `None` della fire control (candidato esaurito per la
  finestra) anche se poi entra nell'area; S28-ZONE ha Red-In dentro la zona fin dalla partenza.
- **`priority_designated`**: la fine dell'attacco per **distruzione** vale solo per i designati *per id*, non per quelli geometrici; la
  fine per **passaggio** cerca il punto `ATTACK` sui tratti reali con tolleranza `ATTACK_POINT_TOLERANCE_M` = 1 m (rumore di
  arrotondamento, non un margine fisico); con più punti `ATTACK` vale l'ultimo; senza punto `ATTACK`, o con un punto mai raggiunto (aereo
  ri-pianificato prima, tratti troncati), l'aereo **resta in avvicinamento per sempre** (conservativo, dichiarato).
- **Priorità solo locale** (per tiratore, nessuna coordinazione fra i tiratori della missione); **nessun cueing**: la designazione non
  dà rilevamento, un designato non rilevato non è un candidato.
- **`return_fire`**: ostile = ha già lanciato contro il *dominio di coordinamento* del tiratore, non contro il tiratore; la memoria
  degli episodi è per dominio e per sessione (`hostile_of`). Il tiratore ostile è riesaminato dopo il `refire_interval`, non subito.
- **STIME dichiarate**: `Mission_Adapter.TARGET_POINT_RADIUS_M` = 500 m (raggio efficace di un `POINT` senza raggio, decisione 11);
  le costanti dei sensori e le geometrie degli scenari S28 sono **dichiarate di test**.
- **`self_escort_capability`** è un dato di registro (corretto per l'A-10C il 2026-10-18, `3cbb4226`): se manca o è `False` il loadout non ha
  autodifesa aria-aria sotto la politica; il caso negativo è coperto da un loadout di test, non da uno scenario.
- **Validazione del loadout**: `MissionAsset.loadout` diverso da `Aircraft.assigned_loadout` è `ValueError` in `_check_missions`
  (fuori dagli interruttori): chi compone l'ordine deve dichiarare lo stesso loadout dell'aereo.

### Fuoco su posizione (F7b, 2026-10-20: decisione 15 dell'utente, `Logic/Area_Fire`, capitolo 6 §6.23)

Modello **volutamente semplice**, con costanti **STIMATE** (non tarate: nessun dato d'arma le fonda), dichiarate nel codice
(`Logic/Area_Fire.py:88-98`): dispersione minima `AREA_FIRE_MIN_DISPERSION_M` = **50 m** (uniforme nel disco di raggio
`max(radius_m, uncertainty_m se ESTIMATED, 50 m)`), letalità **a soglia** con raggio letale `AREA_FIRE_LETHAL_RADIUS_PER_MM` =
**0,25 m/mm** x calibro (152 mm: 38 m), ripiego `AREA_FIRE_LETHAL_RADIUS_M` = **25 m** senza calibro nel registro; l'effetto di un colpo
entro il raggio letale è la sola `destroy_capacity` della riga del template. Limiti dichiarati:

- **solo terra e mare** (artiglieria, fuoco navale; l'azione è valida solo per missioni non aeree): un aereo non è un tiratore
  (15a) e le armi `missile` sono escluse (15e); **niente fuoco amico** (solo i nemici dell'**altro schieramento** A/B, non il `side`
  del blocco: 15d), **niente intercettazione**, **niente effetti dottrinali** (tempra, disingaggio, shock) sul lato colpito: l'esito
  ha zero forze d'ingaggio (15g);
- gli aerei **in volo** non sono mai colpiti (un impatto al suolo non li raggiunge; `area_fire_pk` dà `None`); un aereo a terra è un
  bersaglio di superficie, come nella fire control;
- **un solo evento all'impatto**: un bersaglio distrutto da un altro episodio fra `t_fire` e `t_impact` è già distrutto
  all'impatto (corretto), ma la scorta è consumata nell'ordine di applicazione anche se l'`AmmunitionEvent` porta l'istante
  `t_fire`; un nemico distrutto da un episodio già risolto con un impatto posteriore a quello dell'evento è visto come già
  distrutto;
- l'istante d'impatto che **ordina** l'evento è stimato con l'arma preferita **senza la scorta**: se all'impatto quell'arma è
  esaurita e subentra un'altra con un tempo di volo diverso, l'esito porta il suo istante e non quello d'ordinamento; un ordine senza
  arma, portata o posizione alla pianificazione, o con `t_fire` oltre la fine della sessione, non è schedulato (un warning);
- **«a secco»** significa la fine del carburante (`FuelEnd.time`, `FUEL_HALT`) a `t_fire` o prima: l'asset fermo nel punto non spara; con
  la scorta per arma non modellata il tiratore spara tutti i `rounds` richiesti;
- **ordine delle estrazioni** (parte del contratto, scelta dove il piano lasciava margine): *per colpo*, 2 per il punto
  d'impatto e poi 1 per ogni nemico a segno, in ordine di id — non tutti i punti prima e poi i danni;
- `target_destroyed` per `POINT`/`AREA` resta non rappresentabile (decisione 12 della F7a);
- nessuno scenario preesistente dichiara l'azione, quindi con l'interruttore acceso nessuna sessione precedente cambia (la fotografia a
  970 esecuzioni è rimasta identica).

### Limiti della campagna (F8, 2026-10-22/23: decisioni 17-27 dell'utente, `Logic/Session_Validator`, `Logic/Readiness`, `Logic/Session_Campaign`, capitolo 6 §6.24-6.27)

La F8 è fatta di **funzioni nuove fuori da `run_session`** (il validatore non è una regola del motore: deviazione 15 e decisione 17), quindi i suoi limiti non
sono limiti dell'esecutore ma di chi *conduce* la campagna. Dichiarati nei docstring, nel Piano (deviazione 25) e in `Proposta_F8_Sessione_Campagna.md` §5, e verificati sul codice:

- **Il ciclo di campagna non ha chiamanti di produzione.** `Session_Campaign.run_campaign_session`, `Session_Validator`, `Readiness` e `CampaignState` sono usati solo da test e dallo
  scenario S30. Il pianificatore aereo che dovrebbe «vedere solo gli asset pronti» (D6.a) **non esiste**: `Air_Resources_Assigner.get_aircraft_availability_list` è ancora uno stub
  (`Logic/Air_Resources_Assigner.py:1205-1237`, corpo senza logica; `Proposta_F8` §1.3) e `Readiness.ready_assets` non ha ancora un consumatore. Il conduttore **non è** il `Theater_Session_Manager`: non decide quali missioni dare né quando, esegue una sessione.
- **I tempi di turnaround e riparazione non sono dati tarati** (capitolo 7 §7.13). Sono ordini di grandezza di operazioni reali ricavati da una ricerca web in cui **una sola fonte è stata
  verificata sulla pagina originale** (il turnaround dell'F-35, ~3 h); gli altri valori poggiano su fonti riportate e non riverificate, su analogie (`Fighter_Bomber`, `Attacker`) o restano **STIME DI
  PROGETTO** senza fonte (`Heavy_Bomber`, `Recon`, `Helicopter`, reparti terrestri). **Il turnaround navale (48 h, `SEA_TURNAROUND_S`) è una stima informata senza fonte numerica**: la ricarica dei VLS in
  banchina non ha una durata pubblica, e per le navi senza VLS il valore reale è minore. La **riparazione navale** (72 h) vale come riparazione *temporanea in porto*: il danno grave di una nave (mesi) non è modellato.
  Un solo tempo per classe e per dominio, uguale per chi ha volato 10 minuti e per chi ne ha volati 120, o per un reparto che si è solo spostato.
- **Nessuna logistica (F8d, non fatta per decisione dell'utente).** Riarmo, rifornimento e riparazione avvengono a fine turnaround **senza consumare le scorte del blocco né dipendere dalle risorse
  della base**; `Component/Resource_Manager` gestisce sei voci generiche (`goods`, `energy`, `hr`, `hc`, `hs`, `hb`) senza legame con munizioni, carburante dei velivoli o ricambi, e il suo ciclo di
  gestione non ha chiamanti di produzione. L'utente ha chiesto che in futuro le capacità di riparazione, riarmo e rifornimento dipendano dalle risorse della base (blocchi `Production`, `Transport`, `Storage`): è un
  piano separato che richiede una tabella di conversione (STIMA), la regola del blocco che serve un asset, il comportamento a scorte esaurite e il momento in cui il ciclo gira.
- **Processi applicati all'inizio della sessione successiva, non alla `ready_at`**: fino ad allora l'asset conserva in memoria lo stato della sessione precedente (capitolo 6 §6.26). Un asset il cui
  turnaround finisce *dentro* una sessione resta non pronto per quella sessione.
- **Asset assenti dalla sessione (difetto 26, corretto in `be8559d7`; capitolo 6 §6.26)**: i record di prontezza degli asset non passati a una sessione restano nel registro, e il record
  *concluso* di un asset assente si applica alla prima sessione in cui l'asset torna. Limiti rimasti: lo stato dell'asset assente (salute, carburante) resta quello vecchio finché non torna,
  anche se il registro lo dà già pronto; un id che non ricompare più lascia il suo record nel registro per sempre (nessuna funzione di «asset ritirato»); la correzione dipende dall'identità
  degli id fra sessioni; e, come tutto il ciclo di campagna, **si vede solo negli scenari** (nessun chiamante di produzione).
- **Riparazione a gradino e lineare nel danno**: salute riportata a 100 solo alla fine, nessuna riparazione progressiva e nessuna regola per impiegare un asset parzialmente riparato.
- **Aereo `off_scene`** (uscito di scena senza atterrare su una base vera): `apply_final_positions` **non** ne cambia la posizione («rientrato a una base fuori scena», la posizione resta quella di partenza); la
  base vera è del modulo mappe/C2. Un aereo **ancora in volo** a fine sessione (possibile solo senza validatore) ha la posizione applicata con un warning: nessun movimento fuori sessione (D4.d).
- **Il registro è un dizionario di dominio senza proprietario**: `CampaignLedger` non è dentro `CampaignState` né dentro gli asset; chi conduce la campagna lo salva con `add_ledger` e lo ricarica con
  `CampaignLedger.from_dict`. Il docstring della classe `CampaignState` descrive ora anche la chiave `ledger` e i metodi `add_ledger`/`get_ledger` (voce 27 di §9.6, chiusa).
- **Le Operazioni valgono per sessione**: `operation_outcome` aggrega gli esiti di *una* sessione; le Operazioni «permanenti» su più sessioni (D4.e) sono del C2, fuori piano.
- **Sessioni disgiunte per la fine effettiva**: la sessione successiva parte non prima della fine **effettiva** della precedente (`SessionOutcome.t_end`, salve in volo comprese), non della nominale (decisione 25).
- **Sessione aperta e durata**: il validatore rifiuta la sessione aperta e quella più lunga di 4 h; `run_session` chiamata direttamente le accetta ancora. Un chiamante che salta il validatore
  può far girare un ordine non valido (accettato: è quanto fanno di proposito i test dell'esecutore; 57 delle 982 esecuzioni della fotografia di allora sarebbero state rifiutate, secondo la sonda della Proposta F8 §1.7).
- **`F8_IN_PROGRESS` è un'eccezione dichiarata alla regola dei default** (acceso, decisione 23): cambia l'esito di missione di chi prima era `FAILED` per «ancora in corso», una grandezza che la fotografia non registra.
- **`IN_PROGRESS`, `final_positions`, `movement_ends` e `operation_outcomes` non sono nella fotografia** (decisione 27): li verificano i test, non il confronto con la fotografia.
- **Costanti**: `DEFAULT_SESSION_DURATION_S` (2 h) e `MAX_SESSION_DURATION_S` (4 h) sono **decisioni dell'utente (D4.b), non stime**; i tempi di prontezza sono STIME/ricerca come sopra; nessun'altra costante nuova.

### Limiti del pianificatore di rotta e del pianificatore d'attacco (2026-09-26/27, commit `815dc35f`/`6754bf1c`)

Non fanno parte del motore DES in senso stretto (v. capitolo 7, §7.8-7.9), ma ne alimentano
l'input (§4.20) o condividono lo stesso schema di volumi (`ThreatAA`/`DetectionThreat`); raccolti
qui perché dichiarati esplicitamente nel codice come punti aperti:

- **`Contact_Scheduler.route_threat_windows` resta senza consumatori di produzione**: sia il
  pianificatore di rotta (`Logic/Air_Route_Manager.py`, metriche di rilevamento del `Path`) sia il
  pianificatore d'attacco (`Logic/Weapon_Delivery._evaluate_exposure`) usano l'intervallo analitico
  più veloce `Air_Route_Manager._segment_cylinder_interval` — geometria sympy della funzione del
  capitolo 3 resta disponibile, ma su segmenti rettilinei dà lo stesso risultato e nessun
  chiamante di produzione la esercita ancora.
- **Geometria di picchiata/cabrata isolata dalla balistica**: `plan_attack_profile` valuta
  l'esposizione alle minacce sul tratto IP → sgancio → uscita a quota e velocità **costanti**; il
  profilo (livellato/picchiata/cabrata) entra solo nel calcolo di gittata e tempo di caduta
  (`Weapon_Delivery` livello 1), non nella traiettoria usata per calcolare quanto tempo l'aereo
  passa dentro un volume di minaccia.
- **La sfera di portata del DES non ha una distanza minima**: sia per il controllo di portata di
  §4.17 sia per la gittata delle bombe di §4.20, un aereo già sopra (o vicinissimo a) il bersaglio
  risulta "in portata" per costruzione — nessun vincolo geometrico impedisce uno sgancio a distanza
  quasi nulla.
- **Clamp della quota/velocità fuori dalla finestra di rilascio**: sia `bomb_engagement_estimate`
  (DES, §4.20) sia `plan_attack_profile` (pianificazione, §7.9) portano un tiratore fuori
  inviluppo al bordo ammesso più vicino invece di rifiutare il tiro — scelta dichiarata, identica
  al comportamento noto dell'IA di DCS ("will choose closest altitude"), non un errore silenzioso.
- ~~**Dati di rilevamento mancanti per alcuni asset** (decisione D-4, sospesa): ZSU-57-2 e M163-VADS
  non hanno sensori nei registri, quindi `build_detection_threat` restituisce sempre `None` per
  loro; i dati EWR dedicati e il sensore visivo di ripiego (D-4b/c) restano da ricercare separatamente.~~
  **FATTA il 2026-11-04** (D-4c `37816355` per il visivo, D-4b `cbc75634` per gli EWR, con i limiti dichiarati nella sezione «Limiti dei sensori EWR e visivo (D-4b/D-4c)» più sotto): `build_detection_threat` restituisce un volume
  di 6 km per ZSU-57-2 e M163-VADS e uno per ciascuno degli otto EWR del nucleo e, dal 2026-11-05, dei sette siti fissi (15 in tutto); `None` resta per i mezzi senza sensori aria, e per i due a vista con l'interruttore `D4C_VISUAL_SENSOR` spento.
- **Reti di sensori/cueing EWR→SAM (D-7) fuori perimetro**: ogni sito calcola il proprio
  rilevamento in isolamento; un EWR che passa una traccia a un SAM lontano non è modellato.
- **Attraversamento a corda limitata del solo rilevamento (D-5, opzione 2): fatti la legge e la metrica, non il blocco C.**
  Dal 2026-11-06 il risolutore ha la legge di permanenza (`dwell_factor`, dietro `D5_DWELL_TIME`, acceso di default dal 2026-11-18) e il pianificatore
  la stessa legge nelle metriche di rilevamento (`effb0dcf`; v. «Permanenza nel volume (D-5)» più sotto); resta **non fatto** il
  blocco C (l'«attraversamento a corda limitata» come volume del pianificatore, decisione DW-7).
- ~~**KGBU-2AO/2PTAB/96r senza dati di rilascio**~~ (RISOLTO 2026-09-28, v. §9.1).

### Limiti dei sensori EWR e visivo (D-4b/D-4c, 2026-11-04, commit `cbc75634` e `37816355`; blocco C dei siti fissi, 2026-11-05, commit `efa8f353`)

Dichiarati dalla Proposta (`Proposta_Dati_Sensori_EWR_Visivo.md` §5; per il blocco C `Proposta_Dati_Sensori_EWR_Siti_Fissi.md` §5.2) e nei commenti dei record; qui verificati sul codice dove si può, e segnati come **non verificati** dove dipendono da fonti esterne. Il capitolo 7 §7.12 dà i dati, il capitolo 3 §3.5 la lettura.

- **Il DES non ha orizzonte radar.** `acquisition_range` è insieme la `R` della legge di Pd del DES (`detection_probability`, `Logic/Engagement_Resolver.py:1215`) e il raggio nominale del cilindro del pianificatore, che lo taglia con l'orizzonte
  (capitolo 7 §7.8). Nel DES **nulla** taglia la portata con la quota: nessuna occorrenza di un orizzonte radar in `Contact_Scheduler`, `Engagement_Resolver` e `Session_Simulator` (ricerca fatta per questo aggiornamento; il commento `Engagement_Resolver.py:1872-1881` dice che oggi c'è «solo la SFERA»: commento rimasto indietro, perché la VA, spenta di default allora e **accesa di default dal 2026-12-03**, aggiunge all'**ingaggio** la fascia di quota nel tempo (il commento è ancora a `:1928` a `5140d5e8`), §9.1 «Quota nel volume d'ingaggio»; resta vero che nessun orizzonte radar taglia il **rilevamento**).
  **Un EWR vede quindi a piena `acquisition_range` anche un aereo radente**: nel pianificatore, con antenna a 20 m, un P-18 a 500 m ha un orizzonte di circa 110,6 km (calcolo dalla formula di §7.8) contro i 60 km del suo `acquisition_profile` a 500 m (**circa 1,8 volte**), nel DES la sovrastima è più grande perché non c'è alcun taglio.
  **Per i siti fissi il caso è più forte**: con portate di 300-400 km (AN-FPS-117 330, AMES-Type-80 390, Mammut 300, P-14-Lena 400) un sito apre nel DES finestre di contatto con aerei a centinaia di chilometri, anche radenti. **Il costo di calcolo di queste finestre non è stato misurato**: nessuno scenario della fotografia contiene un sito, quindi nessuna misura esiste (capitolo 3 §3.5).
  Ogni record ha **un solo** `acquisition_range`, quello di fonte per la quota e il bersaglio dichiarati nel suo commento (decisione 7, opzione (a): un `R` alla quota di crociera dove la fonte lo dà, altrimenti il massimo non qualificato).
- **La curva portata-quota resta una Proposta a parte** (opzione (c) della Proposta §2.4: leggerla nel DES e nel pianificatore cambierebbe la legge del motore). Il dato di fonte è **conservato ma non letto da nessun codice**: `acquisition_profile`, presente solo in **sei** record su quindici: quattro del nucleo
  (SCR-270, P-18, 1L13, 55Zh6) e due siti fissi (AMES-Type-7 `((150, 16), (6100, 140))`, Wassermann `((50, 35), (6000, 190))`); Freya, P-12, P-37, AN/TPS-43 e gli altri cinque siti fissi hanno solo una portata unica (non un profilo).
- **Notte e meteo non distinguono il sensore**: il fattore di degradazione è unico (`NIGHT_DETECTION_FACTOR = 0.7`, `Logic/Engagement_Resolver.py:592` a `fd2af921`; era `:567` a `a389cadb`) e la finestra di contatto non porta il sensore. Il **visivo di notte resta al fattore unico 0,7**: per la ZSU-57-2 le fonti dicono «tiro notturno impraticabile» e per entrambi i mezzi
  «solo tempo sereno» (`Ricerca_Sensore_Visivo_ZSU57_M163_2026_10_29.md`, **non rilette alla fonte primaria**), quindi la portata visiva è con ogni probabilità sovrastimata di notte e con meteo avverso. Una correzione per sensore resta da proporre (richiede che la finestra di contatto porti il sensore, v. «La Pd non distingue radar da ottico»).
- **Valori stimati o deboli che entrano nel codice** (tutti dichiarati come tali nei commenti dei record; nessuno è un dato tarato):
  - visivo `acquisition_range` **6 km** per ZSU-57-2 e M163-VADS: **STIMA, confidenza bassa** (Howell/DC-3 in scala, intervallo plausibile 3-8 km); nessuna fonte dà la portata di scoperta dei due mezzi;
  - `EFFECTIVE_EARTH_RADIUS_FACTOR['visual'] = 1.0` (linea di vista geometrica): **STIMA dichiarata**, irrilevante finché la portata resta 6 km (l'orizzonte non limita mai);
  - **55Zh6** 400 km: fonte di seconda mano, quota 20 000 m, confidenza **media-bassa**, possibile confusione con il Nebo-U; **AN/TPS-43** 440 km: massimo non qualificato, confidenza **bassa-media**;
  - **Freya** 120 km (contraddizione 120/160/200 fra le fonti); **1L13** 250 km («non inferiore a», in contraddizione con la stampa, anno di servizio 1984 contro ~1990); **SCR-270** 160 km riferito a **un bombardiere** (sovrastima contro un caccia); P-12 200 km e P-37 280 km senza bersaglio né quota qualificati;
  - `reliability` `{'mtbf': 45, 'mttr': 4}` **generica del registro, uguale per tutti gli otto radar del nucleo e per sei dei sette siti fissi** (decisione 12 dell'utente): non è un dato di fonte (i valori di fonte, MTBF 140 h del P-18 e MTBCF >250 h del 55Zh6, sono solo nei commenti). **Eccezione: AN-FPS-117**, `{'mtbf': 2000, 'mttr': 0.75}` **da fonte** (Lockheed) ma entrambi **limiti** (MTBF «oltre 2000 h», MTTR «meno di 45 min» convertito in ore, decisione C-2): l'unico EWR con entrambi di fonte;
  - **tutti i campi non-sensore** degli EWR (dimensioni, costo, autonomia, velocità, comunicazioni), prodotti da `_ewr_support_fields`: stime di schema (per i siti fissi: 30 x 10 x 20 m, 50 t, costo 10 M$, e `range` 1 km come **SEGNAPOSTO**, non un'autonomia; la velocità 0 è invece un dato vero). **Altezza d'antenna**: 20 m (costante `SENSOR_HEIGHT_EWR_M`, **stima**) per **11** EWR su 15; i quattro che la dichiarano sono lo SCR-270 (16,8 m, dedotti da 55 ft) e tre siti fissi (Chain-Home 73 m, Wassermann 37 m, AMES-Type-80 11,4 m, **dedotti**, da leggere come **limiti superiori**);
  - **Mammut 300 km e P-14-Lena 400 km**: fonti **deboli trattate come stima** (bersaglio non qualificato; confidenza media-bassa e bassa-media; altre fonti danno per il P-14 40-540 km e 593 km strumentali, e per il Mammut 325 km in una tabella tecnica). Gli altri cinque siti sono di fonte a confidenza media (FPS-117 media-alta): Chain-Home 160 km (contraddizione 160/190, bombardieri), AMES-Type-7 140 km (bombardiere a 6100 m: a quota maggiore la portata reale è probabilmente maggiore), AMES-Type-80 390 km (440 km dell'infobox non usati),
    Wassermann 190 km (**a 6000 m**, non 10 000: probabile sottostima a quota di crociera; i 300 km sono strumentali e non usati), AN-FPS-117 330 km (Pd 80 % contro 1 m², quota non specificata; letto via un riassunto di ricerca, il PDF non era estraibile);
  - `multi_target_capacity` 0 degli EWR **significa «non trovato», non «nessun bersaglio»** (fa eccezione il P-18 con 10).
- **ZSU-57-2: «tiro efficace solo a veicolo fermo»** (fonte di confidenza bassa-media): **non modellato**. **Radar WWII a lettura manuale** (Chain Home, AMES-Type-7, Wassermann, Mammut, Freya, SCR-270): nessuna latenza di tracciamento o di *plotting*, l'EWR è «istantaneo» come ogni sensore del DES.
- **Gli RWR non identificano gli EWR**: un EWR emette (`emits_radar` vero) ma `sam_category` è `None` (i suoi `roles` non contengono `LORAD`/`MERAD`/`SHORAD`/`AAA` e non ha armi SAM) e resta fuori da `default_rwr_catalogue` (`Context/Air_Defense_Efficacy.py:523-552`, `:697-698`); il flag `ewr` di
  `Aircraft_Rwr_Data` resta senza effetto (capitolo 7 §7.10).
- **Niente cueing EWR→SAM (D-7)**: un EWR **rileva** e, secondo la Proposta (§1.3, sonda E-4), alimenta la percezione condivisa del dominio, ma nessun tiratore usa la sua traccia; non abilita nessun SAM. È coerente con il limite «cueing» del dominio di coordinamento (capitolo 4 §4.28-4.29; §9.1 «Limiti introdotti dalla fase F4»).
- **Rilevamento ≠ intercettazione**: né il sensore visivo né gli EWR creano volumi d'intercettazione. La variante `vads_high` di S31-VISUAL lo verifica nel DES: il M163 vede a 6 km un aereo a 3000 m, ma il suo cannone arriva a 1000 m di quota e non spara (capitolo 8 §8.13).
- **Combat score**: `visual` non entra in nessuno score del registro (scelta deliberata, per non spostare la normalizzazione globale), quindi il combat score di ZSU-57-2 e M163-VADS **non riflette la capacità di vedere**. La categoria EWR è **esclusa** dalla popolazione globale del combat score (G2, senza interruttore) e il risultato globale è saturato in [0, 1];
  si **spostano** invece gli score globali `radar`, `weapon`, `reliability` e `availability` dei record preesistenti (per esempio il P-18 diventa il nuovo massimo radar), che secondo la Proposta (§1.4) **nessun codice consuma** (ricerca della Proposta, non rifatta): un consumatore futuro dovrà tenerne conto o estendere G2.
- ~~**Siti fissi (blocco C della Proposta) non fatti**: Chain Home, AMES Type 7/80, AN/FPS-20, AN/FPS-117, P-14, Wassermann, Mammut. Prima va deciso il modello dell'installazione fissa (un `Vehicle` a velocità 0, con il vincolo di schema `range > 0` da conciliare, oppure una `Structure` dotata di sensore).~~
  **FATTA il 2026-11-05** (`efa8f353`, `Proposta_Dati_Sensori_EWR_Siti_Fissi.md`, decisioni dell'utente C-0..C-4): **modello A**, sette siti come `Vehicle` immobile con il marcatore `fixed_site` (capitolo 7 §7.12): AN-FPS-117, Chain-Home, AMES-Type-7, AMES-Type-80, Wassermann, Mammut, P-14-Lena. **L'AN/FPS-20 è escluso** (decisione C-0: fonte contraddittoria, 322 o 407 km,
  entrambe non qualificate, confidenza bassa). Velocità 0 nei tre regimi (dato vero), `range` 1 km come segnaposto di schema (richiesto da `range > 0`); un test esistente è stato adattato (capitolo 8 §8.13). **Niente `Structure`**: oggi `Asset/Structure.py` **non ha** `detection_range` (verificato con `grep`) e una migrazione futura (opzione B) richiederà **codice**, non solo dati, anche se il marcatore la rende meccanica nel registro.
  Limiti rimasti, tutti **dichiarati e non risolti**:
  - **L'immobilità non è imposta dal motore** (decisione C-4): la velocità 0 esclude il sito dalla regola A di `check_mission_speed` con un warning (`Logic/Mission_Adapter.py:1188-1194`, perché `_max_speed` dà `None` per una velocità 0, `:1141-1149`) ma non lo blocca. Una missione che lo muovesse lo farebbe muovere alla velocità pianificata, e con `range` di 1 km la F6-A troncherebbe i tratti
    quando il carburante finisce: effetto collaterale del segnaposto, non un meccanismo voluto (lo dichiara la Proposta, §5.2 punto 1; **nessun test né sonda del manuale lo riproduce**). Oggi nessuno scenario né inventario di campagna assegna missioni agli EWR (decisione 17, non ricontrollato nei file). Una regola di immobilità (per esempio una violazione nuova di `Session_Validator`) sarebbe una **Proposta separata**, dietro un interruttore.
  - **Nessun orizzonte radar nel DES**: portate di 300-400 km anche per bersagli radenti e **costo di calcolo delle finestre di contatto non misurato** (v. sopra e capitolo 3 §3.5).
  - **Copertura angolare non modellata**: il Mammut (arco di circa 100 gradi) e il Chain-Home (circa 150 gradi) sono trattati come **omnidirezionali**; il core non ha settori di scoperta.
  - **Torri non rappresentate**: le dimensioni del sito sono una stima generica (classe `'big'`), quindi il bersaglio non è alto 110 m (Chain-Home); la **vulnerabilità** del sito all'attacco **non è tarata**.
  - **Siti WWII a lettura manuale** senza latenza di plotting (v. sopra); gli RWR non li identificano (`sam_category` `None`) e non c'è **nessun cueing** EWR→SAM (D-7, fuori perimetro).
  - **Score spostati**: la categoria EWR passa da 8 a 15 record, quindi gli score di **categoria** degli otto mobili si spostano; si spostano anche altri score globali (il minimo di velocità diventa 0, l'AN-FPS-117 è il nuovo massimo di MTBF). **Nessun consumatore oggi** (ricerca della Proposta, non rifatta): un consumatore futuro dovrà tenerne conto.
- **Inventari di campagna EWR vuoti** (decisione 17): i quindici modelli esistono nel registro ma nessun inventario di `Initial_Context`/`Actual_Context` li schiera (**non ricontrollato** nei file).
- **Nessun EWR in nessuno scenario della fotografia**: la fotografia non ha un'unità EWR (lo scenario EWR con SAM e cueing appartiene alla D-7): l'unico riscontro nel DES è il test `test_ewr_in_a_session_detects_and_never_fires`, che asserisce solo l'assenza di tiri (capitolo 8 §8.13).

## 9.2 Divergenze fra il codice e la wiki di progetto

Verificate confrontando il codice a HEAD con i tre documenti indicati come fonte
(`Analysis/WIKI_LLM_SIMULATION/wiki/decisions/virtual-session-engine-des.md`,
`risolutore-ingaggio-salva-fase4.md`, `soglie-disingaggio-e-attrito-aggregato.md`). Il codice
prevale; qui si segnala dove il testo della wiki, letto alla lettera, descrive un comportamento
diverso da quello implementato.

### D1 — Re-scheduling dopo disingaggio: la proposta originale (P1) è oggi realizzata a livello di sessione, per gli aerei

Il corpo della decisione P1 in `soglie-disingaggio-e-attrito-aggregato.md` (§"P1 — Soglia di
disingaggio come esito di ingaggio di prima classe") dice testualmente: *"al superamento,
l'ingaggio termina con esito `DISENGAGED` distinto da `DESTROYED`, e **la forza che si
disingaggia rientra nello scheduler dei contatti con una nuova rotta** (non sparisce)"*.

**Fino a `84a47670` il codice non faceva questo**: il docstring di `Logic/Engagement_Resolver.py` (oggi a `:461-464`, riscritto il
2026-10-19 da `d1686b28`; allora diceva «rimandato») dichiarava esplicitamente che il **re-scheduling delle finestre** (di cui il rientro nello scheduler
con una nuova rotta è un caso) è la **seconda parte di R4, rimandata** — non Fase 4. Il blocco di
stato in cima a `soglie-disingaggio-e-attrito-aggregato.md` (`status: accepted`, aggiornato
2026-09-23) e il blocco equivalente in `risolutore-ingaggio-salva-fase4.md` §"Punti aperti —
RISOLTI" registrano correttamente che "R4: re-scheduling ora o rimandato → **rimandato** ...al
primo consumatore reale". Il corpo originale della proposta P1, però, non è stato riscritto per
riflettere questa decisione successiva.

**Dal G4b (2026-10-17) la divergenza si è ridotta, ma non è sparita.** La forza **aerea** disingaggiata rientra
davvero: dalla fine dell'episodio gli aerei di missione ripercorrono la rotta a ritroso fino alla base di partenza o a una
base alternativa (o, comparsi in volo senza basi, fino al punto di comparsa, dove escono di scena), i loro tratti sono
sostituiti e lo scheduler è rieseguito per i contatti rimasti (capitolo 6 §6.20) — cioè *«rientra nello scheduler con una
nuova rotta»*, ma **per decisione dell'orchestratore, fra due episodi, e non dentro `resolve_engagement`**, che resta a
stato ombra e non muta rotte. Per le forze **terrestri e navali** vale ancora il comportamento di prima (solo segnalate,
dal G4a passive negli episodi successivi). Il docstring del risolutore (`:461-464`) descrive solo la parte del
risolutore ed è corretto alla lettera; dal 2026-10-19 (`d1686b28`) dice anche che «dal G4b li fa la sessione», quindi non è più
ambiguo (voce 18 di §9.6): vale comunque la lettura di §9.1 e del capitolo 4 §4.9.

### D2 — Nessun'altra divergenza sostanziale trovata

Il resto dei tre documenti (decisioni Q1-Q3, R1-R4 prima parte, P1 negli esiti/soglie, P3) è
coerente con il codice a HEAD punto per punto, per quanto verificato nella stesura di questo
manuale: soglie di dottrina in `Context/Doctrine.py` come dichiarato; saturazione con funzione
dedicata (`Military.salvo_interception_capacity`, distinta da `air_defense_power`) come
dichiarato in R1; munizioni per asset senza rifornimento nel motore come dichiarato in R3;
congelamento del payload come dichiarato in R4 prima parte; batteria S1-S19 con la stessa regola
dichiarata in P3 (composizione e domanda, mai numeri precalcolati).

## 9.3 Punti di estensione (dove agganciare sviluppi futuri)

Riassunto operativo per chi estenderà il motore, con il punto esatto del codice:

| Estensione | Punto di aggancio |
|---|---|
| Selezione arma dai registri | **Fatta** (`Logic/Fire_Control.make_registry_fire_control`, capitolo 4 §4.16), con ordine di preferenza Pk/costo dal 2026-09-26, cannone di bordo candidato dal 2026-09-26 (§4.16bis) e gittata/tempo di caduta reali per le bombe dal 2026-09-27 (§4.20); resta da fare: modulare la Pk con la posizione nell'inviluppo di tiro (distanza, aspetto), (i dati di rilascio delle KGBU, ora KMGU-2*, sono stati aggiunti il 2026-09-28, D4 chiusa). |
| Scorta per modello d'arma | **Fatta** (`Asset/Weapon_Stores.py`, decisione A1/A3, capitolo 4 §4.19, capitolo 7 §7.6), cannone di bordo incluso dal 2026-09-26 (decisione A2); resta da fare: far precedere il controllo di portata alla scelta per scorta (v. §9.1). Il filtro missione/bersaglio (decisione A4) è **fatto dalla F7a** (riga «Filtro armi e bersagli espliciti»). |
| Fog-of-war reale | **Fatto come fabbrica del fattore, non collegato di default** (`region_recon_detection_factor`/`recon_detection_factor_fn`, capitolo 4 §4.18, composto con il meteo tramite `combine_detection_factors`; **nessun codice di produzione lo passa a `run_session`**, v. §9.1 «Fog-of-war reale», precisazione del 2026-11-20); resta da fare: un criterio di "non visto" più stringente (es. `position is None` nel report) per una nebbia meno "debole" (v. §9.1), e la correzione del bug di `Region.get_blocks_by_criteria(category='Military')` (`Context/Region.py:291-301`, v. §9.1) che la sessione di lavoro ha trovato ma non corretto. |
| Volumi di rilevamento e intercettazione nel pianificatore di rotta | **Fatto** (`Logic/Air_Route_Manager.py`, `ThreatAA`/`DetectionThreat`, `ThreatMode.AVOID_DETECTION`, capitolo 7 §7.8); **dati EWR (otto radar mobili/semimobili, D-4b) e sensore visivo per ZSU-57-2/M163 (D-4c) fatti il 2026-11-04, e sette siti EWR fissi (blocco C della D-4b, AN/FPS-20 escluso) il 2026-11-05**, con i limiti di §9.1 «Limiti dei sensori EWR e visivo»; resta da fare: curva portata-quota dei radar (Proposta a parte), imposizione dell'immobilità dei siti fissi (Proposta separata, decisione C-4), migrazione dei siti a `Structure` (opzione B, richiede codice), reti di sensori/cueing EWR→SAM (D-7), attraversamento a corda limitata del solo rilevamento (D-5 opzione 2), cambio di quota per aggirare un volume di rilevamento (ricostruzione alla nuova quota, proposta §3.6 Attività D). |
| Pianificatore d'attacco (quota e profilo di sgancio) | **Fatto** (`Logic/Weapon_Delivery.py`, `Command/Attack_Types.py`, capitolo 7 §7.9; il DES ne **riusa la balistica** (livello 1, §4.20) ma **non legge il profilo**: ricalcola gittata e tempo di caduta alla quota corrente del tiratore, v. §9.6 voce 34); resta da fare: collegare `MissionAsset.attack_profile` (campo già presente, capitolo 2 §2.6) al motore — dalla F7a ne è letta **solo l'arma** (`AttackProfile.weapon` è l'arma designata implicita, `MissionAsset.designated_weapons`), non la quota né il profilo di sgancio —, missili aria-superficie (fuori scope dichiarato), geometria di picchiata/cabrata nel tratto d'esposizione (v. §9.1). |
| Missione come unità d'ingaggio | **Fatta** (F4b, `a4d8acf0`): vista di forza per missione `Mission_Adapter.MissionForce` (`:1649-1746`) passata a `resolve_engagement`, che accetta "qualunque oggetto con `assets`, `side`, `name`" (docstring `:4318-4322`); il `mission_id` entra nell'RNG attraverso l'`event_id` dell'ingaggio (`Logic/Session_Simulator.py:2801`); la verifica su `morale_for`, `enemy_estimate_for`, soglia di rottura e `committed` è fatta (capitolo 4 §4.27). Dalla F5-F6 il motore legge anche attese, TOT, criteri di fine e il bersaglio dei criteri (capitolo 6 §6.16, §6.18); **dalla F7a** legge anche bersaglio, ROE e armi designate, mediante `Mission_Adapter` (capitolo 6 §6.22), e dalla F7b le azioni `Fire_At_Point`; resta da fare: usare i ruoli degli asset e le regole diverse dalla ROE (allerta, EMCON, reazione alla minaccia, formazione). |
| Dominio di coordinamento: cueing e latenza | **Fatto** il dominio (fuoco, percezione, difesa di salva: F4b+/F4b++, capitolo 4 §4.28-4.29). Resta da fare: il **cueing** del tiro (un sensore che assegna un bersaglio a un tiratore: EWR→SAM, AWACS→caccia, scorta→strike) e una **latenza/perdita** della condivisione, entrambi con la Fase 0 C2; i candidati di tiro per osservatore (`candidates`) sono il punto d'aggancio. |
| Postura continua, presenza, attese | **Fatte** (F4c, F5-A/B/C): `GroundedSchedule` (capitolo 3 §3.7), presenza prima e dopo la rotta (`Mission_Adapter.movement_legs`, capitolo 6 §6.15), azione `WAIT`, ETA bloccate e TOT per missione (`mission_holds`, capitolo 6 §6.16), postura nell'esito (`SessionOutcome.postures`); resta da fare: circuito geometrico dell'orbita (raggio e velocità d'orbita nella `MissionAction`), shelter/hangar per gli aerei parcheggiati, perimetro reale di una base al posto di `AIR_BASE_AREA_RADIUS_M` (modulo mappe). |
| Carburante e fine missione | **Fatti** (F6-A, F6-B1, F6-B2, G1-G5): `Fuel_Model` per tratto e nel tempo (capitolo 5 §5.2), criteri di `EndCriteria` come «fine di attività» senza cambio di rotta (capitolo 4 §4.31), `MissionOutcome` completo con regola unica, bingo con albero di decisione, consumo in ingaggio, episodi e ri-pianificazione (capitolo 6 §6.17-6.20); resta da fare: taratura del registro `emergency` (`consume`, `time`, motori con postbruciatore), regola WW2 per l'emergenza di durata inferiore a 5 minuti, salve offensive dal bingo, rientro per danno, `abort_on_threat`, idoneità delle basi per tipo d'aereo. |
| Validazione di pianificazione (F8) | **Fatta** (F8a, `c1182d8a`): `Logic/Session_Validator.validate_session`/`check_session` chiamano `Mission_Adapter.check_mission_fuel` e `check_mission_bingo` (capitolo 6 §6.19, §6.25) con lo stato della campagna (registro, basi del lato). Resta da fare: un **chiamante di produzione** del validatore (il pianificatore aereo / il futuro C2: oggi lo chiama solo il conduttore di campagna, usato da test e S30) e il suo uso come filtro su `Readiness.ready_assets`. |
| Filtro armi e bersagli espliciti | **Fatto** (F7a, `9f87a3ad`): involucro di `fire_control` per missione (`Fire_Control.restrict_by_policy`, capitolo 4 §4.33) e regole di bersaglio nel risolutore (`TargetRules`, §4.32), con i filtri di test di S19AD sostituiti. Resta da fare: politica d'armi per terra e mare (`Fire_Support`, `Shore_Bombardment`: chiavi già presenti con `None`), designazione geometrica rivalutata nel tempo, priorità coordinata fra i tiratori. |
| Fuoco su posizione (salva su area) | **Fatto** (F7b, `dcedc541`): `Logic/Area_Fire.py`, evento di sessione `AREA_FIRE_EVENT`, arma da `Fire_Control.area_fire_weapon` (capitolo 6 §6.23, capitolo 4 §4.34). Punti di aggancio per estenderlo: costanti STIMATE da tarare (`AREA_FIRE_*`), tiratori aerei (bombardamento di un punto), armi `missile`, intercettazione, effetti dottrinali sul colpito, fuoco amico. |
| Alimentazione di morale e stima del nemico | Fornire `morale_for`/`enemy_estimate_for` a `run_session` da `Block.morale` corretto (decisione D9) e dalla ricognizione/C2 (capitolo 4 §4.21). |
| Settori RWR, `ewr`, `confidence` | Consumo nel modulo rotte/evasione e in un futuro SEAD (`Asset/Aircraft_Rwr_Data.py`, capitolo 7 §7.10). |
| Bersagli intercettabili dalle difese aeree (BI) | **Fatti** (blocchi 1-3, `61df9437`, `0f275d55`, `8ac1b0f7`): classi e flag nei `MISSILES_ASM`, `Fire_Control.munition_class`/`intercept_domains_for`, `ShotSpec.intercept_domains`, filtro `_admissible`, **acceso il 2026-12-01** (`b03e611e`/`b7a76cb2`, fotografia nuova `1b1d8251`, 7 esecuzioni cambiate; era spento) e **senza interruttore dal 2026-12-03** (`BI_AD_TARGET_RULE` eliminato: `a9b0d30a`, merge `93d0967b`, fotografia nuova da 1203 `402da00b`, 0 esecuzioni cambiate, 16 `_off` di S35 tolte), S35-ADTGT e `TestS35L1UnseenLauncher` (capitolo 4 §4.24). Resta da fare: un'RCS o una soglia di dimensione al posto del flag, il criterio di dimensione anche per le difese terrestri (BI-12 (b): una riga in `intercept_domains_for`), un missile balistico a registro (la revisione di S35 per la L1 rivista è **fatta**: v. la riga seguente). Limiti in §9.1 «Bersagli intercettabili dalle difese aeree». |
| Regola L1 rivista (bersaglio immediato dentro la zona dell'arma) | **Fatta, ACCESA e SENZA INTERRUTTORE (2026-11-25)**: blocchi 1-3 `a1559ad9`, accensione `3bd4058b`, fotografia nuova `79e500e9`, pulizia `13046d5f`/`b0e3f813`/`436a0ef0`/`85c7b8cc`, merge `bbaa61c1` (capitolo 4 §4.24): `Mobile.interceptor_envelopes` (`Asset/Mobile.py:1139-1216`), `_may_intercept` e `_immediate_target` (`Logic/Engagement_Resolver.py:3725-3753`, `:3780-3812`); suite `Ran 4991` `OK`, confronto `IDENTICAL` (1219). Resta da fare: **(1) punti di dottrina PD-1 e PD-2** (missile già in volo, lanciatore abbattuto prima della risoluzione); **(2) upgrade UF-1** (ROE a tempo `_is_deferred` nella condizione (2), dietro un interruttore proprio spento) **e UF-2** (tipo di guida del missile: campo opzionale in `ShotSpec`, dati di guida nei registri, interruttore nuovo spento); **(3)** bersaglio immediato per **dominio** invece che per asset (richiede il quadro condiviso della Fase 0 C2, R-2); **(4)** uno scenario che eserciti il ramo «rilevato, a portata, dentro la zona» (Q-L1-4 opzione B, «S37», in una Proposta separata). Limiti in §9.1 «Regola L1 rivista». |
| Permanenza nel volume (D-5) | **Fatti la legge** (`Engagement_Resolver.dwell_factor`, capitolo 4 §4.36), la metrica del pianificatore (`Air_Route_Manager`, capitolo 7 §7.8), i **dati `dwell_time_s` per 53 modelli** (DW-9 rivista: SAM/AAA, TVD e vista, EWR, navi, AWACS; 24 dei 43 nuovi sono stime [S]; aerei non AWACS esclusi) e **l'accensione dell'interruttore `D5_DWELL_TIME`** (2026-11-18, `ef8f657e`; fotografia allora installata, di 1103 esecuzioni, che non mette alla prova la legge con i dwell reali) e la **serie S36** (2026-11-18, `e107da28`, `72cd0d5a`, `e824d9eb`: 116 esecuzioni `NEW` e 29 + 2 + 5 test che la provano sulle `Detection` con i dwell reali; **la fotografia da 1219 è stata installata il 2026-11-19**, `fdb78b86`, su richiesta dell'utente, e **sostituita il 2026-11-20** da una nuova da 1219 con la Pd al bordo a 0,2, `a910dc15`). Resta da fare: (0) se si vuole, **estendere la voce `detections` ad altre unità** o provare con i dwell reali i sensori oggi fuori dalla fotografia (Shilka, Gepard, Osa, Tunguska, Roland, Kub, M163, Strela-1, Chaparral, M6, gli altri EWR, le altre navi, E-2D, A-50); (0bis) i **tre limiti residui** di S36 (`range_type`, taglio di sessione, pianificatore insensibile alla D-5: v. §9.1; il terzo, se si vuole cambiarlo, è una Proposta separata); **il taglio di sessione è verificato con sonde il 2026-11-19** (due estrazioni indipendenti per un passaggio a cavallo di due sessioni, la legge non è additiva; il rilevamento non passa da una sessione alla successiva; **nessuna regola proposta**: una memoria del passaggio fra sessioni sarebbe una Proposta separata con interruttore; numeri di sonde temporanee non rieseguibili dalla suite, v. §9.1 «Taglio di sessione e sessioni concatenate»); (0ter) **Pd sul bordo della portata: FATTA e ACCESA il 2026-11-20** (`Proposta_Pd_Bordo_Portata.md`, blocchi `598af98e`, `4fbf8b4b`, `fd2af921`; `PD_EDGE_RECALIBRATION = True`, Pd al bordo **0,2, stima senza fonte**, prima 0,5; fotografia nuova `a910dc15`, 716 esecuzioni cambiate su 1219: v. §9.1 «Pd sul bordo della portata»); **resta da fare**: una **fonte** per il valore (oggi è il centro dell'intervallo atteso dall'utente), una costante **per sensore** o la dipendenza dalla **sezione radar** del bersaglio (ipotesi (b) e (c), rinviate), eventualmente l'eliminazione dell'interruttore (criterio degli interruttori, capitolo 6 §6.21: non deciso); (1) rivedere **vista e TVD** (3,2 s, approssimazione) e le stime [S] del registro `Registro_Dwell_Stimati.md` quando c'è una fonte, (2) il **dwell dipendente da distanza, modo e carico del radar**, da fare insieme all'orizzonte radar nel DES e a una legge cumulativa (rinvio dichiarato), (3) il **blocco C** (attraversamento a corda limitata nel pianificatore) e l'**orizzonte radar nel DES** (DW-7, attività separate). |
| Quota nel volume d'ingaggio (VA) | **Fatta e ACCESA di default (2026-12-03)**: blocchi `585dbc65`, `5d87f03d`; accensione `5140d5e8` (merge `08c87ff1`, `Proposta_VA_Accensione.md`; 1203 esecuzioni identiche, nessuna fotografia nuova): `engagement_intervals(..., band)`, `_altitude_deferral`, `Contact_Scheduler.altitude_intervals`/`intersect_intervals` (capitolo 4 §4.37). Resta da fare: **eliminare l'interruttore** (Proposta separata, criterio degli interruttori, capitolo 6 §6.21); **coprire i buchi di S34** (limite inferiore di quota, fasce delle armi navali, tetto `max_target_z` delle armi d'aereo: Proposta separata); dare portata e fascia alle `ShotSpec` di test (attività separata, non un prerequisito); inviluppo con portata ridotta a bassa quota, portata minima e cono di silenzio (volumi non convessi: due intervalli per tratto, Attività D). |
| Rilevamento per passaggio (FP) | **Fatto, senza interruttore** (capitolo 4 §4.35): `_own_passes`, `_detect_passes`, `pass_rng`. **Punto di aggancio per un volume di rilevamento non sferico**: `_own_intervals` è l'**unico** punto di chiamata del volume proprio nel risolutore (decisione VA-6 (a)); un volume diverso dalla sfera si sostituisce lì, restando contenuto nella sfera di raggio `own_range`. Resta da fare: la metrica **cumulativa** del pianificatore (nome proposto `cumulative_detection_probability`, **non esiste nel codice**: v. `Proposta_Finestre_Per_Passaggio_Portata_Propria.md`; si aggiungerà quando ci sarà un consumatore), l'allineamento delle finestre dello scheduler all'unione FP-10 (oggi solo tolleranza numerica). |
| Legame C2 fra unità di difesa | Fase 0 della gerarchia C2: tracce condivise per R-INT (§4.26), assegnazione più rapida per L3 (§4.24). |
| Re-scheduling dopo disingaggio | **Fatto per gli aerei dal G4b**, a livello di sessione (`Session_Simulator.replan`/`reschedule`, capitolo 6 §6.20): rientro forzato, bingo e esaurimento dopo un episodio con ricalcolo dei contatti (`schedule_contacts(only_assets=)`). Resta da fare: forze terrestri e navali (oggi passive sulla rotta), cambio di rotta *durante* un episodio, condizioni su eventi (`ON_EVENT`); il risolutore resta a stato ombra e non muta rotte. |
| Pd per tipo di sensore | La finestra di contatto (`ContactWindow`) dovrebbe portare il sensore che l'ha prodotta, non solo la portata; `detection_factor` potrebbe allora distinguere radar da ottico (`Logic/Contact_Scheduler.py:195-230`, `Logic/Engagement_Resolver.py:1375-1422`). Dal 2026-11-04 serve anche a non sovrastimare il sensore **visivo** di ZSU-57-2 e M163-VADS di notte (§9.1 «Limiti dei sensori EWR e visivo»). |
| Assegnazione ottima arma-bersaglio | Sostituire la regola greedy round-robin di `_schedule_next` (`Logic/Engagement_Resolver.py:2727-2925`) con un algoritmo di weapon-target assignment, mantenendo l'invariante del payload congelato (R4 prima parte). |
| Movimento fisico persistente fra sessioni | **Fatto** (F8b/F8c): `run_session` calcola `SessionOutcome.final_positions` (capitolo 6 §6.24) e `Session_Campaign.apply_final_positions` le applica agli asset (§6.27); `CampaignState.restore(..., restore_position=True)` le ripristina da un'istantanea (capitolo 7 §7.13). `run_session` **non** muta la posizione, per costruzione. Resta da fare: la base di destinazione vera di un aereo `off_scene` (modulo mappe/C2) e un chiamante di produzione del conduttore. |
| Rifornimento (munizioni/carburante) | **Fatto, senza logistica** (F8c): passo separato che precede una nuova `SessionOrder`, `Logic/Readiness.apply_campaign_processes` → `_rearm_and_refuel` (riassegna il loadout agli aerei, `load_stores_from_registry`/`load_fuel_from_registry` per veicoli e navi; capitolo 6 §6.26). Resta da fare la **logistica (F8d)**: consumo delle scorte del blocco e dipendenza dalle risorse della base (`Resource_Manager`, blocchi `Production`/`Transport`/`Storage`), con tabella di conversione (STIMA) e comportamento a scorte esaurite. |
| Prontezza degli asset e registro di campagna | **Fatti** (F8c): `Command/Campaign_Types.CampaignLedger`, `Logic/Readiness` (turnaround + riparazione), tempi in `Context/Context.py` (capitolo 2 §2.10, capitolo 6 §6.26, capitolo 7 §7.13). Punti di aggancio: sostituire le STIME con dati tarati (commit di soli dati; per il mare serve una ricerca mirata su GAO/CRS e documenti della Marina), riparazione progressiva, tempi per intensità di impiego (ore volate) invece che per classe, danno grave di una nave (cantiere) con una soglia di fuori servizio per la campagna (F8d). |
| Esito d'Operazione | **Fatto** (F8b): `Session_Types.operation_outcome`, `SessionOutcome.operation_outcomes` (capitolo 2 §2.4). Resta da fare: Operazioni su più sessioni (ordini permanenti, D4.e) e la loro eventuale ripartenza, del livello C2. |

## 9.4 Stato del motore a questo commit

Le 7 fasi della roadmap (contratto+RNG, cinematica, percezione, scheduler dei contatti,
risolutore d'ingaggio, applicazione dello stato/carburante, orchestratore, validazione — 7 fasi
enumerate nella wiki, con la cinematica e la percezione assorbite nelle precondizioni delle fasi
successive) sono **complete**: non c'è un "prossimo passo obbligatorio" per il motore DES in sé.
Le due estensioni allora "in corso in parallelo" — selezione arma dai registri e collegamento del
fog-of-war reale — sono state completate dopo la stesura iniziale di questo manuale (commit
`15350cc5` e `388e6ea3`, capitolo 4 §4.16-4.18) e aggiornate qui di conseguenza. Una terza
estensione, non prevista nella stesura iniziale, è stata completata il 2026-09-26 (commit
`1d0c1127`, "Proposta A"): la scorta per modello d'arma (`Asset/Weapon_Stores.py`, capitolo 4
§4.19), che ha sostituito il contatore aggregato per asset come stato primario delle munizioni e
ha reso l'ordine di preferenza della fire control sensibile anche al costo dell'arma (decisione
A5, capitolo 4 §4.16), non solo alla Pk.

**Aggiornamento 2026-09-28/30 e fasi F0-F3 della Missione (a `533cd1f5`)**: dopo le estensioni di
settembre il motore ha acquisito, in ordine: la capacità `Anti_Missile` e l'ordine F fra intercettori
(`37ca477e`), lo scenario S19AD (`aedd7fa5`), le regole L1 (`24a43d10`) e L2/L3 (`6f31333e`), la soglia di
rottura stocastica con l'efficacia antiaerea E(N) (`72c7f7c8`), il puntamento condiviso e la minaccia su
dotazione stimata (`4d225ffb`), la classificazione SAM e la RWR per classi (`d261062c`), la dottrina di tiro
contro l'overkill (`22cbe91e`), la regola R-INT (`a500fdf3`) e il peso di classe della RWR (`440a8823`);
sul lato dati le armi DCS mancanti (`0df5ddf9`), il KMGU-2 (`89f1aa34`) e il rename `Retrait` → `Retreat`
(`1d5dc863`); poi la Missione: fotografia di non regressione (`d3af6980`), tipi di dominio (`20b6de72`,
`680dfcb6`), tassonomia (`4e18d7d8`, `8f16cc3c`), porta di sessione (`533cd1f5`). Diversamente dalle
estensioni di settembre, le ultime sono **modifiche al risolutore e alla porta**, non solo ai moduli
satellite. La suite è a **3922 test, OK (skipped=7)**.

**Aggiornamento 2026-10-05 → 2026-10-11 e fase F4 della Missione (a `84a47670`)**: in ordine, la regola A
(una missione si muove alla velocità del mezzo più lento, `951b0ee2`); la missione come unità d'ingaggio con la
vista `MissionForce` (`a4d8acf0`); il dominio di coordinamento per fuoco e percezione (`098671d7`); la difesa di
salva per dominio (`e6f59d21`); la riprogettazione dei test S3 e S5 (`8bf7b11f`, solo test e docstring); la
postura continua degli asset senza missione, con gli aerei a terra (`af2efbe6`). Sono **di nuovo modifiche al
risolutore, all'orchestratore e allo scheduler** (capitolo 2 §2.3, capitolo 3 §3.5-3.6, capitolo 4
§4.27-4.30, capitolo 6 §6.12-6.14), più tre scenari nuovi (S20, S21, S21R). La suite è a **4039 test, OK**
(messaggio del commit `af2efbe6`), la fotografia di non regressione a **370 esecuzioni** (capitolo 8 §8.7).

**Aggiornamento 2026-10-11 → 2026-10-18 e fasi F5, F6 e G1-G5 della Missione (a `a784a9e7`)**: in ordine, il `grounded`
dipendente dal tempo (`e723e82a`); la presenza fuori dalla rotta e la postura nell'esito (`90f2d4de`); le attese WAIT, le ETA
bloccate e il TOT (`4da618b1`, poi **per missione** con la rimozione di `Operation.tot`, `03d77640`); il carburante per tratto
e nel tempo con il vincolo sul movimento, la planata e la perdita (`00b6b531`); i criteri di fine attività, lo stato di
missione a regola unica e la postura `destroyed` (`15ac3d3d`); il bingo con rientro, prima rettilineo (`6b1b7225`) poi a ritroso
(`96942ca7`); infine il modello finale — riserva di disimpegno (`c1c0f576`), soglia e albero di decisione (`e1d08121`,
approvato in `e5465b31`), consumo in ingaggio (`b1931ec3`, approvato in `20f0e0db`), episodi d'ingaggio, ri-pianificazione e
uscita di scena (proposta `f526cc0a`, codice e approvazione `9de461e0`), scenari S26-S27 (`6e7a9b81`). A differenza della F4, **il risolutore
cambia poco** (`grounded` nel tempo e `activity_criteria`: capitolo 4 §4.30-4.31); cambiano **molto lo scheduler** (capitolo 3
§3.6-3.8), **`Fuel_Model`** (da 165 a 1576 righe, capitolo 5 §5.2), **`Mission_Adapter`** (da 926 a 1776 righe, capitolo 6
§6.10, §6.15-6.19) e **l'orchestratore** (da 937 a 2851 righe, capitolo 6 §6.2-6.21), più sei scenari nuovi (S22-S27, capitolo 8
§8.10). La suite è a **4385 test, OK** (capitolo 8 §8.10), la fotografia di non regressione a **918 esecuzioni** (capitolo 8
§8.7). Il codice del motore a `a784a9e7` è identico a quello di `9de461e0`: i commit `6e7a9b81` (G5) e `a784a9e7` toccano solo
test, scenari, fotografia, documenti e configurazione degli agenti.

**Aggiornamento 2026-10-18 → 2026-10-20 e fase F7 della Missione (a `dcedc541`)**: in ordine, le regole d'ingaggio di missione —
politica d'armi per tipo di missione, bersaglio designato, ROE, armi designate, `return_fire` e `priority_designated` a due fasi
(F7a, `9f87a3ad`) — con lo scenario S28; la correzione dei dati dei loadout A-10C (`3cbb4226`); la pulizia documentale delle voci
14-18 di §9.6, che ha toccato solo commenti e docstring (`d1686b28`); infine il fuoco su posizione (F7b, `dcedc541`), un modulo
nuovo, `Logic/Area_Fire.py`, un terzo tipo di evento di sessione e lo scenario S29. Il **risolutore** guadagna `TargetRules` e un
tipo di evento, `_WAKE` (capitolo 4 §4.32); **`Fire_Control`** passa da 810 a 1088 righe (involucro della politica d'armi, arma per
il fuoco su posizione: capitolo 4 §4.33-4.34); `Mission_Adapter` da 1776 a 1973 righe, `Session_Simulator` da 2851 a 3102,
`Mission_Types` da 1250 a 1341, `Context` da 2149 a 2225 (capitolo 2 §2.6-2.7, capitolo 6 §6.22-6.23). Tutto è dietro tre
interruttori (`F7_WEAPON_POLICY`, `F7_TARGET_RULES`, `F7_AREA_FIRE`, default acceso) il cui spegnimento riporta il comportamento
precedente, e **nessuna esecuzione preesistente alla F7 cambia**. La suite è a **4555 test, OK (skipped=7)** (capitolo 8 §8.11), la
fotografia di non regressione a **982 esecuzioni** (capitolo 8 §8.7).

**Aggiornamento 2026-10-20 → 2026-10-23 e fase F8 della Missione (a `fa5fbf1e`)**: in ordine, i tipi di campagna e il validatore di sessione (F8a, `c1182d8a`: `Command/Campaign_Types`,
`Logic/Session_Validator`, `Mission_Adapter.mission_planned_end`, `Session_Simulator.session_blocks` e il warning E4); l'esito per la campagna (F8b, `33698fb4`: `MissionStatus.IN_PROGRESS`,
`OperationOutcome`, `SessionOutcome.operation_outcomes`/`final_positions`/`movement_ends`); la prontezza, il conduttore di campagna e la posizione persistente con lo scenario S30 (F8c, `87aa7dea`,
`6d3497bc`, `398ae3ef`; chiusura e fotografia a 986 in `3fb25089`); la chiusura del F6-B3 senza cambi (I1, solo docstring); infine i valori dei tempi dalla ricerca F8-R (`dc53af99`, solo dati). **Quattro moduli
nuovi** (`Command/Campaign_Types.py` 406 righe, `Logic/Session_Validator.py` 269, `Logic/Session_Campaign.py` 153, `Logic/Readiness.py` 343) e sei modificati (`Session_Types` 558 → 712 righe, `Mission_Types`
1341 → 1387, `Context` 2225 → 2252, `Session_Simulator` 3102 → 3163, `Mission_Adapter` 1973 → 2000, `Campaign_State` 725 → 760). **Il risolutore, lo scheduler e `Fuel_Model` non cambiano**, e il comportamento di `run_session`
non cambia se non per lo stato `IN_PROGRESS` (un solo interruttore nuovo, `F8_IN_PROGRESS`, acceso per decisione dell'utente, eccezione dichiarata alla regola dei default). Nessuna esecuzione preesistente cambia
(982 identiche a ogni passo, 986 con S30). La suite è a **4701 test, OK (skipped=7)** e il confronto con la fotografia dà **986 identiche** (numeri dichiarati dalla sessione principale al commit `dc53af99`,
**non rieseguiti** per questo aggiornamento; capitolo 8 §8.7, §8.12).

**Aggiornamento 2026-10-29: difetto 26** (`Proposta_Difetto26_Readiness_Ledger.md`, scelte dell'utente D26-1 = A, D26-2 = nessun interruttore, D26-3 = 3b, D26-4 = registrare S30-ABSENT, D26-5 =
stesso branch con commit separato, D26-6 = `des-developer`; rapporto `Rapporti/Rapporto_difetto26_des-developer.md`). Commit: `be8559d7` (correzione in `Logic/Readiness.py`, test, scenario S30-ABSENT
registrato in `Scenario_Baseline.UNITS`), `f009eb43` (pulizia dei docstring P1-P10, solo testo), `643fff87` (fotografia installata a 989 esecuzioni, rapporto). Il codice toccato è
`Logic/Readiness.py` (343 → 357 righe, `grep -c ''`), `Logic/Session_Campaign.py` (153 → 154, solo docstring), `Context/Campaign_State.py` (760 → 764, solo docstring) e `Test/Scenario_Baseline.py`
(932 → 935); `run_session` non cambia. **Nessuna esecuzione preesistente cambia**: 986 identiche + 3 nuove (`S30-ABSENT/S30-ABSENT-1..3`). La suite è a **4710 test, OK (skipped=7)** (4701 → 4710:
Test_Readiness 32 → 36, Test_Session_Campaign 9 → 10, Test_Session_Scenarios_S30 10 → 14; contati sul codice). I numeri di suite e confronto sono quelli del rapporto dell'esecutore, verificati dalla
sessione principale con `tools/ai/verifica.sh` (`Ran 4710 tests`, `compared 989 runs`, `UNCHANGED (986)`), e **non sono stati rieseguiti** per questo aggiornamento; il numero delle esecuzioni della
fotografia è invece contato sul file (989, `errors` vuoto). Capitolo 6 §6.26, capitolo 8 §8.7 e §8.12.

**Aggiornamento 2026-09-26/27**: quattro estensioni ulteriori, tutte sui moduli satellite che
alimentano il motore dall'esterno, non sul motore in sé: (1) le finestre di rilascio di 29 bombe
su 32 (commit `4ddbb089`, dato di registro, prerequisito delle altre); (2) il cannone di bordo come
arma candidata reale, con propria voce di scorta (commit `8bd69727`, decisione A2, capitolo 4
§4.16bis); (3) i volumi di rilevamento e intercettazione distinti nel pianificatore di rotta
(commit `815dc35f`, capitolo 7 §7.8); (4) il pianificatore d'attacco con quota e profilo di
sgancio, la cui balistica il DES riusa per avere una gittata e un tempo di caduta reali per le bombe, ricalcolandoli alla quota del tiratore e senza leggere il profilo (§9.6 voce 34; commit
`6754bf1c`, decisione B6, capitolo 4 §4.20, capitolo 7 §7.9). La suite di test è passata da 3371 a
**3645 test, OK (skipped=5)** attraverso queste sette estensioni (capitolo 8).

**Aggiornamento 2026-11-06 → 2026-11-13: D-5, BI, VA e FP (a `a389cadb`)**: in ordine, la permanenza nel volume (D-5, `8943b292` il risolutore e `effb0dcf` il pianificatore, interruttore `D5_DWELL_TIME`, scenario S32); i bersagli intercettabili dalle difese aeree (BI, `61df9437`, `0f275d55`, `8ac1b0f7`, interruttore `BI_AD_TARGET_RULE`, scenario S35); la quota nel volume d'ingaggio (VA, `585dbc65`, `5d87f03d`, interruttore
`VA_ENGAGEMENT_ALTITUDE_BAND`, scenario S34); il rilevamento per passaggio nella portata propria (FP, da `c1f39787` a `a22b3930`, scenario S33), acceso il 2026-11-12 (`28df28b8`) e **senza interruttore dalla pulizia** (`2c89ca88`, `a389cadb`). **Il risolutore** passa da 3872 a 4569 righe (`Engagement_Resolver.py`), `Fire_Control` da 1088 a 1217, `Contact_Scheduler` da 1578 a 1662 (due primitive), `Session_Simulator` da
3163 a 3198 (`pass_event_id`), `Mobile` e i registri per i dati (`dwell_time_s`, campi BI). **Tre interruttori nuovi, tutti spenti a `a389cadb`** (capitolo 6 §6.21; **dal 2026-11-18 `D5_DWELL_TIME` è acceso**, v. la nota in testa; **dal 2026-11-20 se ne aggiunge un quarto, `PD_EDGE_RECALIBRATION`, acceso**; **dal 2026-12-01 è acceso anche `BI_AD_TARGET_RULE`**, sette esecuzioni cambiate, **eliminato il 2026-12-03**; **dal 2026-12-03 è acceso anche `VA_ENGAGEMENT_ALTITUDE_BAND`**, nessuna esecuzione cambiata): con essi spenti nessuna esecuzione preesistente cambia (1009 identiche a ogni passo); la FP, regola sempre attiva, cambiò **44** esecuzioni (FP-3 (a)) alla sua accensione (2026-11-12) ed è ora nella fotografia. Quattro scenari nuovi (S32-S35, capitolo 8 §8.14). Suite **4914 test, OK (skipped=7)**,
fotografia **1103 esecuzioni** (numeri dichiarati dal messaggio del merge `f46e3982`, dalla Proposta della pulizia e da `F4_Differenze_Scenari.md`, **non rieseguiti** per questo aggiornamento; il numero di esecuzioni è invece contato sul file; le righe dei moduli sono contate con `wc -l`). *Stato al 2026-11-18: suite 4961 dopo la S36; fotografia **installata** sempre di 1103, una cattura con le cinque unità S36 ne ha 1219 (116 `NEW`), **non ancora installata** allora: nota in testa e capitolo 8 §8.7; dal 2026-11-19 la fotografia installata è quella da **1219** (`fdb78b86`).* *Stato al 2026-11-19: nessuna riga di motore cambia; il limite «taglio di sessione» della D-5 è verificato con sonde temporanee (§9.1 «Taglio di sessione e sessioni concatenate»), non rieseguibili dalla suite.*

**Aggiornamento 2026-11-24/25: regola L1 rivista (blocchi 1-3 `a1559ad9`, sonda del blocco 4 `ae98b03d`, accensione `3bd4058b`) e pulizia dell'interruttore (blocchi A `13046d5f`, B `b0e3f813`, C `436a0ef0`, verifica `85c7b8cc`, merge `bbaa61c1`)**: una regola nuova del risolutore, introdotta dietro l'interruttore `L1_IMMEDIATE_TARGET_RULE`, **spento** nei blocchi 1-4 (suite `Ran 5005`, confronto con la fotografia di 1219 esecuzioni: 1219 identiche, come da messaggio del commit `a1559ad9`), **acceso il 2026-11-25** (decisione dell'utente dopo la lettura di `Rapporti/L1_Esecuzioni_Cambiate.md`; 6 esecuzioni cambiate), assorbita dalla fotografia nuova da 1219 (`79e500e9`) ed **eliminata** con la pulizia insieme alla regola del 2026-09-28. Tocca `Asset/Mobile.py` (`interceptor_envelopes` e la funzione di modulo `_is_interceptor_weapon`, che unifica la selezione delle armi intercettrici), `Logic/Engagement_Resolver.py` (**4662 righe** al `bbaa61c1`, 4730 prima della pulizia: `_may_intercept` applica la sola regola rivista; `_immediate_target`, `_interceptor_envelopes`, `envelope_cache`; tolti `_may_intercept_volume`, `_may_intercept_revised`, `_interception_zone`, `zone_cache` e l'interruttore) e i test (4973 → 5005 con i blocchi 1-3, poi 5005 → **4991** con la pulizia, −14: tolte `TestLauncherInsideInterceptionZone`, `TestS16L1Revised`, `TestS19AdL1ImmediateTarget`, `TestS35L1Revised`, con i casi migrati in `TestL1ImmediateTarget`, `TestS19AirDefenceAllocation` e `TestS35AirDefenceTargets`). **Nessuna unità, variante o chiave nuova in `Scenario_Baseline`.** Dopo la pulizia: confronto `IDENTICAL` su 1219 esecuzioni, suite `Ran 4991` `OK`. Numeri di suite e confronto dichiarati dal rapporto dell'esecutore, dai messaggi dei commit e da `Rapporti/L1_Esecuzioni_Cambiate.md`, **non rieseguiti** per questo aggiornamento; le righe di codice sono lette sul `bbaa61c1`.

**Aggiornamento 2026-12-01: regola BI accesa di default (accensione `b03e611e`, merge `b7a76cb2`, fotografia nuova `1b1d8251`)**: `Engagement_Resolver.BI_AD_TARGET_RULE` è `True` (`:632`); il modulo passa da 4662 a **4664 righe** (solo il commento dell'interruttore), nessuna chiamata o estrazione cambia. Gli interruttori del risolutore sono **quattro: D-5, PB e BI `True`, VA `False`**; l'interruttore BI **resta** (eliminazione: Proposta separata, `Proposta_BI_Accensione.md` §7). La fotografia da 1219 cambia in **7 esecuzioni** (`S19AD/S19-0..5/tor_rear`, `S19AD/S19-4/tor_forward_ifv_only`), suite `Ran 4991` `OK (skipped=7)`: numeri **dichiarati** dal rapporto dell'esecutore, **non rieseguiti**. Dettaglio e limiti nuovi (la L1 rivista non è più valutata sui Maverick fotografati; la copertura di scenario a BI spenta; la stima di classi e flag che entra in ogni sessione) in §9.1 «Bersagli intercettabili dalle difese aeree» e nella nota in testa al capitolo.

**Aggiornamento 2026-12-03: pulizia dell'interruttore BI (codice `a9b0d30a`, merge `93d0967b`, fotografia nuova da 1203 `402da00b`)**: `BI_AD_TARGET_RULE` e il campo `self.ad_target_rule` di `_EngagementRun` sono **eliminati** (`Proposta_BI_Pulizia_Interruttore.md`, decisioni Q-BP-1 = A, Q-BP-2 = (a), Q-BP-3 = (a)); `_admissible` (`:3709-3715`) e il conteggio dei colpi intercettabili (`:3903-3906`) perdono il ramo «spento», con lo stesso valore di prima a regola accesa: nessuna estrazione cambiata. Il modulo passa da 4664 a **4653 righe** (`wc -l`). Gli interruttori del risolutore sono **tre: D-5 e PB `True`, VA `False`**. Test: tolte le 4 varianti `_off` di S35-ADTGT (16 esecuzioni) e i 6 test che le leggevano, tolte `TestS19AdTargetRule` e `run_variant_with_results`, 2 test unitari di `TestAirDefenceTargetRule` tolti e gli altri rinominati; nuova `TestS35L1UnseenLauncher` (2 test, fuori dalla fotografia, `BLIND_FACTOR = 0.0` valore di test). Confronto con la fotografia `1b1d8251`: **1203 identiche, 16 `MISSING`**, 0 `CHANGED`, 0 `NEW`; fotografia nuova da 1203 installata dall'utente; suite `Ran 4981`, `OK (skipped=7)` (numeri **dichiarati** dai messaggi dei commit, **non rieseguiti**; le 1203 chiavi della fotografia sono contate sul file). Limiti in §9.1 «Bersagli intercettabili dalle difese aeree» e «Regola L1 rivista».

**Aggiornamento 2026-12-03: regola VA accesa di default (codice `5140d5e8`, merge `08c87ff1`; nessuna fotografia nuova)**: `VA_ENGAGEMENT_ALTITUDE_BAND` è `True` (`:638`; `Proposta_VA_Accensione.md`); nel motore cambia una sola riga eseguibile (il default) più commenti e docstring, nessuna estrazione nuova né spostata; il modulo passa da 4653 a **4656 righe** (`wc -l`). Gli interruttori del risolutore sono **tre, tutti `True`: D-5, PB e VA**. Test nuovo `TestEngagementAltitude.test_switch_is_on_by_default` (`Test/Test_Engagement_Resolver.py:2343`). Confronto con la fotografia `402da00b`: **1203 identiche**, 0 `CHANGED`/`NEW`/`MISSING`; suite `Ran 4982`, `OK (skipped=7)` (numeri **dichiarati** dalla Proposta e dal merge, **non rieseguiti**). Limiti in §9.1 «Quota nel volume d'ingaggio (VA)».

I seguiti possibili restano quelli di §9.3: i limiti "minori ma non corretti" già presenti (bug di
`get_blocks_by_criteria`; ~~le tre KGBU senza dati di rilascio~~, risolte il 2026-09-28) più quelli aggiunti
(filtro missione/bersaglio assente — decisione A4, **fatto dalla F7a**; scelta per scorta che precede
il controllo di portata; modulazione della Pk con la posizione nell'inviluppo; un criterio di "non
visto" più stringente; geometria di picchiata/cabrata isolata dalla balistica nel pianificatore
d'attacco; ~~dati EWR/sensore visivo mancanti per alcuni asset AD~~ (fatti il 2026-11-04; i siti fissi EWR il 2026-11-05; resta la curva portata-quota, più l'immobilità dei siti non imposta e la loro eventuale migrazione a `Structure`); reti di sensori/cueing EWR→SAM;
`route_threat_windows` ancora senza consumatori di produzione), e il resto della lista già presente
(assegnazione ottima arma-bersaglio, Pd per tipo di sensore; ~~movimento persistente fra sessioni, rifornimento~~, fatti dalla F8 senza logistica, v. §9.3 e la
logistica F8d ancora da fare).

## 9.5 Stato del piano della Missione (F0-F9) a `fa5fbf1e`

Fonte: `Analysis/Document/Piano_Implementazione_Missione.md` (§5, tabella di avanzamento e deviazioni 1-25) e
`Analysis/Document/F4_Differenze_Scenari.md`. **Il manuale descrive lo stato di `fa5fbf1e`**: le fasi F0-F8 sono descritte come codice; la **F9** è questo
aggiornamento; la **F8d** (logistica) non è una fase del Piano originale e **non è stata fatta** (decisione dell'utente del 2026-10-21).

| Fase | Contenuto | Stato a `fa5fbf1e` | Dove nel manuale |
|---|---|---|---|
| F0 | fotografia di non regressione degli scenari | **fatta** (`d3af6980`) | cap. 8 §8.7 |
| F1 | tipi di dominio della Missione (`Mission_Types`) | **fatta** (`20b6de72`, `680dfcb6`) | cap. 2 §2.6 |
| F2 | tassonomia dei tipi di missione, tabella tipo → posture | **fatta** (`4e18d7d8`, `8f16cc3c`) | cap. 2 §2.7 |
| F3 | la Missione attraversa la porta di sessione; `Mission_Adapter`; esito di prima forma | **fatta** (`533cd1f5`) | cap. 2 §2.2-2.3, cap. 6 §6.10-6.11 |
| F4a | regola A: una missione si muove alla velocità del mezzo più lento | **fatta** (`951b0ee2`) | cap. 6 §6.10, cap. 8 §8.1 |
| F4b | la missione è l'unità d'ingaggio (`MissionForce`), `mission_id` nell'RNG, esito del blocco = insieme degli esiti | **fatta** (`a4d8acf0`) | cap. 2 §2.3, cap. 4 §4.27, cap. 6 §6.12 |
| F4b+ | dominio di coordinamento: fuoco e percezione condivisi (deviazioni 6 e 7) | **fatta** (`098671d7`) | cap. 4 §4.28, cap. 6 §6.13 |
| F4b++ | difesa di salva per dominio (deviazione 8c) | **fatta** (`e6f59d21`) | cap. 4 §4.29 |
| test S3/S5 | riprogettazione dei test al limite statistico (deviazione 9) | **fatta** (`8bf7b11f`) | cap. 8 §8.9 |
| F4c | postura continua: aerei a terra, unità di superficie in difesa (D1.c, deviazione 11) | **fatta** (`af2efbe6`) | cap. 4 §4.30, cap. 6 §6.14 |
| F5-A | `grounded` dipendente dal tempo (`GroundedSchedule`) | **fatta** (`e723e82a`) | cap. 3 §3.7, cap. 4 §4.30 |
| F5-B | presenza fuori dalla rotta, postura nell'esito (`SessionOutcome.postures`); scenario S22 | **fatta** (`90f2d4de`) | cap. 6 §6.15, cap. 8 §8.10 |
| F5-C | azione WAIT, ETA bloccate, **TOT per missione**, ETA effettive; scenario S23 | **fatta** (`4da618b1`, `03d77640`) | cap. 6 §6.16, cap. 8 §8.10 |
| F6-A | carburante per tratto e nel tempo, vincolo di movimento e contatti, planata e perdita; scenario S24 | **fatta** (`00b6b531`) | cap. 5 §5.2, cap. 6 §6.17 |
| F6-B1 | criteri di fine attività, stato di missione a regola unica, postura `destroyed`; scenario S25 | **fatta** (`15ac3d3d`) | cap. 4 §4.31, cap. 6 §6.11, §6.18 |
| F6-B2 / B2bis | bingo a priori (validatore) e in volo con rientro: rettilineo, poi a ritroso; scenario S26 | **fatta** (`6b1b7225`, `96942ca7`), **superata dal G2** | cap. 5 §5.2.5, cap. 6 §6.19 |
| G1 | riserva di disimpegno (5 min alla massima spinta militare) e minimo di pianificazione | **fatta** (`c1c0f576`) | cap. 5 §5.2.6, cap. 6 §6.19 |
| G2 | soglia di bingo e albero di decisione (trasferimento / combattimento, basi alternative entro 3 km) | **fatta**, approvata 2026-10-16 (`e1d08121`, `e5465b31`) | cap. 5 §5.2.7, cap. 6 §6.19 |
| G3 | consumo di carburante in ingaggio | **fatto**, approvato 2026-10-17 (`b1931ec3`, `20f0e0db`) | cap. 5 §5.2.8, cap. 6 §6.20 |
| G4a | episodi d'ingaggio | **fatto**, approvato 2026-10-17 (`9de461e0`; proposta `f526cc0a`) | cap. 6 §6.20 |
| G4b | ri-pianificazione dopo l'episodio, rientro forzato dopo il disingaggio, uscita di scena senza basi | **fatto**, approvato 2026-10-17 (`9de461e0`; proposta `f526cc0a`) | cap. 6 §6.20 |
| G5 | S26 riorganizzato sul modello finale, S27 doppio ingaggio, chiusura del piano G1-G5 | **fatta**, approvata 2026-10-18 (`6e7a9b81`) | cap. 8 §8.10 |
| F6-B3 | S24-GLIDE dichiara `bingo=False`: con il bingo di default cambierebbero 24 esecuzioni | **chiuso** il 2026-10-23 (I1, decisione 26: nessun cambio, solo docstring di `TestS24DryAircraft`; fotografia identica) | cap. 9 §9.1, cap. 8 §8.10 |
| F7a | regole d'ingaggio di missione: politica d'armi per tipo di missione (strato W), bersaglio designato, ROE e armi designate (strato T); scenario S28 | **fatta**, approvata 2026-10-18 (`9f87a3ad`; dati A-10C `3cbb4226`) | cap. 4 §4.32-4.33, cap. 6 §6.22, cap. 8 §8.11 |
| F7b | fuoco su posizione (salva su area, Q3): `Logic/Area_Fire`, `AREA_FIRE_EVENT`, azione `Fire_At_Point`; scenario S29 | **fatta**, approvata 2026-10-20 (`dcedc541`, messaggio del commit; il Piano la dice ancora «da verificare e approvare», v. §9.6 voce 23) | cap. 4 §4.34, cap. 6 §6.23, cap. 8 §8.11 |
| F8a | tipi di campagna (`Campaign_Types`) e validatore di sessione (`Session_Validator`); `mission_planned_end`, `session_blocks`, warning E4 | **fatta**, verificata il 2026-10-22 (fotografia 982 identiche, suite 4619) (`c1182d8a`; eseguita da `oc-developer`, DeepSeek V4 Pro) | cap. 2 §2.10, cap. 6 §6.25 |
| F8b | esito per la campagna: `IN_PROGRESS` (`F8_IN_PROGRESS`), `OperationOutcome`, `final_positions`, `movement_ends` | **fatta**, verificata il 2026-10-22 (982 identiche, suite 4640) (`33698fb4`) | cap. 2 §2.3-2.6, cap. 6 §6.11, §6.24 |
| F8c | prontezza (`Readiness`), conduttore di campagna (`Session_Campaign`), posizione persistente e registro in `Campaign_State`, scenario S30 | **fatta**, verificata il 2026-10-23 (982 identiche + 4 nuove, suite 4699; fotografia 986 dopo l'approvazione dell'utente) (`87aa7dea`, `6d3497bc`, `398ae3ef`; chiusura `3fb25089`) | cap. 6 §6.26-6.27, cap. 7 §7.13, cap. 8 §8.12 |
| F8-R | ricerca dei tempi di turnaround e riparazione e loro applicazione (sette valori) | **fatta e applicata** il 2026-10-23 (`dc53af99`; suite 4701 e 986 identiche dichiarate, non rieseguite qui); **una sola fonte verificata sulla pagina originale; mare = stima senza fonte numerica** | cap. 7 §7.13 |
| Difetto 26 (fuori fase) | record di prontezza degli asset assenti dalla sessione (`readiness_after_session`, `apply_campaign_processes`), scenario S30-ABSENT | **corretto** il 2026-10-29 (`be8559d7`; docstring `f009eb43`; suite 4710, fotografia 989) | cap. 6 §6.26, cap. 8 §8.12 |
| F8d | logistica: riarmo, rifornimento e riparazione dipendenti dalle risorse della base | **non fatta, per decisione dell'utente** (limite dichiarato) | §9.1 |
| F9 | documentazione | **questo aggiornamento** (F7a, F7b e F8: tolto il «TOT comune» dai capitoli 2 e 9 — v. §9.6 voce 15 —, documentate F5/F6/F7/F8); sintesi/proposta da allineare | — |

**Fuori tabella**: le attività del 2026-11 (D-4b/D-4c, D-5, BI, VA, FP) non sono fasi del Piano della Missione F0-F9 e **non compaiono** in questa tabella né nel diagramma D29: sono descritte in §9.1 (sezioni dedicate), §9.3 e §9.4 (aggiornamento 2026-11-06 → 2026-11-13); la FP ha una riga nel Piano (`Piano_Implementazione_Missione.md`).

`abort_on_threat` è fuori dal Piano di F6. Fuori piano per decisione (D5.a, N2.d/D2.a/R4 seconda parte, N1, N3.f secondo
stadio, C2/TSM): rifornimento in volo simulato, condizioni sullo stato e re-scheduling guidato da eventi, adapter DCS,
secondo stadio di scelta del tipo di missione nel pianificatore, `Theater_Session_Manager`. Domande ancora aperte nel
piano: nessuna fra quelle citate dal manuale (la Q3, la proposta di dettaglio per la salva su area, è stata soddisfatta da `Proposta_F7_Bersagli_Filtro_Armi.md` e la salva su area dalla F7b, decisione 15 del 2026-10-20).

*Diagramma D29 — fasi F0-F9 del piano della Missione e loro stato a `fa5fbf1e`.*

```mermaid
flowchart LR
    F0["F0 fotografia<br/>FATTA"] --> F3["F3 porta di sessione<br/>FATTA"]
    F1["F1 tipi Mission<br/>FATTA"] --> F3
    F2["F2 tassonomia<br/>FATTA"] --> F3
    F3 --> F4["F4a-F4c missione = forza,<br/>dominio, postura continua<br/>FATTE"]
    F4 --> F5["F5-A/B/C presenza,<br/>attese, TOT per missione<br/>FATTA"]
    F5 --> F6["F6-A/B1/B2 carburante,<br/>fine attivita', bingo<br/>FATTA"]
    F6 --> G["G1-G5 modello di bingo:<br/>riserva, soglia, albero,<br/>ingaggio, episodi, replan<br/>FATTI"]
    G --> F7["F7a regole d'ingaggio,<br/>F7b fuoco su posizione<br/>FATTE"]
    F7 --> F8["F8a-F8c sessione e campagna<br/>+ F8-R dati dei tempi<br/>FATTE"]
    F8 --> F9["F9 documentazione<br/>(questo aggiornamento)"]
    G -.->|"chiuso (I1)"| F6B3["F6-B3 S24-GLIDE bingo=False<br/>CHIUSO senza cambi"]
    F8 -.->|"non fatta"| F8D["F8d logistica<br/>(limite dichiarato)"]
```

## 9.6 Incoerenze trovate fra documenti di progetto e codice a `fa5fbf1e` (stato delle voci aggiornato al 2026-10-29; voci 28-29 chiuse il 2026-11-05; voci 30-33 aggiornate il 2026-11-19: 30, 32 e 33 chiuse, 31 chiusa in parte con il punto (b) aperto; voci 34-38 aggiunte il 2026-11-20: divergenze manuale/codice, 34-37 corrette nel testo, 38 non divergente; voci 39-41 aggiunte il 2026-11-20, seconda; voci 42-43 aggiunte il 2026-11-25: 42 corretta nel testo, 43 aperta, minore)

Il codice prevale; qui sono **riportate, non corrette**. **Righe di codice:** i riferimenti `:riga` di questa sezione verso `Engagement_Resolver.py`, `Session_Simulator.py`, `Fire_Control.py` e gli altri file toccati dal 2026-11 sono quelli di `fa5fbf1e` quando è dichiarato (le voci sono uno storico); dove il testo dice «oggi» sono stati riportati al codice di `a389cadb`. Dopo `fa5fbf1e` `Engagement_Resolver.py` è passato da 3872 a 4569 righe (D-5, BI, VA, FP), quindi le righe di quel file sono tutte più alte. Letti: `Piano_Implementazione_Missione.md`,
`F4_Differenze_Scenari.md`, `Proposta_F8_Sessione_Campagna.md`, `Ricerca_Turnaround_Riparazione.md`, `Rapporti/Rapporto_F8a_oc-developer.md` … `Rapporto_F8c3_oc-developer.md`,
`Proposta_F7_Bersagli_Filtro_Armi.md`, `Proposta_Difetto26_Readiness_Ledger.md`, `Rapporti/Rapporto_difetto26_des-developer.md`, `Proposta_Pulizia_Incongruenze_Doc.md`,
`Rapporti/Rapporto_pulizia-doc_oc-developer.md`, `Proposta_G4_Ri_scheduling.md`, `Proposta_Struttura_Missione_Decisioni.md`,
`Proposta_Regole_Allocazione_SAM.md`, `Proposta_Soglia_Rottura_Stocastica.md`, `Proposta_Uso_Classi_Settori_RWR.md`,
`Proposta_Intercettazione_Reazione.md` e i docstring dei moduli. Le voci 1-10 sono quelle del manuale a `533cd1f5`, le
voci 11-14 quelle aggiunte a `84a47670`, le voci 15-21 quelle aggiunte a `a784a9e7`, le voci 22-23 quelle aggiunte a `dcedc541`: tutte **ricontrollate una per una sul
codice e sui documenti a `fa5fbf1e`**; le voci **24-27 erano nuove dell'aggiornamento F8 e sono ora tutte CHIUSE** (aggiornamento del 2026-10-29: correzione del difetto 26 e pulizia dei testi, v. ciascuna voce). Le voci **7, 11 e 23 sono ora CHIUSE** (rispettivamente dalla F8b e dagli aggiornamenti del Piano
del 2026-10-22/23). **Le voci 14-18 erano già CHIUSE** a `dcedc541`: le aveva
chiuse la pulizia documentale `d1686b28` (piano `Proposta_Pulizia_Incongruenze_Doc.md`, eseguita da `oc-developer`, rapporto
`Rapporti/Rapporto_pulizia-doc_oc-developer.md`: 8 correzioni testuali in 3 file di codice — commenti e docstring — e 3 documenti;
suite 4490 OK e fotografia a 970 identica, secondo il rapporto), e il riscontro qui sotto è fatto sul codice attuale. Le voci
**11, 12, 19 e 21** sono state riverificate sul codice e sui documenti attuali; il loro stato reale è riportato sotto e **non è
stato corretto** nulla.

**Aggiornamento del 2026-11-19**: le voci 30-33 (aggiunte il 2026-11-13) sono riverificate; CHIUSE **30, 32, 33**; chiusa parzialmente **31** (punto (b) aperto) (v. il riepilogo dopo la voce 33). Lo stato qui sotto, al 2026-11-05, resta quello delle voci 1-29.
**Aggiornamento del 2026-11-05**: le voci **28 e 29 sono CHIUSE** (commit `ed8d0fa3` per i commenti di `Air_Route_Manager`, `421cf999` e `f33902ba` per i documenti di progetto; v. le voci); il blocco C della D-4b (`efa8f353`) non apre voci nuove: i suoi limiti sono in §9.1. Stato **aggiornato al 2026-11-05**: CHIUSE 1, 2, 3, 4, 7, 11, 12, 13, 14, 15, 16, 17, 18, 20, 23, 24, 25, 26, 27, **28, 29**; APERTE 5, 6, 9, 10, 19, 21, 22; CHIUSA parzialmente 8 (le altre voci non ricontrollate).
**Aggiunta del 2026-11-04** (poi superata dall'aggiornamento di sopra): due voci nuove, **28 e 29, entrambe APERTE (minori)**; le altre voci non sono state ricontrollate in questo aggiornamento (il codice toccato è `Mobile`, `Vehicle_Data` e `Air_Route_Manager`, che, per quanto si è letto, nessuna delle voci 1-27 riguarda: **non verificato voce per voce**).
**Riepilogo dello stato al 2026-10-29** (codice `be8559d7`, docstring `f009eb43`): CHIUSE 1, 2, 3, 4, 7, 11, 12, 13, 14, 15, 16, 17, 18, 20, 23, **24, 25, 26, 27**; APERTE 5, 6, 9, 10, 19, 21, 22;
CHIUSA parzialmente 8. (A `fa5fbf1e`: CHIUSE 1, 2, 3, 4, 7, 11, 12, 13, 14, 15, 16, 17, 18, 20, 23; APERTE 5, 6, 9, 10, 19, 21, 22, 24, 25, 26, 27; CHIUSA parzialmente 8. A `dcedc541`: CHIUSE 1, 2, 3, 4, 12, 13, 14, 15, 16, 17, 18, 20; APERTE 5, 6, 7, 9, 10, 11, 19, 21, 22, 23.)

**Voci della stesura a `533cd1f5`: stato a `fa5fbf1e`**

1. **`mission_id` nell'RNG** — **CHIUSA**. Il piano (F3) lo prevedeva reale nell'RNG; a `533cd1f5` il codice lo
   rimandava a F4. Dalla F4b (`a4d8acf0`) il `mission_id` entra nell'RNG *attraverso l'`event_id`*
   (`engagement_event_id`, `Logic/Session_Simulator.py:1007-1028`, `:2801`), con lo slot `mission_id` di
   `Session_Rng` `None` per gli ingaggi; il piano (deviazioni 1 e 4 di §5) documenta l'una e l'altra scelta. La
   fotografia è stata rigenerata (capitolo 8 §8.7). *Aggiornamento a `dcedc541`*: lo slot `mission_id` è ora **usato** dal fuoco su
   posizione della F7b (`Session_Simulator.py:2501`, capitolo 6 §6.23), come il piano della F7b dichiarava («primo uso dello slot»).
2. **Parametri `routes`/`starts`/`speeds`** — **CHIUSA**. Il codice li ha rimossi (Q2: una sola strada, `run_session` non
   li ha più). Il corpo della Fase 3 (§1, «Compatibilità») dice ora «**[Esito: rimossi in F3, v. §5.]**»: il testo del piano è
   stato allineato dopo `84a47670` (riscontrato anche a `dcedc541`).
3. **Rotta aerea "da base a base"** (piano F1, validazione D2.c) — **CHIUSA**: `Mission` controlla solo i
   **ruoli** (`DEPARTURE` all'inizio, `LAND` alla fine, `Command/Mission_Types.py:1087-1114`), non che i punti
   siano basi; il piano lo registra come deviazione 10 (§5). Il rientro vero che quella deviazione rimandava a F5-F6 esiste
   oggi solo come **bingo** (capitolo 6 §6.19) e come atterraggio su una base vera riconosciuto per riferimento o per area
   (`lands_on_air_base`, capitolo 6 §6.15); gli scenari aerei finiscono ancora per lo più senza rientro.
4. **Loadout con task vuoto** (piano F2) — **CHIUSA**: il piano ne ipotizzava 14; ne sono stati assegnati 13 e
   resta l'An-30M Recon con `tasks` vuoto (`Asset/Aircraft_Loadouts.py:3620-3625`); la riga F2 della tabella di §5
   del piano riporta «**13** loadout su 14 con task assegnati (An-30M Recon lasciato vuoto)».
5. **`Salvo.launch_position`** (proposta SAM §7.5) — **APERTA**: il campo opzionale non esiste in `Salvo`
   (`class Salvo`, `Logic/Engagement_Resolver.py:825-844`); L1 ricava le posizioni all'istante del lancio dai tratti di rotta
   (`_position_at`, `:3676-3689`, chiamata da `_may_intercept`).
6. **Regola L2 come "primo elemento della chiave"** (proposta SAM §7.7 Q3) — **APERTA**: nel codice è una
   selezione di pool (`pool = priority or self._designated_first(shooter, viable) or viable`, `Logic/Engagement_Resolver.py:2863`;
   fino a `a784a9e7` era `priority or viable`: la F7a vi ha inserito, **dopo** la priorità L2, la precedenza al designato di
   `priority_designated`, capitolo 4 §4.32) che ignora anche la restrizione al primo istante utile (`not priority and
   t_fire > t_first`, `:2877`); equivalente nello spirito, non nella forma.
7. **Esito di una missione sul posto** — **CHIUSA** (F8b, `33698fb4`). Il piano la descriveva "ancora in corso" e il codice dava `FAILED` perché `MissionStatus` non aveva quello stato.
   Ora esiste `MissionStatus.IN_PROGRESS` (`Command/Mission_Types.py:167-168`), prodotto da `_mission_outcome` (`Logic/Session_Simulator.py:2167-2168`) con `F8_IN_PROGRESS` acceso
   (capitolo 6 §6.11), e il Piano dice ora, fra i suoi punti aperti, «RISOLTO dalla F8b (`IN_PROGRESS`)» (riscontrato sul Piano attuale). Resta vero che la fotografia non registra lo stato di missione.
8. **Docstring di `Session_Simulator` obsolete** — **CHIUSA parzialmente** (già a `84a47670`): le due frasi sulla
   selezione dell'arma sono state corrette e rimandano a `Fire_Control.make_registry_fire_control` (la `fire_control`
   resta comunque iniettata). Resta la firma descritta come `ShotSpec | None` (`:438-440`) che non cita la sequenza di
   opzioni: imprecisione minore (riscontrata a `dcedc541`; il docstring ha ora anche la frase sulla politica d'armi della F7a).
   Il docstring del modulo, riscritto per F5, F6, G1-G5 e F7, descrive invece correttamente lo stato attuale (verificato su
   tutte le sezioni «Bingo», «Episodi d'ingaggio», «Ri-pianificazione», e per la F7 su «Regole d'ingaggio di missione» e «Fuoco su
   posizione» contro il codice).
9. **`rwr_catalogue`** (proposta R-CLS §2, "aggancio per il futuro") — **APERTA**: è un parametro di
   `resolve_engagement` ma `run_session` non lo inoltra (nessuna occorrenza in `Session_Simulator.py`): per
   usarlo bisogna chiamare il risolutore direttamente.
10. **Morale e stima del nemico** — **APERTA**: la proposta li descrive come ingressi del risolutore; nel codice
    di produzione nessuno li fornisce (`morale_for`/`enemy_estimate_for` sono inoltrati da `run_session` e
    consumati dal risolutore, ma usati solo dai test), quindi l'effetto descritto in proposta §3.2-3.3 non si
    manifesta oltre i test. Dalla F4b ricevono la vista di missione, non il blocco.

**Voci aggiunte a `84a47670`: stato a `fa5fbf1e`**

11. **Piano: intestazione e tabella di avanzamento non allineate** — **CHIUSA** (riverificata sul Piano a `fa5fbf1e`). La parte di `84a47670` era già sanata; le lacune che
    restavano a `dcedc541` sono state colmate dagli aggiornamenti del Piano (`ea75a9f5`, «allineamento al lavoro fatto», e quelli del 2026-10-22/23): l'**intestazione** (riga 3) cita ora
    F0-F4c, F5-A/B/C, F6-A, F6-B1, F6-B2, F6-B2bis, G1-G5, F7a, F7b e F8a-F8c; la colonna «Commit» ha i commit reali (F5-A `e723e82a`, F5-B `90f2d4de`, F5-C `4da618b1`, F6-A `00b6b531`,
    F6-B1 `15ac3d3d`, F6-B2 `6b1b7225`, F6-B2bis `96942ca7`, G1 `c1c0f576`, G2 `e1d08121`/`e5465b31`, ..., F7a `9f87a3ad`, F7b `dcedc541`, F8a `c1182d8a`, F8b `33698fb4`, F8c `87aa7dea`/`6d3497bc`/`398ae3ef`) e
    le righe F6-B2bis e G1 dicono «FATTA». Residuo minore (già della voce 24, chiusa il 2026-10-29): le righe F6-B3 e F8-R hanno la colonna «Commit» vuota (l'intestazione non dice più «F8-R in attesa di approvazione»).
12. **Piano: elenco dei «punti aperti rilevati dall'aggiornamento del manuale»** — **CHIUSA** (riverificata). L'ultima riga dice ora
    «ruoli e criteri di fine: i ruoli restano validati ma non letti da `Logic`; bersaglio e regole (ROE, armi designate) sono letti
    dalla F7a e le azioni `Fire_At_Point` dalla F7b (F5-F6 per i criteri di fine); `Operation` è letta dalla F4b+ (`coordination_domains`)»,
    ed è **coerente con il codice** (verificato con una ricerca in `Logic/`: `Mission_Adapter.coordination_domains` legge
    `Operation.mission_ids`/`Mission.operation_id`; `mission.rules.roe` è letta da `Mission_Adapter.target_rules`; i ruoli degli asset no).
    Resta un'imprecisione per omissione, minore: la riga non elenca ciò che *non* è letto (allerta, EMCON, reazione alla minaccia e
    formazione di `MissionRules`; `abort_on_threat`, `last_waypoint`; `OutcomeRule` e missione principale dell'`Operation` — letti dalla F8b da `Command/Session_Types.operation_outcome`, non da `Logic/`).
13. **Manuale a `533cd1f5`: riferimento stantio** — **CHIUSA**. Il §9.2 D1 citava `Logic/Engagement_Resolver.py:160-162`
    per il «re-scheduling delle finestre»; corretto già a `84a47670`. Il testo vero è oggi a `:461-464` (era `:374-377` a `fa5fbf1e` e `:322-324` a `a784a9e7`:
    la F7a ha inserito 50 righe di docstring sopra).
14. **Commento del risolutore: `domain_of`** — **CHIUSA** (`d1686b28`, piano P1). Il commento di `_EngagementRun.__init__`
    (`Logic/Engagement_Resolver.py:1677-1679` a `fa5fbf1e`, oggi `:1974-1976`) dice ora che `domain_of` è «calcolato in `_build_domains` (chiamato subito dopo
    `_build_forces`)»: riscontrato sul codice, `_build_domains` è a `:1862` e la chiamata sta a `:1753`, subito dopo
    `_build_forces` (`:1752`) (a `fa5fbf1e`; oggi `:2177`, `:2068` e `:2067`).

**Voci aggiunte a `a784a9e7`: stato a `dcedc541`**

15. **TOT comune: testo di piano superato dalla decisione del 2026-10-12** — **CHIUSA** (nel manuale già a `a784a9e7`; i residui nei
    documenti sono ora sanati da `d1686b28`, piano P6-P8). Il codice (`Operation` senza `tot`, `Mission_Adapter` senza
    `operation_tots`) non ha più il TOT comune dal commit `03d77640`. Riscontrato sui documenti attuali:
    `Piano_Implementazione_Missione.md` Fase 5 dice «Rende possibili TOT per missione, CAP con tempo sulla stazione e sosta a terra
    **[Esito: il TOT comune d'Operazione previsto qui è stato rimosso il 2026-10-12 ...]**»; `Proposta_Struttura_Missione_Decisioni.md`
    dice «Serve a rispettare il TOT di ogni missione **[Esito 2026-10-12: nessun TOT comune d'Operazione ...]**»;
    `F4_Differenze_Scenari.md`, sezione «F5 passo (c)-(d)», ha sotto il titolo una **nota del 2026-10-19** che rimanda a «Correzione: TOT
    per missione» in fondo alla sezione (il titolo e il corpo parlano ancora di «TOT comune», ma come storia dichiarata della F5-C).
    *Riverificata a `fa5fbf1e` (compito F9, «togliere il TOT comune dai capitoli 2 e 9»)*: una ricerca di «TOT comune», «TOT d'Operazione», `Operation.tot` e `operation_tots` in tutti i capitoli del manuale dà
    **solo la negazione o la storia della rimozione** (capitolo 2 §2.6 e intestazione, capitolo 6 §6.16, capitolo 9 intestazione e §9.4 e questa voce): nessuna affermazione che descriva un TOT comune
    come esistente. La riga F9 del Piano (riga 309) chiede ancora di «togliere il 'TOT comune' nei capitoli 03 e 10»: non c'è più nulla da togliere. Il Piano (Fase 5, riga 161; riga 63 della tabella dei tipi; riga F5-C) dice ora che è stato rimosso.
16. **Docstring di `Mission_Adapter` sulla postura `off_scene`: «finché la F6 non porterà il rientro»** — **CHIUSA** (`d1686b28`,
    piani P3-P4). Il docstring del modulo (`Logic/Mission_Adapter.py:164-166`) dice ora «esce di scena all'arrivo (postura
    `OFF_SCENE_POSTURE`; dal G4b la stessa postura vale per chi esce di scena per `BINGO_EXIT`)» e il commento di `OFF_SCENE_POSTURE`
    (`:373-375`) «ETICHETTA (non più provvisoria: il rientro portato dalla F6 è il bingo)»: riscontrato sul codice; è coerente con il
    comportamento (capitolo 6 §6.15, §6.20).
17. **`Session_Types.SessionOrder`: «gli asset senza missione restano fermi»** — **CHIUSA** (`d1686b28`, piano P5). Il docstring del
    campo `missions` (`Command/Session_Types.py:246-249`) dice ora «Gli asset senza missione non si muovono (dalla F4c gli aerei sono a
    terra e le unità di superficie in difesa); gli asset di missione, dalla F5, sono presenti anche fuori dalla rotta»: riscontrato sul
    codice, coerente con il capitolo 6 §6.14-6.15. (Resta la riga della tabella dei campi in capitolo 2 §2.2, riscritta in questo
    aggiornamento.)
18. **Docstring del risolutore: «Re-scheduling NON implementato (R4, seconda parte)»** — **CHIUSA** (`d1686b28`, piano P2). Il docstring
    di `Engagement_Resolver` (`:374-377` a `fa5fbf1e`, oggi `:461-464`) dice ora «Re-scheduling delle finestre NON implementato **nel risolutore** (R4, seconda parte)
    ... non li fa questo modulo: dal G4b li fa la sessione (`Session_Simulator`, ri-pianificazione dopo il disingaggio)»: riscontrato
    sul codice, non è più ambiguo; è coerente con capitolo 6 §6.20 e §9.2 D1.
19. **Piano, deviazione 15 (F6-B2): «scelte DA CONFERMARE»** — **APERTA, storica** (riverificata). La deviazione 15 del Piano
    (riga 321) ha ancora il titolo «F6-B2, scelte di implementazione DA CONFERMARE (2026-10-13)» ed elenca la riserva fissa
    `BINGO_RESERVE` = 0,10 e il rientro in linea retta come scelte da confermare; non è marcata come confermata o superata, benché le
    deviazioni 16-18 (F6-B2bis, G1, G2) la sostituiscano. Nel codice sono oggi i percorsi a interruttori spenti
    (`F6_BINGO_REVERSE_ROUTE`, `F6_BINGO_DISENGAGE_RESERVE`, capitolo 6 §6.21): superata dal G2 per decisione dell'utente.
20. **Piano, deviazione 19 e G2: «bingo valutato solo alla partenza», «un consumo per aereo e per sessione», «esaurimento in
    ingaggio = solo contatore a zero»** — **CHIUSA dal piano stesso**: sono superati dalle deviazioni 20 (G4a) e 21 (G4b), che
    lo dichiarano. Il codice è coerente con le deviazioni 20-22 punto per punto per quanto verificato (`EPISODE_GAP`
    = 300 s, `t_d` = `min(t_r, fine dei tratti)`, rientro forzato con `forced=True`, interruttori e loro default, S26 con 96
    esecuzioni identiche); nessuna discrepanza trovata fra la deviazione 22 e il codice. (La fotografia da allora è a 982: §8.7.)
21. **Conteggi di test nei documenti** — **APERTA, minore** (riverificata). `F4_Differenze_Scenari.md` dichiara 16 test per S22 e 17 per
    S23; i moduli definiscono 13 e 16 metodi `test_`, perché i test dei mixin (`_GroundChecks`, `_EtaChecks`) sono eseguiti una volta
    per classe (S22: 13 + 3 = 16; S23: 16 + 1 = 17). Non è un errore del codice, ma i numeri non si ritrovano contando i metodi.
    **Nuova istanza, non spiegata da mixin** (F7a): lo stesso documento elenca `Test_Engagement_Resolver.TestTargetRules` con **30** test,
    ma la classe definisce **29** metodi `test_` (nessun mixin) e il totale dichiarato dei test nuovi della F7a (104) torna solo con 29.
    *Riverificata a `fa5fbf1e`*: `Test_Engagement_Resolver.py` e i moduli di S22/S23 non sono cambiati da `dcedc541` (`git diff`), e le sezioni di `F4_Differenze_Scenari.md` che li citano nemmeno (il documento
    ha solo la sezione F8 in più): la voce resta **aperta, minore**.

**Voci aggiunte a `dcedc541`: stato a `fa5fbf1e`**

22. **Documenti della F7a/A-10C: «5 loadout A-10C II con AIM-9M», «Low Level Bomb Run resta False»** — **APERTA, minore**.
    `F4_Differenze_Scenari.md` («Correzione dati A-10C») e il `Piano_Implementazione_Missione.md` (deviazione 23) dicono che
    `self_escort_capability` è stata portata a `True` sui «5 loadout A-10C II con AIM-9M» e che `Low Level Bomb Run` (senza AIM-9) resta
    `False`. Nel registro (`Asset/Aircraft_Loadouts.py:1679, 1713, 1746, 1784, 1818`) i cinque loadout appartengono a **due modelli**:
    tre a `'A-10C Thunderbolt II'` (`Maverick/Gun CAS`, `GBU Precision Strike`, `Heavy CAS`) e due a `'A-10C II Thunderbolt II'`
    (`Maverick/Gun CAS`, `Precision Strike`), e tutti i loadout A-10C dei due modelli sono ora `True`; `Low Level Bomb Run` è un loadout
    dell'**A-20G Havoc** (`:1850`), non dell'A-10C. L'effetto descritto (4 esecuzioni di S28 cambiate) è corretto.
23. **Piano: stato della F7b** — **CHIUSA**. Il messaggio del commit `dcedc541` diceva «F7b verificata e approvata» mentre il Piano riportava la riga F7b come «FATTA (da verificare e approvare)» e
    l'intestazione «... (2026-10-20) F7b, in attesa di approvazione». Il Piano attuale (riverificato a `fa5fbf1e`) riporta F7b «FATTA, verificata e approvata 2026-10-20» (riga 303) e l'intestazione non cita più
    un'attesa di approvazione per la F7b: il Piano è stato aggiornato.

**Voci nuove dell'aggiornamento a `fa5fbf1e` (fase F8), tutte chiuse il 2026-10-29**

24. **Piano: F8-R «in attesa di approvazione» e riga F9 che la elenca come da fare** — **CHIUSA** (riverificata il 2026-10-29). L'intestazione del Piano (riga 3) dice ora «(2026-10-27) F8-R applicata e F9 ...; da fare solo F8d»
    e la riga F9 (riga 309) non elenca più la F8-R come da fare (cita anzi le voci 24-27 e la correzione del difetto 26); la riga F8-R (riga 308) dice «FATTA e APPLICATA 2026-10-23». `Proposta_F8_Sessione_Campagna.md` ha in testa (riga 3) una
    nota datata 2026-10-29 («F8-R fatta e applicata il 2026-10-23 (`dc53af99`): i valori in vigore ... sono in `Context.py:1013-1038`») e sopra la tabella di §4.4 la dicitura «valori prima della ricerca F8-R»; il corpo del contratto non è
    riscritto (la riga 7 dice ancora «F8-R rinviata»: è la storia del 2026-10-22, sotto la nota). **Residuo minore, non di contenuto**: la colonna «Commit» delle righe F6-B3 e F8-R del Piano è ancora vuota.
25. **Costanti di tempo: testi che le dicono ancora «STIME da sostituire con la ricerca F8-R»** — **CHIUSA** (riverificata il 2026-10-29). Dopo il commit `dc53af99` i valori sono in parte ricavati da una ricerca (una sola fonte
    verificata sulla pagina originale), in parte ancora stime di progetto, e il turnaround navale (48 h) è una stima informata senza fonte numerica (capitolo 7 §7.13). I testi segnalati sono stati aggiornati: il docstring di
    `Logic/Readiness.py` (`:12-17`: «I tempi ... sono in `Context/Context` ... valori della ricerca F8-R ... dove la ricerca non ha trovato una fonte il valore resta una STIMA DI PROGETTO»), quello di `Test_Session_Scenarios_S30.py`
    (`:4-7`: «i tempi di turnaround/riparazione di `Context/Context` (ricerca F8-R, in parte STIME DI PROGETTO dichiarate nei commenti)»), quelli di `Test_Readiness.py` (`:4-6`) e di `Test_Context.TestReadinessTables` (`:1443-1444`) (commit
    `f009eb43`, punti P1-P6), la deviazione 25 del Piano («tabelle con i valori della ricerca F8-R, applicati in `dc53af99`, in parte ancora STIME»; «Limiti: costanti di tempo da ricerca F8-R, in parte STIME»), `F4_Differenze_Scenari.md`
    sezione F8 («Dal `dc53af99` ... i valori vengono dalla ricerca ... e in parte restano stime dichiarate») e la nota datata in testa a `Proposta_F8_Sessione_Campagna.md` per la tabella di §4.4 (i valori *prima* della ricerca: 7 200, 9 000, 14 400, 43 200, ...,
    restano nel testo come contratto della F8c). I commenti del codice dei valori (`Context.py:1013-1038`) sono esatti. Il commento di `Readiness.py` sul modello lineare («lineare, STIMA») resta, perché è una stima indipendente dalla ricerca.
26. **`readiness_after_session`: i record degli asset non passati non «restavano»** — **CHIUSA** (corretta in `be8559d7`, 2026-10-29). Il difetto era quello descritto dal manuale a `fa5fbf1e`: il docstring («I record degli asset non presenti in `assets`
    restano nel registro») e la Proposta §4.4 promettevano una conservazione che il codice non faceva, perché la nuova mappa era costruita iterando solo `sorted(assets)` e `record_session` la passava a `CampaignLedger.with_readiness`, che **sostituisce** l'intera
    mappa (`Command/Campaign_Types.py:341-345`): il record di un asset assente dalle forze di quella sessione andava perso, l'asset tornava impiegabile prima del tempo e la sua riparazione ricominciava. La Proposta del difetto 26 lo ha
    misurato con una sonda (non a mano) e ha trovato un difetto **collegato** che il manuale non segnalava: `apply_campaign_processes` toglieva con un warning, senza applicare niente, il record *concluso* di un asset assente. **Correzione**:
    (A) `readiness_after_session` parte ora dai record degli asset non passati (`Logic/Readiness.py:182-184`) e il ciclo sugli asset passati scrive solo le loro chiavi (`:195`); un asset *passato* e distrutto perde invece il suo record (regola 1,
    guardia testata); `with_readiness` resta una sostituzione, perché `apply_campaign_processes` ne ha bisogno. (3b) `apply_campaign_processes` conserva il record concluso di un asset assente, con un `logger.debug` al posto del warning (`:316-321`), e lo
    applica alla prima sessione in cui l'asset torna. **Nessun interruttore** (scelta dell'utente D26-2: è la correzione di un contratto già scritto, non una regola nuova). Coperta da dieci test, nuovi o riscritti: 5 in `Test_Readiness`
    (`test_absent_asset_record_is_kept`, `test_destroyed_present_asset_previous_record_removed` e `test_record_session_keeps_absent_asset_record` in `TestReadinessAfterSession`; `test_absent_asset_record_kept` — il vecchio
    `test_absent_asset_dropped_with_warning` riscritto — e `test_absent_concluded_record_applied_when_asset_returns` in `TestApplyCampaignProcesses`), 1 in `Test_Session_Campaign` (`test_absent_force_keeps_readiness_record`) e 4 in
    `Test_Session_Scenarios_S30.TestS30AbsentForce`; sul codice vecchio ne falliscono nove (la guardia sull'asset distrutto passa, come previsto dal rapporto); lo scenario
    **S30-ABSENT** (3 esecuzioni, fotografia 989) fissa il comportamento (capitolo 8 §8.12). Limiti rimasti: nessun chiamante di produzione, record di id che non ricompaiono più mai rimossi, stato dell'asset assente invariato finché non torna
    (capitolo 6 §6.26).
27. **`CampaignState`: docstring della classe senza `ledger`** — **CHIUSA** (commit `f009eb43`, punti P7-P10, solo docstring). Il docstring della classe (`Context/Campaign_State.py:18-132`) cita ora la chiave `"ledger": dict` (facoltativa), `add_ledger(mission_id, ledger)`,
    `get_ledger(mission_id) → Optional[Dict]` e `restore(mission_id, regions, restore_position=False)` con la nota sulla posizione (F8); i metodi (`:245-263`, `:337`) erano già documentati.

**Voci nuove dell'aggiornamento del 2026-11-04 (sensori D-4b/D-4c, codice `37816355` e `cbc75634`)** — riportate il 2026-11-04 senza correggerle; **entrambe CHIUSE il 2026-11-05** (v. sotto)

28. **Commenti di `Logic/Air_Route_Manager.py` sulle altezze d'antenna e sui sensori** — **CHIUSA il 2026-11-05** (commit `ed8d0fa3`, solo commenti e docstring, e di nuovo `efa8f353`, solo commento; era APERTA, minore). **Stato attuale**: il commento sulle altezze d'antenna (`Logic/Air_Route_Manager.py:658-668`) dice che la chiave `antenna_height` può stare nei dizionari `radar`/`TVD`/`visual`, la dichiarano SCR-270 (16,8 m) e tre siti fissi
    (Chain-Home 73 m, Wassermann 37 m, AMES-Type-80 11,4 m, tutti dedotti) e che gli **11** record EWR senza il dato usano i 20 m, «gli EWR sono 15: 8 mobili/semimobili e 7 siti fissi»; il commento di testa della fabbrica (`:633`) cita `radar`/`TVD`/`visual` e il docstring di `sensor_antenna_height` (`:715`) cita `'radar'/'TVD'/'visual'`. Verificato leggendo `git show ed8d0fa3` (diff di soli commenti: il messaggio
    del commit dichiara `Test_Threat_AA_Factory` Ran 58 OK, **non rieseguito** qui). Il testo che segue è quello **originale della voce** (2026-11-04), conservato per riferimento; i suoi `:riga` sono **quelli di allora**. Il commento sulle altezze d'antenna (`:650-654`) dice che la chiave opzionale `antenna_height` non è presente in nessun record («nessun record la contiene oggi») e che
    non c'è nessun record EWR («nessun record EWR oggi»): dal 2026-11-04 il registro ha otto EWR e lo **SCR-270 dichiara** `antenna_height` 16,8 (`Asset/Vehicle_Data.py:4655`, letta da `sensor_antenna_height`, `:701`). Il commento di testa della fabbrica (`:620-632`) e il docstring di `sensor_antenna_height` (`:702`) citano solo
    `radar`/`TVD`, mentre la funzione tratta anche `visual`. Il comportamento del codice è corretto: sono i testi a essere rimasti indietro.
29. **Documenti di progetto non aggiornati dopo la D-4b/D-4c** — **CHIUSA il 2026-11-05** (commit `421cf999`, e per il blocco C `f33902ba`; era APERTA, minore). **Stato attuale** (verificato leggendo i file il 2026-11-05): `F4_Differenze_Scenari.md` ha la sezione «D-4c e D-4b — sensore visivo di ripiego e radar EWR (2026-11-04)» (`:2628`) con i blocchi A, B e C e i limiti; `Piano_Implementazione_Missione.md` ha la riga D-4b/D-4c (`:310`) e l'intestazione (`:3`)
    con il blocco C; `Proposta_Volumi_Rilevamento_Intercettazione.md` §9 ha la nota di stato «(b) e (c) FATTE» (`:635-639`). Il testo che segue è quello **originale della voce** (2026-11-04), conservato per riferimento. `F4_Differenze_Scenari.md` non ha la sezione sulla D-4c (20 esecuzioni nuove S31-VISUAL, le altre identiche) né la nota sul blocco B (nessuna differenza); `Piano_Implementazione_Missione.md` non cita
    gli EWR presenti nei registri accanto ai riferimenti agli EWR (`:318`, `:458`: il cueing resta fuori perimetro); `Proposta_Volumi_Rilevamento_Intercettazione.md` §9 (decisione D-4, `:630`) non risulta avere la nota di stato (cercata solo per parola chiave, non riletta per intero). La Proposta dei sensori li elenca (§4, «Documenti da aggiornare dopo») come da fare da altri. Il manuale è
    aggiornato in questo punto.

**Divergenze fra `Proposta_F8_Sessione_Campagna.md` e il codice della F8** (non sono errori: scelte o semplificazioni dichiarate nei rapporti o verificate qui): `validate_session` ha 4 passi nel codice (finestra, disgiunzione, blocchi, per
missione con le lettere a–f) invece dei 6 numerati dalla Proposta, con la stessa sostanza e lo stesso ordine delle violazioni; `Readiness` usa una tolleranza locale `_TIME_EPS = 1e-9` (`:46`) invece di importare
`Contact_Scheduler.TIME_EPS` (Rapporto F8c1, scelta minore), mentre `Session_Validator` importa `CS.TIME_EPS` (`:33`); `Campaign_Types` si dice «solo libreria standard» ma importa il logger di progetto (`:31-34`); `get_ledger` restituisce
`None` anche per una missione di campagna non registrata (la Proposta non lo specificava; è testato); i test dell'esecutore non coprono `final_positions` di un aereo `off_scene` (la Proposta lo prevedeva nella F8b: il punto
d'uscita) né `MISSION_SPEED` e il caso positivo di `MISSION_START_INVALID` nel validatore; la sequenza di S30 e le sue precondizioni sono quelle della Proposta (§4.4), con due test in più della sessione principale (`test_aircraft_land_on_base`,
`test_session1_readiness_records`).

**Divergenze fra `Proposta_F7_Bersagli_Filtro_Armi.md` §6 e il codice della F7b** (non sono errori: le dichiara `F4_Differenze_Scenari.md`,
sezione F7b, «Scelte dove il piano lasciava margine»; qui verificate sul codice): `fire_orders(mission, movement, t0)` invece di
`(mission, movement, asset)` (l'asset è in `movement.asset_id`, `t0` serve alle condizioni `AT_TIME`, `Logic/Area_Fire.py:144`);
`area_fire_weapon(shooter, distance_m, weapon=None, stock_of=None)` con il parametro `stock_of` in più e un `AreaWeapon` invece del
record privato (`Logic/Fire_Control.py:1142`); `area_fire_pk(weapon, target, grounded=False)`; `resolve_area_fire(..., *, inactive_from,
grounded_at)` con due parametri keyword in più e valore di ritorno `Optional` (`Logic/Area_Fire.py:231`); l'istante `AT_TIME` è
`max(arrivo, t0 + time)` (il piano scriveva `max(arrivo, time)`); l'esito è applicato a **tutti** i blocchi, non solo al blocco del
tiratore e ai colpiti; il «nemico» è l'altro schieramento A/B (`block_owner`), non il `side` del blocco; un aereo *in volo* non è
mai colpito (il piano non lo diceva).

**Limiti nuovi dichiarati nella documentazione di progetto** (non sono incoerenze: sono limiti di modello dichiarati in
`F4_Differenze_Scenari.md`, nel Piano (deviazioni 22-25) e nei docstring, e verificati sul codice; il dettaglio è in §9.1,
sezioni «Limiti introdotti dalla fase F4», «Limiti introdotti dalle fasi F5, F6 e G1-G5», «Regole d'ingaggio di missione (F7a)» e
«Fuoco su posizione (F7b)» e **«Limiti della campagna (F8)»**): dati `emergency` del registro non tarati; regola WW2 non implementata; validatori di pianificazione
fuori da `run_session`; nessuna salva offensiva dopo il bingo; decisione presa alla fine dell'episodio; nessun rientro per danno; terra
e mare senza bingo; F6-B3 S24-GLIDE (aperto fino al 2026-10-23, poi chiuso senza cambi); episodi «vuoti» per finestre di aerei distrutti; S27 senza intercettori aerei veri; nessun
cueing del tiro; condivisione istantanea; nessuno shelter o hangar; **politica d'armi solo per le missioni aeree e tabella di
progetto non tarata; designazione geometrica alla prima decisione; fuoco su posizione con costanti STIMATE (50 m, 0,25 m/mm, 25 m), solo
terra e mare, niente intercettazione né fuoco amico; ciclo di campagna senza chiamanti di produzione; tempi di turnaround e riparazione non tarati
(una sola fonte verificata; turnaround navale 48 h = stima senza fonte numerica); nessuna logistica (F8d non fatta); processi applicati all'inizio della
sessione successiva; riparazione a gradino; aereo `off_scene` che non cambia posizione; Operazioni per sessione**.

**Aggiunta del 2026-11-13 (voci 30-33, tutte APERTE e minori: commenti e docstring del codice rimasti indietro rispetto al comportamento; il manuale le riporta, non le corregge perché il codice è sola lettura per questo lavoro).** Verificate sul codice a `a389cadb`. **Stato aggiornato il 2026-11-19 (codice `31f81967`): 30, 32 e 33 CHIUSE, 31 chiusa parzialmente (punto (b) aperto)** (dettaglio nelle singole voci e nel riepilogo dopo la voce 33).

30. **Commenti di testa dei registri dei missili aria-superficie** — **CHIUSA il 2026-11-19** (commit `dad7c66f`, 2026-11-14, solo testo; verificata sul codice a `31f81967`). I commenti a `Asset/Aircraft_Weapon_Data.py:2115` e `Asset/Ship_Weapon_Data.py:1239` ora dicono «Letti dal motore: 'munition_class' e 'ad_detectable' da `Fire_Control` (regola BI, interruttore spento di default); 'diameter_mm' e 'mass_kg' non ancora» *(dal 2026-12-01 i due commenti dicono «interruttore acceso di default dal 2026-12-01», `Asset/Aircraft_Weapon_Data.py:2115` e `Asset/Ship_Weapon_Data.py:1239`; il resto della voce è invariato)*; il testo è vero: `munition_class` e `intercept_domains_for` leggono i due campi (`Logic/Fire_Control.py:766`, `:804`, `:818`), `BI_AD_TARGET_RULE = False` (`Logic/Engagement_Resolver.py:607` a `31f81967`; **`= True` a `:632` dal 2026-12-01**), e `diameter_mm`/`mass_kg` non sono letti da nessun file di codice non di test fuori dai due registri (ricerca per nome sul sorgente). Testo originale della voce, conservato: i commenti dicevano «'munition_class', 'ad_detectable', 'diameter_mm', 'mass_kg'. **Nessuno è ancora letto dal motore.**» (sopra `'MISSILES_ASM'`), **falso dal blocco 2 della BI** (`0f275d55`): `Fire_Control.munition_class` e `intercept_domains_for` leggono `munition_class` e `ad_detectable` (`Logic/Fire_Control.py:766`, `:804`, `:818`);
    solo `diameter_mm` e `mass_kg` non sono letti da nessun codice del motore (sono dati di supporto, verificati dai test dei dati). Già segnalata dalla sezione BI di §9.1; qui promossa a voce perché è un commento **in un file di dati** che chi aggiunge un missile leggerà.
31. **Docstring del risolutore non aggiornati alla FP** — **CHIUSA parzialmente il 2026-11-19: (a) CHIUSA, (b) ANCORA APERTA** (verificata sul codice a `31f81967`). (a) **CHIUSA** da `dad7c66f` (2026-11-14, solo testo): il punto 1 della catena nel docstring del modulo (`Logic/Engagement_Resolver.py:14-20`) ora dice «Un'estrazione per coppia, direzione e passaggio nel volume proprio (v. "Rilevamento per passaggio", FP: un solo passaggio, e quindi una sola estrazione, è il caso comune)», coerente con la sezione «Rilevamento per passaggio nella portata propria (FP)» (`:204`) e con il capitolo 4 §4.35. (Testo originale della voce: «una sola estrazione per coppia e direzione decide sia se sia a che distanza avviene il rilevamento», vero solo per occasione di rilevamento, non per finestra.) (b) **ANCORA APERTA**: `dad7c66f` non ha toccato il docstring di `_Candidate`, che a `31f81967` è a `:1756-1762` (la voce lo dava a `:1746-1752` a `a389cadb`: le righe sono salite) e dice ancora che `t_cpa` e `distance_cpa` «vengono dalla finestra di contatto (ripiego del controllo di portata senza tratti di rotta)». Il codice distingue due casi: con **0 o 1 passaggio, o senza i tratti di rotta** (percorso unico di `_detect`, da `:2335`) il candidato prende il CPA della finestra (`t_cpa=float(window.t_cpa)`, `:2388-2389`), e il docstring vale; con **due o più passaggi** (`_detect_passes`, `:2560`, chiamato a `:2342-2343`) il candidato prende il CPA **del passaggio**, calcolato da `_pass_cpa` (`:2586`; la finestra è solo il ripiego di `_pass_cpa` quando non si trova il CPA, `:2546`) e passato a `_Candidate(..., t_cpa=t_cpa, distance_cpa=distance)` (`:2607-2608`). Il docstring è quindi **incompleto**: non nomina il caso dei passaggi multipli. Nessun effetto sul comportamento.
32. **Data segnaposto nel docstring della VA** — **CHIUSA il 2026-11-19** (commit `dad7c66f`, 2026-11-14, solo testo; verificata a `31f81967`). Il titolo della sezione del docstring del modulo (`Logic/Engagement_Resolver.py:145`; la voce lo dava a `:144`) ora è «Quota nel volume d'ingaggio (VA, 2026-11-10)», la data del blocco 1 della VA (`585dbc65`, 2026-11-10); nel file non resta alcun «2026-11-xx» (ricerca per `xx`). Testo originale della voce: «2026-11-xx» invece della data.
33. **Riferimento di riga obsoleto in un docstring di test** — **CHIUSA il 2026-11-19** (correzione nel commit di fine sessione del 2026-11-19, `git log -- Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S33.py`; `dad7c66f` non toccava i test). Il docstring di `TestS33DetectionPerPass.test_first_passes_draw_from_the_engagement_stream` (`Test/Test_Session_Scenarios_S33.py:180-181`) citava `Engagement_Resolver.py:4277-4278` (a `31f81967` `run()` era a `:4248` e `self._detect()` a `:4249`; a `a389cadb` a `:4238-4239`: il riferimento invecchiava a ogni modifica del risolutore). Ora il docstring cita **per nome di simbolo**, non per riga: «la fase di rilevamento, `_detect`, e' la prima chiamata di `run()` del risolutore» (letto nel file di test); l'affermazione è vera, `run()` chiama `self._detect()` per prima (`Logic/Engagement_Resolver.py:4248-4249`). Nessun effetto sul comportamento.

**Aggiornamento del 2026-11-19 (stato delle voci 30-33, codice `31f81967`).** CHIUSE **30** e **32** (commit `dad7c66f`) e **33** (correzione nel working tree, commit da indicare: riferimento per nome di simbolo, non più per riga); **31 chiusa parzialmente** ((a) chiusa da `dad7c66f`, (b) aperta: docstring di `_Candidate` incompleto). Stato complessivo di 28-33: CHIUSE 28, 29, 30, 32, 33; chiusa parzialmente 31 (resta aperto il punto (b)). Le voci 1-29 non sono state ricontrollate in questo aggiornamento.

**Aggiunta del 2026-11-20 (voci 34-38: divergenze fra manuale e codice emerse dalla stesura della guida concettuale; verificate sul codice a `fd2af921`; correzioni **solo nel testo del manuale**, il codice e i test non sono toccati).** Il codice prevale. Le voci 34-37 erano **vere divergenze** e sono corrette nei punti indicati (con la frase originale conservata o rimandata a un'annotazione «corretto il 2026-11-20»); la 38 **non è una divergenza** e non è stata modificata.

34. **Profilo d'attacco: il motore ricalcola gittata e tempo di caduta, non li legge dal profilo** — **CORRETTA nel testo il 2026-11-20** (era APERTA). Il manuale (capitolo 7 §7.9, paragrafo su `Attack_Types`, e il diagramma D15; §9.3 e §9.4, righe sul pianificatore d'attacco) diceva o lasciava intendere che il DES **legge** `AttackProfile.release_slant_range_m` e `fall_time_s` (→ `ShotSpec.max_range` e `time_of_flight`), come dichiarano i commenti dei campi (`Command/Attack_Types.py:101-102`) e il docstring del modulo (`:9`). **Nel codice** la `ShotSpec` di una bomba è calcolata da `Fire_Control.shot_spec_for` (`Logic/Fire_Control.py:823`, ramo a `:839-851`) con `Weapon_Delivery.bomb_engagement_estimate` (`:343`, «senza profilo pianificato», rilascio livellato), sulla quota **corrente** tiratore−bersaglio (`:974`) e sulla velocità `attack` del loadout (`_attack_speed_kmh`, `:885`): **stessa balistica** del livello 1 del pianificatore, non il **risultato** del suo livello 2 (quota, profilo, azimut scelti). Nessun modulo di produzione legge un campo di `AttackProfile` se non `weapon` (arma designata). **Restano**: i commenti di `Attack_Types.py` sono **stantii** (segnalati, non toccati: codice) e «collegare il profilo al motore» è ancora **da fare** (§9.3). Nessun effetto sul comportamento del motore.
35. **Relitto mai riparato** — **CORRETTA nel testo il 2026-11-20** (era APERTA). Il capitolo 5 §5.1 (punto 5, «la soglia `Destroyed` resta a `health <= 15`») descrive il residuo del 15% come «oggetto recuperabile (`repair_time`)»: è l'**intenzione** della decisione. **Nel codice** il relitto non è mai riparato: `Readiness.repair_s` dà `None` per un asset distrutto (`Logic/Readiness.py:126-128`), `readiness_after_session` non gli scrive nessun record (`:199-201`), `apply_campaign_processes` toglie il suo record senza ripararlo (`:323-325`); `Asset.repair_time` / `t2r` non è letto da nessuna regola (capitolo 7 §7.13). Nessun effetto sul comportamento; il capitolo 5 §5.1 ha ora l'annotazione.
36. **Meteo e nebbia di guerra non collegati di default** — **CORRETTA nel testo il 2026-11-20** (era APERTA). La voce «Fog-of-war reale — collegato al rilevamento» di §9.1 e la riga «Fog-of-war reale | Fatto» di §9.3 si leggevano come se le sessioni applicassero il fattore. **Nel codice** `run_session(detection_factor=None)` (`Session_Simulator.py:2197`, inoltrato a `:2807`) non applica nessun fattore ambientale (`Engagement_Resolver.py:2361`) e **nessun codice di produzione** costruisce o passa un fattore (`meteo_detection_factor`, `weather_detection_factor_fn`, `recon_detection_factor_fn`, `region_recon_detection_factor`, `combine_detection_factors`: solo test e scenari); il conduttore di campagna inoltra i `**run_kwargs` del chiamante (`Session_Campaign.py:147`). Annotazioni in §9.1, §9.3, capitolo 4 §4.18 e capitolo 7 §7.4.
37. **Postura ed esito d'Operazione «non calcolati»** — **CORRETTA nel testo il 2026-11-20** (era APERTA). (a) Il capitolo 2 §2.7 (e §9.1, «Limiti della Missione») dicevano che `MISSION_TYPE_POSTURES` è «solo un dato» che **nessun modulo di produzione** legge: **non è vero dalla F5**, `Mission_Adapter.final_posture` ne legge la postura di riferimento (`Context.postures_for(...)[1]`, `Mission_Adapter.py:1616`; `Context.py:609`) per l'etichetta di postura finale di un asset di terra o mare in movimento o in missione sul posto; le posture ammesse (`[0]`) non sono lette da nessuno. (b) Il capitolo 6 §6.16 e una voce di §9.1 («Missione come unità d'ingaggio») dicevano che nessuno calcola la `OutcomeRule` dell'Operazione: **non è vero dalla F8b**, `Session_Types.operation_outcome` (`Command/Session_Types.py:528`) è chiamata da `run_session` per ogni `Operation` dell'ordine (`Session_Simulator.py:3190`). Il capitolo 6 §6.24 e un'altra voce di §9.1 («Esito di missione») lo dicevano già giusto: le due frasi errate erano rimaste dalle fasi F4-F5.
38. **Intercettazione certa: controllato, NON una divergenza** (nessuna modifica). Ogni canale disponibile ferma un colpo con certezza, senza estrazione: l'allocazione per salva di `_on_resolve` (`Logic/Engagement_Resolver.py:3851`; ciclo degli intercettori fino a `min(canali, scorta)`) non usa l'RNG, la sola estrazione della funzione è quella del danno (`self._draw()` a `:3977`). Il manuale lo dichiara già: capitolo 7 §7.5 («Pk dell'intercettore = 1 per canale — ipotesi ottimistica per la difesa, primo candidato alla ricalibrazione»); il capitolo 4 §4.5 descrive l'allocazione ma **non** dice espressamente «senza estrazione» (omissione, non contraddizione). **Aggiunta il 2026-11-20:** il capitolo 4 §4.5 ora lo dice espressamente («senza estrazione», con il rinvio a questa voce); resta una non-divergenza.

**Aggiunta del 2026-11-20, seconda (voci 39-41: tre divergenze fra manuale e codice trovate dalla verifica della guida concettuale; verificate sul codice a `f51ea57d`; correzioni **solo nel testo del manuale**, il codice e i test non sono toccati).** Tutte e tre erano **vere divergenze** e sono corrette nei punti indicati, con l'annotazione «corretto il 2026-11-20».

39. **«Senza RWR un aereo non percepisce mai i SAM»: falso** — **CORRETTA nel testo il 2026-11-20** (era APERTA). Il limite «Soglia di rottura stocastica» di questo capitolo (punto «Fuoco senza risposta») diceva che nei registri aerei non c'è nessun sensore in modo `ground`. **Nel codice** un SAM (`Vehicle`) è un bersaglio in modo `ground` (`DETECTION_MODE_BY_CLASS`, `Logic/Contact_Scheduler.py:104-109`; `mutual_detection_ranges`, `:1083`, `:1096`) e `Mobile.detection_range` (`Asset/Mobile.py:1592`; `_sensor_range_km`, `:1534`) restituisce il massimo fra radar, TVD e visivo con capacità `ground` del modello. **Contati sui registri** (interprete `.direnv/python-3.12/bin/python3` con `PYTHONPATH` sulla root del repo, `Mobile._sensor_range_km(record, sensore, 'ground', 'acquisition_range')` su ogni record di `Aircraft_Data._registry`): **35 dei 65 modelli d'aereo** hanno almeno un sensore `ground` con portata > 0 (**27 radar, 24 TVD**, alcuni hanno entrambi); per esempio l'F-16C Block 52d ha radar 55 km e TVD 95 km. Gli altri 30 modelli non hanno un sensore proprio che veda un SAM (resta l'RWR, capitolo 4 §4.23). Il testo ora dice «un aereo rileva un SAM con un proprio sensore verso terra (35 modelli su 65) o lo percepisce con l'RWR».
40. **«Nessun sensore `ground` per carri, corazzati, artiglieria e per le navi»: vero ma con eccezioni non dichiarate** — **CORRETTA nel testo il 2026-11-20** (era APERTA, minore). Il limite «Sensori 'ground' assenti nei registri» di questo capitolo (primo elenco dei limiti) e la sezione «Sensori dichiarati di test» del capitolo 8 (`09_Validazione.md`, §8.1) non nominavano le eccezioni. **Contati sui registri** con lo stesso comando della voce 39 su `Vehicle_Data._registry` e `Ship_Data._registry`: dei **79 veicoli** solo **4** hanno un sensore `ground` (tutti `SAM_Small`, tutti TVD: Strela-1-9P31 8 km, MIM-72G Chaparral 10 km, 9K35 Strela-10 10 km, M6 Linebacker 12 km di `acquisition_range`; `Asset/Vehicle_Data.py:4070`, `:4135`, `:4262`, `:4456`); per le categorie `Tank` (18), `Armored` (19), `Artillery_Semovent` (12), `AAA` (4), `EWR` (15), `SAM_Medium` (2), `SAM_Big` (1) nessun record ha portata `ground`. Le **23 navi** hanno `'ground': (False, {})` (nessuna capacità, `Asset/Ship_Data.py`) e il radar in modo `sea` in **23 su 23**: non hanno un `ground`, hanno il `sea`. Per i carri, i corazzati e l'artiglieria la conclusione resta quella di prima: due forze terrestri non si vedono mai senza un sensore dichiarato di test.
41. **`air_self_defence` «vale per le missioni aria-suolo»: troppo stretto** — **CORRETTA nel testo il 2026-11-20** (era APERTA). Il capitolo 4 §4.32 (tabella dei campi di `TargetRules`) e il capitolo 6 §6.10 (riga di `target_rules`, `07_Orchestratore_Session_Simulator.md`) dicevano che il flag vale per le sole missioni aria-suolo; lo stesso docstring di `TargetRules` (`Logic/Engagement_Resolver.py:1004-1006`) dice «vale per le missioni aria-suolo». **Nel codice** il flag è `True` quando la politica d'armi della missione dà alla classe aria la regola `self_defence` (`Logic/Mission_Adapter.py:1991-1992`) e la tabella `MISSION_WEAPON_POLICY` (`Context/Context.py:662-680`) la dà a CAS, Strike, Pinpoint_Strike, SEAD, Anti_Ship **e** a Recon, AWACS, Tanker, Transport; non la dà a CAP, Fighter_Sweep, Intercept, Escort (regola `any`) né a terra e mare (politica `None`). La tabella dello stesso capitolo 4 §4.33 era già giusta: la frase della tabella dei campi la contraddiceva. **Il docstring del codice resta com'è** (il codice è sola lettura per questo lavoro): è una discrepanza di commento nello stile delle voci 30-33, da segnalare a chi può toccare il codice.

**Aggiunta del 2026-11-25 (voci 42-43: divergenze fra manuale e codice dopo l'accensione della regola L1 rivista; verificate sul codice del branch `ai/des-l1-revisione` dopo `3bd4058b`; correzioni **solo nel testo del manuale**, il codice e i test non sono toccati).**

42. **Regola L1 descritta come «lancio dentro il V_I = non si intercetta mai»** — **CORRETTA nel testo il 2026-11-25** (era APERTA: divergenza **creata dall'accensione dell'interruttore**, non un errore della stesura). Il manuale (capitolo 4 §4.5, §4.24 «Regola L1», il diagramma D24, la sezione S35, §4.26; capitolo 7 §7.5 in `08_Supporto_Trasversale.md`; questo capitolo, §9.1 «S35 dipende da L1» e il paragrafo «Difesa dai missili A6») descriveva la regola del 2026-09-28 (colpo intercettabile solo da fuori dal V_I di `Mobile.air_defense_volume`, nessuna condizione sul lanciatore). **Nel codice** (al momento della voce, con `L1_IMMEDIATE_TARGET_RULE = True`; **oggi senza interruttore**, `bbaa61c1`), `_may_intercept` (`:3725-3753`) esclude un colpo solo se il punto di lancio è nel cilindro di almeno una arma `Anti_Missile` dell'intercettore (`Mobile.interceptor_envelopes`) **e** il lanciatore è un bersaglio immediato (rilevato all'istante del lancio e a portata di un'arma con scorta, `_immediate_target`, `:3780-3812`); la regola precedente (`_may_intercept_volume`) era raggiungibile solo spegnendo l'interruttore ed è stata **eliminata** il 2026-11-25 (pulizia L1, merge `bbaa61c1`). Dopo la pulizia il testo del manuale non descrive più alcun ramo «spento». Correzioni: il testo nuovo in §4.24, le citazioni di riga riallineate in §4.5/§4.24/§4.26/§4.29, il diagramma D24 (condizione a due parti), la sezione S35 («dipende ancora da L1, per una ragione diversa»: zona dell'AK-630 della Rezky a 4 km), la sezione S19AD, la riga sugli interruttori di capitolo 6 §6.21 e l'Atlante del risolutore. Il margine stretto «12,2 km» di `S35-ADTGT-2` non compare più nelle coppie valutate (Proposta §1.5, L-2).
43. **Citazioni di riga del capitolo 4 riallineate solo per i passi toccati** — **APERTA (minore)**. Le righe `:riga` verso `Engagement_Resolver.py` nel capitolo 4 erano già disallineate prima della revisione (esempio: `_may_intercept` citata a `:3019-3042` e `:3671-3694` contro `:3719-3742` al commit `0c7263cd`, Proposta R-6). Il 2026-11-25 sono state riverificate e aggiornate **solo** quelle dei passi che riguardano L1, R-INT, il ciclo di allocazione di `_on_resolve` (§4.5, §4.24, §4.26, §4.29), L2 (al `bbaa61c1`: `:2911-2913`, `:3304-3330`) e `Asset/Mobile.py` per le armi intercettrici; le altre (per esempio quelle di L3, `:2743-2793`, e `_on_decide`, `:2795-2801`, nella sezione «Regola L3» del §4.24) sono quelle di una stesura precedente e **non sono state ricontrollate**: vanno lette come indicative e verificate per nome di simbolo (`grep`).

**Stato aggiornato al 2026-11-25 delle voci 42-43** (dopo la pulizia L1, `bbaa61c1`): **42 CORRETTA nel testo e nel codice descritto (nessun interruttore); 43 APERTA (minore)**; le citazioni di riga dei passi L1/R-INT/ciclo di allocazione/L2 del capitolo 4 sono state **riallineate** al `bbaa61c1`, le altre restano indicative. Le voci 1-41 non sono state ricontrollate in questo aggiornamento (salvo la 5, ritoccata per le righe di `Salvo` e `_position_at`).

**Stato aggiornato al 2026-11-20 delle voci 30-41**: chiuse 28, 29, 30, 32, 33, 34, 35, 36, 37, 39, 40, 41 (le ultime sette nel testo, non nel codice; per la 41 il docstring di `TargetRules` nel codice resta con la frase vecchia); chiusa parzialmente 31 (aperto il punto (b)); 38 non è una voce aperta. Le voci 1-27 non sono state ricontrollate.
