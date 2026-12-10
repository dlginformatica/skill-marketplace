#!/usr/bin/env bash
# run_regression.sh — involucro POSIX: la regressione è in evals/run_regression.py (unica versione, Windows e POSIX).
cd "$(dirname "$0")/.." || exit 2
exec "${PYTHON:-python3}" evals/run_regression.py "$@"
