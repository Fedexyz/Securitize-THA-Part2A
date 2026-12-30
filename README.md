# What do people do with xStocks on Solana?

Part 2A of the Securitize Product Intern take-home: a one-question dashboard built from data read directly from the chain.

**Dashboard:** https://fedexyz.github.io/Securitize-THA-Part2A/ (the page is `index.html`)

**Question.** What do people do with xStocks on Solana: how much of the circulating supply sits in DeFi (DEX pools and
lending), and how concentrated is that DeFi use across venues?

**Answer, short.** For four of the five tokens, DeFi holds 0.9–9.5% of the circulating supply, and exchanges hold 2.6 to 50 times more.
The exception is the S&P 500 token SPYx, with 31.5% in DeFi. DeFi use is mostly lending (54–91% of it) and runs through
three protocols. The largest single venue holds 43–54% of each token's DeFi supply.

Snapshot: 30 Dec 2026, 13:40–13:43 UTC, Solana slots 487,814,811–487,815,012 for the five tokens.

## Run it

Python 3.9 or later, standard library only, no API keys. On macOS use the system Python (`/usr/bin/python3`). Run the
scripts as shown, without `python3 -I`, which would stop them from finding `common.py`.

```bash
python3 verify.py
```

That checks the committed data and rebuilds every number offline (about 2 minutes). To view the page:

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000.

To take a new snapshot yourself, move `raw/` away first (the script refuses to mix two snapshots), then:

```bash
python3 snapshot.py && python3 analyse.py
```

It takes about 3 minutes on the public node `api.mainnet-beta.solana.com`; `SOLANA_RPC=https://...` uses another node.
A new snapshot gives slightly different numbers, because holders keep trading.

## The pipeline

| Step | Script | Reads | Writes |
|---|---|---|---|
| 1. Snapshot | `snapshot.py` | xStocks API, Solana RPC | `raw/*.json.gz`, `raw/manifest.json`, `raw/run.log` |
| 2. Analysis (offline) | `analyse.py` | `raw/`, `labels.csv`, `wallet_checks.csv`, `solscan_tokens.csv` | `data/*.csv`, `data/results.json`, `data/results.js` |
| 3. Check (offline) | `verify.py` | everything above | a pass or fail report |
| Page | `index.html` | `data/results.js` | |

## Where each number comes from

| Number | Source | How it was checked |
|---|---|---|
| List of xStocks tokens and their Solana addresses | xStocks API `GET /public/assets?network=Solana` (1,554 tokens) | Every mint was read on-chain: 1,532 have a supply, and all of them have the same program, extensions and issuer power addresses as SPYx (permanent delegate `FKyWv…`, pause and freeze authority `91Xx…`) |
| Issuer wallets | xStocks API `GET /public/system/wallets?networkType=Svm` (4 wallets) | The docs say to use them to compute circulating supply |
| Supply of each token | the mint account (`getMultipleAccounts`) and `getTokenSupply` | Matches Solscan's "Current Supply" to the cent for all five tokens (`data/solscan_comparison.csv`) |
| Circulating supply | supply minus the issuer wallets' balances (`getTokenAccountsByOwner`) | |
| Which 10 tokens | circulating supply × the multiplier in force × the issuer's indicative price (`GET /public/assets/{symbol}/price-data`), the only off-chain input, used only to rank | Full table for every mint in `data/ranking.csv` |
| Which 5 tokens | of the 10, the five with the most owner addresses outside the issuer | Counts for all 10 in `data/tokens.csv` |
| Every holder's balance | `getProgramAccounts` on the Token-2022 program, filtered by mint | Balances add up exactly to the supply read right after, for every token; Solscan's holder count matches our count of token accounts with a balance within 0.05% |
| Venue of each large owner | every owner with 0.5% or more of a token: `labels.csv` (named) or `wallet_checks.csv` (plain wallet, no public name) | Each checked by hand on Solscan on 30 Dec 2026; pools and lending markets also by the program that owns them on-chain (Raydium CLMM `CAMMCz…`, Orca `whirLb…`, Jupiter Lend `jupeiU…`) |
| Wallet or program address | ed25519 curve test on the owner address (a program address has no private key) | Agrees with Solscan's `isOnCurve` for every address checked |

## How to verify this data

1. **The files are unchanged.** `python3 verify.py` recomputes the SHA-256 of every file in `raw/` and compares it with
   `raw/manifest.json`, which also records, for each response, the URL, the exact request body, the UTC time, the HTTP
   status and the slot.
2. **The snapshot is complete.** The same command checks that for every token, the balances in the holder list add up
   exactly to the supply read right after it.
3. **The numbers follow from the files.** It then re-runs `analyse.py` into a temporary folder; every file in `data/`
   must come out byte for byte the same. The expected output ends with `All checks passed.`
4. **The chain agrees.** Open the Solscan links in `solscan_tokens.csv` and compare the supply and holder count with
   `data/solscan_comparison.csv`. Solscan's "Holders" counts token accounts, so compare it with
   `our_token_accounts_with_balance`, not with owner addresses. Values move a little after the snapshot.
5. **The names are right.** Every row of `labels.csv` has a Solscan link and what Solscan showed. Unnamed wallets are
   listed by rank; `python3 verify.py --owner NVDAx 1` prints the address of a token's largest owner from the raw
   files, with its Solscan link.

Limit: a hash proves the files were not changed after the run, not that they came from the RPC node. Step 4 covers that
with an independent reader of the same chain.

## Corrections made during the run

The first run read the Scaled UI `multiplier` field of each mint and missed `newMultiplier`, which xStocks schedules for
dividends and splits and which was already in effect for 723 mints. Solscan's supply figures showed the gap. With the
multiplier in force, two tokens with reverse splits (ENHAx ×0.1, SNXXx ×0.125) were no longer in the top 10, and JAAAx
was. `snapshot.py --add` then read JAAAx's holder list at 13:55 UTC. The reason, the time and the added files
(responses 69–71) are recorded under `top_ups` in `raw/manifest.json` and in `raw/run.log`; nothing earlier was changed.
JAAAx has 13 owners, so the five tokens analysed are the same. ENHAx's holder list stays in `raw/`, unused.
Shares were never affected: they use raw on-chain amounts, and the multiplier scales every balance of a token equally.

## How to read the numbers

- **Holder** = an owner address with a balance: a wallet or a program address. Not a person.
- **Circulating supply** = Solana supply minus the issuer's own wallets. The headline DeFi share uses it.
- **DeFi** = DEX pools + lending markets. **Unnamed program addresses** (grey) are not counted as DeFi.
- **Individual wallets** = every wallet that is not a named exchange or the issuer, including Fireblocks custody and the
  market maker Wintermute, which are neither exchanges nor DeFi.

## Limits

- One snapshot, Solana only. A trend would need historical data; other chains are the next step.
- Owners below 0.5% of a token are named only if they are already known; other program addresses stay grey.
- Exchanges and custodians hold tokens for many customers, whose use we cannot see.
- Some large wallets have no public name and may be institutions; with no source they count as individual wallets.
- The five tokens were read within 201 slots (about 1 minute), not at a single slot.

## Files

- `snapshot.py`, `analyse.py`, `verify.py`, `common.py`: the pipeline
- `labels.csv`: named owners, one source per row; `wallet_checks.csv`: large unnamed wallets checked on Solscan;
  `solscan_tokens.csv`: supply and holder count read on Solscan
- `raw/`: every response, unchanged; `data/`: the results
- `index.html`: the page; `SCOPE.md`: the decisions behind the analysis
