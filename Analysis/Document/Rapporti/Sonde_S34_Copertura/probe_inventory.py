"""Sonda di sola lettura: inventario delle armi dei registri con dati di quota (fascia, tetto) e dei tiratori
(veicoli, navi, loadout d'aereo) che le portano. Nessuna scrittura nel repo; stampa su stdout.

Uso dalla root: PYTHONPATH=. <python> Analysis/Document/Rapporti/Sonde_S34_Copertura/probe_inventory.py
"""
from Code.Dynamic_War_Manager.Source.Logic import Fire_Control as FC
from Code.Dynamic_War_Manager.Source.Asset.Vehicle_Data import Vehicle_Data
from Code.Dynamic_War_Manager.Source.Asset.Ship_Data import Ship_Data
from Code.Dynamic_War_Manager.Source.Asset.Aircraft_Loadouts import AIRCRAFT_LOADOUTS


def weapon_rows(db_root, domain):
    for wtype, db in db_root.items():
        for name, data in db.items():
            if not isinstance(data, dict):
                continue
            w = FC._Weapon(name, wtype, domain, data)
            yield wtype, w


print('== Armi di superficie con fascia (min_altitude e max_altitude), contro aerei ==')
for domain, root in (('ground', FC.GROUND_WEAPONS), ('ship', FC.SHIP_WEAPONS)):
    for wtype, w in weapon_rows(root, domain):
        if w.min_alt is not None or w.max_alt is not None:
            print(f'{domain:6} {wtype:22} {w.model:28} min={w.min_alt} max={w.max_alt} air_range_m={w.air_range_m} '
                  f'tasks={sorted(w.tasks) if w.tasks else None}')

print()
print('== Armi d\'aereo con max_height (tetto assoluto) ==')
for wtype, w in weapon_rows(FC.AIR_WEAPONS, 'air'):
    if w.max_height_m is not None:
        print(f'air    {wtype:22} {w.model:28} max_target_z={w.max_height_m} air_range_m={w.air_range_m} '
              f'tasks={sorted(w.tasks) if w.tasks else None}')

print()
print('== Veicoli con armi a fascia ==')
for model, record in sorted(Vehicle_Data._registry.items()):
    ws = FC._candidate_weapons(('Vehicle', model, None))
    banded = [(w.model, w.min_alt, w.max_alt, w.air_range_m) for w in ws if w.min_alt is not None and w.max_alt is not None]
    if banded:
        print(f'{model:30} {banded}')

print()
print('== Navi con armi a fascia ==')
for model, record in sorted(Ship_Data._registry.items()):
    ws = FC._candidate_weapons(('Ship', model, None))
    banded = [(w.model, w.min_alt, w.max_alt, w.air_range_m) for w in ws if w.min_alt is not None and w.max_alt is not None]
    if banded:
        print(f'{model:30} {banded}')

print()
print('== Loadout d\'aereo con armi a tetto (AAM e altre con max_height) ==')
for model, loadouts in sorted(AIRCRAFT_LOADOUTS.items()):
    for loadout in sorted(loadouts):
        ws = FC._candidate_weapons(('Aircraft', model, loadout))
        capped = [(w.model, w.max_height_m, w.air_range_m) for w in ws if w.max_height_m is not None]
        if capped:
            print(f'{model:28} {loadout:32} {capped}')
