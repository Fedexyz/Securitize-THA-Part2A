"""Turn the saved snapshot (raw/) into the dashboard's numbers. Offline: no network access.

Reads raw/manifest.json and the files it lists, plus three hand-made files:
  labels.csv          names of venues, exchanges and other named owners, one source per row
  wallet_checks.csv   large owners that are plain wallets with no public name, checked on Solscan; identified by
                      token and rank (1 = largest owner), so individual wallet addresses stay in raw/ only
  solscan_tokens.csv  supply and holder count read by hand on Solscan
Writes to data/:
  ranking.csv          every listed xStocks mint: supply, issuer holdings, circulating supply, price, rank
  tokens.csv           the 10 shortlisted tokens: slot, accounts, owners, completeness check, which 5 are kept
  owners_large.csv     every owner holding >= 0.5% of a kept token, with its category and label status
  results.csv          % of each kept token's supply (and circulating supply) by category
  venues.csv           named venues per kept token
  solscan_comparison.csv  our supply and counts next to the values read by hand on Solscan (solscan_tokens.csv)
  results.json / .js   the same, for the page (index.html)

Categories, for each owner of a kept token:
  1. one of the issuer's own wallets (xStocks API)              -> Issuer
  2. listed in labels.csv                                        -> its category (DEX pool, Lending, Exchange, ...)
  3. otherwise, a program address (no private key)               -> Unnamed program address (NOT counted as DeFi)
  4. otherwise, a wallet (has a private key)                     -> Individual wallets
Every owner holding >= 0.5% must be in labels.csv or wallet_checks.csv, or it is flagged UNLABELLED in owners_large.csv.
Outputs never contain the address of an unnamed wallet: owners_large.csv gives its rank instead
(python3 verify.py --owner SYMBOL RANK prints the address from the raw files).
"""
import csv
import json
import os
import sys

from common import (DATA, HERE, LABEL_THRESHOLD, N_TOKENS, SHORTLIST_SIZE, decode_holders, entries, is_on_curve,
                    load_manifest, mint_info, read_raw, utc_to_unix)

CATEGORIES = ["DEX pool", "Lending", "Unnamed program address", "Exchange", "Issuer", "Individual wallets"]
DEFI = ("DEX pool", "Lending")


def load(entry):
    return json.loads(read_raw(entry["file"]))


def write_csv(name, header, rows):
    with open(os.path.join(DATA, name), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def pct(a, b):
    return round(100 * a / b, 4) if b else 0.0


def main():
    os.makedirs(DATA, exist_ok=True)
    m = load_manifest()

    # Token list and issuer wallets (xStocks API)
    mints = {}
    for e in entries(m, "api_assets"):
        for t in load(e)["nodes"]:
            for dep in t["deployments"]:
                if dep["network"] == "Solana":
                    mints[dep["address"]] = t["symbol"]
    issuer_wallets = {w["address"] for w in load(entries(m, "api_system_wallets")[0])["nodes"]}

    # Mints, issuer holdings, prices
    info = {}
    for e in entries(m, "rpc_mints"):
        chunk = e["request_body"]["params"][0]
        for a, acc in zip(chunk, load(e)["result"]["value"]):
            if acc:
                info[a] = mint_info(acc, utc_to_unix(e["fetched_at_utc"]))
    issuer_held = {}
    for e in entries(m, "rpc_issuer_holdings"):
        for acc in load(e)["result"]["value"]:
            i = acc["account"]["data"]["parsed"]["info"]
            issuer_held[i["mint"]] = issuer_held.get(i["mint"], 0) + int(i["tokenAmount"]["amount"])
    quote = {}
    for line in read_raw(entries(m, "api_prices")[0]["file"]).decode().splitlines():
        p = json.loads(line)
        if p["body"] and p["http_status"] == 200:
            quote[p["mint"]] = json.loads(p["body"]).get("quote")

    # Structure check: every mint must have the same program, extensions and issuer power addresses as SPYx
    ref = info["XsoCS1TfEyfFhfvj8EtZ528L3CaKBDBRqRapnBbDF2W"]
    keys = ("program", "extensions", "permanent_delegate", "pause_authority", "freeze_authority")
    same = {a: all(info[a][k] == ref[k] for k in keys) for a in info}

    # Ranking by circulating value on Solana
    rows = []
    for a, i in info.items():
        circ = i["supply_raw"] - issuer_held.get(a, 0)
        q = quote.get(a)
        val = circ / 10 ** i["decimals"] * i["multiplier"] * q if q and circ > 0 else None
        rows.append([mints[a], a, i["supply_raw"], i["decimals"], i["multiplier"], issuer_held.get(a, 0), circ,
                     q, round(val, 2) if val is not None else "", same[a]])
    rows.sort(key=lambda r: -(r[8] or 0))
    ranked = [r for r in rows if r[8] != "" and r[9]]
    rank = {r[1]: n + 1 for n, r in enumerate(ranked)}
    shortlist_expected = [r[1] for r in ranked[:SHORTLIST_SIZE]]
    value_of = {r[1]: r[8] for r in ranked}
    write_csv("ranking.csv", ["symbol", "mint", "solana_supply_raw", "decimals", "multiplier", "issuer_held_raw",
                              "circulating_raw", "indicative_price_usd", "circulating_value_usd",
                              "same_issuer_controls_as_SPYx", "rank"],
              [r + [rank.get(r[1], "unranked")] for r in rows])

    # Holder lists: the attempt whose balances add up to the supply read right after it
    holders = {}
    for e in entries(m, "rpc_holders"):
        sup = entries(m, "rpc_supply_after", symbol=e["symbol"], attempt=e["attempt"])[0]
        slot, n_acc, n_nz, by_owner = decode_holders(load(e)["result"])
        supply = int(load(sup)["result"]["value"]["amount"])
        if sum(by_owner.values()) == supply:
            holders[e["mint"]] = dict(symbol=e["symbol"], slot=slot, accounts=n_acc, nonzero=n_nz,
                                      by_owner=by_owner, supply=supply, file=e["file"], attempt=e["attempt"])
    shortlist = [a for a in shortlist_expected if a in holders]
    if shortlist != shortlist_expected:
        sys.exit(f"Missing complete holder lists for: {set(shortlist_expected) - set(holders)}")

    def non_issuer_owners(a):
        return sum(1 for o in holders[a]["by_owner"] if o not in issuer_wallets)

    kept = sorted(shortlist, key=lambda a: -non_issuer_owners(a))[:N_TOKENS]
    write_csv("tokens.csv", ["symbol", "mint", "rank_by_circulating_value", "slot", "token_accounts",
                             "token_accounts_with_balance", "owners_with_balance", "owners_excluding_issuer",
                             "sum_of_balances_equals_supply", "raw_file", "kept"],
              [[holders[a]["symbol"], a, rank[a], holders[a]["slot"], holders[a]["accounts"], holders[a]["nonzero"],
                len(holders[a]["by_owner"]), non_issuer_owners(a), True, holders[a]["file"], a in kept]
               for a in shortlist])

    # Labels
    labels = {r["owner"]: r for r in csv.DictReader(open(os.path.join(HERE, "labels.csv")))}
    wallet_checked = {(r["symbol"], int(r["rank_in_token"])): r
                      for r in csv.DictReader(open(os.path.join(HERE, "wallet_checks.csv")))}
    program_of = {}
    for e in entries(m, "rpc_large_owners"):
        for o, acc in zip(e["request_body"]["params"][0], load(e)["result"]["value"]):
            program_of[o] = acc["owner"] if acc else None

    out_tokens, res_rows, ven_rows, big_rows, unlabelled = [], [], [], [], []
    for a in kept:
        h = holders[a]
        supply = h["supply"]
        cats = {c: 0 for c in CATEGORIES}
        named = {}
        ranked_owners = sorted(h["by_owner"].items(), key=lambda kv: (-kv[1], kv[0]))
        for n_rank, (o, amt) in enumerate(ranked_owners, 1):
            key_ok = is_on_curve(o)
            if o in issuer_wallets:
                cat, name, source = "Issuer", "xStocks issuer wallet", "xStocks API /public/system/wallets"
            elif o in labels:
                cat, name, source = labels[o]["category"], labels[o]["venue"], labels[o]["source"]
            elif not key_ok:
                cat, name, source = "Unnamed program address", None, None
            else:
                cat, name, source = "Individual wallets", None, None
            cats[cat] += amt
            if name:
                k = (name, cat)
                named[k] = named.get(k, 0) + amt
            if amt >= LABEL_THRESHOLD * supply:
                check = wallet_checked.get((h["symbol"], n_rank))
                if o in labels or o in issuer_wallets:
                    status = "named"
                elif key_ok and check:
                    status, source = "checked: " + check["solscan_result"], "Solscan, " + check["checked_on"]
                else:
                    status = "UNLABELLED"
                    unlabelled.append((h["symbol"], n_rank, pct(amt, supply)))
                shown = "" if (key_ok and not name and o not in issuer_wallets) else o
                big_rows.append([h["symbol"], n_rank, shown, amt, pct(amt, supply), "wallet (has key)" if key_ok else
                                 "program address (no key)", program_of.get(o), cat, name or "", source or "", status])
        circ = supply - cats["Issuer"]
        defi = sum(cats[c] for c in DEFI)
        defi_venues = sorted([(n, v) for (n, c), v in named.items() if c in DEFI], key=lambda x: -x[1])
        for c in CATEGORIES:
            res_rows.append([h["symbol"], c, cats[c], pct(cats[c], supply), "" if c == "Issuer" else pct(cats[c], circ)])
        for (n, c), v in sorted(named.items(), key=lambda kv: -kv[1]):
            ven_rows.append([h["symbol"], n, c, v, pct(v, supply), "" if c == "Issuer" else pct(v, circ)])
        out_tokens.append({
            "symbol": h["symbol"], "mint": a, "slot": h["slot"], "rank_by_circulating_value": rank[a],
            "owners": len(h["by_owner"]), "owners_excluding_issuer": non_issuer_owners(a),
            "token_accounts_with_balance": h["nonzero"], "supply_raw": supply, "circulating_raw": circ,
            "multiplier": info[a]["multiplier"],
            "pct_of_supply": {c: pct(v, supply) for c, v in cats.items()},
            "pct_of_circulating": {c: pct(v, circ) for c, v in cats.items() if c != "Issuer"},
            "defi_pct_of_circulating": pct(defi, circ),
            "defi_venue_count": len(defi_venues),
            "largest_defi_venue": defi_venues[0][0] if defi_venues else None,
            "largest_defi_venue_share_of_defi": pct(defi_venues[0][1], defi) if defi_venues else None,
            "venues": [{"venue": n, "category": c, "pct_of_supply": pct(v, supply),
                        "pct_of_circulating": None if c == "Issuer" else pct(v, circ)}
                       for (n, c), v in sorted(named.items(), key=lambda kv: -kv[1])],
        })

    write_csv("owners_large.csv", ["symbol", "rank_in_token", "owner", "amount_raw", "pct_of_supply", "address_type",
                                   "account_owned_by_program", "category", "venue", "source", "label_status"],
              sorted(big_rows, key=lambda r: (r[0], r[1])))
    write_csv("results.csv", ["symbol", "category", "amount_raw", "pct_of_supply", "pct_of_circulating"], res_rows)
    write_csv("venues.csv", ["symbol", "venue", "category", "amount_raw", "pct_of_supply", "pct_of_circulating"],
              ven_rows)
    # Independent check: our numbers next to what Solscan showed (read by hand, solscan_tokens.csv)
    cmp_rows = []
    for r in csv.DictReader(open(os.path.join(HERE, "solscan_tokens.csv"))):
        t = next(t for t in out_tokens if t["mint"] == r["mint"])
        ours = t["supply_raw"] / 10 ** info[r["mint"]]["decimals"] * t["multiplier"]
        theirs = float(r["solscan_current_supply"].replace(",", ""))
        cmp_rows.append([r["symbol"], r["checked_on"], f"{ours:.2f}", r["solscan_current_supply"],
                         abs(ours - theirs) < 0.01 + 1e-9, t["token_accounts_with_balance"], r["solscan_holders"],
                         t["owners"], r["solscan_url"]])
    write_csv("solscan_comparison.csv", ["symbol", "checked_on", "our_supply_ui", "solscan_current_supply",
                                         "supply_matches_to_the_cent", "our_token_accounts_with_balance",
                                         "solscan_holders", "our_owner_addresses", "solscan_url"], cmp_rows)

    slots = [t["slot"] for t in out_tokens]
    result = {"snapshot_started_utc": m["started_utc"], "snapshot_finished_utc": m["finished_utc"], "rpc": m["rpc"],
              "slot_min": min(slots), "slot_max": max(slots), "listed_mints": len(info),
              "mints_with_same_issuer_controls": sum(same.values()),
              "api_listed_mints": len(mints), "mints_with_supply": sum(1 for i in info.values() if i["supply_raw"] > 0),
              "mints_ranked": len(ranked),
              "shortlist": [{"symbol": holders[a]["symbol"], "rank": rank[a], "owners_excluding_issuer": non_issuer_owners(a),
                             "circulating_value_usd": value_of[a], "kept": a in kept} for a in shortlist],
              "top_ups": m.get("top_ups", []),
              "tokens": out_tokens, "unlabelled_large_owners": len(unlabelled)}
    with open(os.path.join(DATA, "results.json"), "w") as f:
        json.dump(result, f, indent=1)
    with open(os.path.join(DATA, "results.js"), "w") as f:
        f.write("window.RESULTS = " + json.dumps(result, indent=1) + ";\n")

    print("Shortlist:", ", ".join(holders[a]["symbol"] for a in shortlist))
    print("Kept:     ", ", ".join(holders[a]["symbol"] for a in kept))
    for t in out_tokens:
        print(f"{t['symbol']:7} DeFi {t['defi_pct_of_circulating']:6.2f}% of circulating | venues {t['defi_venue_count']}"
              f" | largest {t['largest_defi_venue']} {t['largest_defi_venue_share_of_defi']}% of DeFi")
    if unlabelled:
        print(f"\n{len(unlabelled)} owners >= 0.5% are neither named nor checked (symbol, rank, % of supply):")
        for u in unlabelled:
            print("  ", *u)


if __name__ == "__main__":
    main()
