"""Scenari S34: quota nel volume d'ingaggio (VA, sfera ∩ fascia nel tempo).

Prosegue S32 (`Test_Session_Scenarios_S32.py`) con la stessa disciplina: si verifica un comportamento
QUALITATIVO o STRUTTURALE (relazioni fra varianti), mai un numero calibrato. Nel piano
(`Analysis/Document/Proposta_Allineamento_Volumi_DES_Pianificatore.md`, blocco 2): con l'interruttore
`Engagement_Resolver.VA_ENGAGEMENT_ALTITUDE_BAND` acceso il volume d'ingaggio dell'arma contraerea e' la
SFERA di portata 3D ∩ FASCIA di quota relativa al tiratore, valutata nel tempo, e la fire control sceglie
l'arma con le quote dell'istante della decisione (VA-2 (d)); un bersaglio fuori fascia all'istante ma che vi
entrera' piu' tardi non esaurisce il candidato: la decisione si rinvia (VA-2.1 (i)). Spento, il filtro di
quota resta STATICO sulla posizione di partenza degli asset. L'interruttore e' acceso di default dal 2026-12-03
(Proposta_VA_Accensione.md); ogni variante lo fissa da se' (`run_variant`), quindi il default non cambia S34.

## S34-BAND (`TestS34AltitudeBand`)

Geometria di S19/S32 (linea Red di 3 BMP-2 e un 9A33-Osa in (1000, -300), 4 A-10C `Maverick/Gun CAS` da
(-40 km, 0, z0) con passo (0, 500), bersaglio ristretto ai BMP-2 (ROE `only_designated`), `BOTH_HOLD`,
fire control dei registri). L'Osa ha il 9M33 (portata 10 km, fascia 25-5000 m relativa) e un radar di 30 km.
QUOTE E POSIZIONI SONO GEOMETRIA DI TEST, non dati tarati: servono a far attraversare all'A-10C la fascia
dell'Osa in tempi diversi, non a riprodurre una tattica reale.

| Variante          | Interruttore | Profilo dell'A-10C                            | Atteso (Osa)                              |
|-------------------|--------------|-----------------------------------------------|-------------------------------------------|
| `level_off/on`    | spento/acceso| quota costante 3000 m                         | salve in fascia, identiche                |
| `climb_off/on`    | spento/acceso| 3000 -> 6000 m (prima della sfera)            | off: salve sopra la fascia; on: nessuna   |
| `descend_off/on`  | spento/acceso| 6000 -> 3000 m (prima del rilevamento)        | off: nessuna; on: salve in fascia         |
| `late_descend_off/on` | spento/acceso | 6000 m fino a 12 km, poi 3000 m           | off: nessuna; on: salve dopo il rinvio    |

8 varianti, 4 seed ciascuna (nomi stabili nella fotografia, nell'ordine; stesso `session_id` per le 8
varianti di un seed).

## Copertura della quota (`Analysis/Document/Proposta_Scenari_S34_Copertura_Quota.md`)

Tre unita' in piu', con l'interruttore al DEFAULT del codice (nessuna variante lo fissa): limite inferiore della
fascia (S34-FLOOR), fasce delle armi navali (S34-NAVAL), tetto assoluto delle armi d'aereo (S34-CEIL). Con la regola
spenta cambierebbero `sink`, `popup`, `dive` e `descend`: le unita' sono anche la guardia del default nella
fotografia. Fire control dei registri, `BOTH_HOLD`, 1800 s, 4 seed per variante (nomi stabili, nell'ordine; stesso
`session_id` per le varianti di un seed). QUOTE, ROTTE E POSIZIONI SONO GEOMETRIA DI TEST [S], non dati tarati; i
limiti delle armi sono COPIE dei registri, controllate dai test di premessa.

Armi (copie dei registri): 9M33 dell'Osa (25-5000 m, 10 km); RIM-7M Sea Sparrow (15-6000 m, 19 km) e Mk-15
Phalanx (0-1500 m, 1,5 km) della CV-59, nessun'altra sua arma contro aerei; AIM-7M e AIM-9M dell'F-15C 'Eagle
Sweep' (tetto 18000 m), AIM-54A (24800 m), AIM-7M e AIM-9L (18000 m) dell'F-14A 'Phoenix Fleet Defense'.

| Unita'/variante | Tiratore        | Profilo del bersaglio                          | Atteso                                  |
|-----------------|-----------------|------------------------------------------------|-----------------------------------------|
| FLOOR `low`     | Osa             | A-10C a 15 m costanti                          | nessuna salva (sotto il minimo)         |
| FLOOR `sink`    | Osa             | 3000 -> 15 m prima della sfera                 | nessuna salva (sfera ∩ fascia vuota)    |
| FLOOR `popup`   | Osa             | 15 m, cabrata a 1500 m dentro la sfera         | salve solo sopra i 25 m (rinvio)        |
| NAVAL `skim`    | CV-59           | A-10C a 10 m costanti                          | solo Mk-15, entro 1,5 km                |
| NAVAL `high`    | CV-59           | A-10C a 7000 m costanti                        | nessuna salva (sopra le due fasce)      |
| NAVAL `dive`    | CV-59           | 7000 -> 3000 m dentro la sfera del RIM-7M      | solo RIM-7M, sotto i 6000 m (rinvio)    |
| CEIL `above`    | F-15C           | MiG-25PD a 19000 m costanti                    | nessuna salva                           |
| CEIL `descend`  | F-15C           | 19000 -> 17000 m dentro la sfera dell'AIM-9M   | salve sotto i 18000 m (rinvio)          |
| CEIL `phoenix`  | F-14A           | MiG-25PD a 19000 m costanti                    | solo AIM-54A                            |

Bersagli in `weapon_hold` in S34-NAVAL e S34-CEIL (si isola la difesa); in S34-FLOOR gli A-10C attaccano i BMP-2
come in S34-BAND.
"""

import sys
import unittest
from unittest.mock import patch

from Code.Dynamic_War_Manager.Source.Command.Mission_Types import MissionRules, Target, TargetKind, TargetProvenance
from Code.Dynamic_War_Manager.Source.Logic import Contact_Scheduler
from Code.Dynamic_War_Manager.Source.Logic import Engagement_Resolver as ER
from Code.Dynamic_War_Manager.Source.Logic.Fire_Control import make_registry_fire_control
from Code.Dynamic_War_Manager.Source.Test import Scenario_Fixtures as F
from Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S10_S18 import BOTH_HOLD
from Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S19_Air_Defence import (
    DURATION, IFV_IDS, MAVERICK, VISUAL)

# Modulo che contiene davvero il risolutore: e' li' che `_EngagementRun.__init__` legge
# VA_ENGAGEMENT_ALTITUDE_BAND una volta (i test lo sostituiscono nel modulo).
ER_MODULE = sys.modules[ER.__name__]

SEEDS_PER_SCENARIO = 4
SEEDS = [f'S34-BAND-{index}' for index in range(SEEDS_PER_SCENARIO)]
OSA = 'Red-Line/ad0'
OSA_POSITION = (1_000.0, -300.0, 0.0)          # l'Osa e' un veicolo fermo a terra (z = 0)

# Dati del 9M33-SAM dal registro (Asset/Ground_Weapon_Data.py, record '9M33-SAM'), usati come lettura di
# geometria nei controlli di fascia e distanza delle salve.
MISSILE = '9M33-SAM'
BAND_MIN_M = 25.0
BAND_MAX_M = 5_000.0
RANGE_3D_M = 10_000.0

# profilo -> (quota di partenza z0 [m], punti della rotta (x, y, z)). Geometria di TEST, non dati.
PROFILES = {
    'level':        (3_000.0, [(20_000.0, 0.0, 3_000.0)]),
    'climb':        (3_000.0, [(-20_000.0, 0.0, 6_000.0), (20_000.0, 0.0, 6_000.0)]),
    'descend':      (6_000.0, [(-20_000.0, 0.0, 3_000.0), (20_000.0, 0.0, 3_000.0)]),
    'late_descend': (6_000.0, [(-12_000.0, 0.0, 6_000.0), (-6_000.0, 0.0, 3_000.0), (20_000.0, 0.0, 3_000.0)]),
}
# variante -> (profilo, VA_ENGAGEMENT_ALTITUDE_BAND)
VARIANT_SPEC = {
    'level_off': ('level', False), 'level_on': ('level', True),
    'climb_off': ('climb', False), 'climb_on': ('climb', True),
    'descend_off': ('descend', False), 'descend_on': ('descend', True),
    'late_descend_off': ('late_descend', False), 'late_descend_on': ('late_descend', True),
}
VARIANTS = tuple(VARIANT_SPEC)


def build(z0: float):
    """Linea Red (3 BMP-2, un 9A33-Osa) e 4 A-10C alla quota di partenza `z0` (come S19, con l'Osa)."""
    red = F.build_force('Red-Line', 'Red', [
        F.Unit('vehicle', 'BMP-2', 3, origin=(0.0, 0.0), step=(0.0, 300.0), prefix='ifv', sensors=VISUAL),
        F.Unit('vehicle', '9A33-Osa', 1, origin=(1_000.0, -300.0), prefix='ad')])
    cas = F.build_force('Blue-CAS', 'Blue', [
        F.Unit('aircraft', 'A-10C Thunderbolt II', 4, origin=(-40_000.0, 0.0, z0),
               step=(0.0, 500.0), prefix='cas', loadout='Maverick/Gun CAS')], mil_category=F.AIR_UNIT)
    return red, cas


def run_variant(session_id: str, variant: str):
    """Una sessione della variante: `(outcome, [EngagementResult, ...], {asset_id: Route})`.

    L'interruttore e' sostituito attorno all'intera esecuzione; i risultati d'ingaggio (salve e
    rilevamenti) sono catturati con una spia che chiama l'originale (come S32); le rotte servono a
    ricavare la quota del bersaglio all'istante di lancio/rilevamento."""
    profile, switch = VARIANT_SPEC[variant]
    z0, points = PROFILES[profile]
    original = ER.resolve_engagement
    captured = []

    def spy(*args, **kwargs):
        result = original(*args, **kwargs)
        captured.append(result)
        return result

    with patch.object(ER_MODULE, 'VA_ENGAGEMENT_ALTITUDE_BAND', switch):
        red, cas = build(z0)
        target = Target(kind=TargetKind.GROUP, target_id='Red-Line', asset_ids=IFV_IDS,
                        provenance=TargetProvenance.OBSERVED, observed_at=0.0)
        missions = F.missions_for(cas, points, mission_type='CAS', target=target, weapons=(MAVERICK,),
                                  rules=MissionRules(roe='only_designated'))
        routes = F.mission_routes(missions)

        with patch.object(ER, 'resolve_engagement', side_effect=spy):
            outcome = F.run(session_id, [cas], [red], make_registry_fire_control(), duration=DURATION,
                            missions=missions, thresholds=BOTH_HOLD)

    return outcome, [result for result in captured if result is not None], routes


def _ammunition(outcome):
    return [(e.asset_id, e.weapon, e.rounds, e.time) for e in outcome.ammunition_events]


def _damage(outcome):
    return [(e.target_id, e.source_id, e.weapon, e.outcome, e.time, e.health_after) for e in outcome.damage_events]


def _detections(results, observer_id):
    return [d for result in results for d in result.detections if d.observer_id == observer_id]


def _salvos(results, shooter_id):
    return [salvo for result in results for salvo in result.salvos if salvo.shooter_id == shooter_id]


def _target_position(routes, target_id, t):
    """Posizione (x, y, z) del bersaglio all'istante `t` dai tratti della sua rotta (None senza rotta)."""
    route = routes.get(target_id)
    if route is None:
        return None
    return Contact_Scheduler.position_on_legs(Contact_Scheduler.route_legs(route), t)


def _relative_altitude(routes, target_id, t):
    """Quota del bersaglio RELATIVA all'Osa all'istante `t` (l'Osa e' ferma a z = 0)."""
    position = _target_position(routes, target_id, t)
    if position is None:
        return None
    return position[2] - OSA_POSITION[2]


def _distance_3d(routes, target_id, t):
    """Distanza 3D [m] fra il bersaglio all'istante `t` e l'Osa."""
    position = _target_position(routes, target_id, t)
    if position is None:
        return None
    return ((position[0] - OSA_POSITION[0]) ** 2
            + (position[1] - OSA_POSITION[1]) ** 2
            + (position[2] - OSA_POSITION[2]) ** 2) ** 0.5


class TestS34AltitudeBand(F.LoggerSilencer, unittest.TestCase):
    """S34-BAND: con l'interruttore acceso l'Osa ingaggia solo dentro la fascia di quota (25-5000 m)."""

    SEEDS = SEEDS
    VARIANTS = VARIANTS

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.runs = {variant: [] for variant in cls.VARIANTS}

        # Ciclo esterno sui seed, interno sulle varianti: stesso `session_id` per le 8 varianti di un seed
        # (la fotografia numera le esecuzioni per occorrenza del session_id nell'unita').
        for session_id in cls.SEEDS:
            for variant in cls.VARIANTS:
                cls.runs[variant].append(run_variant(session_id, variant))

    def test_climb_off_osa_fires_above_the_band(self):
        """Spento: il filtro statico (quota di partenza 3000 m) sceglie il 9M33 e l'Osa spara a 6000 m,
        sopra la fascia; ogni salva ha il bersaglio a quota relativa > 5000 m; almeno 3 semi su 4."""
        seeds_with_salvos = 0

        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['climb_off']):
            with self.subTest(session=seed):
                osa_salvos = _salvos(results, OSA)
                seeds_with_salvos += 1 if osa_salvos else 0

                for salvo in osa_salvos:
                    altitude = _relative_altitude(routes, salvo.target_id, salvo.t_launch)
                    self.assertGreater(altitude, BAND_MAX_M)

        self.assertGreaterEqual(seeds_with_salvos, 3)

    def test_climb_on_osa_never_fires(self):
        """Acceso: all'istante della decisione l'A-10C e' a 6000 m e sfera ∩ fascia e' vuota: nessuna salva."""
        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['climb_on']):
            with self.subTest(session=seed):
                self.assertEqual(_salvos(results, OSA), [])

    def test_level_switch_does_not_change_the_events(self):
        """Sempre in fascia (3000 m): spento e acceso danno gli stessi eventi di munizioni e di danno."""
        for seed, (off, _, _), (on, _, _) in zip(self.SEEDS, self.runs['level_off'], self.runs['level_on']):
            with self.subTest(session=seed):
                self.assertEqual(_ammunition(on), _ammunition(off))
                self.assertEqual(_damage(on), _damage(off))

    def test_descend_off_osa_never_fires(self):
        """Spento: il filtro statico (quota di partenza 6000 m) esclude il 9M33: nessuna salva."""
        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['descend_off']):
            with self.subTest(session=seed):
                self.assertEqual(_salvos(results, OSA), [])

    def test_descend_on_osa_fires_in_band(self):
        """Acceso: alla decisione l'A-10C e' gia' sceso in fascia (la discesa finisce prima del
        rilevamento): salve in fascia ed entro la portata; almeno 3 semi su 4."""
        seeds_with_salvos = 0

        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['descend_on']):
            with self.subTest(session=seed):
                osa_salvos = _salvos(results, OSA)
                seeds_with_salvos += 1 if osa_salvos else 0

                for salvo in osa_salvos:
                    altitude = _relative_altitude(routes, salvo.target_id, salvo.t_launch)
                    distance = _distance_3d(routes, salvo.target_id, salvo.t_launch)
                    self.assertGreaterEqual(altitude, BAND_MIN_M)
                    self.assertLessEqual(altitude, BAND_MAX_M)
                    self.assertLessEqual(distance, RANGE_3D_M + 1e-6)

        self.assertGreaterEqual(seeds_with_salvos, 3)

    def test_late_descend_off_osa_never_fires(self):
        """Spento: quota di partenza 6000 m esclusa dal filtro statico: nessuna salva."""
        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['late_descend_off']):
            with self.subTest(session=seed):
                self.assertEqual(_salvos(results, OSA), [])

    def test_late_descend_on_osa_fires_after_the_deferral(self):
        """Acceso: alla decisione l'A-10C e' a 6000 m (fuori fascia), ma il rinvio VA-2.1 porta il tiro
        all'ingresso in sfera ∩ fascia: salve sotto i 5000 m ed entro la portata; almeno 3 semi su 4."""
        seeds_with_salvos = 0

        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['late_descend_on']):
            with self.subTest(session=seed):
                osa_salvos = _salvos(results, OSA)
                seeds_with_salvos += 1 if osa_salvos else 0

                for salvo in osa_salvos:
                    altitude = _relative_altitude(routes, salvo.target_id, salvo.t_launch)
                    distance = _distance_3d(routes, salvo.target_id, salvo.t_launch)
                    self.assertLessEqual(altitude, BAND_MAX_M)
                    self.assertLessEqual(distance, RANGE_3D_M + 1e-6)

        self.assertGreaterEqual(seeds_with_salvos, 3)

    def test_late_descend_on_is_reproducible(self):
        """Determinismo: rieseguire la stessa variante (primo seed) da' gli stessi eventi."""
        rerun = run_variant(self.SEEDS[0], 'late_descend_on')
        self.assertEqual(_ammunition(rerun[0]), _ammunition(self.runs['late_descend_on'][0][0]))
        self.assertEqual(_damage(rerun[0]), _damage(self.runs['late_descend_on'][0][0]))

    def test_level_engagement_stream_is_unchanged_by_the_switch(self):
        """In `level` lo stream dei rilevamenti (osservatore, estrazione, esito) non cambia con
        l'interruttore: spento e acceso hanno gli stessi `Detection`."""
        for seed, (_, off_results, _), (_, on_results, _) in zip(self.SEEDS, self.runs['level_off'],
                                                                 self.runs['level_on']):
            with self.subTest(session=seed):
                off = [(d.observer_id, d.draw, d.detected) for r in off_results for d in r.detections]
                on = [(d.observer_id, d.draw, d.detected) for r in on_results for d in r.detections]
                self.assertEqual(on, off)


# ── Copertura della quota: S34-FLOOR, S34-NAVAL, S34-CEIL (Proposta_Scenari_S34_Copertura_Quota.md) ────────────────
#
# Interruttore al DEFAULT del codice (nessun patch). Geometria di test [S]; limiti delle armi copiati dai registri e
# controllati dai test di premessa (`test_premise_*`).

HOLD = MissionRules(roe='weapon_hold')     # bersagli che non sparano: si isola la difesa
ALT_TOLERANCE_M = 1e-3                     # tolleranza numerica sulle quote al bordo della fascia [m] (non un dato)
RANGE_TOLERANCE_M = 1e-6                   # come i controlli di distanza di S34-BAND [m]


def run_built(session_id: str, blue, red, missions):
    """Una sessione con l'interruttore al default: `(outcome, [EngagementResult, ...], {asset_id: Route})`.

    Come `run_variant` (spia che chiama l'originale), senza sostituire l'interruttore."""
    original = ER.resolve_engagement
    captured = []

    def spy(*args, **kwargs):
        result = original(*args, **kwargs)
        captured.append(result)
        return result

    routes = F.mission_routes(missions)

    with patch.object(ER, 'resolve_engagement', side_effect=spy):
        outcome = F.run(session_id, blue, red, make_registry_fire_control(), duration=DURATION,
                        missions=missions, thresholds=BOTH_HOLD)

    return outcome, [result for result in captured if result is not None], routes


def _geometry(routes, salvo, shooter_position=None):
    """`(quota del bersaglio relativa al tiratore, quota assoluta del bersaglio, distanza 3D)` al lancio della salva.

    `shooter_position` per un tiratore fermo; None = posizione del tiratore dai tratti della sua rotta."""
    target = _target_position(routes, salvo.target_id, salvo.t_launch)
    shooter = shooter_position or _target_position(routes, salvo.shooter_id, salvo.t_launch)
    distance = sum((a - b) ** 2 for a, b in zip(target, shooter)) ** 0.5
    return target[2] - shooter[2], target[2], distance


def _seen(results, observer_id):
    """Le `Detection` riuscite di `observer_id` (premessa delle asserzioni negative: il tiratore vede il bersaglio)."""
    return [d for d in _detections(results, observer_id) if d.detected]


def _specs(shooter, target):
    """Le ShotSpec della fire control dei registri per la coppia, alle quote di partenza degli asset (premesse)."""
    return {spec.weapon: spec for spec in make_registry_fire_control()(shooter, target) or ()}


# ── S34-FLOOR ──────────────────────────────────────────────────────────────────────────────────────────────────────

FLOOR_SEEDS = [f'S34-FLOOR-{index}' for index in range(SEEDS_PER_SCENARIO)]
FLOOR_LOW_Z = 15.0                         # 10 m sotto il minimo del 9M33 [m], geometria di test
# variante -> (quota di partenza z0 [m], punti della rotta (x, y, z)). Geometria di TEST, non dati.
FLOOR_PROFILES = {
    'low':   (FLOOR_LOW_Z, [(20_000.0, 0.0, FLOOR_LOW_Z)]),
    'sink':  (3_000.0, [(-20_000.0, 0.0, FLOOR_LOW_Z), (20_000.0, 0.0, FLOOR_LOW_Z)]),
    'popup': (FLOOR_LOW_Z, [(-6_000.0, 0.0, FLOOR_LOW_Z), (-3_000.0, 0.0, 1_500.0), (20_000.0, 0.0, 1_500.0)]),
}
FLOOR_VARIANTS = tuple(FLOOR_PROFILES)


def run_floor(session_id: str, variant: str):
    """Una sessione di S34-FLOOR: la geometria di S34-BAND (`build`) con il profilo `FLOOR_PROFILES[variant]`."""
    z0, points = FLOOR_PROFILES[variant]
    red, cas = build(z0)
    target = Target(kind=TargetKind.GROUP, target_id='Red-Line', asset_ids=IFV_IDS,
                    provenance=TargetProvenance.OBSERVED, observed_at=0.0)
    missions = F.missions_for(cas, points, mission_type='CAS', target=target, weapons=(MAVERICK,),
                              rules=MissionRules(roe='only_designated'))
    return run_built(session_id, [cas], [red], missions)


class TestS34AltitudeFloor(F.LoggerSilencer, unittest.TestCase):
    """S34-FLOOR: limite INFERIORE della fascia del 9M33 (25 m relativi): sotto, l'Osa vede l'A-10C ma non spara."""

    SEEDS = FLOOR_SEEDS
    VARIANTS = FLOOR_VARIANTS

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.runs = {variant: [] for variant in cls.VARIANTS}

        # Ciclo esterno sui seed, interno sulle varianti (stesso `session_id` per le varianti di un seed).
        for session_id in cls.SEEDS:
            for variant in cls.VARIANTS:
                cls.runs[variant].append(run_floor(session_id, variant))

    def test_premise_registry_band(self):
        """La copia del registro vale ancora: il 9M33 dell'Osa ha fascia 25-5000 m relativa e portata 10 km."""
        red, cas = build(3_000.0)
        spec = _specs(red.assets[OSA], cas.assets['Blue-CAS/cas0'])[MISSILE]
        self.assertEqual((spec.min_altitude, spec.max_altitude, spec.max_target_z), (BAND_MIN_M, BAND_MAX_M, None))
        self.assertEqual(spec.max_range, RANGE_3D_M)

    def test_low_and_sink_osa_sees_but_never_fires(self):
        """`low` (15 m) e `sink` (sotto i 25 m prima della sfera): l'Osa rileva gli A-10C, nessuna salva."""
        for variant in ('low', 'sink'):
            for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs[variant]):
                with self.subTest(variant=variant, session=seed):
                    self.assertTrue(_seen(results, OSA))
                    self.assertEqual(_salvos(results, OSA), [])

    def test_popup_osa_fires_only_above_the_floor(self):
        """`popup`: la decisione presa a 15 m si rinvia all'ingresso in sfera ∩ fascia (VA-2.1 (i)): salve con il
        bersaglio fra 25 e 5000 m ed entro la portata; almeno 3 semi su 4."""
        seeds_with_salvos = 0

        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['popup']):
            with self.subTest(session=seed):
                osa_salvos = _salvos(results, OSA)
                seeds_with_salvos += 1 if osa_salvos else 0

                for salvo in osa_salvos:
                    altitude, _, distance = _geometry(routes, salvo, OSA_POSITION)
                    self.assertGreaterEqual(altitude, BAND_MIN_M - ALT_TOLERANCE_M)
                    self.assertLessEqual(altitude, BAND_MAX_M)
                    self.assertLessEqual(distance, RANGE_3D_M + RANGE_TOLERANCE_M)

        self.assertGreaterEqual(seeds_with_salvos, 3)


# ── S34-NAVAL ──────────────────────────────────────────────────────────────────────────────────────────────────────

NAVAL_SEEDS = [f'S34-NAVAL-{index}' for index in range(SEEDS_PER_SCENARIO)]
CARRIER_MODEL = 'CV-59 USS Forrestal'      # unica nave dei registri con le sole armi a fascia contro aerei
CARRIER = 'Red-Navy/cv0'
CARRIER_POSITION = (0.0, 0.0, 0.0)         # nave ferma, livello del mare
# Copie del registro (Ship_Weapon_Data), controllate da `test_premise_registry_bands`.
SEA_SPARROW = 'RIM-7M-Sea-Sparrow'
SEA_SPARROW_BAND = (15.0, 6_000.0)
SEA_SPARROW_RANGE_M = 19_000.0
PHALANX = 'Mk-15-Phalanx'
PHALANX_BAND = (0.0, 1_500.0)
PHALANX_RANGE_M = 1_500.0
# variante -> (quota di partenza z0 [m], punti della rotta (x, y, z)). Geometria di TEST, non dati.
NAVAL_PROFILES = {
    'skim': (10.0, [(20_000.0, 0.0, 10.0)]),
    'high': (7_000.0, [(20_000.0, 0.0, 7_000.0)]),
    'dive': (7_000.0, [(-14_000.0, 0.0, 7_000.0), (-8_000.0, 0.0, 3_000.0), (20_000.0, 0.0, 3_000.0)]),
}
NAVAL_VARIANTS = tuple(NAVAL_PROFILES)


def build_naval(z0: float):
    """La CV-59 ferma in (0, 0) e 4 A-10C `Maverick/Gun CAS` da (-40 km, 0, z0) con passo (0, 500)."""
    navy = F.build_force('Red-Navy', 'Red', [F.Unit('ship', CARRIER_MODEL, 1, origin=(0.0, 0.0), prefix='cv')],
                         mil_category=F.NAVAL_UNIT)
    cas = F.build_force('Blue-CAS', 'Blue', [
        F.Unit('aircraft', 'A-10C Thunderbolt II', 4, origin=(-40_000.0, 0.0, z0), step=(0.0, 500.0),
               prefix='cas', loadout='Maverick/Gun CAS')], mil_category=F.AIR_UNIT)
    return navy, cas


def run_naval(session_id: str, variant: str):
    """Una sessione di S34-NAVAL: gli A-10C sorvolano la nave in `weapon_hold` (missione CAS sul gruppo navale)."""
    z0, points = NAVAL_PROFILES[variant]
    navy, cas = build_naval(z0)
    missions = F.missions_for(cas, points, mission_type='CAS', target=F.group_target('Red-Navy'), rules=HOLD)
    return run_built(session_id, [cas], [navy], missions)


class TestS34NavalBand(F.LoggerSilencer, unittest.TestCase):
    """S34-NAVAL: fasce RELATIVE alla nave delle armi navali (RIM-7M 15-6000 m, Mk-15 0-1500 m)."""

    SEEDS = NAVAL_SEEDS
    VARIANTS = NAVAL_VARIANTS

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.runs = {variant: [] for variant in cls.VARIANTS}

        for session_id in cls.SEEDS:
            for variant in cls.VARIANTS:
                cls.runs[variant].append(run_naval(session_id, variant))

    def test_premise_registry_bands(self):
        """Le copie del registro valgono ancora: contro un A-10C a 1000 m la CV-59 ha solo RIM-7M e Mk-15, con le
        fasce e le portate di `SEA_SPARROW_*` e `PHALANX_*`."""
        navy, cas = build_naval(1_000.0)
        specs = _specs(navy.assets[CARRIER], cas.assets['Blue-CAS/cas0'])
        self.assertEqual(set(specs), {SEA_SPARROW, PHALANX})
        self.assertEqual((specs[SEA_SPARROW].min_altitude, specs[SEA_SPARROW].max_altitude), SEA_SPARROW_BAND)
        self.assertEqual(specs[SEA_SPARROW].max_range, SEA_SPARROW_RANGE_M)
        self.assertEqual((specs[PHALANX].min_altitude, specs[PHALANX].max_altitude), PHALANX_BAND)
        self.assertEqual(specs[PHALANX].max_range, PHALANX_RANGE_M)

    def test_skim_only_the_phalanx_fires_within_its_range(self):
        """`skim` (10 m, sotto i 15 m del RIM-7M): spara solo il Mk-15, entro 1,5 km; almeno 3 semi su 4."""
        seeds_with_salvos = 0

        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['skim']):
            with self.subTest(session=seed):
                ship_salvos = _salvos(results, CARRIER)
                seeds_with_salvos += 1 if ship_salvos else 0

                for salvo in ship_salvos:
                    altitude, _, distance = _geometry(routes, salvo, CARRIER_POSITION)
                    self.assertEqual(salvo.spec.weapon, PHALANX)
                    self.assertLess(altitude, SEA_SPARROW_BAND[0])
                    self.assertLessEqual(distance, PHALANX_RANGE_M + RANGE_TOLERANCE_M)

        self.assertGreaterEqual(seeds_with_salvos, 3)

    def test_high_carrier_sees_but_never_fires(self):
        """`high` (7000 m, sopra le due fasce): la nave rileva gli A-10C, nessuna salva."""
        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['high']):
            with self.subTest(session=seed):
                self.assertTrue(_seen(results, CARRIER))
                self.assertEqual(_salvos(results, CARRIER), [])

    def test_dive_sea_sparrow_fires_inside_its_band(self):
        """`dive`: la discesa sotto i 6000 m avviene dentro la sfera del RIM-7M; la decisione presa a 7000 m si rinvia:
        salve solo di RIM-7M, con il bersaglio nella fascia ed entro la portata; almeno 3 semi su 4."""
        seeds_with_salvos = 0

        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['dive']):
            with self.subTest(session=seed):
                ship_salvos = _salvos(results, CARRIER)
                seeds_with_salvos += 1 if ship_salvos else 0

                for salvo in ship_salvos:
                    altitude, _, distance = _geometry(routes, salvo, CARRIER_POSITION)
                    self.assertEqual(salvo.spec.weapon, SEA_SPARROW)
                    self.assertGreaterEqual(altitude, SEA_SPARROW_BAND[0])
                    self.assertLessEqual(altitude, SEA_SPARROW_BAND[1] + ALT_TOLERANCE_M)
                    self.assertLessEqual(distance, SEA_SPARROW_RANGE_M + RANGE_TOLERANCE_M)

        self.assertGreaterEqual(seeds_with_salvos, 3)


# ── S34-CEIL ───────────────────────────────────────────────────────────────────────────────────────────────────────

CEIL_SEEDS = [f'S34-CEIL-{index}' for index in range(SEEDS_PER_SCENARIO)]
FIGHTER = 'Blue-CAP/f0'
FIGHTER_Z = 10_000.0                       # quota del caccia [m], geometria di test
MIG = 'Red-Air/m0'
MIG_HIGH_Z = 19_000.0                      # sopra il tetto di AIM-7M/AIM-9M/AIM-9L [m], geometria di test
MIG_LOW_Z = 17_000.0                       # sotto quel tetto [m], geometria di test
# Copie del registro (Aircraft_Weapon_Data, `max_height` km -> m), controllate da `test_premise_registry_ceilings`.
AAM_CEILING_M = 18_000.0                   # AIM-7M, AIM-9M, AIM-9L
PHOENIX = 'AIM-54A-MK47'
PHOENIX_CEILING_M = 24_800.0
# variante -> (caccia, loadout, quota di partenza del MiG [m], punti della rotta del MiG (x, y, z)).
CEIL_SPEC = {
    'above':   ('F-15C Eagle', 'Eagle Sweep', MIG_HIGH_Z, [(-60_000.0, 3_000.0, MIG_HIGH_Z)]),
    'descend': ('F-15C Eagle', 'Eagle Sweep', MIG_HIGH_Z, [(8_000.0, 3_000.0, MIG_HIGH_Z),
                                                           (2_000.0, 3_000.0, MIG_LOW_Z),
                                                           (-60_000.0, 3_000.0, MIG_LOW_Z)]),
    'phoenix': ('F-14A Tomcat', 'Phoenix Fleet Defense', MIG_HIGH_Z, [(-60_000.0, 3_000.0, MIG_HIGH_Z)]),
}
CEIL_VARIANTS = tuple(CEIL_SPEC)


def build_ceiling(fighter_model: str, loadout: str, mig_z0: float):
    """Un caccia Blu da (-60 km, 0, FIGHTER_Z) e un MiG-25PD Rosso da (60 km, 3 km, mig_z0)."""
    cap = F.build_force('Blue-CAP', 'Blue', [
        F.Unit('aircraft', fighter_model, 1, origin=(-60_000.0, 0.0, FIGHTER_Z), prefix='f', loadout=loadout)],
        mil_category=F.AIR_UNIT)
    mig = F.build_force('Red-Air', 'Red', [
        F.Unit('aircraft', 'MiG-25PD', 1, origin=(60_000.0, 3_000.0, mig_z0), prefix='m',
               loadout='Long Range Intercept')], mil_category=F.AIR_UNIT)
    return cap, mig


def run_ceiling(session_id: str, variant: str):
    """Una sessione di S34-CEIL: il caccia in CAP (ROE di default) verso +x, il MiG in `weapon_hold` verso -x."""
    fighter_model, loadout, mig_z0, mig_points = CEIL_SPEC[variant]
    cap, mig = build_ceiling(fighter_model, loadout, mig_z0)
    missions = F.missions_for(cap, [(60_000.0, 0.0)], mission_type='CAP', target=F.zone_target((0.0, 0.0), 30_000.0))
    missions += F.missions_for(mig, mig_points, mission_type='CAP', target=F.zone_target((-60_000.0, 3_000.0), 5_000.0),
                               rules=HOLD)
    return run_built(session_id, [cap], [mig], missions)


class TestS34AircraftCeiling(F.LoggerSilencer, unittest.TestCase):
    """S34-CEIL: tetto ASSOLUTO delle armi d'aereo (`max_target_z` = `max_height` del registro)."""

    SEEDS = CEIL_SEEDS
    VARIANTS = CEIL_VARIANTS

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.runs = {variant: [] for variant in cls.VARIANTS}

        for session_id in cls.SEEDS:
            for variant in cls.VARIANTS:
                cls.runs[variant].append(run_ceiling(session_id, variant))

    def test_premise_registry_ceilings(self):
        """Le copie del registro valgono ancora: contro un MiG-25PD a 17000 m gli AAM di F-15C e F-14A hanno il tetto di
        `AAM_CEILING_M`, l'AIM-54A quello di `PHOENIX_CEILING_M`; a 19000 m l'F-15C non ha armi."""
        f15, low = build_ceiling('F-15C Eagle', 'Eagle Sweep', MIG_LOW_Z)
        specs = _specs(f15.assets[FIGHTER], low.assets[MIG])
        self.assertEqual({name: spec.max_target_z for name, spec in specs.items()},
                         {'AIM-7M': AAM_CEILING_M, 'AIM-9M': AAM_CEILING_M})

        f14, _ = build_ceiling('F-14A Tomcat', 'Phoenix Fleet Defense', MIG_LOW_Z)
        specs = _specs(f14.assets[FIGHTER], low.assets[MIG])
        self.assertEqual({name: spec.max_target_z for name, spec in specs.items()},
                         {'AIM-7M': AAM_CEILING_M, 'AIM-9L': AAM_CEILING_M, PHOENIX: PHOENIX_CEILING_M})

        f15, high = build_ceiling('F-15C Eagle', 'Eagle Sweep', MIG_HIGH_Z)
        self.assertEqual(_specs(f15.assets[FIGHTER], high.assets[MIG]), {})

    def test_above_f15_sees_but_never_fires(self):
        """`above` (MiG a 19000 m): l'F-15C lo rileva ma non spara (sopra il tetto di AIM-7M e AIM-9M)."""
        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['above']):
            with self.subTest(session=seed):
                self.assertTrue(_seen(results, FIGHTER))
                self.assertEqual(_salvos(results, FIGHTER), [])

    def test_descend_f15_fires_below_its_ceiling(self):
        """`descend`: il MiG scende sotto i 18000 m dentro la sfera dell'AIM-9M; la decisione presa sopra il tetto si
        rinvia: salve con il bersaglio sotto il tetto della ShotSpec ed entro la sua portata; almeno 3 semi su 4."""
        seeds_with_salvos = 0

        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['descend']):
            with self.subTest(session=seed):
                fighter_salvos = _salvos(results, FIGHTER)
                seeds_with_salvos += 1 if fighter_salvos else 0

                for salvo in fighter_salvos:
                    _, target_z, distance = _geometry(routes, salvo)
                    self.assertEqual(salvo.spec.max_target_z, AAM_CEILING_M)
                    self.assertLessEqual(target_z, AAM_CEILING_M + ALT_TOLERANCE_M)
                    self.assertLessEqual(distance, salvo.spec.max_range + RANGE_TOLERANCE_M)

        self.assertGreaterEqual(seeds_with_salvos, 3)

    def test_phoenix_f14_fires_only_the_aim54(self):
        """`phoenix` (MiG a 19000 m): l'F-14A spara solo l'AIM-54A, l'unica sua arma con il tetto sopra il bersaglio;
        almeno 3 semi su 4."""
        seeds_with_salvos = 0

        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['phoenix']):
            with self.subTest(session=seed):
                fighter_salvos = _salvos(results, FIGHTER)
                seeds_with_salvos += 1 if fighter_salvos else 0

                for salvo in fighter_salvos:
                    _, target_z, _ = _geometry(routes, salvo)
                    self.assertEqual(salvo.spec.weapon, PHOENIX)
                    self.assertGreater(target_z, AAM_CEILING_M)
                    self.assertLessEqual(target_z, PHOENIX_CEILING_M)

        self.assertGreaterEqual(seeds_with_salvos, 3)


if __name__ == '__main__':
    unittest.main()
