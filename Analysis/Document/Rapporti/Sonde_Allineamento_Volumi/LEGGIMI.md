# LEGGIMI — sonde del piano VA (allineamento dei volumi)

Sonde storiche del piano VA (2026-11-07, `Proposta_Allineamento_Volumi_DES_Pianificatore.md`):
`probe_altitude.py` (allineamento delle quote/fasce) e `probe_s34.py` (varianti di S34).

## Nota storica (2026-12-09)

`probe_altitude.py` è già rotto sul codice successivo al blocco 1 VA (firme pre-VA di
`_range_entry`/`_call_fire_control`, senza `band`/`altitudes`); `probe_s34.py` dopo la pulizia
dell'interruttore (`Proposta_VA_Pulizia.md`, 2026-12-09) fallisce con `KeyError: 'climb_off'`
(variante tolta). Documenti storici; per rieseguirli serve il codice del commit corrispondente
nel checkout principale (mai in un git worktree).
