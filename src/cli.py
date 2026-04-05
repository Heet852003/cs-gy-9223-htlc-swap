from __future__ import annotations
import argparse
import os
from .swap.coordinator import SwapCoordinator, deterministic_keys
from .ledger.crypto import sha256_hex

def run_demo(refund: bool = False) -> None:
    coord = SwapCoordinator()
    alice, bob = deterministic_keys()
    coord.seed(alice, bob, 10)
    preimage = b"s"
    a, b, h = coord.open_htlcs(alice, bob, 10, 30, 10, preimage)
    if refund:
        rb, ra = coord.refunds(alice, bob, a, b)
        print("refund_b=", rb)
        print("refund_a=", ra)
    else:
        rb, ra = coord.redeem_on_b_then_a(alice, bob, a, b, preimage)
        print("redeem_b=", rb)
        print("redeem_a=", ra)
    ba = coord.ledger_a.balance_by_pub()
    bb = coord.ledger_b.balance_by_pub()
    print("ledger_a_height=", coord.ledger_a.height)
    print("ledger_b_height=", coord.ledger_b.height)
    print("balances_a=", ba)
    print("balances_b=", bb)

def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["demo", "refund"]) 
    args = p.parse_args()
    if args.cmd == "demo":
        run_demo(False)
    if args.cmd == "refund":
        run_demo(True)

if __name__ == "__main__":
    main()