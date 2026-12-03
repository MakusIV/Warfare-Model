# Rapporto BI_Pulizia — des-developer

- **Agente / modello**: `des-developer` / Claude Opus 5.5 (`claude-opus-5-5`), effort high (su richiesta dell'utente)
- **Branch**: `ai/des-bi-pulizia` (da `eef9f94a`) · **piano eseguito**: `Analysis/Document/Proposta_BI_Pulizia_Interruttore.md`
- **Decisioni applicate**: Q-BP-1 = A, Q-BP-2 = (a), Q-BP-3 = (a) con `BLIND_FACTOR = 0.0`, Q-BP-4 = des-developer
- **Data**: 2026-12-03 · **macchina**: VM osboxes, interprete `python3` di sistema

## 1. Esito in una riga
Completato senza scostamenti: interruttore `BI_AD_TARGET_RULE` eliminato, suite `Ran 4981` `OK (skipped=7)`,
confronto `UNCHANGED (1203)` + 16 `MISSING` (le `_off` di S35), 0 `CHANGED`, 0 `NEW`, come atteso dal piano.

## 2. File toccati
Tutti applicati con `git apply` dai tre diff dell'Appendice A del piano (estratti testualmente dal documento), nessuna
modifica a mano. Totale 8 file, +242/-299 (uguale a §4.10 del piano).

| File | Cosa e' cambiato |
|---|---|
| `Test/Scenario_Baseline.py` | blocco A: docstring "Bersagli intercettabili dopo la BI" (storia + pulizia); riga S35 di `UNITS` con `_by_occurrence` a 4 nomi `_on` |
| `Test/Test_Session_Scenarios_S19_Air_Defence.py` | blocco A: docstring del modulo; tolte `run_variant_with_results` e la classe `TestS19AdTargetRule`; `test_rear_tor_does_not_intercept_mavericks` con l'asserzione `interception_events == ()` migrata; docstring del test sul Tor avanzato |
| `Test/Test_Session_Scenarios_S35.py` | blocco A: docstring; `VARIANT_SPEC` a 4 voci `_on`; costanti `AREA_SHIP_MODEL`, `AREA_ZONE_M`, `LAYERED_SAM_MODEL`, `LAYERED_SAM_X`, `LAYERED_ZONE_M`, `BLIND_FACTOR`; `_blind`, `run_with_results`; parametri opzionali di `build_land_cruise`/`build_naval` (default = oggi); `run_variant` senza `patch.object`; tolti i test 2, 3, 5, 7, 10, 13; premesse ridotte; classe nuova `TestS35L1UnseenLauncher` (fuori da `UNITS`) |
| `Test/Test_Engagement_Resolver.py` | blocco B: `TestL1ImmediateTarget.test_bi_admitted_round_then_the_revised_l1_applies` senza `patch.object`; commento di `TestEngagementAltitude`; `TestAirDefenceTargetRule`: `_run` senza `rule`, tolti 2 test, 6 rinominati, 1 riscritto (`test_filter_draws_nothing_from_the_rng`), 1 ridotto |
| `Logic/Engagement_Resolver.py` | blocco C: tolta la costante `BI_AD_TARGET_RULE` e `self.ad_target_rule`; `_admissible` e il conteggio di `interceptable_rounds` senza il ramo "spento"; docstring del modulo, di `ShotSpec.intercept_domains`, commenti |
| `Logic/Fire_Control.py` | blocco C: solo docstring (riga 141) |
| `Asset/Aircraft_Weapon_Data.py` | blocco C: solo commento di testa dei campi BI |
| `Asset/Ship_Weapon_Data.py` | blocco C: solo commento di testa dei campi BI |

## 3. Scostamenti dal piano
Nessuno nel codice. Una sola differenza **nell'esito atteso di un controllo**, non nel comportamento:

- §4.4 punto 8: `grep -rn "BI_AD_TARGET_RULE\|ad_target_rule" Code/ --include=*.py` doveva dare **esattamente due righe**
  storiche (docstring di `Scenario_Baseline.py:190` e `Test_Session_Scenarios_S35.py:4`). Ne da' **tre**: la terza e'
  `Test/Test_Engagement_Resolver.py:4223: def test_bad_target_rules_argument_raises(self):`, corrispondenza di
  sottostringa (`b`**`ad_target_rule`**`s`) in un test di `TargetRules` gia' presente a `1b1d8251` (riga 4224) e
  estraneo all'interruttore. Con `grep -rnw` (parola intera) le righe sono esattamente le due attese. Non mi sono fermato
  perche' la regola di fermata riguarda "una riga di codice" che usi l'interruttore, e questa non lo usa; lo segnalo per
  la verifica della sessione principale.

## 4. Scelte minori prese
- Patch applicate con `git apply` dai blocchi ```` ```diff ```` dell'Appendice A, estratti dal documento con uno script
  nello scratchpad (nessun file aggiunto al repo); `git apply --check` dei tre blocchi passato prima di applicarli.
- Base dei quattro moduli toccati eseguita **prima** delle modifiche (P-3 locale): `Test_Engagement_Resolver` 388 OK,
  `S19_Air_Defence` 14 OK, `S35` 16 OK, `Test_Fire_Control` 111 OK.
- P-3 (suite di base 4991) non rieseguita per intero: `git diff --stat 1b1d8251 HEAD -- Code tools` vuoto, quindi il
  codice e' quello verificato al merge `b7a76cb2`/`1b1d8251`.
- Nessuna scelta di nomi o struttura dei test: testo fissato dall'Appendice A.

## 5. Costanti stimate
Nessuna costante di modello nuova. Valori nuovi, tutti in `Test/Test_Session_Scenarios_S35.py` e dichiarati nel codice
come nel piano:
- `BLIND_FACTOR = 0.0`: **valore di test [S]**, non un dato (commento nel codice: "VALORE DI TEST [S], non un dato").
- `LAYERED_SAM_X = -20_000.0`: posizione di test (commento "geometria di test").
- `AREA_ZONE_M = 70_000.0`, `LAYERED_ZONE_M = 75_000.0`: portate lette dai registri (HHQ-16 in `Ship_Weapon_Data`,
  5V55R `range['direct']` in `Ground_Weapon_Data`), secondo SP-5 del piano; non ricontrollate da me nei registri.

## 6. Verifiche eseguite
Interprete: `python3` (scelto da `tools/ai/verifica.sh`, VM osboxes).

Per blocco (dalla root del repo, un modulo per volta):

| Blocco | Controllo | Esito | Atteso |
|---|---|---|---|
| A | `py_compile` dei 3 file | OK | OK |
| A | `Test_Session_Scenarios_S19_Air_Defence` | `Ran 10 tests` `OK` | Ran 10, OK |
| A | `Test_Session_Scenarios_S35` | `Ran 12 tests` `OK` | Ran 12, OK |
| A | `Scenario_Baseline --compare ... --only '^(S19AD|S35-ADTGT)/' --quiet` | 16 righe `MISSING S35-ADTGT/S35-ADTGT-{0..3}/{land_tactical,land_cruise,naval,naval_maverick}_off`, nessuna `DIFF`/`NEW`/`ERROR`; `compared 40 runs: 16 difference lines (44.1 s)` | identico |
| B | `py_compile`; `grep -n "BI_AD_TARGET_RULE\|rule=" Test_Engagement_Resolver.py` | OK; nessuna riga | nessuna riga |
| B | `Test_Engagement_Resolver` | `Ran 386 tests` `OK` | Ran 386, OK |
| C | `py_compile` dei 4 file | OK | OK |
| C | `Test_Engagement_Resolver` / `Test_Fire_Control` / `S19_Air_Defence` / `S35` | `Ran 386` OK / `Ran 111` OK / `Ran 10` OK / `Ran 12` OK | identico |
| C | `Scenario_Baseline --compare ... --only '^(S2|S6|S11|S16|S19AD|S35-ADTGT)/' --quiet` | le stesse 16 `MISSING`, nessuna `DIFF`/`NEW`/`ERROR`; `compared 78 runs: 16 difference lines (160.5 s)` | identico |
| C | `grep` di §4.4 punto 8 | 3 righe (v. §3), 2 con `-w` | 2 righe |

Finali con `tools/ai/verifica.sh` (sequenziali):
- Suite: `ESITO suite: exit code 0 · interprete python3` · `Ran 4981 tests in 2399.116s` · `OK (skipped=7)`.
  Atteso: `Ran 4981`, `OK (skipped=7)`. Il test di tempo S17 **non** e' fallito.
- Confronto: `ESITO confronto: exit code 1 · interprete python3` · `UNCHANGED (1203): ...` · `compared 1203 runs: 16
  difference lines (2026.6 s)`. `grep -cE '^(CHANGED|NEW)' .ai-run/confronto.log` = 0. Atteso: `UNCHANGED (1203)`,
  nessuna `CHANGED`, 16 righe di differenza, exit code 1: **coincide**.
- Controllo `--against` di §4.5 (eseguito anche da me, secondi):
  `Scenario_Baseline --compare <fotografia> --against .ai-run/confronto_capture.json | grep -E '^(MISSING|NEW|DIFF|ERROR)'`
  -> **16 righe**, tutte `MISSING S35-ADTGT/S35-ADTGT-k/{land_tactical_off,land_cruise_off,naval_off,naval_maverick_off}`
  (k = 0..3); nessuna `NEW`, `DIFF`, `ERROR`. Atteso: identico.

Esito del confronto rispetto al piano (§5): identiche 1203 (atteso 1203), cambiate 0 (atteso 0), nuove 0 (atteso 0),
mancanti 16 (atteso 16, le `_off` di S35).

Fotografia **non** installata: `Test/baseline/scenario_baseline.json` invariato (la installa solo l'utente, da 1203
esecuzioni; la cattura e' in `.ai-run/confronto_capture.json`).

## 7. Limiti noti e dubbi per la sessione principale
- Il `grep` di §4.4 punto 8 nel piano andrebbe letto con `-w` (v. §3).
- Rischi del piano invariati (§6 della Proposta): R-2 (fattore 0 come artificio di test), R-3 (ramo "lanciatore
  rilevato dentro la zona" ancora senza scenario con armi dei registri), R-5 (i test nuovi possono diventare falsi con
  una ricalibrazione futura non legata alla BI), R-6 (stato spento riproducibile solo dalla storia git: le sonde in
  `Rapporti/Sonde_BI_Accensione/` e `Rapporti/Sonde_Bersagli_Intercettabili/probe_switch_on.py` diventano storiche,
  da annotare nei rispettivi LEGGIMI, §4.9 punto 3 del piano: non fatto, compito della sessione principale).
- Documenti di stato e manuale DES (§4.9 punti 3-4) **non** toccati, come da compito.
- Durata delle verifiche su osboxes: suite ~40 minuti, confronto ~34 minuti.
- `Analysis/Document/Untitled 1.odt` era non tracciato gia' all'inizio: non toccato e non committato.

## 8. Stato git
Prima del commit (`git status --short`):
```
 M Code/Dynamic_War_Manager/Source/Asset/Aircraft_Weapon_Data.py
 M Code/Dynamic_War_Manager/Source/Asset/Ship_Weapon_Data.py
 M Code/Dynamic_War_Manager/Source/Logic/Engagement_Resolver.py
 M Code/Dynamic_War_Manager/Source/Logic/Fire_Control.py
 M Code/Dynamic_War_Manager/Source/Test/Scenario_Baseline.py
 M Code/Dynamic_War_Manager/Source/Test/Test_Engagement_Resolver.py
 M Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S19_Air_Defence.py
 M Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S35.py
?? "Analysis/Document/Untitled 1.odt"
```
`git stash list`: vuota. Il commit (codice, test e questo rapporto) e' l'unico sul branch dopo `eef9f94a`; nessun push.
