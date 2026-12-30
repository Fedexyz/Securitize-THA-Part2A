"""All xStocks on Solana: who holds them, measured in US dollars. Offline: no network access.

Uses every holder list in raw/ (the 11 from the first snapshot and the top-up of 30 Dec for every other token
with a supply), plus three hand-made files:
  labels.csv     named owners (exchanges, lending markets, pools, issuer), one source per row
  programs.csv   programs whose accounts are DEX pools or lending markets, one source per row: an owner that is
                 a program account owned by one of them is a pool or a market of that protocol
  owner_checks.csv  large wallets with no public name, checked by hand on Solscan, by owner_id (the first 12 hex
                    digits of the address's SHA-256, as in data/all/owners_large.csv), so their addresses stay in raw/ only
Writes to data/all/:
  tokens.csv           per token: slot, owners, US dollars by category (both treatments of the shared wallet)
  owners_large.csv     every owner holding >= OWNER_THRESHOLD of the public value of all xStocks, with category
  categories.csv       US dollars and % by category, all tokens together, for both treatments
  venues.csv           DeFi venues and protocols, all tokens together
  programs_seen.csv    every program that owns a large owner's account, and whether programs.csv names it
  summary.json         the numbers the answer uses

US dollars: raw amount / 10^decimals x multiplier in force x the xStocks API indicative price (one price per token,
read during the first snapshot). Shares of different tokens can only be added in a common unit, so dollars are the
unit here; per-token shares do not depend on the price.

The shared wallet: one wallet holds part of almost every listed token, including tokens no one else holds. Whether
it belongs to the issuer is not established, so every total is given twice:
  A  shared wallet counted like any other wallet (circulating)
  B  shared wallet left out of circulating supply, like the issuer's wallets
It is found by a rule (a wallet holding part of >= 90% of the tokens with a supply), never by a typed address, and
its address is not written to any output.
"""
import csv
import hashlib
import json
import os
from collections import defaultdict

from common import DATA, HERE, decode_holders, entries, is_on_curve, load_manifest, mint_info, read_raw, utc_to_unix

OUT = os.path.join(DATA, "all")
CHART2_N = 10             # chart 2 shows the 10 tokens with the most DeFi value one by one
TOP_N = 100               # the analysis covers the 100 tokens with the most public value (treatment B)
OWNER_THRESHOLD = 0.001   # an owner is "large" if it holds >= 0.1% of the public value of all xStocks (treatment B)
SHARED_MIN_TOKEN_SHARE = 0.9
DEFI = ("DEX pool", "Lending")
CATS = ["DEX pool", "Lending", "Other DeFi", "Unnamed program address", "Exchange", "Shared wallet", "Individual wallets", "Issuer"]


def load(e):
    return json.loads(read_raw(e["file"]))


def write_csv(name, header, rows):
    with open(os.path.join(OUT, name), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def pct(a, b):
    return round(100 * a / b, 4) if b else 0.0


def owner_id(address):
    """A stable id for an owner that is not its address: the first 12 hex digits of its SHA-256."""
    return hashlib.sha256(address.encode()).hexdigest()[:12]


def read_hand(name):
    p = os.path.join(HERE, name)
    return list(csv.DictReader(open(p))) if os.path.exists(p) else []


def main():
    os.makedirs(OUT, exist_ok=True)
    m = load_manifest()
    mints = {}
    for e in entries(m, "api_assets"):
        for t in load(e)["nodes"]:
            for dep in t["deployments"]:
                if dep["network"] == "Solana":
                    mints[dep["address"]] = t["symbol"]
    issuer = {w["address"] for w in load(entries(m, "api_system_wallets")[0])["nodes"]}
    info = {}
    for e in entries(m, "rpc_mints"):
        for a, acc in zip(e["request_body"]["params"][0], load(e)["result"]["value"]):
            if acc:
                info[a] = mint_info(acc, utc_to_unix(e["fetched_at_utc"]))
    quote = {}
    for line in read_raw(entries(m, "api_prices")[0]["file"]).decode().splitlines():
        p = json.loads(line)
        if p["body"] and p["http_status"] == 200:
            quote[p["mint"]] = json.loads(p["body"]).get("quote")

    # Complete holder lists only: balances must add up to the supply read right after
    holders = {}
    for e in entries(m, "rpc_holders"):
        sup = [s for s in entries(m, "rpc_supply_after", mint=e["mint"]) if s.get("attempt") == e.get("attempt")]
        slot, n_acc, n_nz, by = decode_holders(load(e)["result"])
        supply = int(load(sup[0])["result"]["value"]["amount"])
        if sum(by.values()) == supply and e["mint"] not in holders:
            holders[e["mint"]] = dict(slot=slot, by=by, supply=supply, file=e["file"])
    with_supply = [a for a in info if info[a]["supply_raw"] > 0]
    missing = [mints[a] for a in with_supply if a not in holders]

    program_of = {}
    for e in entries(m, "rpc_large_owners"):
        for o, acc in zip(e["request_body"]["params"][0], load(e)["result"]["value"]):
            program_of[o] = acc["owner"] if acc else None
    labels = {r["owner"]: r for r in read_hand("labels.csv")}
    programs = {r["program"]: r for r in read_hand("programs.csv")}
    checks = {r["owner_id"]: r for r in read_hand("owner_checks.csv")}

    # The shared wallet, by rule
    seen_in = defaultdict(int)
    for a in holders:
        for o in holders[a]["by"]:
            seen_in[o] += 1
    shared = {o for o, n in seen_in.items() if n >= SHARED_MIN_TOKEN_SHARE * len(holders) and o not in issuer
              and is_on_curve(o) and o not in labels}

    def usd(a, raw):
        q = quote.get(a)
        return raw / 10 ** info[a]["decimals"] * info[a]["multiplier"] * q if q else None

    def classify(o):
        if o in issuer:
            return "Issuer", "xStocks issuer wallet", "xStocks API /public/system/wallets"
        if o in labels:
            r = labels[o]
            prog = programs.get(program_of.get(o))  # a named pool counts under its protocol, like unnamed ones
            return r["category"], prog["protocol"] if prog else r["venue"], r["source"]
        if o in shared:
            return "Shared wallet", None, "rule: holds part of >= 90% of listed tokens"
        if not is_on_curve(o):
            prog = program_of.get(o)
            if prog in programs:
                r = programs[prog]
                return r["category"], r["protocol"], "account owned by program " + prog + "; " + r["source"]
            return "Unnamed program address", None, None
        return "Individual wallets", None, None

    # Pass 1: every priced token, US dollars by category, to rank tokens by public value (treatment B)
    per_token, tok_rows = {}, []
    for a in with_supply:
        if a not in holders or not quote.get(a):
            continue
        h = holders[a]
        cat_usd, parts = defaultdict(float), []
        for o, amt in h["by"].items():
            c, venue, _ = classify(o)
            v = usd(a, amt)
            cat_usd[c] += v
            parts.append((o, c, venue, v))
        circ_a = sum(v for c, v in cat_usd.items() if c != "Issuer")
        circ_b = circ_a - cat_usd["Shared wallet"]
        defi = sum(cat_usd[c] for c in DEFI)
        per_token[a] = dict(cat=cat_usd, parts=parts, circ_b=circ_b, defi=defi)
        tok_rows.append([mints[a], a, h["slot"], len(h["by"]), round(usd(a, h["supply"]), 2)]
                        + [round(cat_usd[c], 2) for c in CATS]
                        + [round(circ_a, 2), round(circ_b, 2), pct(defi, circ_a), pct(defi, circ_b), h["file"]])
    priced = len(per_token)
    order = sorted(per_token, key=lambda a: -per_token[a]["circ_b"])
    rank = {a: n for n, a in enumerate(order, 1)}
    top = set(order[:TOP_N])
    all_b = sum(t["circ_b"] for t in per_token.values())
    all_defi = sum(t["defi"] for t in per_token.values())
    for r in tok_rows:
        r.insert(0, rank[r[1]])
        r.insert(1, r[2] in top)
    tok_rows.sort(key=lambda r: r[0])
    write_csv("tokens.csv", ["rank_by_public_value", "in_top_" + str(TOP_N), "symbol", "mint", "slot", "owners",
                             "supply_usd"] + [c + "_usd" for c in CATS]
              + ["circulating_usd_A", "circulating_usd_B", "defi_pct_of_circulating_A", "defi_pct_of_circulating_B",
                 "raw_file"], tok_rows)

    # Pass 2: the analysis, on the top TOP_N tokens only
    by_cat, by_venue, by_owner_usd, owner_tokens = defaultdict(float), defaultdict(float), defaultdict(float), defaultdict(set)
    for a in top:
        for o, c, venue, v in per_token[a]["parts"]:
            by_cat[c] += v
            if c in DEFI:
                by_venue[(venue or "Unnamed", c)] += v
            if c != "Issuer":
                by_owner_usd[o] += v
                owner_tokens[o].add(mints[a])
    tok_rows = [r for r in tok_rows if r[1]]

    circ_A = sum(v for c, v in by_cat.items() if c != "Issuer")
    circ_B = circ_A - by_cat["Shared wallet"]
    defi_total = sum(by_cat[c] for c in DEFI)
    write_csv("categories.csv", ["category", "usd", "pct_of_circulating_A", "pct_of_circulating_B", "pct_of_supply"],
              [[c, round(by_cat[c], 2), "" if c == "Issuer" else pct(by_cat[c], circ_A),
                "" if c in ("Issuer", "Shared wallet") else pct(by_cat[c], circ_B),
                pct(by_cat[c], sum(by_cat.values()))] for c in CATS])

    ven = sorted(by_venue.items(), key=lambda kv: -kv[1])
    write_csv("venues.csv", ["venue", "category", "usd", "pct_of_defi", "pct_of_circulating_B"],
              [[n, c, round(v, 2), pct(v, defi_total), pct(v, circ_B)] for (n, c), v in ven])

    # Large owners across all xStocks
    big = sorted([(o, v) for o, v in by_owner_usd.items() if v >= OWNER_THRESHOLD * circ_B], key=lambda x: -x[1])
    big_rows, unlabelled = [], []
    for n, (o, v) in enumerate(big, 1):
        c, venue, src = classify(o)
        named = o in labels or c == "Issuer" or bool(venue)  # venue is set only by labels.csv or programs.csv
        oid = owner_id(o)
        check = checks.get(oid)
        status = "named" if named else ("rule" if c == "Shared wallet" else
                                        ("checked: " + check["solscan_result"] if check else "UNLABELLED"))
        if status == "UNLABELLED":
            unlabelled.append(n)
        shown = o if (named or not is_on_curve(o)) else ""
        big_rows.append([n, oid, shown, "wallet (has key)" if is_on_curve(o) else "program address (no key)",
                         program_of.get(o, "not fetched"), round(v, 2), pct(v, circ_B), len(owner_tokens[o]),
                         c, venue or "", src or "", status])
    write_csv("owners_large.csv", ["owner_rank", "owner_id", "owner", "address_type", "account_owned_by_program", "usd",
                                   "pct_of_public_value_B", "tokens_held", "category", "venue", "source",
                                   "label_status"], big_rows)
    progs = defaultdict(lambda: [0, 0.0])
    for o, v in by_owner_usd.items():
        p = program_of.get(o)
        if p and p != "11111111111111111111111111111111" and not is_on_curve(o):
            progs[p][0] += 1
            progs[p][1] += v
    write_csv("programs_seen.csv", ["program", "owner_accounts", "usd", "pct_of_public_value_B", "in_programs_csv"],
              [[p, n, round(v, 2), pct(v, circ_B), p in programs] for p, (n, v) in
               sorted(progs.items(), key=lambda kv: -kv[1][1])])

    top_venue = ven[0] if ven else None
    hhi = sum((v / defi_total * 100) ** 2 for _, v in ven) if defi_total else 0
    summary = {
        "tokens_with_supply": len(with_supply), "holder_lists_complete": len(holders),
        "tokens_missing_holder_list": missing, "tokens_priced_and_counted": priced,
        "shared_wallets_found": len(shared),
        "slot_min": min(h["slot"] for h in holders.values()), "slot_max": max(h["slot"] for h in holders.values()),
        "usd": {c: round(by_cat[c], 2) for c in CATS},
        "circulating_usd_A": round(circ_A, 2), "circulating_usd_B": round(circ_B, 2),
        "defi_usd": round(defi_total, 2),
        "defi_pct_of_circulating_A": pct(defi_total, circ_A), "defi_pct_of_circulating_B": pct(defi_total, circ_B),
        "defi_venues": len(ven), "largest_venue": top_venue[0][0] if top_venue else None,
        "largest_venue_pct_of_defi": pct(top_venue[1], defi_total) if top_venue else None,
        "top3_venues_pct_of_defi": pct(sum(v for _, v in ven[:3]), defi_total),
        "hhi_defi_venues": round(hhi),
        "tokens_with_any_defi": sum(1 for a in top if per_token[a]["defi"] > 0),
        "tokens_with_lending": sum(1 for a in top if per_token[a]["cat"]["Lending"] > 0),
        "top_n": TOP_N, "top_n_pct_of_all_public_value": pct(sum(per_token[a]["circ_b"] for a in top), all_b),
        "top_n_pct_of_all_defi": pct(sum(per_token[a]["defi"] for a in top), all_defi),
        "all_tokens_public_usd": round(all_b, 2), "all_tokens_defi_usd": round(all_defi, 2),
        "large_owners": len(big), "large_owners_unlabelled": len(unlabelled),
    }
    all_cat = defaultdict(float)
    for t in per_token.values():
        for c, v in t["cat"].items():
            all_cat[c] += v
    defi_by_token = sorted(((per_token[a]["defi"], mints[a]) for a in top), reverse=True)
    summary.update({
        "all_tokens_usd": {c: round(all_cat[c], 2) for c in CATS},
        "all_tokens_supply_usd": round(sum(all_cat.values()), 2),
        "top5_tokens_pct_of_defi": pct(sum(v for v, _ in defi_by_token[:5]), defi_total),
        "largest_defi_token": defi_by_token[0][1], "largest_defi_token_pct_of_defi": pct(defi_by_token[0][0], defi_total),
        "owner_threshold_usd": round(OWNER_THRESHOLD * circ_B, 2),
        "large_owners_checked_by_hand": sum(1 for r in big_rows if r[-1].startswith("checked")),
        "large_owners_named": sum(1 for r in big_rows if r[-1] == "named"),
        "unlabelled_usd": round(sum(r[5] for r in big_rows if r[-1] == "UNLABELLED"), 2),
        "unlabelled_max_usd": max((r[5] for r in big_rows if r[-1] == "UNLABELLED"), default=0),
    })
    # For the page: the top TOP_N tokens, each as % of its public value (treatment B)
    PUBLIC = [c for c in CATS if c not in ("Issuer", "Shared wallet")]
    page_tokens = []
    for a in order[:TOP_N]:
        t = per_token[a]
        ven_t = defaultdict(float)
        for o, c, venue, v in t["parts"]:
            if c in DEFI:
                ven_t[(venue or "Unnamed", c)] += v
        page_tokens.append(dict(symbol=mints[a], rank=rank[a], public_usd=round(t["circ_b"], 2),
                                defi_usd=round(t["defi"], 2), defi_pct=pct(t["defi"], t["circ_b"]),
                                pct={c: pct(t["cat"][c], t["circ_b"]) for c in PUBLIC},
                                venues=[dict(venue=n, category=c, pct=pct(v, t["circ_b"]))
                                        for (n, c), v in sorted(ven_t.items(), key=lambda kv: -kv[1])]))
    # Chart 2: the CHART2_N tokens with the most DeFi value, then all other top tokens together
    by_defi = sorted(order[:TOP_N], key=lambda a: -per_token[a]["defi"])
    def row(name, toks):
        b = sum(per_token[a]["circ_b"] for a in toks)
        cat = {c: sum(per_token[a]["cat"][c] for a in toks) for c in PUBLIC}
        d = sum(per_token[a]["defi"] for a in toks)
        return dict(name=name, tokens=len(toks), public_usd=round(b, 2), defi_usd=round(d, 2), defi_pct=pct(d, b),
                    pct={c: pct(cat[c], b) for c in PUBLIC})
    chart2 = [row(mints[a], [a]) for a in by_defi[:CHART2_N]]
    chart2.append(row(f"Other {TOP_N - CHART2_N} tokens", by_defi[CHART2_N:]))
    summary["chart2_tokens_pct_of_defi"] = pct(sum(per_token[a]["defi"] for a in by_defi[:CHART2_N]), defi_total)
    kamino = sum(v for (n, c), v in ven if n.startswith("Kamino"))
    summary["kamino_pct_of_defi"] = pct(kamino, defi_total)
    summary["top4_venues_pct_of_defi"] = pct(sum(v for _, v in ven[:4]), defi_total)
    summary["lending_pct_of_defi"] = pct(by_cat["Lending"], defi_total)
    results = dict(summary=summary, chart2=chart2, categories={c: dict(usd=round(by_cat[c], 2), pct=pct(by_cat[c], circ_B))
                                                for c in PUBLIC},
                   venues=[dict(venue=n, category=c, usd=round(v, 2), pct_of_defi=pct(v, defi_total))
                           for (n, c), v in ven],
                   tokens=page_tokens)
    with open(os.path.join(OUT, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    with open(os.path.join(OUT, "results.json"), "w") as f:
        json.dump(results, f, indent=1)
    with open(os.path.join(OUT, "results.js"), "w") as f:
        f.write("window.RESULTS = " + json.dumps(results) + ";\n")
    for k, v in summary.items():
        if k not in ("tokens_missing_holder_list", "usd", "all_tokens_usd") or (k == "tokens_missing_holder_list" and v):
            print(f"{k}: {v}")


if __name__ == "__main__":
    main()
