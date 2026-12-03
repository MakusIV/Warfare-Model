# Sonde per l'accensione della BI (2026-12-01)

Eseguite dalla sessione principale sul codice `740bd668` (branch `analysis/dce-dcs-persistence`; interruttore
`Engagement_Resolver.BI_AD_TARGET_RULE` SPENTO nel codice, acceso solo in memoria dagli script), sulla VM osboxes
(Python 3.10.12, numpy 2.2.6, scipy 1.15.3, 4 CPU). Risultati in `../BI_Esecuzioni_Cambiate.md`.

- `probe_bi_par.py`: cattura completa con la regola accesa, un'unita' di scenario per processo (`multiprocessing`,
  fork: ogni processo eredita il patch); registra le coppie (intercettore, salva) escluse da `_admissible`. Uscite:
  `<out.json>` (cattura confrontabile con `Scenario_Baseline --compare <fotografia> --against <out.json> --summary`) e
  `<out.json>.rows.json` (esclusioni e conteggi per unita').
  Uso dalla root: `PYTHONPATH=. python3 Analysis/Document/Rapporti/Sonde_BI_Accensione/probe_bi_par.py on .ai-run/bi_capture_on.json 4`
- `suite_bi_on_par.py`: suite completa con la regola accesa in memoria, un modulo di test per processo; elenca i
  falliti con le ultime righe dell'errore.
  Uso dalla root: `PYTHONPATH=. python3 Analysis/Document/Rapporti/Sonde_BI_Accensione/suite_bi_on_par.py 4`

La cattura per unita' in processi separati e' equivalente a quella sequenziale: ogni unita' e' una cattura
indipendente (`Scenario_Baseline.capture(only=...)`, come faceva `probe_l1.py`), e le 1212 esecuzioni senza esclusioni
risultano identiche alla fotografia.

Gli script diventano storici quando l'interruttore sara' acceso o eliminato (l'assegnazione in memoria non avra' piu'
effetto, o `_admissible` cambiera' firma).

## Dopo l'eliminazione dell'interruttore (2026-12-03)

Con `Proposta_BI_Pulizia_Interruttore.md` (pulizia `a9b0d30a`, merge `93d0967b`) `BI_AD_TARGET_RULE` non esiste piu'.
`suite_bi_on_par.py` gira ma l'assegnazione in memoria della costante non ha effetto; `probe_bi_par.py` fallisce con `AttributeError` (`self.ad_target_rule`) alla prima coppia esclusa. Documenti storici: per rieseguirli serve il codice di un commit fino a `1b1d8251` nel checkout principale (mai in un
git worktree).
