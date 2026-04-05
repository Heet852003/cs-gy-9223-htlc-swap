# HTLC Atomic Swap Simulator

This repo implements a minimal two-ledger UTXO simulator with hashed-timelock contracts and a swap coordinator. It demonstrates an atomic swap across two independent ledgers with success and refund paths.

- Language: Python 3.11, standard library only
- CLI: `python -m src.cli demo` or `python -m src.cli refund`
- Tests: `python -m unittest discover -s tests -v`

## Layout

- `src/ledger/` minimal UTXO engine and crypto helpers
- `src/wallet/` keypairs and tx builders
- `src/swap/` swap coordinator and deterministic keys
- `src/cli.py` runnable CLI
- `tests/` unit tests
- `docs/paper/` 2-page paper

## Demo

```
python -m src.cli demo
python -m src.cli refund
```

The demo prints final ledger heights, balances by pubkey, and transaction ids for the redeem/refund actions.

## Notes

This is an instructional simulator. It uses a toy signature scheme and in-memory ledgers for clarity.