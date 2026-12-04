"""Sonda di sola lettura (Proposta_Scenari_S34_Copertura_Quota.md): esegue IN MEMORIA le varianti candidate dei buchi
di copertura della regola VA (limite inferiore, fasce navali, tetto delle armi d'aereo) e ne misura l'esito.
Nessun file del repository modificato; stampa su stdout una riga per esecuzione e un riepilogo per variante.

Per ogni variante e seme registra:
  * le salve dei tiratori d'interesse (arma, istante di lancio, quota del bersaglio relativa al tiratore e assoluta,
    distanza 3D) ricavate dai tratti delle rotte (come Test_Session_Scenarios_S34);
  * i contatori delle spie (chiamano sempre l'originale, nessuna estrazione): `defer_try` (tentativi di rinvio con le
    quote note), `defer_later` (rinvii), `defer_now` (scelte immediate), `entry_band` (ingressi in sfera ∩ fascia/tetto
    calcolati), `entry_none` (ingressi None = candidato esaurito), `entry_diff` (istante diverso dalla sola sfera).

Stato della regola: `default` = la costante del codice (oggi True), `off` = False in memoria (solo per contrasto).

Uso dalla root:  PYTHONPATH=. <python> Analysis/Document/Rapporti/Sonde_S34_Copertura/probe_variants.py [default|off] [filtro]
"""
import collections
import sys
import time
from unittest.mock import patch

from Code.Dynamic_War_Manager.Source.Command.Mission_Types import MissionRules, Target, TargetKind, TargetProvenance
from Code.Dynamic_War_Manager.Source.Logic import Contact_Scheduler
from Code.Dynamic_War_Manager.Source.Logic import Engagement_Resolver as ER
from Code.Dynamic_War_Manager.Source.Logic.Fire_Control import make_registry_fire_control
from Code.Dynamic_War_Manager.Source.Test import Scenario_Fixtures as F
from Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S10_S18 import BOTH_HOLD
from Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S19_Air_Defence import DURATION, IFV_IDS, MAVERICK
from Code.Dynamic_War_Manager.Source.Test import Test_Session_Scenarios_S34 as S34

MODE = sys.argv[1] if len(sys.argv) > 1 else 'default'
FILTER = sys.argv[2] if len(sys.argv) > 2 else ''
ER_MODULE = sys.modules[ER.__name__]
HOLD = MissionRules(roe='weapon_hold')
SEEDS = 4

COUNTS = collections.Counter()
RUN = ER._EngagementRun
ORIG_ENTRY, ORIG_DEFER = RUN._range_entry, RUN._altitude_deferral


def spy_entry(self, shooter_id, candidate, max_range, t_from, band=None):
    new = ORIG_ENTRY(self, shooter_id, candidate, max_range, t_from, band)
    if band is not None:
        COUNTS['entry_band'] += 1
        old = ORIG_ENTRY(self, shooter_id, candidate, max_range, t_from, None)
        if new is None:
            COUNTS['entry_none'] += 1
        if new != old:
            COUNTS['entry_diff'] += 1
    return new


def spy_defer(self, shooter, candidate, t_fire):
    result = ORIG_DEFER(self, shooter, candidate, t_fire)
    if self._altitudes_at(shooter.id, candidate.target_id, t_fire) is not None:
        COUNTS['defer_try'] += 1
        if result[0] is not None:
            COUNTS['defer_later'] += 1
        elif result[1] is not None:
            COUNTS['defer_now'] += 1
    return result


RUN._range_entry = spy_entry
RUN._altitude_deferral = spy_defer


# ── costruttori: (blue, red, missions, shooter_ids, shooter_positions) ──────────────────────────────────────────────

def floor_variant(z0, points):
    """Geometria di S34-BAND (Osa + 4 A-10C, Maverick sui BMP-2), profilo di quota nuovo."""
    def build():
        red, cas = S34.build(z0)
        target = Target(kind=TargetKind.GROUP, target_id='Red-Line', asset_ids=IFV_IDS,
                        provenance=TargetProvenance.OBSERVED, observed_at=0.0)
        missions = F.missions_for(cas, points, mission_type='CAS', target=target, weapons=(MAVERICK,),
                                  rules=MissionRules(roe='only_designated'))
        return [cas], [red], missions, {S34.OSA: S34.OSA_POSITION}
    return build


SHIP_ID = 'Red-Navy/ff0'


def naval_variant(ship_model, z, lateral=0.0, points=None):
    """Una nave ferma in (0, 0) e 4 A-10C in `weapon_hold` (missione CAS sul gruppo navale) da (-40 km, lateral, z)
    a (+20 km, lateral): sorvolo."""
    def build():
        navy = F.build_force('Red-Navy', 'Red', [F.Unit('ship', ship_model, 1, origin=(0.0, 0.0), prefix='ff')],
                             mil_category=F.NAVAL_UNIT)
        cas = F.build_force('Blue-CAS', 'Blue', [
            F.Unit('aircraft', 'A-10C Thunderbolt II', 4, origin=(-40_000.0, lateral, z), step=(0.0, 500.0),
                   prefix='cas', loadout='Maverick/Gun CAS')], mil_category=F.AIR_UNIT)
        missions = F.missions_for(cas, points or [(20_000.0, lateral)], mission_type='CAS',
                                  target=F.group_target('Red-Navy'),
                                  rules=HOLD)
        return [cas], [navy], missions, {SHIP_ID: (0.0, 0.0, 0.0)}
    return build


CAP_ID = 'Blue-CAP/f0'


def ceiling_variant(mig_points, mig_z0, cap_z=10_000.0, shooter='F-15C Eagle', loadout='Eagle Sweep'):
    """Un caccia Blu (CAP, ROE di default) da (-60 km, 0, cap_z) verso +x; un MiG-25PD Rosso in `weapon_hold` da
    (60 km, 3 km, mig_z0) verso -x lungo `mig_points`."""
    def build():
        cap = F.build_force('Blue-CAP', 'Blue', [
            F.Unit('aircraft', shooter, 1, origin=(-60_000.0, 0.0, cap_z), prefix='f', loadout=loadout)],
            mil_category=F.AIR_UNIT)
        mig = F.build_force('Red-Air', 'Red', [
            F.Unit('aircraft', 'MiG-25PD', 1, origin=(60_000.0, 3_000.0, mig_z0), prefix='m',
                   loadout='Long Range Intercept')], mil_category=F.AIR_UNIT)
        missions = F.missions_for(cap, [(60_000.0, 0.0)], mission_type='CAP',
                                  target=F.zone_target((0.0, 0.0), 30_000.0))
        missions += F.missions_for(mig, mig_points, mission_type='CAP',
                                   target=F.zone_target((-60_000.0, 3_000.0), 5_000.0), rules=HOLD)
        return [cap], [mig], missions, {CAP_ID: None}
    return build


VARIANTS = collections.OrderedDict([
    # limite inferiore (9M33: 25-5000 m relativi)
    ('floor/low', floor_variant(15.0, [(20_000.0, 0.0, 15.0)])),
    ('floor/sink', floor_variant(3_000.0, [(-20_000.0, 0.0, 15.0), (20_000.0, 0.0, 15.0)])),
    ('floor/popup', floor_variant(15.0, [(-6_000.0, 0.0, 15.0), (-3_000.0, 0.0, 1_500.0),
                                         (20_000.0, 0.0, 1_500.0)])),
    # fasce navali, esplorazione (FFG-46: RIM-66-SM-1 60-24000 m, 74 km; Mk-15-Phalanx 0-1500 m, 1,5 km; OTO-Melara
    # 76 mm senza fascia, 16 km)
    ('naval/ffg46_low', naval_variant('FFG-46', 40.0)),
    ('naval/ffg46_high', naval_variant('FFG-46', 3_000.0)),
    # fasce navali, varianti proposte (CV-59: RIM-7M-Sea-Sparrow 15-6000 m, 19 km; Mk-15-Phalanx 0-1500 m, 1,5 km;
    # nessun'altra arma contro aerei)
    ('naval/skim', naval_variant('CV-59 USS Forrestal', 10.0)),
    ('naval/high', naval_variant('CV-59 USS Forrestal', 7_000.0)),
    ('naval/dive', naval_variant('CV-59 USS Forrestal', 7_000.0, points=[(-14_000.0, 0.0, 7_000.0),
                                                                         (-8_000.0, 0.0, 3_000.0),
                                                                         (20_000.0, 0.0, 3_000.0)])),
    ('naval/mid', naval_variant('CV-59 USS Forrestal', 3_000.0)),
    # tetto delle armi d'aereo (F-15C 'Eagle Sweep': AIM-7M e AIM-9M, tetto 18000 m)
    ('ceil/above', ceiling_variant([(-60_000.0, 3_000.0, 19_000.0)], 19_000.0)),
    ('ceil/descend', ceiling_variant([(30_000.0, 3_000.0, 19_000.0), (10_000.0, 3_000.0, 17_000.0),
                                      (-60_000.0, 3_000.0, 17_000.0)], 19_000.0)),
    ('ceil/below', ceiling_variant([(-60_000.0, 3_000.0, 17_000.0)], 17_000.0)),
    ('ceil/descend_late', ceiling_variant([(8_000.0, 3_000.0, 19_000.0), (2_000.0, 3_000.0, 17_000.0),
                                           (-60_000.0, 3_000.0, 17_000.0)], 19_000.0)),
    ('ceil/phoenix', ceiling_variant([(-60_000.0, 3_000.0, 19_000.0)], 19_000.0, shooter='F-14A Tomcat',
                                     loadout='Phoenix Fleet Defense')),
    ('ceil/phoenix_below', ceiling_variant([(-60_000.0, 3_000.0, 17_000.0)], 17_000.0, shooter='F-14A Tomcat',
                                           loadout='Phoenix Fleet Defense')),
])


def _pos(routes, asset_id, t):
    route = routes.get(asset_id)
    if route is None:
        return None
    return Contact_Scheduler.position_on_legs(Contact_Scheduler.route_legs(route), t)


def run_one(name, session_id):
    blue, red, missions, shooters = VARIANTS[name]()
    routes = F.mission_routes(missions)
    captured = []
    original = ER.resolve_engagement

    def spy(*args, **kwargs):
        result = original(*args, **kwargs)
        if result is not None:
            captured.append(result)
        return result

    COUNTS.clear()
    started = time.perf_counter()
    switch = {'default': ER_MODULE.VA_ENGAGEMENT_ALTITUDE_BAND, 'off': False}[MODE]

    with patch.object(ER_MODULE, 'VA_ENGAGEMENT_ALTITUDE_BAND', switch), \
            patch.object(ER, 'resolve_engagement', side_effect=spy):
        outcome = F.run(session_id, blue, red, make_registry_fire_control(), duration=DURATION, missions=missions,
                        thresholds=BOTH_HOLD)

    elapsed = time.perf_counter() - started
    rows = []

    for result in captured:
        for salvo in result.salvos:
            if salvo.shooter_id not in shooters:
                continue
            shooter_pos = shooters[salvo.shooter_id] or _pos(routes, salvo.shooter_id, salvo.t_launch)
            target_pos = _pos(routes, salvo.target_id, salvo.t_launch)
            rel = target_pos[2] - shooter_pos[2]
            dist = sum((a - b) ** 2 for a, b in zip(target_pos, shooter_pos)) ** 0.5
            rows.append((salvo.spec.weapon, round(salvo.t_launch, 1), salvo.target_id.split('/')[-1],
                         round(rel, 1), round(target_pos[2], 1), round(dist, 1)))

    detections = [(d.observer_id.split('/')[-1], d.target_id.split('/')[-1], round(d.time, 1), d.detected)
                  for result in captured for d in result.detections if d.observer_id in shooters]
    first_det = min((d[2] for d in detections if d[3]), default=None)
    return rows, dict(COUNTS), first_det, elapsed, len(outcome.ammunition_events)


def main():
    print(f'VA_ENGAGEMENT_ALTITUDE_BAND nel codice = {ER_MODULE.VA_ENGAGEMENT_ALTITUDE_BAND}; modo {MODE}')
    total = 0.0
    for name in VARIANTS:
        if FILTER and FILTER not in name:
            continue
        seeds_with = 0
        for index in range(SEEDS):
            session_id = f'PROBE-{name.split("/")[0].upper()}-{index}'
            rows, counts, first_det, elapsed, n_ammo = run_one(name, session_id)
            total += elapsed
            seeds_with += 1 if rows else 0
            weapons = collections.Counter(r[0] for r in rows)
            rel = [r[3] for r in rows]
            dist = [r[5] for r in rows]
            print(f'{name:14} seed {index} {elapsed:5.1f}s  first_det={first_det}  salvos={len(rows)} {dict(weapons)} '
                  f'rel=[{min(rel, default=None)}, {max(rel, default=None)}] dist_max={max(dist, default=None)} '
                  f't_first={min((r[1] for r in rows), default=None)} counts={counts} ammo_events={n_ammo}')
            for row in rows[:6]:
                print(f'      {row}')
        print(f'{name:14} -> semi con salve del tiratore: {seeds_with}/{SEEDS}')
    print(f'tempo totale {total:.1f} s')


if __name__ == '__main__':
    with patch('Code.Dynamic_War_Manager.Source.Logic.Session_Simulator.logger'), \
            patch('Code.Dynamic_War_Manager.Source.Logic.Engagement_Resolver.logger'):
        patches = F.start_logger_patches()
        try:
            main()
        finally:
            F.stop_logger_patches(patches)
