---
name: feedback-agente-remoto-e-sonde-parallele
description: "Agent con isolation \"remote\" qui ripiega IN SILENZIO su un agente locale in un git worktree (vietato); sonde e suite pesanti si parallelizzano per unita'/modulo sulla VM (2026-12-01)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: d0d9b932-e306-486c-9769-a70c6d43bb97
  modified: 2026-12-01T10:53:35.815Z
---

Il 2026-12-01 l'utente voleva la sonda BI fuori dalla VM osboxes: Agent con `isolation: "remote"` ha risposto "launched"
ma girava in locale (task_type `local_agent`) in `.claude/worktrees/agent-*` (worktree: vietato da AGENTS.md). Fermato,
worktree e branch `worktree-agent-*` rimossi. L'utente ha poi chiesto di usare "pienamente la CPU della VM".

**Why:** il ripiego non e' segnalato; un worktree esegue il codice sbagliato se PYTHONPATH punta al checkout principale.
**How to apply:** non usare `isolation: "remote"` in questo progetto; per non impegnare la macchina proporre il ProArt o
una sessione su claude.ai/code. Se uno strumento crea un worktree, fermarsi e controllare `git worktree list`.
Per sonde di cattura usare un processo per unita' di scenario (`multiprocessing` fork, script in
`Analysis/Document/Rapporti/Sonde_BI_Accensione/`): su osboxes cattura 1219 in ~10 min (collo di bottiglia S17 ~7 min)
e suite in ~12 min con 4 processi, contro ~17/~21 sequenziali. `verifica.sh` resta il riferimento per le verifiche
ufficiali (sequenziali, mai suite e confronto insieme). Vedi [[project-dev-environment]], [[project-worktree-pythonpath-test-gotcha]].
