---
name: feedback-model-effort-delegation
description: "Regola modelli/sforzi: dal 2026-10-18 principale Sonnet high, des-planner Opus high = piano, esecuzione a scelta des-developer Sonnet high oppure (dal 2026-10-19) oc-developer OpenCode; come proporre le deleghe"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 4b5fdb17-4e5b-46ee-ad95-08f076180fc8
  modified: 2026-11-07T11:09:15.313Z
---

**Deroga dal 2026-12-03:** subagenti su Opus 5.5, v. [[feedback-subagenti-opus-safeguards]].

## Schema in vigore dal 2026-10-18 (deciso dall'utente per ridurre il consumo di token)
- **Principale: Sonnet high**, impostato in `.claude/settings.json` del progetto (`model`, `effortLevel`),
  condiviso via git su tutte le macchine (osboxes compresa). Dialoga con l'utente, delega, verifica
  (suite + `--compare` contro l'esito ATTESO dal piano), committa.
- **Analisi, valutazione, piano di intervento → `des-planner` (Opus high)**, scrive solo in
  `Analysis/Document/Proposta_*.md` con struttura fissa (problema, alternative, decisioni aperte, piano con
  file/funzioni, effetti, vincoli RNG/interruttori/nomi della fotografia, test, esito atteso del confronto).
  L'utente legge il documento direttamente.
- **Esecuzione del piano → `des-developer` (Sonnet high)**: segue il piano, si FERMA e riferisce se il
  codice non torna; fa girare suite e confronto mentre lavora.
- **Nessun agente di test separato di norma**: la verifica indipendente e' del principale. Solo con molte
  esecuzioni cambiate (es. le 165 dell'uscita di scena G4) l'analisi delle differenze va a `des-planner`.
- **Riserva Opus high** (`des-developer` con override o `des-planner`) per bug difficili/causa ignota.
- Restano: manuale → `des-manual-writer` Sonnet high; ricerche → `Explore`; ingestione documenti lunghi →
  Sonnet medium.

**Why:** il principale porta tutto il contesto della sessione ed e' il consumo maggiore; il giudizio di
design si concentra nel piano scritto da Opus, che e' anche il passaggio di consegne verso Sonnet.

## Tabella dei ruoli (dal 2026-10-21, decisa dall'utente; dettagli in ai-multimodel/docs/Valutazione_Ruoli_DeepSeek.md §5)
Primario / alternativa 1 / alternativa 2. Modelli Claude SOLO nel Pro (mai Opus/Sonnet via OpenRouter);
DeepSeek e GLM sempre con effort high (`variant: high`). Smistamento e giudizio restano al principale + conferma utente.
- regista: principale Sonnet high (Pro)
- planner-difficult: des-planner Opus high / oc-planner GLM 5.3 / oc-planner V4 Pro
- planner-normal: des-planner con Sonnet high (deroga di modello da proporre) / oc-planner V4 Pro / oc-planner GLM 5.3
- developer-difficult (RNG, interruttori, zone grigie): des-developer Sonnet high / oc-developer V4 Pro / oc-developer GLM 5.3
- developer-normal (piano preciso, basso rischio): oc-developer V4 Pro / V4.1 Flash (PROVATO U4a su piano a testi esatti: identico al piano, 0,019 $ vs 0,12 $ di V4 Pro; per piani con codice ancora da provare) / GLM 5.3-flash
- reviewer (+qa): oc-reviewer GLM 5.3 (famiglia diversa dall'esecutore) / V4 Pro se l'esecutore era GLM / Opus nel Pro solo diff critici
- debugger: oc-debugger V4 Pro (sola lettura, Diagnosi_*.md) / GLM 5.3 / escalation Opus high nel Pro
- writer: des-manual-writer Sonnet high per il manuale / oc-writer V4.1 Flash (bozze in Analysis/Document/Bozze/) / oc-helper locale
- simple-worker: oc-helper locale / V4.1 Flash (Game_PC spento) / Haiku 5.5 via OpenRouter
- ui-developer: agente globale oc-ui-developer GLM 5.3 (DISATTIVATO in questo progetto)
- tester = verifica.sh + developer; qa = oc-reviewer; nessun resolver automatico (U7 rimandata)
Prove U4 (2026-10-21, ai-multimodel/registro_pilota.md): 4/4 riuscite, ~0,35 $. oc-debugger V4 Pro: diagnosi esatta ma 0,26 $
(evitare la suite completa se basta il test singolo); oc-writer V4.1 Flash: 16/16 riferimenti esatti, 0,044 $; Haiku 5.5 in oc-helper: ok.
In `oc run` i comandi fuori elenco devono essere `deny` (un `ask` rifiutato interrompe la sessione): gia' cosi' negli agenti.
Comandi OpenCode: `/piano`, `/esegui`, `/rivedi`, `/diagnosi`, `/bozza` (TUI) o `oc run --command <nome> ...`;
i comandi usano SEMPRE il modello predefinito dell'agente (`-m` ignorato con --command, verificato 2026-10-21);
modello alternativo: `oc run --agent <agente> -m openrouter/<id> "<compito>"`. Proposta sempre in una riga "compito -> agente, modello, motivo".

## Aggiornamento 2026-10-22 (costi reali, v. [[project-opencode-costi-misurati]])
- planner/developer/debugger OpenCode usano **V4 Pro 0813** con fornitore fissato (`order` Baidu in `opencode.json`); `steps` developer 180;
  suite/confronto li lancia la sessione principale in background (non l'esecutore); piani grandi a blocchi con sessione nuova; stima di costo
  per passo ~0,0013 $ con Baidu (0,03 $ con un fornitore caro). Pro Claude al 93% (7d): esecuzione e revisione su OpenCode.

## Corsia OpenCode (dal 2026-10-19, protocollo in AGENTS.md/CLAUDE.md)
- **Opzione in piu', non sostitutiva**: per eseguire un piano gia' approvato si sceglie OGNI VOLTA tra
  `des-developer` (Claude, come oggi) e `oc-developer` (OpenCode, `openrouter/deepseek/deepseek-v4-pro`,
  costo in $ OpenRouter, nessun consumo del piano Pro). Compiti meccanici: `oc-helper` (locale su Game_PC,
  richiede `attiva_llm`). Seconda opinione su un diff: `oc-reviewer` (`openrouter/z-ai/glm-5.3`).
- Proposta all'utente nella solita riga "compito -> agente, modello, motivo", attendere conferma.
- Criterio indicativo: piano dettagliato e a basso rischio -> `oc-developer`; piano con zone grigie, molte
  esecuzioni cambiate attese o codice delicato (RNG, interruttori) -> `des-developer`.
- Il principale prepara il branch `ai/oc-<tema>`, l'utente lancia `oc`; il principale verifica rapporto,
  diff, suite e confronto (`tools/ai/verifica.sh`) prima del merge. Solo il principale scrive la memoria.
- **Pilota 2026-10-19 RIUSCITO** (`Proposta_Pulizia_Incongruenze_Doc.md`, manuale §9.6 voci 14-18, commit `d1686b28`):
  oc-developer in 22 min, modifiche identiche al piano carattere per carattere, suite 4490 OK e 970 identiche
  (rieseguite dal principale), costo 0,12 $ OpenRouter. Il rapporto era veritiero ma TACEVA un intoppo superato
  (verifica.sh uccisa dallo strumento bash di OpenCode, poi corretto con setsid): nel verificare, guardare anche
  il log della sessione OpenCode (`.ai-run/pilota_oc.log` o `oc export`), non solo il rapporto.
- Piano per oc-developer = stile des-planner ma con testi/firme ESATTI dove possibile: piu' il piano e' preciso,
  meno l'esecutore decide e piu' e' facile verificarlo.

## Regola precedente (2026-10-08, superata dallo schema sopra salvo le regole di conferma)

Modello principale: **Opus 5.5, sforzo high** (deciso dall'utente 2026-10-08). Decide con l'utente, orchestra i sub-agenti e verifica prima del commit.

Assegnazione per tipo di attività:
- Decisioni di design, analisi, revisione piani → principale (Opus high), insieme all'utente
- Implementazione con criteri già decisi (fasi F4b, F4c…) → `des-developer`, Opus medium
- Modifiche meccaniche/ripetitive (rinomine, test a schema fisso, inserimento dati armi DCS) → sub-agente Sonnet medium
- Manuale DES / doc Markdown+Mermaid → `des-manual-writer`, Sonnet high
- Ricerche nel codice → `Explore`, Haiku o Sonnet low
- Ingestione documenti lunghi (PDF, doc DCS) → sub-agente Sonnet medium
- Bug difficili/causa ignota → principale o `des-developer`, Opus high

**Why:** l'utente vuole che il principale lo aiuti a decidere l'uso di modelli e sforzi adeguati; il risparmio viene dal delegare l'esecuzione, non dall'abbassare il principale.

**How to apply:** prima di delegare, proporre in una riga "compito → agente, modello, sforzo, motivo" e attendere conferma; se una scelta si ripete senza obiezioni diventa regola e non si chiede più. Le verifiche pre-commit restano sempre al principale (v. [[feedback-parallel-agents-verification]]).

**Deroghe (2026-10-17):** ogni scostamento dallo sforzo/modello della regola o del frontmatter dell'agente (es.
`des-developer` a effort high invece di medium) va proposto in una riga DEDICATA con il motivo e confermato
dall'utente; mai inserito nella descrizione di un'opzione di una domanda su altro, mai esteso da un passo al
successivo (G4a -> G4b) senza chiedere. Una nota di memoria che dice "proposta Opus high" riguarda l'analisi del
principale, non l'implementazione delegata. Origine: G4a e G4b lanciati a effort high senza conferma esplicita.

## Decisione 2026-11-07 (sessione ProArt): orchestratore resta Sonnet 5.5 high; verifiche delicate a un agente Opus 5.5 high
- L'utente ha valutato Opus 5.5 medium come orchestratore (costo stimato +25..50% per token mix, beneficio non misurato) e ha scelto di
  **restare su Sonnet high**. Per le considerazioni che richiedono **disciplina di verifica** (confronto di una raccomandazione con la
  regola dichiarata dall'utente, affermazioni sul codice da controllare, rilettura incrociata di una Proposta prima dell'esecutore) il
  principale deve essere piu' cauto e **delegare a un agente Opus 5.5 high** (des-planner con model opus, effort high), non decidere da solo.
- **Why:** errori del principale nella sessione 2026-11-07, quasi tutti di processo: FP-3 raccomandata (b) per compatibilita' con la
  fotografia invece che per fedelta' alla regola dell'utente; "il DES ignora la quota" senza aver trovato il filtro statico in
  `Fire_Control.in_altitude_envelope`; semi-ellissoide proposta senza aver verificato la sottostima a media quota; glossario scritto a memoria.
- **How to apply:** prima di raccomandare un'opzione, riscriverne l'effetto rispetto alla regola dell'utente; mai riportare come fatto
  un'affermazione sul codice non letta; per verifiche incrociate e riletture di Proposte lanciare l'agente Opus high (richiesta esplicita
  dell'utente, quindi niente ulteriore conferma sul modello/sforzo) e dichiarare nel riepilogo cosa e' stato verificato da chi.
