#!/bin/sh
# One command: run every price source and keep a local copy under private/.
cd "$(dirname "$0")/.." || exit 1
mkdir -p logs
export PYTHONPATH=src
status=0
.venv/bin/python -m cit_inputs.collect "$@" >> logs/collect.log 2>&1 || status=1
# Vast.ai rented-price history (the input that follows Ornn); skipped when single sources are named.
if [ "$#" -eq 0 ]; then
    .venv/bin/python -m cit_replica.vast_history >> logs/collect.log 2>&1 || status=1
    .venv/bin/python -m cit_replica.page >> logs/collect.log 2>&1 || status=1
fi
exit $status
