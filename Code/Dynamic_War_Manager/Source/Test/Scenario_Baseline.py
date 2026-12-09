"""Fotografia di non regressione degli scenari di sessione (Fase 0 del piano della Missione).

V. `Analysis/Document/Piano_Implementazione_Missione.md`, §0 punto 2 e Fase 0: dalla Fase 3 la
porta di sessione cambia, e servono numeri per dimostrare che a parita' di input il motore
produce la stessa storia. Questo strumento esegue gli scenari di sessione esistenti, riassume
ogni `SessionOutcome` in una forma deterministica e la salva su JSON (`--capture`), oppure la
confronta con una fotografia salvata (`--compare`).

Il nome del file NON comincia con `Test_`: `unittest discover -p "Test_*.py"` non lo esegue.

## Come trova gli scenari: riuso, non duplicazione

Gli scenari NON sono ricostruiti qui. Lo strumento esegue le stesse "unita'" dei test:

* per le classi di scenario (S1-S20, validazione) il loro `setUpClass`, che costruisce le
  forze con `Scenario_Fixtures` ed esegue tutte le repliche/varianti usate dai test;
* per `Test_Session_Simulator` (test dell'orchestratore, nessun `setUpClass`) un elenco
  scelto di METODI di test, eseguiti con `TestCase.run` (setUp/tearDown compresi).

Durante l'esecuzione `Session_Simulator.run_session` e' sostituita da un registratore che
chiama l'originale, poi riassume l'esito E lo stato reale degli asset delle forze passate
(letto subito dopo la chiamata: in S11 e nella mini-campagna di validazione la sessione
successiva muta di nuovo le stesse istanze). Tutti i chiamanti (Scenario_Fixtures.run, S11,
Test_Session_Simulator) passano per l'attributo di modulo `SS.run_session`, quindi il patch
li intercetta tutti. Le asserzioni dei test NON sono eseguite per le classi di scenario
(solo `setUpClass`); per i metodi di Test_Session_Simulator un'asserzione fallita e'
segnalata su stderr ma non impedisce la registrazione.

Le repliche che i metodi di test di scenario rieseguono per verificare la riproducibilita'
(es. S9R `test_reproducible_with_the_same_seed`, la replica di S19 in `setUpClass`) sono
comunque catturate se stanno in `setUpClass`; quelle nei metodi no (sono copie, per
costruzione, di un'esecuzione gia' catturata).

## Nomi stabili

Chiave di un'esecuzione: `<scenario>/<session_id>[/<variante>]`. Molte classi eseguono lo
STESSO `session_id` in piu' varianti (con/senza CAS, soglie diverse, ...); la variante e'
ricavata dall'indice di occorrenza di quel `session_id` nell'unita' (l'ordine delle chiamate
in `setUpClass` e' fisso), tradotto in un nome leggibile dalla tabella `UNITS`. Senza nome
dichiarato si usa `#<n>`. Se un `setUpClass` cambia l'ordine delle varianti, le chiavi
cambiano di conseguenza: va aggiornata la tabella dei nomi.

## Cosa registra (per esecuzione)

`summarize_run`: intervallo della sessione, forze dei due lati e parametri di chiamata
riconoscibili, esiti di forza per ingaggio (HELD/DISENGAGED/DESTROYED con tempi, perdite,
erosione, shock, soglia), stato finale per asset (salute, operativo, distrutto, munizioni,
scorta per arma, intercettori, carburante), munizioni consumate per asset e per arma,
intercettazioni per asset e per arma, eventi di carburante, conteggi (salve, intercettazioni,
danni, distruzioni) e le liste complete degli eventi di danno, munizioni e intercettazione in
ordine d'esito. I float sono arrotondati a `ROUND_DIGITS` decimali (-0.0 normalizzato), le
chiavi sono ordinate: due catture dello stesso codice devono essere identiche byte per byte.

## Parametri di chiamata dopo la F3 (porta delle missioni)

Dalla F3 del piano della Missione `run_session` non ha piu' il parametro `routes`: le rotte
arrivano dalle missioni dell'ordine. Perche' la fotografia della Fase 0 resti confrontabile, la
voce `call.parameters.routes` e' RICOSTRUITA dalle missioni (`Mission_Adapter.mission_routes`:
gli asset che ricevono una rotta), con lo stesso significato di prima; una lista vuota equivale
all'assenza della voce (prima `routes={}` e nessun `routes` producevano due forme diverse dello
stesso fatto, "nessuno si muove"), e il confronto la normalizza cosi' su entrambi i lati.

## Esiti di forza dopo la F4b (la missione e' l'unita' d'ingaggio)

Dalla F4b `ForceOutcome.force_id` e' il `mission_id` (o l'id del blocco per un blocco senza
missioni) e `ForceOutcome.block_id` il blocco. Nella fotografia: ogni voce di `engagements` ha
`force_id` = forza d'ingaggio e, solo se valorizzato, `block_id`; `force_outcomes` resta chiavato
per BLOCCO (gli esiti delle sue forze d'ingaggio, nell'ordine degli ingaggi), cosi' con una
missione per blocco ha la forma di prima. Il riepilogo `--summary` aggiunge, per i blocchi con
piu' forze d'ingaggio, l'esito di ciascuna (`<mission_id>.mission_outcome`).

## Postura nell'esito dopo la F5-B

Dalla F5-B `SessionOutcome.postures` porta la postura a fine sessione di ogni asset: il riassunto
la registra nella voce `postures` (solo se l'esito la porta, quindi assente nelle fotografie
precedenti). `--ignore postures` la esclude dal confronto su entrambi i lati, per separare le
esecuzioni cambiate nella storia (contatti, colpi, danni) da quelle cambiate solo per la postura.

## ETA effettive dopo la F5-C

Dalla F5-C il riassunto registra anche `actual_etas` (`{mission_id: [ETA effettiva | None, ...]}`
da `MissionOutcome.actual_etas`: istanti d'arrivo ai punti, attese WAIT/ETA bloccate/TOT
comprese), solo se l'esito porta esiti di missione. `--ignore actual_etas` la esclude dal
confronto, come `postures`.

## Carburante per tratto dopo la F6-A

Dalla F6-A i `FuelEvent` sono uno per TRATTO (movimento e soste, che consumano nel tempo alla
crociera) e il carburante vincola movimento e contatti (interruttori `Session_Simulator.F6_FUEL_PER_LEG`
e `F6_FUEL_CONSTRAINT`). Nella voce `fuel` gli eventi di movimento hanno la forma di prima; quelli dei
tratti fermi portano anche `stationary` e `duration`. `--ignore fuel_events` esclude la voce `fuel` e i
conteggi `counts.fuel_events`/`counts.fuel_exhausted` su entrambi i lati (la sola FORMA degli eventi):
il carburante finale per asset (`assets.*.fuel`) resta nel confronto, quindi un cambio di sostanza
(consumo delle soste, esaurimento che ferma l'asset) resta visibile.

## Fine di attivita' e postura `destroyed` dopo la F6-B1

Dalla F6-B1 i criteri di stato dichiarati in `EndCriteria` chiudono l'attivita' degli asset
(`Session_Simulator.F6_END_CRITERIA`) e un asset distrutto a fine sessione ha postura `destroyed`
(`Session_Simulator.F6_DESTROYED_POSTURE`). Nessuna voce nuova nel riassunto: la postura `destroyed`
cambia solo i valori della voce `postures` (separabile con `--ignore postures`); lo stato di missione
e i motivi di fine per asset NON sono registrati nella fotografia (si verificano nei test di S25 e con
una cattura estesa fuori dal repository, v. `F4_Differenze_Scenari.md`, "F6 passo B1").

## Bingo dopo la F6-B2

Dalla F6-B2 un aereo che arriva al bingo torna alla base idonea piu' vicina
(`Session_Simulator.F6_BINGO`; dalla F6-B2bis lungo la rotta a ritroso, `F6_BINGO_REVERSE_ROUTE`): cambiano
i tratti, i contatti e il carburante, quindi le voci di sempre (nessuna voce nuova). Il motivo BINGO e lo stato ABORTED(BINGO) sono negli esiti di missione, NON
registrati nella fotografia (si verificano nei test di S26).

Dal G2 (soglia di bingo con la riserva di disimpegno e albero di decisione, `F6_BINGO_DISENGAGE_RESERVE`) vale lo
stesso: cambiano tratti, contatti e carburante, nessuna voce nuova. Il nuovo campo
`AssetMissionOutcome.crew_recovered` (equipaggio recuperato dell'aereo perso per esaurimento) e' nell'esito per
asset, che la fotografia non registra: non cambia la fotografia di nessuna esecuzione.

## Consumo in ingaggio dopo il G3

Dal G3 (`Session_Simulator.G3_ENGAGEMENT_FUEL`) un aereo in volo che partecipa a un ingaggio ha un `FuelEvent`
ISTANTANEO in piu' (voce `fuel`, `regime` 'engagement', `distance` e `distance_covered` nulli, all'istante della
prima partecipazione) e il suo movimento e' sempre alla crociera ('nominal' invece di 'max'). Nessuna voce nuova:
cambiano la voce `fuel`, i conteggi `counts.fuel_events`/`counts.fuel_exhausted` e il carburante finale
(`assets.*.fuel`).

## Episodi d'ingaggio dopo il G4a

Dal G4a (`Session_Simulator.G4_EPISODES`) una componente connessa le cui finestre sono separate nel tempo (oltre
`EPISODE_GAP`, 300 s) e' risolta come piu' EPISODI, ciascuno con il proprio ingaggio: nessuna voce nuova, ma
`engagements` ha una voce per episodio, `counts.engagements` le conta e `force_outcomes` ha un esito per forza e
per episodio (gia' una lista per blocco nell'ordine degli ingaggi); stream RNG e storia degli episodi dopo il primo
sono diversi. Le componenti di un solo episodio sono identiche. Variante nuova in coda in S5: 'episodes_off'
(G4a spento, la vecchia 'default').

## Ri-pianificazione dopo il G4b

Dal G4b (`Session_Simulator.G4_REPLAN`) un aereo di missione che dopo un episodio e' sotto la soglia di bingo, a secco,
o la cui forza si e' disingaggiata e' ri-pianificato da fine episodio: cambiano tratti, contatti, episodi successivi e
carburante, quindi le voci di sempre (nessuna voce nuova). I nuovi motivi `AssetEndReason.DISENGAGED` /
`AbortReason.DISENGAGED` sono negli esiti di missione, NON registrati nella fotografia (si verificano nei test di S5
e S26). Varianti nuove in coda: S5 'with_base', 'with_base_resistant', 'replan_off'; S26 'post_engagement_bingo',
'replan_off'. Dall'uscita di scena (`Session_Simulator.G4_OFF_SCENE_EXIT`, decisione dell'utente del 2026-10-17) un
aereo comparso in volo senza basi del suo lato che nella ri-pianificazione deve rientrare ripercorre la rotta a
ritroso fino al punto di comparsa ed esce di scena: cambiano tratti, contatti, episodi successivi, carburante e
posture (`off_scene`), nessuna voce nuova. Variante nuova in coda: S5 'exit_off' (uscita spenta).

## Doppio ingaggio dopo il G5

Il G5 (chiusura del piano G1-G5) non cambia il motore: aggiunge in coda l'unita' S27-DOUBLE (stesso aereo in due
episodi d'ingaggio separati, due consumi d'ingaggio, bingo dopo il secondo) con le varianti 'double', 'transfer',
'replan_off', 'episodes_off', 'engagement_fuel_off'. Nessuna voce nuova; le esecuzioni esistenti non cambiano.

## Regole d'ingaggio di missione dopo la F7a

La F7a (`Session_Simulator.F7_WEAPON_POLICY`, `F7_TARGET_RULES`, decisioni dell'utente del 2026-10-18) non cambia
le esecuzioni esistenti (nessuna missione esistente dichiara ROE o armi designate, la politica d'armi per tipo di
missione non scarta nulla negli scenari) ed e' migrata S19AD: i filtri di test `maverick_only`/`ifv_only` sono
sostituiti da arma designata e bersaglio ristretto + `only_designated` (stessi nomi di variante, stesse 24
esecuzioni identiche). Aggiunge in coda tre unita' S28: S28-ROE ('free', 'priority', 'only', 'hold', 'rules_off'),
S28-CLASS ('cap_low', 'cap_low_off', 'sead', 'sead_off', 'self_defence', 'self_defence_off'), S28-ZONE ('zone_only',
'zone_free'), 4 seed ciascuna: 52 esecuzioni nuove. Nessuna voce nuova nel riassunto.

## Fuoco su posizione dopo la F7b

La F7b (`Session_Simulator.F7_AREA_FIRE`, `Logic/Area_Fire`, decisione 15 dell'utente del 2026-10-20) non cambia le
esecuzioni esistenti (nessuna missione esistente dichiara l'azione `Fire_At_Point`, nessuno stream d'ingaggio o di
tempra cambia). Aggiunge in coda l'unita' S29-AREA ('stale', 'on_target', 'switch_off'), 4 seed ciascuna: 12 esecuzioni
nuove. L'evento di fuoco su posizione compare in `SessionOutcome.engagement_outcomes` come un ingaggio con zero forze
(`engagements` ha una voce vuota, `counts.engagements` la conta); nessuna voce nuova nel riassunto.

## Sensore visivo dopo la D-4c

La D-4c (`Mobile.D4C_VISUAL_SENSOR`, campo `visual` di ZSU-57-2 e M163-VADS, `Proposta_Dati_Sensori_EWR_Visivo.md`) non
cambia le esecuzioni esistenti (nessuno scenario usa ZSU-57-2 o M163-VADS); aggiunge in coda l'unita' S31-VISUAL (5
varianti, 4 seed): 20 esecuzioni nuove; nessuna voce nuova nel riassunto.

## Permanenza nel volume dopo la D-5

La D-5 opzione 2 (`Engagement_Resolver.D5_DWELL_TIME`, ora ACCESO di default; `dwell_time_s` dei radar EWR,
`Proposta_Dwell_Time_Rilevamento.md`) non cambia le esecuzioni esistenti (nessuno scenario precedente usa un sensore con `dwell_time_s`;
acceso di default dopo la DW-9, v. sonda S-5). Aggiunge in coda l'unita' S32-DWELL (5 varianti, 4 seed):
20 esecuzioni nuove; nessuna voce nuova nel riassunto (i `Detection` non sono registrati, salvo le unita' S36: v. sotto). I valori
della DW-9 rivista (SAM, AAA, TVD, vista, navi, AWACS; 10 EWR riallineati, DW9-10) non cambiano nessuna esecuzione
(sonde S-4 e S-5: 1103 identiche con l'interruttore acceso; con i dwell reali nessuna Pd fotografata cambia); S32 `ewr_on` legge il dwell visivo della ZSU-57-2 con permanenze di oltre 60 s
(`g = 1`) e il P-18, invariato.

## Bersagli intercettabili dopo la BI

La BI (`ShotSpec.intercept_domains` dichiarati dalla fire control dei registri,
`Proposta_Bersagli_Intercettabili_Difesa_Aerea.md`) aggiunge in coda l'unita' S35-ADTGT (allora 8 varianti, 4 seed):
32 esecuzioni nuove; nessuna voce nuova nel riassunto. A interruttore (`BI_AD_TARGET_RULE`) spento non cambiava le
esecuzioni esistenti; l'accensione del 2026-12-01 (`Proposta_BI_Accensione.md`, sonda in
`Rapporti/BI_Esecuzioni_Cambiate.md`) cambia 7 esecuzioni, tutte S19AD: le 6 `tor_rear` (il Tor non ferma piu' i
Maverick e spara agli A-10C) e `S19-4/tor_forward_ifv_only` (i 2 Maverick che il Tor fermava arrivano al danno).
L'eliminazione dell'interruttore (`Proposta_BI_Pulizia_Interruttore.md`) toglie le 4 varianti `_off` di S35-ADTGT
(16 esecuzioni mancanti rispetto alla fotografia di 1219); le altre restano identiche.

## Quota nel volume d'ingaggio (VA)

La quota nel volume d'ingaggio (`Proposta_Allineamento_Volumi_DES_Pianificatore.md`) aggiunge in coda l'unita'
S34-BAND (allora 8 varianti, 4 seed; ogni variante fissava da se' l'interruttore `VA_ENGAGEMENT_ALTITUDE_BAND`):
32 esecuzioni nuove; nessuna voce nuova nel riassunto. A interruttore spento non cambiava le esecuzioni
esistenti; l'accensione del 2026-12-03 (`Proposta_VA_Accensione.md`, sonda in `Rapporti/VA_Esecuzioni_Cambiate.md`)
non ne cambia nessuna: nelle altre unita' con la fire control dei registri gli aerei restano alla quota di
partenza, e nessuna scelta d'arma, nessun istante di tiro e nessun rinvio cambia. L'eliminazione
dell'interruttore (`Proposta_VA_Pulizia.md`) toglie le 4 varianti `_off` di S34-BAND (16 esecuzioni mancanti
rispetto alla fotografia di 1239); le altre restano identiche.
La copertura della quota (`Proposta_Scenari_S34_Copertura_Quota.md`) non cambia le esecuzioni esistenti; aggiunge le
unita' S34-FLOOR (limite inferiore del 9M33), S34-NAVAL (fasce di RIM-7M e Mk-15 della CV-59) e S34-CEIL (tetto
`max_target_z` degli AAM), 3 varianti e 4 seed ciascuna, con la regola sempre attiva: 36 esecuzioni nuove; nessuna
voce nuova nel riassunto. Stanno prima del blocco S36, che resta in coda.

## Rilevamento per passaggio dopo la FP

Il rilevamento per passaggio nella portata propria (ACCESO dal
2026-11-12) e' una regola senza interruttore dal blocco di pulizia (`Proposta_FP_Pulizia_Interruttore.md`); la
fotografia di 1113 del 2026-11-12 la include gia'.
Aggiunge in coda l'unita' S33-PASSES (2 varianti: rientro e CAS, FP e D-5 accese, dwell della ZSU 2 s, stima;
5 seed): 10 esecuzioni nuove; le 10 `off`/`cas_off` sono tolte e risultano `MISSING` finche' l'utente non installa la
fotografia nuova; nessuna voce nuova nel riassunto (i `Detection` non sono registrati).

## Permanenza breve con i dwell reali (S36)

La serie S36 (`Proposta_Scenari_S34_Permanenza_Breve.md`) non cambia le esecuzioni esistenti; aggiunge in coda 5 unita'
(S36-GRAZE 4 varianti, S36-CUT 2, S36-PASSES 4, S36-FAMILIES 7, S36-BAND 12; 4 seed): 116 esecuzioni nuove. Solo per le
unita' di `DETECTION_UNITS` il riassunto ha la voce `detections` (righe `DETECTION_FIELDS` delle `Detection` del
risolutore, catturate con una spia attorno a `Engagement_Resolver.resolve_engagement`); `--ignore detections` la esclude.

## Uso (dalla root del repo, con l'interprete della macchina)

    python3 -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline --capture out.json
    python3 -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline \\
        --compare Code/Dynamic_War_Manager/Source/Test/baseline/scenario_baseline.json
    # solo alcuni scenari (regex sul nome dell'unita' o sulla chiave):
    python3 -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline --compare <json> --only 'S19'
    # confronto fra due file gia' catturati, senza eseguire nulla:
    python3 -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline --compare <a.json> --against <b.json>
    # riepilogo leggibile per esecuzione (esiti, perdite, colpi, carburante per forza; F4a):
    python3 -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline --compare <a.json> --against <b.json> --summary
    # confronto senza una voce di primo livello (F5-B: la sola postura nell'esito; F5-C: le ETA effettive):
    python3 -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline --compare <a.json> --against <b.json> --ignore postures
    python3 -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline --compare <a.json> --against <b.json> --ignore actual_etas
    # F6-A: senza la FORMA degli eventi di carburante (uno per tratto), il carburante finale resta:
    python3 -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline --compare <a.json> --against <b.json> --ignore fuel_events

Exit code: 0 se identiche, 1 se ci sono differenze (o errori di unita'), 2 per uso errato.
"""

import argparse
import importlib
import json
import math
import re
import sys
import time
import unittest
from collections import OrderedDict
from typing import Callable, Dict, List, Optional, Sequence, Tuple
from unittest.mock import patch

_TEST = 'Code.Dynamic_War_Manager.Source.Test.'
_SS_MODULE = 'Code.Dynamic_War_Manager.Source.Logic.Session_Simulator'
_ER_MODULE = 'Code.Dynamic_War_Manager.Source.Logic.Engagement_Resolver'

FORMAT_VERSION = 1
ROUND_DIGITS = 6

# Righe di differenza stampate al massimo per esecuzione in --compare.
MAX_DIFF_LINES_PER_RUN = 20


# ── TABELLA DELLE UNITA' ──────────────────────────────────────────────────────

def _by_occurrence(*names: str) -> Callable:
    """Nome di variante = `names[occorrenza]` (occorrenza del session_id nell'unita')."""
    def label(cls, session_id: str, occurrence: int) -> Optional[str]:
        return names[occurrence] if occurrence < len(names) else f'#{occurrence}'

    return label


def _s2_label(cls, session_id: str, occurrence: int) -> Optional[str]:
    # Per seed: strike di base (S2-k), SEAD (S2-k-sead), strike dopo la SEAD (S2-k di nuovo).
    if session_id.endswith('-sead'):
        return None if occurrence == 0 else f'#{occurrence}'

    return ('baseline', 'after_sead')[occurrence] if occurrence < 2 else f'#{occurrence}'


def _s9_label(cls, session_id: str, occurrence: int) -> Optional[str]:
    return f'detection_factor={cls.FACTORS[occurrence]}' if occurrence < len(cls.FACTORS) else f'#{occurrence}'


def _s9r_label(cls, session_id: str, occurrence: int) -> Optional[str]:
    return cls.VARIANTS[occurrence] if occurrence < len(cls.VARIANTS) else f'#{occurrence}'


def _s17_label(cls, session_id: str, occurrence: int) -> Optional[str]:
    if occurrence < len(cls.SCALE):
        mil_category, k = cls.SCALE[occurrence]
        return f'{mil_category}_k={k}'

    return f'#{occurrence}'


def _single_or_index(cls, session_id: str, occurrence: int) -> Optional[str]:
    return None if occurrence == 0 else f'#{occurrence}'


# (nome scenario, modulo, classe, metodi | None, funzione di nome variante).
# metodi None = si esegue `setUpClass`/`tearDownClass`; altrimenti i metodi di test elencati.
UNITS: Sequence[Tuple[str, str, str, Optional[Tuple[str, ...]], Callable]] = (
    # ── S1-S9 ──
    ('S1', 'Test_Session_Scenarios', 'TestS1CombinedArmsWithCAS', None, _by_occurrence('with_cas', 'without_cas')),
    ('S2', 'Test_Session_Scenarios', 'TestS2PreliminarySEAD', None, _s2_label),
    ('S3', 'Test_Session_Scenarios', 'TestS3StealthVersusMass', None, _by_occurrence('control', 'stealth')),
    ('S4', 'Test_Session_Scenarios', 'TestS4SAMAsThirdComponent', None, _by_occurrence('no_sam', 'with_sam')),
    # G4a (2026-10-17): episodi d'ingaggio; nuova variante in coda 'episodes_off' (G4a spento, dottrina di default:
    # la vecchia 'default').
    # G4b (2026-10-17): ri-pianificazione dopo l'episodio; nuove varianti in coda con una base aerea Blue (senza
    # basi la formazione disingaggiata non ha dove rientrare): 'with_base' (default), 'with_base_resistant' e
    # 'replan_off' (base, default, G4b spento).
    # G4b, uscita di scena (2026-10-17): nuova variante in coda 'exit_off' (senza base, default,
    # `G4_OFF_SCENE_EXIT` spento: la 'default' del G4b prima dell'uscita di scena).
    ('S5', 'Test_Session_Scenarios', 'TestS5DeepInterdictionThreeLayers', None,
     _by_occurrence('press_on', 'default', 'resistant', 'episodes_off', 'with_base', 'with_base_resistant',
                    'replan_off', 'exit_off')),
    ('S6', 'Test_Session_Scenarios', 'TestS6CarrierGroupVersusCoastalDefence', None, _single_or_index),
    ('S7', 'Test_Session_Scenarios', 'TestS7LogisticInterdiction', None, _single_or_index),
    ('S8', 'Test_Session_Scenarios', 'TestS8MultiFrontScale', None, _single_or_index),
    ('S9', 'Test_Session_Scenarios', 'TestS9PartialFogOfWar', None, _s9_label),
    ('S9R', 'Test_Session_Scenarios', 'TestS9RegionReconSnapshot', None, _s9r_label),
    # ── S10-S18 ──
    ('S10', 'Test_Session_Scenarios_S10_S18', 'TestS10DisengagementThreshold', None,
     _by_occurrence('erosion', 'shock', 'control', 'press_on', 'default')),
    ('S11', 'Test_Session_Scenarios_S10_S18', 'TestS11SessionBoundary', None, _single_or_index),
    ('S12', 'Test_Session_Scenarios_S10_S18', 'TestS12C2Decapitation', None, _by_occurrence('c2_strike', 'prolonged')),
    ('S13', 'Test_Session_Scenarios_S10_S18', 'TestS13ForwardFARPInterdiction', None, _single_or_index),
    ('S14', 'Test_Session_Scenarios_S10_S18', 'TestS14StrategicBombingOfProduction', None, _single_or_index),
    ('S15', 'Test_Session_Scenarios_S10_S18', 'TestS15UrbanProximityROEContract', None, _by_occurrence('roe', 'control')),
    ('S16', 'Test_Session_Scenarios_S10_S18', 'TestS16NavalInstallation', None, _single_or_index),
    ('S17', 'Test_Session_Scenarios_S10_S18', 'TestS17HierarchicalScaleSweep', None, _s17_label),
    ('S18', 'Test_Session_Scenarios_S10_S18', 'TestS18TransportNetworkInterdiction', None, _by_occurrence('network', 'far')),
    # ── S19 ──
    ('S19', 'Test_Session_Scenarios_S19', 'TestS19RegistryFireControl', None, _by_occurrence('run', 'replay')),
    ('S19AD', 'Test_Session_Scenarios_S19_Air_Defence', 'TestS19AirDefenceAllocation', None,
     _by_occurrence('strela_overflight_ifv_only', 'strela_standoff', 'tor_rear', 'tor_forward_ifv_only')),
    # ── S20 (F4b: due missioni dello stesso blocco) ──
    ('S20', 'Test_Session_Scenarios_S20', 'TestS20TwoMissionsOfOneBlock', None, _by_occurrence('split', 'single')),
    # ── Validazione (composizione di S1: determinismo e mini-campagna di agnosticismo) ──
    ('VAL-det', 'Test_Session_Validation', 'TestDeterminism', None, _by_occurrence('first', 'second')),
    ('VAL-agn', 'Test_Session_Validation', 'TestAgnosticEndToEnd', None, _by_occurrence('single', 'campaign')),
    # ── Orchestratore (Test_Session_Simulator): scenari minimi con asset Mobile e Pd imposte ──
    ('ORC-base', 'Test_Session_Simulator', 'TestEndToEnd', ('test_declared_interval',), _single_or_index),
    ('ORC-seed', 'Test_Session_Simulator', 'TestSeedDiscipline',
     ('test_different_session_id_changes_the_draws',), _single_or_index),
    ('ORC-nocontact', 'Test_Session_Simulator', 'TestNoContact',
     ('test_far_apart_forces_produce_no_engagement',), _single_or_index),
    ('ORC-twofronts', 'Test_Session_Simulator', 'TestTwoFronts',
     ('test_connected_forces_are_one_engagement', 'test_health_is_chained_within_the_joint_engagement',
      'test_joint_engagement_is_deterministic', 'test_stable_ids_from_the_constructor'),
     _by_occurrence('first', 'second', 'reversed_red')),
    ('ORC-interval', 'Test_Session_Simulator', 'TestSessionInterval',
     ('test_open_session_requires_horizon', 'test_salvos_in_flight_extend_the_outcome'), _single_or_index),
    # F6-A: il metodo di prima (`test_exhaustion_is_reported_not_simulated`) e' diventato quello con il
    # vincolo del carburante SPENTO (stessa sessione, stesso aereo); il caso con il vincolo e' nei nuovi
    # test della classe.
    ('ORC-fuel', 'Test_Session_Simulator', 'TestFuelExhaustion',
     ('test_without_the_constraint_exhaustion_is_only_reported',), _single_or_index),
    # ── S21 (F4c: postura continua, aerei parcheggiati colpibili) — in coda, nomi stabili ──
    ('S21', 'Test_Session_Scenarios_S21', 'TestS21ParkedAircraftStrike', None, _by_occurrence('parked', 'control')),
    ('S21R', 'Test_Session_Scenarios_S21', 'TestS21RParkedAircraftRegistry', None, _single_or_index),
    # ── S22 (F5-B: presenza fuori dalla rotta, aerei a terra prima del decollo e dopo l'atterraggio) ──
    ('S22-E1', 'Test_Session_Scenarios_S22', 'TestS22E1FinishedMissionStaysEngageable', None,
     _by_occurrence('finished', 'static')),
    ('S22-E3', 'Test_Session_Scenarios_S22', 'TestS22E3LateDepartureIsPresent', None,
     _by_occurrence('late', 'not_departed')),
    ('S22-AIR', 'Test_Session_Scenarios_S22', 'TestS22AircraftOnTheGround', None,
     _by_occurrence('parked', 'airborne', 'landed', 'no_base', 'base_area')),
    # ── S23 (F5-C: attese WAIT, CAP in orbita, sosta a terra, TOT per missione, ETA effettive) ──
    # S23-TOT rifatto il 2026-10-12 (TOT per missione, decisione dell'utente): via 'operation'
    # (TOT d'Operazione rimosso), 'own_tot'/'waits_off' con TOT diversi sweep/strike, nuova 'derived'.
    ('S23-CAP', 'Test_Session_Scenarios_S23', 'TestS23CapOrbit', None,
     _by_occurrence('during', 'after', 'no_wait', 'waits_off')),
    ('S23-HOLD', 'Test_Session_Scenarios_S23', 'TestS23GroundHold', None,
     _by_occurrence('hold', 'no_hold', 'waits_off')),
    ('S23-TOT', 'Test_Session_Scenarios_S23', 'TestS23TotPerMission', None,
     _by_occurrence('own_tot', 'derived', 'waits_off')),
    # ── S24 (F6-A: carburante per tratto, vincolo del movimento, planata) — in coda, nomi stabili ──
    ('S24-E5', 'Test_Session_Scenarios_S24', 'TestS24DryTank', None,
     _by_occurrence('far', 'far_off', 'near', 'near_off')),
    ('S24-GLIDE', 'Test_Session_Scenarios_S24', 'TestS24DryAircraft', None,
     _by_occurrence('glide', 'no_base', 'enemy_base', 'off')),
    ('S24-ORBIT', 'Test_Session_Scenarios_S24', 'TestS24OrbitExhaustion', None,
     _by_occurrence('dry', 'full', 'per_leg_off')),
    # ── S25 (F6-B1: criteri di fine di attivita', stato di missione, postura `destroyed`) — in coda ──
    ('S25-WIN', 'Test_Session_Scenarios_S25', 'TestS25Winchester', None,
     _by_occurrence('winchester', 'undeclared', 'switch_off')),
    ('S25-DUR', 'Test_Session_Scenarios_S25', 'TestS25MaxDuration', None,
     _by_occurrence('duration', 'undeclared', 'switch_off')),
    ('S25-POST', 'Test_Session_Scenarios_S25', 'TestS25DestroyedPosture', None,
     _by_occurrence('on', 'posture_off')),
    ('S25-DMG', 'Test_Session_Scenarios_S25', 'TestS25DamageThreshold', None,
     _by_occurrence('damage', 'undeclared', 'switch_off')),
    ('S25-TGT', 'Test_Session_Scenarios_S25', 'TestS25TargetDestroyed', None,
     _by_occurrence('target', 'undeclared', 'switch_off')),
    # ── S26 (F6-B2: bingo in volo con rientro, bingo a priori) — in coda ──
    # F6-B2bis (2026-10-15): rientro lungo la rotta a ritroso; nuova variante 'reverse_off' (in coda) con
    # `F6_BINGO_REVERSE_ROUTE` spento, cioe' il rientro rettilineo della F6-B2.
    # G2 (2026-10-15): soglia con la riserva di disimpegno e albero di decisione; nuove varianti in coda
    # 'reserve_off' (G2 spento: la F6-B2bis), 'transfer_continue' e 'transfer_return' (missione 'Transport').
    # G3 (2026-10-16): consumo di carburante in ingaggio; nuova variante in coda 'engagement_fuel_off' (G3 spento:
    # la regola 'max' della F6-A).
    # G4b (2026-10-17): ri-pianificazione dopo l'episodio; nuove varianti in coda 'post_engagement_bingo' (secondo
    # sito e base alternativa sulla rotta: bingo dopo l'episodio) e 'replan_off' (stesso scenario, G4b spento).
    ('S26-BINGO', 'Test_Session_Scenarios_S26', 'TestS26Bingo', None,
     _by_occurrence('bingo', 'none', 'switch_off', 'no_base', 'bingo_off', 'reverse_off', 'reserve_off',
                    'transfer_continue', 'transfer_return', 'engagement_fuel_off', 'post_engagement_bingo',
                    'replan_off')),
    # ── S27 (G5: doppio ingaggio dello stesso aereo, due consumi d'ingaggio, bingo dopo il secondo) — in coda ──
    ('S27-DOUBLE', 'Test_Session_Scenarios_S27', 'TestS27DoubleEngagement', None,
     _by_occurrence('double', 'transfer', 'replan_off', 'episodes_off', 'engagement_fuel_off')),
    # ── S28 (F7a: regole d'ingaggio di missione) — in coda, nomi stabili ──
    ('S28-ROE', 'Test_Session_Scenarios_S28', 'TestS28RulesOfEngagement', None,
     _by_occurrence('free', 'priority', 'only', 'hold', 'rules_off')),
    ('S28-CLASS', 'Test_Session_Scenarios_S28', 'TestS28WeaponPolicyByMissionType', None,
     _by_occurrence('cap_low', 'cap_low_off', 'sead', 'sead_off', 'self_defence', 'self_defence_off')),
    ('S28-ZONE', 'Test_Session_Scenarios_S28', 'TestS28ZoneDesignation', None,
     _by_occurrence('zone_only', 'zone_free')),
    # ── S29 (F7b: fuoco su posizione) — in coda, nomi stabili ──
    ('S29-AREA', 'Test_Session_Scenarios_S29', 'TestS29AreaFire', None,
     _by_occurrence('stale', 'on_target', 'switch_off')),
    # ── S30 (F8c: ciclo di campagna — prontezza, posizione persistente, riparazione) — in coda ──
    ('S30-CAMPAIGN', 'Test_Session_Scenarios_S30', 'TestS30CampaignSequence', None,
     _single_or_index),
    # ── S30-ABSENT (difetto 26: una forza assente conserva i record di prontezza) — in coda ──
    ('S30-ABSENT', 'Test_Session_Scenarios_S30', 'TestS30AbsentForce', None,
     _single_or_index),
    # ── S31 (D-4c: sensore visivo di ripiego di ZSU-57-2 e M163-VADS) — in coda, nomi stabili ──
    ('S31-VISUAL', 'Test_Session_Scenarios_S31', 'TestS31VisualSensor', None,
     _by_occurrence('zsu', 'zsu_off', 'vads_low', 'vads_low_off', 'vads_high')),
    # ── S32 (D-5: Pd dipendente dalla permanenza nel volume, dwell_time_s) — in coda, nomi stabili ──
    ('S32-DWELL', 'Test_Session_Scenarios_S32', 'TestS32DwellTime', None,
     _by_occurrence('off', 'long', 'short', 'ewr_off', 'ewr_on')),
    # ── S35 (BI: bersagli intercettabili dalle difese aeree; dalla pulizia dell'interruttore solo le varianti `_on`)
    # — in coda, nomi stabili ──
    ('S35-ADTGT', 'Test_Session_Scenarios_S35', 'TestS35AirDefenceTargets', None,
     _by_occurrence('land_tactical_on', 'land_cruise_on', 'naval_on', 'naval_maverick_on')),
    # ── S34 (VA: quota nel volume d'ingaggio; dalla pulizia dell'interruttore solo le varianti `_on`) — in coda,
    # nomi stabili ──
    ('S34-BAND', 'Test_Session_Scenarios_S34', 'TestS34AltitudeBand', None,
     _by_occurrence('level_on', 'climb_on', 'descend_on', 'late_descend_on')),
    # ── S34 (VA: copertura della quota, Proposta_Scenari_S34_Copertura_Quota.md; regola sempre attiva) — nomi stabili.
    # Prima del blocco S36, che deve restare in coda (TestS36BaselineDetections) ──
    ('S34-FLOOR', 'Test_Session_Scenarios_S34', 'TestS34AltitudeFloor', None,
     _by_occurrence('low', 'sink', 'popup')),
    ('S34-NAVAL', 'Test_Session_Scenarios_S34', 'TestS34NavalBand', None,
     _by_occurrence('skim', 'high', 'dive')),
    ('S34-CEIL', 'Test_Session_Scenarios_S34', 'TestS34AircraftCeiling', None,
     _by_occurrence('above', 'descend', 'phoenix')),
    # ── S33 (FP: un'occasione di rilevamento per passaggio nel volume proprio; dal blocco di pulizia FP solo le
    # varianti accese) — in coda, nomi stabili ──
    ('S33-PASSES', 'Test_Session_Scenarios_S33', 'TestS33DetectionPerPass', None,
     _by_occurrence('on', 'cas_on')),
    # ── S36 (permanenza breve con i dwell reali, Proposta_Scenari_S34_Permanenza_Breve.md) — in coda, nomi stabili ──
    ('S36-GRAZE', 'Test_Session_Scenarios_S36', 'TestS36Graze', None,
     _by_occurrence('off', 'on', 'band_min', 'band_max')),
    ('S36-CUT', 'Test_Session_Scenarios_S36', 'TestS36WindowCut', None,
     _by_occurrence('off', 'on')),
    ('S36-PASSES', 'Test_Session_Scenarios_S36', 'TestS36PassJoin', None,
     _by_occurrence('join_off', 'join_on', 'split_off', 'split_on')),
    ('S36-FAMILIES', 'Test_Session_Scenarios_S36', 'TestS36Families', None,
     _by_occurrence('strela10', 'tor', 'buk', 's300', 'p37', 'ffg46', 'e3a')),
    ('S36-BAND', 'Test_Session_Scenarios_S36', 'TestS36Band', None,
     _by_occurrence('strela10_min', 'strela10_max', 'tor_min', 'tor_max', 'buk_min', 'buk_max',
                    's300_min', 's300_max', 'p37_min', 'p37_max', 'ffg46_min', 'ffg46_max')),
)
# Unita' per cui il riassunto registra anche le `Detection` del risolutore (voce `detections`, S36: permanenza breve con i
# dwell reali). Le altre unita' non la registrano: le loro esecuzioni restano identiche byte per byte.
DETECTION_UNITS = frozenset({'S36-GRAZE', 'S36-CUT', 'S36-PASSES', 'S36-FAMILIES', 'S36-BAND'})
# Campi di una `Engagement_Resolver.Detection`, nell'ordine in cui la voce `detections` li registra.
DETECTION_FIELDS = ('observer_id', 'target_id', 'sensor_range', 'distance_cpa', 'probability', 'draw', 'detected',
                    'time', 'exposure_s', 'dwell_time_s', 'pass_index', 'pass_count', 'pass_start', 'pass_end')
# Esclusi di proposito da Test_Session_Simulator: TestInputs (solo chiamate che sollevano),
# TestNoContact.test_nothing_moves_nothing_meets/test_empty_sides (esito vuoto per
# costruzione), i metodi di TestTwoFronts/TestSeedDiscipline che ripetono 'S-fronts'/'S-alpha'
# con uno spy (stessa esecuzione gia' catturata) e test_engagement_uses_the_documented_stream
# (verifica il flusso RNG con un patch, non e' uno scenario).


# ── NORMALIZZAZIONE ───────────────────────────────────────────────────────────

def _num(value):
    """Float arrotondato in modo stabile; -0.0 -> 0.0; nan/inf come stringhe."""
    value = float(value)

    if math.isnan(value) or math.isinf(value):
        return repr(value)

    rounded = round(value, ROUND_DIGITS)
    return 0.0 if rounded == 0 else rounded


def norm(value):
    """Valore JSON deterministico: float arrotondati, dict con chiavi stringa, tuple -> liste."""
    if value is None or isinstance(value, (bool, str)):
        return value

    if isinstance(value, int):
        return value

    if isinstance(value, float):
        return _num(value)

    if isinstance(value, dict):
        return {str(key): norm(item) for key, item in value.items()}

    if isinstance(value, (list, tuple)):
        return [norm(item) for item in value]

    if isinstance(value, (set, frozenset)):
        return sorted(norm(item) for item in value)

    # Numeri sympy/numpy e simili.
    try:
        return _num(value)
    except (TypeError, ValueError):
        return repr(value)


def _safe(asset, name):
    try:
        value = getattr(asset, name)
        return value() if callable(value) else value
    except Exception:   # noqa: BLE001 — un attributo assente o non applicabile vale None
        return None


# ── RIASSUNTO DI UN'ESECUZIONE ────────────────────────────────────────────────

def _force_list(forces) -> List:
    return list(forces or [])


def _asset_state(asset) -> Dict:
    return {
        'health': _safe(asset, 'health'),
        'operative': _safe(asset, 'is_operative'),
        'destroyed': _safe(asset, 'is_destroyed'),
        'ammunition': _safe(asset, 'ammunition'),
        'stores': _safe(asset, 'stores'),
        'interceptor_stock': _safe(asset, 'interceptor_stock'),
        'fuel': _safe(asset, 'fuel'),
    }


def _call_parameters(kwargs: Dict, order=None) -> Dict:
    """Parametri di chiamata confrontabili (i callable/oggetti solo come presenza).

    `routes` e' ricostruito dalle missioni di `order` (v. docstring del modulo, F3).
    """
    described = {}
    missions = tuple(getattr(order, 'missions', ()) or ())

    if missions and 'routes' not in kwargs:
        from Code.Dynamic_War_Manager.Source.Logic import Mission_Adapter as MA
        described['routes'] = sorted(MA.mission_routes(missions, order.t_start))

    for key in sorted(kwargs):
        value = kwargs[key]

        if key == 'routes':
            described[key] = sorted(value) if value else []
        elif key == 'thresholds':
            described[key] = value
        elif isinstance(value, (int, float, str, bool)) or value is None:
            described[key] = value
        else:
            described[key] = 'callable' if callable(value) else type(value).__name__

    return described


def detection_rows(results) -> List[List]:
    """Le `Detection` di una sessione: una riga (campi `DETECTION_FIELDS`) per rilevamento, nell'ordine dei risultati
    d'ingaggio e, dentro un risultato, nell'ordine del risolutore."""
    return [[getattr(detection, name) for name in DETECTION_FIELDS]
            for result in results for detection in result.detections]


def summarize_run(order, forces_a, forces_b, kwargs: Dict, outcome, detections: Optional[List[List]] = None) -> Dict:
    """Riassunto deterministico di una chiamata a `run_session` (v. docstring del modulo).

    Con `detections` (righe di `detection_rows`, solo per le unita' di `DETECTION_UNITS`) il riassunto ha anche la voce
    `detections`; con None nessuna voce (forma di prima)."""
    forces = _force_list(forces_a) + _force_list(forces_b)

    engagements = []
    for engagement in outcome.engagement_outcomes:
        entries = []
        for fo in engagement:
            entry = {
                'force_id': fo.force_id, 'side': fo.side, 'outcome': fo.outcome, 'time': fo.time,
                'triggers': list(fo.triggers), 'committed': fo.committed, 'lost': fo.lost,
                'erosion': fo.erosion, 'max_shock': fo.max_shock, 'temper': fo.temper,
                'breakpoint': fo.breakpoint, 'morale': fo.morale, 'force_ratio': fo.force_ratio,
                'unanswered_fraction': fo.unanswered_fraction}
            # F4b: blocco della forza d'ingaggio (missione); registrato solo se c'e', cosi' gli
            # ingaggi fra blocchi senza missioni hanno la forma di prima.
            if fo.block_id is not None:
                entry['block_id'] = fo.block_id
            entries.append(entry)
        engagements.append(entries)

    # Esiti per BLOCCO (dalla F4b, gli esiti delle sue forze d'ingaggio nell'ordine degli ingaggi):
    # con una missione per blocco la voce ha la stessa forma di prima della F4b.
    force_outcomes: Dict[str, List[str]] = {}
    for engagement in outcome.engagement_outcomes:
        for fo in engagement:
            force_outcomes.setdefault(fo.block_id or fo.force_id, []).append(fo.outcome)

    interceptions_by_weapon: Dict[str, Dict[str, int]] = {}
    for event in outcome.interception_events:
        by_weapon = interceptions_by_weapon.setdefault(event.asset_id, {})
        key = str(event.weapon)
        by_weapon[key] = by_weapon.get(key, 0) + event.interceptions

    ammunition_by_weapon = {asset_id: {str(weapon): rounds for weapon, rounds in by_weapon.items()}
                            for asset_id, by_weapon in outcome.ammunition_consumed_by_weapon().items()}

    fuel = {}
    for event in outcome.fuel_events:
        fuel.setdefault(event.asset_id, []).append({
            'time': event.time, 'distance': event.distance, 'distance_covered': event.distance_covered,
            'amount': event.amount, 'fuel_before': event.fuel_before, 'fuel_after': event.fuel_after,
            'exhausted': event.exhausted, 'regime': event.regime})

        # F6-A: un evento per tratto; i tratti FERMI (attese, orbite) consumano nel tempo. La voce
        # `stationary` e `duration` solo per loro, cosi' gli eventi di movimento hanno la forma di prima.
        if getattr(event, 'stationary', False):
            fuel[event.asset_id][-1].update({'stationary': True, 'duration': event.duration})

    summary = {
        'session': {'session_id': outcome.session_id, 't_start': outcome.t_start, 't_end': outcome.t_end,
                    'order_t_start': order.t_start, 'order_t_end': order.t_end,
                    'salvo_window': getattr(order, 'salvo_window', None)},
        'call': {'forces_a': [f.id for f in _force_list(forces_a)],
                 'forces_b': [f.id for f in _force_list(forces_b)],
                 'parameters': _call_parameters(kwargs, order)},
        'force_outcomes': force_outcomes,
        'engagements': engagements,
        'assets': {asset_id: _asset_state(asset)
                   for force in forces for asset_id, asset in (force.assets or {}).items()},
        'ammunition_consumed': ammunition_by_weapon,
        'interceptions': interceptions_by_weapon,
        'fuel': fuel,
        'counts': {
            'engagements': len(outcome.engagement_outcomes),
            'salvos': len(outcome.ammunition_events),
            'rounds': sum(e.rounds for e in outcome.ammunition_events),
            'interception_events': len(outcome.interception_events),
            'interceptions': sum(e.interceptions for e in outcome.interception_events),
            'damage_events': len(outcome.damage_events),
            'destroyed_events': sum(1 for e in outcome.damage_events if e.destroyed),
            'fuel_events': len(outcome.fuel_events),
            'fuel_exhausted': sum(1 for e in outcome.fuel_events if e.exhausted),
        },
        # Liste complete, nell'ordine dell'esito (che fa parte del contratto).
        'damage_events': [[e.time, e.target_id, e.source_id, e.weapon, e.outcome, e.health_before,
                           e.health_after, e.destroyed] for e in outcome.damage_events],
        'ammunition_events': [[e.time, e.asset_id, e.weapon, e.rounds] for e in outcome.ammunition_events],
        'interception_events': [[e.time, e.asset_id, e.weapon, e.interceptions, e.force_id, list(e.salvo_ids)]
                                for e in outcome.interception_events],
    }

    # F5-B: postura di ogni asset a fine sessione (`SessionOutcome.postures`). Registrata solo se
    # l'esito la porta, cosi' le fotografie precedenti alla F5-B restano leggibili; per separare le
    # differenze di storia da quelle di sola postura v. `--ignore postures` in `compare`.
    postures = getattr(outcome, 'postures', None)

    if postures:
        summary['postures'] = dict(postures)

    # F5-C: ETA effettive di ogni missione (`MissionOutcome.actual_etas`, istanti d'arrivo ai punti
    # con le attese comprese; None = punto non raggiunto). Registrate solo se l'esito porta esiti di
    # missione, cosi' le fotografie precedenti restano leggibili; v. `--ignore actual_etas`.
    mission_outcomes = getattr(outcome, 'mission_outcomes', None)

    if mission_outcomes:
        summary['actual_etas'] = {mission_id: list(mo.actual_etas)
                                  for mission_id, mo in sorted(mission_outcomes.items())}

    # S36: i `Detection` del risolutore, solo per le unita' di `DETECTION_UNITS` (v. `--ignore detections`).
    if detections is not None:
        summary['detections'] = detections

    return norm(summary)


# ── REGISTRATORE ──────────────────────────────────────────────────────────────

class _Recorder:
    """Sostituto di `run_session`: chiama l'originale e registra il riassunto."""

    def __init__(self, original: Callable, with_detections: bool = False):
        self.original = original
        self.with_detections = with_detections
        self.calls: List[Tuple[str, Dict]] = []

    def __call__(self, order, forces_a, forces_b, fire_control, **kwargs):
        forces_a, forces_b = list(forces_a), list(forces_b)

        if not self.with_detections:
            outcome = self.original(order, forces_a, forces_b, fire_control, **kwargs)
            self.calls.append((order.session_id, summarize_run(order, forces_a, forces_b, kwargs, outcome)))
            return outcome

        # S36: una spia attorno al risolutore raccoglie i `EngagementResult` (e quindi le `Detection`). `inner` e' letto
        # al momento della chiamata: i test sostituiscono a loro volta `resolve_engagement` con una spia attorno a
        # `F.run`, e la catena chiama sempre l'originale.
        er = importlib.import_module(_ER_MODULE)
        inner, results = er.resolve_engagement, []

        def spy(*args, **spy_kwargs):
            result = inner(*args, **spy_kwargs)

            if result is not None:
                results.append(result)

            return result

        with patch.object(er, 'resolve_engagement', spy):
            outcome = self.original(order, forces_a, forces_b, fire_control, **kwargs)

        self.calls.append((order.session_id, summarize_run(order, forces_a, forces_b, kwargs, outcome,
                                                          detections=detection_rows(results))))
        return outcome


def _run_unit(module_name: str, class_name: str, methods: Optional[Tuple[str, ...]]) -> List[str]:
    """Esegue un'unita'; restituisce le segnalazioni (test falliti) per stderr."""
    module = importlib.import_module(_TEST + module_name)
    cls = getattr(module, class_name)
    notes = []

    if methods is None:
        try:
            cls.setUpClass()
        except Exception:
            # Un setUpClass interrotto dopo super().setUpClass() lascerebbe attivi i patch
            # dei logger di LoggerSilencer: si prova comunque a chiuderli.
            try:
                cls.tearDownClass()
            except Exception:   # noqa: BLE001
                pass
            raise

        cls.tearDownClass()
        return notes

    for method in methods:
        result = unittest.TestResult()
        cls(method).run(result)

        for test, trace in result.failures + result.errors:
            notes.append(f'{class_name}.{method}: {trace.strip().splitlines()[-1]}')

    return notes


def capture(only: Optional[str] = None, verbose: bool = True) -> Dict:
    """Esegue le unita' (filtrate da `only`) e restituisce la fotografia."""
    from Code.Dynamic_War_Manager.Source.Test import Scenario_Fixtures as F

    SS = importlib.import_module(_SS_MODULE)
    pattern = re.compile(only) if only else None
    runs: Dict[str, Dict] = {}
    errors: Dict[str, str] = {}
    logger_patches = F.start_logger_patches()

    if verbose:
        # Quale codice gira davvero (v. memoria project_worktree_pythonpath_test_gotcha).
        print(f'engine: {SS.__file__}', file=sys.stderr)

    try:
        for label, module_name, class_name, methods, variant in UNITS:
            # Senza eseguire l'unita' le sue chiavi non si conoscono: in cattura il filtro e'
            # sul nome dell'unita' (con e senza la '/' che nelle chiavi lo segue).
            if pattern is not None and not (pattern.search(label) or pattern.search(label + '/')):
                continue

            module = importlib.import_module(_TEST + module_name)
            cls = getattr(module, class_name)
            recorder = _Recorder(SS.run_session, with_detections=label in DETECTION_UNITS)
            started = time.perf_counter()

            try:
                with patch.object(SS, 'run_session', recorder):
                    notes = _run_unit(module_name, class_name, methods)
            except Exception as error:   # noqa: BLE001 — un'unita' rotta non ferma le altre
                errors[label] = f'{type(error).__name__}: {error}'
                notes = []

            occurrences: Dict[str, int] = {}

            for session_id, summary in recorder.calls:
                occurrence = occurrences.get(session_id, 0)
                occurrences[session_id] = occurrence + 1
                name = variant(cls, session_id, occurrence)
                key = f'{label}/{session_id}' + (f'/{name}' if name else '')

                if key in runs:
                    raise RuntimeError(f'duplicate scenario key {key!r}: fix the variant names in UNITS')

                runs[key] = summary

            if verbose:
                print(f'[{label}] {len(recorder.calls)} runs in {time.perf_counter() - started:.1f} s',
                      file=sys.stderr)
                for note in notes:
                    print(f'  WARNING test failed: {note}', file=sys.stderr)
    finally:
        F.stop_logger_patches(logger_patches)

    return {'meta': {'format': FORMAT_VERSION, 'round_digits': ROUND_DIGITS, 'filter': only},
            'errors': errors, 'runs': runs}


def dump(snapshot: Dict, path: str) -> None:
    with open(path, 'w', encoding='utf-8') as handle:
        json.dump(snapshot, handle, sort_keys=True, indent=1, ensure_ascii=False)
        handle.write('\n')


def load(path: str) -> Dict:
    with open(path, encoding='utf-8') as handle:
        return json.load(handle)


# ── CONFRONTO ─────────────────────────────────────────────────────────────────

def _flatten(value, prefix: str = '') -> 'OrderedDict[str, object]':
    flat: 'OrderedDict[str, object]' = OrderedDict()

    if isinstance(value, dict):
        if not value:
            flat[prefix] = {}
        for key in sorted(value):
            flat.update(_flatten(value[key], f'{prefix}.{key}' if prefix else str(key)))
    elif isinstance(value, list):
        if not value:
            flat[prefix] = []
        for index, item in enumerate(value):
            flat.update(_flatten(item, f'{prefix}[{index}]'))
    else:
        flat[prefix] = value

    return flat


def _without_empty_routes(run: Dict) -> Dict:
    """Copia del riassunto senza `call.parameters.routes` se vuoto (v. docstring del modulo, F3)."""
    parameters = run.get('call', {}).get('parameters', {})

    if parameters.get('routes', None) != []:
        return run

    parameters = {key: value for key, value in parameters.items() if key != 'routes'}
    return {**run, 'call': {**run['call'], 'parameters': parameters}}


# Pseudo-voce di `--ignore` (F6-A): la FORMA degli eventi di carburante (uno per tratto invece di uno
# per asset), cioe' la voce `fuel` e i conteggi `counts.fuel_events`/`counts.fuel_exhausted`. Il
# carburante finale di ogni asset resta in `assets.*.fuel`: un cambio di SOSTANZA (consumo delle soste,
# esaurimento) resta visibile anche ignorando la forma.
FUEL_EVENTS_KEY = 'fuel_events'
_FUEL_EVENT_COUNTS = ('fuel_events', 'fuel_exhausted')


def _without_keys(runs: Dict, ignore: Sequence[str]) -> Dict:
    """Copia delle esecuzioni senza le voci di primo livello `ignore` (es. 'postures', F5-B; con
    `fuel_events`, F6-A, la voce `fuel` e i conteggi degli eventi di carburante)."""
    if not ignore:
        return runs

    def strip(run: Dict) -> Dict:
        kept = {name: value for name, value in run.items() if name not in ignore}

        if FUEL_EVENTS_KEY in ignore:
            kept.pop('fuel', None)

            if isinstance(kept.get('counts'), dict):
                kept['counts'] = {name: value for name, value in kept['counts'].items()
                                  if name not in _FUEL_EVENT_COUNTS}

        return kept

    return {key: strip(run) for key, run in runs.items()}


def compare(baseline: Dict, current: Dict, only: Optional[str] = None, ignore: Sequence[str] = ()) -> List[str]:
    """Differenze fra due fotografie, per scenario e chiave. Lista vuota = identiche.

    `ignore`: voci di primo livello del riassunto escluse dal confronto su entrambi i lati (per
    attribuire le differenze a una causa, es. `postures` per separare la sola postura nell'esito
    dalla storia della sessione)."""
    pattern = re.compile(only) if only else None
    lines: List[str] = []

    def selected(key: str) -> bool:
        return pattern is None or bool(pattern.search(key))

    for label, error in sorted(current.get('errors', {}).items()):
        if selected(label):
            lines.append(f'ERROR {label}: {error}')

    base_runs = _without_keys({k: v for k, v in baseline.get('runs', {}).items() if selected(k)}, ignore)
    cur_runs = _without_keys({k: v for k, v in current.get('runs', {}).items() if selected(k)}, ignore)

    for key in sorted(set(base_runs) - set(cur_runs)):
        lines.append(f'MISSING {key}: in the baseline, not in the current capture')

    for key in sorted(set(cur_runs) - set(base_runs)):
        lines.append(f'NEW {key}: in the current capture, not in the baseline')

    for key in sorted(set(base_runs) & set(cur_runs)):
        old_run, new_run = _without_empty_routes(base_runs[key]), _without_empty_routes(cur_runs[key])

        if old_run == new_run:
            continue

        old, new = _flatten(old_run), _flatten(new_run)
        diffs = [path for path in sorted(set(old) | set(new)) if old.get(path, '<absent>') != new.get(path, '<absent>')]
        lines.append(f'DIFF {key}: {len(diffs)} values differ')

        for path in diffs[:MAX_DIFF_LINES_PER_RUN]:
            lines.append(f'    {path}: {old.get(path, "<absent>")!r} -> {new.get(path, "<absent>")!r}')

        if len(diffs) > MAX_DIFF_LINES_PER_RUN:
            lines.append(f'    ... {len(diffs) - MAX_DIFF_LINES_PER_RUN} more')

    return lines


# ── RIEPILOGO LEGGIBILE DELLE DIFFERENZE (--summary, F4a) ─────────────────────

def _force_of(asset_id: str) -> str:
    """Forza di un asset dall'id di scenario `<forza>/<asset>` (convenzione di Scenario_Fixtures)."""
    return asset_id.split('/', 1)[0]


def run_digest(run: Dict) -> 'OrderedDict[str, object]':
    """Grandezze leggibili di un'esecuzione, per forza: esiti, perdite, colpi, intercettazioni,
    carburante e fine del movimento; istanti del primo colpo e del primo danno. Solo letture del
    riassunto gia' salvato: il formato della fotografia non cambia."""
    digest: 'OrderedDict[str, object]' = OrderedDict()
    forces = sorted(set(run.get('call', {}).get('forces_a', [])) | set(run.get('call', {}).get('forces_b', [])))

    for force_id in forces:
        digest[f'{force_id}.outcome'] = '/'.join(run.get('force_outcomes', {}).get(force_id, [])) or '-'

    # F4b: per un blocco con PIU' forze d'ingaggio (missioni), anche l'esito di ciascuna.
    by_block: Dict[str, List[Dict]] = {}
    for engagement in run.get('engagements', []):
        for entry in engagement:
            by_block.setdefault(entry.get('block_id') or entry['force_id'], []).append(entry)

    for block_id in sorted(by_block):
        if len(by_block[block_id]) > 1:
            for entry in by_block[block_id]:
                when = '' if entry.get('time') is None else f"@{round(entry['time'], 1)}"
                digest[f"{entry['force_id']}.mission_outcome"] = f"{entry['outcome']}{when} lost={entry['lost']}"

    for force_id in forces:
        assets = {a: state for a, state in run.get('assets', {}).items() if _force_of(a) == force_id}
        digest[f'{force_id}.destroyed'] = sum(1 for state in assets.values() if state.get('destroyed'))
        digest[f'{force_id}.rounds'] = sum(rounds for a, by_weapon in run.get('ammunition_consumed', {}).items()
                                           if _force_of(a) == force_id for rounds in by_weapon.values())
        digest[f'{force_id}.interceptions'] = sum(n for a, by_weapon in run.get('interceptions', {}).items()
                                                  if _force_of(a) == force_id for n in by_weapon.values())
        fuel = [event for a, events in run.get('fuel', {}).items() if _force_of(a) == force_id for event in events]
        digest[f'{force_id}.fuel_used'] = round(sum(event['amount'] or 0.0 for event in fuel), 4) if fuel else '-'
        digest[f'{force_id}.movement_end'] = round(max(event['time'] for event in fuel), 1) if fuel else '-'

    ammunition = run.get('ammunition_events', [])
    damage = run.get('damage_events', [])
    digest['first_shot'] = ammunition[0][0] if ammunition else '-'
    digest['first_damage'] = damage[0][0] if damage else '-'
    digest['damage_events'] = len(damage)
    return digest


def summarize_differences(baseline: Dict, current: Dict, only: Optional[str] = None,
                          ignore: Sequence[str] = ()) -> List[str]:
    """Per ogni esecuzione che differisce: le sole grandezze di `run_digest` cambiate, `vecchio ->
    nuovo`; poi l'elenco delle esecuzioni invariate. (Le differenze fini restano in `compare`.)"""
    pattern = re.compile(only) if only else None
    base_runs = _without_keys(baseline.get('runs', {}), ignore)
    cur_runs = _without_keys(current.get('runs', {}), ignore)
    lines, unchanged = [], []

    for key in sorted(set(base_runs) & set(cur_runs)):
        if pattern is not None and not pattern.search(key):
            continue

        old_run, new_run = _without_empty_routes(base_runs[key]), _without_empty_routes(cur_runs[key])

        if old_run == new_run:
            unchanged.append(key)
            continue

        old, new = run_digest(old_run), run_digest(new_run)
        changed = [f'{name}: {old.get(name, "-")} -> {new.get(name, "-")}' for name in new
                   if old.get(name, '-') != new.get(name, '-')]
        lines.append(f'CHANGED {key}' + ('' if changed else ' (only fine-grained values, see --compare)'))
        lines.extend(f'    {line}' for line in changed)

    lines.append(f'UNCHANGED ({len(unchanged)}): ' + ', '.join(unchanged))
    return lines


# ── CLI ───────────────────────────────────────────────────────────────────────

def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description='Session scenario regression snapshot (Fase 0).')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--capture', metavar='OUT_JSON', help='run the scenarios and write the snapshot')
    mode.add_argument('--compare', metavar='BASELINE_JSON', help='run the scenarios and diff against a snapshot')
    parser.add_argument('--against', metavar='CURRENT_JSON',
                        help='with --compare: diff against this file instead of running the scenarios')
    parser.add_argument('--save', metavar='OUT_JSON', help='with --compare: also save the current capture')
    parser.add_argument('--only', metavar='REGEX',
                        help='only units whose name matches (capture), only matching keys (compare)')
    parser.add_argument('--quiet', action='store_true', help='no per-unit progress on stderr')
    parser.add_argument('--summary', action='store_true',
                        help='with --compare: readable per-run digest of what changed instead of the raw diff')
    parser.add_argument('--ignore', metavar='KEY', action='append', default=[],
                        help='with --compare: drop this top-level summary key on both sides (repeatable, '
                             'e.g. postures, actual_etas; fuel_events = the shape of the fuel events, F6-A)')
    args = parser.parse_args(argv)

    started = time.perf_counter()

    if args.capture:
        if args.against or args.save or args.summary or args.ignore:
            parser.error('--against/--save/--summary/--ignore only with --compare')   # esce con 2

        snapshot = capture(args.only, verbose=not args.quiet)
        dump(snapshot, args.capture)
        print(f'captured {len(snapshot["runs"])} runs, {len(snapshot["errors"])} unit errors, '
              f'{time.perf_counter() - started:.1f} s -> {args.capture}')
        return 1 if snapshot['errors'] else 0

    baseline = load(args.compare)

    if args.against:
        current = load(args.against)
    else:
        current = capture(args.only, verbose=not args.quiet)

        if args.save:
            dump(current, args.save)

    lines = compare(baseline, current, args.only, args.ignore)

    for line in (summarize_differences(baseline, current, args.only, args.ignore) if args.summary else lines):
        print(line)

    compared = len([k for k in current.get('runs', {})
                    if not args.only or re.search(args.only, k)])
    print(f'compared {compared} runs: {"IDENTICAL" if not lines else f"{len(lines)} difference lines"} '
          f'({time.perf_counter() - started:.1f} s)')
    return 0 if not lines else 1


if __name__ == '__main__':
    sys.exit(main())
