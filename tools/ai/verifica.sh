#!/usr/bin/env bash
# Suite completa e confronto con la fotografia, eseguiti in background con esito leggibile a richiesta.
# Il lavoro gira in un processo proprio (nohup + setsid): sopravvive alla chiusura del terminale o dello
# strumento bash dell'agente, e nessun limite di tempo dello strumento lo interrompe.
#
# Uso: bash tools/ai/verifica.sh <lavoro> <azione> [secondi]
#   <lavoro>   suite       suite completa (unittest, ~10 minuti sul ProArt, ~21 sulla VM osboxes)
#              confronto   esecuzioni di scenario confrontate con la fotografia installata (~9 minuti sul
#                          ProArt, 517 s il 2026-12-06; ~17 sulla VM); salva la cattura in
#                          .ai-run/confronto_capture.json e NON installa mai la fotografia
#   <azione>   start       avvia il lavoro e ritorna subito; se e' gia' in corso non ne avvia un secondo
#              wait        NON avvia nulla: controlla ogni 5 s se il lavoro e' finito, fino a [secondi]
#                          (predefinito 100). Ritorna appena finisce con l'ESITO; allo scadere stampa IN CORSO
#              status      come wait con 0 secondi: una sola occhiata, senza attendere
#
# Che cosa stampa wait/status:
#   ESITO <lavoro>: exit code N ...  finito; segue il riepilogo (suite: Ran N tests, OK/FAILED, test falliti;
#                                    confronto: righe UNCHANGED/CHANGED/NEW/MISSING (n) e compared N runs)
#   IN CORSO                         ancora in esecuzione: rilanciare wait
#   INTERROTTO                       processo morto senza exit code: rilanciare start
#   <lavoro> mai avviato             nessun lavoro in .ai-run/: lanciare start
#
# Quanto attendere con wait (ogni chiamata di un agente rimanda tutto il suo contesto al modello: poche
# chiamate lunghe costano molto meno di molte brevi):
#   - OpenCode 2: una sola chiamata `wait 3600` con il parametro `timeout` dello strumento bash a 3900000 (ms).
#     Se lo strumento sposta comunque il comando in background, non rilanciarlo: arriva la notifica alla fine.
#     3600 e' un tetto, non una durata: wait ritorna appena il lavoro finisce. Copre anche le macchine lente
#     (VM osboxes: suite ~21 minuti) senza costare nulla su quelle veloci.
#   - strumento con limite fisso di 10 minuti (OpenCode 1.x sulla VM osboxes, Claude Code): `wait 540` con
#     timeout 600000, ripetuto finche' compare ESITO.
#   - a mano dal terminale: `wait 3600` e basta.
#
# Log e catture in .ai-run/ (ignorata da git): <lavoro>.log, .pid, .rc (exit code), .start (ora di avvio).
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT" || exit 1
RUN="$ROOT/.ai-run"; mkdir -p "$RUN"
JOB="${1:-}"; ACT="${2:-status}"; WAIT_MAX="${3:-100}"

# Interprete della macchina: direnv (ProArt) > venv funzionante > python3 di sistema (osboxes)
if   [ -x .direnv/python-3.12/bin/python3 ]; then PY=.direnv/python-3.12/bin/python3
elif [ -x venv/bin/python3 ] && venv/bin/python3 -c "import numpy" 2>/dev/null; then PY=venv/bin/python3
else PY=python3; fi

case "$JOB" in
  suite)     CMD=("$PY" -m unittest discover -s Code/Dynamic_War_Manager/Source/Test -p "Test_*.py") ;;
  confronto) CMD=("$PY" -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline --compare
                  Code/Dynamic_War_Manager/Source/Test/baseline/scenario_baseline.json
                  --save "$RUN/confronto_capture.json" --quiet --summary) ;;
  *) echo "uso: bash tools/ai/verifica.sh suite|confronto start|wait|status"; exit 2 ;;
esac
LOG="$RUN/$JOB.log"; PID="$RUN/$JOB.pid"; RC="$RUN/$JOB.rc"; T0="$RUN/$JOB.start"

running() { [ -f "$PID" ] && kill -0 "$(cat "$PID")" 2>/dev/null; }

report() {
  local rc; rc="$(cat "$RC" 2>/dev/null || echo '?')"
  echo "ESITO $JOB: exit code $rc · interprete $PY · log $LOG"
  if [ "$JOB" = suite ]; then
    grep -E '^Ran [0-9]+ tests' "$LOG" | tail -1
    grep -E '^(OK|FAILED)' "$LOG" | tail -1
    # solo i fallimenti di unittest ("FAIL: test_x (modulo.Classe...)"), non le righe di log "ERROR:<logger>:"
    grep -E '^(FAIL|ERROR): [A-Za-z_][A-Za-z0-9_]* \(' "$LOG" | head -30
  else
    # solo le righe di riepilogo (UNCHANGED/CHANGED/NEW (n): ..., compared N runs: ...), accorciate:
    # l'elenco completo delle esecuzioni e' nel log e consumerebbe troppo contesto
    local summ; summ="$(grep -E '^([A-Z]{3,}[A-Z_ ]* \([0-9]+\)|compared [0-9]+ runs)' "$LOG" | cut -c1-300)"
    if [ -n "$summ" ]; then echo "$summ"; else tail -n 5 "$LOG" | cut -c1-300; fi
  fi
}

case "$ACT" in
  start)
    if running; then echo "$JOB gia' in corso (pid $(cat "$PID")): usare wait"; exit 0; fi
    rm -f "$RC"; date "+%Y-%m-%d %H:%M:%S" > "$T0"
    echo "avvio $JOB: ${CMD[*]}" > "$LOG"
    # setsid + nohup: processo in una sessione propria, cosi' sopravvive alla chiusura dello strumento
    # bash dell'agente (OpenCode termina i processi figli quando il comando finisce)
    nohup setsid bash -c '"${@:3}" >> "$1" 2>&1; echo $? > "$2"' _ "$LOG" "$RC" "${CMD[@]}" >/dev/null 2>&1 &
    echo $! > "$PID"
    echo "$JOB avviato (pid $(cat "$PID")). Ora: bash tools/ai/verifica.sh $JOB wait <secondi> (vedi l'intestazione)"
    ;;
  wait|status)
    [ "$ACT" = status ] && WAIT_MAX=0
    t=0
    while running && [ "$t" -lt "$WAIT_MAX" ]; do sleep 5; t=$((t+5)); done
    if running; then
      echo "IN CORSO $JOB (avviato $(cat "$T0" 2>/dev/null)); ripetere: bash tools/ai/verifica.sh $JOB wait <secondi> (vedi l'intestazione)"
    elif [ -f "$RC" ]; then report
    elif [ -f "$PID" ]; then echo "INTERROTTO $JOB: il processo e' terminato senza esito; rilanciare: bash tools/ai/verifica.sh $JOB start"
    else echo "$JOB mai avviato: bash tools/ai/verifica.sh $JOB start"; fi
    ;;
  *) echo "azione sconosciuta: $ACT"; exit 2 ;;
esac
