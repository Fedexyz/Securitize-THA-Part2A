# Part 2A — Scope (agreed after grilling, 30 Dec 2026)

## Update after Federica's review (30 Dec 2026, evening): all tokens, top 100

The first pass below analysed 5 tokens and never checked how much of the market they were. The review changed it:

- **All tokens read.** Every holder list of all 1,532 tokens with a supply (recorded top-ups, see README).
- **Shared wallet left out.** One wallet outside the issuer's list holds part of every token and nearly all of most of
  them ($5.6B of the $6.2B "circulating value"). It is not labelled a market maker: who controls it is not known. Every
  number was computed both ways; Federica chose to leave it out, like the issuer's wallets, so the question is about
  "the xStocks the public holds". Counted in, DeFi would be 6.1% instead of 10.2%.
- **Top 100 tokens.** The analysis covers the 100 tokens with the most public value (96.9% of it, all but $2k of DeFi).
- **US dollars to add tokens together.** The indicative price, before used only to rank, now also adds tokens up;
  a single token's shares still use raw amounts.
- **Owners named down to 0.1% of public value** ($597k), across all tokens, with pools and lending markets also
  recognised by the program that owns their account (`programs.csv`).
- **Page: one argument in three findings.** A short answer under the question, made of three numbered findings (a tenth,
  a few tokens, a few venues). Each finding has its own section: the finding as the heading, one sentence on what to
  look at, the chart with the proof marked on it, and how it was measured. Charts: share by type of holder (all 100
  tokens), the 10 tokens with the most DeFi value plus the other 90, and the DeFi venues ranked. Method, definitions and
  sources follow as supporting material. No Limits or Conclusion section: the short answer replaces the conclusion.
  Based on answer-first (Minto), headings that alone tell the story ("horizontal logic", Knaflic) and annotating the
  proof on the chart (Burn-Murdoch).

The rest of this file is the first pass, kept as it was.

## Question
**What do people do with xStocks on Solana: how much of the circulating supply sits in DeFi (DEX pools and lending), and how concentrated is that DeFi use across venues?**

Why it matters: Securitize Stocks launched on Solana in October 2026. Its tokens are KYC-gated, while xStocks can move freely into DeFi
(confirmed on-chain for SPYx: new accounts start unfrozen, no transfer hook set).
The answer helps Securitize judge whether holders of tokenized stocks actually use them in DeFi.

## Issuer landscape (used only to choose what to analyse; not dashboard data)
Third-party figures, late 2026. They disagree because they use different dates and definitions.

| Issuer | Approx. value | Market share | Main chain(s) | Sources |
|---|---|---|---|---|
| Binance bStocks | ~$1.5–1.6B | ~37–43% (largest) | BNB Chain only (launched June 2026) | Bitquery, Castle Labs, Token Terminal, BNB Chain blog |
| Ondo Stocks (Global Markets) | ~$0.9–1.4B | ~22–28% | Ethereum ~64%, BNB ~34%, Solana ~3% | Bitquery, Castle Labs |
| xStocks (Backed / Kraken) | ~$0.8–1.1B | ~23–28% | Solana ~50%, then X Layer, Ethereum | Castle Labs, Token Terminal, rwa.xyz |
| Robinhood | small | ~4% | Arbitrum | Castle Labs |

By chain, across all issuers: BNB Chain ~50%, Ethereum ~22%, Solana ~20% (Bitquery, Nov 2026).
No market-share comparison appears on the dashboard (decision: not relevant to the question).

### Why xStocks on Solana
- Same chain as Securitize Stocks, so it is the direct competitor in the same place.
- xStocks is the largest stock issuer on Solana (Ondo has ~3% of its stock value there).
- Solana's DeFi integrations (AMMs, lending) are more established, so there is real behaviour to measure.
- Left out: bStocks, the market leader. It is issued by Binance, its DeFi integrations were still "soon" at launch,
  and most supply likely sits in Binance's own wallets. It is also on a different chain from Securitize's product.

## Definitions
- **Holder** = an owner address with a non-zero balance: a wallet (has a private key) or a program address (no key).
  Not a person: one person can have several addresses, and one exchange or pool address stands for many people.
- **Circulating supply** = Solana supply minus tokens held by the issuer's own addresses.
  Issuer addresses come from xStocks' official API `GET /public/system/wallets` ("Backed's operational wallets",
  which the docs say to use "to compute accurate circulating supply"): 4 Solana wallets. Any other issuer-looking owner found
  while labelling is checked on Solscan and added with its source.
- **Raw amounts**: every share is computed on the integer amounts stored on-chain. The token's display multiplier
  (Token-2022 Scaled UI Amount extension) scales every balance equally, so it cancels out of every %.
  Token counts and the value used for ranking use the multiplier in force at the snapshot: the mint stores the old
  `multiplier` plus a `newMultiplier` with the time it takes effect (missed in the first run, see Corrections).
  Confirmed in xStocks' docs (docs.xstocks.fi/developers/multipliers, FAQ): displayed amount = raw amount × multiplier;
  the raw balance never changes; the multiplier rises when dividends are reinvested and with splits, falls with reverse splits;
  every token starts at 1.0. On-chain check: SPYx 1.00977 (pays dividends), TSLAx exactly 1 (Tesla pays none).
  xStocks' API gives the same SPYx value as the chain.

## Method (decisions)
1. **Tokens.**
   - **Address reference:** mint addresses come from xStocks' official public API
     (`api.xstocks.fi/api/v2/public/assets?network=Solana`, 1,554 Solana tokens). The response is saved and hashed like the RPC data.
     SPYx is confirmed there as `XsoCS1…DF2W`; the look-alike `HHvY3…` is not in the list.
   - **Structure reference (second layer, on-chain):** a mint must look like SPYx: Token-2022, the same set of extensions,
     and the same issuer power addresses (permanent delegate `FKyWv…`, pause and freeze authority `91Xx…`).
     Checked on SPYx, TSLAx, NVDAx and AAPLx: all identical. The extensions alone could be copied by anyone;
     the power addresses cannot, so both are checked.
   - **Shortlist: the 10 largest by circulating value on Solana.** For every listed mint: Solana supply (read on-chain from the mint)
     minus the issuer wallets' balances (on-chain, `getTokenAccountsByOwner`), × the issuer's indicative price
     (`GET /public/assets/{symbol}/price-data`). The price is the only off-chain input, used only to rank.
     Not used: the API's `circulating-supply` and `total-supply`, because they add up all chains, not Solana only.
   - Snapshot all 10 (full holder lists) and keep the **5 with the most non-issuer owner addresses**.
   - The ranking table for all listed mints and the owner counts of all 10 are kept in the repo, so the selection can be checked.
   - Final snapshot (30 Dec): all 1,532 non-empty mints share the same issuer power addresses, and all of them got a price
     (in the test run 154 "had no price": they were HTTP 429 rate limits, now retried).
     Top 10 by circulating value: NVDAx, SPCXx, SPYx, MSTRx, TSLAx, CRCLx, GOOGLx, QQQx, ANTx, JAAAx.
     Kept (most non-issuer owners): NVDAx, SPYx, TSLAx, SPCXx, GOOGLx.
     Why circulating matters: ANTx has 15.0M tokens on Solana but only ~1% circulates; a total-supply ranking would have put it first.
   - Assumption, stated in the README: the indicative price is applied to the displayed amount (raw × multiplier).
     For ranking, the ≤1% difference this makes does not matter.
2. **Data.** Public Solana RPC `getProgramAccounts` on the Token-2022 program, filtered by mint,
   with `withContext` (slot) and `dataSlice` (owner + amount). This returns every holding account.
   Completeness check: balances sum exactly to `getTokenSupply` at the same slot (tested on SPYx: 92,497 non-empty accounts, exact match).
   Fallback only if the public node refuses: Helius (free key).
3. **Timing.** One run for all tokens. Each token's slot is recorded; the page states the date and the gap between first and last slot.
4. **Holders.** Token accounts are added up by owner address; only non-empty ones count.
   The account count goes in the README only, to reconcile with Solscan's holder count.
5. **Venues: two layers.**
   - (a) Rule applied to every owner: program address (off-curve, no private key) vs wallet (on-curve). Covers 100% of supply, no labels needed.
   - (b) Every owner holding ≥0.5% of a token's supply gets a name, with a source per name (Solscan label, protocol docs).
   - Categories: DEX pools, lending, unnamed program addresses (grey, **not** counted as DeFi), exchanges, issuer, individual wallets.
   - Named owners that are neither a venue nor an exchange (Fireblocks custody, the market maker Wintermute) count as
     individual wallets, under their name (to confirm with Federica).
   - Caveats on the page: not every program address is DeFi (e.g. multisig safes); exchanges use normal wallets, so they always need a name.
6. **Measure.** % of each token's Solana supply. The chart shows the issuer as its own segment.
   The headline DeFi share uses circulating supply. No prices, no combined total across tokens.
7. **Chart and page.** One static HTML page (GitHub Pages, one chart library from a CDN, no build step), drawn from the committed `results.csv`:
   - a stacked 100% bar per token by category, exact % on hover, with a total / circulating toggle;
   - a "Which tokens, and why" funnel and top-10 table (circulating value, holders, kept);
   - a DeFi-by-venue bar per token (100% = its DeFi supply), for the concentration part of the question;
   - a "How to read these numbers" box (holder definition, multiplier, unnamed segments);
   - the conclusion; links to the CSV, manifest and README.
8. **Conclusion.** No fixed threshold. Three points:
   - how much of the circulating supply sits in DeFi (exchanges and wallets given only as context);
   - how concentrated the DeFi share is **by venue**: share of DeFi held by the largest venue, and number of DeFi venues
     (venue concentration, not people: one pool can have many liquidity providers);
   - what it means for Securitize.
   Closing line, next step: run the same analysis on other chains and other tokenized-stock issuers.
   (Securitize already sees what its own holders do on Solana, so its own tokens are not the next step.)
9. **Checks.** Solscan only (Dune's free access is view-only, so it cannot run our queries). Done in the browser on 30 Dec:
   named owners in `labels.csv` (Solscan's label and URL, date checked); large unnamed wallets in `wallet_checks.csv`
   by token and rank, so their addresses stay in `raw/`; supply and holder count per token in `solscan_tokens.csv`,
   compared in `data/solscan_comparison.csv`.

## Traceability
- Every run saves the raw RPC responses and the xStocks API responses (token list, system wallets, prices), gzipped, `manifest.json` (endpoint, exact request bodies, slot, UTC time,
  SHA-256 of each response) and a run log. These are committed to the repo (GitHub Release asset if too large).
- Addresses: the repo lists the address behind every named venue (pools, exchanges, issuer).
  Individual wallet addresses appear only inside the raw snapshot files, never in a CSV or on the page.
- README section "How to verify this data":
  1. Files are unchanged: recompute each SHA-256 and compare with `manifest.json`.
  2. Numbers follow from the files: re-run the analysis offline on the saved files; the output must match the page exactly.
  3. The snapshot is complete: per token, balances add up to the supply read at the same slot.
  4. The chain agrees: spot-check supply, holder counts and named balances on Solscan (links in `labels.csv`).
  5. The names are right: each venue name links to its source.
  Limit, stated openly: a hash proves the files were not changed after the run, not that they came from the RPC node;
  step 4 covers that with an independent reader of the same chain.

## Corrections during the build
- The multiplier in force is `newMultiplier` once its time has passed (true for 723 mints). Reading only `multiplier`
  overvalued two tokens with reverse splits (ENHAx ×0.1, SNXXx ×0.125) in the ranking. Fixed; JAAAx entered the top 10 and
  its holder list was added as a recorded top-up (`snapshot.py --add`, `top_ups` in the manifest). The five tokens kept did not change.

## Left out on purpose
bStocks, Ondo, other chains (named as the next step), trends over time, a combined total across tokens,
a market-share comparison between issuers, and Securitize Stocks' own tokens.

## Delivery
- Public GitHub repo **`Securitize-THA-Part2A`** with:
  `snapshot.py`, `analyse.py`, `verify.py`, `common.py`, `labels.csv`, `wallet_checks.csv`, `solscan_tokens.csv`, `data/`,
  `raw/` (with `manifest.json` and `run.log`), `index.html`, `README.md`.
- Everything is prepared locally first. Federica confirms before the repo is created, pushed, or GitHub Pages is turned on.
- Working-with-AI log (max 1 page): `AI_NOTES.md` is filled in while building, then turned into the log with the `ai-log` skill.
