# BI — esecuzioni cambiate con l'interruttore acceso (sonda per la decisione di accensione)

Data: 2026-12-01. Autore: sessione principale (Claude). Codice `740bd668` (branch `analysis/dce-dcs-persistence`),
interruttore `Engagement_Resolver.BI_AD_TARGET_RULE` SPENTO nel codice e acceso solo in memoria dalla sonda; fotografia
installata da 1219 esecuzioni (`79e500e9`, L1 rivista). Macchina: VM osboxes, Python 3.10.12, 4 processi.
Piano di riferimento: `Proposta_Bersagli_Intercettabili_Difesa_Aerea.md` (§3.3, §6: "l'accensione richiederebbe una
fotografia nuova, su decisione esplicita dell'utente"); ordine fissato da Q-L1-3 di
`Proposta_Revisione_L1_Lanciatore_Bersaglio.md` (prima L1 con la sua fotografia, poi BI con una sonda propria).
Script: `Sonde_BI_Accensione/` (LEGGIMI). Log: `.ai-run/bi_probe_on.log`, `bi_compare_on.log`, `bi_suite_on.log`,
`bi_capture_on.json(.rows.json)`.

## 1. Esito

| Verifica | Misurato |
|---|---|
| Cattura con la regola accesa | 1219 esecuzioni, 0 errori (624 s su 4 processi) |
| Coppie (intercettore, salva) valutate dal filtro BI | 435 (S2 46, S6 113, S11 30, S16 152, S19AD 23, S35-ADTGT 71) |
| Coppie escluse | **40**: S19AD 23, S35-ADTGT 17 (solo varianti `_on`, che accendono la regola da sole) |
| Confronto con la fotografia | **7 CHANGED, 1212 UNCHANGED**, 0 NEW, 0 MISSING (`compared 1219 runs: 154 difference lines`) |
| Suite con la regola accesa in memoria | `Ran 4991`, skipped 7, **4 falliti** (§4) |

Non e' stata eseguita una cattura di controllo a regola spenta: le 1212 esecuzioni senza esclusioni BI sono identiche
alla fotografia, quindi l'ambiente la riproduce.

Rispetto alla sonda B-1 dell'8 novembre (1029 esecuzioni, solo le 6 `tor_rear`) c'e' una cambiata in piu',
`S19-4/tor_forward_ifv_only`: e' l'effetto di L1 rivista (§3).

## 2. Le 7 esecuzioni cambiate (prima = fotografia, dopo = regola accesa)

| Esecuzione | Cosa cambia |
|---|---|
| `S19AD/S19-0/tor_rear` | intercettazioni del Tor 6 -> 0; colpi Red-Line 2 -> 8; colpi Blue-CAS 14 -> 8; Blue-CAS distrutti 1 -> 3; primo danno 205,7 -> 186,1 s; eventi di danno 6 -> 12 |
| `S19AD/S19-1/tor_rear` | intercettazioni 6 -> 0; colpi Red-Line 2 -> 8; colpi Blue-CAS 14 -> 8; Blue-CAS distrutti 1 -> 2, esito `held` -> **`destroyed`**; primo danno 205,7 -> 186,1 s; eventi 5 -> 11 |
| `S19AD/S19-2/tor_rear` | intercettazioni 6 -> 0; colpi Red-Line 2 -> 6; colpi Blue-CAS 14 -> 8; primo danno 205,7 -> 186,1 s; eventi 6 -> 11 |
| `S19AD/S19-3/tor_rear` | intercettazioni 6 -> 0; colpi Red-Line 2 -> 8; colpi Blue-CAS 14 -> 8; Blue-CAS distrutti 1 -> 2, esito `held` -> **`destroyed`**; primo danno 205,7 -> 186,1 s; eventi 5 -> 11 |
| `S19AD/S19-4/tor_rear` | intercettazioni 6 -> 0; colpi Red-Line 2 -> 6; colpi Blue-CAS 14 -> 8; Blue-CAS distrutti 1 -> 2; primo danno 205,7 -> 186,1 s; eventi 6 -> 10 |
| `S19AD/S19-5/tor_rear` | intercettazioni 6 -> 0; colpi Red-Line 2 -> 6; colpi Blue-CAS 14 -> 8; Blue-CAS distrutti 0 -> 2; primo danno 205,7 -> 186,1 s; eventi 6 -> 8 |
| `S19AD/S19-4/tor_forward_ifv_only` | intercettazioni 2 -> 0; colpi Red-Line 6 -> 8; Red-Line distrutti 1 -> 2; eventi 6 -> 10 |

Lettura: nelle `tor_rear` il Tor non spende piu' missili sui Maverick (6 intercettazioni a seme) e li usa contro gli
A-10C che li lanciano: piu' colpi Red, meno Maverick lanciati (14 -> 8), piu' A-10C abbattuti, e in due semi la forza
Blue-CAS distrutta. E' l'effetto voluto dalla regola dell'utente del 2026-11-07 (L2/L3 diventano la sola risposta AD
contro un attacco A2G, Proposta BI §3.4). In `tor_forward_ifv_only` i 2 Maverick che il Tor fermava arrivano al danno.

## 3. Esclusioni per (unita', intercettore, arma)

| Unita' | Intercettore (dominio) | Arma | Domini ammessi del colpo | Regola nella run | Coppie | Colpi |
|---|---|---|---|---|---|---|
| S19AD | 9K331 Tor (terrestre) | AGM-65D | nessuno | accesa (sonda) | 23 | 46 |
| S35-ADTGT | 9K331 Tor (terrestre) | AGM-65D | nessuno | accesa (variante `_on`) | 13 | 26 |
| S35-ADTGT | FF 1135M Rezky (navale) | AGM-65D | nessuno | accesa (variante `_on`) | 4 | 8 |

- L'unico missile escluso e' l'AGM-65D (Maverick, `tactical`, `ad_detectable` fisso False: BI-6).
- S35 non cambia: ogni variante imposta da se' l'interruttore (`patch.object`), le `_on` lo avevano gia' acceso nella
  fotografia e le `_off` restano spente.
- S2, S6, S11, S16: 0 esclusioni; usano armi della tabella di test (`test:*`), che BI-8 (a) lascia fuori dal filtro.
- `S19-4/tor_forward_ifv_only` e' cambiata per L1 rivista: dal 2026-11-25 il Tor intercetta i colpi di `cas1`, che lancia
  dentro i 12 km ma non e' ancora rilevato (non e' un bersaglio immediato); con la BI quei colpi (Maverick) non sono
  comunque bersagli di una difesa terrestre.

## 4. Test che falliscono con la regola accesa (da adeguare nella Proposta di accensione)

| Test | Che cosa asserisce oggi | Perche' fallisce |
|---|---|---|
| `Test_Engagement_Resolver.TestAirDefenceTargetRule.test_switch_is_off_by_default` (`:4952`) | `BI_AD_TARGET_RULE is False` | il default cambia |
| `Test_Session_Scenarios_S19_Air_Defence.TestS19AdTargetRule.test_switch_off_the_tor_intercepts_mavericks` (`:340`) | a regola spenta il Tor ferma i Maverick (la run `off` usa il default, senza `patch`) | la run "spenta" e' accesa |
| `Test_Session_Scenarios_S19_Air_Defence.TestS19AirDefenceAllocation.test_rear_tor_intercepts_standoff_launches` (`:216`) | il Tor arretrato intercetta i Maverick lanciati fuori dai 12 km (L1) | i Maverick non sono piu' bersagli |
| `Test_Session_Scenarios_S19_Air_Defence.TestS19AirDefenceAllocation.test_in_s19_4_the_tor_intercepts_the_launcher_it_had_not_seen` (`:274`) | L1 rivista: il Tor intercetta i colpi di un lanciatore non ancora rilevato | come sopra |

Nota per la Proposta di accensione (non e' una decisione presa): gli ultimi due test sono gli **unici casi di scenario
con armi dei registri** in cui la L1 rivista lascia intercettare un Maverick. Accesa la BI, la L1 rivista resta esercitata
da S16 (armi `test:*`), dalle varianti `naval_maverick_off` di S35 (finche' l'interruttore BI esiste) e dai test
unitari. Se l'interruttore BI venisse poi eliminato, quei test (e le varianti `_off` di S35) andrebbero riscritti con
un'arma che la BI ammette (cruise o antinave) o tenuti con la regola spenta esplicitamente: la scelta spetta al piano.

## 5. Cosa non e' verificato

- Non rieseguita la cattura a regola spenta (v. §1).
- Le cause di dettaglio delle singole righe (es. quali A-10C sono abbattuti e quando) non sono state ricostruite: i
  numeri sono quelli del riepilogo `--summary`.
- Tempi misurati sulla VM a pieno carico (4 processi): non confrontabili con i ~17/~21 minuti delle verifiche
  sequenziali di `verifica.sh`.

## Dopo l'eliminazione dell'interruttore (2026-12-03)

Con `Proposta_BI_Pulizia_Interruttore.md` (pulizia `a9b0d30a`, merge `93d0967b`) `BI_AD_TARGET_RULE` non esiste piu'.
Le sonde di `Rapporti/Sonde_BI_Accensione/` non riproducono piu' lo stato spento. Documenti storici: per rieseguirli serve il codice di un commit fino a `1b1d8251` nel checkout principale (mai in un
git worktree).
