from functools import lru_cache
import sys
from typing import TYPE_CHECKING, Optional, List, Dict, Any, Union, Tuple
from Code.Dynamic_War_Manager.Source.Context.Context import AIR_MILITARY_CRAFT_ASSET, AIR_TASK, TARGET_CLASSIFICATION, AIR_TO_AIR_TASK, AIR_TO_GROUND_TASK, Weapon_Area_Effect, Weapon_Power_Effect, get_weapon_target_class, DIMENSION_CLASSES
from Code.Dynamic_War_Manager.Source.Utility import Utility
from Code.Dynamic_War_Manager.Source.Utility.LoggerClass import Logger
from Code.Dynamic_War_Manager.Source.Utility.Utility import true_air_speed, indicated_air_speed, true_air_speed_at_new_altitude
from sympy import Point3D
from dataclasses import dataclass

# LOGGING --
 
logger = Logger(module_name = __name__, class_name = 'Aircraft_Weapon_Data').logger

AIRCRAFT_ROLE = AIR_MILITARY_CRAFT_ASSET.keys()
AIRCRAFT_TASK = AIR_TASK
TARGET_CLASSIFICATION = TARGET_CLASSIFICATION.keys()
TARGET_DIMENSION = ['small', 'med', 'big']
_INFRA_MIN = sys.float_info.min  # shorthand for near-zero infrastructure dc

# Usato in get_<weapon_type>_score
WEAPON_PARAM = {

    'CANNONS':          {'caliber':         7 / ( 27 * 27 ), # coeff / max value (max ~30mm, BMP-3)
                        'speed':            7 / ( 800 * 27 ), # 800 m/s
                        'fire_rate':        8 / ( 300 * 27 ), # 300 rpm 
                        'range':            5 / ( 3000 * 27 ), # 3000                        
                        },

    'MISSILES_AAM_RAD': {'warhead':         5 / ( 250 * 45 ), # in kg, ref ~250 kg (AIM-54C)
                        'range':            5 / ( 100 * 45 ), # in km, ref ~50000 m (AIM-54C)
                        'semiactive_range': 7 / ( 15 * 45 ), # in km, ref ~15000 m (AIM-54C)
                        'active_range':     9 / ( 8 * 45 ),  # in km, ref ~8000 m (AIM-54C)                      
                        'max_speed':        9 / ( 3 * 45 ), # in mach 
                        'max_height':       3 / ( 30 * 45 ), # max ~30 km
                        'manouvrability':   7 / ( 10 * 45 ), # coeff, ref 10
                        },
    'MISSILES_AAM_INF': {'warhead':         5 / ( 250 * 28 ), # in kg, ref ~250 kg (AIM-54C)
                        'range':            5 / ( 30 * 28 ), # in km, ref ~30 km (typical modern IR missile, e.g. AIM-9L/R-73)
                        'max_speed':        9 / ( 3 * 28 ), # in mach 
                        'max_height':       2 / ( 30 * 28 ), # max ~30 km
                        'manouvrability':   7 / ( 10 * 28 ), # coeff, ref 10
                        },
    
    'MISSILES_ASM':     {'warhead':         7 / ( 150 * 21 ), # in kg, ref 50 kg 
                        'range':            9 / ( 15 * 21 ), # in km, ref 15 km 
                        'max_speed':        5 / ( 300 * 21 ), # in m/s, ref ~300 m/s
                        },

    'ROCKETS':         {'caliber':          3 / ( 125 * 20 ), #in mm, ref 125 mm,  peso: 7/( riferimento: 240 * sommatoria pesi: 3+3+4+3+7=20)
                        'warhead':          3 / ( 5 * 20 ),  # in kg, ref 5 kg  caliber + warhead insieme pesano 6
                        'range':            4 / ( 10 * 20 ), # in km, ref 10 km
                        'warhead_type':     3 / ( 20 ),
                        'speed':            7 / ( 600 * 20 ), # ref 600 m/s
                        },
    
    'MACHINE_GUNS':     {'caliber':         6 / ( 9.14 * 17 ), # coeff / max value (caliber in mm 9.14-> 0.36 "  nato
                        'fire_rate':        9 / ( 500 * 17 ),
                        'range':            2 / ( 1000 * 17 ),
                        },

    'BOMBS':            {'warhead':         1 / 500, # in kg, ref ~500 kg (GBU-43/B MOAB),
                         'weight':          1 / 500} # per le cluster alternativo a warhead non avendo un dato specifico sul peso della testata, ref ~500 kg (GBU-43/B MOAB)

}

# HE: Esplosivo, HEAT: High Explosive Anti Tank (carica cava), 2HEAT: carica a cava doppia, AP: 'Armour Piercing', APFSDS = AP a energia cinetica 
# Usato in get_cannon_score e get_missile_score
WARHEAD_TYPE_PARAM = {
    'HE': 0.2,
    'HEAT': 0.4,
    'AP': 0.2,
    '2HEAT': 0.9,
    'APFSDS': 0.6,
    'FRAG': 0.3
}

# Efficacia di ogni tipo di munizione per tipo di bersaglio (scala 0..1).
# Usato in calc_weapon_efficiency per calcolare l'ammo_factor.
# Per ogni arma si seleziona la munizione migliore disponibile contro il target.
WARHEAD_TYPE_TARGET_EFFECTIVENESS = {
    #                Soft  Armrd Hard  Struc AirDf Airbas Port  Shipy Farp  Strng ship
    'HE':     {'Soft': 1.0,  'Armored': 0.15, 'Hard': 0.5,  'Structure': 0.8,
               'Air_Defense': 0.5,  'Airbase': 0.6, 'Port': 0.6, 'Shipyard': 0.6,
               'Farp': 0.6, 'Stronghold': 0.5, 'ship': 0.4},
    'HEAT':   {'Soft': 0.6,  'Armored': 0.85, 'Hard': 0.6,  'Structure': 0.4,
               'Air_Defense': 0.75, 'Airbase': 0.3, 'Port': 0.3, 'Shipyard': 0.3,
               'Farp': 0.3, 'Stronghold': 0.35, 'ship': 0.65},
    '2HEAT':  {'Soft': 0.6,  'Armored': 1.0,  'Hard': 0.7,  'Structure': 0.45,
               'Air_Defense': 0.85, 'Airbase': 0.35, 'Port': 0.35, 'Shipyard': 0.35,
               'Farp': 0.35, 'Stronghold': 0.4, 'ship': 0.75},
    'AP':     {'Soft': 0.35, 'Armored': 0.7,  'Hard': 0.55, 'Structure': 0.3,
               'Air_Defense': 0.6,  'Airbase': 0.2, 'Port': 0.2, 'Shipyard': 0.2,
               'Farp': 0.2, 'Stronghold': 0.25, 'ship': 0.5},
    'APFSDS': {'Soft': 0.4,  'Armored': 1.0,  'Hard': 0.65, 'Structure': 0.25,
               'Air_Defense': 0.85, 'Airbase': 0.2, 'Port': 0.2, 'Shipyard': 0.2,
               'Farp': 0.2, 'Stronghold': 0.25, 'ship': 0.6},
    'FRAG':   {'Soft': 0.9,  'Armored': 0.05, 'Hard': 0.2,  'Structure': 0.5,
               'Air_Defense': 0.3,  'Airbase': 0.4, 'Port': 0.4, 'Shipyard': 0.4,
               'Farp': 0.4, 'Stronghold': 0.35, 'ship': 0.2},
}

GUIDE_PARAM = {

}


"""
  ┌──────────────────────────┬─────────────────────┬────────────────────────────┬──────────────────────┐    
  │        Categoria         │      precision      │           power            │       Esempio        │  
  ├──────────────────────────┼─────────────────────┼────────────────────────────┼──────────────────────┤    
  │ Missili strike/anti-nave │ PRECISION           │ BLAST, HIGH_EXPLOSIVE      │ Kh-101, AGM-84A,     │  
  │  HE                      │                     │                            │ GBU-10               │  
  ├──────────────────────────┼─────────────────────┼────────────────────────────┼──────────────────────┤    
  │ Missili anti-radar       │ PRECISION           │ FRAGMENTATION, BLAST       │ AGM-88, Kh-58        │    
  │ (SEAD)                   │                     │                            │                      │    
  ├──────────────────────────┼─────────────────────┼────────────────────────────┼──────────────────────┤    
  │ Missili HEAT/anticarro   │ PRECISION           │ PENETRATION (+HE)          │ AGM-65D, Hellfire,   │  
  │                          │                     │                            │ HOT-3                │    
  ├──────────────────────────┼─────────────────────┼────────────────────────────┼──────────────────────┤  
  │ Bombe libere GP          │ WIDE                │ BLAST, FRAGMENTATION       │ Mk-82, Mk-83,        │    
  │                          │                     │                            │ FAB-250              │  
  ├──────────────────────────┼─────────────────────┼────────────────────────────┼──────────────────────┤    
  │ Bombe guidate laser/TV   │ PRECISION           │ BLAST, HIGH_EXPLOSIVE      │ GBU-16, KAB-500L     │
  ├──────────────────────────┼─────────────────────┼────────────────────────────┼──────────────────────┤    
  │ Bunker buster            │ PRECISION/LOCALIZED │ PENETRATION                │ GBU-27, BetAB-500    │
  ├──────────────────────────┼─────────────────────┼────────────────────────────┼──────────────────────┤    
  │ Cluster anti-personale   │ WIDE                │ CLUSTER, FRAGMENTATION     │ CBU-52B, BLG66       │
  ├──────────────────────────┼─────────────────────┼────────────────────────────┼──────────────────────┤
  │ Cluster anti-carro       │ WIDE                │ CLUSTER, PENETRATION       │ Mk-20, RBK-500PTAB   │    
  ├──────────────────────────┼─────────────────────┼────────────────────────────┼──────────────────────┤
  │ Razzi HE/FRAG            │ LOCALIZED           │ BLAST/FRAGMENTATION        │ Zuni, Hydra-70MK1    │    
  ├──────────────────────────┼─────────────────────┼────────────────────────────┼──────────────────────┤
  │ Razzi HEAT               │ LOCALIZED           │ PENETRATION,               │ S-8 KOM, Hydra-70MK5 │    
  │                          │                     │ HIGH_EXPLOSIVE             │                      │
  ├──────────────────────────┼─────────────────────┼────────────────────────────┼──────────────────────┤    
  │ Cannoni HE               │ LOCALIZED           │ HIGH_EXPLOSIVE,            │ M61A1, GSh-30        │    
  │                          │                     │ FRAGMENTATION              │                      │
  ├──────────────────────────┼─────────────────────┼────────────────────────────┼──────────────────────┤    
  │ Cannoni AP/APFSDS        │ LOCALIZED           │ KINETIC, PENETRATION/FRAG  │ GAU-8/A, NR-23       │
  └──────────────────────────┴─────────────────────┴────────────────────────────┴──────────────────────┘    
   
"""

_wae = Weapon_Area_Effect
_wpe = Weapon_Power_Effect

# weapon_param_type: classifica ogni arma A/G secondo precisione (Weapon_Area_Effect) e effetto (Weapon_Power_Effect).
# Assegnato a ogni weapon entry in AIR_WEAPONS dal loop in fondo al file.
_WEAPON_PARAM_TYPE = {

    # --- MISSILES_ASM ---
    # Missili da crociera / strike con testata HE
    'Kh-55':     {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'Kh-101':    {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'Kh-22N':    {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    # Missili anti-nave / multi-ruolo con testata HE
    'RB-05A':    {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'RB-05E':    {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'RB-04E':    {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'RB-15':     {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'RB-15F':    {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'AGM-84A':   {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'Kormoran':  {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'Sea Eagle': {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'Kh-66':     {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'Kh-59':     {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'Kh-25ML':   {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'Kh-25MR':   {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'Kh-29L':    {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'Kh-29T':    {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    # Missili anti-radar (SEAD): testata blast-frammentazione
    'AGM-45':    {'precision': [_wae.PRECISION], 'power': [_wpe.FRAGMENTATION, _wpe.BLAST]},
    'AGM-88':    {'precision': [_wae.PRECISION], 'power': [_wpe.FRAGMENTATION, _wpe.BLAST]},
    'Kh-58':     {'precision': [_wae.PRECISION], 'power': [_wpe.FRAGMENTATION, _wpe.BLAST]},
    'Kh-25MPU':  {'precision': [_wae.PRECISION], 'power': [_wpe.FRAGMENTATION, _wpe.BLAST]},
    'Kh-25MP':   {'precision': [_wae.PRECISION], 'power': [_wpe.FRAGMENTATION, _wpe.BLAST]},
    # Missili anticarro HEAT / shaped charge
    'RB-75T':    {'precision': [_wae.PRECISION], 'power': [_wpe.PENETRATION, _wpe.HIGH_EXPLOSIVE]},
    'AGM-65D':   {'precision': [_wae.PRECISION], 'power': [_wpe.PENETRATION, _wpe.HIGH_EXPLOSIVE]},
    'AGM-114':   {'precision': [_wae.PRECISION], 'power': [_wpe.PENETRATION, _wpe.HIGH_EXPLOSIVE]},
    '9M120':     {'precision': [_wae.PRECISION], 'power': [_wpe.PENETRATION, _wpe.HIGH_EXPLOSIVE]},
    '9M120-F':   {'precision': [_wae.PRECISION], 'power': [_wpe.FRAGMENTATION, _wpe.HIGH_EXPLOSIVE]},
    '9M114':     {'precision': [_wae.PRECISION], 'power': [_wpe.PENETRATION]},
    'Hot-3':     {'precision': [_wae.PRECISION], 'power': [_wpe.PENETRATION]},
    'BGM-71D':   {'precision': [_wae.PRECISION], 'power': [_wpe.PENETRATION]},
    # Maverick con testata penetrante blast-frag
    'AGM-65K':   {'precision': [_wae.PRECISION], 'power': [_wpe.PENETRATION, _wpe.BLAST, _wpe.FRAGMENTATION]},
    # Missile leggero (testata piccola frammentante)
    'Mistral':   {'precision': [_wae.PRECISION], 'power': [_wpe.FRAGMENTATION]},

    # Aggiunte 2026-09-28 (armi DCS mancanti)
    'Kh-29TE': {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'Kh-31A': {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'Kh-31P': {'precision': [_wae.PRECISION], 'power': [_wpe.FRAGMENTATION, _wpe.BLAST]},
    'Kh-35': {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'Kh-41': {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'Kh-65': {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'Kh-555': {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'Kh-59M': {'precision': [_wae.PRECISION], 'power': [_wpe.PENETRATION, _wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'LD-10': {'precision': [_wae.PRECISION], 'power': [_wpe.FRAGMENTATION, _wpe.BLAST]},
    'KD-63': {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'KD-63B': {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'KD-20': {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    # --- BOMBS ---
    # Bombe libere (non guidate) - area effect
    'Mk-84':       {'precision': [_wae.WIDE], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE, _wpe.FRAGMENTATION]},
    'Mk-83':       {'precision': [_wae.WIDE], 'power': [_wpe.BLAST, _wpe.FRAGMENTATION]},
    'Mk-82':       {'precision': [_wae.LOCALIZED], 'power': [_wpe.BLAST, _wpe.FRAGMENTATION]},
    'Mk-82AIR':    {'precision': [_wae.WIDE], 'power': [_wpe.BLAST, _wpe.FRAGMENTATION]},
    'M/71':        {'precision': [_wae.LOCALIZED], 'power': [_wpe.BLAST, _wpe.FRAGMENTATION]},
    'SAMP-400LD':  {'precision': [_wae.WIDE], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'FAB-1500M54': {'precision': [_wae.WIDE], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'FAB-500M62':  {'precision': [_wae.WIDE], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'FAB-250M54':  {'precision': [_wae.LOCALIZED], 'power': [_wpe.BLAST, _wpe.FRAGMENTATION]},
    'FAB-100':     {'precision': [_wae.LOCALIZED], 'power': [_wpe.BLAST, _wpe.FRAGMENTATION]},
    'FAB-50':      {'precision': [_wae.LOCALIZED], 'power': [_wpe.BLAST, _wpe.FRAGMENTATION]},
    # Bombe guidate (laser/TV) - precisione con alta potenza
    'GBU-10':      {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'GBU-16':      {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'GBU-12':      {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.FRAGMENTATION]},
    'GBU-24':      {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'KAB-500L':    {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'KAB-500Kr':   {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    # Bombe bunker-buster / penetranti
    'GBU-27':      {'precision': [_wae.PRECISION], 'power': [_wpe.PENETRATION]},
    'SAMP-250HD':  {'precision': [_wae.LOCALIZED], 'power': [_wpe.PENETRATION]},
    'BetAB-500':   {'precision': [_wae.LOCALIZED], 'power': [_wpe.PENETRATION]},
    # Bombe a grappolo (cluster) anti-personale/soft
    'Mk-20':       {'precision': [_wae.WIDE], 'power': [_wpe.CLUSTER, _wpe.PENETRATION]},
    'BLG66':       {'precision': [_wae.WIDE], 'power': [_wpe.CLUSTER, _wpe.FRAGMENTATION]},
    'CBU-52B':     {'precision': [_wae.WIDE], 'power': [_wpe.CLUSTER, _wpe.FRAGMENTATION]},
    'BK-90MJ1':    {'precision': [_wae.WIDE], 'power': [_wpe.CLUSTER, _wpe.FRAGMENTATION]},
    'BK-90MJ1-2':  {'precision': [_wae.WIDE], 'power': [_wpe.CLUSTER, _wpe.FRAGMENTATION]},
    'BK-90MJ2':    {'precision': [_wae.WIDE], 'power': [_wpe.CLUSTER, _wpe.FRAGMENTATION]},
    'RBK-250AO':   {'precision': [_wae.WIDE], 'power': [_wpe.CLUSTER, _wpe.FRAGMENTATION]},
    'RBK-500AO':   {'precision': [_wae.WIDE], 'power': [_wpe.CLUSTER, _wpe.FRAGMENTATION]},
    'RBK-500PTAB': {'precision': [_wae.WIDE], 'power': [_wpe.CLUSTER, _wpe.PENETRATION]},
    'KMGU-2AO':    {'precision': [_wae.WIDE], 'power': [_wpe.CLUSTER, _wpe.FRAGMENTATION]},
    'KMGU-2PTAB':  {'precision': [_wae.WIDE], 'power': [_wpe.CLUSTER, _wpe.PENETRATION]},

    # Aggiunte 2026-09-28 (armi DCS mancanti)
    'KAB-500Kr-OD': {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'KAB-500S': {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'KAB-1500Kr': {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'KAB-1500LG-Pr': {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'KAB-1500LG-Pr-E': {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'LS-6': {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'LS-6-100': {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'LS-6-250': {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'OFAB-100-120': {'precision': [_wae.LOCALIZED], 'power': [_wpe.BLAST, _wpe.FRAGMENTATION]},
    'OFAB-100-120 TU': {'precision': [_wae.LOCALIZED], 'power': [_wpe.BLAST, _wpe.FRAGMENTATION]},
    'OFAB-100-110TU': {'precision': [_wae.LOCALIZED], 'power': [_wpe.BLAST, _wpe.FRAGMENTATION]},
    'OFAB-250-270': {'precision': [_wae.WIDE], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE, _wpe.FRAGMENTATION]},
    'ODAB-500PM': {'precision': [_wae.WIDE], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    'Mk-84 AIR GP HD': {'precision': [_wae.WIDE], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE, _wpe.FRAGMENTATION]},
    'Mk-84 AIR TP HD': {'precision': [_wae.WIDE], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE, _wpe.FRAGMENTATION]},
    'RBK-250 PTAB-2.5M': {'precision': [_wae.WIDE], 'power': [_wpe.CLUSTER, _wpe.PENETRATION]},
    'RBK-250 ZAB-2.5': {'precision': [_wae.WIDE], 'power': [_wpe.CLUSTER, _wpe.FRAGMENTATION]},
    'RBK-250-275 AO-1SCh': {'precision': [_wae.WIDE], 'power': [_wpe.CLUSTER, _wpe.FRAGMENTATION]},
    'RBK-250 ShOAB-0.5': {'precision': [_wae.WIDE], 'power': [_wpe.CLUSTER, _wpe.FRAGMENTATION]},
    'RBK-500 ShOAB-0.5': {'precision': [_wae.WIDE], 'power': [_wpe.CLUSTER, _wpe.FRAGMENTATION]},
    'RBK-500 SPBE-D': {'precision': [_wae.WIDE], 'power': [_wpe.CLUSTER, _wpe.PENETRATION]},
    'RBK-500-255 PTAB-10-5': {'precision': [_wae.WIDE], 'power': [_wpe.CLUSTER, _wpe.PENETRATION]},
    'RBK-500U': {'precision': [_wae.WIDE], 'power': [_wpe.CLUSTER, _wpe.FRAGMENTATION]},
    # --- ROCKETS ---
    # Razzi non guidati HE / FRAG
    'Zuni-Mk71':   {'precision': [_wae.LOCALIZED], 'power': [_wpe.BLAST, _wpe.FRAGMENTATION]},
    'Hydra-70MK1': {'precision': [_wae.LOCALIZED], 'power': [_wpe.BLAST, _wpe.FRAGMENTATION]},
    'SNEB-253':    {'precision': [_wae.LOCALIZED], 'power': [_wpe.BLAST, _wpe.FRAGMENTATION]},
    'SNEB-256':    {'precision': [_wae.LOCALIZED], 'power': [_wpe.FRAGMENTATION]},
    'S-5 M':       {'precision': [_wae.LOCALIZED], 'power': [_wpe.FRAGMENTATION]},
    'S-8 OFP2':    {'precision': [_wae.LOCALIZED], 'power': [_wpe.FRAGMENTATION]},
    'S-24':        {'precision': [_wae.LOCALIZED], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},
    # Razzi non guidati HEAT / anticarro
    'Hydra-70MK5': {'precision': [_wae.LOCALIZED], 'power': [_wpe.PENETRATION, _wpe.HIGH_EXPLOSIVE]},
    'S-5 KO':      {'precision': [_wae.LOCALIZED], 'power': [_wpe.PENETRATION, _wpe.HIGH_EXPLOSIVE]},
    'S-8 KOM':     {'precision': [_wae.LOCALIZED], 'power': [_wpe.PENETRATION, _wpe.HIGH_EXPLOSIVE]},
    'S-13':        {'precision': [_wae.LOCALIZED], 'power': [_wpe.PENETRATION, _wpe.HIGH_EXPLOSIVE]},
    # Razzo guidato laser (alta precisione)
    'S-25L':       {'precision': [_wae.PRECISION], 'power': [_wpe.BLAST, _wpe.HIGH_EXPLOSIVE]},

    # --- CANNONS ---
    # Cannoni HE (frammentazione + esplosione)
    'M61A1':       {'precision': [_wae.LOCALIZED], 'power': [_wpe.HIGH_EXPLOSIVE, _wpe.FRAGMENTATION]},
    'M39A3':       {'precision': [_wae.LOCALIZED], 'power': [_wpe.HIGH_EXPLOSIVE, _wpe.FRAGMENTATION]},
    'Mk-12':       {'precision': [_wae.LOCALIZED], 'power': [_wpe.HIGH_EXPLOSIVE, _wpe.FRAGMENTATION]},
    'DEFA-554':    {'precision': [_wae.LOCALIZED], 'power': [_wpe.HIGH_EXPLOSIVE, _wpe.FRAGMENTATION]},
    'N-37':        {'precision': [_wae.LOCALIZED], 'power': [_wpe.HIGH_EXPLOSIVE, _wpe.FRAGMENTATION]},
    'NR-30':       {'precision': [_wae.LOCALIZED], 'power': [_wpe.HIGH_EXPLOSIVE, _wpe.FRAGMENTATION]},
    'GSh-30-1':    {'precision': [_wae.LOCALIZED], 'power': [_wpe.HIGH_EXPLOSIVE, _wpe.FRAGMENTATION]},
    'GSh-30-2':    {'precision': [_wae.LOCALIZED], 'power': [_wpe.HIGH_EXPLOSIVE, _wpe.FRAGMENTATION]},
    'GSh-6-30':    {'precision': [_wae.LOCALIZED], 'power': [_wpe.HIGH_EXPLOSIVE, _wpe.FRAGMENTATION]},
    'Oerlikon-KCA':{'precision': [_wae.LOCALIZED], 'power': [_wpe.HIGH_EXPLOSIVE, _wpe.FRAGMENTATION]},
    # Cannoni AP / APFSDS (cinetico + frammentazione)
    'UPK-23':      {'precision': [_wae.LOCALIZED], 'power': [_wpe.KINETIC, _wpe.FRAGMENTATION]},
    'Gsh-23L':     {'precision': [_wae.LOCALIZED], 'power': [_wpe.KINETIC, _wpe.FRAGMENTATION]},
    'NR-23':       {'precision': [_wae.LOCALIZED], 'power': [_wpe.KINETIC, _wpe.FRAGMENTATION]},
    'GSh-6-23M':   {'precision': [_wae.LOCALIZED], 'power': [_wpe.KINETIC, _wpe.FRAGMENTATION]},
    'GAU-8/A':     {'precision': [_wae.LOCALIZED], 'power': [_wpe.KINETIC, _wpe.PENETRATION]},

    # --- MACHINE_GUNS ---
    'AN-M2':       {'precision': [_wae.LOCALIZED], 'power': [_wpe.KINETIC, _wpe.FRAGMENTATION]},
    'M3-Browning': {'precision': [_wae.LOCALIZED], 'power': [_wpe.KINETIC, _wpe.FRAGMENTATION]},
}

'''
RELOAD_PARAM = {

    'Automatic': 1,
    'Semi_Automatic': 0.7,
    'Manual': 0.4
}
'''

def get_weapon(model: str) -> Optional[Dict[str, Any]]:
    """
    Returns the weapon category ("BOMBS", "MISSILES_AAM", ....), weapons type ("cluster_bomb", ASM, ...) and weapon data dictionary for a given weapon model, by looking it up in the AIR_WEAPONS data structure.

    Restituisce la categoria dell'arma ("BOMBS", "MISSILES_AAM", ....), il tipo ("cluster_bomb", ASM, ...) e il dizionario dei dati per un dato modello di arma, cercandolo nella struttura dati AIR_WEAPONS.
    
    :param model: model of weapon to check / il modello dell'arma da verificare
    :type model: str
    :return: Dict with keys: weapon_category, weapon_type and weapond data dictionary of weapon if found, None otherwise / Dizionario con le chiavi weapon_category, weapon_type and weapond data dictionary dell'arma se trovato, None altrimenti
    :rtype: Optional[Dict[str, Any]]
    """
    
    if not isinstance(model, str):
        raise TypeError(f"model is not str, got {type(model).__name__}")    

    for weapons_key, weapons in AIR_WEAPONS.items():
        if model in weapons:
            return {"weapons_category": weapons_key, "weapons_type": weapons[model].get('type', 'type_not_specified'), "weapons_data": weapons[model]}

    return None

def is_missile(model: str) -> bool:
    """
    Checks if the given model is a missile, by looking it up in the AIR_WEAPONS data structure.

    Controlla se il modello dato è un missile, cercandolo nella struttura dati AIR_WEAPONS.
    
    :param model: model of weapon to check / il modello dell'arma da verificare
    :type model: str
    :return: True if the model is a missile, False otherwise / True se il modello è un missile, False altrimenti
    :rtype: bool
    """
    
    if not isinstance(model, str):
        raise TypeError(f"model is not str, got {type(model).__name__}")    

    weapon_name = 'MISSILES_AAM'    
    weapon = AIR_WEAPONS[weapon_name].get(model)#

    if not weapon:
        weapon_name = 'MISSILES_ASM'
        weapon = AIR_WEAPONS[weapon_name].get(model)#

    return weapon is not None

def is_bomb(model: str) -> bool:
    """
    Checks if the given model is a bomb, by looking it up in the AIR_WEAPONS data structure.

    Controlla se il modello dato è una bomba, cercandolo nella struttura dati AIR_WEAPONS.
    
    :param model: model of weapon to check / il modello dell'arma da verificare
    :type model: str
    :return: True if the model is a bomb, False otherwise / True se il modello è una bomba, False altrimenti
    :rtype: bool
    """
    
    if not isinstance(model, str):
        raise TypeError(f"model is not str, got {type(model).__name__}")    

    weapon_name = 'BOMBS'    
    weapon = AIR_WEAPONS[weapon_name].get(model)#

    return weapon is not None

def is_rocket(model: str) -> bool:
    """
    Checks if the given model is a rocket, by looking it up in the AIR_WEAPONS data structure.

    Controlla se il modello dato è un razzo, cercandolo nella struttura dati AIR_WEAPONS.
    
    :param model: model of weapon to check / il modello dell'arma da verificare
    :type model: str
    :return: True if the model is a rocket, False otherwise / True se il modello è un razzo, False altrimenti
    :rtype: bool
    """
    
    if not isinstance(model, str):
        raise TypeError(f"model is not str, got {type(model).__name__}")    

    weapon_name = 'ROCKETS'    
    weapon = AIR_WEAPONS[weapon_name].get(model)#

    return weapon is not None

def is_cannon(model: str) -> bool:
    """
    Checks if the given model is a cannon, by looking it up in the AIR_WEAPONS data structure.

    Controlla se il modello dato è un cannone, cercandolo nella struttura dati AIR_WEAPONS.
    
    :param model: model of weapon to check / il modello dell'arma da verificare
    :type model: str
    :return: True if the model is a cannon, False otherwise / True se il modello è un cannone, False altrimenti
    :rtype: bool
    """
    
    if not isinstance(model, str):
        raise TypeError(f"model is not str, got {type(model).__name__}")    

    weapon_name = 'CANNONS'    
    weapon = AIR_WEAPONS[weapon_name].get(model)#

    return weapon is not None

def is_machine_gun(model: str) -> bool:
    """
    Checks if the given model is a machine gun, by looking it up in the AIR_WEAPONS data structure.

    Controlla se il modello dato è una mitragliatrice, cercandolo nella struttura dati AIR_WEAPONS.
    
    :param model: model of weapon to check / il modello dell'arma da verificare
    :type model: str
    :return: True if the model is a machine gun, False otherwise / True se il modello è una mitragliatrice, False altrimenti
    :rtype: bool
    """
    
    if not isinstance(model, str):
        raise TypeError(f"model is not str, got {type(model).__name__}")    

    weapon_name = 'MACHINE_GUNS'    
    weapon = AIR_WEAPONS[weapon_name].get(model)#

    return weapon is not None   

def get_missiles_score(model: str) -> float:
    """
    Returns an effectiveness score for a missile, based on its key parameters and the weights defined in WEAPON_PARAM.

    Restituisce un punteggio di efficacia per un missile, basato sui suoi parametri chiave e sui pesi definiti in WEAPON_PARAM.
    
    :param model: model of missile / il modello del missile da valutare
    :type model: str
    :return: missile's score / punteggio di efficacia del missile, calcolato come somma pesata dei suoi parametri chiave
    :rtype: float
    """
    
    if not isinstance(model, str):
        raise TypeError(f"model is not str, got {type(model).__name__}")    

    weapon_name = 'MISSILES_AAM'    
    accuracy = 0.0
    destroy_capacity = 0.0
    count_task = 1

    weapon = AIR_WEAPONS[weapon_name].get(model)#

    if not weapon:
        weapon_name = 'MISSILES_ASM'
        weapon = AIR_WEAPONS[weapon_name].get(model)#

        if weapon:

            task = weapon.get("task")
            count_task = 0
            reference_efficiency_param = []

            #if task is None or task not in AIR_TASK:
            #    logger.error(f"weapon {model} has task {task} unknow")
            #    raise ValueError(f"weapon {model} has task {task} unknow")

            if "Strike" in task or 'Pinpoint_Strike' in task:
                count_task += 4
                reference_efficiency_param.extend([weapon.get('efficiency').get('Structure').get('med'),
                                                   weapon.get('efficiency').get('Structure').get('small'),
                                                   weapon.get('efficiency').get('Hard', {}).get('med'),
                                                   weapon.get('efficiency').get('Hard', {}).get('small')])

            if "CAS" in task:
                count_task += 8
                reference_efficiency_param.extend([weapon.get('efficiency').get('Armored').get('med'),
                                                   weapon.get('efficiency').get('Armored').get('small'),
                                                   weapon.get('efficiency').get('Armored').get('big'),
                                                   weapon.get('efficiency').get('Air_Defense').get('med'),
                                                   weapon.get('efficiency').get('Air_Defense').get('small'),
                                                   weapon.get('efficiency').get('Soft').get('big'),
                                                   weapon.get('efficiency').get('Soft').get('med'),
                                                   weapon.get('efficiency').get('Soft').get('small')])

            if "Anti_Ship" in task:
                count_task += 3
                reference_efficiency_param.extend([weapon.get('efficiency').get('ship').get('big'),
                                                   weapon.get('efficiency').get('ship').get('med'),
                                                   weapon.get('efficiency').get('ship').get('small')])

            if "SEAD" in task:
                count_task += 3
                reference_efficiency_param.extend([weapon.get('efficiency').get('Air_Defense').get('big'),
                                                   weapon.get('efficiency').get('Air_Defense').get('med'),
                                                   weapon.get('efficiency').get('Air_Defense').get('small')])
                
            if any(t in task for t in AIR_TO_AIR_TASK):
                count_task += 3
                reference_efficiency_param.extend([weapon.get('efficiency').get('Aircraft').get('big'),
                                                   weapon.get('efficiency').get('Aircraft').get('med'),
                                                   weapon.get('efficiency').get('Aircraft').get('small')])


            for i in range(count_task):
                if reference_efficiency_param[i]:
                    accuracy += reference_efficiency_param[i].get('accuracy', 0.0)
                    destroy_capacity += reference_efficiency_param[i].get('destroy_capacity', 0.0)

        else:
            logger.warning(f"weapon {model} unknow")
            return 0.0

    else:
        if weapon.get('seeker') == 'radar':
            weapon_name = 'MISSILES_AAM_RAD'
        elif weapon.get('seeker') == 'infrared':
            weapon_name = 'MISSILES_AAM_INF'
        
    weapon_power = 0.0

    for param_name, coeff_value in WEAPON_PARAM[weapon_name].items():
        param_value = weapon.get(param_name) or 0.0
        weapon_power += param_value * coeff_value

    if count_task > 0:
        weapon_power *= (1 + (accuracy + destroy_capacity) / (2 * count_task))
    return weapon_power

def get_bombs_score(model: str) -> float:
    """
    Returns an effectiveness score for a bomb, based on its key parameters and the weights defined in WEAPON_PARAM.

    Restituisce un punteggio di efficacia per una bomba, basato sui suoi parametri chiave e sui pesi definiti in WEAPON_PARAM.
    
    :param model: model of bomb / il modello della bomba da valutare
    :type model: str
    :return: bomb's score / punteggio di efficacia della bomba, calcolato come somma pesata dei suoi parametri chiave
    :rtype: float
    """
    
    if not isinstance(model, str):
        raise TypeError(f"model is not str, got {type(model).__name__}")    
    weapon_name = 'BOMBS'    
    weapon = AIR_WEAPONS[weapon_name].get(model)#
    
    if not weapon:
        logger.warning(f"weapon {model} unknow")
        return 0.0
    bomb_type = weapon.get('type', 'type_not_specified')

    if bomb_type == 'type_not_specified':
        logger.warning(f"weapon_type {model} - type_not_specified")
        return 0.0
    
    weapon_power = 0.0
    accuracy = 0.0
    destroy_capacity = 0.0

    if bomb_type in ["Bombs", "Guided bombs"]:
        reference_efficiency_param = [weapon.get('efficiency').get('Structure').get('med'), 
                                      weapon.get('efficiency').get('Structure').get('small'), 
                                      weapon.get('efficiency').get('Armored').get('med')]    
        
        if reference_efficiency_param[0]:
            accuracy += reference_efficiency_param[0].get('accuracy', 0.0)
            destroy_capacity += reference_efficiency_param[0].get('destroy_capacity', 0.0)    

        if reference_efficiency_param[1]:
            accuracy += reference_efficiency_param[1].get('accuracy', 0.0)
            destroy_capacity += reference_efficiency_param[1].get('destroy_capacity', 0.0)    

        if reference_efficiency_param[2]:
            accuracy += reference_efficiency_param[2].get('accuracy', 0.0)
            destroy_capacity += reference_efficiency_param[2].get('destroy_capacity', 0.0)    

        if bomb_type == 'Bombs':
            precision_factor = 1.0
                    
        elif bomb_type == 'Guided bombs':
            precision_factor = 1.2
        
        
    elif bomb_type == 'Cluster bombs':
        reference_efficiency_param = [weapon.get('efficiency').get('Soft').get('med'), 
                                      weapon.get('efficiency').get('Soft').get('small'), 
                                      weapon.get('efficiency').get('Armored').get('med')]    
        
        if reference_efficiency_param[0]:
            accuracy += reference_efficiency_param[0].get('accuracy', 0.0)
            destroy_capacity += reference_efficiency_param[0].get('destroy_capacity', 0.0)    

        if reference_efficiency_param[1]:
            accuracy += reference_efficiency_param[1].get('accuracy', 0.0)
            destroy_capacity += reference_efficiency_param[1].get('destroy_capacity', 0.0)    

        if reference_efficiency_param[2]:
            accuracy += reference_efficiency_param[2].get('accuracy', 0.0)
            destroy_capacity += reference_efficiency_param[2].get('destroy_capacity', 0.0)

        precision_factor = 0.8
            
    for param_name, coeff_value in WEAPON_PARAM[weapon_name].items():
        param_value = weapon.get(param_name, 0.0)        
        weapon_power +=  param_value * coeff_value

    return weapon_power * precision_factor * ( 1 + (accuracy + destroy_capacity ) / 6 )

def get_rockets_score(model: str) -> float:
    """
    returns rocket score (same logic as get_missiles_score)

    Args:
        model (str): rocket model

    Returns:
        float: rocket score
    """
    if not isinstance(model, str):
        raise TypeError(f"model is not str, got {type(model).__name__}")

    weapon_name = 'ROCKETS'
    weapon = AIR_WEAPONS[weapon_name].get(model)

    if not weapon:
        logger.warning(f"weapon {weapon_name} {model} unknow")
        return 0.0

    weapon_power = 0.0
    accuracy = 0.0
    destroy_capacity = 0.0

    reference_efficiency_param = [weapon.get('efficiency').get('Structure').get('small'), 
                                  weapon.get('efficiency').get('Armored').get('med'), 
                                  weapon.get('efficiency').get('Armored').get('small'), 
                                  weapon.get('efficiency').get('Air_Defense').get('med'),
                                  weapon.get('efficiency').get('Soft').get('med')]    
        
    if reference_efficiency_param[0]:
        accuracy += reference_efficiency_param[0].get('accuracy', 0.0)
        destroy_capacity += reference_efficiency_param[0].get('destroy_capacity', 0.0)    

    if reference_efficiency_param[1]:
        accuracy += reference_efficiency_param[1].get('accuracy', 0.0)
        destroy_capacity += reference_efficiency_param[1].get('destroy_capacity', 0.0)    

    if reference_efficiency_param[2]:
        accuracy += reference_efficiency_param[2].get('accuracy', 0.0)
        destroy_capacity += reference_efficiency_param[2].get('destroy_capacity', 0.0)   
    
    if reference_efficiency_param[2]:
        accuracy += reference_efficiency_param[2].get('accuracy', 0.0)
        destroy_capacity += reference_efficiency_param[2].get('destroy_capacity', 0.0)   

    if reference_efficiency_param[3]:
        accuracy += reference_efficiency_param[3].get('accuracy', 0.0)
        destroy_capacity += reference_efficiency_param[3].get('destroy_capacity', 0.0)   

    
    for param_name, coeff_value in WEAPON_PARAM[weapon_name].items():

        if param_name == 'warhead_type':
            
            warhead_type = weapon.get(param_name, 'unknown')

            if warhead_type == 'unknown':
                logger.warning(f"weapon {weapon_name} {model} weapon_warhead_type unknow")
                warhead_value = 0.5  # default value for unknown warhead type
            else:
                warhead_value = WARHEAD_TYPE_PARAM.get(warhead_type)  # default 0.5 if warhead type is unknown

            weapon_power += warhead_value * coeff_value

        else:
            weapon_power +=  weapon[param_name] * coeff_value

    return weapon_power * ( 1 + (accuracy + destroy_capacity) / 10 )

def get_cannons_score(model: str) -> float:
    """
    returns cannon score (same logic as get_missiles_score)

    Args:
        model (str): cannon model

    Returns:
        float: cannon score
    """
    if not isinstance(model, str):
        raise TypeError(f"model is not str, got {type(model).__name__}")

    weapon_name = 'CANNONS'
    weapon = AIR_WEAPONS[weapon_name].get(model)

    if not weapon:
        logger.warning(f"weapon {weapon_name} {model} unknow")
        return 0.0

    weapon_power = 0.0
    accuracy = 0.0
    destroy_capacity = 0.0

    reference_efficiency_param = [weapon.get('efficiency').get('Armored').get('med'), 
                                  weapon.get('efficiency').get('Armored').get('small'), 
                                  weapon.get('efficiency').get('Air_Defense').get('small'), 
                                  weapon.get('efficiency').get('Soft').get('med')]    
        
    if reference_efficiency_param[0]:
        accuracy += reference_efficiency_param[0].get('accuracy', 0.0)
        destroy_capacity += reference_efficiency_param[0].get('destroy_capacity', 0.0)    

    if reference_efficiency_param[1]:
        accuracy += reference_efficiency_param[1].get('accuracy', 0.0)
        destroy_capacity += reference_efficiency_param[1].get('destroy_capacity', 0.0)    

    if reference_efficiency_param[2]:
        accuracy += reference_efficiency_param[2].get('accuracy', 0.0)
        destroy_capacity += reference_efficiency_param[2].get('destroy_capacity', 0.0)   
    
    if reference_efficiency_param[2]:
        accuracy += reference_efficiency_param[2].get('accuracy', 0.0)
        destroy_capacity += reference_efficiency_param[2].get('destroy_capacity', 0.0)

    for param_name, coeff_value in WEAPON_PARAM[weapon_name].items():
        weapon_power +=  weapon[param_name] * coeff_value

    return weapon_power * ( 1 + (accuracy + destroy_capacity ) / 8)

def get_machine_guns_score(model: str) -> float:
    """
    returns machine gun score (same logic as get_missiles_score)

    Args:
        model (str): machine gun model

    Returns:
        float: machine gun score
    """
    if not isinstance(model, str):
        raise TypeError(f"model is not str, got {type(model).__name__}")

    weapon_name = 'MACHINE_GUNS'
    weapon = AIR_WEAPONS[weapon_name].get(model)

    if not weapon:
        logger.warning(f"weapon {weapon_name} {model} unknow")
        return 0.0

    weapon_power = 0.0

    for param_name, coeff_value in WEAPON_PARAM[weapon_name].items():
        weapon_power +=  weapon[param_name] * coeff_value

    return weapon_power

def get_weapon_score(model: str) -> float:
    """
    Returns an effectiveness score for a weapon, based on its type and key parameters.

    Restituisce un punteggio di efficacia per un'arma, basato sul suo tipo e sui suoi parametri chiave.
    
    :param model: model of weapon / il modello dell'arma da valutare
    :type model: str
    :return: weapon's score / punteggio di efficacia dell'arma, calcolato come somma pesata dei suoi parametri chiave
    :rtype: float
    """
    if not isinstance(model, str):
        raise TypeError(f"model is not str, got {type(model).__name__}")    


    weapon_dict = get_weapon(model)
    weapon_category = weapon_dict.get('weapons_category') if weapon_dict else 'unknown'

    if weapon_category == 'MISSILES_AAM' or weapon_category == 'MISSILES_ASM':
        return get_missiles_score(model)
    elif weapon_category == 'BOMBS':
        return get_bombs_score(model)
    elif weapon_category == 'ROCKETS':
        return get_rockets_score(model)
    elif weapon_category == 'CANNONS':
        return get_cannons_score(model)
    elif weapon_category == 'MACHINE_GUNS':
        return get_machine_guns_score(model)        
    elif weapon_category == 'unknown':
        logger.warning(f"weapon {model} dict is None, return 0.0")
        return 0.0
    else:
        logger.error(f"weapon {model} category unknow, return 0.0")
        return 0.0
    
def get_weapon_score_target(model: str, target_type: List, target_dimension: List) -> float:
    """
    Returns an effectiveness score for a weapons against a list of specific target, based on the weapons's parameters and the target's characteristics.

    Restituisce un punteggio di efficacia per una bomba valutando gli effetti in base ad una lista di bersagli con dimensioni specificate in una lista. Il calcolo è basato sui parametri della bomba e sulle caratteristiche del bersaglio.
    
    :param model: model of WEAPON / il modello dell'ARMA da valutare
    :type model: str
    :param target_type: type of target (e.g., 'Soft', 'Armored', 'Structure') / tipo di bersaglio (es. 'Soft', 'Armored', 'Structure')
    :type target_type: List
    :param target_dimension: dimension of target (e.g., 'small', 'medium', 'large') / dimensione del bersaglio (es. 'small', 'medium', 'large')
    :type target_dimension: List
    :return: weapon's score against the target / punteggio di efficacia della bomba contro il bersaglio, calcolato come prodotto del punteggio base della bomba e dell'efficacia della testata contro quel tipo e dimensione di bersaglio
    :rtype: float
    """
    
    if not isinstance(model, str):
        raise TypeError(f"model is not str, got {type(model).__name__}")    


    weapon_dict = get_weapon(model)

    #weapon = AIR_WEAPONS[weapon_type].get(model)#
    
    if not weapon_dict:
        logger.warning(f"weapon {model} unknow")
        return 0.0
    else:        
    #    if weapon_dict.get('weapons_category') == 'MISSILES_AAM':
    #        logger.warning(f"weapon {model} is a a2a missile, get_weapon_score_target is not implemented for missiles yet, return 0.0")
    #        return 0.0
    
        logger.debug(f"weapon {model} found in category {weapon_dict['weapons_category']} with type {weapon_dict['weapons_type']}")
    
    weapon = weapon_dict.get('weapons_data', {})
    score = 0.0
    target_evaluation_count = 0

    for t_type in target_type:

        t_type = get_weapon_target_class(t_type)

        for t_dim in target_dimension:

            if t_dim not in DIMENSION_CLASSES:
                raise ValueError(f"target_dimension {t_dim!r} non valido, got {target_dimension}. Valori consentiti: {DIMENSION_CLASSES}")

            efficiency_param = weapon.get('efficiency', {}).get(t_type, {}).get(t_dim, {})
            accuracy = efficiency_param.get('accuracy', 0.0)
            destroy_capacity = efficiency_param.get('destroy_capacity', 0.0)
            score += accuracy * destroy_capacity
            target_evaluation_count += 1

    return score / target_evaluation_count if target_evaluation_count > 0 else 0.0

def get_weapon_efficiency(model: str, target_data: Dict[str, float]) -> Dict[str, float]:
    """Returns the efficiency ()'accuracy', 'destroy_capacity') of a weapon against a list of specific target, based on the weapon's parameters and the target's characteristics."""

    """ target_data = {
                    'Soft':     {   
                                    'big': 3, # asset number of that type and dimension, used to weight the efficiency of the weapon against that type and dimension of target in the final score calculation
                                    'med': 5,
                                    'small': 10
                                },
                    'Armored':  {
                                    'big': 2,
                                    'med': 4,
                                    'small': 10
                                },
                    'Structure':{
                                    'big': 3,
                                    'med': 6,
                                    'small': 12
                                },
            }"""
    
    if not isinstance(model, str):
        raise TypeError(f"model is not str, got {type(model).__name__}")

    result = get_weapon(model)

    if result is None:
        logger.warning(f"weapon {model} unknown, return None")
        return None

    weapons_category = result.get('weapons_category', None)
    weapons_type     = result.get('weapons_type',     None)
    weapon_data      = result.get('weapons_data',     None)

    if not isinstance(target_data, dict):
        raise TypeError(f"target_data is not dict, got {type(target_data).__name__}")

    if not weapons_category or not weapons_type or not weapon_data:
        logger.warning(f"weapon {model} unknown, return None")
        return None
    
    #if weapons_category == 'MISSILES_AAM':
    #    logger.warning(f"weapon {model} is a a2a missile, get_weapon_efficiency is not implemented for missiles, return None")
    #    return None    
    weapon_efficiency = weapon_data.get('efficiency', None)

    if not weapon_efficiency:
        logger.warning(f"weapon {model} has no efficiency data, return None")
        return None    
    efficiency = {}

    for target_type, dimensions in target_data.items():

        if target_type not in TARGET_CLASSIFICATION:
            logger.warning(f"target_type {target_type} unknow, got {target_data}. Continue with next target type.")
            continue
        efficiency[target_type] = {}

        for target_dimension in dimensions.keys():

            if target_dimension not in TARGET_DIMENSION:
                logger.warning(f"target_dimension {target_dimension} unknow, got {target_data}. Continue with next target dimension.")
                continue
            dimension = weapon_efficiency.get(target_type, {}).get(target_dimension, None)

            if not dimension:
                logger.warning(f"weapon {model} has no efficiency data for target_type {target_type} and target_dimension {target_dimension}, set efficiency to 0.0")
                efficiency[target_type][target_dimension] = {'accuracy': 0.0, 'destroy_capacity': 0.0}
            else:
                efficiency[target_type][target_dimension] = dimension

    return efficiency

def is_weapon_introduced(model: str, year: int) -> bool:
    """
    Checks if a weapon model was introduced in service by a given year.

    Controlla se un modello di arma è stato introdotto in servizio entro un dato anno.
    
    :param model: model of weapon to check / il modello dell'arma da verificare
    :type model: str
    :param year: year to check against / anno di riferimento per il controllo
    :type year: int
    :return: True if the weapon was introduced in service by the given year, False otherwise / True se l'arma è stata introdotta in servizio entro l'anno dato, False altrimenti
    :rtype: bool
    """
    
    if not isinstance(model, str):
        raise TypeError(f"model is not str, got {type(model).__name__}")    
    if not isinstance(year, int):
        raise TypeError(f"year is not int, got {type(year).__name__}")    

    weapon_dict = get_weapon(model)

    if not weapon_dict:
        logger.warning(f"weapon {model} unknow")
        return True # Restituisce True per evitare che in un confronto tra dispositivi assegnati a piloni ma non inseriti nel database delle armi  

    weapon_data = weapon_dict.get('weapons_data', {})
    start_service = weapon_data.get('start_service', None)

    if start_service is None:
        logger.warning(f"weapon {model} has no start_service data, return False")
        return False

    return start_service <= year

def get_weapon_cost(model: str) -> float:
    
    if not isinstance(model, str):
        raise TypeError(f"model is not str, got {type(model).__name__}")  
    
    weapon_dict = get_weapon(model)

    if not weapon_dict:
        logger.warning(f"weapon {model} unknow, return 0")
        return 0.0
    
    weapon_data = weapon_dict.get('weapons_data', {})
    cost = weapon_data.get('cost', None)

    if cost is None:
        logger.warning(f"weapon {model} has no cost data, return 0")
        return 0.0
    
    return cost



AIR_WEAPONS = {
   
    'MISSILES_AAM': {
        "AIM-54A-MK47": {
            "type": "AAM",
            "model": "AIM-54A-MK47",
            "users": ["USA", "Iran"],
            "seeker": "radar",
            "task": ["A2A"],
            "start_service": 1974,
            "end_service": 2004,
            "cost": 400,
            "warhead": 61,
            "reliability": 0.8,
            "range": 160,
            "semiactive_range": 130,
            "active_range": 18,
            "max_height": 24.8,
            "max_speed": 3.8,
            "manouvrability": 0.6,
            "accuracy": 0.75,
            "perc_efficiency_variability": 0.1,
            "efficiency": {  
                "Aircraft": {
                    "big": {"accuracy": 1, "destroy_capacity": 1},
                    "med": {"accuracy": 1, "destroy_capacity": 1},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1},
                }              
            },
        },
        "AIM-54A-MK60": {
            "type": "AAM",
            "model": "AIM-54A-MK60",
            "users": ["USA", "Iran"],
            "seeker": "radar",
            "task": ["A2A"],
            "start_service": 1975,
            "end_service": 2004,
            "cost": 400,
            "warhead": 61,
            "reliability": 0.8,
            "range": 160,
            "semiactive_range": 130,
            "active_range": 18,
            "max_height": 24.8,
            "max_speed": 3.8,
            "manouvrability": 0.6,
            "accuracy": 0.75,
            "perc_efficiency_variability": 0.10,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 1.0, "destroy_capacity": 1.0},
                    "med": {"accuracy": 1.0, "destroy_capacity": 1.0},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1.0},
                }
            },
        },
        "AIM-54C-MK47": {
            "type": "AAM",
            "model": "AIM-54C-MK47",
            "users": ["USA", "Iran"],
            "seeker": "radar",
            "task": ["A2A"],
            "start_service": 1982,
            "end_service": 2004,
            "cost": 477,
            "warhead": 61,
            "reliability": 0.8,
            "range": 160,
            "semiactive_range": 148,
            "active_range": 18,
            "max_height": 24.8,
            "max_speed": 4.5,
            "manouvrability": 0.73,
            "accuracy": 0.8,
            "perc_efficiency_variability": 0.08,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 1.0, "destroy_capacity": 1.0},
                    "med": {"accuracy": 1.0, "destroy_capacity": 1.0},
                    "small": {"accuracy": 0.97, "destroy_capacity": 1.0},
                }
            },
        },
        "AIM-54C-MK60": {
            "type": "AAM",
            "model": "AIM-54C-MK60",
            "users": ["USA", "Iran"],
            "seeker": "radar",
            "task": ["A2A"],
            "start_service": 1982,
            "end_service": 2004,
            "cost": 477,
            "warhead": 61,
            "reliability": 0.8,
            "range": 160,
            "semiactive_range": 148,
            "active_range": 18,
            "max_height": 24.8,
            "max_speed": 4.5,
            "manouvrability": 0.73,
            "accuracy": 0.8,
            "perc_efficiency_variability": 0.08,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 1.0, "destroy_capacity": 1.0},
                    "med": {"accuracy": 1.0, "destroy_capacity": 1.0},
                    "small": {"accuracy": 0.97, "destroy_capacity": 1.0},
                }
            },
        },
        "AIM-7E": {
            "type": "AAM",
            "model": "AIM-7E",
            "users": ["USA", "UK", "Germany", "Italy", "Japan", "Turkey", "Greece", "Israel", "South Korea", "Taiwan"],
            "seeker": "radar",
            "task": ["A2A"],
            "start_service": 1970,
            "end_service": None,
            "cost": 125,
            "warhead": 40,
            "reliability": 0.8,
            "range": 45,
            "semiactive_range": 45,
            "active_range": None,
            "max_height": 18,
            "max_speed": 3,
            "manouvrability": 0.6,
            "accuracy": 0.6,
            "perc_efficiency_variability": 0.15,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.75, "destroy_capacity": 1.0},
                    "med": {"accuracy": 0.60, "destroy_capacity": 1.0},
                    "small": {"accuracy": 0.45, "destroy_capacity": 1.0},
                }
            },
        },
        "AIM-7F": {
            "type": "AAM",
            "model": "AIM-7F",
            "users": ["USA", "UK", "Germany", "Italy", "Japan", "Turkey", "Greece", "Israel", "South Korea", "Taiwan"],
            "seeker": "radar",
            "task": ["A2A"],
            "start_service": 1975,
            "end_service": None,
            "cost": 130,
            "warhead": 40,
            "reliability": 0.8,
            "range": 70,
            "semiactive_range": 70,
            "active_range": None,
            "max_height": 18,
            "max_speed": 3,
            "manouvrability": 0.6,
            "accuracy": 0.65,
            "perc_efficiency_variability": 0.13,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.80, "destroy_capacity": 1.0},
                    "med": {"accuracy": 0.65, "destroy_capacity": 1.0},
                    "small": {"accuracy": 0.50, "destroy_capacity": 1.0},
                }
            },
        },
        "AIM-7M": {
            "type": "AAM",
            "model": "AIM-7M",
            "users": ["USA", "UK", "Germany", "Italy", "Japan", "Turkey", "Greece", "Israel", "South Korea", "Taiwan", "Saudi Arabia"],
            "seeker": "radar",
            "task": ["A2A"],
            "start_service": 1982,
            "end_service": None,
            "cost": 150,
            "warhead": 40,
            "reliability": 0.8,
            "range": 70,
            "semiactive_range": 70,
            "active_range": None,
            "max_height": 18,
            "max_speed": 3,
            "manouvrability": 0.65,
            "accuracy": 0.7,
            "perc_efficiency_variability": 0.10,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 1.0},
                    "med": {"accuracy": 0.70, "destroy_capacity": 1.0},
                    "small": {"accuracy": 0.55, "destroy_capacity": 1.0},
                }
            },
        },
        "AIM-7MH": {
            "type": "AAM",
            "model": "AIM-7MH",
            "users": ["USA", "UK", "Germany", "Italy", "Japan", "Turkey", "Greece", "Israel", "South Korea", "Taiwan", "Saudi Arabia"],
            "seeker": "radar",
            "task": ["A2A"],
            "start_service": 1985,
            "end_service": None,
            "cost": 160,
            "warhead": 40,
            "reliability": 0.8,
            "range": 70,
            "semiactive_range": 70,
            "active_range": None,
            "max_height": 18,
            "max_speed": 3,
            "manouvrability": 0.66,
            "accuracy": 0.72,
            "perc_efficiency_variability": 0.10,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.87, "destroy_capacity": 1.0},
                    "med": {"accuracy": 0.72, "destroy_capacity": 1.0},
                    "small": {"accuracy": 0.57, "destroy_capacity": 1.0},
                }
            },
        },
        "AIM-7P": {
            "type": "AAM",
            "model": "AIM-7P",
            "users": ["USA", "UK", "Germany", "Italy", "Japan", "Turkey", "Greece", "Israel", "South Korea", "Taiwan", "Saudi Arabia"],
            "seeker": "radar",
            "task": ["A2A"],
            "start_service": 1987,
            "end_service": None,
            "cost": 170,
            "warhead": 40,
            "reliability": 0.8,
            "range": 70,
            "semiactive_range": 70,
            "active_range": None,
            "max_height": 18,
            "max_speed": 3,
            "manouvrability": 0.7,
            "accuracy": 0.75,
            "perc_efficiency_variability": 0.10,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.90, "destroy_capacity": 1.0},
                    "med": {"accuracy": 0.75, "destroy_capacity": 1.0},
                    "small": {"accuracy": 0.60, "destroy_capacity": 1.0},
                }
            },
        },
        "AIM-9B": {
            "type": "AAM",
            "model": "AIM-9B",
            "users": ["USA", "UK", "Germany", "France", "Italy", "Japan", "Turkey", "Greece", "Israel", "Taiwan", "South Korea"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 1956,
            "end_service": None,
            "cost": 60,
            "warhead": 4.5,
            "reliability": 0.5,
            "range": 4.6,
            "max_height": 18,
            "max_speed": 1.7,
            "manouvrability": 0.5,
            "accuracy": 0.45,
            "perc_efficiency_variability": 0.20,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.50, "destroy_capacity": 0.35},
                    "med": {"accuracy": 0.45, "destroy_capacity": 0.70},
                    "small": {"accuracy": 0.30, "destroy_capacity": 1.0},
                }
            },
        },
        "AIM-9P": {
            "type": "AAM",
            "model": "AIM-9P",
            "users": ["USA", "UK", "Germany", "Italy", "Japan", "Turkey", "Greece", "Israel", "Taiwan", "South Korea", "Indonesia", "Pakistan"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 1975,
            "end_service": None,
            "cost": 70,
            "warhead": 4.5,
            "reliability": 0.6,
            "range": 18.5,
            "max_height": 18,
            "max_speed": 2,
            "manouvrability": 0.5,
            "accuracy": 0.55,
            "perc_efficiency_variability": 0.18,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.60, "destroy_capacity": 0.35},
                    "med": {"accuracy": 0.55, "destroy_capacity": 0.70},
                    "small": {"accuracy": 0.40, "destroy_capacity": 1.0},
                }
            },
        },
        "AIM-9P5": {
            "type": "AAM",
            "model": "AIM-9P5",
            "users": ["USA", "Germany", "Italy", "Turkey", "Greece", "Israel", "Taiwan", "South Korea", "Indonesia"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 1975,
            "end_service": None,
            "cost": 73,
            "warhead": 4.5,
            "reliability": 0.6,
            "range": 18.5,
            "max_height": 18,
            "max_speed": 2,
            "manouvrability": 0.6,
            "accuracy": 0.58,
            "perc_efficiency_variability": 0.17,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.63, "destroy_capacity": 0.35},
                    "med": {"accuracy": 0.58, "destroy_capacity": 0.70},
                    "small": {"accuracy": 0.43, "destroy_capacity": 1.0},
                }
            },
        },
        "AIM-9L": {
            "type": "AAM",
            "model": "AIM-9L",
            "users": ["USA", "UK", "Germany", "Italy", "Japan", "Turkey", "Greece", "Israel", "Taiwan", "South Korea", "Saudi Arabia", "Australia"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 1975,
            "end_service": None,
            "cost": 75,
            "warhead": 9.4,
            "reliability": 0.6,
            "range": 18.5,
            "max_height": 18,
            "max_speed": 2.5,
            "manouvrability": 0.7,
            "accuracy": 0.7,
            "perc_efficiency_variability": 0.12,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.80, "destroy_capacity": 0.70},
                    "med": {"accuracy": 0.70, "destroy_capacity": 0.95},
                    "small": {"accuracy": 0.60, "destroy_capacity": 1.0},
                }
            },
        },
        "AIM-9M": {
            "type": "AAM",
            "model": "AIM-9M",
            "users": ["USA", "UK", "Germany", "Italy", "Japan", "Turkey", "Greece", "Israel", "Taiwan", "South Korea", "Saudi Arabia", "Australia"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 1982,
            "end_service": None,
            "cost": 80,
            "warhead": 9.4,
            "reliability": 0.6,
            "range": 18.5,
            "max_height": 18,
            "max_speed": 2.5,
            "manouvrability": 0.7,
            "accuracy": 0.75,
            "perc_efficiency_variability": 0.10,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.70},
                    "med": {"accuracy": 0.75, "destroy_capacity": 0.95},
                    "small": {"accuracy": 0.65, "destroy_capacity": 1.0},
                }
            },
        },
        "AIM-9X": {
            "type": "AAM",
            "model": "AIM-9X",
            "users": ["USA", "UK", "Germany", "Italy", "Japan", "Turkey", "Greece", "Israel", "Taiwan", "South Korea", "Saudi Arabia", "Australia", "Poland"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 2003,
            "end_service": None,
            "cost": 100,
            "warhead": 9.4,
            "reliability": 0.6,
            "range": 37,
            "max_height": 25,
            "max_speed": 2.9,
            "manouvrability": 0.9,
            "accuracy": 0.9,
            "perc_efficiency_variability": 0.07,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.95, "destroy_capacity": 0.70},
                    "med": {"accuracy": 0.90, "destroy_capacity": 0.95},
                    "small": {"accuracy": 0.85, "destroy_capacity": 1.0},
                }
            },
        },
        "R-550": {
            "type": "AAM",
            "model": "R-550",
            "users": ["France", "Argentina", "Brazil", "Chile", "Ecuador", "Egypt", "India", "Iraq", "Kuwait", "Pakistan", "Peru", "Qatar", "UAE"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 1975,
            "end_service": None,
            "cost": 27.5,
            "warhead": 12.5,
            "reliability": 0.6,
            "range": 10,
            "max_height": 18,
            "max_speed": 2.8,
            "manouvrability": 0.6,
            "accuracy": 0.65,
            "perc_efficiency_variability": 0.13,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.72, "destroy_capacity": 0.75},
                    "med": {"accuracy": 0.65, "destroy_capacity": 0.95},
                    "small": {"accuracy": 0.52, "destroy_capacity": 1.0},
                }
            },
        },
        "R-530IR": {
            "type": "AAM",
            "model": "R-530IR",
            "users": ["France", "Argentina", "Australia", "Brazil", "Israel", "Pakistan", "South Africa", "Spain"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 1975,
            "end_service": None,
            "cost": 157,
            "warhead": 27,
            "reliability": 0.6,
            "range": 18,
            "max_height": 18,
            "max_speed": 3,
            "manouvrability": 0.6,
            "accuracy": 0.55,
            "perc_efficiency_variability": 0.15,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.60, "destroy_capacity": 0.95},
                    "med": {"accuracy": 0.55, "destroy_capacity": 1.0},
                    "small": {"accuracy": 0.40, "destroy_capacity": 1.0},
                }
            },
        },
        "R-530EM": {
            "type": "AAM",
            "model": "R-530EM",
            "users": ["France", "Argentina", "Australia", "Brazil", "Israel", "Pakistan", "South Africa", "Spain"],
            "seeker": "radar",
            "task": ["A2A"],
            "start_service": 1975,
            "end_service": None,
            "cost": 157,
            "warhead": 27,
            "reliability": 0.7,
            "range": 40,
            "semiactive_range": 40,
            "max_height": 20,
            "max_speed": 4,
            "manouvrability": 0.7,
            "accuracy": 0.6,
            "perc_efficiency_variability": 0.13,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.70, "destroy_capacity": 0.95},
                    "med": {"accuracy": 0.60, "destroy_capacity": 1.0},
                    "small": {"accuracy": 0.45, "destroy_capacity": 1.0},
                }
            },
        },
        "RB-24": {
            "type": "AAM",
            "model": "RB-24",
            "users": ["Sweden"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 1956,
            "end_service": None,
            "cost": 60,
            "warhead": 4.5,
            "reliability": 0.5,
            "range": 4.6,
            "max_height": 18,
            "max_speed": 1.7,
            "manouvrability": 0.5,
            "accuracy": 0.45,
            "perc_efficiency_variability": 0.20,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.50, "destroy_capacity": 0.35},
                    "med": {"accuracy": 0.45, "destroy_capacity": 0.70},
                    "small": {"accuracy": 0.30, "destroy_capacity": 1.0},
                }
            },
        },
        "RB-24J": {
            "type": "AAM",
            "model": "RB-24J",
            "users": ["Sweden"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 1975,
            "end_service": None,
            "cost": 75,
            "warhead": 4.5,
            "reliability": 0.6,
            "range": 18.5,
            "max_height": 18,
            "max_speed": 2,
            "manouvrability": 0.6,
            "accuracy": 0.6,
            "perc_efficiency_variability": 0.15,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.65, "destroy_capacity": 0.35},
                    "med": {"accuracy": 0.60, "destroy_capacity": 0.70},
                    "small": {"accuracy": 0.45, "destroy_capacity": 1.0},
                }
            },
        },
        "RB-74": {
            "type": "AAM",
            "model": "RB-74",
            "users": ["Sweden"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 1975,
            "end_service": None,
            "cost": 73,
            "warhead": 9.4,
            "reliability": 0.6,
            "range": 18.5,
            "max_height": 18,
            "max_speed": 2.5,
            "manouvrability": 0.7,
            "accuracy": 0.7,
            "perc_efficiency_variability": 0.12,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.80, "destroy_capacity": 0.70},
                    "med": {"accuracy": 0.70, "destroy_capacity": 0.95},
                    "small": {"accuracy": 0.60, "destroy_capacity": 1.0},
                }
            },
        },
        # red
        "R-13M": {
            "type": "AAM",
            "model": "R-13M",
            "users": ["USSR", "Russia", "Poland", "East Germany", "Czechoslovakia", "Cuba", "North Korea", "Vietnam", "Syria", "Egypt", "Iraq", "India"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 1974,
            "end_service": None,
            "cost": 70,  # k$
            "warhead": 5.5,  # kg
            "reliability": 0.6,
            "range": 15,  # km
            "max_height": 20,  # km
            "max_speed": 2.7,  # mach
            "manouvrability": 0.8,
            "accuracy": 0.55,
            "perc_efficiency_variability": 0.17,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.60, "destroy_capacity": 0.50},
                    "med": {"accuracy": 0.55, "destroy_capacity": 0.85},
                    "small": {"accuracy": 0.40, "destroy_capacity": 1.0},
                }
            },
        },
        "R-13M1": {
            "type": "AAM",
            "model": "R-13M1",
            "users": ["USSR", "Russia", "Poland", "East Germany", "Czechoslovakia", "Cuba", "North Korea", "Vietnam", "Syria", "Egypt", "Iraq", "India"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 1975,  # 1976
            "end_service": None,
            "cost": 77,  # k$
            "warhead": 5.5,  # kg
            "reliability": 0.6,
            "range": 17,  # km
            "max_height": 20,  # km
            "max_speed": 2.4,  # mach
            "manouvrability": 0.8,
            "accuracy": 0.58,
            "perc_efficiency_variability": 0.16,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.63, "destroy_capacity": 0.50},
                    "med": {"accuracy": 0.58, "destroy_capacity": 0.85},
                    "small": {"accuracy": 0.43, "destroy_capacity": 1.0},
                }
            },
        },
        "R-60": {
            "type": "AAM",
            "model": "R-60",
            "users": ["USSR", "Russia", "Poland", "East Germany", "Czechoslovakia", "Cuba", "North Korea", "Vietnam", "Syria", "Egypt", "Iraq", "India", "Libya", "Algeria"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 1974,
            "end_service": None,
            "cost": 50,  # k$
            "warhead": 3,  # kg
            "reliability": 0.6,
            "range": 8,  # km
            "max_height": 20,  # km
            "max_speed": 2.7,  # mach
            "manouvrability": 0.7,
            "accuracy": 0.6,
            "perc_efficiency_variability": 0.15,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.65, "destroy_capacity": 0.25},
                    "med": {"accuracy": 0.60, "destroy_capacity": 0.60},
                    "small": {"accuracy": 0.50, "destroy_capacity": 1.0},
                }
            },
        },
        "R-60M": {
            "type": "AAM",
            "model": "R-60M",
            "users": ["USSR", "Russia", "Poland", "East Germany", "Czechoslovakia", "Cuba", "North Korea", "Vietnam", "Syria", "Egypt", "Iraq", "India", "Libya", "Algeria"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 1974,  # 1982?
            "end_service": None,
            "cost": 60,  # k$
            "warhead": 3.5,  # kg
            "reliability": 0.6,
            "range": 8,  # km
            "max_height": 20,  # km
            "max_speed": 2.7,  # mach
            "manouvrability": 0.7,
            "accuracy": 0.65,
            "perc_efficiency_variability": 0.13,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.70, "destroy_capacity": 0.28},
                    "med": {"accuracy": 0.65, "destroy_capacity": 0.62},
                    "small": {"accuracy": 0.55, "destroy_capacity": 1.0},
                }
            },
        },
        "R-73": {
            "type": "AAM",
            "model": "R-73",
            "users": ["USSR", "Russia", "India", "China", "Malaysia", "Algeria", "Syria", "Iran", "North Korea", "Vietnam", "Cuba"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 1984,
            "end_service": None,
            "cost": 90,  # k$
            "warhead": 7.4,  # kg
            "reliability": 0.8,
            "range": 30,  # km
            "max_height": 20,  # km
            "max_speed": 2.7,  # mach
            "manouvrability": 0.85,
            "accuracy": 0.85,
            "perc_efficiency_variability": 0.08,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.90, "destroy_capacity": 0.60},
                    "med": {"accuracy": 0.85, "destroy_capacity": 0.90},
                    "small": {"accuracy": 0.78, "destroy_capacity": 1.0},
                }
            },
        },
        "R-3S": {  # aka K-13A
            "type": "AAM",
            "model": "R-3S",
            "users": ["USSR", "Russia", "China", "Poland", "East Germany", "Czechoslovakia", "Cuba", "North Korea", "Vietnam", "Syria", "Egypt", "Iraq", "India", "Libya", "Algeria"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 1960,
            "end_service": None,
            "cost": 30,  # k$
            "warhead": 8.8,  # kg
            "reliability": 0.6,
            "range": 8,  # km
            "max_height": 20,  # km
            "max_speed": 2.85,  # mach
            "manouvrability": 0.7,
            "accuracy": 0.45,
            "perc_efficiency_variability": 0.20,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.50, "destroy_capacity": 0.65},
                    "med": {"accuracy": 0.45, "destroy_capacity": 0.90},
                    "small": {"accuracy": 0.32, "destroy_capacity": 1.0},
                }
            },
        },
        "R-3R": {
            "type": "AAM",
            "model": "R-3R",
            "users": ["USSR", "Russia", "Poland", "East Germany", "Czechoslovakia", "Cuba", "North Korea", "Vietnam", "Syria", "Egypt", "Iraq", "India"],
            "seeker": "radar",
            "task": ["A2A"],
            "start_service": 1966,
            "end_service": None,
            "cost": 30,  # k$
            "warhead": 8.8,  # kg
            "reliability": 0.6,
            "range": 8,  # km
            "semiactive_range": 8,  # km
            "max_height": 20,  # km
            "max_speed": 2.85,  # mach
            "manouvrability": 0.7,
            "accuracy": 0.5,
            "perc_efficiency_variability": 0.20,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.60, "destroy_capacity": 0.65},
                    "med": {"accuracy": 0.50, "destroy_capacity": 0.90},
                    "small": {"accuracy": 0.38, "destroy_capacity": 1.0},
                }
            },
        },
        "R-24R": {
            "type": "AAM",
            "model": "R-24R",
            "users": ["USSR", "Russia", "India", "Syria", "Libya", "Iraq", "Algeria"],
            "seeker": "radar",
            "task": ["A2A"],
            "start_service": 1975,
            "end_service": 1992,
            "cost": 125,  # k$
            "warhead": 35,  # kg
            "reliability": 0.6,
            "range": 50,  # km
            "semiactive_range": 50,  # km
            "max_height": 25,  # km
            "max_speed": 3.42,  # mach
            "manouvrability": 0.7,
            "accuracy": 0.65,
            "perc_efficiency_variability": 0.12,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.75, "destroy_capacity": 1.0},
                    "med": {"accuracy": 0.65, "destroy_capacity": 1.0},
                    "small": {"accuracy": 0.50, "destroy_capacity": 1.0},
                }
            },
        },
        "R-24T": {
            "type": "AAM",
            "model": "R-24T",
            "users": ["USSR", "Russia", "India", "Syria", "Libya", "Iraq", "Algeria"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 1975,
            "end_service": 1992,
            "cost": 125,  # k$
            "warhead": 35,  # kg
            "reliability": 0.6,
            "range": 15,  # km
            "max_height": 25,  # km
            "max_speed": 3.42,  # mach
            "manouvrability": 0.7,
            "accuracy": 0.6,
            "perc_efficiency_variability": 0.13,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.68, "destroy_capacity": 1.0},
                    "med": {"accuracy": 0.60, "destroy_capacity": 1.0},
                    "small": {"accuracy": 0.46, "destroy_capacity": 1.0},
                }
            },
        },
        "R-40R": {
            "type": "AAM",
            "model": "R-40R",
            "users": ["USSR", "Russia", "Syria", "Libya", "Iraq", "Algeria", "North Korea"],
            "seeker": "radar",
            "task": ["A2A"],
            "start_service": 1972,
            "end_service": None,
            "cost": 200,  # k$
            "warhead": 70,  # kg
            "reliability": 0.6,
            "range": 50,  # km
            "semiactive_range": 50,  # km
            "max_height": 25,  # km
            "max_speed": 4.5,  # mach
            "manouvrability": 0.7,
            "accuracy": 0.6,
            "perc_efficiency_variability": 0.15,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.72, "destroy_capacity": 1.0},
                    "med": {"accuracy": 0.60, "destroy_capacity": 1.0},
                    "small": {"accuracy": 0.45, "destroy_capacity": 1.0},
                }
            },
        },
        "R-40T": {
            "type": "AAM",
            "model": "R-40T",
            "users": ["USSR", "Russia", "Syria", "Libya", "Iraq", "Algeria", "North Korea"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 1972,
            "end_service": None,
            "cost": 180,  # k$
            "warhead": 70,  # kg
            "reliability": 0.6,
            "range": 30,  # km
            "max_height": 25,  # km
            "max_speed": 4.5,  # mach
            "manouvrability": 0.7,
            "accuracy": 0.55,
            "perc_efficiency_variability": 0.17,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.65, "destroy_capacity": 1.0},
                    "med": {"accuracy": 0.55, "destroy_capacity": 1.0},
                    "small": {"accuracy": 0.40, "destroy_capacity": 1.0},
                }
            },
        },
        "R-27R": {
            "type": "AAM",
            "model": "R-27R",
            "users": ["USSR", "Russia", "Ukraine", "India", "China", "Malaysia", "Algeria", "Syria", "Iran", "Vietnam"],
            "seeker": "radar",
            "task": ["A2A"],
            "start_service": 1983,
            "end_service": None,
            "cost": 230,  # k$
            "warhead": 39,  # kg
            "reliability": 0.6,
            "range": 50,  # km
            "semiactive_range": 50,  # km
            "max_height": 25,  # km
            "max_speed": 4.5,  # mach
            "manouvrability": 0.7,
            "accuracy": 0.7,
            "perc_efficiency_variability": 0.10,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.82, "destroy_capacity": 1.0},
                    "med": {"accuracy": 0.70, "destroy_capacity": 1.0},
                    "small": {"accuracy": 0.55, "destroy_capacity": 1.0},
                }
            },
        },
        "R-27T": {
            "type": "AAM",
            "model": "R-27T",
            "users": ["USSR", "Russia", "Ukraine", "India", "China", "Malaysia", "Algeria", "Syria", "Iran", "Vietnam"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 1984,
            "end_service": None,
            "cost": 230,  # k$
            "warhead": 39,  # kg
            "reliability": 0.6,
            "range": 40,  # km
            "max_height": 25,  # km
            "max_speed": 4.5,  # mach
            "manouvrability": 0.7,
            "accuracy": 0.65,
            "perc_efficiency_variability": 0.12,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.75, "destroy_capacity": 1.0},
                    "med": {"accuracy": 0.65, "destroy_capacity": 1.0},
                    "small": {"accuracy": 0.52, "destroy_capacity": 1.0},
                }
            },
        },
        "R-27ER": {
            "type": "AAM",
            "model": "R-27ER",
            "users": ["USSR", "Russia", "Ukraine", "India", "China", "Malaysia", "Algeria", "Syria", "Iran", "Vietnam"],
            "seeker": "radar",
            "task": ["A2A"],
            "start_service": 1983,
            "end_service": None,
            "cost": 230,  # k$
            "warhead": 39,  # kg
            "reliability": 0.6,
            "range": 120,  # km
            "semiactive_range": 50,  # km
            "max_height": 25,  # km
            "max_speed": 4.5,  # mach
            "manouvrability": 0.7,
            "accuracy": 0.72,
            "perc_efficiency_variability": 0.09,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.83, "destroy_capacity": 1.0},
                    "med": {"accuracy": 0.72, "destroy_capacity": 1.0},
                    "small": {"accuracy": 0.57, "destroy_capacity": 1.0},
                }
            },
        },
        "R-27ET": {
            "type": "AAM",
            "model": "R-27ET",
            "users": ["USSR", "Russia", "Ukraine", "India", "China", "Malaysia", "Algeria", "Syria", "Iran", "Vietnam"],
            "seeker": "infrared",
            "task": ["A2A"],
            "start_service": 1984,
            "end_service": None,
            "cost": 230,  # k$
            "warhead": 39,  # kg
            "reliability": 0.6,
            "range": 130,  # km
            "max_height": 25,  # km
            "max_speed": 4.5,  # mach
            "manouvrability": 0.7,
            "accuracy": 0.68,
            "perc_efficiency_variability": 0.10,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.78, "destroy_capacity": 1.0},
                    "med": {"accuracy": 0.68, "destroy_capacity": 1.0},
                    "small": {"accuracy": 0.54, "destroy_capacity": 1.0},
                }
            },
        },

        "R-33": {
            "type": "AAM",
            "model": "R-33",
            "users": ["USSR", "Russia"],
            "seeker": "radar",
            "task": ["A2A"],
            "start_service": 1981,
            "end_service": None,
            "cost": 500,  # k$
            "warhead": 47,  # kg
            "reliability": 0.65,
            "range": 120,  # km
            "semiactive_range": 60,  # km
            "active_range": 20,  # km
            "max_height": 25,  # km
            "max_speed": 4.5,  # mach
            "manouvrability": 0.6,
            "accuracy": 0.7,
            "perc_efficiency_variability": 0.10,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.88, "destroy_capacity": 1.0},
                    "med": {"accuracy": 0.70, "destroy_capacity": 1.0},
                    "small": {"accuracy": 0.52, "destroy_capacity": 1.0},
                }
            },
        },

        "R-37": {
            "type": "AAM",
            "model": "R-37",
            "users": ["Russia"],
            "seeker": "radar",
            "task": ["A2A"],
            "start_service": 1994,
            "end_service": None,
            "cost": 1000,  # k$
            "warhead": 60,  # kg
            "reliability": 0.65,
            "range": 300,  # km
            "active_range": 40,  # km
            "max_height": 30,  # km
            "max_speed": 6.0,  # mach
            "manouvrability": 0.5,
            "accuracy": 0.72,
            "perc_efficiency_variability": 0.10,
            "efficiency": {
                "Aircraft": {
                    "big": {"accuracy": 0.88, "destroy_capacity": 1.0},
                    "med": {"accuracy": 0.72, "destroy_capacity": 1.0},
                    "small": {"accuracy": 0.55, "destroy_capacity": 1.0},
                }
            },
        },

        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_AAM.md; cost/efficiency stime B.
        "PL-12": {
            "type": 'AAM',
            "model": 'PL-12',
            "users": ['China', 'Pakistan', 'Myanmar'],
            "seeker": 'radar',
            "task": ['A2A'],
            "start_service": 2005,
            "end_service": None,
            "cost": 180,
            "warhead": 24,
            "reliability": 0.75,
            "range": 80,
            "semiactive_range": 50,
            "max_height": 21,
            "max_speed": 4.0,
            "manouvrability": 0.75,
            "accuracy": 0.8,
            "perc_efficiency_variability": 0.09,
            "efficiency": {
                'Aircraft': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 1.0,
                    },
                    'med': {
                        'accuracy': 0.72,
                        'destroy_capacity': 1.0,
                    },
                    'small': {
                        'accuracy': 0.57,
                        'destroy_capacity': 1.0,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_AAM.md; cost/efficiency stime B.
        "PL-5EII": {
            "type": 'AAM',
            "model": 'PL-5EII',
            "users": ['China', 'Pakistan', 'Bangladesh', 'Myanmar', 'Egypt', 'Iran', 'Sri Lanka', 'Sudan', 'Tanzania', 'Venezuela', 'Zimbabwe'],
            "seeker": 'infrared',
            "task": ['A2A'],
            "start_service": 1990,
            "end_service": None,
            "cost": 75,
            "warhead": 6,
            "reliability": 0.7,
            "range": 18,
            "max_height": 18,
            "max_speed": 2.5,
            "manouvrability": 0.72,
            "accuracy": 0.72,
            "perc_efficiency_variability": 0.12,
            "efficiency": {
                'Aircraft': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.65,
                    },
                    'med': {
                        'accuracy': 0.72,
                        'destroy_capacity': 0.92,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 1.0,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_AAM.md; cost/efficiency stime B.
        "PL-8A": {
            "type": 'AAM',
            "model": 'PL-8A',
            "users": ['China', 'Pakistan'],
            "seeker": 'infrared',
            "task": ['A2A'],
            "start_service": 1993,
            "end_service": None,
            "cost": 85,
            "warhead": 11,
            "reliability": 0.72,
            "range": 20,
            "max_height": 21,
            "max_speed": 3.5,
            "manouvrability": 0.78,
            "accuracy": 0.75,
            "perc_efficiency_variability": 0.14,
            "efficiency": {
                'Aircraft': {
                    'big': {
                        'accuracy': 0.82,
                        'destroy_capacity': 0.7,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.92,
                    },
                    'small': {
                        'accuracy': 0.68,
                        'destroy_capacity': 1.0,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_AAM.md; cost/efficiency stime B.
        "PL-8B": {
            "type": 'AAM',
            "model": 'PL-8B',
            "users": ['China', 'Pakistan'],
            "seeker": 'infrared',
            "task": ['A2A'],
            "start_service": 1989,
            "end_service": None,
            "cost": 95,
            "warhead": 11,
            "reliability": 0.78,
            "range": 20,
            "max_height": 21,
            "max_speed": 3.5,
            "manouvrability": 0.82,
            "accuracy": 0.78,
            "perc_efficiency_variability": 0.12,
            "efficiency": {
                'Aircraft': {
                    'big': {
                        'accuracy': 0.88,
                        'destroy_capacity': 0.75,
                    },
                    'med': {
                        'accuracy': 0.78,
                        'destroy_capacity': 0.93,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 1.0,
                    },
                },
            },
        },
    },
    # Campi per la regola dei bersagli intercettabili dalla difesa aerea (BI, blocco 1):
    # 'munition_class', 'ad_detectable', 'diameter_mm', 'mass_kg'. Letti dal motore: 'munition_class' e 'ad_detectable' da `Fire_Control` (regola BI, interruttore acceso di default dal 2026-12-01); 'diameter_mm' e 'mass_kg' non ancora.
    # Piano: Analysis/Document/Proposta_Bersagli_Intercettabili_Difesa_Aerea.md (§5.2);
    # valori e fonti: Analysis/Document/Proposta_Dati_Bersagli_Intercettabili.md (§10.2).
    # Sono stime di progetto [S] su dati di fonti aperte, non dati tarati: lunghezza esclusa dal metro.
    'MISSILES_ASM': {
        "RB-05A": {
            "type": "ASM",
            "model": "RB-05A",
            "munition_class": "tactical",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": False,  # STIMA [S]: zona grigia, flag approvato dall'utente il 2026-11-07 (Proposta_Dati_Bersagli_Intercettabili.md §6.7)
            "diameter_mm": 300,  # STIMA [S]: Astronautix, Wikipedia, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 305,  # STIMA [S]: AEF, Wikipedia en/sv (304 Astronautix), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["Sweden"],
            "seeker": "electro-optical",
            "task": ["Anti_Ship", "Strike", "SEAD"],
            "start_service": 1972,
            "end_service": 2005,
            "cost": 180,
            "warhead": 160,
            "reliability": 0.5,
            "range": 9,
            "speed": 340, # m/s
            "max_height": 18,
            "max_speed": 1,
            "manouvrability": 0.4,
            "perc_efficiency_variability": 0.2,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.9},
                    "med": {"accuracy": 0.75, "destroy_capacity": 1},
                    "small": {"accuracy": 0.65, "destroy_capacity": 1},
                },
                "Armored": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.8},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1},
                },
                "Hard": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.3},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.35},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.4},
                },
                "Structure": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.005},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.02},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.1},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.8},
                    "med": {"accuracy": 0.75, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1},
                },
                "Airbase": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1e-8},
                },
                "ship": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.6},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.8},
                    "small": {"accuracy": 0.5, "destroy_capacity": 1},
                },
            }
        },
        "RB-15F": {
            "type": "ASM",
            "model": "RB-15F",
            "munition_class": "anti_ship",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: metro del Maverick R1-K, voce non minore dell'Harpoon (esito T!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 500,  # STIMA [S]: Robotmuseum (scheda della F), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 565,  # STIMA [S]: Robotmuseum (scheda della F), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["Sweden"],
            "task": ["Anti_Ship"],
            "start_service": 1985,
            "end_service": None,
            "cost": 720,
            "warhead": 200,  # kg
            "range": 75,
            "max_speed": 306, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "ship": {
                    "big": {
                        "accuracy": 1,
                        "destroy_capacity": 0.6
                    },
                    "med": {
                        "accuracy": 1,
                        "destroy_capacity": 0.8
                    },
                    "small": {
                        "accuracy": 1,
                        "destroy_capacity": 1
                    }
                }
            }
        },
        "AGM-45": {
            "type": "ASM",
            "model": "AGM-45",
            "munition_class": "arm",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": False,  # STIMA [S]: metro del Maverick R1-K, voce non maggiore dell'ancora bassa (esito F!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 203,  # STIMA [S]: Wikipedia, d-s, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 177,  # STIMA [S]: Wikipedia, d-s, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["USA", "Israel", "UK"],
            "task": ["SEAD"],
            "start_service": 1966,
            "end_service": 1992,
            "cost": 32,
            "warhead": 66,
            "range": 10,
            "max_speed": 680, # m/s
            "perc_efficiency_variability": 0.2,
            "efficiency": {
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.7},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.8},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1}
                }
            }
        },
        "AGM-84A": {
            "type": "ASM",
            "model": "AGM-84A",
            "munition_class": "anti_ship",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: metro del Maverick R1-K, voce non minore dell'Harpoon (esito T!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 343,  # STIMA [S]: FAS, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 515.25,  # STIMA [S]: FAS, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["USA", "UK", "Germany", "Denmark", "Australia", "Japan", "South Korea", "Taiwan", "Egypt", "Saudi Arabia"],
            "task": ["Anti_Ship"],
            "start_service": 1970,
            "end_service": None,
            "cost": 720,
            "warhead": 221,
            "range": 50,
            "max_speed": 240, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "ship": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.6},
                    "med": {"accuracy": 1, "destroy_capacity": 0.8},
                    "small": {"accuracy": 1, "destroy_capacity": 1}
                }
            }
        },
        "AGM-88": {
            "type": "ASM",
            "model": "AGM-88",
            "munition_class": "arm",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": False,  # STIMA [S]: zona grigia, flag approvato dall'utente il 2026-11-07 (Proposta_Dati_Bersagli_Intercettabili.md §6.1)
            "diameter_mm": 254,  # STIMA [S]: Wikipedia, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 361,  # STIMA [S]: Wikipedia, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["USA", "Germany", "Italy", "Spain", "Greece", "Turkey", "Israel", "Australia", "South Korea", "Taiwan"],
            "task": ["SEAD"],
            "start_service": 1985,
            "end_service": None,
            "cost": 200,
            "warhead": 66,  # kg - WDU-21/B blast-fragmentation
            "range": 80,
            "max_speed": 680, # m/s
            "perc_efficiency_variability": 0.2,
            "efficiency": {
                "Air_Defense": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.77},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.88},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1}
                }
            }
        },
        "Kormoran": {
            "type": "ASM",
            "model": "Kormoran",
            "munition_class": "anti_ship",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: zona grigia, flag approvato dall'utente il 2026-11-07 (Proposta_Dati_Bersagli_Intercettabili.md §6.11)
            "diameter_mm": 340,  # STIMA [S]: missilery, CMANO 0.34 (344 Wikipedia, GlobalMilitary), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 600,  # STIMA [S]: Wikipedia, GlobalMilitary, CMANO (660 missilery), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["Germany", "Italy"],
            "task": ["Anti_Ship"],
            "start_service": 1973,
            "end_service": None,
            "cost": 200,
            "warhead": 165,
            "range": 30,
            "max_speed": 313, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "ship": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.45},
                    "med": {"accuracy": 1, "destroy_capacity": 0.7},
                    "small": {"accuracy": 1, "destroy_capacity": 1}
                }
            }
        },
        "RB-05E": {
            "type": "ASM",
            "model": "RB-05E",
            "munition_class": "tactical",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": False,  # STIMA [S]: zona grigia, flag approvato dall'utente il 2026-11-07 (Proposta_Dati_Bersagli_Intercettabili.md §6.8)
            # diameter_mm e mass_kg non scritti: nessun dato dimensionale (Proposta dati §8, D6 (a))
            "users": ["Sweden"],
            "task": ["Anti_Ship", "Strike", "SEAD"],
            "start_service": 1972,
            "end_service": 2005,
            "cost": 300,
            "warhead": 160,
            "range": 9,
            "max_speed": 340, # m/s
            "perc_efficiency_variability": 0.2,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.9},
                    "med": {"accuracy": 0.75, "destroy_capacity": 1},
                    "small": {"accuracy": 0.65, "destroy_capacity": 1},
                },
                "Armored": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.8},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1},
                },
                "Hard": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.3},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.35},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.4},
                },
                "Structure": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.005},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.02},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.1},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.8},
                    "med": {"accuracy": 0.75, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1},
                },
                "Airbase": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1e-8},
                },
                "ship": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.6},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.8},
                    "small": {"accuracy": 0.5, "destroy_capacity": 1},
                },
            }
        },
        "RB-04E": {
            "type": "ASM",
            "model": "RB-04E",
            "munition_class": "anti_ship",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: metro del Maverick R1-K, voce non minore dell'Harpoon (esito T!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 500,  # STIMA [S]: Robotmuseum (scheda della E), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 625,  # STIMA [S]: Robotmuseum (scheda della E), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["Sweden"],
            "task": ["Anti_Ship"],
            "start_service": 1975,
            "end_service": 2000,
            "cost": 700,
            "warhead": 300,
            "range": 32,
            "max_speed": 306, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "ship": {
                    "big": {"accuracy": 0.9, "destroy_capacity": 0.8},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1}
                }
            }
        },
        "Sea Eagle": {
            "type": "ASM",
            "model": "Sea Eagle",
            "munition_class": "anti_ship",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: metro del Maverick R1-K, voce non minore dell'Harpoon (esito T!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 400,  # STIMA [S]: Wikipedia (600-730 missilery), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 580,  # STIMA [S]: Wikipedia (600-730 missilery), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["UK", "India", "Saudi Arabia"],
            "task": ["Anti_Ship"],
            "start_service": 1985,
            "end_service": None,
            "cost": 700,
            "warhead": 230,
            "range": 100,
            "max_speed": 315, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "ship": {
                    "big": {"accuracy": 0.9, "destroy_capacity": 0.6},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.7},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.8}
                }
            }
        },
        "RB-75T": {
            "type": "ASM",
            "model": "RB-75T",
            "munition_class": "tactical",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": False,  # decisione dell'utente BI-6 (2026-11-07): Maverick piccolo, non rilevabile da nessuna difesa aerea
            "mass_kg": 295,  # STIMA [S]: Robotmuseum (diametro non pubblicato), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["Sweden"],
            "task": ["Anti_Ship", "Strike", "SEAD"],
            "start_service": 1972,
            "end_service": None,
            "cost": 160,
            "warhead": 57,  # kg - WDU-20/B shaped-charge
            "range": 15,
            "max_speed": 320, # m/s
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 1},
                    "med": {"accuracy": 0.8, "destroy_capacity": 1},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1},
                },
                "Armored": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.8},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1},
                },
                "Hard": {
                    "big": {"accuracy": 0.9, "destroy_capacity": 0.15},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.2},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.25},
                },
                "Structure": {
                    "big": {"accuracy": 0.9, "destroy_capacity": 0.002},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.01},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.05},
                },
                "Air_Defense": {
                    "big": {"accuracy": 1, "destroy_capacity": 1},
                    "med": {"accuracy": 1, "destroy_capacity": 1},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Airbase": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "ship": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.6},
                    "med": {"accuracy": 1, "destroy_capacity": 0.8},
                    "small": {"accuracy": 1, "destroy_capacity": 1},
                },
            }
        },
        "RB-15": {
            "type": "ASM",
            "model": "RB-15",
            "munition_class": "anti_ship",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: metro del Maverick R1-K, voce non minore dell'Harpoon (esito T!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 500,  # STIMA [S]: Robotmuseum, Wikipedia (senza booster), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 568,  # STIMA [S]: Robotmuseum, Wikipedia (senza booster), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["Sweden", "Finland", "Croatia"],
            "task": ["Anti_Ship"],
            "start_service": 1989,
            "end_service": None,
            "cost": 350,
            "warhead": 200,
            "range": 70,
            "max_speed": 306, # m/s
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                "ship": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.6},
                    "med": {"accuracy": 1, "destroy_capacity": 0.8},
                    "small": {"accuracy": 1, "destroy_capacity": 1}
                }
            }
        },
        "AGM-65D": {
            "type": "ASM",
            "model": "AGM-65D",
            "munition_class": "tactical",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": False,  # decisione dell'utente BI-6 (2026-11-07): Maverick piccolo, non rilevabile da nessuna difesa aerea
            "diameter_mm": 304.8,  # STIMA [S]: FAS, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 220,  # STIMA [S]: d-s (218,25 FAS), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["USA", "UK", "Germany", "Italy", "Spain", "Greece", "Turkey", "Israel", "Egypt", "South Korea", "Taiwan"],
            "task": ["Anti_Ship", "Strike", "SEAD"],
            "start_service": 1986,
            "end_service": None,
            "cost": 160,
            "warhead": 57,  # kg - WDU-20/B shaped-charge
            "range": 15,
            "max_speed": 320, # m/s
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 1},
                    "med": {"accuracy": 0.85, "destroy_capacity": 1},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1},
                },
                "Armored": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.8},
                    "med": {"accuracy": 0.85, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1},
                },
                "Hard": {
                    "big": {"accuracy": 0.9, "destroy_capacity": 0.15},
                    "med": {"accuracy": 0.85, "destroy_capacity": 0.2},
                    "small": {"accuracy": 0.75, "destroy_capacity": 0.25},
                },
                "Structure": {
                    "big": {"accuracy": 0.9, "destroy_capacity": 0.002},
                    "med": {"accuracy": 0.85, "destroy_capacity": 0.01},
                    "small": {"accuracy": 0.75, "destroy_capacity": 0.05},
                },
                "Air_Defense": {
                    "big": {"accuracy": 1, "destroy_capacity": 1},
                    "med": {"accuracy": 1, "destroy_capacity": 1},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Airbase": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "ship": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.6},
                    "med": {"accuracy": 1, "destroy_capacity": 0.8},
                    "small": {"accuracy": 1, "destroy_capacity": 1},
                },
            }
        },
        "AGM-65K": {
            "type": "ASM",
            "model": "AGM-65K",
            "munition_class": "tactical",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": False,  # decisione dell'utente BI-6 (2026-11-07): Maverick piccolo, non rilevabile da nessuna difesa aerea
            "diameter_mm": 304.8,  # STIMA [S]: FAS, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 304,  # STIMA [S]: d-s colonna F/G (306 Wikipedia, non verificato), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["USA", "South Korea", "Taiwan"],
            "task": ["Anti_Ship", "Strike", "SEAD"],
            "start_service": 1970,
            "end_service": None,
            "cost": 160,
            "warhead": 136,  # kg - WDU-24/B penetrating blast-fragmentation
            "range": 15,
            "max_speed": 320, # m/s
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 1},
                    "med": {"accuracy": 0.8, "destroy_capacity": 1},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1},
                },
                "Armored": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.8},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1},
                },
                "Hard": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.15},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.2},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.25},
                },
                "Structure": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.002},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.01},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.05},
                },
                "Air_Defense": {
                    "big": {"accuracy": 1, "destroy_capacity": 1},
                    "med": {"accuracy": 1, "destroy_capacity": 1},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Airbase": {
                    "big": {"accuracy": 0.85, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.85, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.85, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.85, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.85, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.85, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.85, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.85, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.85, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.85, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.85, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.85, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.85, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.85, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.85, "destroy_capacity": 1e-8},
                },
                "ship": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.6},
                    "med": {"accuracy": 1, "destroy_capacity": 0.8},
                    "small": {"accuracy": 1, "destroy_capacity": 1},
                },
            }
        },
        "AGM-114": {
            "type": "ASM",
            "model": "AGM-114",
            "munition_class": "tactical",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": False,  # STIMA [S]: metro del Maverick R1-K, voce non maggiore dell'ancora bassa (esito F!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 180,  # STIMA [S]: Wikipedia (178 d-s, stesso 7 in), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 45.7,  # STIMA [S]: d-s colonna AGM-114B/C, variante del registro (45-49 Wikipedia, famiglia), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["USA", "UK", "Germany", "France", "Italy", "Israel", "Saudi Arabia", "UAE", "Japan", "South Korea", "Australia"],
            "task": ["Strike", "SEAD", "Anti_Ship"],
            "start_service": 1984,
            "end_service": None,
            "cost": 80,
            "warhead": 9,
            "range": 8,
            "max_speed": 425, # m/s
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.5},
                    "med": {"accuracy": 1, "destroy_capacity": 0.6},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.7},
                },
                "Armored": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.4},
                    "med": {"accuracy": 1, "destroy_capacity": 0.5},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.6},
                },
                "Hard": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.1},
                    "med": {"accuracy": 0.95, "destroy_capacity": 0.15},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.2},
                },
                "Structure": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.001},
                    "med": {"accuracy": 0.95, "destroy_capacity": 0.005},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.02},
                },
                "Air_Defense": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.6},
                    "med": {"accuracy": 1, "destroy_capacity": 0.7},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.8},
                },
                "Airbase": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "ship": {
                    "big": {"accuracy": 0.95, "destroy_capacity": 0.1},
                    "med": {"accuracy": 0.9, "destroy_capacity": 0.2},
                    "small": {"accuracy": 0.85, "destroy_capacity": 0.3},
                },
            }
        },
        "BGM-71D": {
            "type": "ASM",
            "model": "BGM-71D",
            "munition_class": "tactical",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": False,  # STIMA [S]: metro del Maverick R1-K, voce non maggiore dell'ancora bassa (esito F!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 152,  # STIMA [S]: Wikipedia, FAS, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 21.5,  # STIMA [S]: Wikipedia, FAS, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["USA", "UK", "Germany", "Italy", "Turkey", "Greece", "Israel", "Egypt", "Saudi Arabia", "Iran", "Pakistan"],
            "task": ["Strike", "SEAD"],
            "start_service": 1970,
            "end_service": None,
            "cost": 12,
            "warhead": 6.14,
            "range": 3,
            "max_speed": 278, # m/s
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 1, "destroy_capacity": 1},
                    "med": {"accuracy": 1, "destroy_capacity": 1},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Armored": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.8},
                    "med": {"accuracy": 1, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Hard": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.08},
                    "med": {"accuracy": 0.95, "destroy_capacity": 0.12},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.15},
                },
                "Structure": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.001},
                    "med": {"accuracy": 0.95, "destroy_capacity": 0.003},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.01},
                },
                "Air_Defense": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.8},
                    "med": {"accuracy": 1, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Airbase": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
            }
        },
        # red

        "9M120-F": {
        "type": "ASM",
        "model": "9M120-F",
        "munition_class": "tactical",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
        "ad_detectable": False,  # STIMA [S]: default di classe, nessuna coppia diametro-massa (Proposta_Dati_Bersagli_Intercettabili.md §5.1, D6 (a))
        # diameter_mm e mass_kg non scritti: nessun dato dimensionale (Proposta dati §8, D6 (a))
        "users": ["Russia", "Belarus", "Kazakhstan", "Algeria"],
        "task": ["Strike", "Anti_Ship"],
        "start_service": 1980,
        "end_service": None,
        "cost": 50,  # k$
        "warhead": 7.4,  # kg
        "range": 6,  # Km
        "max_speed": 550, # m/s
        "perc_efficiency_variability": 0.1,
        "efficiency": {
            "Soft": {
                "big": {"accuracy": 0.8, "destroy_capacity": 0.4},
                "med": {"accuracy": 0.7, "destroy_capacity": 0.5},
                "small": {"accuracy": 0.6, "destroy_capacity": 0.6},
            },
            "Armored": {
                "big": {"accuracy": 0.8, "destroy_capacity": 0.1},
                "med": {"accuracy": 0.7, "destroy_capacity": 0.2},
                "small": {"accuracy": 0.6, "destroy_capacity": 0.3},
            },
            "Hard": {
                "big": {"accuracy": 0.7, "destroy_capacity": 0.08},
                "med": {"accuracy": 0.6, "destroy_capacity": 0.12},
                "small": {"accuracy": 0.6, "destroy_capacity": 0.15},
            },
            "Structure": {
                "big": {"accuracy": 0.7, "destroy_capacity": 0.001},
                "med": {"accuracy": 0.6, "destroy_capacity": 0.003},
                "small": {"accuracy": 0.6, "destroy_capacity": 0.01},
            },
            "Airbase": {
                "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
            },
            "Port": {
                "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
            },
            "Shipyard": {
                "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
            },
            "Farp": {
                "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
            },
            "Stronghold": {
                "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
            },
            "ship": {
                "med": {"accuracy": 0.8, "destroy_capacity": 0.1},
                "small": {"accuracy": 0.7, "destroy_capacity": 0.15},
            },
        },
    },            
        "9M120": {
            "type": "ASM",
            "model": "9M120",
            "munition_class": "tactical",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": False,  # STIMA [S]: metro del Maverick R1-K, voce non maggiore dell'ancora bassa (esito F!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 130,  # STIMA [S]: Wikipedia, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 49.5,  # STIMA [S]: Wikipedia, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["Russia", "Belarus", "Kazakhstan", "Algeria", "Syria"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1980,
            "end_service": None,
            "cost": 50,  # k$
            "warhead": 7.4,  # kg
            "range": 6,  # Km
            "max_speed": 550, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.4},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.5},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.6},
                },
                "Armored": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.35},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.45},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.55},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.08},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.12},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.15},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.001},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.003},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.01},
                },
                "Airbase": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "ship": {
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.1},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.15},
                },
            },
        },
        "9M114": {
            "type": "ASM",
            "model": "9M114",
            "munition_class": "tactical",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": False,  # STIMA [S]: metro del Maverick R1-K, voce non maggiore dell'ancora bassa (esito F!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 130,  # STIMA [S]: Wikipedia (missile senza tubo), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 31.4,  # STIMA [S]: Wikipedia (missile senza tubo), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["USSR", "Russia", "India", "Syria", "Iraq", "Libya", "Algeria"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1975,
            "end_service": None,
            "cost": 35,  # k$
            "warhead": 5,  # kg
            "range": 7,  # Km
            "max_speed": 530, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.4},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.5},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.6},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.3},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.6},
                },
                "Hard": {
                    "big": {"accuracy": 0.6, "destroy_capacity": 0.06},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.1},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.12},
                },
                "Structure": {
                    "big": {"accuracy": 0.6, "destroy_capacity": 0.001},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.002},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.008},
                },
                "Airbase": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": 1e-8},
                },
                "ship": {
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.1},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.15},
                },
            },
        },
        "Hot-3": {
            "type": "ASM",
            "model": "Hot-3",
            "munition_class": "tactical",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": False,  # STIMA [S]: metro del Maverick R1-K, voce non maggiore dell'ancora bassa (esito F!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 150,  # STIMA [S]: Wikipedia (riga HOT-3), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 24.5,  # STIMA [S]: Wikipedia (riga HOT-3), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["France", "Germany", "Egypt", "Iraq", "Saudi Arabia", "UAE", "Syria"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1978,
            "end_service": None,
            "cost": 35,  # k$
            "warhead": 6,  # kg
            "range": 4,  # Km
            "max_speed": 260, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.9, "destroy_capacity": 0.6},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.7},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.9},
                },
                "Armored": {
                    "big": {"accuracy": 0.9, "destroy_capacity": 0.45},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.6},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.8},
                },
                "Hard": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.08},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.12},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.15},
                },
                "Structure": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.001},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.003},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.01},
                },
                "Airbase": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "ship": {
                    "med": {"accuracy": 0.85, "destroy_capacity": 0.15},
                    "small": {"accuracy": 0.8, "destroy_capacity": 0.2},
                },
            },
        },
        "Mistral": {
            "type": "ASM",
            "model": "Mistral",
            "munition_class": "tactical",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2 (anomalia di registro: SAM portatile tra gli A2G, D2 (a))
            "ad_detectable": False,  # STIMA [S]: metro del Maverick R1-K, voce non maggiore dell'ancora bassa (esito F!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 90,  # STIMA [S]: Wikipedia, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 19.7,  # STIMA [S]: Wikipedia, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["France", "Belgium", "Brazil", "Chile", "Cyprus", "Egypt", "Finland", "Indonesia", "South Korea", "Norway", "Singapore"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1985,
            "end_service": None,
            "cost": 40,  # k$
            "warhead": 3,  # kg
            "range": 6,  # Km
            "max_speed": 930, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.9, "destroy_capacity": 0.3},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.37},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.4},
                },
                "Armored": {
                    "big": {"accuracy": 0.9, "destroy_capacity": 0.25},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.3},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.4},
                },
                "Hard": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.04},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.06},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.08},
                },
                "Structure": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.0005},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.001},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.005},
                },
                "Airbase": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "ship": {
                    "small": {"accuracy": 0.8, "destroy_capacity": 0.1},
                },
            },
        },                    
        "Kh-55": {  # subsonic strategic cruise missile, land attack (AS-15 Kent)
            "type": "ASM",
            "model": "Kh-55",
            "munition_class": "cruise",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: metro del Maverick R1-K, voce non minore dell'Harpoon (esito T!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 514,  # STIMA [S]: CSIS, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 1210,  # STIMA [S]: CSIS, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["USSR", "Russia", "Ukraine"],
            "task": ["Strike"],
            "start_service": 1983,
            "end_service": None,
            "cost": 1500,  # k$
            "warhead": 400,  # kg conventional (or nuclear option)
            "range": 2500,  # km
            "max_speed": 240,  # m/s (~860 km/h, subsonic)
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big":   {"accuracy": 0.72, "destroy_capacity": 0.90},
                    "med":   {"accuracy": 0.65, "destroy_capacity": 0.85},
                    "small": {"accuracy": 0.55, "destroy_capacity": 0.80},
                },
                "Armored": {
                    "big":   {"accuracy": 0.60, "destroy_capacity": 0.25},
                    "med":   {"accuracy": 0.55, "destroy_capacity": 0.30},
                    "small": {"accuracy": 0.50, "destroy_capacity": 0.35},
                },
                "Hard": {
                    "big":   {"accuracy": 0.55, "destroy_capacity": 0.05},
                    "med":   {"accuracy": 0.50, "destroy_capacity": 0.08},
                    "small": {"accuracy": 0.45, "destroy_capacity": 0.10},
                },
                "Structure": {
                    "big":   {"accuracy": 0.62, "destroy_capacity": 0.40},
                    "med":   {"accuracy": 0.62, "destroy_capacity": 0.50},
                    "small": {"accuracy": 0.58, "destroy_capacity": 0.55},
                },
                "Air_Defense": {
                    "big":   {"accuracy": 0.62, "destroy_capacity": 0.55},
                    "med":   {"accuracy": 0.60, "destroy_capacity": 0.60},
                    "small": {"accuracy": 0.55, "destroy_capacity": 0.65},
                },
                "Airbase": {
                    "big":   {"accuracy": 0.60, "destroy_capacity": _INFRA_MIN},
                    "med":   {"accuracy": 0.60, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.58, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big":   {"accuracy": 0.60, "destroy_capacity": _INFRA_MIN},
                    "med":   {"accuracy": 0.60, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.58, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big":   {"accuracy": 0.60, "destroy_capacity": _INFRA_MIN},
                    "med":   {"accuracy": 0.60, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.58, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big":   {"accuracy": 0.60, "destroy_capacity": _INFRA_MIN},
                    "med":   {"accuracy": 0.60, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.58, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big":   {"accuracy": 0.60, "destroy_capacity": _INFRA_MIN},
                    "med":   {"accuracy": 0.60, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.58, "destroy_capacity": 1e-8},
                },
                "Bridge": {
                    "med":   {"accuracy": 0.60, "destroy_capacity": 0.20},
                    "small": {"accuracy": 0.58, "destroy_capacity": 0.25},
                },
                "ship": {
                    "big":   {"accuracy": 0.60, "destroy_capacity": 0.30},
                    "med":   {"accuracy": 0.55, "destroy_capacity": 0.35},
                    "small": {"accuracy": 0.50, "destroy_capacity": 0.40},
                },
            },
        },
        "Kh-101": {  # precision strategic cruise missile, land attack
            "type": "ASM",
            "model": "Kh-101",
            "munition_class": "cruise",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: metro del Maverick R1-K, voce non minore dell'Harpoon (esito T!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 510,  # STIMA [S]: CSIS (2.400 Wikipedia), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 2300,  # STIMA [S]: CSIS (2.400 Wikipedia), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["Russia"],
            "task": ["Strike", "Pinpoint_Strike"],
            "start_service": 2013,
            "end_service": None,
            "cost": 3000,  # k$
            "warhead": 400,  # kg conventional
            "range": 5500,  # km
            "max_speed": 250,  # m/s (~900 km/h, subsonic)
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                "Soft": {
                    "big":   {"accuracy": 0.97, "destroy_capacity": 1.00},
                    "med":   {"accuracy": 0.96, "destroy_capacity": 0.98},
                    "small": {"accuracy": 0.94, "destroy_capacity": 0.95},
                },
                "Armored": {
                    "big":   {"accuracy": 0.90, "destroy_capacity": 0.45},
                    "med":   {"accuracy": 0.88, "destroy_capacity": 0.55},
                    "small": {"accuracy": 0.85, "destroy_capacity": 0.65},
                },
                "Hard": {
                    "big":   {"accuracy": 0.88, "destroy_capacity": 0.10},
                    "med":   {"accuracy": 0.86, "destroy_capacity": 0.15},
                    "small": {"accuracy": 0.84, "destroy_capacity": 0.20},
                },
                "Structure": {
                    "big":   {"accuracy": 0.95, "destroy_capacity": 0.70},
                    "med":   {"accuracy": 0.96, "destroy_capacity": 0.80},
                    "small": {"accuracy": 0.94, "destroy_capacity": 0.85},
                },
                "Air_Defense": {
                    "big":   {"accuracy": 0.92, "destroy_capacity": 0.80},
                    "med":   {"accuracy": 0.92, "destroy_capacity": 0.85},
                    "small": {"accuracy": 0.90, "destroy_capacity": 0.90},
                },
                "Airbase": {
                    "big":   {"accuracy": 0.92, "destroy_capacity": _INFRA_MIN},
                    "med":   {"accuracy": 0.92, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.90, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big":   {"accuracy": 0.92, "destroy_capacity": _INFRA_MIN},
                    "med":   {"accuracy": 0.92, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.90, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big":   {"accuracy": 0.92, "destroy_capacity": _INFRA_MIN},
                    "med":   {"accuracy": 0.92, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.90, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big":   {"accuracy": 0.92, "destroy_capacity": _INFRA_MIN},
                    "med":   {"accuracy": 0.92, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.90, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big":   {"accuracy": 0.92, "destroy_capacity": _INFRA_MIN},
                    "med":   {"accuracy": 0.92, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.90, "destroy_capacity": 1e-8},
                },
                "Bridge": {
                    "med":   {"accuracy": 0.95, "destroy_capacity": 0.40},
                    "small": {"accuracy": 0.93, "destroy_capacity": 0.50},
                },
                "ship": {
                    "big":   {"accuracy": 0.88, "destroy_capacity": 0.60},
                    "med":   {"accuracy": 0.88, "destroy_capacity": 0.70},
                    "small": {"accuracy": 0.85, "destroy_capacity": 0.75},
                },
            },
        },
        "Kh-22N": {  # radar antiship
            "type": "ASM",
            "model": "Kh-22N",
            "munition_class": "anti_ship",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2 (D3.1 (a))
            "ad_detectable": True,  # STIMA [S]: metro del Maverick R1-K, voce non minore dell'Harpoon (esito T!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 920,  # STIMA [S]: Wikipedia inglese, Weapons Parade, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 5820,  # STIMA [S]: Wikipedia inglese (5.635-5.900 kg secondo variante e fonte); nome della voce: Proposta dati §7 IR-21, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["USSR", "Russia", "Ukraine"],
            "task": ["Anti_Ship"],
            "start_service": 1967,
            "end_service": None,
            "cost": 1000,  # k$
            "warhead": 1000,  # kg
            "range": 330,
            "max_speed": 1190, # m/s
            "perc_efficiency_variability": 0.05,  # efficiecy variability 0-1 (100%)
            "efficiency": {
                "ship": {  # mobile target
                    "big": {
                        "accuracy": 1,
                        "destroy_capacity": 1,
                    },
                    "med": {
                        "accuracy": 1,
                        "destroy_capacity": 1,
                    },
                    "small": {
                        "accuracy": 0.95,
                        "destroy_capacity": 1,
                    }
                },
            },
        },            
        "Kh-58": {  # antiradiation
            "type": "ASM",
            "model": "Kh-58",
            "munition_class": "arm",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: metro del Maverick R1-K, voce non minore dell'Harpoon (esito T!, Proposta_Dati_Bersagli_Intercettabili.md §5.2), D3.3 (a)
            "diameter_mm": 380,  # STIMA [S]: KTRV (Kh-58E), Wikipedia, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 650,  # STIMA [S]: KTRV (Kh-58E), Wikipedia, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["USSR", "Russia", "India", "Syria", "Libya", "Iraq", "Algeria"],
            "task": ["SEAD"],
            "start_service": 1975,  # 1978 --1982 vers. U
            "end_service": None,
            "cost": 700,  # k$
            "warhead": 149,  # kg
            "range": 250,
            "max_speed": 1190, # m/s
            "perc_efficiency_variability": 0.2,  # efficiecy variability(0-1): firepower_max = firepower_max * ( 1 + perc_efficiency_variability )
            "efficiency": {
                "Air_Defense": {
                    "big": {
                        "accuracy": 0.7,
                        "destroy_capacity": 0.9,
                    },
                    "med": {
                        "accuracy": 0.7,
                        "destroy_capacity": 1,
                    },
                    "small": {
                        "accuracy": 0.6,
                        "destroy_capacity": 1,
                    }
                },
            },
        },            
        "Kh-66": {  # radar beam-riding
            "type": "ASM",
            "model": "Kh-66",
            "munition_class": "tactical",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": False,  # STIMA [S]: metro del Maverick R1-K, voce non maggiore dell'ancora bassa (esito F!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 275,  # STIMA [S]: airwar (278 FAS), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 290,  # STIMA [S]: airwar (278 FAS), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["USSR", "Russia", "Syria", "Libya", "Iraq", "Egypt"],
            "task": ["Anti_Ship", "Strike", "SEAD"],
            "start_service": 1967,
            "end_service": None,
            "cost": 200,  # k$
            "warhead": 111,  # kg
            "range": 10,  # Km
            "max_speed": 600, # m/s
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 1},
                    "med": {"accuracy": 0.7, "destroy_capacity": 1},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1},
                },
                "Armored": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.8},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1},
                },
                "Hard": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.25},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.3},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.35},
                },
                "Structure": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.15},
                    "med": {"accuracy": 1, "destroy_capacity": 0.22},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.53},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.8},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1},
                },
                "Airbase": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1e-8},
                },
                "Bridge": {
                    "med": {"accuracy": 1, "destroy_capacity": 0.22},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.33},
                },
                "ship": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.7},
                    "med": {"accuracy": 1, "destroy_capacity": 0.8},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1},
                },
            },
        },            
        "Kh-59": {  # TV guided, vers. M -> 1990
            "type": "ASM",
            "model": "Kh-59",
            "munition_class": "cruise",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: metro del Maverick R1-K, voce non minore dell'Harpoon (esito T!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 380,  # STIMA [S]: ru-wiki, Kh-59 base (790 stessa fonte), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 760,  # STIMA [S]: ru-wiki, Kh-59 base (790 stessa fonte), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["USSR", "Russia", "India", "China", "Algeria"],
            "task": ["Anti_Ship", "Strike", "SEAD"],
            "start_service": 1980,
            "end_service": None,
            "cost": 600,  # k$
            "warhead": 148,  # kg
            "range": 90,  # Km
            "max_speed": 310, # m/s
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.9},
                    "med": {"accuracy": 1, "destroy_capacity": 0.95},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Armored": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.65},
                    "med": {"accuracy": 1, "destroy_capacity": 0.7},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.75},
                },
                "Hard": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.5},
                    "med": {"accuracy": 1, "destroy_capacity": 0.6},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.7},
                },
                "Structure": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.3},
                    "med": {"accuracy": 1, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.7},
                },
                "Air_Defense": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.7},
                    "med": {"accuracy": 1, "destroy_capacity": 0.75},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.8},
                },
                "Airbase": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Bridge": {
                    "med": {"accuracy": 1, "destroy_capacity": 0.3},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.5},
                },
                "ship": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.4},
                    "med": {"accuracy": 1, "destroy_capacity": 0.6},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.8},
                },
            },
        },        
        "Kh-25ML": {  # laser guided
            "type": "ASM",
            "model": "Kh-25ML",
            "munition_class": "tactical",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": False,  # STIMA [S]: metro del Maverick R1-K, voce non maggiore dell'ancora bassa (esito F!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 275,  # STIMA [S]: FAS (299 Wikipedia), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 300,  # STIMA [S]: FAS (299 Wikipedia), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["USSR", "Russia", "India", "Syria", "Iraq", "Libya", "Algeria", "Vietnam"],
            "task": ["Anti_Ship", "Strike", "SEAD"],
            "start_service": 1975,
            "end_service": None,
            "cost": 160,  # k$
            "warhead": 90,  # kg
            "range": 11,  # Km
            "max_speed": 870, # m/s
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.8},
                    "med": {"accuracy": 1, "destroy_capacity": 0.85},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.95},
                },
                "Armored": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.65},
                    "med": {"accuracy": 1, "destroy_capacity": 0.7},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.75},
                },
                "Hard": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.3},
                    "med": {"accuracy": 1, "destroy_capacity": 0.35},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.4},
                },
                "Structure": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.15},
                    "med": {"accuracy": 1, "destroy_capacity": 0.22},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.53},
                },
                "Air_Defense": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.7},
                    "med": {"accuracy": 1, "destroy_capacity": 0.75},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.8},
                },
                "Airbase": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Bridge": {
                    "med": {"accuracy": 1, "destroy_capacity": 0.22},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.33},
                },
                "ship": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.22},
                    "med": {"accuracy": 1, "destroy_capacity": 0.27},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.35},
                },
            },
        },
        "Kh-25MR": {  # radar guided
            "type": "ASM",
            "model": "Kh-25MR",
            "munition_class": "tactical",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": False,  # STIMA [S]: metro del Maverick R1-K, voce non maggiore dell'ancora bassa (esito F!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 275,  # STIMA [S]: missilery.info (300 Astronautix; 320 ru-wiki respinto, ricerca M1), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 299,  # STIMA [S]: missilery.info (300 Astronautix; 320 ru-wiki respinto, ricerca M1), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["USSR", "Russia", "India", "Syria", "Iraq", "Libya", "Algeria"],
            "task": ["Anti_Ship", "Strike", "SEAD"],
            "start_service": 1975,
            "end_service": None,
            "cost": 160,  # k$
            "warhead": 140,  # kg
            "range": 11,  # Km
            "max_speed": 870, # m/s
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.95},
                    "med": {"accuracy": 1, "destroy_capacity": 1},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Armored": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.9},
                    "med": {"accuracy": 1, "destroy_capacity": 1},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Hard": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.45},
                    "med": {"accuracy": 1, "destroy_capacity": 0.55},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.65},
                },
                "Structure": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.22},
                    "med": {"accuracy": 1, "destroy_capacity": 0.35},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.78},
                },
                "Air_Defense": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.9},
                    "med": {"accuracy": 1, "destroy_capacity": 1},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Airbase": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Bridge": {
                    "med": {"accuracy": 1, "destroy_capacity": 0.35},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.45},
                },
                "ship": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.33},
                    "med": {"accuracy": 1, "destroy_capacity": 0.44},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.52},
                },
            },
        },
        "Kh-25MPU": {  # antiradiation
            "type": "ASM",
            "model": "Kh-25MPU",
            "munition_class": "arm",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": False,  # STIMA [S]: zona grigia, flag approvato dall'utente il 2026-11-07 (Proposta_Dati_Bersagli_Intercettabili.md §6.5)
            "diameter_mm": 275,  # STIMA [S]: redstar.gr, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 315,  # STIMA [S]: redstar.gr, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["USSR", "Russia", "India", "Syria"],
            "task": ["SEAD"],
            "start_service": 1975,  # 1978 --1982 vers. U
            "end_service": None,
            "cost": 300,  # k$
            "warhead": 90,  # kg
            "range": 30,  # Km
            "max_speed": 870, # m/s
            "perc_efficiency_variability": 0.1,  # efficiency variability(0-1): firepower_max = firepower_max * (1 + perc_efficiency_variability)
            "efficiency": {
                "Air_Defense": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "big": {
                        "accuracy": 0.83,
                        "destroy_capacity": 0.7,
                    },
                    "med": {
                        "accuracy": 0.83,
                        "destroy_capacity": 0.75,
                    },
                    "small": {
                        "accuracy": 0.75,
                        "destroy_capacity": 0.8,
                    }
                },
            },
        },
        "Kh-25MP": {  # antiradiation
            "type": "ASM",
            "model": "Kh-25MP",
            "munition_class": "arm",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": False,  # STIMA [S]: zona grigia, flag approvato dall'utente il 2026-11-07 (Proposta_Dati_Bersagli_Intercettabili.md §6.4)
            "diameter_mm": 275,  # STIMA [S]: FAS (315 Wikipedia e ru-wiki), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 320,  # STIMA [S]: FAS (315 Wikipedia e ru-wiki), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["USSR", "Russia", "India", "Syria", "Iraq", "Libya"],
            "task": ["SEAD"],
            "start_service": 1975,  # 1978 --1982 vers. U
            "end_service": None,
            "cost": 200,  # k$
            "warhead": 90,  # kg
            "range": 18,  # Km
            "max_speed": 870, # m/s
            "perc_efficiency_variability": 0.2,  # efficiency variability(0-1): firepower_max = firepower_max * (1 + perc_efficiency_variability)
            "efficiency": {
                "Air_Defense": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "big": {
                        "accuracy": 0.7,
                        "destroy_capacity": 0.7,
                    },
                    "med": {
                        "accuracy": 0.7,
                        "destroy_capacity": 0.75,
                    },
                    "small": {
                        "accuracy": 0.6,
                        "destroy_capacity": 0.8,
                    }
                },
            },
        },
        "Kh-29L": {  # laser guided
            "type": "ASM",
            "model": "Kh-29L",
            "munition_class": "tactical",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: metro del Maverick R1-K, voce non minore dell'Harpoon (esito T!, Proposta_Dati_Bersagli_Intercettabili.md §5.2), D3.3 (a)
            "diameter_mm": 380,  # STIMA [S]: Wikipedia, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 660,  # STIMA [S]: Wikipedia, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["USSR", "Russia", "India", "China", "Syria", "Algeria"],
            "task": ["Anti_Ship", "Strike", "SEAD"],
            "start_service": 1980,
            "end_service": None,
            "cost": 160,  # k$
            "warhead": 320,  # kg
            "range": 10,  # Km
            "max_speed": 900, # m/s
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 1, "destroy_capacity": 1},
                    "med": {"accuracy": 1, "destroy_capacity": 1},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1},
                },
                "Armored": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.9},
                    "med": {"accuracy": 1, "destroy_capacity": 1},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1},
                },
                "Hard": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.7},
                    "med": {"accuracy": 1, "destroy_capacity": 0.8},
                    "small": {"accuracy": 0.95, "destroy_capacity": 0.9},
                },
                "Structure": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.55},
                    "med": {"accuracy": 1, "destroy_capacity": 0.7},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1},
                },
                "Air_Defense": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.95},
                    "med": {"accuracy": 1, "destroy_capacity": 1},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1},
                },
                "Airbase": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Bridge": {
                    "med": {"accuracy": 1, "destroy_capacity": 0.5},
                    "small": {"accuracy": 0.95, "destroy_capacity": 0.95},
                },
                "ship": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.9},
                    "med": {"accuracy": 1, "destroy_capacity": 1},
                },
            },
        },
        "Kh-29T": {  # TV guided
            "type": "ASM",
            "model": "Kh-29T",
            "munition_class": "tactical",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: metro del Maverick R1-K, voce non minore dell'Harpoon (esito T!, Proposta_Dati_Bersagli_Intercettabili.md §5.2), D3.3 (a)
            "diameter_mm": 380,  # STIMA [S]: Wikipedia, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 685,  # STIMA [S]: Wikipedia, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ["USSR", "Russia", "India", "China", "Syria", "Algeria"],
            "task": ["Anti_Ship", "Strike", "SEAD"],
            "start_service": 1980,
            "end_service": None,
            "cost": 160,  # k$
            "warhead": 320,  # kg
            "range": 12,  # Km
            "max_speed": 900, # m/s
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 1, "destroy_capacity": 1},
                    "med": {"accuracy": 1, "destroy_capacity": 1},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1},
                },
                "Armored": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.9},
                    "med": {"accuracy": 1, "destroy_capacity": 1},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1},
                },
                "Hard": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.7},
                    "med": {"accuracy": 1, "destroy_capacity": 0.8},
                    "small": {"accuracy": 0.95, "destroy_capacity": 0.9},
                },
                "Structure": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.55},
                    "med": {"accuracy": 1, "destroy_capacity": 0.7},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1},
                },
                "Air_Defense": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.95},
                    "med": {"accuracy": 1, "destroy_capacity": 1},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1},
                },
                "Airbase": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Bridge": {
                    "med": {"accuracy": 1, "destroy_capacity": 0.5},
                    "small": {"accuracy": 0.95, "destroy_capacity": 0.95},
                },
                "ship": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.9},
                    "med": {"accuracy": 1, "destroy_capacity": 1},
                },
            },
        },
    
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_ASM.md; cost/efficiency stime B.
        "Kh-29TE": {
            "type": 'ASM',
            "model": 'Kh-29TE',
            "munition_class": "tactical",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: metro del Maverick R1-K, voce non minore dell'Harpoon (esito T!, Proposta_Dati_Bersagli_Intercettabili.md §5.2), D3.3 (a)
            "diameter_mm": 380,  # STIMA [S]: Wikipedia, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 690,  # STIMA [S]: Wikipedia, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ['USSR', 'Russia', 'India', 'China', 'Syria', 'Algeria'],
            "task": ['Anti_Ship', 'Strike', 'SEAD'],
            "start_service": 1980,
            "end_service": None,
            "cost": 160,
            "warhead": 320,
            "range": 30,
            "max_speed": 900,
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                'Soft': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 1,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 1,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.9,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 1,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.7,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.8,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 0.9,
                    },
                },
                'Structure': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.55,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.7,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.95,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 1,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.95,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.95,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.95,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.95,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.95,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.95,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.95,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.95,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.95,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.95,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Bridge': {
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.5,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 0.95,
                    },
                },
                'ship': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.9,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 1,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_ASM.md; cost/efficiency stime B.
        "Kh-31A": {
            "type": 'ASM',
            "model": 'Kh-31A',
            "munition_class": "anti_ship",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: metro del Maverick R1-K, voce non minore dell'Harpoon (esito T!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 360,  # STIMA [S]: Wikipedia, missilery, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 610,  # STIMA [S]: Wikipedia, missilery, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ['USSR', 'Russia', 'India', 'Bulgaria', 'Syria', 'Libya', 'Iraq', 'Algeria', 'Poland'],
            "task": ['Anti_Ship'],
            "start_service": 1991,
            "end_service": None,
            "cost": 650,
            "warhead": 94,
            "range": 70,
            "max_speed": 680,
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                'ship': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.7,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.85,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_ASM.md; cost/efficiency stime B.
        "Kh-31P": {
            "type": 'ASM',
            "model": 'Kh-31P',
            "munition_class": "arm",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: metro del Maverick R1-K, voce non minore dell'Harpoon (esito T!, Proposta_Dati_Bersagli_Intercettabili.md §5.2), D3.3 (a)
            "diameter_mm": 360,  # STIMA [S]: Rosoboronexport, Wikipedia, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 600,  # STIMA [S]: Rosoboronexport, Wikipedia, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ['USSR', 'Russia', 'Bulgaria', 'Georgia', 'Syria', 'Libya', 'Iraq', 'Algeria', 'Poland'],
            "task": ['SEAD'],
            "start_service": 1991,
            "end_service": None,
            "cost": 700,
            "warhead": 87,
            "range": 110,
            "max_speed": 1000,
            "perc_efficiency_variability": 0.2,
            "efficiency": {
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.85,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.95,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 1,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_ASM.md; cost/efficiency stime B.
        "Kh-35": {
            "type": 'ASM',
            "model": 'Kh-35',
            "munition_class": "anti_ship",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: metro del Maverick R1-K, voce non minore dell'Harpoon (esito T!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 420,  # STIMA [S]: Wikipedia, versione aerea, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 520,  # STIMA [S]: Wikipedia, versione aerea, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ['USSR', 'Russia', 'Ukraine', 'India', 'Belarus', 'Pakistan', 'Algeria', 'Turkmenistan'],
            "task": ['Anti_Ship'],
            "start_service": 1992,
            "end_service": None,
            "cost": 500,
            "warhead": 150,
            "range": 130,
            "max_speed": 280,
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                'ship': {
                    'big': {
                        'accuracy': 0.95,
                        'destroy_capacity': 0.65,
                    },
                    'med': {
                        'accuracy': 0.95,
                        'destroy_capacity': 0.8,
                    },
                    'small': {
                        'accuracy': 1,
                        'destroy_capacity': 0.95,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_ASM.md; cost/efficiency stime B.
        "Kh-41": {
            "type": 'ASM',
            "model": 'Kh-41',
            "munition_class": "anti_ship",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: metro del Maverick R1-K, voce non minore dell'Harpoon (esito T!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 760,  # STIMA [S]: testpilot (scheda del Kh-41), airwar (800 mm e 4.500 kg Wikipedia), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 3950,  # STIMA [S]: testpilot (scheda del Kh-41), airwar (800 mm e 4.500 kg Wikipedia), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ['USSR', 'Russia', 'India'],
            "task": ['Anti_Ship'],
            "start_service": 2000,
            "end_service": None,
            "cost": 2500,
            "warhead": 320,
            "range": 240,
            "max_speed": 850,
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                'ship': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.75,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.9,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_ASM.md; cost/efficiency stime B.
        "Kh-65": {
            "type": 'ASM',
            "model": 'Kh-65',
            "munition_class": "cruise",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: default di classe, nessuna coppia diametro-massa (Proposta_Dati_Bersagli_Intercettabili.md §5.1, D6 (a))
            "mass_kg": 1650,  # STIMA [S]: Wikipedia (Kh-65SE); diametro non trovato, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ['USSR', 'Russia'],
            "task": ['Strike'],
            "start_service": 1992,
            "end_service": None,
            "cost": 1200,
            "warhead": 410,
            "range": 600,
            "max_speed": 240,
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                'Soft': {
                    'big': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.85,
                    },
                    'med': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.8,
                    },
                    'small': {
                        'accuracy': 0.55,
                        'destroy_capacity': 0.75,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.6,
                        'destroy_capacity': 0.25,
                    },
                    'med': {
                        'accuracy': 0.55,
                        'destroy_capacity': 0.28,
                    },
                    'small': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.3,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 0.55,
                        'destroy_capacity': 0.05,
                    },
                    'med': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.08,
                    },
                    'small': {
                        'accuracy': 0.45,
                        'destroy_capacity': 0.1,
                    },
                },
                'Structure': {
                    'big': {
                        'accuracy': 0.6,
                        'destroy_capacity': 0.38,
                    },
                    'med': {
                        'accuracy': 0.6,
                        'destroy_capacity': 0.48,
                    },
                    'small': {
                        'accuracy': 0.56,
                        'destroy_capacity': 0.5,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.6,
                        'destroy_capacity': 0.5,
                    },
                    'med': {
                        'accuracy': 0.58,
                        'destroy_capacity': 0.55,
                    },
                    'small': {
                        'accuracy': 0.53,
                        'destroy_capacity': 0.6,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.58,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.58,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.56,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.58,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.58,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.56,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.58,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.58,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.56,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.58,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.58,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.56,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.58,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.58,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.56,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Bridge': {
                    'med': {
                        'accuracy': 0.58,
                        'destroy_capacity': 0.18,
                    },
                    'small': {
                        'accuracy': 0.56,
                        'destroy_capacity': 0.22,
                    },
                },
                'ship': {
                    'big': {
                        'accuracy': 0.58,
                        'destroy_capacity': 0.28,
                    },
                    'med': {
                        'accuracy': 0.53,
                        'destroy_capacity': 0.32,
                    },
                    'small': {
                        'accuracy': 0.48,
                        'destroy_capacity': 0.38,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_ASM.md; cost/efficiency stime B.
        "Kh-555": {
            "type": 'ASM',
            "model": 'Kh-555',
            "munition_class": "cruise",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: default di classe, nessuna coppia diametro-massa (Proposta_Dati_Bersagli_Intercettabili.md §5.1, D6 (a))
            # diameter_mm e mass_kg non scritti: nessun dato dimensionale (Proposta dati §8, D6 (a))
            "users": ['USSR', 'Russia', 'Ukraine'],
            "task": ['Strike'],
            "start_service": 1992,
            "end_service": None,
            "cost": 2000,
            "warhead": 400,
            "range": 3500,
            "max_speed": 240,
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                'Soft': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.92,
                    },
                    'med': {
                        'accuracy': 0.68,
                        'destroy_capacity': 0.88,
                    },
                    'small': {
                        'accuracy': 0.58,
                        'destroy_capacity': 0.83,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.62,
                        'destroy_capacity': 0.3,
                    },
                    'med': {
                        'accuracy': 0.57,
                        'destroy_capacity': 0.35,
                    },
                    'small': {
                        'accuracy': 0.52,
                        'destroy_capacity': 0.4,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 0.57,
                        'destroy_capacity': 0.08,
                    },
                    'med': {
                        'accuracy': 0.52,
                        'destroy_capacity': 0.12,
                    },
                    'small': {
                        'accuracy': 0.47,
                        'destroy_capacity': 0.15,
                    },
                },
                'Structure': {
                    'big': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.45,
                    },
                    'med': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.55,
                    },
                    'small': {
                        'accuracy': 0.61,
                        'destroy_capacity': 0.6,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.6,
                    },
                    'med': {
                        'accuracy': 0.63,
                        'destroy_capacity': 0.65,
                    },
                    'small': {
                        'accuracy': 0.58,
                        'destroy_capacity': 0.7,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.63,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.63,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.61,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.63,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.63,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.61,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.63,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.63,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.61,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.63,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.63,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.61,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.63,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.63,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.61,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Bridge': {
                    'med': {
                        'accuracy': 0.63,
                        'destroy_capacity': 0.25,
                    },
                    'small': {
                        'accuracy': 0.61,
                        'destroy_capacity': 0.3,
                    },
                },
                'ship': {
                    'big': {
                        'accuracy': 0.63,
                        'destroy_capacity': 0.35,
                    },
                    'med': {
                        'accuracy': 0.58,
                        'destroy_capacity': 0.4,
                    },
                    'small': {
                        'accuracy': 0.53,
                        'destroy_capacity': 0.45,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_ASM.md; cost/efficiency stime B.
        "Kh-59M": {
            "type": 'ASM',
            "model": 'Kh-59M',
            "munition_class": "cruise",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: metro del Maverick R1-K, voce non minore dell'Harpoon (esito T!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 380,  # STIMA [S]: ru-wiki, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 930,  # STIMA [S]: ru-wiki, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ['USSR', 'Russia', 'India', 'China', 'Algeria'],
            "task": ['Anti_Ship', 'Strike', 'SEAD'],
            "start_service": 1990,
            "end_service": None,
            "cost": 800,
            "warhead": 360,
            "range": 115,
            "max_speed": 310,
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                'Soft': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 1,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 1,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.95,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 1,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.8,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.85,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 0.9,
                    },
                },
                'Structure': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.5,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.6,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.85,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.9,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.95,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.95,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.95,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.95,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.95,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.95,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.95,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.95,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.95,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.95,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Bridge': {
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.6,
                    },
                    'small': {
                        'accuracy': 0.95,
                        'destroy_capacity': 1,
                    },
                },
                'ship': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.8,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.85,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_ASM.md; cost/efficiency stime B.
        "LD-10": {
            "type": 'ASM',
            "model": 'LD-10',
            "munition_class": "arm",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": False,  # STIMA [S]: metro del Maverick R1-K, voce non maggiore dell'ancora bassa (esito F!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 200,  # STIMA [S]: zh-wiki, GlobalSecurity (203 mm e 234 kg Deagel, portata 60 km), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 200,  # STIMA [S]: zh-wiki, GlobalSecurity (203 mm e 234 kg Deagel, portata 60 km), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ['China'],
            "task": ['SEAD'],
            "start_service": 2012,
            "end_service": None,
            "cost": 150,
            "warhead": 20,
            "range": 80,
            "max_speed": 600,
            "perc_efficiency_variability": 0.25,
            "efficiency": {
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.3,
                    },
                    'med': {
                        'accuracy': 0.55,
                        'destroy_capacity': 0.5,
                    },
                    'small': {
                        'accuracy': 0.6,
                        'destroy_capacity': 0.75,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_ASM.md; cost/efficiency stime B.
        "KD-63": {
            "type": 'ASM',
            "model": 'KD-63',
            "munition_class": "cruise",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2 (D3.2 (a): solo da bombardiere)
            "ad_detectable": True,  # STIMA [S]: metro del Maverick R1-K, voce non minore dell'Harpoon (esito T!, Proposta_Dati_Bersagli_Intercettabili.md §5.2)
            "diameter_mm": 760,  # STIMA [S]: GlobalSecurity (fonte unica, non verificata dal principale), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "mass_kg": 2000,  # STIMA [S]: GlobalSecurity (fonte unica, non verificata dal principale), Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "users": ['China'],
            "task": ['Strike'],
            "start_service": 2005,
            "end_service": None,
            "cost": 1100,
            "warhead": 500,
            "range": 180,
            "max_speed": 250,
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                'Soft': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.95,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.9,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.8,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.4,
                    },
                    'med': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.5,
                    },
                    'small': {
                        'accuracy': 0.55,
                        'destroy_capacity': 0.6,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.15,
                    },
                    'med': {
                        'accuracy': 0.6,
                        'destroy_capacity': 0.25,
                    },
                    'small': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.35,
                    },
                },
                'Structure': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.5,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.6,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.7,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.65,
                    },
                    'med': {
                        'accuracy': 0.73,
                        'destroy_capacity': 0.72,
                    },
                    'small': {
                        'accuracy': 0.68,
                        'destroy_capacity': 0.8,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.7,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.68,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.7,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.68,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.7,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.68,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.7,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.68,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.7,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.68,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Bridge': {
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.35,
                    },
                    'small': {
                        'accuracy': 0.68,
                        'destroy_capacity': 0.45,
                    },
                },
                'ship': {
                    'big': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.4,
                    },
                    'med': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.5,
                    },
                    'small': {
                        'accuracy': 0.6,
                        'destroy_capacity': 0.6,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_ASM.md; cost/efficiency stime B.
        "KD-63B": {
            "type": 'ASM',
            "model": 'KD-63B',
            "munition_class": "cruise",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2 (D3.2 (a): solo da bombardiere)
            "ad_detectable": True,  # STIMA [S]: default di classe, nessuna coppia diametro-massa (Proposta_Dati_Bersagli_Intercettabili.md §5.1, D6 (a))
            # diameter_mm e mass_kg non scritti: nessun dato dimensionale (Proposta dati §8, D6 (a))
            "users": ['China'],
            "task": ['Strike'],
            "start_service": 2013,
            "end_service": None,
            "cost": 1150,
            "warhead": 500,
            "range": 180,
            "max_speed": 250,
            "perc_efficiency_variability": 0.08,
            "efficiency": {
                'Soft': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 0.97,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.93,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.85,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.72,
                        'destroy_capacity': 0.42,
                    },
                    'med': {
                        'accuracy': 0.68,
                        'destroy_capacity': 0.52,
                    },
                    'small': {
                        'accuracy': 0.58,
                        'destroy_capacity': 0.62,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 0.68,
                        'destroy_capacity': 0.18,
                    },
                    'med': {
                        'accuracy': 0.63,
                        'destroy_capacity': 0.28,
                    },
                    'small': {
                        'accuracy': 0.53,
                        'destroy_capacity': 0.38,
                    },
                },
                'Structure': {
                    'big': {
                        'accuracy': 0.78,
                        'destroy_capacity': 0.52,
                    },
                    'med': {
                        'accuracy': 0.78,
                        'destroy_capacity': 0.62,
                    },
                    'small': {
                        'accuracy': 0.73,
                        'destroy_capacity': 0.72,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.78,
                        'destroy_capacity': 0.68,
                    },
                    'med': {
                        'accuracy': 0.76,
                        'destroy_capacity': 0.75,
                    },
                    'small': {
                        'accuracy': 0.71,
                        'destroy_capacity': 0.82,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.73,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.73,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.71,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.73,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.73,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.71,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.73,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.73,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.71,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.73,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.73,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.71,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.73,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.73,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.71,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Bridge': {
                    'med': {
                        'accuracy': 0.73,
                        'destroy_capacity': 0.38,
                    },
                    'small': {
                        'accuracy': 0.71,
                        'destroy_capacity': 0.48,
                    },
                },
                'ship': {
                    'big': {
                        'accuracy': 0.73,
                        'destroy_capacity': 0.42,
                    },
                    'med': {
                        'accuracy': 0.68,
                        'destroy_capacity': 0.52,
                    },
                    'small': {
                        'accuracy': 0.63,
                        'destroy_capacity': 0.62,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_ASM.md; cost/efficiency stime B.
        "KD-20": {
            "type": 'ASM',
            "model": 'KD-20',
            "munition_class": "cruise",  # STIMA [S]: classe approvata, Proposta_Dati_Bersagli_Intercettabili.md §10.2
            "ad_detectable": True,  # STIMA [S]: default di classe, nessuna coppia diametro-massa (Proposta_Dati_Bersagli_Intercettabili.md §5.1, D6 (a))
            # diameter_mm e mass_kg non scritti: nessun dato dimensionale (Proposta dati §8, D6 (a))
            "users": ['China'],
            "task": ['Strike'],
            "start_service": 2015,
            "end_service": None,
            "cost": 1500,
            "warhead": 500,
            "range": 1500,
            "max_speed": 240,
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                'Soft': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.95,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.9,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.8,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.4,
                    },
                    'med': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.5,
                    },
                    'small': {
                        'accuracy': 0.55,
                        'destroy_capacity': 0.6,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.15,
                    },
                    'med': {
                        'accuracy': 0.6,
                        'destroy_capacity': 0.25,
                    },
                    'small': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.35,
                    },
                },
                'Structure': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.5,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.6,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.7,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.65,
                    },
                    'med': {
                        'accuracy': 0.73,
                        'destroy_capacity': 0.72,
                    },
                    'small': {
                        'accuracy': 0.68,
                        'destroy_capacity': 0.8,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.7,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.68,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.7,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.68,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.7,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.68,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.7,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.68,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.7,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.68,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Bridge': {
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.35,
                    },
                    'small': {
                        'accuracy': 0.68,
                        'destroy_capacity': 0.45,
                    },
                },
                'ship': {
                    'big': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.4,
                    },
                    'med': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.5,
                    },
                    'small': {
                        'accuracy': 0.6,
                        'destroy_capacity': 0.6,
                    },
                },
            },
        },
    },
    # Campo 'release' delle bombe (Analysis/Document/Proposta_Dati_Rilascio_Bombe.md, tabella §6, approvata
    # dall'utente il 2026-09-26 con le decisioni D1-D5). Solo dato: nessun codice lo usa ancora (Proposta B).
    # Unita': quote in METRI (min_altitude AGL), velocita' in KM/H, dive_angle in gradi (min, max).
    # Attenzione: a differenza di 'max_height' dei missili (km), qui le quote sono in metri.
    # Molti valori sono STIME (confidenza B/M), dichiarate nel commento di ciascuna voce.
    # Tre forme:
    #   1) finestra singola: {'modes', 'min_altitude', 'max_altitude', 'min_speed', 'max_speed',
    #      'dive_angle', 'drag': 'low'|'high', 'glide_ratio'}
    #   2) drag selezionabile (D2: Mk-82AIR, M/71, SAMP-400LD, SAMP-250HD): 'drag': 'selectable' e due
    #      finestre 'low_drag' / 'high_drag' (ognuna con i propri modes, quote, velocita', dive_angle);
    #      'modes' di primo livello e' l'unione. La regola che sceglie la finestra (es. quota d'attacco
    #      pianificata sotto il min_altitude low_drag -> high_drag) spetta al futuro pianificatore
    #      d'attacco (Proposta B) e non e' decisa qui.
    #   3) dispenser planante (D3: BK-90*): finestra singola + 'standoff_range_km': (min, max) in km,
    #      con 'glide_ratio': None (il rapporto di planata non e' fisicamente adatto a queste armi).
    #   4) dispenser che resta sul pilone (D4: KMGU-2*): 'dispenser': True a livello di voce e finestra
    #      solo 'level' a bassa quota; il contenitore non cade, cadono i blocchi di submunizioni (drag
    #      high), quindi la distanza di sgancio e' di fatto nulla e l'aereo sorvola il bersaglio.
    'BOMBS': {
        "Mk-84": {
            "type": "Bombs",
            "model": "Mk-84",
            "users": ["USA", "UK", "Germany", "Italy", "France", "Spain", "Turkey", "Greece", "Israel", "Egypt", "Saudi Arabia", "Australia", "South Korea", "Japan", "Pakistan", "Iran"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1954,
            "end_service": None,
            "cost": 4.4,
            "warhead": 429,
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza M: min_alt stima §0.2 (radice cubica carica, ancora FAB-500M62); velocita [F3]
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 750,  # m AGL
                'max_altitude': 12000,  # m
                'min_speed': 370,  # km/h
                'max_speed': 1110,  # km/h
                'dive_angle': (0, 60),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.8},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.85},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.95},
                },
                "Armored": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.95},
                    "med": {"accuracy": 0.8, "destroy_capacity": 1},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1},
                },
                "Hard": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.65},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.7},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.8},
                },
                "Structure": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.8},
                    "med": {"accuracy": 0.9, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.95},
                    "med": {"accuracy": 0.8, "destroy_capacity": 1},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1},
                },
                "Airbase": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Bridge": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.7},
                    "med": {"accuracy": 0.9, "destroy_capacity": 0.8},
                    "small": {"accuracy": 0.8, "destroy_capacity": 0.9},
                },
                "ship": {
                    "big": {"accuracy": 0.5, "destroy_capacity": 0.85},
                    "med": {"accuracy": 0.4, "destroy_capacity": 1},
                    "small": {"accuracy": 0.2, "destroy_capacity": 1},
                },
            }
        },
        "Mk-83": {
            "type": "Bombs",
            "model": "Mk-83",
            "users": ["USA", "UK", "Germany", "Italy", "France", "Spain", "Turkey", "Greece", "Israel", "Egypt", "Saudi Arabia", "Australia", "South Korea", "Japan", "Pakistan"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1954,
            "end_service": None,
            "cost": 3.3,
            "warhead": 202,
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza M: min_alt = ancora FAB-500M62 (stessa carica); velocita [F3]
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 570,  # m AGL
                'max_altitude': 12000,  # m
                'min_speed': 370,  # km/h
                'max_speed': 1110,  # km/h
                'dive_angle': (0, 60),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.9},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.95},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1},
                },
                "Armored": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.95},
                    "med": {"accuracy": 0.75, "destroy_capacity": 1},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1},
                },
                "Hard": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.35},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.45},
                },
                "Structure": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.4},
                    "med": {"accuracy": 0.9, "destroy_capacity": 0.45},
                    "small": {"accuracy": 0.8, "destroy_capacity": 0.5},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.95},
                    "med": {"accuracy": 0.75, "destroy_capacity": 1},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1},
                },
                "Airbase": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Bridge": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.35},
                    "med": {"accuracy": 0.9, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.8, "destroy_capacity": 0.45},
                },
                "ship": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.42},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.5},
                    "small": {"accuracy": 0.3, "destroy_capacity": 0.5},
                },
            }
        },
        "Mk-82": {
            "type": "Bombs",
            "model": "Mk-82",
            "users": ["USA", "UK", "Germany", "Italy", "France", "Spain", "Turkey", "Greece", "Israel", "Egypt", "Saudi Arabia", "Australia", "South Korea", "Japan", "Pakistan"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1954,
            "end_service": None,
            "cost": 2.7,
            "warhead": 92,
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza M: min_alt stima §0.2; velocita [F3]
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 450,  # m AGL
                'max_altitude': 12000,  # m
                'min_speed': 370,  # km/h
                'max_speed': 1110,  # km/h
                'dive_angle': (0, 60),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.8},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.85},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.95},
                },
                "Armored": {
                    "big": {"accuracy": 0.9, "destroy_capacity": 0.39},
                    "med": {"accuracy": 0.85, "destroy_capacity": 0.44},
                    "small": {"accuracy": 0.75, "destroy_capacity": 0.49},
                },
                "Hard": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.18},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.22},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.26},
                },
                "Structure": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.13},
                    "med": {"accuracy": 0.9, "destroy_capacity": 0.21},
                    "small": {"accuracy": 0.8, "destroy_capacity": 0.52},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.9, "destroy_capacity": 0.69},
                    "med": {"accuracy": 0.85, "destroy_capacity": 0.74},
                    "small": {"accuracy": 0.75, "destroy_capacity": 0.79},
                },
                "Airbase": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Bridge": {
                    "med": {"accuracy": 0.9, "destroy_capacity": 0.21},
                    "small": {"accuracy": 0.8, "destroy_capacity": 0.31},
                },
                "ship": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.21},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.25},
                    "small": {"accuracy": 0.3, "destroy_capacity": 0.33},
                },
            }
        },
        "Mk-82AIR": {
            "type": "Bombs",
            "model": "Mk-82AIR",
            "users": ["USA", "UK", "Italy", "Israel", "South Korea", "Australia"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1965,
            "end_service": None,
            "cost": 4,
            "warhead": 92,
            # release: drag selezionabile, due finestre (decisione D2). Confidenza M.
            # high_drag: tabella §6 (velocita [F3] A; 60 m M/B; max_alt e dive_angle B)
            # low_drag: STIMA (B) = finestra della Mk-82 "madre" (ballute non aperto: stessa balistica)
            "release": {
                'modes': ['level', 'dive', 'loft'],  # unione dei modes delle due finestre
                'drag': 'selectable',
                'glide_ratio': None,
                'low_drag': {
                    'modes': ['level', 'dive', 'loft'],
                    'min_altitude': 450,  # m AGL
                    'max_altitude': 12000,  # m
                    'min_speed': 370,  # km/h
                    'max_speed': 1110,  # km/h
                    'dive_angle': (0, 60),  # gradi (min, max)
                },
                'high_drag': {
                    'modes': ['level', 'dive'],
                    'min_altitude': 60,  # m AGL
                    'max_altitude': 1500,  # m
                    'min_speed': 520,  # km/h
                    'max_speed': 1300,  # km/h
                    'dive_angle': (0, 30),  # gradi (min, max)
                },
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.8},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.85},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.95},
                },
                "Armored": {
                    "big": {"accuracy": 0.9, "destroy_capacity": 0.39},
                    "med": {"accuracy": 0.85, "destroy_capacity": 0.44},
                    "small": {"accuracy": 0.75, "destroy_capacity": 0.49},
                },
                "Hard": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.18},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.22},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.26},
                },
                "Structure": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.13},
                    "med": {"accuracy": 0.9, "destroy_capacity": 0.21},
                    "small": {"accuracy": 0.8, "destroy_capacity": 0.52},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.9, "destroy_capacity": 0.69},
                    "med": {"accuracy": 0.85, "destroy_capacity": 0.74},
                    "small": {"accuracy": 0.75, "destroy_capacity": 0.79},
                },
                "Airbase": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Bridge": {
                    "med": {"accuracy": 0.9, "destroy_capacity": 0.21},
                    "small": {"accuracy": 0.8, "destroy_capacity": 0.31},
                },
                "ship": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.21},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.25},
                    "small": {"accuracy": 0.3, "destroy_capacity": 0.33},
                },
            }
        },
        "GBU-10": {
            "type": "Guided bombs",
            "model": "GBU-10",
            "users": ["USA", "UK", "Germany", "Italy", "France", "Israel", "Saudi Arabia", "Australia", "South Korea", "Turkey"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1980,
            "end_service": None,
            "cost": 27,
            "warhead": 428,
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza M: min_alt della Mk-84 base (§0.2); max_alt e dive_angle stimati (B); non plana (§0.5)
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 750,  # m AGL
                'max_altitude': 10000,  # m
                'min_speed': 370,  # km/h
                'max_speed': 1110,  # km/h
                'dive_angle': (0, 45),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 1, "destroy_capacity": 1},
                    "med": {"accuracy": 0.95, "destroy_capacity": 1},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Armored": {
                    "big": {"accuracy": 1, "destroy_capacity": 1},
                    "med": {"accuracy": 0.95, "destroy_capacity": 1},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Hard": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.7},
                    "med": {"accuracy": 0.95, "destroy_capacity": 0.8},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.9},
                },
                "Structure": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.8},
                    "med": {"accuracy": 1, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1},
                },
                "Air_Defense": {
                    "big": {"accuracy": 1, "destroy_capacity": 1},
                    "med": {"accuracy": 0.95, "destroy_capacity": 1},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Airbase": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Bridge": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.7},
                    "med": {"accuracy": 1, "destroy_capacity": 0.8},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.9},
                },
                "ship": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.85},
                    "med": {"accuracy": 0.6, "destroy_capacity": 1},
                    "small": {"accuracy": 0.4, "destroy_capacity": 1},
                },
            }
        },
        "GBU-16": {
            "type": "Guided bombs",
            "model": "GBU-16",
            "users": ["USA", "UK", "Germany", "Italy", "France", "Israel", "Saudi Arabia", "Australia", "South Korea", "Turkey"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1970,
            "end_service": None,
            "cost": 25,
            "warhead": 202,
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza M: min_alt della Mk-83 base; max_alt e dive_angle stimati (B); non plana (§0.5)
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 570,  # m AGL
                'max_altitude': 10000,  # m
                'min_speed': 370,  # km/h
                'max_speed': 1110,  # km/h
                'dive_angle': (0, 45),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.95, "destroy_capacity": 0.95},
                    "med": {"accuracy": 0.9, "destroy_capacity": 1},
                    "small": {"accuracy": 0.85, "destroy_capacity": 1},
                },
                "Armored": {
                    "big": {"accuracy": 0.95, "destroy_capacity": 0.85},
                    "med": {"accuracy": 0.9, "destroy_capacity": 0.95},
                    "small": {"accuracy": 0.85, "destroy_capacity": 1},
                },
                "Hard": {
                    "big": {"accuracy": 0.95, "destroy_capacity": 0.35},
                    "med": {"accuracy": 0.9, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.85, "destroy_capacity": 0.45},
                },
                "Structure": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.4},
                    "med": {"accuracy": 1, "destroy_capacity": 0.45},
                    "small": {"accuracy": 0.95, "destroy_capacity": 0.5},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.95, "destroy_capacity": 0.95},
                    "med": {"accuracy": 0.9, "destroy_capacity": 1},
                    "small": {"accuracy": 0.85, "destroy_capacity": 1},
                },
                "Airbase": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Bridge": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.35},
                    "med": {"accuracy": 1, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.45},
                },
                "ship": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.42},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.5},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.5},
                },
            }
        },
        "GBU-12": {
            "type": "Guided bombs",
            "model": "GBU-12",
            "users": ["USA", "UK", "Germany", "Italy", "France", "Israel", "Saudi Arabia", "Australia", "South Korea", "Turkey", "Denmark", "Norway"],
            "task": ["Strike"],
            "start_service": 1970,
            "end_service": None,
            "cost": 22,
            "warhead": 90,
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza M: min_alt della Mk-82 base (§0.2); max_alt e dive_angle stimati (B); non plana (§0.5)
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 450,  # m AGL
                'max_altitude': 10000,  # m
                'min_speed': 370,  # km/h
                'max_speed': 1110,  # km/h
                'dive_angle': (0, 45),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.95, "destroy_capacity": 0.8},
                    "med": {"accuracy": 0.9, "destroy_capacity": 0.85},
                    "small": {"accuracy": 0.85, "destroy_capacity": 0.95},
                },
                "Armored": {
                    "big": {"accuracy": 0.95, "destroy_capacity": 0.6},
                    "med": {"accuracy": 0.9, "destroy_capacity": 0.7},
                    "small": {"accuracy": 0.85, "destroy_capacity": 0.8},
                },
                "Hard": {
                    "big": {"accuracy": 0.95, "destroy_capacity": 0.15},
                    "med": {"accuracy": 0.9, "destroy_capacity": 0.2},
                    "small": {"accuracy": 0.85, "destroy_capacity": 0.25},
                },
                "Structure": {
                    "med": {"accuracy": 1, "destroy_capacity": 0.21},
                    "small": {"accuracy": 0.95, "destroy_capacity": 0.25},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.95, "destroy_capacity": 0.7},
                    "med": {"accuracy": 0.9, "destroy_capacity": 0.75},
                    "small": {"accuracy": 0.85, "destroy_capacity": 0.8},
                },
                "Airbase": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Bridge": {
                    "med": {"accuracy": 0.95, "destroy_capacity": 0.21},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.25},
                },
                "ship": {
                    "big": {"accuracy": 0.8, "destroy_capacity": 0.21},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.25},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.25},
                },
            }
        },        
        "GBU-24": {  # Paveway III
            "type": "Guided bombs",
            "model": "GBU-24",
            "users": ["USA", "UK", "Germany", "France", "Italy", "Israel", "Saudi Arabia", "Australia", "South Korea"],
            "task": ["Strike"],
            "start_service": 1983,
            "end_service": None,
            "cost": 55,
            "warhead": 429,
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza M: [F8][F9]; min_alt e min_speed stimati; glide_ratio "effettivo" da ~30 km da 10 000 m
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 60,  # m AGL
                'max_altitude': 12000,  # m
                'min_speed': 550,  # km/h
                'max_speed': 1110,  # km/h
                'dive_angle': (0, 45),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': 3.0,
            },
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 1, "destroy_capacity": 1},
                    "med": {"accuracy": 0.95, "destroy_capacity": 1},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Armored": {
                    "big": {"accuracy": 1, "destroy_capacity": 1},
                    "med": {"accuracy": 0.95, "destroy_capacity": 1},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Hard": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.7},
                    "med": {"accuracy": 0.95, "destroy_capacity": 0.8},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.9},
                },
                "Structure": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.8},
                    "med": {"accuracy": 0.95, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Air_Defense": {
                    "big": {"accuracy": 1, "destroy_capacity": 1},
                    "med": {"accuracy": 0.95, "destroy_capacity": 1},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Airbase": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Bridge": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.7},
                    "med": {"accuracy": 0.95, "destroy_capacity": 0.8},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.9},
                },
                "ship": {
                    "big": {"accuracy": 0.5, "destroy_capacity": 0.85},
                    "med": {"accuracy": 0.4, "destroy_capacity": 1},
                    "small": {"accuracy": 0.2, "destroy_capacity": 1},
                },
            },
        },
        "GBU-27": {  # bunker buster
            "type": "Guided bombs",
            "model": "GBU-27",
            "users": ["USA", "UK", "Israel", "Saudi Arabia"],
            "task": ["Strike"],
            "start_service": 1985,
            "end_service": None,
            "cost": 55,
            # testata penetrante BLU-109: carica 550 lb (~250 kg) Tritonal/PBXN-109
            # (en.wikipedia BLU-109, GlobalSecurity BLU-109; altre fonti 240-243 kg).
            # Il valore precedente (429) era quello della Mk-84 (anomalia A1).
            "warhead": 250,
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza B: min_alt da carica reale BLU-109 ~240 kg (§0.2); resto per analogia Paveway
            "release": {
                'modes': ['level', 'dive'],
                'min_altitude': 600,  # m AGL
                'max_altitude': 10000,  # m
                'min_speed': 370,  # km/h
                'max_speed': 1110,  # km/h
                'dive_angle': (0, 45),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 1, "destroy_capacity": 1},
                    "med": {"accuracy": 0.95, "destroy_capacity": 1},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Armored": {
                    "big": {"accuracy": 1, "destroy_capacity": 1},
                    "med": {"accuracy": 0.95, "destroy_capacity": 1},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Hard": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.85},
                    "med": {"accuracy": 0.95, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.95},
                },
                "Structure": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.8},
                    "med": {"accuracy": 0.95, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Air_Defense": {
                    "big": {"accuracy": 1, "destroy_capacity": 1},
                    "med": {"accuracy": 0.95, "destroy_capacity": 1},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1},
                },
                "Airbase": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.95, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.95, "destroy_capacity": 1e-8},
                },
                "Bridge": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.7},
                    "med": {"accuracy": 0.95, "destroy_capacity": 0.8},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.9},
                },
                "ship": {
                    "big": {"accuracy": 0.5, "destroy_capacity": 0.85},
                    "med": {"accuracy": 0.4, "destroy_capacity": 1},
                    "small": {"accuracy": 0.2, "destroy_capacity": 1},
                },
            },
        },
        "Mk-20": {  # aka CBU-100 anti-armor cluster
            "type": "Cluster bombs",
            "model": "Mk-20",
            "users": ["USA", "Israel", "South Korea", "Saudi Arabia"],
            "task": ["Strike"],
            "start_service": 1970,
            "end_service": None,
            "cost": 15,  # k$
            "weight": 222,  # kg
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza B: apertura Mk-339 a 1,2 s [F18] -> drag high; quote e velocita stimate
            "release": {
                'modes': ['level', 'dive'],
                'min_altitude': 150,  # m AGL
                'max_altitude': 3000,  # m
                'min_speed': 370,  # km/h
                'max_speed': 1110,  # km/h
                'dive_angle': (0, 45),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'high',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,  # percentage of efficiency variability 0-1 (100%)
            "efficiency": {
                "Air_Defense": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "big": {
                        "accuracy": 0.75,  # 1 max, 0.1 min ( hit success percentage )
                        "destroy_capacity": 2,  # element destroyed (single hit), 0.1 min ( element destroy capacity )
                    },
                    "med": {
                        "accuracy": 0.7,
                        "destroy_capacity": 5,
                    },
                    "small": {
                        "accuracy": 0.65,
                        "destroy_capacity": 7,
                    }
                },
                "Soft": {  # mobile target(artillery group)
                    "big": {
                        "accuracy": 0.75,
                        "destroy_capacity": 3,
                    },
                    "med": {
                        "accuracy": 0.7,
                        "destroy_capacity": 5,
                    },
                    "small": {
                        "accuracy": 0.65,
                        "destroy_capacity": 7,
                    }
                },
                "Armored": {  # mobile target armor
                    "big": {
                        "accuracy": 0.75,
                        "destroy_capacity": 3,
                    },
                    "med": {
                        "accuracy": 0.7,
                        "destroy_capacity": 5,
                    },
                    "small": {
                        "accuracy": 0.65,
                        "destroy_capacity": 7,
                    }
                },
            },
        },
        "BLG66": {  # aka Belouga cluster soft target
            "type": "Cluster bombs",
            "model": "BLG66",
            "users": ["France", "Chile", "Iraq", "Nigeria", "Pakistan", "Saudi Arabia"],
            "task": ["Strike"],
            "start_service": 1980,
            "end_service": None,
            "cost": 15,  # k$
            "weight": 305,  # kg
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza M: rilascio radente; 60 m e velocita da letteratura non riverificata (M), max_alt 500 m stima (B)
            "release": {
                'modes': ['level'],
                'min_altitude': 60,  # m AGL
                'max_altitude': 500,  # m
                'min_speed': 650,  # km/h
                'max_speed': 1020,  # km/h
                'dive_angle': None,  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'high',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,  # percentage of efficiency variability 0-1 (100%)
            "efficiency": {
                "Air_Defense": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "big": {
                        "accuracy": 0.75,  # 1 max, 0.1 min ( hit success percentage )
                        "destroy_capacity": 2.1,  # element destroyed (single hit), 0.1 min ( element destroy capacity )
                    },
                    "med": {
                        "accuracy": 0.7,
                        "destroy_capacity": 3.2,
                    },
                    "small": {
                        "accuracy": 0.65,
                        "destroy_capacity": 4.5,
                    }
                },
                "Soft": {  # mobile target(artillery group)
                    "big": {
                        "accuracy": 0.7,
                        "destroy_capacity": 2.7,
                    },
                    "med": {
                        "accuracy": 0.6,
                        "destroy_capacity": 4.5,
                    },
                    "small": {
                        "accuracy": 0.5,
                        "destroy_capacity": 6.5,
                    }
                },
                "Armored": {  # anti-armor capability
                    "big": {
                        "accuracy": 0.75,  # 1 max, 0.1 min ( hit success percentage )
                        "destroy_capacity": 1,  # element destroyed (single hit), 0.1 min ( element destroy capacity )
                    },
                    "med": {
                        "accuracy": 0.7,
                        "destroy_capacity": 1.5,
                    },
                    "small": {
                        "accuracy": 0.65,
                        "destroy_capacity": 2,
                    }
                },
            },
        },
        "CBU-52B": {  # aka cluster soft target
            "type": "Cluster bombs",
            "model": "CBU-52B",
            "users": ["USA", "Israel", "South Korea"],
            "task": ["Strike"],
            "start_service": 1970,
            "end_service": None,
            "cost": 17,  # k$
            "weight": 347,  # kg
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza B: spoletta Mk-339 [F19]; quote e velocita stimate
            "release": {
                'modes': ['level', 'dive'],
                'min_altitude': 300,  # m AGL
                'max_altitude': 3000,  # m
                'min_speed': 370,  # km/h
                'max_speed': 1110,  # km/h
                'dive_angle': (0, 45),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'high',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,  # percentage of efficiency variability 0-1 (100%)
            "efficiency": {
                "Air_Defense": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "big": {
                        "accuracy": 0.75,  # 1 max, 0.1 min ( hit success percentage )
                        "destroy_capacity": 2.5,  # element destroyed (single hit), 0.1 min ( element destroy capacity )
                    },
                    "med": {
                        "accuracy": 0.7,
                        "destroy_capacity": 3.7,
                    },
                    "small": {
                        "accuracy": 0.65,
                        "destroy_capacity": 5,
                    }
                },
                "Soft": {  # mobile target(artillery group)
                    "big": {
                        "accuracy": 0.7,
                        "destroy_capacity": 3,
                    },
                    "med": {
                        "accuracy": 0.6,
                        "destroy_capacity": 5,
                    },
                    "small": {
                        "accuracy": 0.5,
                        "destroy_capacity": 7,
                    }
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 1},
                    "med": {"accuracy": 0.6, "destroy_capacity": 1.5},
                    "small": {"accuracy": 0.5, "destroy_capacity": 2},
                },
            },
        },
        "BK-90MJ1": {  # aka DWS 39 Mjölner MJ1 soft target, mj2 anti-armor, mj1+2 both, cluster bomb
            "type": "Cluster bombs",
            "model": "BK-90MJ1",
            "users": ["Sweden"],
            "task": ["Strike"],
            "start_service": 1990,
            "end_service": None,
            "cost": 15,  # k$
            "weight": 598,  # kg
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza M/B: [F20] fonte secondaria: 50-500 m, Mach 0,6-0,9, gittata ~5-10 km; standoff_range_km stima (B)
            "release": {
                'modes': ['level'],
                'min_altitude': 50,  # m AGL
                'max_altitude': 500,  # m
                'min_speed': 735,  # km/h
                'max_speed': 1100,  # km/h
                'dive_angle': None,  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
                'standoff_range_km': (5, 10),  # km (min, max): distanza di sgancio del dispenser planante, STIMA (B)
            },
            "perc_efficiency_variability": 0.1,  # percentage of efficiency variability 0-1 (100%)
            "efficiency": {
                "Air_Defense": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "big": {
                        "accuracy": 0.7,  # 1 max, 0.1 min ( hit success percentage )
                        "destroy_capacity": 2,  # element destroyed (single hit), 0.1 min ( element destroy capacity )
                    },
                    "med": {
                        "accuracy": 0.6,
                        "destroy_capacity": 3,
                    },
                    "small": {
                        "accuracy": 0.5,
                        "destroy_capacity": 4,
                    }
                },
                "Armored": {  # anti-armor capability
                    "big": {
                        "accuracy": 0.7,  # 1 max, 0.1 min ( hit success percentage )
                        "destroy_capacity": 2,  # element destroyed (single hit), 0.1 min ( element destroy capacity )
                    },
                    "med": {
                        "accuracy": 0.6,
                        "destroy_capacity": 3,
                    },
                    "small": {
                        "accuracy": 0.5,
                        "destroy_capacity": 4,
                    }
                },
                "Soft": {  # mobile target(artillery group)
                    "big": {
                        "accuracy": 0.7,
                        "destroy_capacity": 3,
                    },
                    "med": {
                        "accuracy": 0.6,
                        "destroy_capacity": 5,
                    },
                    "small": {
                        "accuracy": 0.5,
                        "destroy_capacity": 7,
                    }
                },
            },
        },
        "BK-90MJ1-2": {  # aka DWS 39 Mjölner MJ1 soft target, mj2 anti-armor, mj1+2 both, cluster bomb
            "type": "Cluster bombs",
            "model": "BK-90MJ1-2",
            "users": ["Sweden"],
            "task": ["Strike"],
            "start_service": 1990,
            "end_service": None,
            "cost": 15,  # k$
            "weight": 605,  # kg
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza M/B: [F20] fonte secondaria: 50-500 m, Mach 0,6-0,9, gittata ~5-10 km; standoff_range_km stima (B)
            "release": {
                'modes': ['level'],
                'min_altitude': 50,  # m AGL
                'max_altitude': 500,  # m
                'min_speed': 735,  # km/h
                'max_speed': 1100,  # km/h
                'dive_angle': None,  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
                'standoff_range_km': (5, 10),  # km (min, max): distanza di sgancio del dispenser planante, STIMA (B)
            },
            "perc_efficiency_variability": 0.1,  # percentage of efficiency variability 0-1 (100%)
            "efficiency": {
                "Air_Defense": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "big": {
                        "accuracy": 0.7,  # 1 max, 0.1 min ( hit success percentage )
                        "destroy_capacity": 2,  # element destroyed (single hit), 0.1 min ( element destroy capacity )
                    },
                    "med": {
                        "accuracy": 0.6,
                        "destroy_capacity": 3,
                    },
                    "small": {
                        "accuracy": 0.5,
                        "destroy_capacity": 4,
                    }
                },
                "Armored": {  # anti-armor capability
                    "big": {
                        "accuracy": 0.7,  # 1 max, 0.1 min ( hit success percentage )
                        "destroy_capacity": 3,  # element destroyed (single hit), 0.1 min ( element destroy capacity )
                    },
                    "med": {
                        "accuracy": 0.6,
                        "destroy_capacity": 4,
                    },
                    "small": {
                        "accuracy": 0.5,
                        "destroy_capacity": 5,
                    }
                },
                "Soft": {  # mobile target(artillery group)
                    "big": {
                        "accuracy": 0.7,
                        "destroy_capacity": 3,
                    },
                    "med": {
                        "accuracy": 0.6,
                        "destroy_capacity": 5,
                    },
                    "small": {
                        "accuracy": 0.5,
                        "destroy_capacity": 7,
                    }
                },
            },
        },
        "BK-90MJ2": {  # aka DWS 39 Mjölner MJ1 soft target, mj2 anti-armor, mj1+2 both, cluster bomb
            "type": "Cluster bombs",
            "model": "BK-90MJ2",
            "users": ["Sweden"],
            "task": ["Strike"],
            "start_service": 1990,
            "end_service": None,
            "cost": 15,  # k$
            "weight": 605,  # kg
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza M/B: [F20] fonte secondaria: 50-500 m, Mach 0,6-0,9, gittata ~5-10 km; standoff_range_km stima (B)
            "release": {
                'modes': ['level'],
                'min_altitude': 50,  # m AGL
                'max_altitude': 500,  # m
                'min_speed': 735,  # km/h
                'max_speed': 1100,  # km/h
                'dive_angle': None,  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
                'standoff_range_km': (5, 10),  # km (min, max): distanza di sgancio del dispenser planante, STIMA (B)
            },
            "perc_efficiency_variability": 0.1,  # percentage of efficiency variability 0-1 (100%)
            "efficiency": {
                "Air_Defense": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "big": {
                        "accuracy": 0.7,  # 1 max, 0.1 min ( hit success percentage )
                        "destroy_capacity": 2,  # element destroyed (single hit), 0.1 min ( element destroy capacity )
                    },
                    "med": {
                        "accuracy": 0.6,
                        "destroy_capacity": 3,
                    },
                    "small": {
                        "accuracy": 0.5,
                        "destroy_capacity": 4,
                    }
                },
                "Armored": {  # anti-armor capability
                    "big": {
                        "accuracy": 0.7,  # 1 max, 0.1 min ( hit success percentage )
                        "destroy_capacity": 3,  # element destroyed (single hit), 0.1 min ( element destroy capacity )
                    },
                    "med": {
                        "accuracy": 0.6,
                        "destroy_capacity": 4,
                    },
                    "small": {
                        "accuracy": 0.5,
                        "destroy_capacity": 5,
                    }
                },
                "Soft": {  # mobile target(artillery group)
                    "big": {
                        "accuracy": 0.7,
                        "destroy_capacity": 3,
                    },
                    "med": {
                        "accuracy": 0.6,
                        "destroy_capacity": 5,
                    },
                    "small": {
                        "accuracy": 0.5,
                        "destroy_capacity": 7,
                    }
                },
            },
        },
        "M/71": {  # HE Fragmentation bombs for AJS37 Viggen
            "type": "Bombs",
            "model": "M/71",
            "users": ["Sweden"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1970,
            "end_service": None,
            "cost": 2,  # k$
            "warhead": 40,  # kg
            # release: drag selezionabile, due finestre (decisione D2). Confidenza B.
            # high_drag: tabella §6 (analogia Mk-82AIR, nessun dato numerico) [F13]
            # low_drag: STIMA (B): quote 330-12000 m dal §1 della proposta (min_alt §0.2, carica 40 kg);
            #           velocita e dive_angle per analogia con le Mk-80 LD (Mk-82), nessuna "madre" diretta
            "release": {
                'modes': ['level', 'dive', 'loft'],  # unione dei modes delle due finestre
                'drag': 'selectable',
                'glide_ratio': None,
                'low_drag': {
                    'modes': ['level', 'dive', 'loft'],
                    'min_altitude': 330,  # m AGL
                    'max_altitude': 12000,  # m
                    'min_speed': 370,  # km/h
                    'max_speed': 1110,  # km/h
                    'dive_angle': (0, 60),  # gradi (min, max)
                },
                'high_drag': {
                    'modes': ['level', 'dive'],
                    'min_altitude': 50,  # m AGL
                    'max_altitude': 1500,  # m
                    'min_speed': 500,  # km/h
                    'max_speed': 1100,  # km/h
                    'dive_angle': (0, 30),  # gradi (min, max)
                },
            },
            "perc_efficiency_variability": 0.1,  # percentage of efficiency variability 0-1 (100%)
            "efficiency": {
                "Structure": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.08},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.15},
                },
                "ship": {  # mobile target
                    "big": {
                        "accuracy": 0.7,
                        "destroy_capacity": 0.07,
                    },
                    "med": {
                        "accuracy": 0.5,
                        "destroy_capacity": 0.12,
                    },
                    "small": {
                        "accuracy": 0.3,
                        "destroy_capacity": 0.25,
                    }
                },
                "Soft": {  # mobile target(artillery group)
                    "big": {
                        "accuracy": 0.8,
                        "destroy_capacity": 0.9,
                    },
                    "med": {
                        "accuracy": 0.8,
                        "destroy_capacity": 1,
                    },
                    "small": {
                        "accuracy": 0.7,
                        "destroy_capacity": 1,
                    }
                },
                "Armored": {  # mobile target armor non è presente in targetlist, cmq valuta se inserirlo x distinguerlo da soft
                    "big": {
                        "accuracy": 0.8,
                        "destroy_capacity": 0.2,
                    },
                    "med": {
                        "accuracy": 0.8,
                        "destroy_capacity": 0.4,
                    },
                    "small": {
                        "accuracy": 0.7,
                        "destroy_capacity": 0.5,
                    }
                },
                "Hard": {
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.05},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.1},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.9, "destroy_capacity": 0.2},
                    "med": {"accuracy": 0.85, "destroy_capacity": 0.25},
                    "small": {"accuracy": 0.75, "destroy_capacity": 0.35},
                },
                "Airbase": {
                    "big": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1e-8},
                },
            },
        },
        "SAMP-400LD": {  # SAMP-21 400 kg (Mk-83)
            "type": "Bombs",
            "model": "SAMP-400LD",
            "users": ["France", "Greece"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1950,
            "end_service": None,
            "cost": 3.3,  # k$
            "warhead": 202,  # kg
            # release: finestra singola, non selezionabile (decisione utente 2026-09-26: il nome
            # "LD" = Low Drag indica che questa voce non ha una configurazione frenata; la D2
            # (drag selezionabile) si applica solo a Mk-82AIR/M-71/SAMP-250HD). Tabella §6
            # (Proposta_Dati_Rilascio_Bombe.md), confidenza B: analogia Mk-83, stessa carica 202 kg.
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 570,  # m AGL
                'max_altitude': 12000,  # m
                'min_speed': 370,  # km/h
                'max_speed': 1110,  # km/h
                'dive_angle': (0, 60),  # gradi (min, max)
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,  # percentage of efficiency variability 0-1 (100%)
            "efficiency": {
                "Structure": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "big": {
                        "accuracy": 1,  # 1 max, 0.1 min ( hit success percentage )
                        "destroy_capacity": 0.4,  # 1 max: element destroyed (single hit), 0.1 min ( element destroy capacity )
                    },
                    "med": {
                        "accuracy": 0.9,
                        "destroy_capacity": 0.45,
                    },
                    "small": {
                        "accuracy": 0.8,
                        "destroy_capacity": 0.5,
                    }
                },
                "Bridge": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "big": {
                        "accuracy": 1,
                        "destroy_capacity": 0.35,
                    },
                    "med": {
                        "accuracy": 0.9,
                        "destroy_capacity": 0.4,
                    },
                    "small": {
                        "accuracy": 0.8,
                        "destroy_capacity": 0.45,
                    }
                },
                "ship": {  # mobile target
                    "big": {
                        "accuracy": 0.7,
                        "destroy_capacity": 0.42,
                    },
                    "med": {
                        "accuracy": 0.5,
                        "destroy_capacity": 0.5,
                    },
                    "small": {
                        "accuracy": 0.3,
                        "destroy_capacity": 0.5,
                    }
                },
                "Soft": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "med": {
                        "accuracy": 0.9,
                        "destroy_capacity": 0.95,
                    },
                    "small": {
                        "accuracy": 0.9,
                        "destroy_capacity": 1,
                    }
                },
                "Armored": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.85},
                    "med": {"accuracy": 0.75, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.65, "destroy_capacity": 1},
                },
                "Hard": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.35},
                    "med": {"accuracy": 0.75, "destroy_capacity": 0.45},
                    "small": {"accuracy": 0.65, "destroy_capacity": 0.55},
                },
                "Air_Defense": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "med": {
                        "accuracy": 0.85,
                        "destroy_capacity": 0.75,
                    },
                    "small": {
                        "accuracy": 0.75,
                        "destroy_capacity": 0.9,
                    }
                },
                "Airbase": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
            },
        },
        "SAMP-250HD": {  # SAMP-19 250 kg (Mk-82)
            "type": "Bombs",
            "model": "SAMP-250HD",
            "users": ["France", "Greece"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1950,
            "end_service": None,
            "cost": 2.7,  # k$
            "warhead": 92,  # kg
            # release: drag selezionabile, due finestre (decisione D2). Confidenza B.
            # high_drag: tabella §6 (analogia Mk-82AIR) [F12]
            # low_drag: STIMA (B) per analogia con la Mk-82 (stessa carica 92 kg, finestra §6 della Mk-82)
            "release": {
                'modes': ['level', 'dive', 'loft'],  # unione dei modes delle due finestre
                'drag': 'selectable',
                'glide_ratio': None,
                'low_drag': {
                    'modes': ['level', 'dive', 'loft'],
                    'min_altitude': 450,  # m AGL
                    'max_altitude': 12000,  # m
                    'min_speed': 370,  # km/h
                    'max_speed': 1110,  # km/h
                    'dive_angle': (0, 60),  # gradi (min, max)
                },
                'high_drag': {
                    'modes': ['level', 'dive'],
                    'min_altitude': 60,  # m AGL
                    'max_altitude': 1500,  # m
                    'min_speed': 520,  # km/h
                    'max_speed': 1100,  # km/h
                    'dive_angle': (0, 30),  # gradi (min, max)
                },
            },
            "perc_efficiency_variability": 0.1,  # percentage of efficiency variability 0-1 (100%)
            "efficiency": {
                "Structure": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "med": {
                        "accuracy": 0.9,
                        "destroy_capacity": 0.21,
                    },
                    "small": {
                        "accuracy": 0.8,
                        "destroy_capacity": 0.52,
                    }
                },
                "Bridge": {
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.15},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.25},
                },
                "ship": {  # mobile target
                    "big": {
                        "accuracy": 0.7,
                        "destroy_capacity": 0.21,
                    },
                    "med": {
                        "accuracy": 0.5,
                        "destroy_capacity": 0.25,
                    },
                    "small": {
                        "accuracy": 0.3,
                        "destroy_capacity": 0.25,
                    }
                },
                "Soft": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "med": {
                        "accuracy": 0.8,
                        "destroy_capacity": 0.7,
                    },
                    "small": {
                        "accuracy": 0.7,
                        "destroy_capacity": 0.8,
                    }
                },
                "Armored": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.6},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.65},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.7},
                },
                "Hard": {
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.2},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.3},
                },
                "Air_Defense": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "med": {
                        "accuracy": 0.8,
                        "destroy_capacity": 0.65,
                    },
                    "small": {
                        "accuracy": 0.7,
                        "destroy_capacity": 0.8,
                    }
                },
                "Airbase": {
                    "big": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1e-8},
                },
            },
        },

        # red
        "FAB-1500M54": {
            "type": "Bombs",
            "model": "FAB-1500M54",
            "users": ["USSR", "Russia"],
            "task": ["Strike"],
            "start_service": 1962,
            "end_service": None,
            "cost": 6,  # k$
            "warhead": 667,  # kg
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza M: max_alt/max_speed [F15] (A); min_alt stima §0.2, min_speed e dive_angle stimati (B)
            "release": {
                'modes': ['level', 'dive'],
                'min_altitude': 850,  # m AGL
                'max_altitude': 12500,  # m
                'min_speed': 500,  # km/h
                'max_speed': 1200,  # km/h
                'dive_angle': (0, 30),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 1},
                    "med": {"accuracy": 0.75, "destroy_capacity": 1},
                    "small": {"accuracy": 0.65, "destroy_capacity": 1},
                },
                "Armored": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 1},
                    "med": {"accuracy": 0.75, "destroy_capacity": 1},
                    "small": {"accuracy": 0.65, "destroy_capacity": 1},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 1},
                    "med": {"accuracy": 0.75, "destroy_capacity": 1},
                    "small": {"accuracy": 0.65, "destroy_capacity": 1},
                },
                "Hard": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.7},
                    "med": {"accuracy": 0.75, "destroy_capacity": 0.8},
                    "small": {"accuracy": 0.65, "destroy_capacity": 0.85},
                },
                "Structure": {
                    "big": {
                        "accuracy": 1,
                        "destroy_capacity": 0.88
                    },
                    "med": {
                        "accuracy": 0.9,
                        "destroy_capacity": 1
                    },
                    "small": {
                        "accuracy": 0.8,
                        "destroy_capacity": 1
                    }
                },
                "Bridge": {
                    "big": {
                        "accuracy": 1,
                        "destroy_capacity": 0.9
                    },
                    "med": {
                        "accuracy": 0.9,
                        "destroy_capacity": 1
                    },
                    "small": {
                        "accuracy": 0.8,
                        "destroy_capacity": 1
                    }
                },
                "ship": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.85},
                    "med": {"accuracy": 0.5, "destroy_capacity": 1},
                    "small": {"accuracy": 0.3, "destroy_capacity": 1},
                },
                "Airbase": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
            }
        },            
        "FAB-500M62": {
            "type": "Bombs",
            "model": "FAB-500M62",
            "users": ["USSR", "Russia", "India", "Syria", "Iraq", "Libya", "Algeria", "North Korea"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1962,
            "end_service": None,
            "cost": 3.3,  # k$
            "warhead": 201,  # kg
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza A: quote e velocita [F1][F2] (ancora di §0.2); dive_angle stimato (B)
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 570,  # m AGL
                'max_altitude': 12000,  # m
                'min_speed': 500,  # km/h
                'max_speed': 1180,  # km/h
                'dive_angle': (0, 60),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Structure": {
                    "big": {
                        "accuracy": 1,
                        "destroy_capacity": 0.4
                    },
                    "med": {
                        "accuracy": 0.9,
                        "destroy_capacity": 0.45
                    },
                    "small": {
                        "accuracy": 0.8,
                        "destroy_capacity": 0.5
                    }
                },
                "Bridge": {
                    "big": {
                        "accuracy": 1,
                        "destroy_capacity": 0.35
                    },
                    "med": {
                        "accuracy": 0.9,
                        "destroy_capacity": 0.4
                    },
                    "small": {
                        "accuracy": 0.8,
                        "destroy_capacity": 0.45
                    }
                },
                "ship": {
                    "big": {
                        "accuracy": 0.7,
                        "destroy_capacity": 0.42
                    },
                    "med": {
                        "accuracy": 0.5,
                        "destroy_capacity": 0.5
                    },
                    "small": {
                        "accuracy": 0.3,
                        "destroy_capacity": 0.5
                    }
                },
                "Soft": {
                    "big": {
                        "accuracy": 0.85,
                        "destroy_capacity": 1
                    },
                    "med": {
                        "accuracy": 0.75,
                        "destroy_capacity": 1
                    },
                    "small": {
                        "accuracy": 0.65,
                        "destroy_capacity": 1
                    }
                },
                "Armored": {
                    "big": {
                        "accuracy": 0.85,
                        "destroy_capacity": 0.8
                    },
                    "med": {
                        "accuracy": 0.75,
                        "destroy_capacity": 0.9
                    },
                    "small": {
                        "accuracy": 0.7,
                        "destroy_capacity": 1
                    }
                },
                "Air_Defense": {
                    "big": {
                        "accuracy": 0.85,
                        "destroy_capacity": 0.95
                    },
                    "med": {
                        "accuracy": 0.75,
                        "destroy_capacity": 1
                    },
                    "small": {
                        "accuracy": 0.7,
                        "destroy_capacity": 1
                    }
                },
                "Hard": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.35},
                    "med": {"accuracy": 0.75, "destroy_capacity": 0.45},
                    "small": {"accuracy": 0.65, "destroy_capacity": 0.55},
                },
                "Airbase": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
            }
        },            
        "FAB-250M54": {
            "type": "Bombs",
            "model": "FAB-250M54",
            "users": ["USSR", "Russia", "India", "Syria", "Iraq", "Libya", "Algeria", "North Korea"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1962,
            "end_service": None,
            "cost": 2.7,  # k$
            "warhead": 94,  # kg
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza B/M: min_alt stima §0.2; resto per analogia FAB-500M62
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 450,  # m AGL
                'max_altitude': 12000,  # m
                'min_speed': 500,  # km/h
                'max_speed': 1180,  # km/h
                'dive_angle': (0, 60),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Structure": {
                    "big": {
                        "accuracy": 1,
                        "destroy_capacity": 0.15
                    },
                    "med": {
                        "accuracy": 0.9,
                        "destroy_capacity": 0.22
                    },
                    "small": {
                        "accuracy": 0.8,
                        "destroy_capacity": 0.53
                    }
                },
                "Bridge": {
                    "med": {
                        "accuracy": 0.9,
                        "destroy_capacity": 0.22
                    },
                    "small": {
                        "accuracy": 0.8,
                        "destroy_capacity": 0.33
                    }
                },
                "ship": {
                    "big": {
                        "accuracy": 0.7,
                        "destroy_capacity": 0.22
                    },
                    "med": {
                        "accuracy": 0.5,
                        "destroy_capacity": 0.27
                    },
                    "small": {
                        "accuracy": 0.3,
                        "destroy_capacity": 0.35
                    }
                },
                "Soft": {
                    "med": {
                        "accuracy": 0.8,
                        "destroy_capacity": 0.85
                    },
                    "small": {
                        "accuracy": 0.7,
                        "destroy_capacity": 0.95
                    }
                },
                "Armored": {
                    "big": {
                        "accuracy": 0.85,
                        "destroy_capacity": 0.65
                    },
                    "med": {
                        "accuracy": 0.8,
                        "destroy_capacity": 0.7
                    },
                    "small": {
                        "accuracy": 0.7,
                        "destroy_capacity": 0.75
                    }
                },
                "Air_Defense": {
                    "big": {
                        "accuracy": 0.9,
                        "destroy_capacity": 0.7
                    },
                    "med": {
                        "accuracy": 0.85,
                        "destroy_capacity": 0.75
                    },
                    "small": {
                        "accuracy": 0.75,
                        "destroy_capacity": 0.8
                    }
                },
                "Hard": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.15},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.2},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.3},
                },
                "Airbase": {
                    "big": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1e-8},
                },
            }
        },        
        "FAB-100": {
            "type": "Bombs",
            "model": "FAB-100",
            "users": ["USSR", "Russia", "India", "Syria", "Iraq", "North Korea"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1962,
            "end_service": None,
            "cost": 1.5,  # k$
            "warhead": 39,  # kg
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza B: nessun dato d'impiego: min_alt stima §0.2, resto per analogia
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 330,  # m AGL
                'max_altitude': 12000,  # m
                'min_speed': 500,  # km/h
                'max_speed': 1150,  # km/h
                'dive_angle': (0, 60),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Structure": {
                    "med": {"accuracy": 0.9, "destroy_capacity": 0.1},
                    "small": {"accuracy": 0.8, "destroy_capacity": 0.20}
                },
                "ship": {
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.1},
                    "small": {"accuracy": 0.3, "destroy_capacity": 0.2}
                },
                "Soft": {
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.5}
                },
                "Armored": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.2},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.25},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.35}
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.9, "destroy_capacity": 0.25},
                    "med": {"accuracy": 0.85, "destroy_capacity": 0.3},
                    "small": {"accuracy": 0.75, "destroy_capacity": 0.4}
                },
                "Hard": {
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.05},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.1},
                },
                "Bridge": {
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.1},
                },
                "Airbase": {
                    "big": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.75, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.75, "destroy_capacity": 1e-8},
                },
            },
        },
        "FAB-50": {
            "type": "Bombs",
            "model": "FAB-50",
            "users": ["USSR", "Russia", "North Korea"],
            "task": ["Strike"],
            "start_service": 1950,
            "end_service": None,
            "cost": 1,  # k$
            "warhead": 20,  # kg
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza B: nessun dato d'impiego: min_alt stima §0.2, tetto e velocita ridotti (modello d'epoca)
            "release": {
                'modes': ['level', 'dive'],
                'min_altitude': 270,  # m AGL
                'max_altitude': 8000,  # m
                'min_speed': 400,  # km/h
                'max_speed': 1000,  # km/h
                'dive_angle': (0, 60),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.2},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.25}
                },
                "Armored": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.08},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.12},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.17}
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.9, "destroy_capacity": 0.12},
                    "med": {"accuracy": 0.85, "destroy_capacity": 0.15},
                    "small": {"accuracy": 0.75, "destroy_capacity": 0.2}
                },
                "Hard": {
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.05},
                },
                "Structure": {
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.08},
                },
                "Airbase": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1e-8},
                },
            },
        },
        "RBK-250AO": {
            "type": "Cluster bombs",
            "model": "RBK-250AO",
            "users": ["USSR", "Russia", "India", "Syria", "Iraq", "Libya", "Algeria"],
            "task": ["Strike"],
            "start_service": 1970,
            "end_service": None,
            "cost": 16,  # k$
            "weight": 250,  # kg
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza M/B: dato [F21] della RBK-250 PTAB-2,5M; max_alt ridotto a 5000 m (efficacia rosa), drag low stimato
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 250,  # m AGL
                'max_altitude': 5000,  # m
                'min_speed': 500,  # km/h
                'max_speed': 1400,  # km/h
                'dive_angle': (0, 30),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Air_Defense": {
                    "big": {"accuracy": 0.75, "destroy_capacity": 2},
                    "med": {"accuracy": 0.7, "destroy_capacity": 3},
                    "small": {"accuracy": 0.65, "destroy_capacity": 4}
                },
                "Soft": {
                    "big": {"accuracy": 0.75, "destroy_capacity": 3.2},
                    "med": {"accuracy": 0.7, "destroy_capacity": 4.3},
                    "small": {"accuracy": 0.65, "destroy_capacity": 7.5}
                },
                # RBK-250 AO-1SCh: 150 submunizioni AO-1SCh a frammentazione/scoppio con corpo
                # in ghisa e spoletta a impatto, anti-personale/anti-materiale, senza carica cava
                # (METIS/Fenix Insight RBK-250-275 AO-1SCh; Brown Moses, cluster munitions of
                # the Syrian civil war). I valori precedenti (1/3/6) erano un profilo anticarro
                # da RBK-250 PTAB-2,5M (anomalia A3).
                # STIMA: valori ridotti sotto la CBU-52B (1/1.5/2, bomblet BLU-61 piu' pesanti):
                # effetto su corazzati limitato a danni a ottiche, cingoli e mezzi leggeri.
                # La riga resta perche' get_bombs_score legge Armored/med per le cluster.
                "Armored": {  # mobile target armor
                    "big": {
                        "accuracy": 0.75,
                        "destroy_capacity": 0.3,
                    },
                    "med": {
                        "accuracy": 0.7,
                        "destroy_capacity": 0.6,
                    },
                    "small": {
                        "accuracy": 0.65,
                        "destroy_capacity": 1.0,
                    }
                },
            },
        },
        "RBK-500AO": {
            "type": "Cluster bombs",
            "model": "RBK-500AO",
            "users": ["USSR", "Russia", "India", "Syria", "Iraq", "Libya"],
            "task": ["Strike"],
            "start_service": 1970,
            "end_service": None,
            "cost": 17,  # k$
            "weight": 500,  # kg
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza A/M: [F4][F22]; max_speed = limite dell'arma, da intersecare con l'inviluppo del loadout
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 300,  # m AGL
                'max_altitude': 5000,  # m
                'min_speed': 500,  # km/h
                'max_speed': 2300,  # km/h
                'dive_angle': (0, 30),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Air_Defense": {
                    "big": {"accuracy": 0.75, "destroy_capacity": 3},
                    "med": {"accuracy": 0.7, "destroy_capacity": 4},
                    "small": {"accuracy": 0.65, "destroy_capacity": 5}
                },
                "Soft": {
                    "big": {"accuracy": 0.75, "destroy_capacity": 4},
                    "med": {"accuracy": 0.7, "destroy_capacity": 6},
                    "small": {"accuracy": 0.65, "destroy_capacity": 8}
                },
                "Armored": {  # mobile target armor
                    "big": {
                        "accuracy": 0.75,
                        "destroy_capacity": 2,
                    },
                    "med": {
                        "accuracy": 0.7,
                        "destroy_capacity": 4,
                    },
                    "small": {
                        "accuracy": 0.65,
                        "destroy_capacity": 7,
                    }
                },
            },
        },
        "RBK-500PTAB": {
            "type": "Cluster bombs",
            "model": "RBK-500PTAB",
            "users": ["USSR", "Russia", "India", "Syria", "Iraq"],
            "task": ["Strike"],
            "start_service": 1970,
            "end_service": None,
            "cost": 20,  # k$
            "weight": 500,  # kg
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza A/M: [F23]; max_alt 5000 m per analogia con RBK-500AO (B)
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 300,  # m AGL
                'max_altitude': 5000,  # m
                'min_speed': 500,  # km/h
                'max_speed': 2300,  # km/h
                'dive_angle': (0, 30),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Air_Defense": {
                    "big": {"accuracy": 0.75, "destroy_capacity": 3},
                    "med": {"accuracy": 0.7, "destroy_capacity": 4},
                    "small": {"accuracy": 0.65, "destroy_capacity": 5}
                },
                "Soft": {
                    "big": {"accuracy": 0.75, "destroy_capacity": 4},
                    "med": {"accuracy": 0.7, "destroy_capacity": 6},
                    "small": {"accuracy": 0.65, "destroy_capacity": 8}
                },
                "Armored": {
                    "big": {"accuracy": 0.75, "destroy_capacity": 3.2},
                    "med": {"accuracy": 0.8, "destroy_capacity": 4.3},
                    "small": {"accuracy": 0.7, "destroy_capacity": 6}
                },
            },
        },
        "BetAB-500": {
            "type": "Bombs",
            "model": "BetAB-500",
            "users": ["USSR", "Russia", "India", "Syria"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1962,
            "end_service": None,
            # STIMA per analogia (nessun prezzo in fonti aperte): tra FAB-500M62 (3.3) e
            # Mk-84 (4.4), piu' cara della FAB-500 per il corpo in acciaio spesso da penetratore
            "cost": 4.0,  # k$
            # bomba 477 kg, carica 76 kg (GlobalSecurity BETAB-500, en.wikipedia "Soviet and
            # Russian aerial bombs"; 98 kg e' il TNT-equivalente). I valori precedenti
            # (92 kg / 2.7 k$) erano copiati da Mk-82/SAMP-250HD (anomalia A2).
            "warhead": 76,  # kg
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza B: max_alt e velocita [F16]; min_alt stima §0.2 (30 m della fonte non credibile), dive_angle stimato
            "release": {
                'modes': ['level', 'dive'],
                'min_altitude': 400,  # m AGL
                'max_altitude': 5000,  # m
                'min_speed': 600,  # km/h
                'max_speed': 1000,  # km/h
                'dive_angle': (0, 60),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Structure": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.15},
                    "med": {"accuracy": 0.9, "destroy_capacity": 0.22},
                    "small": {"accuracy": 0.8, "destroy_capacity": 0.53}
                },
                "Bridge": {
                    "med": {"accuracy": 0.9, "destroy_capacity": 0.22},
                    "small": {"accuracy": 0.8, "destroy_capacity": 0.33}
                },
                "ship": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.22},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.27},
                    "small": {"accuracy": 0.3, "destroy_capacity": 0.35}
                },
                "Soft": {
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.85},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.95}
                },
                "Armored": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.65},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.7},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.75}
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.9, "destroy_capacity": 0.7},
                    "med": {"accuracy": 0.85, "destroy_capacity": 0.75},
                    "small": {"accuracy": 0.75, "destroy_capacity": 0.8}
                },
                "Hard": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.45},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.55},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.65},
                },
                "Airbase": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-8},
                },
            },
        },
        "KAB-500L": {  # laser bomb (FAB-500 with laser guide)
            "type": "Guided bombs",
            "model": "KAB-500L",
            "users": ["USSR", "Russia", "India"],
            "task": ["Strike"],
            "start_service": 1975,
            "end_service": None,
            "cost": 25,  # k$
            "warhead": 201,  # kg
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza M/A: quote e velocita [F14]; dive_angle stimato (B); non plana (§0.5)
            "release": {
                'modes': ['level', 'dive'],
                'min_altitude': 500,  # m AGL
                'max_altitude': 5000,  # m
                'min_speed': 500,  # km/h
                'max_speed': 1150,  # km/h
                'dive_angle': (0, 50),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.05,  # percentage of efficiecy variability 0-1 (100%)
            "efficiency": {
                "Structure": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "big": {
                        "accuracy": 1,  # 1 max, 0.1 min ( hit success percentage )
                        "destroy_capacity": 0.4,  # 1 max: element destroyed (single hit), 0.1 min ( element destroy capacity )
                    },
                    "med": {
                        "accuracy": 1,
                        "destroy_capacity": 0.45,
                    },
                    "small": {
                        "accuracy": 0.9,
                        "destroy_capacity": 0.5,
                    }
                },
                "Bridge": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "big": {
                        "accuracy": 1,
                        "destroy_capacity": 0.35,
                    },
                    "med": {
                        "accuracy": 1,
                        "destroy_capacity": 0.4,
                    },
                    "small": {
                        "accuracy": 0.9,
                        "destroy_capacity": 0.45,
                    }
                },
                "Soft": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "big": {
                        "accuracy": 0.85,
                        "destroy_capacity": 1,
                    },
                    "med": {
                        "accuracy": 0.75,
                        "destroy_capacity": 1,
                    },
                    "small": {
                        "accuracy": 0.65,
                        "destroy_capacity": 1,
                    }
                },
                "Armored": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "big": {
                        "accuracy": 0.85,
                        "destroy_capacity": 0.8,
                    },
                    "med": {
                        "accuracy": 0.75,
                        "destroy_capacity": 0.9,
                    },
                    "small": {
                        "accuracy": 0.7,
                        "destroy_capacity": 1,
                    }
                },
                "Air_Defense": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "big": {
                        "accuracy": 0.85,
                        "destroy_capacity": 0.95,
                    },
                    "med": {
                        "accuracy": 0.75,
                        "destroy_capacity": 1,
                    },
                    "small": {
                        "accuracy": 0.7,
                        "destroy_capacity": 1,
                    }
                },
                "Hard": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.35},
                    "med": {"accuracy": 1, "destroy_capacity": 0.45},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.55},
                },
                "ship": {
                    "big": {"accuracy": 0.5, "destroy_capacity": 0.42},
                    "med": {"accuracy": 0.4, "destroy_capacity": 0.5},
                    "small": {"accuracy": 0.2, "destroy_capacity": 0.5},
                },
                "Airbase": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
            },
        },            
        "KAB-500Kr": {  # tv-guided bomb fire&forget (FAB-500)
            "type": "Guided bombs",
            "model": "KAB-500Kr",
            "users": ["USSR", "Russia", "India"],
            "task": ["Strike"],
            "start_service": 1980,
            "end_service": None,
            "cost": 23,  # k$
            "warhead": 201,  # kg
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md §6). Confidenza M: per analogia con KAB-500L (stessa famiglia) [F10]; dive_angle stimato (B)
            "release": {
                'modes': ['level', 'dive'],
                'min_altitude': 500,  # m AGL
                'max_altitude': 5000,  # m
                'min_speed': 500,  # km/h
                'max_speed': 1150,  # km/h
                'dive_angle': (0, 50),  # gradi (min, max), None se 'dive' non ammesso
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.05,  # percentage of efficiecy variability 0-1 (100%)
            "efficiency": {
                "Structure": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "big": {
                        "accuracy": 1,  # 1 max, 0.1 min ( hit success percentage )
                        "destroy_capacity": 0.4,  # 1 max: element destroyed (single hit), 0.1 min ( element destroy capacity )
                    },
                    "med": {
                        "accuracy": 1,
                        "destroy_capacity": 0.45,
                    },
                    "small": {
                        "accuracy": 0.9,
                        "destroy_capacity": 0.5,
                    }
                },
                "Bridge": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "big": {
                        "accuracy": 1,
                        "destroy_capacity": 0.35,
                    },
                    "med": {
                        "accuracy": 1,
                        "destroy_capacity": 0.4,
                    },
                    "small": {
                        "accuracy": 0.9,
                        "destroy_capacity": 0.45,
                    }
                },
                "Soft": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "big": {
                        "accuracy": 0.85,
                        "destroy_capacity": 1,
                    },
                    "med": {
                        "accuracy": 0.75,
                        "destroy_capacity": 1,
                    },
                    "small": {
                        "accuracy": 0.65,
                        "destroy_capacity": 1,
                    }
                },
                "Armored": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "big": {
                        "accuracy": 0.85,
                        "destroy_capacity": 0.8,
                    },
                    "med": {
                        "accuracy": 0.75,
                        "destroy_capacity": 0.9,
                    },
                    "small": {
                        "accuracy": 0.7,
                        "destroy_capacity": 1,
                    }
                },
                "Air_Defense": {  # fixed target (guided bombs and agm missile are more efficiency)
                    "big": {
                        "accuracy": 0.85,
                        "destroy_capacity": 0.95,
                    },
                    "med": {
                        "accuracy": 0.75,
                        "destroy_capacity": 1,
                    },
                    "small": {
                        "accuracy": 0.7,
                        "destroy_capacity": 1,
                    }
                },
                "Hard": {
                    "big": {"accuracy": 1, "destroy_capacity": 0.35},
                    "med": {"accuracy": 1, "destroy_capacity": 0.45},
                    "small": {"accuracy": 0.9, "destroy_capacity": 0.55},
                },
                "ship": {
                    "big": {"accuracy": 0.5, "destroy_capacity": 0.42},
                    "med": {"accuracy": 0.4, "destroy_capacity": 0.5},
                    "small": {"accuracy": 0.2, "destroy_capacity": 0.5},
                },
                "Airbase": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.9, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.9, "destroy_capacity": 1e-8},
                },
            },
        },            
        "KMGU-2AO": {  # KMGU-2 - 96 x AO-2.5RT, submunizioni HE-frag (soft target)
            "type": "Cluster bombs",
            "model": "KMGU-2AO",
            "users": ["USSR", "Russia"],
            "task": ["Strike"],
            "start_service": 1970,
            "end_service": None,
            "cost": 12,  # k$
            "weight": 525,  # kg, carico completo [F5]
            "dispenser": True,  # D4 (2026-09-28): il KMGU-2 resta sul pilone ed espelle i blocchi BKF
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md, D4). Confidenza A sui numeri [F5],
            # M sull'identificazione del nome DCS (KMG-2F/2B, verificata dall'utente il 2026-09-28)
            "release": {
                'modes': ['level'],
                'min_altitude': 30,  # m AGL
                'max_altitude': 1000,  # m
                'min_speed': 500,  # km/h
                'max_speed': 1100,  # km/h
                'dive_angle': None,  # 'dive' non ammesso
                'drag': 'high',  # cadono i blocchi di submunizioni, non il contenitore
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,  # percentage of efficiecy variability 0-1 (100%)
            "efficiency": {
                "Air_Defense": {  # non Anti-tank but antenna, launcher gear and PSU system are like soft units
                    "big": {
                        "accuracy": 0.75,  # 1 max, 0.1 min ( hit success percentage )
                        "destroy_capacity": 2,  # element destroyed (single hit), 0.1 min ( element destroy capacity )
                    },
                    "med": {
                        "accuracy": 0.7,
                        "destroy_capacity": 3,
                    },
                    "small": {
                        "accuracy": 0.65,
                        "destroy_capacity": 4,
                    }
                },
                "Soft": {  # mobile target(artillery group)
                    "big": {
                        "accuracy": 0.75,
                        "destroy_capacity": 3.2,
                    },
                    "med": {
                        "accuracy": 0.7,
                        "destroy_capacity": 4.3,
                    },
                    "small": {
                        "accuracy": 0.65,
                        "destroy_capacity": 7.5,
                    }
                },
                 "Armored": {  # mobile target armor
                    "big": {
                        "accuracy": 0.75,
                        "destroy_capacity": 1.3,
                    },
                    "med": {
                        "accuracy": 0.7,
                        "destroy_capacity": 2.4,
                    },
                    "small": {
                        "accuracy": 0.65,
                        "destroy_capacity": 3.5,
                    }
                },
            },
        },            
        "KMGU-2PTAB": {  # KMGU-2 - 96 x PTAB-2.5KO, submunizioni a carica cava (armor)
            "type": "Cluster bombs",
            "model": "KMGU-2PTAB",
            "users": ["USSR", "Russia"],
            "task": ["Strike"],
            "start_service": 1970,
            "end_service": None,
            "cost": 16,  # k$
            "weight": 525,  # kg, carico completo [F5]
            "dispenser": True,  # D4 (2026-09-28): il KMGU-2 resta sul pilone ed espelle i blocchi BKF
            # release: finestra di rilascio (Proposta_Dati_Rilascio_Bombe.md, D4). Confidenza A sui numeri [F5],
            # M sull'identificazione del nome DCS (KMG-2F/2B, verificata dall'utente il 2026-09-28)
            "release": {
                'modes': ['level'],
                'min_altitude': 30,  # m AGL
                'max_altitude': 1000,  # m
                'min_speed': 500,  # km/h
                'max_speed': 1100,  # km/h
                'dive_angle': None,  # 'dive' non ammesso
                'drag': 'high',  # cadono i blocchi di submunizioni, non il contenitore
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,  # percentage of efficiecy variability 0-1 (100%)
            "efficiency": {
                "Air_Defense": {  # non Anti-tank but antenna, launcher gear and PSU system are like soft units
                    "big": {
                        "accuracy": 0.75,  # 1 max, 0.1 min ( hit success percentage )
                        "destroy_capacity": 2,  # element destroyed (single hit), 0.1 min ( element destroy capacity )
                    },
                    "med": {
                        "accuracy": 0.7,
                        "destroy_capacity": 3,
                    },
                    "small": {
                        "accuracy": 0.65,
                        "destroy_capacity": 4,
                    }
                },
                "Soft": {  # mobile target(artillery group)
                    "big": {
                        "accuracy": 0.75,
                        "destroy_capacity": 3.2,
                    },
                    "med": {
                        "accuracy": 0.7,
                        "destroy_capacity": 4.3,
                    },
                    "small": {
                        "accuracy": 0.65,
                        "destroy_capacity": 7.5,
                    }
                },
                "Armored": {
                    "big": {
                        "accuracy": 0.75,
                        "destroy_capacity": 3.2,
                    },
                    "med": {
                        "accuracy": 0.8,
                        "destroy_capacity": 4.3,
                    },
                    "small": {
                        "accuracy": 0.7,
                        "destroy_capacity": 7,
                    }
                },
            },
        },            
        
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        # efficiency Hard, ship, Airbase, Port, Shipyard, Farp, Stronghold: copiate da KAB-500L (stima B, revisione)
        "KAB-500Kr-OD": {
            "type": 'Guided bombs',
            "model": 'KAB-500Kr-OD',
            "users": ['Russia'],
            "task": ['Strike'],
            "start_service": 1995,
            "end_service": None,
            "cost": 24,
            "warhead": 201,
            "release": {
                'modes': ['level', 'dive'],
                'min_altitude': 500,
                'max_altitude': 5000,
                'min_speed': 500,
                'max_speed': 1150,
                'dive_angle': (0, 50),
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                'Structure': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.4,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.45,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.5,
                    },
                },
                'Bridge': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.35,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.4,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.45,
                    },
                },
                'Soft': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 1,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 1,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 0.8,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.9,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 1,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 0.8,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.9,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 1,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.35,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.45,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.55,
                    },
                },
                'ship': {
                    'big': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.42,
                    },
                    'med': {
                        'accuracy': 0.4,
                        'destroy_capacity': 0.5,
                    },
                    'small': {
                        'accuracy': 0.2,
                        'destroy_capacity': 0.5,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        # efficiency Hard, ship, Airbase, Port, Shipyard, Farp, Stronghold: copiate da KAB-500L (stima B, revisione)
        "KAB-500S": {
            "type": 'Guided bombs',
            "model": 'KAB-500S',
            "users": ['Russia'],
            "task": ['Strike'],
            "start_service": 1992,
            "end_service": None,
            "cost": 25,
            "warhead": 201,
            "release": {
                'modes': ['level', 'dive'],
                'min_altitude': 500,
                'max_altitude': 5000,
                'min_speed': 500,
                'max_speed': 1150,
                'dive_angle': (0, 50),
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                'Structure': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.4,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.45,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.5,
                    },
                },
                'Bridge': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.35,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.4,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.45,
                    },
                },
                'Soft': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 1,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 1,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 0.8,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.9,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 1,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 0.8,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.9,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 1,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.35,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.45,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.55,
                    },
                },
                'ship': {
                    'big': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.42,
                    },
                    'med': {
                        'accuracy': 0.4,
                        'destroy_capacity': 0.5,
                    },
                    'small': {
                        'accuracy': 0.2,
                        'destroy_capacity': 0.5,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        # efficiency Hard, ship, Airbase, Port, Shipyard, Farp, Stronghold: copiate da KAB-500L (stima B, revisione)
        "KAB-1500Kr": {
            "type": 'Guided bombs',
            "model": 'KAB-1500Kr',
            "users": ['Russia'],
            "task": ['Strike'],
            "start_service": 1988,
            "end_service": None,
            "cost": 40,
            "warhead": 667,
            "release": {
                'modes': ['level', 'dive'],
                'min_altitude': 600,
                'max_altitude': 10000,
                'min_speed': 500,
                'max_speed': 1150,
                'dive_angle': (0, 50),
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                'Structure': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.6,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.65,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.7,
                    },
                },
                'Bridge': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.55,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.6,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.65,
                    },
                },
                'Soft': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 1.2,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1.2,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 1.1,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 1,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1.1,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 1.2,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 1,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1.1,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 1.2,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.35,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.45,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.55,
                    },
                },
                'ship': {
                    'big': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.42,
                    },
                    'med': {
                        'accuracy': 0.4,
                        'destroy_capacity': 0.5,
                    },
                    'small': {
                        'accuracy': 0.2,
                        'destroy_capacity': 0.5,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        # efficiency Hard, ship, Airbase, Port, Shipyard, Farp, Stronghold: copiate da KAB-500L (stima B, revisione)
        "KAB-1500LG-Pr": {
            "type": 'Guided bombs',
            "model": 'KAB-1500LG-Pr',
            "users": ['Russia'],
            "task": ['Strike'],
            "start_service": 1995,
            "end_service": None,
            "cost": 42,
            "warhead": 667,
            "release": {
                'modes': ['level', 'dive'],
                'min_altitude': 600,
                'max_altitude': 10000,
                'min_speed': 500,
                'max_speed': 1150,
                'dive_angle': (0, 50),
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                'Structure': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.6,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.65,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.7,
                    },
                },
                'Bridge': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.55,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.6,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.65,
                    },
                },
                'Soft': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 1.2,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1.2,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 1.1,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 1,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1.1,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 1.2,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 1,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1.1,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 1.2,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.35,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.45,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.55,
                    },
                },
                'ship': {
                    'big': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.42,
                    },
                    'med': {
                        'accuracy': 0.4,
                        'destroy_capacity': 0.5,
                    },
                    'small': {
                        'accuracy': 0.2,
                        'destroy_capacity': 0.5,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        # efficiency Hard, ship, Airbase, Port, Shipyard, Farp, Stronghold: copiate da KAB-500L (stima B, revisione)
        "KAB-1500LG-Pr-E": {
            "type": 'Guided bombs',
            "model": 'KAB-1500LG-Pr-E',
            "users": ['Russia', 'Syria', 'Iran', 'North Korea'],
            "task": ['Strike'],
            "start_service": 1998,
            "end_service": None,
            "cost": 43,
            "warhead": 667,
            "release": {
                'modes': ['level', 'dive'],
                'min_altitude': 600,
                'max_altitude': 10000,
                'min_speed': 500,
                'max_speed': 1150,
                'dive_angle': (0, 50),
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.05,
            "efficiency": {
                'Structure': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.6,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.65,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.7,
                    },
                },
                'Bridge': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.55,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.6,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.65,
                    },
                },
                'Soft': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 1.2,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1.2,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 1.1,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 1,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1.1,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 1.2,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 1,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1.1,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 1.2,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.35,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.45,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.55,
                    },
                },
                'ship': {
                    'big': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.42,
                    },
                    'med': {
                        'accuracy': 0.4,
                        'destroy_capacity': 0.5,
                    },
                    'small': {
                        'accuracy': 0.2,
                        'destroy_capacity': 0.5,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        # efficiency Hard, ship, Airbase, Port, Shipyard, Farp, Stronghold: copiate da KAB-500L (stima B, revisione)
        "LS-6": {
            "type": 'Guided bombs',
            "model": 'LS-6',
            "users": ['China', 'Pakistan'],
            "task": ['Strike'],
            "start_service": 2008,
            "end_service": None,
            "cost": 18,
            "warhead": 250,
            "release": {
                'modes': ['level'],
                'min_altitude': 1000,
                'max_altitude': 12000,
                'min_speed': 400,
                'max_speed': 1100,
                'dive_angle': None,
                'drag': 'low',
                'glide_ratio': None,
                'standoff_range_km': (10, 60),
            },
            "perc_efficiency_variability": 0.08,
            "efficiency": {
                'Structure': {
                    'big': {
                        'accuracy': 0.95,
                        'destroy_capacity': 0.5,
                    },
                    'med': {
                        'accuracy': 0.95,
                        'destroy_capacity': 0.55,
                    },
                    'small': {
                        'accuracy': 0.85,
                        'destroy_capacity': 0.6,
                    },
                },
                'Bridge': {
                    'big': {
                        'accuracy': 0.95,
                        'destroy_capacity': 0.45,
                    },
                    'med': {
                        'accuracy': 0.95,
                        'destroy_capacity': 0.5,
                    },
                    'small': {
                        'accuracy': 0.85,
                        'destroy_capacity': 0.55,
                    },
                },
                'Soft': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 1,
                    },
                    'small': {
                        'accuracy': 0.6,
                        'destroy_capacity': 1,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.7,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.8,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.9,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.7,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.8,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.9,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.35,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.45,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.55,
                    },
                },
                'ship': {
                    'big': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.42,
                    },
                    'med': {
                        'accuracy': 0.4,
                        'destroy_capacity': 0.5,
                    },
                    'small': {
                        'accuracy': 0.2,
                        'destroy_capacity': 0.5,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        # efficiency Hard, ship, Airbase, Port, Shipyard, Farp, Stronghold: copiate da KAB-500L (stima B, revisione)
        "LS-6-100": {
            "type": 'Guided bombs',
            "model": 'LS-6-100',
            "users": ['China'],
            "task": ['Strike'],
            "start_service": 2010,
            "end_service": None,
            "cost": 10,
            "warhead": 50,
            "release": {
                'modes': ['level'],
                'min_altitude': 1000,
                'max_altitude': 12000,
                'min_speed': 350,
                'max_speed': 1100,
                'dive_angle': None,
                'drag': 'low',
                'glide_ratio': None,
                'standoff_range_km': (10, 60),
            },
            "perc_efficiency_variability": 0.08,
            "efficiency": {
                'Structure': {
                    'big': {
                        'accuracy': 0.95,
                        'destroy_capacity': 0.3,
                    },
                    'med': {
                        'accuracy': 0.95,
                        'destroy_capacity': 0.35,
                    },
                    'small': {
                        'accuracy': 0.85,
                        'destroy_capacity': 0.4,
                    },
                },
                'Bridge': {
                    'big': {
                        'accuracy': 0.95,
                        'destroy_capacity': 0.25,
                    },
                    'med': {
                        'accuracy': 0.95,
                        'destroy_capacity': 0.3,
                    },
                    'small': {
                        'accuracy': 0.85,
                        'destroy_capacity': 0.35,
                    },
                },
                'Soft': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.8,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.8,
                    },
                    'small': {
                        'accuracy': 0.6,
                        'destroy_capacity': 0.9,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.4,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.5,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.6,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.4,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.5,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.6,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.35,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.45,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.55,
                    },
                },
                'ship': {
                    'big': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.42,
                    },
                    'med': {
                        'accuracy': 0.4,
                        'destroy_capacity': 0.5,
                    },
                    'small': {
                        'accuracy': 0.2,
                        'destroy_capacity': 0.5,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        # efficiency Hard, ship, Airbase, Port, Shipyard, Farp, Stronghold: copiate da KAB-500L (stima B, revisione)
        "LS-6-250": {
            "type": 'Guided bombs',
            "model": 'LS-6-250',
            "users": ['China'],
            "task": ['Strike'],
            "start_service": 2009,
            "end_service": None,
            "cost": 14,
            "warhead": 125,
            "release": {
                'modes': ['level'],
                'min_altitude': 1000,
                'max_altitude': 12000,
                'min_speed': 375,
                'max_speed': 1100,
                'dive_angle': None,
                'drag': 'low',
                'glide_ratio': None,
                'standoff_range_km': (10, 60),
            },
            "perc_efficiency_variability": 0.08,
            "efficiency": {
                'Structure': {
                    'big': {
                        'accuracy': 0.95,
                        'destroy_capacity': 0.4,
                    },
                    'med': {
                        'accuracy': 0.95,
                        'destroy_capacity': 0.45,
                    },
                    'small': {
                        'accuracy': 0.85,
                        'destroy_capacity': 0.5,
                    },
                },
                'Bridge': {
                    'big': {
                        'accuracy': 0.95,
                        'destroy_capacity': 0.35,
                    },
                    'med': {
                        'accuracy': 0.95,
                        'destroy_capacity': 0.4,
                    },
                    'small': {
                        'accuracy': 0.85,
                        'destroy_capacity': 0.45,
                    },
                },
                'Soft': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.9,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.9,
                    },
                    'small': {
                        'accuracy': 0.6,
                        'destroy_capacity': 0.95,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.55,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.65,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.75,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.55,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.65,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.75,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.35,
                    },
                    'med': {
                        'accuracy': 1,
                        'destroy_capacity': 0.45,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.55,
                    },
                },
                'ship': {
                    'big': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.42,
                    },
                    'med': {
                        'accuracy': 0.4,
                        'destroy_capacity': 0.5,
                    },
                    'small': {
                        'accuracy': 0.2,
                        'destroy_capacity': 0.5,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1e-08,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        # efficiency Structure, ship, Bridge, Airbase, Port, Shipyard, Farp, Stronghold: copiate da FAB-100 (stima B, revisione)
        "OFAB-100-120": {
            "type": 'Bombs',
            "model": 'OFAB-100-120',
            "users": ['USSR', 'Russia', 'India', 'Syria', 'Iraq'],
            "task": ['Strike'],
            "start_service": 1960,
            "end_service": None,
            "cost": 1.2,
            "warhead": 60,
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 330,
                'max_altitude': 12000,
                'min_speed': 500,
                'max_speed': 1150,
                'dive_angle': (0, 60),
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                'Soft': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.6,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.7,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.8,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.2,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.25,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.3,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.15,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.18,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.2,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.25,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.3,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.35,
                    },
                },
                'Structure': {
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.1,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.2,
                    },
                },
                'ship': {
                    'med': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.1,
                    },
                    'small': {
                        'accuracy': 0.3,
                        'destroy_capacity': 0.2,
                    },
                },
                'Bridge': {
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.1,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1e-08,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        # efficiency Structure, ship, Bridge, Airbase, Port, Shipyard, Farp, Stronghold: copiate da FAB-100 (stima B, revisione)
        "OFAB-100-120 TU": {
            "type": 'Bombs',
            "model": 'OFAB-100-120 TU',
            "users": ['USSR', 'Russia', 'India', 'Syria'],
            "task": ['Strike'],
            "start_service": 1965,
            "end_service": None,
            "cost": 1.5,
            "warhead": 60,
            "release": {
                'modes': ['level', 'dive'],
                'min_altitude': 50,
                'max_altitude': 1500,
                'min_speed': 450,
                'max_speed': 1000,
                'dive_angle': (0, 30),
                'drag': 'high',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                'Soft': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.6,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.7,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.8,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.2,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.25,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.3,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.15,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.18,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.2,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.25,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.3,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.35,
                    },
                },
                'Structure': {
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.1,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.2,
                    },
                },
                'ship': {
                    'med': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.1,
                    },
                    'small': {
                        'accuracy': 0.3,
                        'destroy_capacity': 0.2,
                    },
                },
                'Bridge': {
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.1,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1e-08,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        # efficiency Structure, ship, Bridge, Airbase, Port, Shipyard, Farp, Stronghold: copiate da FAB-100 (stima B, revisione)
        "OFAB-100-110TU": {
            "type": 'Bombs',
            "model": 'OFAB-100-110TU',
            "users": ['USSR', 'Russia', 'Syria'],
            "task": ['Strike'],
            "start_service": 1975,
            "end_service": None,
            "cost": 1.8,
            "warhead": 55,
            "release": {
                'modes': ['level', 'dive'],
                'min_altitude': 50,
                'max_altitude': 1500,
                'min_speed': 450,
                'max_speed': 1000,
                'dive_angle': (0, 30),
                'drag': 'high',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                'Soft': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.58,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.68,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.78,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.19,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.24,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.29,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.14,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.17,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.19,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.24,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.29,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 0.34,
                    },
                },
                'Structure': {
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.1,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.2,
                    },
                },
                'ship': {
                    'med': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.1,
                    },
                    'small': {
                        'accuracy': 0.3,
                        'destroy_capacity': 0.2,
                    },
                },
                'Bridge': {
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.1,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1e-08,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        # efficiency Structure, Bridge, ship, Airbase, Port, Shipyard, Farp, Stronghold: copiate da FAB-250M54 (stima B, revisione)
        "OFAB-250-270": {
            "type": 'Bombs',
            "model": 'OFAB-250-270',
            "users": ['USSR', 'Russia', 'India', 'Syria', 'Iraq'],
            "task": ['Strike'],
            "start_service": 1965,
            "end_service": None,
            "cost": 2.5,
            "warhead": 135,
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 480,
                'max_altitude': 12000,
                'min_speed': 500,
                'max_speed': 1180,
                'dive_angle': (0, 60),
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                'Soft': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.7,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.8,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.9,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.3,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.4,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.5,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.2,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.25,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.3,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.35,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.45,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.55,
                    },
                },
                'Structure': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.15,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.22,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.53,
                    },
                },
                'Bridge': {
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.22,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.33,
                    },
                },
                'ship': {
                    'big': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.22,
                    },
                    'med': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.27,
                    },
                    'small': {
                        'accuracy': 0.3,
                        'destroy_capacity': 0.35,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1e-08,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        # efficiency Bridge, ship, Air_Defense, Airbase, Port, Shipyard, Farp, Stronghold: copiate da FAB-500M62 (stima B, revisione)
        "ODAB-500PM": {
            "type": 'Bombs',
            "model": 'ODAB-500PM',
            "users": ['USSR', 'Russia', 'Syria', 'Iraq'],
            "task": ['Strike'],
            "start_service": 1985,
            "end_service": None,
            "cost": 8,
            "warhead": 300,
            "release": {
                'modes': ['level'],
                'min_altitude': 200,
                'max_altitude': 2000,
                'min_speed': 400,
                'max_speed': 900,
                'dive_angle': None,
                'drag': 'high',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.15,
            "efficiency": {
                'Soft': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': 1.5,
                    },
                    'med': {
                        'accuracy': 0.85,
                        'destroy_capacity': 2,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 2.5,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.6,
                        'destroy_capacity': 0.3,
                    },
                    'med': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.4,
                    },
                    'small': {
                        'accuracy': 0.4,
                        'destroy_capacity': 0.5,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.1,
                    },
                    'med': {
                        'accuracy': 0.4,
                        'destroy_capacity': 0.15,
                    },
                    'small': {
                        'accuracy': 0.3,
                        'destroy_capacity': 0.2,
                    },
                },
                'Structure': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.3,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.4,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.5,
                    },
                },
                'Bridge': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.35,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.4,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.45,
                    },
                },
                'ship': {
                    'big': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.42,
                    },
                    'med': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.5,
                    },
                    'small': {
                        'accuracy': 0.3,
                        'destroy_capacity': 0.5,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 0.95,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 1,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1e-08,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        # efficiency Airbase, Port, Shipyard, Farp, Stronghold, ship: copiate da Mk-84 (stima B, revisione)
        "Mk-84 AIR GP HD": {
            "type": 'Bombs',
            "model": 'Mk-84 AIR GP HD',
            "users": ['USA', 'UK', 'Italy'],
            "task": ['Strike', 'Anti_Ship'],
            "start_service": 1965,
            "end_service": None,
            "cost": 5.5,
            "warhead": 429,
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'drag': 'selectable',
                'glide_ratio': None,
                'low_drag': {
                    'modes': ['level', 'dive', 'loft'],
                    'min_altitude': 750,
                    'max_altitude': 12000,
                    'min_speed': 370,
                    'max_speed': 1110,
                    'dive_angle': (0, 60),
                },
                'high_drag': {
                    'modes': ['level', 'dive'],
                    'min_altitude': 90,
                    'max_altitude': 2000,
                    'min_speed': 520,
                    'max_speed': 1300,
                    'dive_angle': (0, 30),
                },
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                'Soft': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 0.8,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.85,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.95,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 0.95,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 1,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 0.65,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.7,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.8,
                    },
                },
                'Structure': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.8,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.9,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 0.95,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 1,
                    },
                },
                'Bridge': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.7,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.8,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.9,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1e-08,
                    },
                },
                'ship': {
                    'big': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.85,
                    },
                    'med': {
                        'accuracy': 0.4,
                        'destroy_capacity': 1,
                    },
                    'small': {
                        'accuracy': 0.2,
                        'destroy_capacity': 1,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        # efficiency Airbase, Port, Shipyard, Farp, Stronghold, ship: copiate da Mk-84 (stima B, revisione)
        "Mk-84 AIR TP HD": {
            "type": 'Bombs',
            "model": 'Mk-84 AIR TP HD',
            "users": ['USA', 'UK'],
            "task": ['Strike', 'Anti_Ship'],
            "start_service": 1975,
            "end_service": None,
            "cost": 6.5,
            "warhead": 429,
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'drag': 'selectable',
                'glide_ratio': None,
                'low_drag': {
                    'modes': ['level', 'dive', 'loft'],
                    'min_altitude': 750,
                    'max_altitude': 12000,
                    'min_speed': 370,
                    'max_speed': 1110,
                    'dive_angle': (0, 60),
                },
                'high_drag': {
                    'modes': ['level', 'dive'],
                    'min_altitude': 90,
                    'max_altitude': 2000,
                    'min_speed': 520,
                    'max_speed': 1300,
                    'dive_angle': (0, 30),
                },
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                'Soft': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 0.8,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.85,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.95,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 0.95,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 1,
                    },
                },
                'Hard': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 0.65,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.7,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.8,
                    },
                },
                'Structure': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.8,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.9,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 0.95,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 1,
                    },
                },
                'Bridge': {
                    'big': {
                        'accuracy': 1,
                        'destroy_capacity': 0.7,
                    },
                    'med': {
                        'accuracy': 0.9,
                        'destroy_capacity': 0.8,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 0.9,
                    },
                },
                'Airbase': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Port': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Shipyard': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Farp': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1e-08,
                    },
                },
                'Stronghold': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': _INFRA_MIN,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1e-08,
                    },
                },
                'ship': {
                    'big': {
                        'accuracy': 0.5,
                        'destroy_capacity': 0.85,
                    },
                    'med': {
                        'accuracy': 0.4,
                        'destroy_capacity': 1,
                    },
                    'small': {
                        'accuracy': 0.2,
                        'destroy_capacity': 1,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        "RBK-250 PTAB-2.5M": {
            "type": 'Cluster bombs',
            "model": 'RBK-250 PTAB-2.5M',
            "users": ['USSR', 'Russia', 'India', 'Syria', 'Iraq'],
            "task": ['Strike'],
            "start_service": 1970,
            "end_service": None,
            "cost": 16,
            "weight": 250,
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 250,
                'max_altitude': 5000,
                'min_speed': 500,
                'max_speed': 1400,
                'dive_angle': (0, 30),
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 2.5,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 3.5,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 4.5,
                    },
                },
                'Soft': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1.5,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 2,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 2.5,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 4,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': 5.5,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 7,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        "RBK-250 ZAB-2.5": {
            "type": 'Cluster bombs',
            "model": 'RBK-250 ZAB-2.5',
            "users": ['USSR', 'Russia', 'Syria', 'Iraq'],
            "task": ['Strike'],
            "start_service": 1972,
            "end_service": None,
            "cost": 12,
            "weight": 250,
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 250,
                'max_altitude': 5000,
                'min_speed': 500,
                'max_speed': 1400,
                'dive_angle': (0, 30),
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.15,
            "efficiency": {
                'Soft': {
                    'big': {
                        'accuracy': 0.7,
                        'destroy_capacity': 5,
                    },
                    'med': {
                        'accuracy': 0.65,
                        'destroy_capacity': 7,
                    },
                    'small': {
                        'accuracy': 0.6,
                        'destroy_capacity': 9,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.4,
                        'destroy_capacity': 0.3,
                    },
                    'med': {
                        'accuracy': 0.35,
                        'destroy_capacity': 0.4,
                    },
                    'small': {
                        'accuracy': 0.3,
                        'destroy_capacity': 0.5,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.5,
                        'destroy_capacity': 1.5,
                    },
                    'med': {
                        'accuracy': 0.45,
                        'destroy_capacity': 2,
                    },
                    'small': {
                        'accuracy': 0.4,
                        'destroy_capacity': 2.5,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        "RBK-250-275 AO-1SCh": {
            "type": 'Cluster bombs',
            "model": 'RBK-250-275 AO-1SCh',
            "users": ['USSR', 'Russia', 'Syria', 'Iraq'],
            "task": ['Strike'],
            "start_service": 1980,
            "end_service": None,
            "cost": 15,
            "weight": 250,
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 250,
                'max_altitude': 5000,
                'min_speed': 500,
                'max_speed': 1400,
                'dive_angle': (0, 30),
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 2,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 3,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 4,
                    },
                },
                'Soft': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 3.2,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 4.3,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 7.5,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 0.3,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 0.6,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 1.0,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        "RBK-250 ShOAB-0.5": {
            "type": 'Cluster bombs',
            "model": 'RBK-250 ShOAB-0.5',
            "users": ['Russia'],
            "task": ['Strike'],
            "start_service": 1995,
            "end_service": None,
            "cost": 18,
            "weight": 250,
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 250,
                'max_altitude': 5000,
                'min_speed': 500,
                'max_speed': 1400,
                'dive_angle': (0, 30),
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.12,
            "efficiency": {
                'Soft': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 3.5,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 4.5,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 6,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1.5,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 2,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 3,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 2.3,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 3,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 4,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        "RBK-500 ShOAB-0.5": {
            "type": 'Cluster bombs',
            "model": 'RBK-500 ShOAB-0.5',
            "users": ['Russia'],
            "task": ['Strike'],
            "start_service": 1995,
            "end_service": None,
            "cost": 22,
            "weight": 500,
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 300,
                'max_altitude': 5000,
                'min_speed': 500,
                'max_speed': 2300,
                'dive_angle': (0, 30),
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.12,
            "efficiency": {
                'Soft': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 5,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 6.5,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 8,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 2,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 2.5,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 4,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 3,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 4,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 5,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        "RBK-500 SPBE-D": {
            "type": 'Cluster bombs',
            "model": 'RBK-500 SPBE-D',
            "users": ['Russia'],
            "task": ['Strike', 'Anti_Ship'],
            "start_service": 2000,
            "end_service": None,
            "cost": 35,
            "weight": 500,
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 300,
                'max_altitude': 5000,
                'min_speed': 500,
                'max_speed': 2300,
                'dive_angle': (0, 30),
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                'Soft': {
                    'big': {
                        'accuracy': 0.8,
                        'destroy_capacity': 1,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1.2,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 1.5,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.9,
                        'destroy_capacity': 6,
                    },
                    'med': {
                        'accuracy': 0.85,
                        'destroy_capacity': 8,
                    },
                    'small': {
                        'accuracy': 0.8,
                        'destroy_capacity': 10,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.85,
                        'destroy_capacity': 5,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': 6.5,
                    },
                    'small': {
                        'accuracy': 0.75,
                        'destroy_capacity': 8,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        "RBK-500-255 PTAB-10-5": {
            "type": 'Cluster bombs',
            "model": 'RBK-500-255 PTAB-10-5',
            "users": ['Russia', 'Syria'],
            "task": ['Strike'],
            "start_service": 1985,
            "end_service": None,
            "cost": 25,
            "weight": 500,
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 300,
                'max_altitude': 5000,
                'min_speed': 500,
                'max_speed': 2300,
                'dive_angle': (0, 30),
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                'Armored': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 4.5,
                    },
                    'med': {
                        'accuracy': 0.8,
                        'destroy_capacity': 6,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 8,
                    },
                },
                'Soft': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 1,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 1.5,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 2,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 3,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 4,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 5,
                    },
                },
            },
        },
        # Aggiunta 2026-09-28 (armi DCS mancanti): fonti e confidenza per campo in
        # Analysis/Document/Ricerca_Armi_DCS_2026_09_28/Ricerca_Bombe.md; cost/efficiency stime B.
        "RBK-500U": {
            "type": 'Cluster bombs',
            "model": 'RBK-500U',
            "users": ['Russia', 'Syria', 'Iran'],
            "task": ['Strike'],
            "start_service": 1992,
            "end_service": None,
            "cost": 20,
            "weight": 500,
            "release": {
                'modes': ['level', 'dive', 'loft'],
                'min_altitude': 300,
                'max_altitude': 5000,
                'min_speed': 500,
                'max_speed': 2300,
                'dive_angle': (0, 30),
                'drag': 'low',
                'glide_ratio': None,
            },
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                'Soft': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 3.5,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 4.5,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 6,
                    },
                },
                'Armored': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 2,
                    },
                    'med': {
                        'accuracy': 0.75,
                        'destroy_capacity': 3,
                    },
                    'small': {
                        'accuracy': 0.7,
                        'destroy_capacity': 4,
                    },
                },
                'Air_Defense': {
                    'big': {
                        'accuracy': 0.75,
                        'destroy_capacity': 2.5,
                    },
                    'med': {
                        'accuracy': 0.7,
                        'destroy_capacity': 3.2,
                    },
                    'small': {
                        'accuracy': 0.65,
                        'destroy_capacity': 4,
                    },
                },
            },
        },
    },
    'ROCKETS': {   
        "Zuni-Mk71": {  # Rockets 127 mm HE
            "type": "Rockets",
            "model": "Zuni-Mk71",
            "users": ["USA"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1956,
            "end_service": None,
            "cost": 0.4,  # k$
            "caliber": 127,  # mm
            "warhead": 6.8,  # kg
            "warhead_type": "HE",
            "range": 8,  # Km
            "speed": 722, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.4},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.5},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.6},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.3},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.6},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.08},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.1},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.12},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.003},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.01},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.15},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.4},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.5},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.6},
                },
                "Airbase": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "ship": {
                    "big": {"accuracy": 0.5, "destroy_capacity": 0.1},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.12},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.12},
                },
            },
        },
        "Hydra-70MK5": {  # Rockets 70 mm Mk-5 HEAT hard target
            "type": "Rockets",
            "model": "Hydra-70MK5",
            "users": ["USA", "Israel", "Turkey", "South Korea"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1956,
            "end_service": None,
            "cost": 2.8,  # k$
            "caliber": 70,  # mm
            "warhead": 4.0,  # kg (M247 HEDP warhead = 8.8 lb)
            "warhead_type": "HEAT",
            "range": 8,  # Km
            "speed": 739, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.3},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.6},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.2},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.3},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.4},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.1},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.12},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.15},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.003},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.01},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.15},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.3},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.5},
                },
                "Airbase": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "ship": {
                    "big": {"accuracy": 0.5, "destroy_capacity": 0.08},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.1},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.15},
                },
            },
        },
        "Hydra-70MK1": {  # Rockets 70 mm Mk-1 HE soft target
            "type": "Rockets",
            "model": "Hydra-70MK1",
            "users": ["USA", "Israel", "Turkey", "South Korea"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1956,
            "end_service": None,
            "cost": 2.8,  # k$
            "caliber": 70,  # mm
            "warhead": 3.9,  # kg (M151 HE warhead = 8.7 lb)
            "warhead_type": "HE",
            "range": 8,  # Km
            "speed": 739, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.3},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.6},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.1},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.15},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.2},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.04},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.06},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.08},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.002},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.005},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.08},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.3},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.5},
                },
                "Airbase": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "ship": {
                    "big": {"accuracy": 0.5, "destroy_capacity": 0.06},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.08},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.1},
                },
            },
        },
        "SNEB-256": {  # Rockets 68 mm HE-FRAG
            "type": "Rockets",
            "model": "SNEB-256",
            "users": ["France"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1955,
            "end_service": None,
            "cost": 2.5,  # k$
            "caliber": 68,  # mm
            "warhead": 3.0,  # kg (Type 26P frag warhead)
            "warhead_type": "FRAG",
            "range": 8,  # Km
            "speed": 600, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.3},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.5},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.2},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.3},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.4},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.06},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.08},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.1},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.002},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.008},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.15},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.3},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.5},
                },
                "Airbase": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "ship": {
                    "big": {"accuracy": 0.5, "destroy_capacity": 0.08},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.12},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.2},
                },
            },
        },
        "SNEB-253": {  # Rockets 68 mm HE, aka Matra F1
            "type": "Rockets",
            "model": "SNEB-253",
            "users": ["France"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1955,
            "end_service": None,
            "cost": 1.7,  # k$
            "caliber": 68,  # mm
            "warhead": 1.8,  # kg (Type 23 HEAT warhead)
            "warhead_type": "HE",
            "range": 8,  # Km
            "speed": 600, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.3},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.5},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.1},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.2},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.3},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.03},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.05},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.07},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.001},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.004},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.07},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.25},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.35},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.45},
                },
                "Airbase": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "ship": {
                    "big": {"accuracy": 0.4, "destroy_capacity": 0.05},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.06},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.08},
                },
            },
        },           
        "S-5 M": {  # Rockets 57 mm HE-FRAG
            "type": "Rockets",
            "model": "S-5 M",
            "users": ["USSR", "Russia", "India", "Syria", "Iraq", "Libya", "Algeria", "Egypt"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1960,
            "end_service": None,
            "cost": 0.4,
            "caliber": 57,  # mm
            "warhead": 0.8,  # kg (S-5M warhead = 815g)
            "warhead_type": "FRAG",
            "range": 4,
            "speed": 586, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.3},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.6},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.2},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.3},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.4},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.04},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.06},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.08},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.001},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.005},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.05},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.25},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.35},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.5},
                },
                "Airbase": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": 1e-8},
                },
                "ship": {
                    "big": {"accuracy": 0.4, "destroy_capacity": 0.06},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.1},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.15},
                },
            },
        },          
        "S-5 KO": {  # Rockets 57 mm HEAT
            "type": "Rockets",
            "model": "S-5 KO",
            "users": ["USSR", "Russia", "India", "Syria", "Iraq", "Libya", "Algeria"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1973,
            "end_service": None,
            "cost": 0.8,
            "caliber": 57,  # mm
            "warhead": 1.36,  # kg (S-5KO HEAT warhead)
            "warhead_type": "HEAT",
            "range": 4,
            "speed": 586, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.3},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.6},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.25},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.35},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.5},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.06},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.08},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.1},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.001},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.005},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.05},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.25},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.35},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.5},
                },
                "Airbase": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": 1e-8},
                },
                "ship": {
                    "big": {"accuracy": 0.4, "destroy_capacity": 0.06},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.1},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.15},
                },
            },
        },         
        "S-8 OFP2": {  # Rockets 80 mm HE-FRAG
            "type": "Rockets",
            "model": "S-8 OFP2",
            "users": ["USSR", "Russia", "India", "Syria"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1973,
            "end_service": None,
            "cost": 0.6,
            "caliber": 80,  # mm
            "warhead": 3.6,  # kg (S-8 HE-frag warhead)
            "warhead_type": "FRAG",
            "range": 4,
            "speed": 610, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.3},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.6},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.15},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.25},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.35},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.05},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.07},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.09},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.002},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.006},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.06},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.3},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.5},
                },
                "Airbase": {
                    "big": {"accuracy": 0.55, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.55, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.55, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.55, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.55, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.55, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.55, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.55, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.55, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.55, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.55, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.55, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.55, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.55, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.55, "destroy_capacity": 1e-8},
                },
                "ship": {
                    "big": {"accuracy": 0.45, "destroy_capacity": 0.06},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.08},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.1},
                },
            },
        },           
        "S-8 KOM": {  # Rockets 80 mm HEAT
            "type": "Rockets",
            "model": "S-8 KOM",
            "users": ["USSR", "Russia", "India", "Syria"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1973,
            "end_service": None,
            "cost": 1,
            "caliber": 80,  # mm
            "warhead": 3.6,  # kg (S-8KOM HEAT warhead)
            "warhead_type": "HEAT",
            "range": 4,
            "speed": 610, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.3},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.6},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.25},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.35},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.5},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.07},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.09},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.12},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.002},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.006},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.06},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.3},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.5},
                },
                "Airbase": {
                    "big": {"accuracy": 0.55, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.55, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.55, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.55, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.55, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.55, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.55, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.55, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.55, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.55, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.55, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.55, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.55, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.55, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.55, "destroy_capacity": 1e-8},
                },
                "ship": {
                    "big": {"accuracy": 0.45, "destroy_capacity": 0.07},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.1},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.15},
                },
            },
        },           
        "S-13": {  # Rockets 122 mm
            "type": "Rockets",
            "model": "S-13",
            "users": ["USSR", "Russia", "India"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1973,
            "end_service": None,
            "cost": 0.8,
            "caliber": 122,  # mm
            "warhead": 21,  # kg (penetrating warhead)
            "warhead_type": "AP",
            "range": 3,
            "speed": 650, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.1},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.13},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.15},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.08},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.1},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.12},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.06},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.08},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.1},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.002},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.008},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.08},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.1},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.13},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.15},
                },
                "Airbase": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Port": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Farp": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.6, "destroy_capacity": 1e-8},
                },
                "ship": {
                    "big": {"accuracy": 0.4, "destroy_capacity": 0.05},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.08},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.1},
                },
            },
        },
        "S-25L": {  # Rockets 340 mm laser-guided, hard target (antitank), 250OFM, Launcher O-25 (qty: 1)
            "type": "Rockets",
            "model": "S-25L",
            "users": ["USSR", "Russia"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1975,
            "end_service": None,
            "cost": 2.8,  # k$
            "caliber": 340,  # mm
            "warhead": 150,  # kg (S-25-OFM warhead)
            "warhead_type": "HE",
            "range": 7,  # Km
            "speed": 530, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.8},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1},
                },
                "Armored": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.4},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.6},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.8},
                },
                "Hard": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.25},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.3},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.35},
                },
                "Structure": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.004},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.015},
                    "small": {"accuracy": 0.7, "destroy_capacity": 0.08},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.85, "destroy_capacity": 0.8},
                    "med": {"accuracy": 0.8, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.7, "destroy_capacity": 1},
                },
                "Airbase": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-7},
                },
                "Port": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-7},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-7},
                },
                "Farp": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-7},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.8, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.8, "destroy_capacity": 1e-7},
                },
                "ship": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.3},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.4},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.5},
                },
            },
        },
        "S-24": {  # (Vers. A/B) Rockets 240 mm HE, launcher: PU-12-40U (qty: 1), APU-7D, APU-68U
            "type": "Rockets",
            "model": "S-24",
            "users": ["USSR", "Russia", "India", "Syria", "Iraq", "Libya"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1960,
            "end_service": None,
            "cost": 1.5,  # k$
            "caliber": 240,  # mm
            "warhead": 123,  # kg (blast-frag warhead; 25.5 kg explosive filler)
            "warhead_type": "HE",
            "range": 3,  # Km
            "speed": 420, # m/s
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.8},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.9},
                    "small": {"accuracy": 0.5, "destroy_capacity": 1},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.2},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.3},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.4},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.15},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.2},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.25},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.003},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.012},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.07},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.7},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.85},
                    "small": {"accuracy": 0.5, "destroy_capacity": 1},
                },
                "Airbase": {
                    "big": {"accuracy": 0.65, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.65, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.65, "destroy_capacity": 1e-7},
                },
                "Port": {
                    "big": {"accuracy": 0.65, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.65, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.65, "destroy_capacity": 1e-7},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.65, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.65, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.65, "destroy_capacity": 1e-7},
                },
                "Farp": {
                    "big": {"accuracy": 0.65, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.65, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.65, "destroy_capacity": 1e-7},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.65, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.65, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.65, "destroy_capacity": 1e-7},
                },
                "ship": {
                    "big": {"accuracy": 0.5, "destroy_capacity": 0.2},
                    "med": {"accuracy": 0.7, "destroy_capacity": 0.3},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.4},
                },
            },
        },        
    },
    'CANNONS': {
        "UPK-23": {  # 23 mm gun pod
            "type": "Rockets",
            "model": "UPK-23",
            "users": ["USSR", "Russia", "India", "Syria", "Iraq", "Libya", "Algeria"],
            "task": ["Strike", "Anti_Ship"],
            "start_service": 1972,
            "end_service": None,
            "cost": 30,  # k$
            "caliber": 23,  # mm
            "warhead": None,  # kg
            "warhead_type": "AP",
            "range": 2,  # Km
            "speed": 715, # m/s (muzzle velocity)
            "fire_rate": 3000,  # rpm
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.1},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.2},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.4},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.05},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.1},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.2},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.01},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.02},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.03},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.001},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.01},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.1},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.2},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.35},
                },
                "Airbase": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Port": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Farp": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "ship": {
                    "big": {"accuracy": 0.3, "destroy_capacity": 0.02},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.08},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.15},
                },
                "Aircraft": {
                    "big": {"accuracy": 0.35, "destroy_capacity": 0.20},
                    "med": {"accuracy": 0.25, "destroy_capacity": 0.45},
                    "small": {"accuracy": 0.30, "destroy_capacity": 0.85},
                },
            },
        },
        "Gsh-23L": {  # 23 mm twin-barrel autocannon
            "type": "Rockets",
            "model": "Gsh-23L",
            "users": ["USSR", "Russia", "India", "Syria", "Iraq"],
            "task": ["Strike"],
            "start_service": 1972,
            "end_service": None,
            "cost": 25,  # k$
            "caliber": 23,  # mm
            "warhead": None,
            "warhead_type": "AP",
            "range": 2,
            "speed": 715, # m/s (muzzle velocity)
            "fire_rate": 3000,  # rpm
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.1},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.2},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.4},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.05},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.1},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.2},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.01},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.02},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.03},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.001},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.01},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.1},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.2},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.35},
                },
                "Airbase": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Port": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Farp": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "ship": {
                    "big": {"accuracy": 0.3, "destroy_capacity": 0.02},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.08},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.15},
                },
                "Aircraft": {
                    "big": {"accuracy": 0.40, "destroy_capacity": 0.22},
                    "med": {"accuracy": 0.30, "destroy_capacity": 0.48},
                    "small": {"accuracy": 0.30, "destroy_capacity": 0.88},
                },
            },
        },
        "GAU-8/A": {  # 30mm 7-barrel rotary cannon - A-10A, A-10C, A-10C II
            "type": "Cannon",
            "model": "GAU-8/A",
            "users": ["USA"],
            "task": ["Strike", "CAS"],
            "start_service": 1977,
            "end_service": None,
            "cost": 500,  # k$
            "caliber": 30,  # mm
            "warhead": None,  # kg
            "warhead_type": "APFSDS",  # PGU-14/B API with Depleted Uranium core
            "range": 1.2,  # km (effective strafing range ~1219 m)
            "speed": 1013,  # m/s muzzle velocity
            "fire_rate": 4200,  # rpm
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.15},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.30},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.55},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.20},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.40},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.70},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.03},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.08},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.15},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.002},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.02},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.20},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.38},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.60},
                },
                "Airbase": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Port": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Farp": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "ship": {
                    "big": {"accuracy": 0.3, "destroy_capacity": 0.05},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.15},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.25},
                },
                "Aircraft": {
                    "big": {"accuracy": 0.25, "destroy_capacity": 0.45},
                    "med": {"accuracy": 0.18, "destroy_capacity": 0.75},
                    "small": {"accuracy": 0.22, "destroy_capacity": 0.95},
                },
            },
        },
        "M61A1": {  # 20mm 6-barrel rotary Vulcan - F/A-18A/C, F-14A/B, F-15C/E, F-16A/C variants, F-4E
            "type": "Cannon",
            "model": "M61A1",
            "users": ["USA", "Israel", "Netherlands", "Belgium", "Denmark", "Norway", "Greece", "Turkey", "Japan", "South Korea", "Taiwan", "Saudi Arabia", "Egypt"],
            "task": ["Strike"],
            "start_service": 1959,
            "end_service": None,
            "cost": 150,  # k$
            "caliber": 20,  # mm (20x102mm)
            "warhead": None,
            "warhead_type": "HE",  # M56A3 HEI primary round; SAPHEI (PGU-28/B) also available
            "range": 1.5,  # km
            "speed": 1030,  # m/s muzzle velocity
            "fire_rate": 6000,  # rpm
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.12},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.22},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.42},
                },
                "Armored": {
                    "big": {"accuracy": 0.6, "destroy_capacity": 0.02},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.05},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.10},
                },
                "Hard": {
                    "big": {"accuracy": 0.6, "destroy_capacity": 0.005},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.01},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.02},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.001},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.01},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.12},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.22},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.38},
                },
                "Airbase": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Port": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Farp": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "ship": {
                    "big": {"accuracy": 0.3, "destroy_capacity": 0.01},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.05},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.12},
                },
                "Aircraft": {
                    "big": {"accuracy": 0.55, "destroy_capacity": 0.20},
                    "med": {"accuracy": 0.50, "destroy_capacity": 0.50},
                    "small": {"accuracy": 0.40, "destroy_capacity": 0.85},
                },
            },
        },
        "M39A3": {  # 20mm 5-chamber revolver cannon - F-5E(3), 2 guns
            "type": "Cannon",
            "model": "M39A3",
            "users": ["USA", "Iran", "Switzerland", "Norway", "Brazil", "Chile", "South Korea", "Taiwan", "Saudi Arabia", "Morocco", "Ethiopia", "Kenya", "Thailand"],
            "task": ["Strike"],
            "start_service": 1955,
            "end_service": None,
            "cost": 50,  # k$
            "caliber": 20,  # mm (20x102mm)
            "warhead": None,
            "warhead_type": "HE",
            "range": 1.2,  # km
            "speed": 1030,  # m/s muzzle velocity
            "fire_rate": 1500,  # rpm
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.10},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.18},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.36},
                },
                "Armored": {
                    "big": {"accuracy": 0.6, "destroy_capacity": 0.02},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.05},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.10},
                },
                "Hard": {
                    "big": {"accuracy": 0.6, "destroy_capacity": 0.005},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.01},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.02},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.001},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.01},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.10},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.18},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.32},
                },
                "Airbase": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Port": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Farp": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "ship": {
                    "big": {"accuracy": 0.3, "destroy_capacity": 0.01},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.04},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.10},
                },
                "Aircraft": {
                    "big": {"accuracy": 0.45, "destroy_capacity": 0.18},
                    "med": {"accuracy": 0.38, "destroy_capacity": 0.44},
                    "small": {"accuracy": 0.32, "destroy_capacity": 0.82},
                },
            },
        },
        "Mk-12": {  # 20mm semi-automatic cannon - A-4E Skyhawk (A4E-C), 2 guns
            "type": "Cannon",
            "model": "Mk-12",
            "users": ["USA"],
            "task": ["Strike"],
            "start_service": 1955,
            "end_service": None,
            "cost": 30,  # k$
            "caliber": 20,  # mm (20x110mm USN)
            "warhead": None,
            "warhead_type": "HE",  # HEI, SAPHEI rounds
            "range": 1.2,  # km
            "speed": 1020,  # m/s muzzle velocity
            "fire_rate": 750,  # rpm
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.08},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.16},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.32},
                },
                "Armored": {
                    "big": {"accuracy": 0.6, "destroy_capacity": 0.02},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.05},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.10},
                },
                "Hard": {
                    "big": {"accuracy": 0.6, "destroy_capacity": 0.005},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.01},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.015},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.001},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.01},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.08},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.15},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.28},
                },
                "Airbase": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Port": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Farp": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "ship": {
                    "big": {"accuracy": 0.3, "destroy_capacity": 0.01},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.03},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.08},
                },
                "Aircraft": {
                    "big": {"accuracy": 0.35, "destroy_capacity": 0.16},
                    "med": {"accuracy": 0.28, "destroy_capacity": 0.40},
                    "small": {"accuracy": 0.28, "destroy_capacity": 0.80},
                },
            },
        },
        "DEFA-554": {  # 30mm revolver cannon - M-2000C Mirage 2000C (2 guns, 125 rds/gun)
            "type": "Cannon",
            "model": "DEFA-554",
            "users": ["France", "India", "UAE", "Taiwan", "Greece", "Egypt", "Peru", "Qatar"],
            "task": ["Strike"],
            "start_service": 1984,
            "end_service": None,
            "cost": 80,  # k$
            "caliber": 30,  # mm (30x113mm B)
            "warhead": None,
            "warhead_type": "HE",  # HEI, APHEI-SD rounds
            "range": 1.5,  # km
            "speed": 815,  # m/s muzzle velocity
            "fire_rate": 1300,  # rpm
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.13},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.24},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.45},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.08},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.15},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.28},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.02},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.04},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.08},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.001},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.01},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.13},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.24},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.40},
                },
                "Airbase": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Port": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Farp": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "ship": {
                    "big": {"accuracy": 0.3, "destroy_capacity": 0.03},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.10},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.20},
                },
                "Aircraft": {
                    "big": {"accuracy": 0.50, "destroy_capacity": 0.35},
                    "med": {"accuracy": 0.45, "destroy_capacity": 0.68},
                    "small": {"accuracy": 0.38, "destroy_capacity": 0.95},
                },
            },
        },
        "N-37": {  # 37mm autocannon - MiG-15bis (1 gun, 40 rounds)
            "type": "Cannon",
            "model": "N-37",
            "users": ["USSR"],
            "task": ["Strike"],
            "start_service": 1946,
            "end_service": None,
            "cost": 10,  # k$
            "caliber": 37,  # mm (37x155mm OZ)
            "warhead": None,
            "warhead_type": "HE",  # HEI-T, AP-T rounds; ~400 rpm, low fire rate
            "range": 1.0,  # km
            "speed": 690,  # m/s muzzle velocity
            "fire_rate": 400,  # rpm
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.6, "destroy_capacity": 0.10},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.20},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.40},
                },
                "Armored": {
                    "big": {"accuracy": 0.5, "destroy_capacity": 0.08},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.15},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.30},
                },
                "Hard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": 0.02},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.04},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.08},
                },
                "Structure": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.001},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.01},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.6, "destroy_capacity": 0.08},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.15},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.30},
                },
                "Airbase": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Port": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Farp": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "ship": {
                    "big": {"accuracy": 0.3, "destroy_capacity": 0.03},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.10},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.20},
                },
                "Aircraft": {
                    "big": {"accuracy": 0.45, "destroy_capacity": 0.55},
                    "med": {"accuracy": 0.28, "destroy_capacity": 0.80},
                    "small": {"accuracy": 0.22, "destroy_capacity": 1.00},
                },
            },
        },
        "NR-23": {  # 23mm autocannon - MiG-15bis (2 guns, 80 rds/gun)
            "type": "Cannon",
            "model": "NR-23",
            "users": ["USSR", "China", "North Korea", "Egypt", "Syria", "Cuba", "Poland", "Czechoslovakia", "East Germany", "Romania", "Bulgaria", "Hungary"],
            "task": ["Strike"],
            "start_service": 1949,
            "end_service": None,
            "cost": 15,  # k$
            "caliber": 23,  # mm (23x115mm)
            "warhead": None,
            "warhead_type": "AP",  # HEI, API, AP-T rounds; lower muzzle vel. than GSh-23L
            "range": 1.2,  # km
            "speed": 690,  # m/s muzzle velocity
            "fire_rate": 950,  # rpm
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.09},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.18},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.36},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.04},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.09},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.18},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.01},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.02},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.03},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.001},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.01},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.09},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.18},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.32},
                },
                "Airbase": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Port": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Farp": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "ship": {
                    "big": {"accuracy": 0.3, "destroy_capacity": 0.02},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.07},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.14},
                },
                "Aircraft": {
                    "big": {"accuracy": 0.42, "destroy_capacity": 0.22},
                    "med": {"accuracy": 0.32, "destroy_capacity": 0.48},
                    "small": {"accuracy": 0.28, "destroy_capacity": 0.88},
                },
            },
        },
        "NR-30": {  # 30mm autocannon - MiG-19P (3 guns), Su-17 M4 (2 guns)
            "type": "Cannon",
            "model": "NR-30",
            "users": ["USSR", "China", "Egypt", "Syria", "Iraq", "Cuba", "Afghanistan", "India"],
            "task": ["Strike"],
            "start_service": 1954,
            "end_service": None,
            "cost": 20,  # k$
            "caliber": 30,  # mm (30x155mm Soviet)
            "warhead": None,
            "warhead_type": "HE",  # HEI, AP rounds
            "range": 2.0,  # km
            "speed": 780,  # m/s muzzle velocity
            "fire_rate": 900,  # rpm
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.12},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.22},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.42},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.08},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.15},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.28},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.02},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.04},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.08},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.001},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.01},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.12},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.22},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.38},
                },
                "Airbase": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Port": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Farp": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "ship": {
                    "big": {"accuracy": 0.3, "destroy_capacity": 0.03},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.10},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.20},
                },
                "Aircraft": {
                    "big": {"accuracy": 0.45, "destroy_capacity": 0.35},
                    "med": {"accuracy": 0.35, "destroy_capacity": 0.65},
                    "small": {"accuracy": 0.30, "destroy_capacity": 0.95},
                },
            },
        },
        "GSh-30-1": {  # 30mm single-barrel cannon - MiG-29A, MiG-29S, Su-27, Su-30, Su-33, Su-34
            "type": "Cannon",
            "model": "GSh-30-1",
            "users": ["USSR", "Russia", "Algeria", "India", "Indonesia", "Malaysia", "Serbia", "Syria", "Cuba", "Belarus", "Ukraine", "Kazakhstan"],
            "task": ["Strike"],
            "start_service": 1983,
            "end_service": None,
            "cost": 100,  # k$
            "caliber": 30,  # mm (30x165mm)
            "warhead": None,
            "warhead_type": "HE",  # HEI, API rounds; ~1500-1800 rpm
            "range": 1.8,  # km
            "speed": 860,  # m/s muzzle velocity
            "fire_rate": 1500,  # rpm
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.12},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.24},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.45},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.08},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.15},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.30},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.02},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.04},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.08},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.001},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.01},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.12},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.24},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.42},
                },
                "Airbase": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Port": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Farp": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "ship": {
                    "big": {"accuracy": 0.3, "destroy_capacity": 0.03},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.10},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.20},
                },
                "Aircraft": {
                    "big": {"accuracy": 0.55, "destroy_capacity": 0.38},
                    "med": {"accuracy": 0.50, "destroy_capacity": 0.70},
                    "small": {"accuracy": 0.42, "destroy_capacity": 0.96},
                },
            },
        },
        "GSh-30-2": {  # 30mm twin-barrel (Gast) cannon - Su-25, Su-25T, Su-25TM (VPU-17A mount, 250 rds)
            "type": "Cannon",
            "model": "GSh-30-2",
            "users": ["USSR", "Russia", "Bulgaria", "Czech Republic", "North Korea", "Peru", "Ethiopia", "Belarus", "Ukraine"],
            "task": ["Strike", "CAS"],
            "start_service": 1981,
            "end_service": None,
            "cost": 120,  # k$
            "caliber": 30,  # mm (30x165mm)
            "warhead": None,
            "warhead_type": "HE",  # HEI, API rounds; ~3000 rpm via Gast principle
            "range": 1.8,  # km
            "speed": 900,  # m/s muzzle velocity
            "fire_rate": 3000,  # rpm
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.15},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.28},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.50},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.12},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.22},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.42},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.03},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.06},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.12},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.001},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.01},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.15},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.28},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.46},
                },
                "Airbase": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Port": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Farp": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "ship": {
                    "big": {"accuracy": 0.3, "destroy_capacity": 0.04},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.12},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.22},
                },
                "Aircraft": {
                    "big": {"accuracy": 0.45, "destroy_capacity": 0.40},
                    "med": {"accuracy": 0.35, "destroy_capacity": 0.72},
                    "small": {"accuracy": 0.35, "destroy_capacity": 0.96},
                },
            },
        },
        "GSh-6-23M": {  # 23mm 6-barrel rotary cannon - MiG-31 (260 rds), Su-24M/Su-24MR (500 rds)
            "type": "Cannon",
            "model": "GSh-6-23M",
            "users": ["USSR", "Russia"],
            "task": ["Strike"],
            "start_service": 1974,
            "end_service": None,
            "cost": 200,  # k$
            "caliber": 23,  # mm (23x115mm)
            "warhead": None,
            "warhead_type": "AP",  # HEI, API rounds; ~8000-10000 rpm fire rate
            "range": 2.0,  # km
            "speed": 715,  # m/s muzzle velocity
            "fire_rate": 8000,  # rpm
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.15},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.28},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.52},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.06},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.12},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.22},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.01},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.03},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.06},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.001},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.01},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.15},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.28},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.50},
                },
                "Airbase": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Port": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Farp": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "ship": {
                    "big": {"accuracy": 0.3, "destroy_capacity": 0.02},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.08},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.16},
                },
                "Aircraft": {
                    "big": {"accuracy": 0.60, "destroy_capacity": 0.28},
                    "med": {"accuracy": 0.52, "destroy_capacity": 0.58},
                    "small": {"accuracy": 0.44, "destroy_capacity": 0.92},
                },
            },
        },
        "GSh-6-30": {  # 30mm 6-barrel rotary cannon - MiG-27K (260 rds in ventral gondola)
            "type": "Cannon",
            "model": "GSh-6-30",
            "users": ["USSR", "Russia", "India"],
            "task": ["Strike", "CAS"],
            "start_service": 1975,
            "end_service": None,
            "cost": 250,  # k$
            "caliber": 30,  # mm (30x165mm)
            "warhead": None,
            "warhead_type": "HE",  # HEI, API, HE-T rounds; ~4000-6000 rpm fire rate
            "range": 2.0,  # km
            "speed": 850,  # m/s muzzle velocity
            "fire_rate": 6000,  # rpm
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.15},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.30},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.55},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.12},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.22},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.40},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.03},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.07},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.14},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.002},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.02},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.15},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.30},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.50},
                },
                "Airbase": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Port": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Farp": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "ship": {
                    "big": {"accuracy": 0.3, "destroy_capacity": 0.04},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.12},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.22},
                },
                "Aircraft": {
                    "big": {"accuracy": 0.40, "destroy_capacity": 0.45},
                    "med": {"accuracy": 0.32, "destroy_capacity": 0.75},
                    "small": {"accuracy": 0.35, "destroy_capacity": 0.96},
                },
            },
        },
        "Oerlikon-KCA": {  # 30mm cannon in AKAN m/75 gun pod - AJS 37 Viggen (ASJ37, 150 rounds)
            "type": "Cannon",
            "model": "Oerlikon-KCA",
            "users": ["Sweden"],
            "task": ["Strike"],
            "start_service": 1979,
            "end_service": None,
            "cost": 80,  # k$
            "caliber": 30,  # mm (30x173mm - same cartridge as GAU-8/A)
            "warhead": None,
            "warhead_type": "HE",  # HEI, SAPHE rounds; exceptionally high muzzle velocity for 30mm
            "range": 2.5,  # km (effective range ~2500 m)
            "speed": 1030,  # m/s muzzle velocity
            "fire_rate": 1350,  # rpm
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.12},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.22},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.42},
                },
                "Armored": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.10},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.18},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.35},
                },
                "Hard": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.02},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.05},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.10},
                },
                "Structure": {
                    "big": {"accuracy": 0.7, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.001},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.01},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.12},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.22},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.38},
                },
                "Airbase": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Port": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Farp": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "ship": {
                    "big": {"accuracy": 0.3, "destroy_capacity": 0.04},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.12},
                    "small": {"accuracy": 0.6, "destroy_capacity": 0.22},
                },
                "Aircraft": {
                    "big": {"accuracy": 0.50, "destroy_capacity": 0.38},
                    "med": {"accuracy": 0.46, "destroy_capacity": 0.68},
                    "small": {"accuracy": 0.40, "destroy_capacity": 0.95},
                },
            },
        },
    },
    "MACHINE_GUNS": {
        "AN-M2": {  # 12.7mm (.50 cal) aircraft machine gun - A-20G (6 nose guns)
            "type": "Cannon",
            "model": "AN-M2",
            "users": ["USA"],
            "task": ["Strike"],
            "start_service": 1939,
            "end_service": None,
            "cost": 5,  # k$
            "caliber": 12.7,  # mm (.50 BMG, 12.7x99mm)
            "warhead": None,
            "warhead_type": "AP",  # API, AP, HEI rounds
            "range": 0.8,  # km effective strafing range
            "speed": 866,  # m/s muzzle velocity
            "fire_rate": 800,  # rpm
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.06},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.12},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.25},
                },
                "Armored": {
                    "big": {"accuracy": 0.5, "destroy_capacity": 0.01},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.02},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.05},
                },
                "Hard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.005},
                },
                "Structure": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.6, "destroy_capacity": 0.05},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.10},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.20},
                },
                "Airbase": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Port": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Farp": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "ship": {
                    "big": {"accuracy": 0.2, "destroy_capacity": 0.005},
                    "med": {"accuracy": 0.4, "destroy_capacity": 0.02},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.05},
                },
                "Aircraft": {
                    "big": {"accuracy": 0.30, "destroy_capacity": 0.08},
                    "med": {"accuracy": 0.22, "destroy_capacity": 0.20},
                    "small": {"accuracy": 0.28, "destroy_capacity": 0.55},
                },
            },
        },
        "M3-Browning": {  # 12.7mm (.50 cal) high-rate aircraft MG - F-86E Sabre (6 guns)
            "type": "Cannon",
            "model": "M3-Browning",
            "users": ["USA", "UK", "Canada", "Australia", "Japan", "West Germany", "Spain", "Pakistan", "South Korea", "Taiwan"],
            "task": ["Strike"],
            "start_service": 1945,
            "end_service": None,
            "cost": 7,  # k$
            "caliber": 12.7,  # mm (.50 BMG, 12.7x99mm); ~1200-1250 rpm vs 800 rpm of AN/M2
            "warhead": None,
            "warhead_type": "AP",  # API, AP, HEI rounds
            "range": 0.8,  # km effective strafing range
            "speed": 875,  # m/s muzzle velocity
            "fire_rate": 1200,  # rpm
            "perc_efficiency_variability": 0.1,
            "efficiency": {
                "Soft": {
                    "big": {"accuracy": 0.7, "destroy_capacity": 0.08},
                    "med": {"accuracy": 0.6, "destroy_capacity": 0.15},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.30},
                },
                "Armored": {
                    "big": {"accuracy": 0.5, "destroy_capacity": 0.01},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.02},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.05},
                },
                "Hard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.005},
                },
                "Structure": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Air_Defense": {
                    "big": {"accuracy": 0.6, "destroy_capacity": 0.07},
                    "med": {"accuracy": 0.5, "destroy_capacity": 0.12},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.25},
                },
                "Airbase": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Port": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Shipyard": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Farp": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "Stronghold": {
                    "big": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "med": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                    "small": {"accuracy": 0.5, "destroy_capacity": _INFRA_MIN},
                },
                "ship": {
                    "big": {"accuracy": 0.2, "destroy_capacity": 0.005},
                    "med": {"accuracy": 0.4, "destroy_capacity": 0.02},
                    "small": {"accuracy": 0.5, "destroy_capacity": 0.05},
                },
                "Aircraft": {
                    "big": {"accuracy": 0.32, "destroy_capacity": 0.10},
                    "med": {"accuracy": 0.25, "destroy_capacity": 0.22},
                    "small": {"accuracy": 0.30, "destroy_capacity": 0.58},
                },
            },
        },
    }
    # DEVICES : fuel_tank, pods in modo da considerare l'anno di tuilizzo e l'eventuale costo
}


# Assegna weapon_param_type a ogni weapon entry in AIR_WEAPONS che ha una voce in _WEAPON_PARAM_TYPE
for _cat, _weapons in AIR_WEAPONS.items():
    for _model, _data in _weapons.items():
        if _model in _WEAPON_PARAM_TYPE:
            _data['weapon_param_type'] = _WEAPON_PARAM_TYPE[_model]




