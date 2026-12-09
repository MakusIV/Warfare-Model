# VA — esecuzioni cambiate con l'interruttore acceso (sonda per la decisione di accensione)

> **Nota storica (2026-12-09)**: dal 2026-12-09 l'interruttore `VA_ENGAGEMENT_ALTITUDE_BAND` è eliminato
> (`Proposta_VA_Pulizia.md`, merge `82e1d6a2` nel branch di lavoro); la regola VA è sempre attiva e lo stato
> spento non è più riproducibile. La sonda è rieseguibile solo sul codice fino a `1427a60e` (nel checkout
> principale, mai in un git worktree).

Data: 2026-12-03. Autore: `des-planner` (sonda per `Proposta_VA_Accensione.md`). Codice `9dde900d` (branch
`analysis/dce-dcs-persistence`; codice identico a `a9b0d30a`), interruttore `Engagement_Resolver.VA_ENGAGEMENT_ALTITUDE_BAND`
SPENTO nel codice e acceso solo in memoria dalla sonda; fotografia installata da **1203** esecuzioni (`402da00b`, dopo
la pulizia della BI). Macchina: VM osboxes, Python 3.10.12, 4 processi.
Piano di riferimento: `Proposta_Allineamento_Volumi_DES_Pianificatore.md` (decisioni VA-1..VA-8, VA-2.1, VA-8r; §4.3
punto 1: "sonda di accensione V-3 ... atteso: nessuna esecuzione cambiata"). Script: `Sonde_VA_Accensione/` (LEGGIMI).
Uscite (fuori da git): `.ai-run/va/va_capture_on.json(.rows.json)`, `va_compare_on.log`, `va_capture_onplain.json`,
`va_compare_onplain.log`, `va_suite_on.log`.

## 1. Esito in breve

**Accendendo la regola VA nessuna delle 1203 esecuzioni della fotografia cambia.** La regola agisce solo nelle 16
esecuzioni `_on` di S34-BAND, che la accendono gia' da sole (e quindi sono gia' fotografate cosi'). E' l'esito previsto
nel novembre dal piano VA (sonde V-1/V-2 su 1009 esecuzioni); oggi e' misurato direttamente sulle 1203.

| Verifica | Misurato |
|---|---|
| Cattura con la regola accesa e le spie (`on`) | 1203 esecuzioni, 0 errori (509 s su 4 processi) |
| Confronto con la fotografia | **`compared 1203 runs: IDENTICAL`** (0 CHANGED, 0 NEW, 0 MISSING) |
| Cattura con la regola accesa senza spie (`onplain`) | 1203 esecuzioni, 0 errori (516 s); confronto con la fotografia `IDENTICAL`; confronto con la cattura `on`: `IDENTICAL` (le spie non alterano nulla) |
| Unita' in cui la regola e' "in gioco" (fire control dei registri, tratti presenti) | 16 su 64, 300 esecuzioni (elenco in §3) |
| Suite con la regola accesa in memoria | **`Ran 4981 tests`, skipped=7, 0 falliti** (708 s su 4 processi, §4) |

## 2. Che cosa fa la regola, e perche' qui non cambia niente

Con la regola accesa succedono tre cose (piano VA, §2.4-§2.6):

1. la scelta dell'arma (fire control dei registri) usa la quota di tiratore e bersaglio **nell'istante della
   decisione**, presa dalle rotte, invece della quota di partenza dell'asset;
2. un'arma contraerea spara solo quando il bersaglio e' **dentro la portata e dentro la fascia di quota** dell'arma
   (per esempio il 9M33 dell'Osa: 10 km, fra 25 e 5000 m sopra il sito), valutato nel tempo lungo le rotte;
3. se all'istante della decisione il bersaglio e' fuori fascia ma ci entrera' piu' tardi, la decisione si **rinvia**
   invece di rinunciare.

Nella fotografia gli aerei degli scenari con le armi dei registri volano alla quota di partenza (la sonda V-0 del
novembre misurava la quota al lancio entro 1 m da quella di partenza; oggi la sonda misura direttamente le scelte),
quindi le tre cose danno lo stesso risultato di oggi: la sonda conta le volte in cui la regola era in gioco e quelle in
cui ha cambiato qualcosa.

| Grandezza (fuori da S34-BAND) | In gioco | Diversa da oggi |
|---|---|---|
| Scelte della fire control contro aerei con le quote dell'istante | 1877 | **0** |
| Scelte della fire control contro la superficie con le quote dell'istante (conta per le bombe: quota di sgancio) | 2343 | **0** |
| Istanti d'ingresso nel volume d'ingaggio con la fascia o il tetto (`_range_entry`) | 1805 | **0** (nessun candidato esaurito, nessun tiro rimandato) |
| Tentativi di rinvio (all'istante nessuna arma adatta, quote note) | 837 | **0** rinvii, 0 scelte immediate |

In S34-BAND (solo varianti `_on`, gia' accese nella fotografia): 113 scelte contro aerei e 104 contro la superficie
diverse dalla quota di partenza (l'A-10C sale o scende; per le bombe Mk-82 cambia la quota di sgancio), 16 ingressi
nel volume annullati dalla fascia (`climb_on`: l'A-10C a 6000 m non e' mai nella fascia dell'Osa), 15 rinvii
(`late_descend_on`: decisione a 6000 m, tiro dopo la discesa). Sono gli effetti per cui S34 e' stato scritto.

## 3. Dove la regola e' in gioco

Unita' con la fire control dei registri e i tratti delle rotte (le sole in cui la regola puo' agire):

| Unita' | Esecuzioni | Note |
|---|---|---|
| S19, S19AD, S21R, S31-VISUAL, S32-DWELL, S33-PASSES, S35-ADTGT | 4, 24, 6, 20, 20, 10, 16 | difese contraeree dei registri contro aerei che, negli istanti delle decisioni, sono alla quota di partenza |
| S28-CLASS, S28-ROE, S28-ZONE | 24, 20, 8 | regole di bersaglio della missione |
| S36-GRAZE, S36-CUT, S36-PASSES, S36-FAMILIES, S36-BAND | 16, 8, 16, 28, 48 | permanenza breve (i bersagli sono in `weapon_hold`, nessuna salva per costruzione) |
| S34-BAND | 32 (16 `_on`) | lo scenario della regola: le varianti fissano l'interruttore da se' |

Le altre 48 unita' (903 esecuzioni) usano la **fire control di test** (`Test/Scenario_Fixtures.make_fire_control`,
armi `test:*`), oppure non chiamano mai la fire control dei registri con quote note (es. S29-AREA, fuoco su posizione):
la fire control di test non dichiara la keyword `altitudes` e le sue armi non hanno portata ne' fascia, quindi la regola
non la tocca in nessun caso (v. `Proposta_VA_Accensione.md` §1.5, il "prerequisito" delle armi di test).

## 4. Test con la regola accesa in memoria

`Sonde_VA_Accensione/suite_va_on_par.py 4 on`: **`Ran 4981 tests`, skipped=7, falliti=0** (stesso conteggio della
suite di riferimento, `Ran 4981`, `OK (skipped=7)` del 2026-12-03).

Nessun test dipende dal default spento: i test unitari della regola (`Test_Engagement_Resolver.TestEngagementAltitude`,
14 test) e le 8 varianti di S34-BAND fissano lo stato da se' (`patch.object`), e negli altri scenari con la fire
control dei registri la regola non cambia nulla (§2). Conseguenza: oggi **nessun test e nessuna esecuzione della
fotografia si accorgerebbe** se il default tornasse spento per errore; la Proposta di accensione propone per questo un
test della costante (`test_switch_is_on_by_default`, come quello che aveva la BI; decisione Q-VA-3).

## 5. Cosa non e' verificato

- La suite e il confronto **sequenziali** con `tools/ai/verifica.sh` (la sonda usa 4 processi; la cattura per unita' e'
  equivalente, v. `Sonde_VA_Accensione/LEGGIMI.md`).
- Il comportamento in una campagna con rotte a quota variabile (decolli, salite, discese d'attacco): e' li' che la
  regola cambiera' gli esiti, ma nessuno scenario della fotografia lo contiene fuori da S34-BAND.
- Il tempo di calcolo in piu' a regola accesa: le due catture (509 e 516 s) non sono confrontabili con quella a regola
  spenta (non rieseguita qui; la VM e' a pieno carico con 4 processi).
