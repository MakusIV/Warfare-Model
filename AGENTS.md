# Warfare-Model — regole comuni a tutti gli agenti

Valgono per **ogni** agente che lavora in questo repo: Claude Code (che le importa da `CLAUDE.md`) e
OpenCode con qualunque modello, cloud o locale. Scrivi in italiano; commenti e docstring nello stile e
nella lingua del codice circostante.

## Il progetto
- Scopo: gestore di campagna dinamica per simulatori di volo da PC, primo fra tutti DCS World (Eagle Dynamics). Uso
  ludico; modello volutamente semplificato, con stime dichiarate e nessuna taratura su dati reali: non adatto a un uso
  professionale. I nomi di aerei, armi e sistemi sono quelli dei moduli del simulatore.
- Codice Python in `Code/Dynamic_War_Manager/Source/` (motore DES di sessioni virtuali, registri d'arma e
  asset, logica tattica/strategica, pianificatori); test in `Code/Dynamic_War_Manager/Source/Test/`.
- Documenti in `Analysis/Document/`: i piani di intervento sono i file `Proposta_*.md`.
- Repo pubblico su GitHub, usato da piu' macchine (ProArt P16, VM osboxes) sincronizzate con git.
- **Orchestratore** (sessione principale che dialoga con l'utente, delega e verifica): con qualunque harness e modello,
  oggi l'agente OpenCode `oc-orchestratore` (`oc` nel repo lo apre di default) oppure una sessione Claude Code. Prima di
  riprendere la gestione legge `Analysis/Document/Istruzioni_Orchestratore_LLM.md` (struttura del progetto, ciclo di
  lavoro, agenti, stato e prossime attivita'). Gli agenti esecutori non ne hanno bisogno: per loro valgono queste regole.

## Verifiche: sempre con `tools/ai/verifica.sh`
Suite completa e confronto con la "fotografia" girano in background, **mai in parallelo tra loro**
(suite ~10 minuti e confronto ~9 sul ProArt; sulla VM osboxes suite ~21 e confronto ~17). `start` avvia e
ritorna subito; `wait <secondi>` attende la fine fino a quel limite e stampa l'`ESITO`:
```
bash tools/ai/verifica.sh suite start        bash tools/ai/verifica.sh suite wait 3600
bash tools/ai/verifica.sh confronto start    bash tools/ai/verifica.sh confronto wait 3600
```
**Una sola chiamata `wait 3600` per lavoro, con il parametro `timeout` dello strumento bash a `3900000`**: ogni
chiamata rimanda al modello tutto il contesto, quindi niente `wait` brevi ripetuti. Se lo strumento sposta comunque
il comando in background, non rilanciarlo e non controllarlo: aspetta la notifica. Con OpenCode 1.x (VM osboxes,
limite di 10 minuti): `wait 540` con `timeout` `600000`, ripetuto finche' compare `ESITO`.
Lo script sceglie da solo l'interprete Python della macchina. Un solo file di test, dalla root del repo:
`<python> -m unittest Code.Dynamic_War_Manager.Source.Test.Test_<Nome>` (`<python>` = quello che
`verifica.sh` stampa nell'esito). Riporta i numeri letti dall'ESITO (`Ran N tests`, `OK`/`FAILED`), mai
stimati. **Non installare mai una fotografia nuova** (`Test/baseline/scenario_baseline.json`).
L'ESITO del confronto mostra solo il riepilogo (righe accorciate): l'elenco completo delle esecuzioni
identiche/cambiate/nuove e' in `.ai-run/confronto.log` (cercalo con `grep -E '^(CHANGED|NEW)'`).

## Regole tecniche vincolanti
- **Mai lavorare in un git worktree**: import assoluti + PYTHONPATH fanno eseguire ai test il codice del
  checkout principale, con esiti falsi. Lavora nel checkout principale.
- Import sempre con il percorso completo: `from Code.Dynamic_War_Manager.Source.X.Y import Z`.
- **Determinismo**: nel motore DES solo l'RNG di sessione (`Utility/Session_Rng.py`), mai il modulo
  `random` globale; non cambiare l'ordine delle estrazioni se il piano non lo dice.
- Ogni regola nuova del motore sta dietro un interruttore il cui default riproduce il comportamento
  precedente.
- **Core indifferente al simulatore**: il codice del core non dipende dall'adapter DCS (cancellando
  l'adapter la campagna deve girare con sole sessioni sintetiche).
- **Mai spacciare valori inventati per dati tarati**: ogni costante stimata e' dichiarata come stima, nel
  codice (commento) e nel rapporto.
- Test: le classi base condivise NON ereditano da `unittest.TestCase`; il logger si mocka come negli altri
  `Test_*.py`, es. `patch("Code.Dynamic_War_Manager.Source.Asset.XXX.logger", MagicMock())`.

## Proprieta' dei file (chi puo' scrivere cosa)
| File | Scrive | Gli altri agenti |
|---|---|---|
| `.claude/` (memoria di Claude, agenti, hook), `CLAUDE.md` | solo Claude Code con modello Claude | leggono solo se il compito lo cita |
| `AGENTS.md`, `.opencode/` (agenti, comandi, `livelli/`), `opencode.json`, `.githooks/`, `tools/ai/` | l'utente (o Claude su sua richiesta) | sola lettura |
| Stato: `Analysis/Document/Stato_Progetto_DES.md`, `Istruzioni_Orchestratore_LLM.md` (§14 e aggiornamenti), `F4_Differenze_Scenari.md`, `Piano_Implementazione_Missione.md`, `Rapporti/Costi_Deleghe.md`, `Rapporti/*_Esecuzioni_*.md` | l'orchestratore, dopo aver verificato il lavoro | sola lettura |
| `Analysis/Document/Registro_Decisioni.md` | l'orchestratore, dopo ogni decisione dell'utente in sessione (con data e codice, es. `Q-S34C-4`) | sola lettura: e' lo storico delle decisioni |
| `Analysis/Document/Proposta_*.md` | l'agente che pianifica (`oc-planner`) | sola lettura: e' il contratto |
| `Analysis/Document/Rapporti/` | ogni agente il proprio file: `Rapporto_*` (esecutori), `QA_*` (`oc-qa`), `Revisione_*` (`oc-reviewer`), `Diagnosi_*` (`oc-debugger`) | — |
| `Analysis/WIKI_LLM_SIMULATION/RAW/` | l'utente (materiale fuori da git) | gli agenti OpenCode non lo leggono (negato in `opencode.json`) |
| `Analysis/Document/Bozze/` | `oc-writer` (bozze, poi integrate dall'orchestratore); `Bozze/Ricerca_*_oc-researcher.md` solo `oc-researcher` (ricerche di dati sul web) | — |
| `Analysis/Document/Manuale_Motore_DES/` | da decidere con l'utente (niente agenti Claude in questo progetto) | sola lettura |
| codice e test | l'esecutore, **solo sul proprio branch** | — |

## Agenti OpenCode del progetto (`.opencode/agents/`)
I modelli non stanno nei file degli agenti: li assegna il **livello** scelto al lancio, `oc` (= `oc --livello go`,
abbonamento OpenCode Go) oppure `oc --livello or` (crediti OpenRouter), dai file `.opencode/livelli/<livello>.json`.
`oc-helper` ha il modello fisso su Game_PC. Le alternative si provano con `oc run --agent <agente> -m <modello>`
(anche con `--command`: `-m` prevale); i modelli ammessi sono in `ai-multimodel/opencode/livelli/ammessi.txt` piu'
`.opencode/livelli/ammessi.txt` del progetto. Le famiglie si alternano: con il developer GLM, revisore Qwen e QA DeepSeek;
con il developer DeepSeek, revisore e QA GLM.

| Agente | `oc` (Go) | `oc --livello or` | Scrive | Committa | Comando |
|---|---|---|---|---|---|
| `oc-orchestratore` (primary, predefinito) | GLM-5.3 low | GLM-5.3 low | documenti di stato (tabella sopra) | si', solo documenti fuori da `ai/*`; merge dopo conferma dell'utente | `oc` nel repo |
| `oc-explorer` | DeepSeek V4.1 Flash low | V4.1 Flash low | niente | no | `/esplora <domanda>` |
| `oc-planner` | Qwen4 Max high | DeepSeek V4 Pro 0813 high | solo `Proposta_*.md` | no | `/piano <richiesta>` |
| `oc-developer` | GLM-5.3 high | DeepSeek V4 Pro 0813 high | codice, test, rapporto | si', solo `ai/*` | `/esegui <Proposta>` |
| `oc-qa` | DeepSeek V4 Pro high | GLM-5.3 high | solo `QA_*.md` | no | `/qa <branch> <Proposta>` |
| `oc-reviewer` | Qwen4 Max high | GLM-5.3 high | solo `Revisione_*.md` | no | `/rivedi <branch> <Proposta>` |
| `oc-debugger` | DeepSeek V4 Pro high | V4 Pro 0813 high | solo `Diagnosi_*.md` | no | `/diagnosi <sintomo>` |
| `oc-writer` | DeepSeek V4.1 Flash high | V4.1 Flash high | bozze e documenti `.md` non riservati, rapporto | si', solo `ai/*` | `/bozza <tema>` |
| `oc-researcher` | DeepSeek V4.1 Flash high (alternative solo su dati pubblici: gratuiti di Zen in `.opencode/livelli/ammessi.txt`) | V4.1 Flash high | solo `Bozze/Ricerca_*_oc-researcher.md`; unico agente con accesso al web | no | `/ricerca <tema e compito>` |
| `oc-helper` | Qwen3.8 27B locale (Game_PC; non disponibile durante una conversione pdf2md: 503 "Pc_GAME occupato") | idem | su conferma | no | — |

Alternative dell'orchestratore (provate il 2026-12-07, piano §4.8): GPT-6 Luna low (`-m opencode-go/gpt-6-luna#low`),
poi Hy4 con riserva; MiniMax M3 escluso. Alternative da provare (pilota F4, `ai-multimodel/docs/Piano_OpenCode_Harness.md`
§3.3): planner GLM-5.4 (piani difficili), MiniMax M4; developer MiMo-V2.6-Pro, MiniMax M4; reviewer GLM-5.3; explorer
GLM-5.3-Flash, MiMo-V2.6-Flash.
Solo l'orchestratore lancia sotto-agenti (gli altri agenti hanno `task` negato); ogni lancio chiede conferma, tranne
`oc-explorer`. L'agente globale `oc-ui-developer` e' disattivato in questo progetto (`opencode.json`).

Lo stato del progetto (decisioni, avanzamento, documenti di stato) lo aggiorna **solo l'orchestratore**, dopo aver
verificato il lavoro: un agente esecutore non scrive mai "fatto/approvato" altrove che nel proprio rapporto. La memoria
di Claude (`.claude/memory/`) la scrive solo Claude Code con modello Claude; gli altri la leggono.

## Agenti esecutori non-Claude (OpenCode): flusso obbligatorio
1. Lavori sul branch `ai/oc-<tema>` gia' creato dall'orchestratore. Controlla con
   `git branch --show-current`; se sei su un altro branch, fermati e dillo.
2. Segui il piano `Proposta_*.md` indicato nel compito. Non prendere decisioni di design che il piano non
   prende. Se il codice reale non corrisponde al piano (funzione inesistente, firma diversa, test che
   falliscono per una ragione non spiegata, confronto diverso dall'atteso), **fermati e riferisci** cosa
   hai trovato, dove, e le alternative che vedi.
3. Scelte minori non coperte dal piano (nomi locali, struttura interna di un test) sono tue: elencale.
4. Esegui suite e confronto con `tools/ai/verifica.sh`.
5. Scrivi `Analysis/Document/Rapporti/Rapporto_<tema>_<agente>.md` seguendo `Rapporti/TEMPLATE.md`.
6. Committa codice, test e rapporto sul tuo branch. Il trailer `AI-Agent:` lo aggiunge l'hook
   `commit-msg`; non scriverlo tu.

Comandi bash per gli agenti OpenCode: sono consentiti solo quelli elencati nel proprio agente, **tutti gli altri
sono vietati** (ricevi l'errore "a rule which prevents you..."): ripiega su un comando consentito invece di fermarti.
Usa comandi semplici, uno per volta (`grep`, `rg`, `git log -1 <hash>`, `git show`, `cat`, `sed -n`, `ls`, `wc`,
`bash tools/ai/verifica.sh ...`), niente cicli `for`/`while` o pipeline complesse.

Vietato agli esecutori: `git push`, `git stash`, `git reset --hard`, `git checkout`/`switch` di altri
branch, `git config`, installare pacchetti, modificare i file riservati sopra (un hook git rifiuta il
commit), dichiarare test eseguiti che non hai eseguito.
