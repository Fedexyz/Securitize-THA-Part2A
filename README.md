# What do people do with xStocks on Solana?

Part 2A of the Securitize Product Intern take-home: a one-question dashboard built from data read directly from the chain.

**Dashboard:** https://fedexyz.github.io/Securitize-THA-Part2A/ (the page is `index.html`)

**Question.** What do people do with xStocks on Solana: how much of the xStocks the public holds sits in DeFi (DEX pools
and lending), and how concentrated is that DeFi use across venues?

**Answer, short.** About a tenth, in very few places. Of the $597.5M of xStocks the public holds on Solana (the 100
tokens with the most public value), $61.1M (10.2%) sits in DeFi, two thirds of it in lending markets. Four venues hold
88% of it, and five tokens about three quarters, led by SPYx. The rest sits in wallets (48.5%) and on exchanges (39.8%).

Snapshot: 30 Dec 2026, 13:40–19:50 UTC, Solana slots 487,814,811–487,916,835, every holder of all 1,532 xStocks
tokens with a supply.

## Run it

Python 3.9 or later, standard library only, no API keys. On macOS use the system Python (`/usr/bin/python3`). Run the
scripts as shown, without `python3 -I`, which would stop them from finding `common.py`.

```bash
python3 verify.py
```

That checks the committed data and rebuilds every number offline (about 7 minutes). To view the page:

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000.

To take a new snapshot yourself, move `raw/` away first (the script refuses to mix two snapshots), then:

```bash
python3 snapshot.py && python3 snapshot.py --add-all "every token"
python3 snapshot.py --add-programs program_addresses_looked_up.txt "owning programs" && python3 analyse_all.py
```

The first command reads the token list, every supply and the holder lists of the first 10 tokens (about 3 minutes);
`--add-all` reads every other holder list (about 30 minutes on the public node `api.mainnet-beta.solana.com`;
`SOLANA_RPC=https://...` uses another node); `--add-programs` reads which program owns each large owner account, which
is how pools and lending markets are found (seconds). A new snapshot gives slightly different numbers, because holders keep
trading, and new large owners have to be named in `labels.csv` or `programs.csv` (see `data/all/owners_large.csv`).

## The pipeline

| Step | Script | Reads | Writes |
|---|---|---|---|
| 1. Snapshot | `snapshot.py` (with `--add-all` and `--add-programs` top-ups) | xStocks API, Solana RPC | `raw/*.json.gz`, `raw/manifest.json`, `raw/run.log` |
| 2. Analysis (offline) | `analyse_all.py` | `raw/`, `labels.csv`, `programs.csv`, `owner_checks.csv` | `data/all/*` (the page) |
| 2b. First pass (offline) | `analyse.py` | `raw/`, `labels.csv`, `wallet_checks.csv`, `solscan_tokens.csv` | `data/*` (5 tokens, kept for the Solscan cross-check) |
| 3. Check (offline) | `verify.py` | everything above | a pass or fail report |
| Page | `index.html` | `data/all/results.js` | |

## Where each number comes from

| Number | Source | How it was checked |
|---|---|---|
| List of xStocks tokens and their Solana addresses | xStocks API `GET /public/assets?network=Solana` (1,554 tokens) | Every mint was read on-chain: 1,532 have a supply, and all have the same program, extensions and issuer power addresses as SPYx |
| Issuer wallets | xStocks API `GET /public/system/wallets?networkType=Svm` (4 wallets) | The docs say to use them to compute circulating supply |
| Every holder's balance | `getProgramAccounts` on the Token-2022 program, filtered by mint, for all 1,532 tokens | Balances add up exactly to the supply read right after, for every token. For the five tokens read first, supply matches Solscan to the cent and the holder count within 0.05% (`data/solscan_comparison.csv`) |
| Shared wallet | a rule in `analyse_all.py`: the one wallet outside the issuer's list and `labels.csv` that holds part of at least 90% of the tokens | It holds part of all 1,522 priced tokens, and more than 99% of everything outside the issuer's wallets in 1,317 of them (`data/all/tokens.csv`). Who controls it is not known, so it is left out of what the public holds; counted in, DeFi would be 6.1% |
| US dollars | token amount × the multiplier in force × xStocks' indicative price (`GET /public/assets/{symbol}/price-data`), the only off-chain input | Used only to add tokens together and to rank them; a single token's shares use raw amounts |
| Top 100 tokens | the 100 with the most public value | 96.9% of the public value of all tokens and all but $2k of the DeFi (`data/all/summary.json`) |
| Name of each large owner | every owner holding 0.1% of the public value ($597k) or more: `labels.csv` (named, one source per row), `programs.csv` (pools and lending markets by the program that owns their account), `owner_checks.csv` (wallets with no public name) | Checked by hand on Solscan on 30 Dec 2026. 39 wallets under $1.6M each ($36.6M together) were not checked one by one; being wallets, they cannot be pools or lending markets |
| Wallet or program address | ed25519 curve test on the owner address (a program address has no private key) | Agrees with Solscan's `isOnCurve` for every address checked |

## How to verify this data

1. **The files are unchanged.** `python3 verify.py` recomputes the SHA-256 of every file in `raw/` and compares it with
   `raw/manifest.json`, which also records, for each response, the URL, the exact request body, the UTC time, the HTTP
   status and the slot.
2. **The snapshot is complete.** The same command checks that for every token, the balances in the holder list add up
   exactly to the supply read right after it.
3. **The numbers follow from the files.** It then re-runs `analyse_all.py` and `analyse.py` into a temporary folder;
   every file in `data/all/` and `data/` must come out byte for byte the same. The expected output ends with
   `All checks passed.`
4. **The chain agrees.** Open the Solscan links in `solscan_tokens.csv` and compare the supply and holder count with
   `data/solscan_comparison.csv`. Values move a little after the snapshot.
5. **The names are right.** Every row of `labels.csv` and `programs.csv` has its source. Wallets with no public name are
   listed by an `owner_id` (the first 12 hex digits of the address's SHA-256), not their address;
   `python3 verify.py --owner-id 6f8f49c69369` prints the address behind an id from the raw files, with its Solscan link.

Limit: a hash proves the files were not changed after the run, not that they came from the RPC node. Step 4 covers that
with an independent reader of the same chain.

## Corrections made during the run

All top-ups are recorded with their reason and time under `top_ups` in `raw/manifest.json` and in `raw/run.log`;
nothing earlier was changed.

- **Multiplier.** The first run read the Scaled UI `multiplier` field of each mint and missed `newMultiplier`, which
  xStocks schedules for dividends and splits and which was already in effect for 723 mints. Solscan's supply figures
  showed the gap. With the multiplier in force JAAAx entered the top 10, and `snapshot.py --add` read its holder list at
  13:55 UTC (responses 69–71).
- **From 5 tokens to all of them.** The first pass analysed 5 tokens and never checked how much of the market they were.
  It counted the shared wallet as circulating, so its "circulating value" ($6.2B) was 90% that one wallet.
  `snapshot.py --add-all` then read every other holder list (19:21–19:50 UTC, responses 72–4634), and
  `--add-programs` the owning program of 106 program addresses (responses 4635–4636).
- **Names.** Two wallets first left unnamed are OKX hot wallets on Solscan and are now in `labels.csv`.

## How to read the numbers

- **Holder** = an owner address with a balance: a wallet or a program address. Not a person.
- **What the public holds** = Solana supply minus the issuer's own wallets and the shared wallet.
- **DeFi** = DEX pools + lending markets. **Other DeFi** (Exponent, a yield protocol) and **unnamed program addresses**
  are not counted as DeFi.
- **Wallets** = every wallet that is not a named exchange, DeFi venue, the issuer or the shared wallet, including
  Fireblocks custody and the market maker Wintermute, which are neither exchanges nor DeFi.

## Files

- `snapshot.py`, `analyse_all.py`, `analyse.py`, `verify.py`, `common.py`: the pipeline
- `labels.csv`: named owners, one source per row; `programs.csv`: programs whose accounts are pools or lending markets;
  `owner_checks.csv` and `wallet_checks.csv`: large unnamed wallets checked on Solscan; `solscan_tokens.csv`: supply and
  holder count read on Solscan; `program_addresses_looked_up.txt`: the input of `--add-programs`
- `raw/`: every response, unchanged; `data/all/`: the results on the page; `data/`: the first pass on 5 tokens
- `index.html`: the page; `SCOPE.md`: the decisions behind the analysis
