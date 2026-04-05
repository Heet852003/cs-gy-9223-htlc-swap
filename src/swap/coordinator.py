from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple
import os
from ..ledger.core import Ledger
from ..ledger.crypto import sha256_hex
from ..wallet.wallet import KeyPair, new_keypair, p2pkh_lock, htlc_lock, spend_p2pkh, redeem_htlc, refund_htlc

@dataclass
class PartyKeys:
    a: KeyPair
    b: KeyPair

class SwapCoordinator:
    def __init__(self) -> None:
        self.ledger_a = Ledger("A")
        self.ledger_b = Ledger("B")
    def seed(self, alice: PartyKeys, bob: PartyKeys, value: int) -> Tuple[str, str]:
        ta = self.ledger_a.issue(value, p2pkh_lock(alice.a.pub))
        tb = self.ledger_b.issue(value, p2pkh_lock(bob.b.pub))
        return ta.txid, tb.txid
    def open_htlcs(self, alice: PartyKeys, bob: PartyKeys, value: int, delta_a: int, delta_b: int, preimage: bytes) -> Tuple[Tuple[str,int,int], Tuple[str,int,int], str]:
        h = sha256_hex(preimage)
        a_prev = next(((tid, idx, o.value) for (tid, idx), o in self.ledger_a.utxo.items() if o.lock.get("type") == "p2pkh" and o.lock.get("pub") == alice.a.pub), None)
        b_prev = next(((tid, idx, o.value) for (tid, idx), o in self.ledger_b.utxo.items() if o.lock.get("type") == "p2pkh" and o.lock.get("pub") == bob.b.pub), None)
        if a_prev is None or b_prev is None:
            raise ValueError("missing funding")
        a_htlc = htlc_lock(h, bob.a.pub, alice.a.pub, self.ledger_a.height + delta_a)
        b_htlc = htlc_lock(h, alice.b.pub, bob.b.pub, self.ledger_b.height + delta_b)
        tx_a = spend_p2pkh(a_prev[0], a_prev[1], alice.a.priv, a_htlc, value)
        tx_b = spend_p2pkh(b_prev[0], b_prev[1], bob.b.priv, b_htlc, value)
        self.ledger_a.apply_block([tx_a])
        self.ledger_b.apply_block([tx_b])
        return (tx_a.txid, 0, value), (tx_b.txid, 0, value), h
    def redeem_on_b_then_a(self, alice: PartyKeys, bob: PartyKeys, out_a, out_b, preimage: bytes) -> Tuple[str, str]:
        txid_b, idx_b, val_b = out_b
        txid_a, idx_a, val_a = out_a
        redeem_b = redeem_htlc(txid_b, idx_b, alice.b.priv, preimage, val_b, alice.b.pub)
        self.ledger_b.apply_block([redeem_b])
        redeem_a = redeem_htlc(txid_a, idx_a, bob.a.priv, preimage, val_a, bob.a.pub)
        self.ledger_a.apply_block([redeem_a])
        return redeem_b.txid, redeem_a.txid
    def refunds(self, alice: PartyKeys, bob: PartyKeys, out_a, out_b) -> Tuple[str, str]:
        txid_b, idx_b, val_b = out_b
        txid_a, idx_a, val_a = out_a
        for _ in range(10):
            self.ledger_b.apply_block([])
        refund_b = refund_htlc(txid_b, idx_b, bob.b.priv, val_b, bob.b.pub, self.ledger_b.height)
        self.ledger_b.apply_block([refund_b])
        for _ in range(20):
            self.ledger_a.apply_block([])
        refund_a = refund_htlc(txid_a, idx_a, alice.a.priv, val_a, alice.a.pub, self.ledger_a.height)
        self.ledger_a.apply_block([refund_a])
        return refund_b.txid, refund_a.txid

def deterministic_keys() -> Tuple[PartyKeys, PartyKeys]:
    alice = PartyKeys(a=new_keypair(b"alice_a_keys____________________"), b=new_keypair(b"alice_b_keys____________________"))
    bob = PartyKeys(a=new_keypair(b"bob_a_keys______________________"), b=new_keypair(b"bob_b_keys______________________"))
    return alice, bob