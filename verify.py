"""Check that the published numbers follow from the saved snapshot. Offline: no network access.

 1. Files are unchanged: the SHA-256 of every saved response matches raw/manifest.json
    (for the price bundle, also every line's own hash).
 2. The snapshot is complete: for every token with a holder list, the balances add up exactly to the supply
    read right after the holder list.
 3. The numbers follow from the files: analyse_all.py (the page: all tokens, top 100) and analyse.py (the first
    pass on 5 tokens) are re-run into a temporary folder and every output file must be identical to the
    committed one in data/all/ and data/.

Usage:  python3 verify.py
        python3 verify.py --owner NVDAx 1    prints the address of a token's n-th largest owner, read from raw/
                                             (to check a row of wallet_checks.csv or data/owners_large.csv on Solscan)
        python3 verify.py --owner-id 6f8f49c69369  prints the address behind an owner_id of owner_checks.csv or
                                             data/all/owners_large.csv, read from raw/
"""
import filecmp
import json
import os
import subprocess
import sys
import tempfile

from common import DATA, HERE, decode_holders, entries, load_manifest, read_raw, sha256

OUTPUTS = ["ranking.csv", "tokens.csv", "owners_large.csv", "results.csv", "venues.csv", "solscan_comparison.csv",
           "results.json", "results.js"]
OUTPUTS_ALL = ["tokens.csv", "owners_large.csv", "categories.csv", "venues.csv", "programs_seen.csv", "summary.json",
               "results.json", "results.js"]


def owner_at(symbol, rank):
    m = load_manifest()
    e = [x for x in entries(m, "rpc_holders", symbol=symbol)][-1]
    _, _, _, by_owner = decode_holders(json.loads(read_raw(e["file"]))["result"])
    o, amt = sorted(by_owner.items(), key=lambda kv: (-kv[1], kv[0]))[rank - 1]
    print(f"{symbol} #{rank}: {o}  raw amount {amt:,}  (from {e['file']})\nhttps://solscan.io/account/{o}")


def owner_by_id(oid):
    import hashlib
    m = load_manifest()
    for e in entries(m, "rpc_holders"):
        _, _, _, by_owner = decode_holders(json.loads(read_raw(e["file"]))["result"])
        for o in by_owner:
            if hashlib.sha256(o.encode()).hexdigest()[:12] == oid:
                print(f"{oid}: {o}  (first seen in {e['file']})\nhttps://solscan.io/account/{o}")
                return
    print(oid, "not found")


def main():
    ok = True
    m = load_manifest()

    # 1. Hashes
    bad = 0
    for e in m["entries"]:
        raw = read_raw(e["file"])
        if sha256(raw) != e["sha256"]:
            bad += 1
            print("HASH MISMATCH", e["file"])
        if e["role"] == "api_prices":
            for line in raw.decode().splitlines():
                p = json.loads(line)
                if p["body"] and sha256(p["body"].encode()) != p["sha256"]:
                    bad += 1
                    print("HASH MISMATCH in price bundle:", p["symbol"])
    print(f"1. Hashes: {len(m['entries'])} files checked, {bad} mismatches")
    ok &= bad == 0

    # 2. Completeness
    complete = set()
    holders = entries(m, "rpc_holders")
    for e in holders:
        sup = entries(m, "rpc_supply_after", symbol=e["symbol"], attempt=e["attempt"])[0]
        _, _, _, by_owner = decode_holders(json.loads(read_raw(e["file"]))["result"])
        supply = int(json.loads(read_raw(sup["file"]))["result"]["value"]["amount"])
        match = sum(by_owner.values()) == supply
        if match:
            complete.add(e["symbol"])
        if not match:
            print(f"   {e['symbol']:7} attempt {e['attempt']}: sum of {len(by_owner):,} owners' balances "
                  f"!= supply {supply:,} (a later attempt may match)")
    tokens = {e["symbol"] for e in holders}
    print(f"2. Completeness: {len(complete)} of {len(tokens)} tokens have a holder list that adds up to the supply")
    ok &= complete == tokens

    # 3. Re-run the analysis and compare
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, XSTOCKS_DATA_DIR=tmp)
        for script in ("analyse.py", "analyse_all.py"):
            subprocess.run([sys.executable, os.path.join(HERE, script)], env=env, check=True, stdout=subprocess.DEVNULL)
        diffs = [f for f in OUTPUTS if not filecmp.cmp(os.path.join(tmp, f), os.path.join(DATA, f), shallow=False)]
        diffs += ["all/" + f for f in OUTPUTS_ALL
                  if not filecmp.cmp(os.path.join(tmp, "all", f), os.path.join(DATA, "all", f), shallow=False)]
    n = len(OUTPUTS) + len(OUTPUTS_ALL)
    print(f"3. Re-run: {n - len(diffs)} of {n} output files identical" +
          (f"; different: {', '.join(diffs)}" if diffs else ""))
    ok &= not diffs

    print("\nAll checks passed." if ok else "\nSOME CHECKS FAILED.")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--owner":
        owner_at(sys.argv[2], int(sys.argv[3]))
    elif len(sys.argv) == 3 and sys.argv[1] == "--owner-id":
        owner_by_id(sys.argv[2])
    else:
        main()
