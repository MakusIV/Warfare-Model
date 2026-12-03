"""Sonda VA in parallelo (sola lettura): imposta IN MEMORIA Engagement_Resolver.VA_ENGAGEMENT_ALTITUDE_BAND, esegue
la cattura completa unita' per unita' su N processi (fork: ogni processo eredita il patch) e registra che cosa la
regola VA fa in ogni unita'. Nessun file del repository modificato.

Modi:
  on       interruttore acceso + spie diagnostiche (v. sotto);
  onplain  interruttore acceso, nessuna spia (cattura di controllo: deve coincidere con `on`);
  off      interruttore spento (default del codice) + spie (controllo: le spie non devono alterare nulla).

Spie (chiamano sempre l'originale e ne restituiscono il risultato; non estraggono numeri casuali):
  * `_call_fire_control`: quando la fire control riceve le quote all'istante (VA-2 (d)), richiama anche la chiamata
    "di prima" (interruttore spento per quella sola chiamata) e confronta le due tuple di ShotSpec (`fc_diff`); per
    i bersagli aerei e per i bombardieri contro la superficie separatamente. La fire control dei registri e
    `restrict_by_policy` sono pure (la memoizzazione cambia solo le prestazioni).
  * `_range_entry`: con una fascia/tetto (`band`) non None, ricalcola l'istante senza fascia (chiave di cache
    diversa, stessa geometria pura) e conta i casi in cui sfera ∩ fascia da' un istante diverso (`entry_diff`), di
    cui None (`entry_none`, candidato esaurito) o piu' tardi (`entry_later`).
  * `_altitude_deferral`: tentativi (quote note all'istante), rinvii (istante successivo) e scelte immediate.

Uso (dalla root del repo):  PYTHONPATH=. python3 probe_va_par.py on|onplain|off <out.json> [processi]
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

if MODE not in ('on', 'onplain', 'off'):
    raise SystemExit('modo: on | onplain | off')

ER_MODULE = sys.modules[ER.__name__]

if MODE in ('on', 'onplain'):
    ER_MODULE.VA_ENGAGEMENT_ALTITUDE_BAND = True

CUR = {'label': None, 'rows': [], 'counts': collections.Counter()}
RUN = ER._EngagementRun
ORIG_FC, ORIG_ENTRY, ORIG_DEFER = RUN._call_fire_control, RUN._range_entry, RUN._altitude_deferral


def _model(shadow):
    return getattr(shadow.asset, '_model', None) or getattr(shadow.asset, 'model', None)


def _names(result):
    if result is None:
        return None
    if isinstance(result, ER.ShotSpec):
        return (result.weapon,)
    return tuple(spec.weapon for spec in result)


def _count(key, n=1):
    CUR['counts'][f'{CUR["label"]}|{key}'] += n


def spy_fc(self, shooter, target, time, altitudes=None):
    new = ORIG_FC(self, shooter, target, time, altitudes)

    if altitudes is not None or not self.altitude_band:
        return new

    alt = self._altitudes_at(shooter.id, target.id, time)

    if alt is None:
        return new

    self.altitude_band = False
    try:
        old = ORIG_FC(self, shooter, target, time, None)
    finally:
        self.altitude_band = True

    is_air = type(target.asset).__name__ == 'Aircraft' and not self.grounded.at(target.id, time)
    kind = 'air' if is_air else 'surface'
    _count(f'fc_alt_{kind}')

    if new != old:
        _count(f'fc_diff_{kind}')
        CUR['rows'].append({'unit': CUR['label'], 'what': f'fc_diff_{kind}', 'shooter': shooter.id,
                            'shooter_model': _model(shooter), 'target': target.id, 'target_model': _model(target),
                            't': round(time, 3), 'altitudes': [round(a, 1) for a in alt],
                            'z_start': [getattr(getattr(shooter.asset, 'position', None), 'z', None),
                                        getattr(getattr(target.asset, 'position', None), 'z', None)],
                            'old': _names(old), 'new': _names(new),
                            'old_spec': repr(old)[:400], 'new_spec': repr(new)[:400]})

    return new


def spy_entry(self, shooter_id, candidate, max_range, t_from, band=None):
    new = ORIG_ENTRY(self, shooter_id, candidate, max_range, t_from, band)

    if band is None:
        return new

    old = ORIG_ENTRY(self, shooter_id, candidate, max_range, t_from, None)
    _count('entry_band')

    if new != old:
        _count('entry_diff')
        _count('entry_none' if new is None else ('entry_later' if old is not None and new > old else 'entry_other'))
        CUR['rows'].append({'unit': CUR['label'], 'what': 'entry_diff', 'shooter': shooter_id,
                            'target': candidate.target_id, 'max_range': max_range, 'band': list(band),
                            't_from': round(t_from, 3), 'old': old, 'new': new})

    return new


def spy_defer(self, shooter, candidate, t_fire):
    result = ORIG_DEFER(self, shooter, candidate, t_fire)

    if self._altitudes_at(shooter.id, candidate.target_id, t_fire) is not None:
        _count('defer_try')
        t_next, choice = result

        if t_next is not None:
            _count('defer_later')
        elif choice is not None:
            _count('defer_now')

        if t_next is not None or choice is not None:
            CUR['rows'].append({'unit': CUR['label'], 'what': 'defer', 'shooter': shooter.id,
                                'shooter_model': _model(shooter), 'target': candidate.target_id,
                                't_fire': round(t_fire, 3), 't_next': t_next,
                                'choice': None if choice is None else choice[0].weapon})

    return result


if MODE in ('on', 'off'):
    RUN._call_fire_control = spy_fc
    RUN._range_entry = spy_entry
    RUN._altitude_deferral = spy_defer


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

    SB.dump({'meta': {'format': SB.FORMAT_VERSION, 'round_digits': SB.ROUND_DIGITS, 'filter': f'VA {MODE}'},
             'errors': errors, 'runs': runs}, OUT)

    with open(OUT + '.rows.json', 'w') as handle:
        json.dump({'rows': rows, 'counts': dict(counts)}, handle, default=str, indent=1)

    totals = collections.Counter()

    for key, value in counts.items():
        totals[key.split('|', 1)[1]] += value

    print(f'FINE {MODE}: {len(runs)} esecuzioni, {len(errors)} errori, {time.perf_counter() - started:.0f} s; '
          f'totali {dict(sorted(totals.items()))}', flush=True)
