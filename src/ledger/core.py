from __future__ import annotations
import json
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from .crypto import sha256_hex, hmac_sha256_hex

@dataclass
class TxIn:
    txid: str
    index: int
    unlock: Dict

@dataclass
class TxOut:
    value: int
    lock: Dict

@dataclass
class Tx:
    inputs: List[TxIn]
    outputs: List[TxOut]
    txid: str = field(init=False)
    def __post_init__(self) -> None:
        self.txid = sha256_hex(self.serialize())
    def serialize(self) -> bytes:
        obj = {
            "inputs": [{"txid": i.txid, "index": i.index, "unlock": i.unlock} for i in self.inputs],
            "outputs": [{"value": o.value, "lock": o.lock} for o in self.outputs],
        }
        return json.dumps(obj, sort_keys=True).encode()

def sighash(inputs: List[TxIn], outputs: List[TxOut]) -> bytes:
    obj = {
        "inputs": [{"txid": i.txid, "index": i.index} for i in inputs],
        "outputs": [{"value": o.value, "lock": o.lock} for o in outputs],
    }
    return json.dumps(obj, sort_keys=True).encode()

class UTXO:
    def __init__(self) -> None:
        self.map: Dict[Tuple[str, int], TxOut] = {}
    def add(self, txid: str, index: int, out: TxOut) -> None:
        self.map[(txid, index)] = out
    def remove(self, txid: str, index: int) -> None:
        self.map.pop((txid, index), None)
    def get(self, txid: str, index: int) -> Optional[TxOut]:
        return self.map.get((txid, index))
    def items(self):
        return self.map.items()

class Ledger:
    def __init__(self, name: str) -> None:
        self.name = name
        self.height = 0
        self.utxo = UTXO()
        self.blocks: List[List[Tx]] = []
    def issue(self, value: int, lock: Dict) -> Tx:
        coinbase = Tx(inputs=[], outputs=[TxOut(value=value, lock=lock)])
        self.apply_block([coinbase])
        return coinbase
    def apply_block(self, txs: List[Tx]) -> None:
        for tx in txs:
            self.validate(tx)
            for i in tx.inputs:
                if i.txid:
                    self.utxo.remove(i.txid, i.index)
            for idx, o in enumerate(tx.outputs):
                self.utxo.add(tx.txid, idx, o)
        self.blocks.append(txs)
        self.height += 1
    def validate(self, tx: Tx) -> None:
        input_sum = 0
        output_sum = sum(o.value for o in tx.outputs)
        for i in tx.inputs:
            prev = self.utxo.get(i.txid, i.index)
            if prev is None:
                raise ValueError("missing input")
            input_sum += prev.value
            if not self.eval_lock(prev.lock, i.unlock, tx):
                raise ValueError("bad unlock")
        if tx.inputs and input_sum < output_sum:
            raise ValueError("overspend")
    def eval_lock(self, lock: Dict, unlock: Dict, tx: Tx) -> bool:
        t = lock.get("type")
        if t == "p2pkh":
            pub = lock["pub"]
            priv = bytes.fromhex(unlock["priv"])
            sig = unlock["sig"]
            msg = sighash(tx.inputs, tx.outputs)
            return sha256_hex(priv) == pub and sig == hmac_sha256_hex(priv, msg)
        if t == "htlc":
            h = lock["hash"]
            recv = lock["receiver_pub"]
            send = lock["sender_pub"]
            timelock = lock["timelock"]
            mode = unlock.get("mode")
            if mode == "redeem":
                pre = bytes.fromhex(unlock["preimage"]) if "preimage" in unlock else b""
                priv = bytes.fromhex(unlock["priv"]) if "priv" in unlock else b""
                sig = unlock.get("sig", "")
                msg = sighash(tx.inputs, tx.outputs)
                return sha256_hex(pre) == h and sha256_hex(priv) == recv and sig == hmac_sha256_hex(priv, msg)
            if mode == "refund":
                height = unlock.get("height", -1)
                priv = bytes.fromhex(unlock["priv"]) if "priv" in unlock else b""
                sig = unlock.get("sig", "")
                msg = sighash(tx.inputs, tx.outputs)
                return height >= timelock and sha256_hex(priv) == send and sig == hmac_sha256_hex(priv, msg)
        return False
    def balance_by_pub(self) -> Dict[str, int]:
        acc: Dict[str, int] = {}
        for (_, _), o in self.utxo.items():
            t = o.lock.get("type")
            if t == "p2pkh":
                p = o.lock["pub"]
                acc[p] = acc.get(p, 0) + o.value
            if t == "htlc":
                p = o.lock["sender_pub"]
                acc[p] = acc.get(p, 0)
                q = o.lock["receiver_pub"]
                acc[q] = acc.get(q, 0)
        return acc