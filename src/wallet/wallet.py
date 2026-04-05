from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple, Dict, List
from ..ledger.crypto import rand_priv, pub_from_priv, hmac_sha256_hex
from ..ledger.core import TxIn, TxOut, Tx, sighash

@dataclass
class KeyPair:
    priv: bytes
    pub: str

def new_keypair(seed: bytes | None = None) -> KeyPair:
    p = seed if seed else rand_priv()
    return KeyPair(priv=p, pub=pub_from_priv(p))

def p2pkh_lock(pub: str) -> Dict:
    return {"type": "p2pkh", "pub": pub}

def htlc_lock(h: str, receiver_pub: str, sender_pub: str, timelock: int) -> Dict:
    return {"type": "htlc", "hash": h, "receiver_pub": receiver_pub, "sender_pub": sender_pub, "timelock": timelock}

def spend_p2pkh(prev_txid: str, index: int, prev_priv: bytes, to_lock: Dict, value: int) -> Tx:
    inp = TxIn(prev_txid, index, {"priv": prev_priv.hex(), "sig": ""})
    out = TxOut(value=value, lock=to_lock)
    msg = sighash([inp], [out])
    sig = hmac_sha256_hex(prev_priv, msg)
    tx = Tx(inputs=[TxIn(prev_txid, index, {"priv": prev_priv.hex(), "sig": sig})], outputs=[out])
    return tx

def redeem_htlc(prev_txid: str, index: int, receiver_priv: bytes, preimage: bytes, value: int, to_pub: str) -> Tx:
    out = TxOut(value=value, lock=p2pkh_lock(to_pub))
    inp = TxIn(prev_txid, index, {"mode": "redeem", "priv": receiver_priv.hex(), "preimage": preimage.hex(), "sig": ""})
    msg = sighash([inp], [out])
    sig = hmac_sha256_hex(receiver_priv, msg)
    tx = Tx(inputs=[TxIn(prev_txid, index, {"mode": "redeem", "priv": receiver_priv.hex(), "preimage": preimage.hex(), "sig": sig})], outputs=[out])
    return tx

def refund_htlc(prev_txid: str, index: int, sender_priv: bytes, value: int, to_pub: str, height: int) -> Tx:
    out = TxOut(value=value, lock=p2pkh_lock(to_pub))
    inp = TxIn(prev_txid, index, {"mode": "refund", "priv": sender_priv.hex(), "height": height, "sig": ""})
    msg = sighash([inp], [out])
    sig = hmac_sha256_hex(sender_priv, msg)
    tx = Tx(inputs=[TxIn(prev_txid, index, {"mode": "refund", "priv": sender_priv.hex(), "height": height, "sig": sig})], outputs=[out])
    return tx