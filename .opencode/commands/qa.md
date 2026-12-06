---
description: Controllo di completezza di un branch rispetto al suo piano. Uso - /qa <branch> <Proposta_X.md> [branch base]
agent: oc-qa
---
Controlla la completezza del lavoro sul branch e rispetto al piano indicati qui: $ARGUMENTS
(se il branch base non e' indicato usa `analysis/dce-dcs-persistence`).
Copertura del piano punto per punto, test previsti e loro asserzioni, suite e confronto rieseguiti con `tools/ai/verifica.sh` e confrontati con l'esito atteso, vincoli di AGENTS.md, veridicita' del rapporto dell'esecutore.
Scrivi `Analysis/Document/Rapporti/QA_<tema>_oc-qa.md` con il verdetto in una riga, la tabella della copertura e i problemi ordinati per gravita'.
