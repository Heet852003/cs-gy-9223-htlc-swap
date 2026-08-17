<h1 align="center">HTLC Atomic Swap Simulator</h1>
<p align="center"><b>A minimal two-ledger UTXO simulator implementing hashed-timelock contracts and cross-chain atomic swaps, standard-library Python only.</b></p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/python-3.11-3776AB?logo=python&logoColor=white">
  <img alt="Dependencies" src="https://img.shields.io/badge/dependencies-none-brightgreen">
</p>

Atomic swaps let two parties exchange assets across independent ledgers
without a trusted intermediary, using hashed-timelock contracts (HTLCs):
whoever knows a secret preimage can redeem before a deadline, and the
sender can reclaim funds after it. This repo builds that from first
principles: two independent UTXO ledgers, a small script system with
pay-to-pubkey-hash and HTLC locks, and a swap coordinator that runs both
the happy path (both parties redeem) and the failure path (timelock
expires, both parties refund).

There's also a short paper ([`docs/paper/paper.md`](docs/paper/paper.md))
covering the design, a correctness/liveness/safety evaluation, and how
the timelock delta between the two chains affects safety margins.

## Design

- **Ledger** (`src/ledger/`): a UTXO engine per chain, independent block
  heights, a UTXO set keyed by `(txid, index)`.
- **Script** (`src/script/`): two lock types. Pay-to-pubkey-hash requires
  a signature; HTLC is spendable by the receiver with a valid preimage
  and signature before the deadline, or by the sender after it.
- **Wallet** (`src/wallet/`): keypairs and transaction builders.
- **Swap coordinator** (`src/swap/`): orchestrates the cross-chain flow
  with deterministic key seeds, so demo runs are reproducible.

Signing uses HMAC over the transaction id rather than real elliptic-curve
signatures, an intentional simplification to keep the crypto surface
small and the ledger logic the thing under test. See the paper's
"Limitations" section for what's deliberately out of scope (network
propagation, fees, reorgs).

## Running it

```bash
# success path: both parties redeem using the revealed preimage
python -m src.cli demo

# failure path: timelock expires, both parties refund
python -m src.cli refund

# tests
python -m unittest discover -s tests -v
```

The demo prints final ledger heights, balances by public key, and the
transaction ids for each redeem/refund.

## Repository layout

```
src/ledger/   UTXO engine and crypto helpers
src/script/   pay-to-pubkey-hash and HTLC lock evaluation
src/wallet/   keypairs and transaction builders
src/swap/     swap coordinator, deterministic keys
src/cli.py    demo/refund entry point
tests/        unit tests covering redemption and both refund paths
docs/paper/   design writeup and evaluation
```
