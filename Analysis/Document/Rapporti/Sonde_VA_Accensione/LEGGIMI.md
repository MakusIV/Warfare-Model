# Sonde per l'accensione della VA (2026-12-03)

Eseguite da `des-planner` sul codice `9dde900d` (branch `analysis/dce-dcs-persistence`; codice del motore e dei test
identico a `a9b0d30a`, fotografia installata `402da00b` da 1203 esecuzioni; interruttore
`Engagement_Resolver.VA_ENGAGEMENT_ALTITUDE_BAND` SPENTO nel codice, acceso solo in memoria dagli script), sulla VM
osboxes (Python 3.10.12, numpy 2.2.6, scipy 1.15.3, 4 CPU). Risultati in `../VA_Esecuzioni_Cambiate.md`; piano in
`../../Proposta_VA_Accensione.md`. Uscite (fuori da git) in `.ai-run/va/`.

- `probe_va_par.py`: cattura completa con la regola accesa, un'unita' di scenario per processo (`multiprocessing`,
  fork: ogni processo eredita l'assegnazione in memoria). Tre modi:
  - `on`: interruttore acceso + spie che chiamano sempre l'originale e misurano che cosa la regola fa: scelte della
    fire control con le quote all'istante diverse dalla chiamata di prima (`fc_diff_air`, `fc_diff_surface`),
    istanti d'ingresso in sfera ∩ fascia diversi dalla sola sfera (`entry_diff`, di cui `entry_none` = candidato
    esaurito), rinvii VA-2.1 (`defer_try` = tentativi con quote note, `defer_later` = rinvii, `defer_now` = scelte
    immediate); `fc_alt_*` ed `entry_band` contano le chiamate in cui la regola era in gioco;
  - `onplain`: interruttore acceso, nessuna spia (controllo: la cattura deve coincidere con quella di `on`);
  - `off`: interruttore come nel codice, con le spie. Usato sulla **copia** del codice con il diff di
    `Proposta_VA_Accensione.md` applicato (default gia' `True`, cartella di lavoro e `PYTHONPATH` sulla copia, fuori dal
    repo): stessi contatori di `on` e confronto `IDENTICAL`. Nel checkout principale (regola spenta) le spie non fanno
    chiamate in piu'; questo controllo non e' stato eseguito.
  Uscite: `<out.json>` (cattura confrontabile con `Scenario_Baseline --compare <fotografia> --against <out.json>
  --summary`) e `<out.json>.rows.json` (contatori per unita' e righe di dettaglio di ogni differenza).
  Uso dalla root: `PYTHONPATH=. python3 Analysis/Document/Rapporti/Sonde_VA_Accensione/probe_va_par.py on .ai-run/va/va_capture_on.json 4`
- `suite_va_on_par.py`: suite completa con la regola accesa in memoria (`on`) o come nel codice (`off`), un modulo di
  test per processo; elenca i falliti con le ultime righe dell'errore.
  Uso dalla root: `PYTHONPATH=. python3 Analysis/Document/Rapporti/Sonde_VA_Accensione/suite_va_on_par.py 4 on`
  (sulla copia con il diff applicato: modo `off`, dalla cartella della copia).

Esiti (2026-12-03): `on` 1203 esecuzioni, `IDENTICAL` con la fotografia (509 s); `onplain` `IDENTICAL` con la
fotografia e con `on` (516 s); suite `on` `Ran 4981`, skipped=7, 0 falliti (708 s); sulla copia con il diff: suite
`Ran 4982`, skipped=7, 0 falliti (621 s), cattura `off` `IDENTICAL` (567 s).

L'assegnazione in memoria usa `sys.modules[ER.__name__]` come `Test_Session_Scenarios_S34.py`: `_EngagementRun.__init__`
legge la costante del modulo una volta per run. I test e le varianti che fissano lo stato con `patch.object` (S34-BAND,
`TestEngagementAltitude`) non cambiano.

La cattura per unita' in processi separati e' equivalente a quella sequenziale: ogni unita' e' una cattura
indipendente (`Scenario_Baseline.capture(only=...)`, come `Sonde_BI_Accensione/probe_bi_par.py`).

Gli script diventano storici quando l'interruttore sara' acceso nel codice (l'assegnazione `True` non cambiera' piu'
nulla; `onplain` restera' utile come controllo) o eliminato (`_EngagementRun.altitude_band` sparira' e la spia di
`_call_fire_control` fallira').

## Nota storica (2026-12-09)

Dopo l'eliminazione dell'interruttore (`Proposta_VA_Pulizia.md`, 2026-12-09, merge `82e1d6a2` nel branch di
lavoro) `suite_va_on_par.py` gira ma l'assegnazione in memoria non ha effetto; `probe_va_par.py` nei modi
`on`/`off` fallisce con `AttributeError` (`self.altitude_band`) alla prima `_call_fire_control`, `onplain`
gira senza misurare. Documenti storici; per rieseguirli serve il codice di un commit fino a `1427a60e` nel
checkout principale (mai in un git worktree).
