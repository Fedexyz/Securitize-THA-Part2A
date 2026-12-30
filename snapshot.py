"""Snapshot of who holds xStocks on Solana, with a full record of every request.

Every HTTP response is saved unchanged (gzipped) in raw/, and raw/manifest.json lists for each one: the URL,
the exact request body, the UTC time, the HTTP status, the slot (for RPC calls) and the SHA-256 of the response.
raw/run.log is a plain-text log of the run. analyse.py works only from these files, offline.

Steps
 1. xStocks API: list of all xStocks tokens and their Solana addresses; the issuer's own wallets.
 2. Solana RPC: every listed mint (supply, decimals, multiplier, issuer power addresses).
 3. Solana RPC: what the issuer's wallets hold (to compute circulating supply).
 4. xStocks API: indicative price per token (only used to rank the tokens).
 5. Solana RPC: for the 10 largest by circulating value, EVERY token account (getProgramAccounts),
    then the supply again, to check that the balances add up to it.
 6. Solana RPC: who controls each owner holding >= 0.5% of a token (for labelling).

Usage:  python3 snapshot.py            (about 5 minutes; no API keys)
        python3 snapshot.py --add MINT "reason"
                                       adds steps 5-6 for one more token to the existing snapshot, and records
                                       the reason and time in raw/manifest.json ("top_ups") and raw/run.log.
        python3 snapshot.py --add-all "reason"
                                       the same for every listed mint with a supply that has no holder list yet
                                       (resumable: run it again after a stop and it continues).
        python3 snapshot.py --add-programs FILE "reason"
                                       which program owns each program address listed in FILE (one per line).
Optional: SOLANA_RPC=https://... to use another node.
"""
import datetime
import gzip
import json
import os
import ssl
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from common import (LABEL_THRESHOLD, MANIFEST, RAW, SHORTLIST_SIZE, TOKEN_2022, decode_holders, mint_info, sha256)

RPC = os.environ.get("SOLANA_RPC", "https://api.mainnet-beta.solana.com")
API = "https://api.xstocks.fi/api/v2/public"
UA = {"User-Agent": "xstocks-solana-snapshot (research script)"}

# python.org builds of Python on macOS ship without CA certificates: fall back to the system bundle.
if not os.environ.get("SSL_CERT_FILE") and os.path.exists("/etc/ssl/cert.pem"):
    SSL_CTX = ssl.create_default_context(cafile="/etc/ssl/cert.pem")
else:
    SSL_CTX = ssl.create_default_context()


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


class Recorder:
    def __init__(self, top_up_reason=None):
        os.makedirs(RAW, exist_ok=True)
        self.top_up = None
        if top_up_reason:
            with open(MANIFEST) as f:
                self.head = json.load(f)
            self.entries = self.head.pop("entries")
            self.log = open(os.path.join(RAW, "run.log"), "a")
            self.top_up = {"started_utc": now(), "reason": top_up_reason, "first_seq": len(self.entries) + 1}
            self.say(f"Top-up started {self.top_up['started_utc']}  reason: {top_up_reason}")
            return
        if os.path.exists(MANIFEST):
            sys.exit("raw/ already holds a snapshot. Move or delete raw/ first, so a run never mixes two snapshots.")
        self.entries = []
        self.log = open(os.path.join(RAW, "run.log"), "w")
        self.started = now()
        self.say(f"Snapshot started {self.started}  RPC={RPC}  API={API}")

    def say(self, msg):
        line = f"{now()}  {msg}"
        print(line, flush=True)
        self.log.write(line + "\n")
        self.log.flush()

    def _fetch(self, url, body):
        data = json.dumps(body).encode() if body is not None else None
        headers = dict(UA, **({"Content-Type": "application/json"} if data else {}))
        for attempt in range(6):
            try:
                req = urllib.request.Request(url, data, headers)
                with urllib.request.urlopen(req, timeout=300, context=SSL_CTX) as r:
                    raw = r.read()
                    status = r.status
                if body is not None:
                    err = json.loads(raw).get("error")
                    if err and err.get("code") in (429, -32005) and attempt < 5:
                        raise urllib.error.HTTPError(url, 429, str(err), None, None)
                    if err:
                        raise RuntimeError(f"RPC error: {err}")
                return status, raw
            except urllib.error.HTTPError as e:
                if e.code in (429, 500, 502, 503, 504) and attempt < 5:
                    wait = 5 * (attempt + 1)
                    self.say(f"  HTTP {e.code}, retry in {wait}s")
                    time.sleep(wait)
                    continue
                raise
            except (urllib.error.URLError, TimeoutError) as e:
                if attempt < 5:
                    self.say(f"  network error {e}, retry")
                    time.sleep(5 * (attempt + 1))
                    continue
                raise

    def save(self, role, url, body=None, **meta):
        """Fetch once, save the response bytes unchanged, record it in the manifest, return the parsed JSON."""
        fetched = now()
        status, raw = self._fetch(url, body)
        seq = len(self.entries) + 1
        fname = f"{seq:04d}_{role}" + (f"_{meta['symbol']}" if "symbol" in meta else "") + ".json.gz"
        with gzip.open(os.path.join(RAW, fname), "wb") as f:
            f.write(raw)
        parsed = json.loads(raw)
        entry = {"seq": seq, "file": fname, "role": role, "url": url,
                 "method": "POST" if body is not None else "GET",
                 "request_body": body, "fetched_at_utc": fetched, "http_status": status,
                 "bytes": len(raw), "sha256": sha256(raw)}
        ctx = (parsed.get("result") or {}).get("context") if isinstance(parsed.get("result"), dict) else None
        if ctx:
            entry["slot"] = ctx["slot"]
        entry.update(meta)
        self.entries.append(entry)
        return parsed

    def save_bundle(self, role, items):
        """Many small GET responses (prices) in one JSONL file; each line keeps its own URL, time and hash."""
        fname = f"{len(self.entries) + 1:04d}_{role}.jsonl.gz"
        lines = []
        for it in items:
            lines.append(json.dumps(it, sort_keys=True))
        raw = ("\n".join(lines) + "\n").encode()
        with gzip.open(os.path.join(RAW, fname), "wb") as f:
            f.write(raw)
        self.entries.append({"seq": len(self.entries) + 1, "file": fname, "role": role, "method": "GET",
                             "url": f"{API}/assets/{{symbol}}/price-data", "lines": len(items),
                             "bytes": len(raw), "sha256": sha256(raw), "fetched_at_utc": now()})

    def rpc(self, role, method, params, **meta):
        res = self.save(role, RPC, {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}, **meta)
        return res["result"]

    def checkpoint(self):
        """Write the manifest so far (top-up still marked as running), so a stopped run loses nothing."""
        partial = dict(self.top_up, running=True, last_seq=len(self.entries))
        head = dict(self.head, top_ups=self.head.get("top_ups", []) + [partial])
        with open(MANIFEST, "w") as f:
            json.dump(dict(head, entries=self.entries), f, indent=1)

    def close(self):
        if self.top_up:
            self.top_up.update(finished_utc=now(), last_seq=len(self.entries))
            head = dict(self.head, top_ups=self.head.get("top_ups", []) + [self.top_up])
            self.say(f"Top-up finished. Responses {self.top_up['first_seq']}-{self.top_up['last_seq']} added")
        else:
            head = {"started_utc": self.started, "finished_utc": now(), "rpc": RPC, "api": API}
            self.say(f"Snapshot finished. {len(self.entries)} responses saved in raw/, listed in raw/manifest.json")
        with open(MANIFEST, "w") as f:
            json.dump(dict(head, entries=self.entries), f, indent=1)
        self.log.close()


def fetch_holders(rec, a, sym):
    """Steps 5-6 for one token: every token account, the supply right after, and the large owners' accounts."""
    for attempt in range(1, 4):
        res = rec.rpc("rpc_holders", "getProgramAccounts", [TOKEN_2022, {
            "encoding": "base64", "withContext": True,
            "dataSlice": {"offset": 32, "length": 40},
            "filters": [{"memcmp": {"offset": 0, "bytes": a}}]}], symbol=sym, mint=a, attempt=attempt)
        slot, n_acc, n_nz, by_owner = decode_holders(res)
        sup = rec.rpc("rpc_supply_after", "getTokenSupply", [a], symbol=sym, mint=a, attempt=attempt)
        total = sum(by_owner.values())
        ok = total == int(sup["value"]["amount"])
        rec.say(f"{sym:7} slot {slot}  accounts {n_acc:>7}  non-empty {n_nz:>7}  owners {len(by_owner):>7}  "
                f"sum of balances = supply: {ok}")
        if ok:
            break
        time.sleep(3)
    big = [o for o, amt in by_owner.items() if amt >= LABEL_THRESHOLD * total]
    if big:
        rec.rpc("rpc_large_owners", "getMultipleAccounts",
                [big, {"encoding": "base64", "dataSlice": {"offset": 0, "length": 0}}], symbol=sym, mint=a)


def main():
    rec = Recorder()

    # 1. Official token list and issuer wallets
    tokens, page = [], 0
    while True:
        d = rec.save("api_assets", f"{API}/assets?network=Solana&page={page}", page=page)
        tokens += d["nodes"]
        if not d["page"]["hasNextPage"]:
            break
        page += 1
    mints = {}
    for t in tokens:
        for dep in t["deployments"]:
            if dep["network"] == "Solana":
                mints[dep["address"]] = t["symbol"]
    rec.say(f"xStocks API: {len(tokens)} assets, {len(mints)} Solana mints")
    wallets = [w["address"] for w in rec.save("api_system_wallets", f"{API}/system/wallets?networkType=Svm")["nodes"]]
    rec.say(f"xStocks API: {len(wallets)} issuer wallets on Solana: {', '.join(wallets)}")

    # 2. Every mint
    info = {}
    addrs = list(mints)
    for i in range(0, len(addrs), 100):
        chunk = addrs[i:i + 100]
        res = rec.rpc("rpc_mints", "getMultipleAccounts", [chunk, {"encoding": "jsonParsed"}], chunk=i // 100)
        for a, acc in zip(chunk, res["value"]):
            if acc:
                info[a] = mint_info(acc, int(time.time()))
    rec.say(f"Read {len(info)} mint accounts")

    # 3. Issuer holdings
    issuer = {}
    for w in wallets:
        res = rec.rpc("rpc_issuer_holdings", "getTokenAccountsByOwner",
                      [w, {"programId": TOKEN_2022}, {"encoding": "jsonParsed"}], wallet=w)
        for acc in res["value"]:
            i = acc["account"]["data"]["parsed"]["info"]
            issuer[i["mint"]] = issuer.get(i["mint"], 0) + int(i["tokenAmount"]["amount"])
    circ = {a: info[a]["supply_raw"] - issuer.get(a, 0) for a in info}

    # 4. Prices (only for tokens with circulating supply on Solana)
    todo = [a for a in info if circ[a] > 0]

    def price(a):
        url = f"{API}/assets/{mints[a]}/price-data"
        t = now()
        try:
            status, raw = rec._fetch(url, None)
            body = raw.decode()
        except Exception as e:  # noqa: BLE001 - a token without a price is recorded as such
            status, body = getattr(e, "code", None), None
        return {"symbol": mints[a], "mint": a, "url": url, "fetched_at_utc": t, "http_status": status,
                "body": body, "sha256": sha256(body.encode()) if body else None}

    with ThreadPoolExecutor(6) as ex:
        prices = list(ex.map(price, todo))
    rec.save_bundle("api_prices", prices)
    quote = {p["mint"]: json.loads(p["body"]).get("quote") for p in prices if p["body"] and p["http_status"] == 200}
    rec.say(f"Prices: {len(quote)} of {len(todo)} tokens with circulating supply")

    # 5. Shortlist: 10 largest by circulating value; full holder list for each
    value = {a: circ[a] / 10 ** info[a]["decimals"] * info[a]["multiplier"] * quote[a] for a in quote if quote[a]}
    shortlist = sorted(value, key=lambda a: -value[a])[:SHORTLIST_SIZE]
    rec.say("Shortlist: " + ", ".join(f"{mints[a]} (${value[a]:,.0f})" for a in shortlist))
    for a in shortlist:
        fetch_holders(rec, a, mints[a])
        time.sleep(2)  # be polite to the free node
    rec.close()


def top_up(mint, reason):
    """Add the holder list of one more token to the existing snapshot; the symbol comes from the recorded API list."""
    with open(MANIFEST) as f:
        man = json.load(f)
    sym = None
    for e in man["entries"]:
        if e["role"] == "api_assets":
            with gzip.open(os.path.join(RAW, e["file"])) as g:
                for t in json.load(g)["nodes"]:
                    for dep in t["deployments"]:
                        if dep["network"] == "Solana" and dep["address"] == mint:
                            sym = t["symbol"]
    if not sym:
        sys.exit(f"{mint} is not in the recorded xStocks API list")
    rec = Recorder(top_up_reason=reason)
    fetch_holders(rec, mint, sym)
    rec.close()


def top_up_all(reason):
    """Steps 5-6 for every listed mint with a supply on Solana that has no holder list yet (resumable)."""
    with open(MANIFEST) as f:
        man = json.load(f)
    sym = {}
    for e in man["entries"]:
        if e["role"] == "api_assets":
            with gzip.open(os.path.join(RAW, e["file"])) as g:
                for t in json.load(g)["nodes"]:
                    for dep in t["deployments"]:
                        if dep["network"] == "Solana":
                            sym[dep["address"]] = t["symbol"]
    with_supply = []
    for e in man["entries"]:
        if e["role"] == "rpc_mints":
            with gzip.open(os.path.join(RAW, e["file"])) as g:
                res = json.load(g)["result"]
            chunk = e["request_body"]["params"][0]
            for a, acc in zip(chunk, res["value"]):
                if acc and int(acc["data"]["parsed"]["info"]["supply"]) > 0:
                    with_supply.append(a)
    done = {e["mint"] for e in man["entries"] if e["role"] == "rpc_holders"}
    todo = [a for a in with_supply if a not in done]
    rec = Recorder(top_up_reason=reason)
    rec.say(f"{len(with_supply)} mints with a supply; {len(done)} already have a holder list; {len(todo)} to fetch")
    for i, a in enumerate(todo, 1):
        fetch_holders(rec, a, sym[a])
        if i % 50 == 0:
            rec.checkpoint()
            rec.say(f"  checkpoint: {i} of {len(todo)} done")
        time.sleep(0.4)  # be polite to the free node
    rec.close()


def top_up_owner_programs(path, reason):
    """Which program owns each listed address (program addresses only, one per line): step 6 for owners below 0.5%."""
    addrs = [a.strip() for a in open(path) if a.strip()]
    rec = Recorder(top_up_reason=reason)
    for i in range(0, len(addrs), 100):
        rec.rpc("rpc_large_owners", "getMultipleAccounts",
                [addrs[i:i + 100], {"encoding": "base64", "dataSlice": {"offset": 0, "length": 0}}],
                symbol="owner_programs", chunk=i // 100)
    rec.say(f"Looked up the owning program of {len(addrs)} addresses")
    rec.close()


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--add":
        top_up(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 4 and sys.argv[1] == "--add-programs":
        top_up_owner_programs(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 3 and sys.argv[1] == "--add-all":
        top_up_all(sys.argv[2])
    else:
        main()
