"""Sonda BI in parallelo (sola lettura): imposta IN MEMORIA Engagement_Resolver.BI_AD_TARGET_RULE (on|off), esegue la
cattura completa unita' per unita' su N processi (fork: ogni processo eredita il patch) e registra le coppie
(intercettore, salva) escluse dal filtro BI (_admissible). Nessun file del repository modificato.

Uso (dalla root del repo):  PYTHONPATH=. python3 probe_bi_par.py on|off <out.json> [processi]
Poi:  python3 -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline --compare <fotografia> --against <out.json> --summary
"""
import collections
import json
import multiprocessing
import re
import sys
import time

from Code.Dynamic_War_Manager.Source.Logic import Engagement_Resolver as ER
from Code.Dynamic_War_Manager.Source.Test import Scenario_Baseline as SB

MODE, OUT = sys.argv[1], sys.argv[2]
WORKERS = int(sys.argv[3]) if len(sys.argv) > 3 else multiprocessing.cpu_count()

if MODE not in ('on', 'off'):
    raise SystemExit('modo: on | off')

ER.BI_AD_TARGET_RULE = MODE == 'on'
CUR = {'label': None, 'rows': [], 'counts': collections.Counter()}
ORIGINAL = ER._EngagementRun._admissible


def spy(self, shadow, salvo):
    verdict = ORIGINAL(self, shadow, salvo)
    seen = self.__dict__.setdefault('_bi_probe_seen', set())
    key = (shadow.id, salvo.salvo_id)

    if key not in seen:
        seen.add(key)
        CUR['counts'][f'{CUR["label"]}|pairs'] += 1

        if not verdict:
            CUR['counts'][f'{CUR["label"]}|excluded'] += 1
            domains = salvo.spec.intercept_domains
            CUR['rows'].append({'unit': CUR['label'], 'rule_flag_in_run': self.ad_target_rule,
                                'interceptor': shadow.id, 'interceptor_model': getattr(shadow.asset, '_model', None),
                                'interceptor_domain': self._ad_domain(shadow), 'shooter': salvo.shooter_id,
                                'weapon': salvo.spec.weapon,
                                'intercept_domains': None if domains is None else sorted(domains),
                                'rounds': salvo.rounds, 't_launch': round(salvo.t_launch, 3)})

    return verdict


ER._EngagementRun._admissible = spy


def run_unit(label):
    CUR['label'], CUR['rows'], CUR['counts'] = label, [], collections.Counter()
    started = time.perf_counter()
    snapshot = SB.capture(only='^' + re.escape(label) + '$', verbose=False)
    return label, snapshot['runs'], snapshot['errors'], CUR['rows'], dict(CUR['counts']), time.perf_counter() - started


if __name__ == '__main__':
    labels = []

    for entry in SB.UNITS:
        if entry[0] not in labels:
            labels.append(entry[0])

    runs, errors, rows, counts = {}, {}, [], collections.Counter()
    started = time.perf_counter()

    with multiprocessing.get_context('fork').Pool(WORKERS) as pool:
        for label, unit_runs, unit_errors, unit_rows, unit_counts, seconds in pool.imap_unordered(run_unit, labels):
            duplicated = set(unit_runs) & set(runs)

            if duplicated:
                raise RuntimeError(f"chiavi duplicate fra unita': {sorted(duplicated)[:5]}")

            runs.update(unit_runs)
            errors.update(unit_errors)
            rows.extend(unit_rows)
            counts.update(unit_counts)
            print(f'[{label}] {len(unit_runs)} runs, {seconds:.0f} s (totale {time.perf_counter() - started:.0f} s)',
                  file=sys.stderr, flush=True)

    SB.dump({'meta': {'format': SB.FORMAT_VERSION, 'round_digits': SB.ROUND_DIGITS, 'filter': f'BI {MODE}'},
             'errors': errors, 'runs': runs}, OUT)

    with open(OUT + '.rows.json', 'w') as handle:
        json.dump({'rows': rows, 'counts': dict(counts)}, handle, default=str)

    print(f'FINE {MODE}: {len(runs)} esecuzioni, {len(errors)} errori, '
          f'{sum(v for k, v in counts.items() if k.endswith("|pairs"))} coppie valutate, '
          f'{sum(v for k, v in counts.items() if k.endswith("|excluded"))} escluse, '
          f'{time.perf_counter() - started:.0f} s', flush=True)
