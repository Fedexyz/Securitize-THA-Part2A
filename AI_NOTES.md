# Part 2A — Working-with-AI notes (raw, filled in while building)

Turned into the one-page log at the end with the `ai-log` skill. Keep entries short and factual.

## Tools
- Claude Code (desktop app), model Claude Opus 5.5. Session share links: _to add_.
- Public Solana RPC (`api.mainnet-beta.solana.com`), Solscan (browser), Dune connector (read-only).

## Time
| Date | Start | End | What |
|---|---|---|---|
| 29 Dec 2026 | _fill_ | _fill_ | Read brief, choose 2A topic, first scope |
| 30 Dec 2026 | _fill_ | _fill_ | Grilling of the Method, RPC test, scope agreed |
| 30 Dec 2026 | _fill_ | _fill_ | Snapshot, analysis, Solscan checks, page, README |

## Context given to the AI
- The take-home PDF, pasted as it was.
- Goal: a dashboard useful for Securitize's new stock product (Securitize Stocks on Solana).
- Requirement set by Federica: every number must be traceable to logs or saved data.

## Decisions made by Federica
- Topic: what people do with tokenized stocks on-chain, instead of the AI's first recommendation (who holds BUIDL).
- Rejected the AI's "top 20 accounts per token" plan as not accurate enough; asked for the full holder list.
- Asked to grill the Method before building.
- Holder = owner address (asked the AI to explain what an on-chain holder is before deciding).
- Added Solscan as a label source for owners.
- Dropped the issuer market-share comparison as not relevant to the question.
- Conclusion narrowed to concentration of the DeFi share and the meaning for Securitize; removed the comparison
  with exchanges/wallets and the Securitize Stocks "next step".
- Token ranking by circulating supply, for consistency with the headline (her catch, see below).
- Static HTML page on GitHub Pages; README must explain how someone else can verify the data.
- Brought back the comparison with exchanges and wallets after asking for an example of how it changes the outcome.
- Then removed it from the question (30 Dec): no graph answered it directly (DeFi is split into two segments on the bars),
  so the question now stops at the DeFi share and its concentration by venue.
- Page review (30 Dec): asked to show why these 5 tokens were picked (funnel + top-10 table replace the DeFi tiles),
  to show every % on the bars, to replace the named-venues table with a DeFi-by-venue chart, to write the circulating
  supply as a formula, to condense the conclusion into one answer, and to shorten "How to read" into a legend.
- Second review: question shown as the page subtitle and "why it matters" as the objective; snapshot line moved to the
  footer; every % inside the bars (labels under the bars looked messy); no Fireblocks/Wintermute in the legend;
  conclusion rewritten in plain language with the missing insights (DEX pools small, Kamino vs Jupiter, exchanges, wallets).
- Kept concentration, measured by venue.
- Next step changed from "same analysis on Securitize Stocks" to "other chains and other issuers",
  because Securitize already sees what its own holders do.
- Repo name: `Securitize-THA-Part2A`.

## Where the AI got it wrong, and how it was noticed
1. **Top-20 limit.** The AI's first plan used `getTokenLargestAccounts`, which returns only 20 accounts, and assumed the
   rest were wallets. Federica questioned the accuracy. A test showed `getProgramAccounts` returns every account
   (SPYx: 92,497 non-empty accounts, sum = supply exactly at slot 487,777,606).
2. **"Top 10 owners, rest = individual wallets"** (earlier scope draft) would have understated DeFi: small pools in the tail
   would count as individuals. Found during grilling (Q4); replaced by the program-address vs wallet rule for 100% of supply.
3. **Dune cross-check.** The AI recommended Dune as the independent check, assuming the free plan could run queries.
   Checking the account and Dune's docs showed free access is view-only (0 credits). Fell back to Solscan only.
4. **Inconsistent token ranking.** The AI proposed excluding the issuer from the headline (Q10) but kept an issuer-inclusive
   value ranking for token selection (Q8). Federica noticed the inconsistency.
5. **Unverified mint address.** The SPYx mint came from aggregators (Solflare, Bitquery, DefiLlama); one aggregator lists a
   different "SPYx" contract. Resolved: xStocks' official API (1,554 Solana tokens) confirms `XsoCS1…` and does not list `HHvY3…`.
8. **Wrong source assumed.** The AI said mint addresses would come from "xStocks' product pages". The docs turned out to have
   no token list; the official list is in xStocks' public API, found by testing its endpoints.
9. **Claim stated before checking.** The AI explained the multiplier as "most likely dividends" from memory. Federica asked
   to confirm it in xStocks' docs: confirmed (dividends reinvested, splits, reverse splits). Extra on-chain check:
   TSLAx (no dividend) has multiplier exactly 1.
10. **Scope creep.** The AI added a "side note for Part 1" to the Part 2A scope. Federica removed it: Part 1 is a merger,
    and Part 2A should not mention it.
11. **Unclear check.** Federica asked whether SPYx is a structure or an address reference. The AI had only proposed an
    address fingerprint. Now both: the official API list is the address reference, SPYx's extensions and power
    addresses are the structure reference (extensions alone can be copied; power addresses cannot).
6. **Conflicting market data.** Web searches returned issuer sizes that disagree by source and date; kept only as
   context for choosing xStocks, not as dashboard data.
7. **Clutter.** The AI first proposed showing both account and owner counts on the page, then withdrew it when asked to explain.

12. **Guessed API endpoints.** The AI first guessed endpoint names (`/price`, `/supply`, `/stats`), which all failed.
    Reading xStocks' published API reference found the real ones: `price-data`, `system/wallets` (official issuer wallets).
13. **Wrong supply figure avoided.** The API's `circulating-supply` adds up all chains (SPYx: 118,981) while our Solana
    supply is 95,230 raw. Using it would have mixed chains; the shortlist uses on-chain Solana supply instead.
14. **Rate limits read as "no price".** In the test run the AI reported 154 tokens "without a price". They were HTTP 429
    rate limits from the API. With retries all 1,532 got a price; ENHAx then entered the test top 10.
15. **Multiplier field misread.** The AI read the mint's `multiplier` and ignored `newMultiplier`, which was already in effect
    for 723 mints. Noticed when NVDAx's supply on Solscan (783,829.24) did not match ours (782,954.68). Effect: two tokens
    with reverse splits (ENHAx ×0.1, SNXXx ×0.125) were overvalued 8–10× in the ranking. Fixed; JAAAx's holder list was
    added as a recorded top-up. The five tokens kept and every share were unchanged.
16. **Broke an agreed privacy rule.** While recording the Solscan checks, the AI put 28 unnamed wallet addresses in
    `labels.csv` and two on the page, against the scope rule "individual wallet addresses only in raw files". The AI
    caught this itself while rereading SCOPE.md; the checks now refer to wallets by token and rank (`wallet_checks.csv`).
17. **Category judgement made by the AI.** Fireblocks custody and the market maker Wintermute were put under
    "Individual wallets" (named), as neither exchange nor DeFi. To confirm with Federica.
18. **Command error.** Running `python3 -I snapshot.py` (isolated mode) failed to import `common.py`; rerun without `-I`.

## Checks done on Solscan (30 Dec)
- 48 large owners checked by hand: 20 named (exchanges, pools, lending markets, Fireblocks, Wintermute), 28 plain wallets
  with no public name (2 only show a user-chosen Pump.fun profile name).
- New names found: Gate hot wallet, a Kraken deposit address, three more Raydium pools, one Orca pool, Raydium vault authority.
- Supply of all five tokens matches Solscan to the cent; holder counts within 0.05%.

## Evidence for Federica's Q8/Q10 catch
- Test ranking (30 Dec): ANTx has 15.0M tokens on Solana, but only ~1% is outside the issuer's wallets.
  A ranking on total supply would have put it first; on circulating value it is 9th.

## Things learned that change the analysis
- xStocks' API lists 4 official issuer wallets on Solana; one of them (`S7vYFF…`) also sets the multiplier on SPYx.
- xStocks balances have a display multiplier (≈1.0098 on SPYx): shares must use raw amounts, and the page must say so.
- Python from python.org had no SSL certificates on this Mac; the system Python was used. (Environment, not an AI error.)

## What I would do differently
_to fill at the end_
