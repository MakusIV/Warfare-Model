"""Scenario S35 del motore di sessioni virtuali: quali colpi una difesa aerea puo' considerare bersagli (BI).

Riproduzione di `Analysis/Document/Proposta_Bersagli_Intercettabili_Difesa_Aerea.md` (blocco 3, decisioni BI-1..BI-12
del 2026-11-07 e P-1..P-7 del 2026-11-08; accesa il 2026-12-01, interruttore `Engagement_Resolver.BI_AD_TARGET_RULE`
eliminato con Proposta_BI_Pulizia_Interruttore.md): un intercettore ferma un colpo solo se il suo dominio ('land' |
'naval') e' fra gli `intercept_domains` della ShotSpec (dichiarati dalla fire control dei registri). Esito QUALITATIVO
(relazioni fra varianti), mai un numero calibrato.

## S35-ADTGT (`TestS35AirDefenceTargets`)

Quattro geometrie, 4 seed (nomi stabili nella fotografia, nell'ordine; stesso `session_id` per le 4 varianti di un
seed). Fire control dei registri, `BOTH_HOLD`, 1800 s. I nomi finiscono in `_on` (la regola accesa): le varianti
`_off` (interruttore spento) sono state tolte con l'interruttore e i nomi rimasti sono quelli della fotografia.

  * `land_tactical_on`: 4 A-10C con AGM-65D contro 3 BMP-2 e un Tor arretrato (V_I 12 km), la variante `tor_rear`
    di S19AD. Il Tor non ferma i Maverick (classe 'tactical').
  * `land_cruise_on`: 2 Su-34 'Anti-Ship' con Kh-59 designato (missione Strike) contro un deposito `Oil_Tank` e un
    Buk a 1 km (V_I 35 km). Il cruise e' bersaglio delle difese terrestri: il Buk lo ferma.
  * `naval_on`: 2 F/A-18C 'Anti-Ship' con AGM-84A (missione Anti_Ship) contro una FF 1135M Rezky (V_I 12 km, AK-630
    con task 'Anti_Missile'). L'antinave e' bersaglio delle difese navali: la nave lo ferma.
  * `naval_maverick_on`: 2 A-10C con AGM-65D designato (missione CAS, sensore `sea` dichiarato di test) contro la
    stessa Rezky. La nave non ferma i Maverick (`ad_detectable` fisso False).

La Rezky e non l'Arleigh Burke (decisione P-1 del 2026-11-08): con il V_I di 240 km del Burke la regola L1 del
2026-09-28 (eliminata con Proposta_L1_Pulizia_Interruttore.md) vietava ogni intercettazione dei lanci da aereo. Con la
regola L1 rivista (dal 2026-11-25) la zona della Rezky e' quella dell'AK-630 (4 km): gli AGM-84A partono fuori zona
e la nave li ferma (test 6); il Burke resterebbe escluso solo per i lanciatori che vede e puo' colpire.
Il sensore `sea` di 20 km dell'A-10C e' un VALORE DI TEST [S] (P-2), non un dato:
senza, l'A-10C non rileva la nave e non lancia.

## Regola L1 con armi ammesse dalla BI (`TestS35L1UnseenLauncher`, NON in `Scenario_Baseline`)

Il caso "il lanciatore spara da dentro la zona dell'arma intercettrice ma non e' ancora stato rilevato: i suoi colpi si
intercettano" (regola L1 rivista), che prima della BI era esercitato dai Maverick del seme S19-4 di S19AD, con armi
che la BI ammette. Due geometrie, 4 seed, con l'intercettore che non rileva mai gli attaccanti
(`detection_factor` = BLIND_FACTOR sulle coppie intercettore -> attaccante, VALORE DI TEST [S]):
  * `naval_area_blind`: i 2 F/A-18C di `naval` con AGM-84A contro una Type 054A (HHQ-16 con task 'Anti_Missile', zona
    L1 di 70 km; Type-730, 3 km): lanci a ~23-50 km dalla nave, dentro la zona dell'HHQ-16.
  * `land_layered_blind`: i 2 Su-34 di `land_cruise` con Kh-59 contro il deposito, difeso da un S-300PS (5V55R con
    task 'Anti_Missile', zona L1 di 75 km) 20 km davanti al deposito: lanci a ~63-70 km dall'S-300, dentro la zona.
Senza il fattore la nave abbatte gli F/A-18C prima del lancio e l'S-300 spende i suoi 4 missili sui Su-34
(misura della Proposta, nessuna valutazione della regola L1): il fattore isola la condizione "non rilevato".
"""

import unittest
from unittest.mock import patch

from Code.Dynamic_War_Manager.Source.Command.Mission_Types import MissionRules, Target, TargetKind, TargetProvenance
from Code.Dynamic_War_Manager.Source.Logic import Engagement_Resolver as ER
from Code.Dynamic_War_Manager.Source.Logic.Fire_Control import make_registry_fire_control
from Code.Dynamic_War_Manager.Source.Test import Scenario_Fixtures as F
from Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S10_S18 import BOTH_HOLD
from Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S19_Air_Defence import (
    DURATION, MAVERICK, OVERFLIGHT, TOR_REAR_X, run_variant as s19_run_variant)

SEEDS_PER_SCENARIO = 4
SEEDS = [f'S35-ADTGT-{index}' for index in range(SEEDS_PER_SCENARIO)]
# variante -> geometria; l'ordine e' quello dei nomi nella riga di Scenario_Baseline.
VARIANT_SPEC = {
    'land_tactical_on': 'land_tactical',
    'land_cruise_on': 'land_cruise',
    'naval_on': 'naval',
    'naval_maverick_on': 'naval_maverick',
}
VARIANTS = tuple(VARIANT_SPEC)

KH59 = 'Kh-59'
HARPOON = 'AGM-84A'
TOR = 'Red-Line/ad0'            # Tor di S19AD (`build`, prefisso 'ad')
DEPOT_TANK = 'Red-Depot/tank0'
BUK = 'Red-Depot/sam0'
SHIP_MODEL = 'FF 1135M Rezky'   # intercettore AK-630 (task 'Anti_Missile', zona L1 di 4 km); V_I 12 km (SA-N-4)
SHIP = 'Red-Navy/ff0'
SHIP_X = 60_000.0

# Sensore marittimo DICHIARATO DI TEST dell'A-10C [m]: VALORE DI TEST [S], non un dato del registro (che non ne ha);
# serve solo a far rilevare la nave entro la portata del Maverick (15 km). Non entra in nessuna asserzione.
DECLARED_SEA_RANGE_M = 20_000.0

# land_cruise: 2 Su-34 a 6000 m da x = -150 km, virata a x = -60 km e ritorno (lancio dei Kh-59 a ~90 km dal Buk,
# fuori dai suoi 35 km).
CRUISE_ORIGIN = (-150_000.0, 0.0, 6_000.0)
CRUISE_POINTS = [(-60_000.0, 0.0), (-150_000.0, 0.0)]
# naval / naval_maverick: partenza a x = -40 km, 3000 m, sorvolo della nave fino a x = +80 km.
NAVAL_ORIGIN = (-40_000.0, 0.0, 3_000.0)
NAVAL_POINTS = [(SHIP_X + 20_000.0, 0.0)]

# TestS35L1UnseenLauncher (regola L1 con armi ammesse dalla BI).
AREA_SHIP_MODEL = 'Type 054A'   # HHQ-16 (task 'Anti_Missile', zona L1 di 70 km) e Type-730 (3 km); id = SHIP
AREA_ZONE_M = 70_000.0          # portata dell'HHQ-16 nel registro (Ship_Weapon_Data, 70 km)
LAYERED_SAM_MODEL = 'S-300PS'   # 5V55R (task 'Anti_Missile', zona L1 di 75 km); id = BUK ('Red-Depot/sam0')
LAYERED_SAM_X = -20_000.0       # 20 km davanti al deposito, verso gli attaccanti (geometria di test)
LAYERED_ZONE_M = 75_000.0       # portata del 5V55R nel registro (Ground_Weapon_Data, range['direct'])
# Fattore di rilevamento dell'intercettore verso gli attaccanti: VALORE DI TEST [S], non un dato (0 = non li rileva
# mai; il colpo lo scopre comunque col proprio raggio aereo, regola R-INT). Isola la condizione "lanciatore non
# rilevato" della regola L1, che con i registri e la Pd attuale capita solo in semi particolari (S19-4).
BLIND_FACTOR = 0.0


def _blind(interceptor_id: str, attackers):
    """`detection_factor` di `run_session`: BLIND_FACTOR per l'intercettore verso gli attaccanti, 1 altrove."""
    ids = frozenset(attackers.assets)
    return lambda observer, target: BLIND_FACTOR if observer.id == interceptor_id and target.id in ids else 1.0


def build_land_cruise(session_id: str, sam_model: str = '9K37-Buk', sam_x: float = 1_000.0, blind: bool = False):
    """`land_cruise`: Su-34 con Kh-59 contro un deposito difeso da un SAM della stessa forza (id BUK): il Buk a 1 km
    (default, variante della fotografia) o, per `land_layered_blind`, l'S-300PS a LAYERED_SAM_X con `blind`.

    Bersaglio ristretto al deposito (`Target.asset_ids`) con ROE `only_designated`: i Su-34 non attaccano il SAM.
    Restituisce `(deposito, attaccanti, outcome)`.
    """
    depot = F.make_force('Red-Depot', 'Red')
    F.add_assets(depot, [
        F.make_structure(depot, DEPOT_TANK, (0.0, 0.0), category='Farp', asset_type='Oil_Tank'),
        F.make_vehicle(depot, BUK, sam_model, (sam_x, 0.0))])
    strike = F.build_force('Blue-STR', 'Blue', [
        F.Unit('aircraft', 'Su-34', 2, origin=CRUISE_ORIGIN, step=(0.0, 500.0), prefix='str',
               loadout='Anti-Ship')], mil_category=F.AIR_UNIT)
    target = Target(kind=TargetKind.GROUP, target_id='Red-Depot', asset_ids=(DEPOT_TANK,),
                    provenance=TargetProvenance.OBSERVED, observed_at=0.0)
    missions = F.missions_for(strike, CRUISE_POINTS, mission_type='Strike', target=target, weapons=(KH59,),
                              rules=MissionRules(roe='only_designated'))
    extra = {'detection_factor': _blind(BUK, strike)} if blind else {}
    outcome = F.run(session_id, [strike], [depot], make_registry_fire_control(), duration=DURATION,
                    missions=missions, thresholds=BOTH_HOLD, **extra)
    return depot, strike, outcome


def build_naval(session_id: str, weapon: str, ship_model: str = SHIP_MODEL, blind: bool = False):
    """`naval` (`weapon` = AGM-84A: 2 F/A-18C, missione Anti_Ship) o `naval_maverick` (`weapon` = AGM-65D: 2 A-10C
    con sensore `sea` dichiarato di test, missione CAS, arma designata) contro la Rezky (default) o, per
    `naval_area_blind`, contro `ship_model` con `blind`. Restituisce `(nave, attaccanti, outcome)`."""
    navy = F.build_force('Red-Navy', 'Red', [
        F.Unit('ship', ship_model, 1, origin=(SHIP_X, 0.0), prefix='ff')], mil_category=F.NAVAL_UNIT)

    if weapon == HARPOON:
        attackers = F.build_force('Blue-AS', 'Blue', [
            F.Unit('aircraft', 'F/A-18C Hornet', 2, origin=NAVAL_ORIGIN, step=(0.0, 500.0), prefix='as',
                   loadout='Anti-Ship')], mil_category=F.AIR_UNIT)
        missions = F.missions_for(attackers, NAVAL_POINTS, mission_type='Anti_Ship',
                                  target=F.group_target('Red-Navy'))
    else:
        attackers = F.build_force('Blue-CAS', 'Blue', [
            F.Unit('aircraft', 'A-10C Thunderbolt II', 2, origin=NAVAL_ORIGIN, step=(0.0, 500.0), prefix='cas',
                   loadout='Maverick/Gun CAS', sensors={'sea': DECLARED_SEA_RANGE_M})], mil_category=F.AIR_UNIT)
        missions = F.missions_for(attackers, NAVAL_POINTS, mission_type='CAS', target=F.group_target('Red-Navy'),
                                  weapons=(MAVERICK,))

    extra = {'detection_factor': _blind(SHIP, attackers)} if blind else {}
    outcome = F.run(session_id, [attackers], [navy], make_registry_fire_control(), duration=DURATION,
                    missions=missions, thresholds=BOTH_HOLD, **extra)
    return navy, attackers, outcome


def run_variant(session_id: str, variant: str):
    """Una sessione della variante: `(blocco difeso, attaccanti, outcome)`."""
    geometry = VARIANT_SPEC[variant]

    if geometry == 'land_tactical':
        return s19_run_variant(session_id, '9K331-Tor', TOR_REAR_X, 300.0, 4, OVERFLIGHT)

    if geometry == 'land_cruise':
        return build_land_cruise(session_id)

    return build_naval(session_id, HARPOON if geometry == 'naval' else MAVERICK)


def run_with_results(build, *args, **kwargs):
    """`build(*args, **kwargs)` con i risultati del risolutore (salve, rilevamenti, intercettazioni) catturati senza
    alterarli, come in S19AD: `((blocco difeso, attaccanti, outcome), [EngagementResult, ...])`."""
    captured = []
    original = ER.resolve_engagement

    def spy(*spy_args, **spy_kwargs):
        result = original(*spy_args, **spy_kwargs)

        if result is not None:
            captured.append(result)

        return result

    with patch.object(ER, 'resolve_engagement', side_effect=spy):
        run = build(*args, **kwargs)

    return run, captured


def _interceptions(outcome, asset_id: str) -> int:
    return sum(e.interceptions for e in outcome.interception_events if e.asset_id == asset_id)


def _launched(outcome, weapon: str) -> int:
    return sum(e.rounds for e in outcome.ammunition_events if e.weapon == weapon)


def _events(outcome):
    """Munizioni, danni e intercettazioni con i loro istanti: la storia confrontata fra varianti e repliche."""
    return ([(e.time, e.asset_id, e.weapon, e.rounds) for e in outcome.ammunition_events],
            [(e.time, e.target_id, e.source_id, e.weapon, e.outcome, e.health_after) for e in outcome.damage_events],
            [(e.time, e.asset_id, e.interceptions, e.force_id, e.weapon) for e in outcome.interception_events])


class TestS35AirDefenceTargets(F.LoggerSilencer, unittest.TestCase):
    """S35-ADTGT: con la regola BI accesa una difesa ferma solo i colpi del proprio dominio."""

    SEEDS = SEEDS
    VARIANTS = VARIANTS

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.runs = {variant: [] for variant in cls.VARIANTS}

        # Ciclo esterno sui seed, interno sulle varianti: stesso `session_id` per le 8 varianti di un seed
        # (la fotografia numera le esecuzioni per occorrenza del session_id nell'unita'). Nessun'altra sessione qui.
        for session_id in cls.SEEDS:
            for variant in cls.VARIANTS:
                cls.runs[variant].append(run_variant(session_id, variant))

    def _outcomes(self, variant: str):
        return [outcome for _, _, outcome in self.runs[variant]]

    # ── premesse non vacue (P-4 (b)) ──

    def test_premise_mavericks_are_launched(self):
        """Premessa: gli AGM-65D sono lanciati in ogni variante che li usa (totale sui seed)."""
        for variant in ('land_tactical_on', 'naval_maverick_on'):
            with self.subTest(variant=variant):
                self.assertGreater(sum(_launched(o, MAVERICK) for o in self._outcomes(variant)), 0)

    def test_premise_kh59_are_launched(self):
        """Premessa: i Kh-59 sono lanciati in `land_cruise_on` (totale sui seed)."""
        self.assertGreater(sum(_launched(o, KH59) for o in self._outcomes('land_cruise_on')), 0)

    def test_premise_harpoons_are_launched(self):
        """Premessa: gli AGM-84A sono lanciati in `naval_on` (totale sui seed)."""
        self.assertGreater(sum(_launched(o, HARPOON) for o in self._outcomes('naval_on')), 0)

    # ── asserzioni (numerazione di prima; tolte la 2, 3, 5, 7, 10 e 13, che confrontavano o leggevano le varianti
    # `_off`: Proposta_BI_Pulizia_Interruttore.md) ──

    def test_land_tactical_on_the_tor_never_intercepts(self):
        """1. Il Tor (difesa terrestre) non ferma gli AGM-65D (classe 'tactical'), in ogni seed."""
        for seed, outcome in zip(self.SEEDS, self._outcomes('land_tactical_on')):
            with self.subTest(session=seed):
                self.assertEqual(_interceptions(outcome, TOR), 0)

    def test_land_cruise_on_the_buk_intercepts_the_kh59(self):
        """4. Il Buk ferma i Kh-59 (classe 'cruise', bersaglio di ogni difesa), in ogni seed."""
        for seed, outcome in zip(self.SEEDS, self._outcomes('land_cruise_on')):
            with self.subTest(session=seed):
                self.assertGreater(_interceptions(outcome, BUK), 0)

    def test_naval_on_the_ship_intercepts_the_harpoons(self):
        """6. La Rezky ferma gli AGM-84A (classe 'anti_ship', bersaglio navale), in ogni seed."""
        for seed, outcome in zip(self.SEEDS, self._outcomes('naval_on')):
            with self.subTest(session=seed):
                self.assertGreater(_interceptions(outcome, SHIP), 0)

    def test_naval_maverick_on_the_ship_never_intercepts(self):
        """8. La nave non ferma gli AGM-65D (Maverick fisso `ad_detectable` False, BI-6), in ogni seed."""
        for seed, outcome in zip(self.SEEDS, self._outcomes('naval_maverick_on')):
            with self.subTest(session=seed):
                self.assertEqual(_interceptions(outcome, SHIP), 0)

    def test_naval_maverick_on_hits_reach_the_ship(self):
        """9. Almeno un AGM-65D arriva al danno sulla nave (totale sui seed)."""
        hits = sum(1 for outcome in self._outcomes('naval_maverick_on') for e in outcome.damage_events
                   if e.target_id == SHIP and e.weapon == MAVERICK)
        self.assertGreater(hits, 0)

    def test_on_variants_with_excluded_shots_have_no_interception_event(self):
        """11. Nelle varianti in cui tutte le salve offensive hanno domini vuoti nessun InterceptionEvent (come S19AD
        `tor_rear`), per seed."""
        for variant in ('land_tactical_on', 'naval_maverick_on'):
            for seed, outcome in zip(self.SEEDS, self._outcomes(variant)):
                with self.subTest(variant=variant, session=seed):
                    self.assertEqual(outcome.interception_events, ())

    def test_runs_are_deterministic(self):
        """12. Determinismo: ogni variante di ogni seed, rieseguita, ripete la stessa storia. In un metodo di test,
        non in `setUpClass`: la fotografia esegue solo `setUpClass` e non deve vedere le repliche."""
        for index, seed in enumerate(self.SEEDS):
            for variant in self.VARIANTS:
                with self.subTest(variant=variant, session=seed):
                    _, _, replica = run_variant(seed, variant)
                    self.assertEqual(_events(replica), _events(self.runs[variant][index][2]))

class TestS35L1UnseenLauncher(F.LoggerSilencer, unittest.TestCase):
    """Regola L1 rivista con armi ammesse dalla BI (Proposta_BI_Pulizia_Interruttore.md): il lanciatore spara da
    dentro la zona dell'arma intercettrice, l'intercettore non lo ha rilevato (BLIND_FACTOR), quindi non e' un suo
    bersaglio immediato e i suoi colpi si intercettano. NON in `Scenario_Baseline` (la classe non e' in `UNITS`)."""

    SEEDS = SEEDS
    # geometria -> (intercettore, arma ammessa, zona L1 [m], x dell'intercettore)
    GEOMETRIES = {
        'naval_area_blind': (SHIP, HARPOON, AREA_ZONE_M, SHIP_X),
        'land_layered_blind': (BUK, KH59, LAYERED_ZONE_M, LAYERED_SAM_X),
    }

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.runs = {geometry: [] for geometry in cls.GEOMETRIES}

        for session_id in cls.SEEDS:
            cls.runs['naval_area_blind'].append(run_with_results(
                build_naval, session_id, HARPOON, ship_model=AREA_SHIP_MODEL, blind=True))
            cls.runs['land_layered_blind'].append(run_with_results(
                build_land_cruise, session_id, sam_model=LAYERED_SAM_MODEL, sam_x=LAYERED_SAM_X, blind=True))

    def test_premise_launches_from_inside_the_zone_by_unseen_launchers(self):
        """Premessa, per seed: gli attaccanti lanciano l'arma ammessa, ogni lancio parte da dentro la zona L1
        dell'intercettore (distanza orizzontale all'istante del lancio), e l'intercettore non rileva mai i lanciatori."""
        for geometry, (interceptor, weapon, zone, x) in self.GEOMETRIES.items():
            for seed, ((_, attackers, _), results) in zip(self.SEEDS, self.runs[geometry]):
                with self.subTest(geometry=geometry, session=seed):
                    salvos = [s for r in results for s in r.salvos
                              if s.shooter_id in attackers.assets and s.spec.weapon == weapon]
                    self.assertTrue(salvos)

                    for salvo in salvos:
                        aircraft = attackers.assets[salvo.shooter_id]
                        launch_x = float(aircraft.position.x) + aircraft.speed['nominal'] * salvo.t_launch
                        distance = ((launch_x - x) ** 2 + float(aircraft.position.y) ** 2) ** 0.5
                        self.assertLess(distance, zone)

                    self.assertFalse(any(d.detected for r in results for d in r.detections
                                         if d.observer_id == interceptor and d.target_id in attackers.assets))

    def test_the_interceptor_stops_rounds_of_launchers_it_had_not_seen(self):
        """Per seed: l'intercettore ferma colpi, e ogni sua intercettazione contiene una salva dell'arma ammessa di un
        attaccante (lanciatore dentro la zona, non rilevato: non e' un bersaglio immediato)."""
        for geometry, (interceptor, weapon, _, _) in self.GEOMETRIES.items():
            for seed, ((_, attackers, outcome), results) in zip(self.SEEDS, self.runs[geometry]):
                with self.subTest(geometry=geometry, session=seed):
                    self.assertGreater(_interceptions(outcome, interceptor), 0)

                    for result in results:
                        salvo_of = {s.salvo_id: s for s in result.salvos}

                        for event in result.interception_events:
                            if event.asset_id == interceptor:
                                self.assertTrue(any(salvo_of[i].shooter_id in attackers.assets
                                                    and salvo_of[i].spec.weapon == weapon
                                                    for i in event.salvo_ids if i in salvo_of))


if __name__ == '__main__':
    unittest.main()
