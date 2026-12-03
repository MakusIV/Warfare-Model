"""Suite completa con VA_ENGAGEMENT_ALTITUDE_BAND acceso IN MEMORIA (sola lettura), un modulo di test per processo;
elenca i test falliti con le ultime righe dell'errore. I test che fissano lo stato con `patch.object` non cambiano.

Uso (dalla root del repo):  PYTHONPATH=. python3 suite_va_on_par.py [processi] [on|off]
(`off` = default del codice, per il controllo: deve dare gli stessi numeri di `verifica.sh suite`).
"""
import glob
import io
import multiprocessing
import os
import sys
import time
import unittest

from Code.Dynamic_War_Manager.Source.Logic import Engagement_Resolver as ER

MODE = sys.argv[2] if len(sys.argv) > 2 else 'on'

if MODE not in ('on', 'off'):
    raise SystemExit('modo: on | off')

if MODE == 'on':
    sys.modules[ER.__name__].VA_ENGAGEMENT_ALTITUDE_BAND = True

TEST_DIR = 'Code/Dynamic_War_Manager/Source/Test'


def run_module(path):
    name = os.path.splitext(os.path.basename(path))[0]
    suite = unittest.defaultTestLoader.discover(TEST_DIR, pattern=name + '.py')
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=0).run(suite)
    bad = [(test.id(), '\n'.join(trace.strip().splitlines()[-8:])) for test, trace in result.failures + result.errors]
    return name, result.testsRun, len(result.skipped), bad


if __name__ == '__main__':
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else multiprocessing.cpu_count()
    paths = sorted(glob.glob(os.path.join(TEST_DIR, 'Test_*.py')))
    total, skipped, failed = 0, 0, []
    started = time.perf_counter()

    with multiprocessing.get_context('fork').Pool(workers) as pool:
        for name, ran, skip, bad in pool.imap_unordered(run_module, paths):
            total, skipped = total + ran, skipped + skip
            failed.extend(bad)

    print(f'VA {MODE}: Ran {total} tests in {time.perf_counter() - started:.0f} s, skipped={skipped}, '
          f'falliti={len(failed)}')
    print('FALLITI:')

    for test_id, trace in sorted(failed):
        print(f'  {test_id}\n' + '\n'.join('      ' + line for line in trace.splitlines()))
