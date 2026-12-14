# Bozza F5 — Blocco D: lavori chiusi, storia, note, costi

Data: 2026-12-14 · Redattore: `oc-writer` · Blocco D di 11 (piano OpenCode §4.10).
Fonti (sola lettura, `.claude/memory/`):
1. `project_block_get_recon_efficiency_removed.md`
2. `project_loggerclass_cwd_fix.md`
3. `project_test_air_route_manager_mismatches.md`
4. `project_region_unattributed_dead_code_removal.md`
5. `project_worktree_pythonpath_test_gotcha.md`
6. `project_analysis_symlink_decision.md`
7. `project_wiki_llm_simulation_merge.md`
8. `project_wiki_rete_multistrato_nota.md`
9. `project_f8c_comandi_blocchi.md`
10. `project_opencode_costi_misurati.md`

## 1. Voci per Registro_Decisioni.md (solo quelle ancora valide; se nessuna, dillo)

| Codice | Data | Decisione (una riga) | Fonte (file di memoria) | Note |
|---|---|---|---|---|
| D-OSS-2026-08-17 (proposto) | 2026-08-17 | Obsidian installato nativamente su ProArt P16 (Ubuntu/WSL2); `Analysis/` resta tracciato in git al suo percorso, nessun symlink e nessun untracking. | `project_analysis_symlink_decision.md:3,11,17` | Scelta "Option C"; scartate Option A (untrack + symlink, rischiava di cancellare `Analysis/` sulle altre macchine) e Option B (`\\wsl.localhost\`). L'installazione sulle altre macchine nella memoria e' "non fatta" al 2026-08-17 (`:19`). |
| D-WIKI-2026-08-20 (proposto) | 2026-08-20 | `WIKI_LLM_SIMULATION` e' unito in `Analysis/WIKI_LLM_SIMULATION/` dentro Warfare-Model, senza storia git del vecchio repo, con riorganizzazione incrementale successiva. | `project_wiki_llm_simulation_merge.md:11,14,17,19` | Commit `9f62e0bb`; repo GitHub `MakusIV/WIKI_LLM_SIMULATION` cancellato dall'utente. Conseguenza visibile in `Istruzioni_Orchestratore_LLM.md:94`. |
| D-WIKI-RETE-2026-11-08 (proposto) | 2026-11-08 | La ricerca generale sulla rete multistrato (logistica/militare) va nel wiki `WIKI_LLM_SIMULATION`, NON in una Proposta; non iniziare prima del via dell'utente. | `project_wiki_rete_multistrato_nota.md:3,8-10` | Gia' riflessa in `Stato_Progetto_DES.md:115` (§5 punto 5) e in `Istruzioni_Orchestratore_LLM.md:595-596`. |
| D-TEST-2026-08-20 (proposto) | 2026-08-20 | I 22 test di `GPT_TestModule` in `Test_Air_Route_Manager.py` non sono duplicati da eliminare: coprono casi limite voluti dell'algoritmo e non vanno toccati ne' giudicati duplicati. | `project_test_air_route_manager_mismatches.md:11,17,53` | Correzione dell'utente in una memoria altrimenti chiusa (fix `9460733c`, `:11`). Ambito limitato a quel file di test. |

## 2. Righe di copertura per F5_Copertura_Memoria.md

Una riga per ognuno dei 10 file, nell'ordine numerato sopra.

| File | Destinazione |
|---|---|
| `project_block_get_recon_efficiency_removed.md` | superato: lavoro chiuso il 2026-09-10 (rimosso `Block.get_recon_efficiency()` da `Block.py`, 4 test tolti e 1 asserzione aggiornata in `Test_Block.py`; suite 2311 OK riportata nella memoria, `:3,17,19`). Memoria conservata in git. |
| `project_loggerclass_cwd_fix.md` | superato: bug dei log risolto in commit `9a7342a1` (2026-08-25, `:10,13`); il resto (conflitto numpy/matplotlib e `mpl_toolkits/Axes3D` su osboxes) e' storia locale, `:18-26`. Ambiente VM osboxes e' gia' in `Istruzioni_Orchestratore_LLM.md:181` (§5). |
| `project_test_air_route_manager_mismatches.md` | superato: risolto in commit `9460733c` (2026-08-21), `Test_Air_Route_Manager.py` 48/48 (`:3,11`). Eccezione: la decisione di non toccare `GPT_TestModule` va in `Registro_Decisioni.md` (vedi §1). |
| `project_region_unattributed_dead_code_removal.md` | superato: diff di `Region.py` confermato come modifica dell'utente e committato in `74065590` (2026-09-10, `:3,11,13`). |
| `project_worktree_pythonpath_test_gotcha.md` | già in `AGENTS.md` (Regole tecniche vincolanti: «Mai lavorare in un git worktree») e `Istruzioni_Orchestratore_LLM.md:247-249` (§7) e `:605` (§15). La spiegazione tecnica (doppio import via `PYTHONPATH`) resta solo nella memoria in git. |
| `project_analysis_symlink_decision.md` | `Registro_Decisioni.md` (voce 2026-08-17, §1); il resto (installazione su altre macchine, problemi `libasound2t64` e primo avvio) e' storia, `:13-19`. |
| `project_wiki_llm_simulation_merge.md` | `Registro_Decisioni.md` (voce 2026-08-20, §1) e `Istruzioni_Orchestratore_LLM.md:94` (§3, percorso del wiki); dettagli della migrazione (commit `9f62e0bb`, cancellazione repo) storia. |
| `project_wiki_rete_multistrato_nota.md` | `Registro_Decisioni.md` (voce 2026-11-08, §1); gia' in `Stato_Progetto_DES.md:115` (§5 punto 5) e `Istruzioni_Orchestratore_LLM.md:595-596` (§14, pendenti). Il trattamento proposto (`:14-17`) e' «da confermare con l'utente», quindi non e' una decisione; la nota su `pymupdf4llm` (`:20`) e' superata (vedi §3). |
| `project_f8c_comandi_blocchi.md` | superato: F8c completa e chiusa il 2026-10-23 (`:20`), blocchi 1 e 3 nei merge `87aa7dea` e `398ae3ef`, fotografia a 986 in `3fb25089`; i testi dei comandi erano operativi per quella sessione. Memoria conservata in git. |
| `project_opencode_costi_misurati.md` | già in `Istruzioni_Orchestratore_LLM.md:358-373` (§9.4 costi), `:194-197` (§5, repo `ai-multimodel` e `scripts/prezzi_fornitori.py`) e `Rapporti/Costi_Deleghe.md`; `opencode.json` senza blocco `provider` verificato (`opencode.json:1-51`). Il resto (misure e prezzi del 2026-10-22/23, stato F8 di allora) e' storia, `:11-47`. |

## 3. Note del redattore

### Affermazioni non verificate o dubbie
- **Commit**: verificati con `git log -1` i commit `9a7342a1`, `9460733c`, `74065590`, `9f62e0bb`, `87aa7dea`, `398ae3ef`, `3fb25089`. Non ricontrollati `e593bc9a`, `c1182d8a`, `33698fb4`, `adcf5043`, `6c0b021e`, `80a1358` (file 10) ne' i conteggi test/suite riportati nelle memorie (2311, 2317, 2519, 4691, 4699, 986): sono dati storici, non rieseguiti.
- **File 1**: la memoria non cita un hash di commit per la rimozione di `Block.get_recon_efficiency()`; cita solo «full suite 2311 tests» (`project_block_get_recon_efficiency_removed.md:19`). Non verificato nel codice attuale che il metodo sia tuttora assente.
- **File 2**: versioni dei pacchetti su osboxes (`numpy 2.2.6`, `matplotlib 3.10.9`, `contourpy 1.3.2`, `:21`) e durata di `Test_Air_Route_Manager` (~4,5 min, `:21`) non verificate oggi; sono note locali a una macchina.
- **File 3**: i 52 test e il risultato 36/15/1 (`:20`) sono la fotografia del 2026-08-20, prima del fix `9460733c`; non verificato lo stato attuale del file di test.
- **File 6**: installazione di Obsidian 1.13.7 (`:11`) e comandi apt (`:14`) non verificati sulla ProArt di oggi; la memoria dice esplicitamente che solo ProArt P16 ha Obsidian al 2026-08-17 (`:19`), ma non c'e' traccia in `Istruzioni_Orchestratore_LLM.md` se sia stato installato altrove in seguito.
- **File 8**: i nomi della letteratura proposti (Kivela 2014, Wood 1993, Warden, CARVER, `:15`) sono marcati `[I, nomi non verificati]` nella memoria stessa; non verificati. Il trattamento del materiale (`:14-17`) e' una «proposta del principale, da confermare con l'utente», non una decisione presa.
- **File 9**: le righe citate di `Proposta_F8_Sessione_Campagna.md` erano «valide al 2026-10-22» (`:14`) e non sono state ricontrollate; i costi dichiarati (0,17 $; 0,4785 $; `:17-20`) sono storici.
- **File 10**: prezzi, riserve delle chiavi e misure dei costi (`:11-47`) sono del 2026-10-22/23 e non riverificati; la memoria stessa avverte che i prezzi cambiano di giorno in giorno (`:32`). La stima «~0,01-0,03 $ per passo» (`:50`) e' dichiarata non misurata.

### Contraddizioni con lo stato reale (segnalate, non risolte)
- **Macchine**: i file 2 e 6 parlano di «VM/Notebook/ProArt P16» (`project_loggerclass_cwd_fix.md:16,19,23`; `project_analysis_symlink_decision.md:11,19`) e il file 2 dubitava che `osboxes` fosse la VM documentata (`:19`). Oggi `Istruzioni_Orchestratore_LLM.md:176-182` (§5) elenca **ProArt P16, VM osboxes, Game_PC** (nessun Notebook) e identifica osboxes come VM con `python3` di sistema e niente `venv/`/`.direnv/`. Le voci su Notebook sono da considerare superate dall'elenco attuale, non da correggere qui.
- **`pymupdf4llm`**: `project_wiki_rete_multistrato_nota.md:20` lo dice «NON ancora in `requirements.txt` (aggiungere...)»; oggi `requirements.txt:11` contiene `pymupdf4llm`. Voce superata.
- **F8-R e accesso al web**: `project_opencode_costi_misurati.md:46` e `project_f8c_comandi_blocchi.md:20` dicono F8-R rinviata perche' nessun agente OpenCode ha il web; oggi `AGENTS.md` (tabella agenti) e `Istruzioni_Orchestratore_LLM.md:142,321,354` prevedono `oc-researcher` come unico agente con accesso al web. Non risolto qui: e' evoluzione successiva, da tenere presente se F8-R viene ripresa.
- **Stato F8**: `project_f8c_comandi_blocchi.md:20` dice «Restano solo F8-R e F9» e `project_opencode_costi_misurati.md:46` elenca F8c da fare; nella storia git F8c e' chiusa (`398ae3ef`, `3fb25089`, 2026-10-23). Il piano corrente (Istruzioni §14) non menziona F8-R fra i pendenti.
- **Suite nei documenti di stato**: `Istruzioni_Orchestratore_LLM.md:118` riporta 4993 test, `Stato_Progetto_DES.md:17` riporta 4981 (con aggiornamento a 4987 a `:43`); differenza non legata a questa memoria, segnalata perche' tocca i conteggi storici citati nei file.
- **Test `GPT_TestModule`**: la decisione dell'utente del 2026-08-20 di non toccarlo e' in una memoria marcata «RESOLVED»; non verificato se i 22 test esistano ancora con lo stesso contenuto.
