---
Title: HTLC Atomic Swaps on Minimal UTXO Ledgers
---

Abstract

This project builds a minimal two-ledger UTXO simulator that implements hashed timelock contracts (HTLCs) and executes atomic swaps entirely with standard-library Python. The goal is to make the atomicity and safety properties observable through runnable code and tests without external nodes or RPCs. The simulator models independent chains with heights, a UTXO set, and a small script system with two locks: pay-to-public-key-hash and HTLC. The swap coordinator orchestrates the usual cross-chain flow and exposes success and refund scenarios. We evaluate correctness, liveness, and fault tolerance and report how timelock deltas affect safety margins.

Background

Atomic swaps enable two parties to exchange assets across independent ledgers without a trusted intermediary. The common construction uses HTLCs: the receiver can spend with a preimage that hashes to H before a deadline, while the sender can refund after the deadline. Atomicity emerges because revealing the preimage on one chain enables the counterparty to claim on the other. Practical systems use signature schemes and script languages provided by the underlying chains; here we use a simplified model to isolate core logic.

Design

The simulator has a small UTXO engine per ledger with inputs, outputs, and a UTXO set keyed by (txid, index). Transactions carry a value field, and a block application step validates inputs, unlocks outputs, and advances height. The script layer supports two locks. A pay-to-pubkey-hash lock requires a signature and knowledge of the private key. An HTLC lock is parameterized by a hash H, a receiver pubkey, a sender pubkey, and a timelock height. It is spendable either by the receiver with a valid preimage and signature before the deadline or by the sender with a signature after the deadline. The simulator uses HMAC over the transaction id as the signing primitive, and the public key is defined as the hash of the private key. This keeps dependencies minimal while preserving access control semantics.

Implementation

The coordinator seeds each ledger with a coinbase output to fund the parties. Alice generates a preimage s and its hash H. Alice creates an HTLC on Ledger A that pays Bob with parameters (H, BobA, AliceA, tA). Bob reciprocates by creating an HTLC on Ledger B that pays Alice with parameters (H, AliceB, BobB, tB). The CLI runs two scenarios. In the success path, Alice redeems the HTLC on Ledger B before tB by revealing s, and Bob observes s and redeems on Ledger A. In the refund path, if no redeem occurs on B, Bob refunds on B after tB, and Alice refunds on A after tA. Both paths are validated by the ledger’s script checks. Deterministic key seeds make runs reproducible.

Evaluation

Correctness is verified by unit tests that cover successful redemption and both refunds. For liveness, with honest parties and tA > tB, the swap completes within two blocks once the HTLCs are posted. Safety under faults is observed by withholding the preimage and confirming that the refund spend is accepted after the deadline while the counterparty cannot steal funds. Timelock sensitivity follows the standard rule: the offering chain’s timelock must exceed the other by a margin that covers propagation and reaction time; in the simulator this is represented by delta parameters. We observe that insufficient delta allows the receiver to miss the refund window in adversarial scheduling.

Limitations

The simulator omits network propagation, fees, chain reorganizations, and real signatures. It models block time deterministically and assumes single-input single-output transactions. Extending to multiple inputs and change outputs would improve conservation checks and make fee modeling possible.

Related Work

Poon and Dryja introduced HTLCs for Lightning channels. TierNolan described cross-chain atomic swaps in 2013. Bitcoin Script’s `OP_HASH160` and `OP_CHECKLOCKTIMEVERIFY` and Ethereum’s Solidity-based contracts implement similar conditions with chain-specific differences.

Conclusion

This project isolates the essence of cross-chain HTLC swaps and provides a compact, runnable codebase that demonstrates atomicity, refunds, and parameter effects. The artifacts include a CLI demo, tests, and this paper. The approach is suitable for coursework and for extending toward more realistic environments with RPC to testnets.

References

TierNolan. Alt chains and atomic transfers, 2013.
Poon, Dryja. The Bitcoin Lightning Network, 2016.
Bitcoin Core. Script and CLTV documentation.