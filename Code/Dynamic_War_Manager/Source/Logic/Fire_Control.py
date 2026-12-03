"""Fire control dai registri d'arma — **con che cosa spara un tiratore contro un bersaglio**.

Passo B2 del motore di sessioni virtuali (v. [[project_virtual_session_engine_design]] e la
proposta B1 `Analysis/Document/Proposta_Efficacia_Antiaerea.md`, approvata dall'utente il
2026-09-24). Il risolutore d'ingaggio (`Logic/Engagement_Resolver.py`) riceve la dottrina
di fuoco come funzione iniettata `fire_control(shooter, target) -> ShotSpec | Sequence[ShotSpec]
| None`; fino a qui l'unica implementazione era la tabella a ruoli di test
(`Test/Scenario_Fixtures.py`). Questo modulo ne fornisce una che legge i registri veri:

    fire_control = make_registry_fire_control()
    run_session(order, forces_a, forces_b, fire_control, ...)   # rotte dalle missioni di `order`

Dal 2026-09-26 (proposta A, `Analysis/Document/Proposta_Munizioni_Compatibili_e_Rotte_Attacco.md`)
la fire control restituisce TUTTE le armi adatte, come tupla di `ShotSpec` in ordine di
preferenza (v. "Scelta"): il risolutore spara con la prima che ha ancora scorta per arma
(`Mobile.stores`). Una `ShotSpec` singola resta un valore valido del contratto (sequenza di
un elemento), quindi le fire control a tabella non cambiano.

## La catena, per ogni coppia (tiratore, bersaglio)

1. **Armi candidate del tiratore.**
   * `Vehicle`: `Vehicle_Data._registry[model].weapons` -> `GROUND_WEAPONS`;
   * `Ship`: `Ship_Data._registry[model].weapons` -> `SHIP_WEAPONS`;
   * `Aircraft`: i piloni del loadout ASSEGNATO (`Aircraft.assigned_loadout` ->
     `AIRCRAFT_LOADOUTS[model][loadout]['stores']['pylons']`) -> `AIR_WEAPONS`, piu' il
     cannone di bordo (decisione A2, 2026-09-26): il campo `gun` di `Aircraft_Data` ->
     `AIR_WEAPONS` ('CANNONS'/'MACHINE_GUNS'), candidato se il loadout gli assegna colpi
     (`stores['gun_rounds']` > 0, ripartiti da `get_aircraft_gun_rounds`). Arma candidata
     generica: la fire control dei registri non filtra per tipo di missione; lo fa l'involucro
     `restrict_by_policy` (F7a, v. "Politica d'armi per tipo di missione"). Senza loadout
     assegnato l'aereo non ha armi candidate.
   * qualunque altro asset (`Structure`, ...): nessuna arma, quindi None.
2. **Chiave del bersaglio** (classe, dimensione):
   * aereo in volo: la sottoclasse di `Context.get_air_target_class` (dalla category del
     modello piu' i campi `ground_fire_armored`/`air_target_class` del registro) e, se
     l'arma non ha quella riga, il fallback `'Aircraft'` (che e' anche l'unica riga delle
     tabelle aria-aria);
   * aereo A TERRA (F4c, keyword `target_grounded=True` passata dal risolutore, v. "Aerei a
     terra" sotto): bersaglio di superficie, con la classificazione esistente di un aereo
     parcheggiato (`parked_target_class`);
   * ogni altro bersaglio: `get_weapon_target_class(get_target_classification(asset_type))`,
     la stessa catena degli scorer di pianificazione. Nessuna classificazione -> None;
   * dimensione: `Context.classify_asset_dimension`; se non determinabile,
     FALLBACK_DIMENSION.
3. **Filtro di adeguatezza.**
   * bersaglio aereo: l'arma deve avere una riga aerea nel proprio template (le righe aeree
     sono state aggiunte SOLO ai template delle armi che possono colpire aerei: e' il
     template stesso a dire se l'arma e' antiaerea). Un cannone da carro o un ATGM non ha
     righe aeree e non e' mai candidato contro un aereo;
   * bersaglio di superficie: l'arma deve avere almeno un task che NON sia puramente
     antiaereo (AIR_ONLY_TASKS). Un SAM (task ['Anti_Air']) o un AAM (['A2A']) non spara
     mai a un bersaglio di superficie, anche se il suo template ha righe terrestri
     (quelle dei SAM sono dichiarate "inutili" nei registri). E' lo stesso discriminante
     di `Mobile.combat_range` (task Anti_Air), rilassato per le armi a doppio impiego: un
     cannone navale da 76 mm (Anti_Air + Anti_Ship) o un cannone AA (Anti_Air +
     Infantry_Support) puo' sparare anche a superficie, mentre `combat_range` li esclude.
   * Pk = accuracy x destroy_capacity > 0.
4. **Filtro di quota** (solo bersagli aerei, v. "Quota" sotto).
5. **Ordine di preferenza (decisione A5, 2026-09-26: compromesso Pk/costo).** Tutte le
   armi adatte, ordinate per punteggio decrescente (v. `preference_score`):

       punteggio = Pk / costo ** WEAPON_COST_EXPONENT     (Pk = accuracy x destroy_capacity)

   se TUTTE le armi adatte hanno un `cost` positivo nel registro; altrimenti la sola Pk
   (criterio precedente). A parita' di punteggio: Pk maggiore, poi nome del modello, poi
   tipo (deterministico). I valori sono letti GREZZI da `efficiency[classe][dimensione]`:
   mai gli scorer (`calc_weapon_efficiency` usa il modulo `random` globale e romperebbe il
   determinismo di sessione).

## Quota

La quota corrente di un asset e' `asset.position.z` [m] (Point3D): e' la stessa che usano
`Mobile.air_defense_volume` (base del cilindro = z del tiratore + min_altitude) e le rotte
aeree degli scenari (waypoint alla quota di volo). Il motore NON aggiorna `position`
durante la sessione (le rotte sono consumate dal Contact_Scheduler, non scritte
sull'asset): la quota letta e' quindi quella di partenza, che per un aereo in rotta a quota
costante coincide con la quota di volo. Unita' dei registri, verificate:

* Ground_Weapon_Data e Ship_Weapon_Data: `min_altitude`/`max_altitude` in METRI, relativi
  al tiratore (stessa convenzione di `air_defense_volume`): il filtro confronta
  `target.z - shooter.z`;
* Aircraft_Weapon_Data: `max_height` in KM, quota assoluta: il filtro confronta
  `target.z` con `max_height x 1000`;
* armi senza dati di quota (CIWS, cannoni navali, autocannoni, HMG; armi di bordo senza
  `max_height`): la quota relativa non puo' superare la portata dell'arma (di tiro diretto
  per le armi terrestri). E' un limite
  geometrico derivato dal registro (una traiettoria non sale oltre la propria portata),
  non una costante stimata.

Se la posizione del tiratore o del bersaglio non e' disponibile il filtro NON viene
applicato (dichiarato: meglio un'arma forse fuori inviluppo che un asset reso inerme per
mancanza di dato, stessa politica "None = non modellato" di munizioni e carburante).

Il "la quota letta e' quindi quella di partenza" resta vero a VA SPENTO. Con
`VA_ENGAGEMENT_ALTITUDE_BAND` acceso (default dal 2026-12-03, prima spento: Proposta_VA_Accensione.md)
il risolutore passa le quote all'istante della decisione
(`altitudes`), e copia nella `ShotSpec` la fascia (armi di superficie) o il tetto (armi d'aereo)
che verifica poi nel tempo (`Engagement_Resolver.engagement_intervals`).

## Aerei a terra (F4c, decisione dell'utente 2026-10-11)

Un aereo senza missione e' a terra: un bersaglio di SUPERFICIE passivo (v.
`Mission_Adapter.continuous_posture`). Il risolutore lo dice alla fire control con la keyword
facoltativa `target_grounded=True` (estensione del protocollo rilevata per introspezione,
`Engagement_Resolver.accepts_target_grounded`; per ogni altro bersaglio la chiamata resta
`(shooter, target)`). La chiave del bersaglio diventa quella di superficie di un aereo
PARCHEGGIATO, gia' presente nelle tabelle del progetto: `Context.Parked_Asset_Type` (gli aerei
parcheggiati di una base, `BLOCK_INFRASTRUCTURE_ASSET['Military']['Airbase']`) classificati da
`get_target_classification` -> 'Soft' (v. `parked_target_class`; nessuna classe e nessuna
costante nuove). Conseguenze, tutte dalla catena esistente:
  * SAM e AAM (task solo antiaerei) non sono mai candidati: filtro di superficie;
  * bombe, razzi, cannoni e missili aria-suolo si', con la riga 'Soft' del loro template;
  * nessun filtro di quota (bersaglio di superficie); per un tiratore aereo la gittata delle
    bombe usa la quota REALE del bersaglio (`position.z`), come per ogni bersaglio di superficie;
  * la dimensione resta quella della cellula (`classify_asset_dimension`).

## Campi derivati della ShotSpec (costanti STIMATE, dichiarate qui sotto)

* `weapon`: nome del modello d'arma.
* `max_range` [m] (controllo di portata del risolutore, 2026-09-24): la portata del
  registro convertita in metri (Ground in m, Ship e Air in km). Contro un bersaglio aereo,
  per le armi terrestri, la portata di tiro DIRETTO (`range['direct']`), non quella
  indiretta; contro la superficie la maggiore delle due. None quando il registro non
  dichiara una portata: per quell'arma nessun vincolo di portata, dichiarato.
* Bombe (decisione B6, 2026-09-27, Proposta B): `max_range` = gittata OBLIQUA al rilascio
  e `time_of_flight` = tempo di caduta, da `Logic/Weapon_Delivery.bomb_engagement_estimate`
  (la stessa balistica del pianificatore d'attacco: una fisica, due esecutori), con quota =
  z del tiratore - z del bersaglio e velocita' = `attack.speed` del loadout assegnato.
  Rilascio livellato; quota e velocita' fuori dalla finestra di rilascio dell'arma sono
  portate al valore ammesso piu' vicino (come fa l'IA di DCS). La gittata obliqua e' quella
  giusta per la SFERA di portata del risolutore: con un rilascio livellato l'ingresso nella
  sfera coincide col punto di sgancio. Senza posizioni o senza dati `release`
  resta il comportamento precedente: `max_range` None e DEFAULT_TIME_OF_FLIGHT_S.
  Limite: la sfera non ha distanza minima (un aereo gia' sopra il bersaglio sgancia).
* `interceptable`: True per missili (SAM, AAM, ASM, ATGM) e bombe guidate
  (`type == 'Guided bombs'`); False per proiettili, razzi non guidati, bombe a caduta
  libera e siluri (le difese di salva sono SAM/cannoni AA, che non intercettano un siluro).
* `intercept_domains` (Proposta_Bersagli_Intercettabili_Difesa_Aerea.md, regola dell'utente del
  2026-11-07): i domini di difesa aerea ('land' | 'naval') che possono considerare il colpo un
  BERSAGLIO, dalla classe di munizione dell'arma e dal flag `ad_detectable` del registro (v.
  `munition_class`, `intercept_domains_for`, `AD_TARGET_DOMAINS`). Sempre valorizzato (e' un dato
  dell'arma, come `interceptable`); lo legge il risolutore (regola BI, `Engagement_Resolver`).
* `time_of_flight`: ENGAGEMENT_RANGE_FRACTION x max_range / velocita' dell'arma quando il
  registro da' entrambe, altrimenti DEFAULT_TIME_OF_FLIGHT_S per categoria. La distanza
  vera di tiro non e' nota alla fire control (la calcola il risolutore, dopo).
* `rounds` / `cycle_time`: per le armi a tiro rapido (fire_rate >=
  AUTOMATIC_FIRE_RATE_RPM) un colpo della ShotSpec e' una RAFFICA (le righe dei template
  dei cannoni AA/CIWS/HMG sono per raffica) e `cycle_time` = GUN_BURST_ROUNDS x 60 /
  fire_rate; per le armi a tiro singolo (cannoni da carro, artiglieria, cannoni navali
  lenti) un colpo e' un proietto e `cycle_time` = 60 / fire_rate. Per missili, bombe,
  razzi e siluri `rounds` = SALVO_ROUNDS per categoria e `cycle_time` None (intervallo
  del profilo di reazione).
* `stock_per_round` (decisione A3, 2026-09-26): unita' di scorta consumate da un colpo
  della salva. GUN_BURST_ROUNDS per le armi a tiro rapido (un colpo e' una raffica: uno
  Shilka con 2000 colpi spara 40 raffiche, non 2000), 1 per tutte le altre. Un cannone
  senza `fire_rate` nel registro resta a 1 (non si sa se spari a raffiche).

## Politica d'armi per tipo di missione (F7a, decisioni dell'utente del 2026-10-18)

`Analysis/Document/Proposta_F7_Bersagli_Filtro_Armi.md` §2.4 e §5. Strato W delle regole d'ingaggio di
missione: `restrict_by_policy(fire_control, policy_of)` e' un involucro PURO attorno a una fire control
(quella dei registri o una a tabella) che, per i soli tiratori con una `WeaponPolicy` (asset di missioni
aeree, `Mission_Adapter.weapon_policies`), toglie le opzioni che il tipo di missione non ammette contro la
CLASSE del bersaglio (`target_class`: aereo, difesa aerea, nave, altra superficie). La tabella e'
`Context.MISSION_WEAPON_POLICY` (scelta di progetto, non un dato tarato); il confronto e' sui TASK del
registro d'arma (`weapon_tasks`). Politica del lancio: un'arma assente dai registri (`test:*`) non ha vincoli
(stessa politica "non modellato = nessun vincolo" di munizioni e carburante); l'autodifesa aria-aria dei
tipi aria-suolo vale solo se il loadout dichiara `self_escort_capability`. Il resto (bersaglio designato,
ROE, armi designate) e' lo strato T nel risolutore (`Engagement_Resolver.TargetRules`).

## Arma per il fuoco su posizione (F7b, decisione 15 dell'utente del 2026-10-20)

Il fuoco su posizione (`Logic/Area_Fire`, azione `Fire_At_Point`) non passa dalla fire control iniettata nel risolutore
(nessun bersaglio rilevato): usa le due funzioni di questa sezione, che leggono gli stessi registri.
  * `area_fire_weapon(shooter, distance_m, weapon=None, stock_of=None)` -> `AreaWeapon`: solo `Vehicle` e `Ship`; fra le
    armi candidate (stesso ordine di `_candidate_weapons`) di kind diverso da `missile` quella DICHIARATA, altrimenti la
    prima con un task in `AREA_FIRE_TASKS` (Artillery, Naval_Gunfire_Support, Land_Attack), con la portata che copre la
    distanza (la maggiore fra tiro diretto e indiretto) e, se `stock_of` e' dato, con scorta per un colpo;
    `time_of_flight` e `stock_per_round` con le formule di `shot_spec_for`;
  * `area_fire_pk(weapon, target, grounded=False)`: la `destroy_capacity` della riga del template per la classe del
    bersaglio (`target_key`, `_cell`); None per un bersaglio non classificabile, con Pk nulla o un aereo IN VOLO.

## Memoizzazione

La scelta e' una funzione PURA di (tiratore: classe, modello, loadout; bersaglio: chiave,
dimensione; quote — per i tiratori aerei anche contro bersagli di superficie, perche' la
gittata delle bombe dipende dalla quota di sgancio). Ogni fire control creata da `make_registry_fire_control` ha una propria
cache per quella chiave: nessuno stato che dipenda dall'ordine delle chiamate, quindi il
determinismo non cambia (due run con lo stesso seed restano identiche, cache calda o
fredda). Le armi candidate sono memoizzate per (classe, modello, loadout).

## Cosa NON fa

- Non modula la Pk con la posizione nell'inviluppo (distanza, aspetto): valori di template.
- Non conta le munizioni: e' pura, e la scorta per arma la legge il risolutore (v. sopra).
  L'ordine di preferenza non dipende dalla scorta residua ne' dalla missione: il filtro per
  tipo di missione (A4) e' dalla F7a l'involucro `restrict_by_policy`, che non cambia l'ordine.
- Non modella il cannone degli aerei senza campo `gun` in Aircraft_Data (nessun cannone
  interno, o cannone non ancora nel registro: v. quel campo).
- Non distingue stealth, contromisure o ECM (materia del rilevamento).
- Nessun componente LLM, in nessuna forma; nessun uso del modulo `random`.
"""

import dataclasses
from collections import abc
from types import MappingProxyType
from typing import Callable, Dict, FrozenSet, List, Mapping, Optional, Tuple

from Code.Dynamic_War_Manager.Source.Asset.Aircraft_Data import Aircraft_Data, get_aircraft_gun_rounds
from Code.Dynamic_War_Manager.Source.Asset.Aircraft_Loadouts import AIRCRAFT_LOADOUTS
from Code.Dynamic_War_Manager.Source.Asset.Aircraft_Weapon_Data import AIR_WEAPONS
from Code.Dynamic_War_Manager.Source.Asset.Ground_Weapon_Data import GROUND_WEAPONS
from Code.Dynamic_War_Manager.Source.Asset.Ship_Data import Ship_Data
from Code.Dynamic_War_Manager.Source.Asset.Ship_Weapon_Data import SHIP_WEAPONS
from Code.Dynamic_War_Manager.Source.Asset.Vehicle_Data import Vehicle_Data
from Code.Dynamic_War_Manager.Source.Context import Context
from Code.Dynamic_War_Manager.Source.Logic import Engagement_Resolver as ER
from Code.Dynamic_War_Manager.Source.Logic.Engagement_Resolver import ShotSpec
from Code.Dynamic_War_Manager.Source.Logic.Weapon_Delivery import bomb_engagement_estimate
from Code.Dynamic_War_Manager.Source.Utility.LoggerClass import Logger


logger = Logger(module_name=__name__, class_name='Fire_Control').logger


# ── COSTANTI ──────────────────────────────────────────────────────────────────

# Task puramente antiaerei: un'arma i cui task sono TUTTI qui non spara a superficie.
# 'A2A' e' il task degli AAM di Aircraft_Weapon_Data; gli altri quelli di Ground/Ship.
AIR_ONLY_TASKS = frozenset({'Anti_Air', 'Anti_Missile', 'Anti_Ballistic', 'A2A'})

# Dimensione usata quando classify_asset_dimension non sa classificare il bersaglio
# (caratteristiche fisiche mancanti, Structure senza categoria). STIMA: la classe centrale,
# che nei template ha valori intermedi fra big e small.
FALLBACK_DIMENSION = 'med'

# Frazione della portata massima a cui si assume avvenga l'ingaggio, per il tempo di volo.
# STIMA non tarata: la fire control non conosce la distanza reale di tiro.
ENGAGEMENT_RANGE_FRACTION = 0.5

# Tempo di volo [s] quando il registro non da' portata e velocita'. STIME non tarate,
# ordine di grandezza: missile a meta' portata (~10-20 s), proietto d'arma automatica
# (~1-3 s), razzo d'artiglieria (~20-40 s), bomba sganciata da quota media (~20-30 s),
# siluro a ~40 kt su ~6 km (~300 s).
DEFAULT_TIME_OF_FLIGHT_S = {'missile': 15.0, 'gun': 2.0, 'rocket': 20.0, 'bomb': 25.0, 'torpedo': 300.0}

# Colpi per salva per le armi non a tiro rapido. STIME non tarate: 2 missili (dottrina
# "shoot-shoot" dei SAM e lancio doppio degli AAM a lungo raggio), 2 bombe, 4 razzi (una
# frazione di un lanciatore/pod), 1 siluro; per i cannoni un colpo = un proietto o una
# raffica (v. docstring).
SALVO_ROUNDS = {'missile': 2, 'bomb': 2, 'rocket': 4, 'torpedo': 1, 'gun': 1}

# Soglia [colpi/min] oltre la quale un'arma e' a tiro rapido e un colpo della ShotSpec e'
# una raffica. STIMA: separa i cannoni AA/autocannoni/mitragliatrici (>= 240 colpi/min) dai
# cannoni da carro, artiglieria e cannoni navali (<= 120 colpi/min).
AUTOMATIC_FIRE_RATE_RPM = 200.0

# Colpi di una raffica di un'arma a tiro rapido, per il cycle_time. STIMA non tarata, dello
# stesso ordine di ROUNDS_PER_GUN_INTERCEPT di Mobile (100) ma per un tiro offensivo
# (raffiche piu' brevi): 2A38M a 5000 colpi/min -> 0.6 s, S-68 a 240 -> 12.5 s.
GUN_BURST_ROUNDS = 50

# Esponente del costo nel punteggio di preferenza (decisione A5, 2026-09-26: "compromesso
# Pk/costo", confermato dall'utente solo come PRINCIPIO; la formula e' un primo criterio
# dichiarato, NON tarato):
#
#     punteggio = Pk / costo ** WEAPON_COST_EXPONENT
#
# E' l'unica manopola di ricalibrazione: 0 = sola Pk (criterio precedente), 1 = Pk per
# unita' di costo (efficienza economica pura: un'arma che costa il doppio deve avere Pk
# doppia per essere preferita). 0.5 (STIMA) sta nel mezzo: un'arma che costa 4 volte tanto
# deve avere Pk doppia. Motivo del compromesso: con scorte per arma finite la massima Pk
# spende i missili migliori su bersagli leggeri; la pura efficienza economica, all'opposto,
# preferirebbe sempre la bomba da 3 contro il missile da 100 anche quando la bomba ha Pk
# molto minore. Il punteggio e' invariante per l'unita' del costo (un fattore di scala
# comune non cambia l'ordine), quindi non serve normalizzare i `cost` dei registri, che
# non dichiarano l'unita' (plausibilmente migliaia di USD).
#
# Applicato SOLO se tutte le armi adatte della coppia hanno un `cost` > 0: oggi lo hanno
# tutte le armi di Aircraft_Weapon_Data, mentre in Ground_Weapon_Data un solo modello su
# ~110 ha il costo (2A46M) e Ship_Weapon_Data nessuno. Con un costo mancante il confronto
# non e' possibile e si ripiega sulla sola Pk (nessun costo inventato): veicoli e navi
# conservano quindi l'ordine di prima finche' i registri non avranno i costi.
WEAPON_COST_EXPONENT = 0.5

# Velocita' del suono al livello del mare [m/s], per i max_speed in Mach degli AAM di
# Aircraft_Weapon_Data (gli ASM lo danno in m/s; atmosfera standard ISA a 15 °C: e' una
# definizione, non una stima).
SPEED_OF_SOUND_MS = 340.3

# Nodo -> m/s (definizione): la velocita' dei siluri di Ship_Weapon_Data e' in nodi.
KNOT_MS = 1852.0 / 3600.0

# Regola dell'utente del 2026-11-07 (Proposta_Bersagli_Intercettabili_Difesa_Aerea.md): domini di difesa aerea che
# possono considerare un colpo un BERSAGLIO, per classe di munizione. 'land' = intercettore non navale, 'naval' =
# nave. Le classi 'anti_ship', 'arm', 'tactical' sono ammesse dai navali solo se il missile e' `ad_detectable`.
# Il criterio di dimensione vale SOLO per i navali (decisione BI-12 (a), scelta di progetto [S]): per le difese
# terrestri contano solo le classi 'cruise' e 'ballistic' (Kh-29/Kh-58 mai bersagli dei terrestri).
AD_LAND, AD_NAVAL = 'land', 'naval'
AD_TARGET_DOMAINS = {'ballistic': {AD_LAND, AD_NAVAL}, 'cruise': {AD_LAND, AD_NAVAL}}
AD_SIZE_GATED_NAVAL = frozenset({'anti_ship', 'arm', 'tactical'})
# Default di `ad_detectable` quando il registro non lo dichiara (STIMA [S], BI-7).
AD_DETECTABLE_DEFAULT = {'cruise': True, 'ballistic': True, 'anti_ship': True, 'arm': False, 'tactical': False}

# Aerei a terra (F4c): tipo d'aereo (Context.Air_Asset_Type) -> tipo PARCHEGGIATO corrispondente
# (Context.Parked_Asset_Type), la classificazione gia' esistente degli aerei sul piazzale di una
# base. Corrispondenza per ruolo della cellula, nessuna classe nuova: attacker, AWACS e ricognitori
# non hanno un tipo parcheggiato proprio e prendono il piu' vicino (cacciabombardiere, trasporto).
PARKED_TYPE_BY_AIR_TYPE: Dict[str, str] = {
    Context.Air_Asset_Type.FIGHTER.value: Context.Parked_Asset_Type.Aircraft_Fighter.value,
    Context.Air_Asset_Type.FIGHTER_BOMBER.value: Context.Parked_Asset_Type.Aircraft_Fighter_Bomber.value,
    Context.Air_Asset_Type.ATTACKER.value: Context.Parked_Asset_Type.Aircraft_Fighter_Bomber.value,
    Context.Air_Asset_Type.BOMBER.value: Context.Parked_Asset_Type.Aircraft_Bomber.value,
    Context.Air_Asset_Type.HEAVY_BOMBER.value: Context.Parked_Asset_Type.Aircraft_Bomber.value,
    Context.Air_Asset_Type.AWACS.value: Context.Parked_Asset_Type.Transport_Aircraft_Big.value,
    Context.Air_Asset_Type.RECON.value: Context.Parked_Asset_Type.Transport_Aircraft.value,
    Context.Air_Asset_Type.TRANSPORT.value: Context.Parked_Asset_Type.Transport_Aircraft.value,
    Context.Air_Asset_Type.HELICOPTER.value: Context.Parked_Asset_Type.Helicopter.value,
}
# Tipo parcheggiato per un aereo di tipo sconosciuto (v. parked_target_class).
PARKED_FALLBACK_TYPE = Context.Parked_Asset_Type.Aircraft_Fighter.value

# Categoria balistica di ogni tipo d'arma dei registri, per dominio del tiratore.
_KIND_BY_TYPE = {
    'ground': {'MISSILES': 'missile', 'ROCKETS': 'rocket', 'AA_CANNONS': 'gun', 'AUTO_CANNONS': 'gun',
               'CANNONS': 'gun', 'ARTILLERY': 'gun', 'MORTARS': 'gun', 'MACHINE_GUNS': 'gun',
               'GRENADE_LAUNCHERS': 'gun'},
    'ship': {'MISSILES_SAM': 'missile', 'MISSILES_ASM': 'missile', 'MISSILES_TORPEDO': 'torpedo',
             'GUNS': 'gun', 'CIWS': 'gun'},
    'air': {'MISSILES_AAM': 'missile', 'MISSILES_ASM': 'missile', 'BOMBS': 'bomb', 'ROCKETS': 'rocket',
            'CANNONS': 'gun', 'MACHINE_GUNS': 'gun'},
}

# Registro d'arma per DOMINIO DI MISSIONE ('air' | 'ground' | 'sea', `Context.MILITARY_FORCES`): lo
# stesso che `_candidate_weapons` legge per Aircraft, Vehicle e Ship.
_REGISTRY_BY_MISSION_DOMAIN = {'air': AIR_WEAPONS, 'ground': GROUND_WEAPONS, 'sea': SHIP_WEAPONS}


def weapon_category(domain: str, model: Optional[str]) -> Optional[str]:
    """Categoria d'arma del registro del dominio (chiave di primo livello, es. 'MISSILES_AAM',
    'CANNONS') che contiene il modello `model`, o None se il modello non e' nel registro.

    E' la stessa categoria (`_Weapon.weapon_type`) con cui la fire control dai registri seleziona le
    armi; serve al criterio winchester dei criteri di fine missione (F6-B1, `EndCriteria.winchester`).
    Nei registri attuali nessun modello compare in due categorie dello stesso dominio; se accadesse,
    vale la prima nell'ordine del registro (lo stesso criterio di `_candidate_weapons`).
    """
    registry = _REGISTRY_BY_MISSION_DOMAIN.get(domain)

    if registry is None or not isinstance(model, str):
        return None

    for category, models in registry.items():
        if isinstance(models, dict) and model in models:
            return category

    return None


def weapon_tasks(domain: str, model: Optional[str]) -> Optional[FrozenSet[str]]:
    """Task del modello d'arma nel registro del dominio ('air' | 'ground' | 'sea'), con la stessa ricerca di
    `weapon_category`; None se il modello non e' a registro (arma non modellata, es. `test:*`).

    Un modello a registro senza elenco `task` valido ha l'insieme vuoto (nessun task dichiarato).
    """
    category = weapon_category(domain, model)

    if category is None:
        return None

    tasks = _REGISTRY_BY_MISSION_DOMAIN[domain][category][model].get('task')
    return frozenset(tasks) if isinstance(tasks, (list, tuple, set, frozenset)) else frozenset()


# ── ARMI CANDIDATE ────────────────────────────────────────────────────────────

class _Weapon:
    """Un'arma candidata: dati del registro gia' normalizzati in unita' SI."""

    __slots__ = ('model', 'weapon_type', 'domain', 'kind', 'data', 'range_m', 'air_range_m', 'speed_ms',
                 'fire_rate', 'min_alt', 'max_alt', 'max_height_m', 'tasks', 'cost')

    def __init__(self, model: str, weapon_type: str, domain: str, data: Dict):
        self.model = model
        self.weapon_type = weapon_type
        self.domain = domain
        self.kind = _KIND_BY_TYPE[domain].get(weapon_type, 'gun')
        self.data = data
        self.range_m = _range_m(domain, data)
        self.air_range_m = _air_range_m(domain, data, self.range_m)
        self.speed_ms = _speed_ms(domain, weapon_type, data)
        self.fire_rate = _positive(data.get('fire_rate'))
        self.min_alt = _number(data.get('min_altitude'))
        self.max_alt = _number(data.get('max_altitude'))
        max_height = _positive(data.get('max_height'))
        self.max_height_m = max_height * 1000.0 if max_height is not None else None  # km -> m
        tasks = data.get('task')
        self.tasks = frozenset(tasks) if isinstance(tasks, (list, tuple, set, frozenset)) else None
        self.cost = _positive(data.get('cost'))   # unita' del registro; None se assente

    @property
    def efficiency(self) -> Dict:
        efficiency = self.data.get('efficiency')
        return efficiency if isinstance(efficiency, dict) else {}


def _number(value) -> Optional[float]:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def _positive(value) -> Optional[float]:
    value = _number(value)
    return value if value is not None and value > 0 else None


def _range_m(domain: str, data: Dict) -> Optional[float]:
    """Portata massima [m]: Ground in metri (dict direct/indirect o numero), Ship e Air in km."""
    raw = data.get('range')

    if isinstance(raw, dict):
        values = [v for v in (_number(raw.get('direct')), _number(raw.get('indirect'))) if v is not None]
        value = max(values) if values else None
    else:
        value = _number(raw)

    if value is None or value <= 0:
        return None

    return value if domain == 'ground' else value * 1000.0


def _air_range_m(domain: str, data: Dict, range_m: Optional[float]) -> Optional[float]:
    """Portata [m] contro bersagli aerei: per Ground la portata di tiro DIRETTO se c'e'
    (un cannone AA S-68 ha 'indirect' 12 km per il tiro contro superficie, ma ingaggia un
    aereo a vista entro 'direct' 4 km); per Ship/Air l'unica portata del registro."""
    raw = data.get('range')

    if domain == 'ground' and isinstance(raw, dict):
        direct = _positive(raw.get('direct'))

        if direct is not None:
            return direct

    return range_m


def _speed_ms(domain: str, weapon_type: str, data: Dict) -> Optional[float]:
    """Velocita' dell'arma/proietto [m/s], nelle unita' di ogni registro (v. commenti costanti)."""
    if domain == 'ship' and weapon_type == 'MISSILES_TORPEDO':
        speed = _positive(data.get('speed'))
        return speed * KNOT_MS if speed is not None else None

    speed = _positive(data.get('speed')) or _positive(data.get('muzzle_speed'))

    if speed is None and domain == 'air':
        # Unita' di `max_speed` in Aircraft_Weapon_Data (v. WEAPON_PARAM di quel modulo):
        # Mach per gli AAM, m/s per gli ASM (AGM-65D: 320).
        max_speed = _positive(data.get('max_speed'))

        if max_speed is not None:
            speed = max_speed * SPEED_OF_SOUND_MS if weapon_type == 'MISSILES_AAM' else max_speed

    return speed


def _shooter_key(shooter) -> Optional[Tuple[str, str, Optional[str]]]:
    """(classe, modello, loadout) del tiratore, o None se non ha un modello."""
    model = getattr(shooter, '_model', None)

    if not isinstance(model, str):
        return None

    class_name = type(shooter).__name__
    loadout = getattr(shooter, 'assigned_loadout', None) if class_name == 'Aircraft' else None
    return class_name, model, loadout


def _candidate_weapons(shooter_key: Tuple[str, str, Optional[str]]) -> Tuple[_Weapon, ...]:
    """Armi candidate di un tiratore, in ordine deterministico (tipo, modello)."""
    class_name, model, loadout = shooter_key
    weapons: List[_Weapon] = []

    if class_name == 'Aircraft':
        stores = (AIRCRAFT_LOADOUTS.get(model, {}).get(loadout) or {}).get('stores') if loadout else None
        pylons = (stores or {}).get('pylons') or {}
        seen = set()

        for item in pylons.values():
            if not isinstance(item, (list, tuple)) or len(item) < 2 or not isinstance(item[0], str):
                continue

            name = item[0]

            if name in seen:
                continue

            for weapon_type, db in AIR_WEAPONS.items():
                if name in db:
                    weapons.append(_Weapon(name, weapon_type, 'air', db[name]))
                    seen.add(name)
                    break  # serbatoi e pod non sono in AIR_WEAPONS: saltati

        # Cannone di bordo (A2): candidato solo con colpi nel loadout, la stessa voce di
        # scorta di Aircraft.stores_from_registry (v. get_aircraft_gun_rounds).
        for name in get_aircraft_gun_rounds(model, (stores or {}).get('gun_rounds')):
            if name in seen:
                continue

            for weapon_type, db in AIR_WEAPONS.items():
                if name in db:
                    weapons.append(_Weapon(name, weapon_type, 'air', db[name]))
                    seen.add(name)
                    break

    else:
        if class_name == 'Ship':
            record, db_root, domain = Ship_Data._registry.get(model), SHIP_WEAPONS, 'ship'
        elif class_name == 'Vehicle':
            record, db_root, domain = Vehicle_Data._registry.get(model), GROUND_WEAPONS, 'ground'
        else:
            return ()

        registry_weapons = getattr(record, 'weapons', None)

        if not isinstance(registry_weapons, dict):
            return ()

        for weapon_type, weapon_list in registry_weapons.items():
            db = db_root.get(weapon_type, {})

            for item in weapon_list or []:
                if not isinstance(item, (list, tuple)) or not item or not isinstance(item[0], str):
                    continue

                data = db.get(item[0])

                if isinstance(data, dict):
                    weapons.append(_Weapon(item[0], weapon_type, domain, data))

    weapons.sort(key=lambda w: (w.weapon_type, w.model))
    return tuple(weapons)


# ── CHIAVE DEL BERSAGLIO ──────────────────────────────────────────────────────

def air_target_class_of(target) -> str:
    """Classe di bersaglio aereo (Context.AIR_TARGET_CLASSES) di un Aircraft in volo.

    Dal registro del modello (category + ground_fire_armored + air_target_class); senza
    record, dal solo `asset_type` dell'istanza (ruolo), senza flag ne' override.
    """
    record = Aircraft_Data._registry.get(getattr(target, '_model', None))

    if record is None:
        return Context.get_air_target_class(getattr(target, 'asset_type', None))

    return Context.get_air_target_class(record.category,
                                        armored=bool(getattr(record, 'ground_fire_armored', False)),
                                        override=getattr(record, 'air_target_class', None))


def parked_target_class(target) -> str:
    """Classe d'efficacia (di superficie) di un aereo A TERRA (F4c, v. "Aerei a terra").

    Il tipo d'aereo (`asset_type`, `Context.Air_Asset_Type`) e' tradotto nel tipo parcheggiato
    corrispondente (`PARKED_TYPE_BY_AIR_TYPE`), poi nella classificazione esistente
    (`get_target_classification` -> `get_weapon_target_class`). Un tipo sconosciuto ripiega su
    `PARKED_FALLBACK_TYPE`: oggi TUTTI i tipi parcheggiati d'aereo sono 'Soft', quindi il
    ripiego non cambia la chiave.
    """
    parked = PARKED_TYPE_BY_AIR_TYPE.get(getattr(target, 'asset_type', None), PARKED_FALLBACK_TYPE)
    return Context.get_weapon_target_class(Context.get_target_classification(parked))


def target_key(target, grounded: bool = False) -> Optional[Tuple[Tuple[str, ...], str, bool]]:
    """(chiavi di efficacia in ordine di ricerca, dimensione, e' aereo) del bersaglio.

    None se il bersaglio non ha una classificazione (non si spara a cio' che non si sa
    classificare: stessa semantica ROE di una fire control che restituisce None).
    `grounded` (F4c): il bersaglio e' un aereo a terra, chiave di superficie
    (`parked_target_class`); ignorato per ogni altro bersaglio.
    """
    try:
        dimension = Context.classify_asset_dimension(target)
    except ValueError:
        dimension = None

    if dimension not in Context.DIMENSION_CLASSES:
        logger.debug(f"target_key: dimension of {getattr(target, 'id', None)!r} not classifiable "
                     f"({dimension!r}), using FALLBACK_DIMENSION {FALLBACK_DIMENSION!r}")
        dimension = FALLBACK_DIMENSION

    if type(target).__name__ == 'Aircraft':
        if grounded:
            return (parked_target_class(target),), dimension, False

        air_class = air_target_class_of(target)
        keys = (air_class,) if air_class == Context.AIR_TARGET_CLASS_AIRCRAFT \
            else (air_class, Context.AIR_TARGET_CLASS_AIRCRAFT)
        return keys, dimension, True

    asset_type = getattr(target, 'asset_type', None)
    classification = Context.get_target_classification(asset_type) if isinstance(asset_type, str) else None

    if classification is None:
        logger.debug(f"target_key: no target classification for {getattr(target, 'id', None)!r} "
                     f"(asset_type {asset_type!r}), no shot")
        return None

    return (Context.get_weapon_target_class(classification),), dimension, False


def target_class(target, grounded: bool = False) -> str:
    """Classe del bersaglio per la politica d'armi (F7a, `Context.TARGET_CLASSES`).

    `air`: aereo in volo; `ship`: `Ship`; `air_defence`: `Vehicle` con `isSAM`, `isAAA` o `isEWR`
    (le navi con SAM restano `ship`); `surface`: ogni altro bersaglio di superficie, compresi gli aerei a
    terra (`grounded` True, F4c). Il tipo e' letto da `type(target).__name__`, come nel resto del modulo.
    """
    name = type(target).__name__

    if name == 'Aircraft':
        return Context.TARGET_CLASS_SURFACE if grounded else Context.TARGET_CLASS_AIR

    if name == 'Ship':
        return Context.TARGET_CLASS_SHIP

    if name == 'Vehicle' and any(getattr(target, flag, False) for flag in ('isSAM', 'isAAA', 'isEWR')):
        return Context.TARGET_CLASS_AIR_DEFENCE

    return Context.TARGET_CLASS_SURFACE


# ── FILTRI E SCELTA ───────────────────────────────────────────────────────────

def _z(asset) -> Optional[float]:
    position = getattr(asset, 'position', None)

    if position is None:
        return None

    try:
        return float(position.z)
    except (AttributeError, TypeError, ValueError):
        return None


def in_altitude_envelope(weapon: _Weapon, shooter_z: Optional[float], target_z: Optional[float]) -> bool:
    """True se il bersaglio aereo e' nell'inviluppo di quota dell'arma (v. "Quota").

    Quota non disponibile (tiratore o bersaglio senza posizione): nessun filtro, True.
    """
    if target_z is None:
        return True

    if weapon.domain == 'air':
        if weapon.max_height_m is not None:
            return target_z <= weapon.max_height_m

        if shooter_z is None or weapon.air_range_m is None:
            return True

        return abs(target_z - shooter_z) <= weapon.air_range_m

    if shooter_z is None:
        return True

    relative = target_z - shooter_z

    if weapon.min_alt is not None and weapon.max_alt is not None:
        return weapon.min_alt <= relative <= weapon.max_alt

    if weapon.air_range_m is None:
        return True

    return relative <= weapon.air_range_m


def _surface_capable(weapon: _Weapon) -> bool:
    """Un'arma spara a superficie se ha almeno un task non puramente antiaereo (o nessun task)."""
    return not weapon.tasks or not weapon.tasks <= AIR_ONLY_TASKS


def _cell(weapon: _Weapon, keys: Tuple[str, ...], dimension: str) -> Optional[Tuple[float, float]]:
    """(accuracy, destroy_capacity) grezzi della prima chiave presente nel template."""
    efficiency = weapon.efficiency

    for key in keys:
        row = efficiency.get(key)

        if isinstance(row, dict):
            cell = row.get(dimension)

            if isinstance(cell, dict):
                accuracy = _number(cell.get('accuracy'))
                destroy_capacity = _number(cell.get('destroy_capacity'))

                if accuracy is None or destroy_capacity is None:
                    return None

                return accuracy, destroy_capacity

    return None


def preference_score(pk: float, cost: Optional[float], use_cost: bool) -> float:
    """Punteggio di preferenza di un'arma (decisione A5, v. WEAPON_COST_EXPONENT).

        punteggio = Pk / cost ** WEAPON_COST_EXPONENT    se use_cost
        punteggio = Pk                                   altrimenti
    """
    if not use_cost or cost is None:
        return pk

    return pk / cost ** WEAPON_COST_EXPONENT


def rank_weapons(weapons: Tuple[_Weapon, ...], keys: Tuple[str, ...], dimension: str, is_air: bool,
                 shooter_z: Optional[float] = None, target_z: Optional[float] = None,
                 altitude_filter: bool = True) -> Tuple[Tuple[_Weapon, float, float], ...]:
    """TUTTE le armi adatte, in ordine di preferenza: tuple (arma, accuracy, destroy_capacity).

    Adatte: filtro di dominio, Pk > 0, inviluppo di quota (v. docstring del modulo). Ordine:
    `preference_score` decrescente — col costo solo se tutte le adatte lo hanno (v.
    WEAPON_COST_EXPONENT) — poi Pk decrescente, nome del modello, tipo d'arma
    (deterministico). Pura: nessuna dipendenza dalla scorta residua.
    """
    suitable = []

    for weapon in weapons:
        if not is_air and not _surface_capable(weapon):
            continue

        cell = _cell(weapon, keys, dimension)

        if cell is None:
            continue

        accuracy, destroy_capacity = cell
        pk = accuracy * destroy_capacity

        if pk <= 0.0:
            continue

        if is_air and altitude_filter and not in_altitude_envelope(weapon, shooter_z, target_z):
            continue

        suitable.append((weapon, accuracy, destroy_capacity, pk))

    use_cost = bool(suitable) and all(weapon.cost is not None for weapon, _, _, _ in suitable)
    suitable.sort(key=lambda item: (-preference_score(item[3], item[0].cost, use_cost), -item[3],
                                    item[0].model, item[0].weapon_type))

    return tuple((weapon, accuracy, destroy_capacity) for weapon, accuracy, destroy_capacity, _ in suitable)


def select_weapon(weapons: Tuple[_Weapon, ...], keys: Tuple[str, ...], dimension: str, is_air: bool,
                  shooter_z: Optional[float] = None, target_z: Optional[float] = None,
                  altitude_filter: bool = True) -> Optional[Tuple[_Weapon, float, float]]:
    """L'arma preferita fra quelle adatte (la prima di `rank_weapons`), o None."""
    ranked = rank_weapons(weapons, keys, dimension, is_air, shooter_z, target_z, altitude_filter)
    return ranked[0] if ranked else None


def munition_class(weapon: _Weapon) -> Optional[str]:
    """Classe di munizione dell'arma (regola R-BI-1), o None se non classificata.

    `data['munition_class']` se il registro la dichiara (missili aria-superficie e navali); altrimenti
    derivata da categoria e task: bombe -> 'guided_bomb' (`type == 'Guided bombs'`) o 'bomb'; razzi, cannoni e
    siluri -> 'rocket', 'gun', 'torpedo'; missili: AAM aerei -> 'aam', terrestri con task `Anti_Tank` -> 'atgm',
    con task `Anti_Air` (terrestri o `MISSILES_SAM` navali) -> 'sam'. Altrimenti None.
    """
    declared = weapon.data.get('munition_class')

    if isinstance(declared, str):
        return declared

    kind = weapon.kind

    if kind == 'bomb':
        return 'guided_bomb' if weapon.data.get('type') == 'Guided bombs' else 'bomb'

    if kind in ('rocket', 'gun', 'torpedo'):
        return kind

    if kind != 'missile':
        return None

    if weapon.weapon_type == 'MISSILES_AAM':
        return 'aam'

    tasks = weapon.tasks or frozenset()

    if weapon.domain == 'ground' and 'Anti_Tank' in tasks:
        return 'atgm'

    if 'Anti_Air' in tasks or weapon.weapon_type == 'MISSILES_SAM':
        return 'sam'

    return None


def intercept_domains_for(weapon: _Weapon) -> Optional[FrozenSet[str]]:
    """Domini di difesa aerea che possono considerare un colpo dell'arma un bersaglio (regola R-BI-3).

    None se la classe di munizione non e' nota (nessun vincolo, BI-8). Altrimenti `AD_TARGET_DOMAINS` della
    classe, piu' il dominio navale per le classi di `AD_SIZE_GATED_NAVAL` se `ad_detectable` (dal registro, o
    `AD_DETECTABLE_DEFAULT`) e' vero. Mai None se la classe e' nota: l'insieme vuoto = nessun dominio.
    """
    munition = munition_class(weapon)

    if munition is None:
        return None

    domains = set(AD_TARGET_DOMAINS.get(munition, ()))

    if munition in AD_SIZE_GATED_NAVAL and bool(weapon.data.get('ad_detectable', AD_DETECTABLE_DEFAULT[munition])):
        domains.add(AD_NAVAL)

    return frozenset(domains)


def shot_spec_for(weapon: _Weapon, accuracy: float, destroy_capacity: float, is_air: bool = False,
                  release_altitude_m: Optional[float] = None,
                  attack_speed_kmh: Optional[float] = None) -> ShotSpec:
    """ShotSpec della scelta, con i campi derivati del docstring del modulo.

    `max_range` = portata del registro (contro un aereo quella di tiro diretto, v.
    `_air_range_m`); None se il registro non la dichiara: nessun vincolo di portata.
    Per le bombe con `release_altitude_m` (quota del tiratore sopra il bersaglio [m]) e dati
    di rilascio, `max_range` e `time_of_flight` vengono dalla balistica di
    `Weapon_Delivery.bomb_engagement_estimate` (B6), alla velocita' `attack_speed_kmh`.
    """
    kind = weapon.kind
    max_range = weapon.air_range_m if is_air else weapon.range_m
    release = None

    if kind == 'bomb' and not is_air and release_altitude_m is not None:
        release = bomb_engagement_estimate(weapon.data, release_altitude_m, attack_speed_kmh)

    if kind == 'missile':
        interceptable = True
    elif kind == 'bomb':
        interceptable = weapon.data.get('type') == 'Guided bombs'
    else:
        interceptable = False

    if release is not None:
        max_range = release.slant_range_m
        time_of_flight = release.fall_time_s
    elif max_range is not None and weapon.speed_ms is not None:
        time_of_flight = ENGAGEMENT_RANGE_FRACTION * max_range / weapon.speed_ms
    else:
        time_of_flight = DEFAULT_TIME_OF_FLIGHT_S[kind]

    cycle_time = None
    burst = 1

    if kind == 'gun' and weapon.fire_rate is not None:
        burst = GUN_BURST_ROUNDS if weapon.fire_rate >= AUTOMATIC_FIRE_RATE_RPM else 1
        cycle_time = burst * 60.0 / weapon.fire_rate

    # VA: quota nel volume d'ingaggio, letta dal risolutore solo con Engagement_Resolver.VA_ENGAGEMENT_ALTITUDE_BAND
    # acceso. Armi di superficie contro aerei: fascia RELATIVA al tiratore (min/max_altitude del registro). Armi d'aereo
    # contro aerei: tetto ASSOLUTO (max_height del registro, km -> m); nessuna quota minima nel registro (VA-3 (b)).
    min_altitude = max_altitude = max_target_z = None

    if is_air and weapon.domain in ('ground', 'ship') and weapon.min_alt is not None and weapon.max_alt is not None:
        min_altitude, max_altitude = weapon.min_alt, weapon.max_alt
    elif is_air and weapon.domain == 'air':
        max_target_z = weapon.max_height_m

    # A3: un colpo della salva di un'arma a raffica consuma GUN_BURST_ROUNDS colpi di scorta.
    return ShotSpec(accuracy=min(1.0, max(0.0, accuracy)),
                    destroy_capacity=min(1.0, max(0.0, destroy_capacity)),
                    rounds=SALVO_ROUNDS[kind], weapon=weapon.model,
                    time_of_flight=time_of_flight, interceptable=interceptable,
                    cycle_time=cycle_time, max_range=max_range, stock_per_round=burst,
                    intercept_domains=intercept_domains_for(weapon),
                    min_altitude=min_altitude, max_altitude=max_altitude,
                    max_target_z=max_target_z)


def _attack_speed_kmh(shooter_key: Tuple[str, str, Optional[str]]) -> Optional[float]:
    """Velocita' `attack` [km/h] del loadout assegnato a un aereo, None se non disponibile."""
    class_name, model, loadout = shooter_key

    if class_name != 'Aircraft' or not loadout:
        return None

    attack = (AIRCRAFT_LOADOUTS.get(model, {}).get(loadout) or {}).get('attack') or {}
    return _positive(attack.get('speed'))


# ── FABBRICA ──────────────────────────────────────────────────────────────────

def make_registry_fire_control(altitude_filter: bool = True, memoize: bool = True) -> Callable:
    """Fire control `(shooter, target) -> Tuple[ShotSpec, ...] | None` dai registri d'arma.

    Restituisce le ShotSpec di TUTTE le armi adatte in ordine di preferenza (v.
    `rank_weapons`), o None se nessuna e' adatta: il risolutore usa la prima con scorta.
    Accetta l'estensione `target_grounded` (F4c, default False): il bersaglio e' un aereo a
    terra, classificato come bersaglio di superficie (v. "Aerei a terra"). Accetta
    l'estensione `altitudes` (VA, default None): quote [m] di tiratore e bersaglio all'istante
    della decisione, passate dal risolutore con `VA_ENGAGEMENT_ALTITUDE_BAND` acceso; None =
    posizione degli asset, come prima; un elemento None = quota ignota, nessun filtro per quel
    confronto.

    Args:
        altitude_filter (bool): applica il filtro d'inviluppo di quota ai bersagli aerei.
        memoize (bool): memoizza armi candidate e scelte (v. "Memoizzazione"): cambia solo
            le prestazioni, mai il risultato.
    Returns:
        Callable: da passare come `fire_control` a `run_session`/`resolve_engagement`.
    Raises:
        TypeError: argomenti non booleani.
    """
    if not isinstance(altitude_filter, bool) or not isinstance(memoize, bool):
        raise TypeError("altitude_filter and memoize must be bool")

    candidates_cache: Dict = {}
    choice_cache: Dict = {}

    def candidates(key):
        if not memoize:
            return _candidate_weapons(key)

        if key not in candidates_cache:
            candidates_cache[key] = _candidate_weapons(key)

        return candidates_cache[key]

    def fire_control(shooter, target, target_grounded: bool = False,
                     altitudes: Optional[Tuple[Optional[float], Optional[float]]] = None
                     ) -> Optional[Tuple[ShotSpec, ...]]:
        shooter_key = _shooter_key(shooter)

        if shooter_key is None:
            return None

        weapons = candidates(shooter_key)

        if not weapons:
            return None

        t_key = target_key(target, grounded=target_grounded)

        if t_key is None:
            return None

        keys, dimension, is_air = t_key
        # Quote: per il filtro d'inviluppo contro gli aerei e, per un tiratore aereo, per la
        # gittata delle bombe contro la superficie (B6). Con `altitudes` (VA acceso) sono le
        # quote di tiratore e bersaglio all'istante della decisione, passate dal risolutore
        # (None = posizione degli asset, come prima; un elemento None = quota ignota, nessun
        # filtro per quel confronto). In entrambi i casi solo se is_air o bomber, come prima.
        bomber = not is_air and shooter_key[0] == 'Aircraft'

        if altitudes is None:
            shooter_z = _z(shooter) if is_air or bomber else None
            target_z = _z(target) if is_air or bomber else None
        elif is_air or bomber:
            shooter_z, target_z = altitudes
        else:
            shooter_z = target_z = None

        cache_key = (shooter_key, keys, dimension, is_air, shooter_z, target_z)

        if memoize and cache_key in choice_cache:
            return choice_cache[cache_key]

        ranked = rank_weapons(weapons, keys, dimension, is_air, shooter_z, target_z, altitude_filter)
        release_altitude = shooter_z - target_z if bomber and shooter_z is not None and target_z is not None else None
        attack_speed = _attack_speed_kmh(shooter_key) if release_altitude is not None else None
        spec = tuple(shot_spec_for(*choice, is_air=is_air, release_altitude_m=release_altitude,
                                   attack_speed_kmh=attack_speed) for choice in ranked) or None

        if memoize:
            choice_cache[cache_key] = spec

        return spec

    return fire_control


# ── POLITICA D'ARMI PER TIPO DI MISSIONE (F7a) ───────────────────────────────

@dataclasses.dataclass(frozen=True)
class WeaponPolicy:
    """Politica d'armi di UN asset di missione (v. "Politica d'armi per tipo di missione").

    Attributes:
        mission_id: missione dell'asset (informativo).
        domain: dominio del registro d'arma in cui cercare i task ('air' | 'ground' | 'sea').
        rules: `{classe del bersaglio: regola}` (`Context.MISSION_WEAPON_POLICY`): `WEAPON_RULE_ANY`,
            `WEAPON_RULE_SELF_DEFENCE` o un insieme di task; mapping immutabile.
        self_escort: il loadout dell'asset ha `self_escort_capability` (autodifesa aria-aria).
    """
    mission_id: str
    domain: str
    rules: Mapping[str, object]
    self_escort: bool = False

    def __post_init__(self):
        object.__setattr__(self, 'rules', MappingProxyType(dict(self.rules)))

    def allows(self, weapon: Optional[str], target_class_name: str) -> bool:
        """L'arma `weapon` (modello) e' ammessa contro la classe `target_class_name`?

        Arma assente dal registro (o None): True, nessun vincolo. Classe senza regola: False (non
        ingaggiabile). `any`: True; `self_defence`: `self_escort`; insieme di task: intersezione non vuota
        con i task dell'arma.
        """
        tasks = weapon_tasks(self.domain, weapon)

        if tasks is None:
            return True

        rule = self.rules.get(target_class_name)

        if rule is None:
            return False

        if rule == Context.WEAPON_RULE_ANY:
            return True

        if rule == Context.WEAPON_RULE_SELF_DEFENCE:
            return self.self_escort

        return bool(tasks & rule)


def restrict_by_policy(fire_control: Callable, policy_of: Mapping[str, WeaponPolicy]) -> Callable:
    """Involucro puro: `fire_control` con le opzioni ristrette dalla politica d'armi del tiratore (F7a).

    Stessa firma della base; dichiara i parametri `target_grounded` e `altitudes` SOLO se la base
    li accetta (`Engagement_Resolver.accepts_target_grounded`/`accepts_altitudes`), cosi'
    l'introspezione del risolutore resta la stessa, e inoltra alla base SOLO le keyword ricevute
    con valore diverso dal default (`target_grounded=True`, `altitudes` non None), cosi' la
    chiamata alla base e' identica a quella che il risolutore farebbe da solo.

    * Tiratore senza politica (id di dominio non in `policy_of`): il risultato della base, lo STESSO oggetto.
    * Altrimenti le opzioni (None, una `ShotSpec` o una sequenza) sono filtrate con
      `WeaponPolicy.allows(spec.weapon, target_class(target, grounded))`: tutte tenute = lo stesso oggetto
      della base (memoizzazione e identita' invariate); nessuna tenuta = None; alcune = tupla delle tenute,
      nello stesso ordine. Una risposta non valida della base e' lasciata passare (la rifiuta il risolutore).

    Raises:
        TypeError: `fire_control` non chiamabile o `policy_of` non una mappa.
    """
    if not callable(fire_control):
        raise TypeError("fire_control must be callable")

    if not isinstance(policy_of, abc.Mapping):
        raise TypeError(f"policy_of must be a mapping asset_id -> WeaponPolicy, got {type(policy_of).__name__}")

    def restrict(shooter, target, result, grounded: bool):
        policy = policy_of.get(_asset_id(shooter))

        if policy is None or result is None:
            return result

        if isinstance(result, ShotSpec):
            options = (result,)
        elif isinstance(result, (str, bytes)) or not isinstance(result, abc.Sequence) \
                or not all(isinstance(option, ShotSpec) for option in result):
            return result
        else:
            options = tuple(result)

        tclass = target_class(target, grounded)
        kept = tuple(option for option in options if policy.allows(option.weapon, tclass))

        if len(kept) == len(options):
            return result

        return kept or None

    knows_grounded = ER.accepts_target_grounded(fire_control)
    knows_altitudes = ER.accepts_altitudes(fire_control)

    if knows_grounded and knows_altitudes:
        def restricted(shooter, target, target_grounded: bool = False, altitudes=None):
            kwargs = {}

            if target_grounded:
                kwargs['target_grounded'] = True

            if altitudes is not None:
                kwargs['altitudes'] = altitudes

            return restrict(shooter, target, fire_control(shooter, target, **kwargs), target_grounded)
    elif knows_grounded:
        def restricted(shooter, target, target_grounded: bool = False):
            if target_grounded:
                return restrict(shooter, target, fire_control(shooter, target, target_grounded=True), True)

            return restrict(shooter, target, fire_control(shooter, target), False)
    elif knows_altitudes:
        def restricted(shooter, target, altitudes=None):
            if altitudes is not None:
                return restrict(shooter, target, fire_control(shooter, target, altitudes=altitudes), False)

            return restrict(shooter, target, fire_control(shooter, target), False)
    else:
        def restricted(shooter, target):
            return restrict(shooter, target, fire_control(shooter, target), False)

    return restricted


# ── ARMA PER IL FUOCO SU POSIZIONE (F7b) ──────────────────────────────────────

# Task d'arma dei registri che identificano il fuoco indiretto su una posizione (F7b, decisione 15 del 2026-10-20):
# artiglieria di terra (`Ground_Weapon_Data`), fuoco navale d'appoggio e attacco a terra (`Ship_Weapon_Data`). Le armi
# `missile` sono escluse (15e): il fuoco su posizione di un missile (intercettabile, guidato) non e' modellato.
AREA_FIRE_TASKS = frozenset({'Artillery', 'Naval_Gunfire_Support', 'Land_Attack'})


@dataclasses.dataclass(frozen=True)
class AreaWeapon:
    """Arma scelta per il fuoco su posizione (F7b), con i campi che servono a `Logic/Area_Fire`.

    Attributes:
        model: modello d'arma di dominio (chiave del registro).
        caliber_mm: calibro [mm] dal registro, None se non dichiarato (o non positivo).
        max_range_m: portata massima [m] dal registro (per le armi terrestri la maggiore fra tiro diretto e
            indiretto), None = nessun vincolo di portata.
        time_of_flight: secondi fra tiro e impatto (la formula di `shot_spec_for`).
        stock_per_round: unita' di scorta consumate da UN colpo (`ShotSpec.stock_per_round`, A3).
        entry: il record candidato (`_Weapon`), per le righe d'efficacia del template (`area_fire_pk`).
    """
    model: str
    caliber_mm: Optional[float]
    max_range_m: Optional[float]
    time_of_flight: float
    stock_per_round: int
    entry: object = dataclasses.field(repr=False, compare=False, default=None)


def area_fire_weapon(shooter, distance_m: float, weapon: Optional[str] = None,
                     stock_of: Optional[Callable] = None) -> Optional[AreaWeapon]:
    """L'arma con cui `shooter` spara una posizione a `distance_m` [m] in orizzontale (F7b), o None.

    Solo tiratori `Vehicle` e `Ship` (un aereo non spara su posizione nella F7b, 15a). Candidate: le armi del
    registro del tiratore (stesso ordine di `_candidate_weapons`) di kind diverso da `missile` (15e) e
    * con `weapon` dichiarata (`params['weapon']` dell'azione): solo quel modello, qualunque siano i suoi task;
    * altrimenti con almeno un task in `AREA_FIRE_TASKS`.
    Fra queste la prima con la portata che copre `distance_m` (nessun vincolo se il registro non la dichiara) e,
    se `stock_of` e' dato (`modello -> unita' | None`, `Mobile.stock_of`), con scorta per almeno un colpo (None =
    nessun vincolo di scorta). Senza `stock_of` la scorta non e' considerata (scelta per l'ordinamento a monte).
    """
    shooter_key = _shooter_key(shooter)

    if shooter_key is None or shooter_key[0] not in ('Vehicle', 'Ship'):
        return None

    for entry in _candidate_weapons(shooter_key):
        if entry.kind == 'missile':
            continue

        if weapon is not None:
            if entry.model != weapon:
                continue
        elif not entry.tasks or not entry.tasks & AREA_FIRE_TASKS:
            continue

        if entry.range_m is not None and distance_m > entry.range_m:
            continue

        spec = shot_spec_for(entry, 1.0, 1.0)

        if stock_of is not None:
            stock = stock_of(entry.model)

            if stock is not None and stock < spec.stock_per_round:
                continue

        caliber = _positive(entry.data.get('caliber'))
        return AreaWeapon(model=entry.model, caliber_mm=caliber, max_range_m=entry.range_m,
                          time_of_flight=spec.time_of_flight, stock_per_round=spec.stock_per_round, entry=entry)

    return None


def area_fire_pk(weapon: AreaWeapon, target, grounded: bool = False) -> Optional[float]:
    """`destroy_capacity` della riga del template di `weapon` per la classe del `target` (F7b), con la stessa catena
    `target_key` / `_cell` della fire control; None se il bersaglio non e' classificabile, non ha riga, ha Pk
    (accuracy x destroy_capacity) nulla, oppure e' un aereo IN VOLO (un impatto al suolo non lo colpisce)."""
    t_key = target_key(target, grounded=grounded)

    if t_key is None:
        return None

    keys, dimension, is_air = t_key

    if is_air:
        return None

    cell = _cell(weapon.entry, keys, dimension)

    if cell is None or cell[0] * cell[1] <= 0.0:
        return None

    return cell[1]


def _asset_id(asset) -> Optional[str]:
    """Id di dominio di un asset (id, poi name): stesso criterio di `Engagement_Resolver._domain_id`."""
    for attribute in ('id', 'name'):
        value = getattr(asset, attribute, None)

        if isinstance(value, str) and value:
            return value

    return None
