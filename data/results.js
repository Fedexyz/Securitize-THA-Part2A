window.RESULTS = {
 "snapshot_started_utc": "2026-12-30T13:40:56.586162Z",
 "snapshot_finished_utc": "2026-12-30T13:43:05.799370Z",
 "rpc": "https://api.mainnet-beta.solana.com",
 "slot_min": 487814811,
 "slot_max": 487815012,
 "listed_mints": 1554,
 "mints_with_same_issuer_controls": 1554,
 "api_listed_mints": 1554,
 "mints_with_supply": 1532,
 "mints_ranked": 1522,
 "shortlist": [
  {
   "symbol": "NVDAx",
   "rank": 1,
   "owners_excluding_issuer": 242900,
   "circulating_value_usd": 94328524.6,
   "kept": true
  },
  {
   "symbol": "SPCXx",
   "rank": 2,
   "owners_excluding_issuer": 70929,
   "circulating_value_usd": 57144565.96,
   "kept": true
  },
  {
   "symbol": "SPYx",
   "rank": 3,
   "owners_excluding_issuer": 87491,
   "circulating_value_usd": 56630570.17,
   "kept": true
  },
  {
   "symbol": "MSTRx",
   "rank": 4,
   "owners_excluding_issuer": 17465,
   "circulating_value_usd": 52017822.46,
   "kept": false
  },
  {
   "symbol": "TSLAx",
   "rank": 5,
   "owners_excluding_issuer": 72433,
   "circulating_value_usd": 51663528.54,
   "kept": true
  },
  {
   "symbol": "CRCLx",
   "rank": 6,
   "owners_excluding_issuer": 25718,
   "circulating_value_usd": 45097149.04,
   "kept": false
  },
  {
   "symbol": "GOOGLx",
   "rank": 7,
   "owners_excluding_issuer": 69111,
   "circulating_value_usd": 34676116.66,
   "kept": true
  },
  {
   "symbol": "QQQx",
   "rank": 8,
   "owners_excluding_issuer": 45327,
   "circulating_value_usd": 32885914.98,
   "kept": false
  },
  {
   "symbol": "ANTx",
   "rank": 9,
   "owners_excluding_issuer": 2692,
   "circulating_value_usd": 30969749.89,
   "kept": false
  },
  {
   "symbol": "JAAAx",
   "rank": 10,
   "owners_excluding_issuer": 11,
   "circulating_value_usd": 21375757.39,
   "kept": false
  }
 ],
 "top_ups": [
  {
   "started_utc": "2026-12-30T13:55:55.288331Z",
   "reason": "Correction: the first run read the Scaled UI 'multiplier' field and ignored 'newMultiplier', which was already in effect for 723 mints. With the multiplier in force, ENHAx (reverse split x0.1) leaves the top 10 and JAAAx enters it. This adds JAAAx's holder list; nothing earlier is changed.",
   "first_seq": 69,
   "finished_utc": "2026-12-30T13:55:55.756685Z",
   "last_seq": 71
  },
  {
   "started_utc": "2026-12-30T19:21:48.521132Z",
   "reason": "Holder lists for every xStocks token on Solana, to measure DeFi use across all xStocks, not only the 5 analysed (Federica's review, 30 Dec)",
   "first_seq": 72,
   "finished_utc": "2026-12-30T19:50:28.652996Z",
   "last_seq": 4634
  },
  {
   "started_utc": "2026-12-30T20:08:28.974692Z",
   "reason": "Owning program of the 106 unnamed program addresses worth >= 25k USD across all xStocks, to classify them by program (Federica's review, 30 Dec)",
   "first_seq": 4635,
   "finished_utc": "2026-12-30T20:08:29.595730Z",
   "last_seq": 4636
  }
 ],
 "tokens": [
  {
   "symbol": "NVDAx",
   "mint": "Xsc9qvGR1efVDFGLrVsmkzv3qi45LTBjeUKSPmx9qEh",
   "slot": 487814811,
   "rank_by_circulating_value": 1,
   "owners": 242902,
   "owners_excluding_issuer": 242900,
   "token_accounts_with_balance": 252983,
   "supply_raw": 78162498583087,
   "circulating_raw": 66720993983800,
   "multiplier": 1.0028200945446666,
   "pct_of_supply": {
    "DEX pool": 1.8457,
    "Lending": 5.6169,
    "Unnamed program address": 2.1069,
    "Exchange": 21.7472,
    "Issuer": 14.6381,
    "Individual wallets": 54.0453
   },
   "pct_of_circulating": {
    "DEX pool": 2.1622,
    "Lending": 6.5801,
    "Unnamed program address": 2.4681,
    "Exchange": 25.4765,
    "Individual wallets": 63.3131
   },
   "defi_pct_of_circulating": 8.7422,
   "defi_venue_count": 5,
   "largest_defi_venue": "Kamino Lend (Sentora xStocks market)",
   "largest_defi_venue_share_of_defi": 42.6008,
   "venues": [
    {
     "venue": "xStocks issuer wallet",
     "category": "Issuer",
     "pct_of_supply": 14.6381,
     "pct_of_circulating": null
    },
    {
     "venue": "Kraken",
     "category": "Exchange",
     "pct_of_supply": 8.3755,
     "pct_of_circulating": 9.8117
    },
    {
     "venue": "OKX",
     "category": "Exchange",
     "pct_of_supply": 7.8193,
     "pct_of_circulating": 9.1602
    },
    {
     "venue": "Bybit",
     "category": "Exchange",
     "pct_of_supply": 4.6772,
     "pct_of_circulating": 5.4792
    },
    {
     "venue": "Kamino Lend (Sentora xStocks market)",
     "category": "Lending",
     "pct_of_supply": 3.1791,
     "pct_of_circulating": 3.7243
    },
    {
     "venue": "Fireblocks custody (institution not public)",
     "category": "Individual wallets",
     "pct_of_supply": 1.7801,
     "pct_of_circulating": 2.0853
    },
    {
     "venue": "Kamino Lend (xStocks market)",
     "category": "Lending",
     "pct_of_supply": 1.5693,
     "pct_of_circulating": 1.8384
    },
    {
     "venue": "Raydium CLMM pool (NVDAx-USDC)",
     "category": "DEX pool",
     "pct_of_supply": 1.4356,
     "pct_of_circulating": 1.6818
    },
    {
     "venue": "Gate",
     "category": "Exchange",
     "pct_of_supply": 0.8753,
     "pct_of_circulating": 1.0253
    },
    {
     "venue": "Jupiter Lend",
     "category": "Lending",
     "pct_of_supply": 0.8685,
     "pct_of_circulating": 1.0174
    },
    {
     "venue": "Raydium pools (vault authority #2)",
     "category": "DEX pool",
     "pct_of_supply": 0.4101,
     "pct_of_circulating": 0.4804
    },
    {
     "venue": "Wintermute (market maker)",
     "category": "Individual wallets",
     "pct_of_supply": 0.0004,
     "pct_of_circulating": 0.0005
    }
   ]
  },
  {
   "symbol": "SPYx",
   "mint": "XsoCS1TfEyfFhfvj8EtZ528L3CaKBDBRqRapnBbDF2W",
   "slot": 487814898,
   "rank_by_circulating_value": 3,
   "owners": 87492,
   "owners_excluding_issuer": 87491,
   "token_accounts_with_balance": 92501,
   "supply_raw": 9523010804567,
   "circulating_raw": 7607916099557,
   "multiplier": 1.0097654634480615,
   "pct_of_supply": {
    "DEX pool": 2.2877,
    "Lending": 22.8636,
    "Unnamed program address": 2.377,
    "Exchange": 11.0493,
    "Issuer": 20.1102,
    "Individual wallets": 41.3122
   },
   "pct_of_circulating": {
    "DEX pool": 2.8635,
    "Lending": 28.6189,
    "Unnamed program address": 2.9754,
    "Exchange": 13.8307,
    "Individual wallets": 51.7115
   },
   "defi_pct_of_circulating": 31.4825,
   "defi_venue_count": 6,
   "largest_defi_venue": "Jupiter Lend",
   "largest_defi_venue_share_of_defi": 49.6446,
   "venues": [
    {
     "venue": "xStocks issuer wallet",
     "category": "Issuer",
     "pct_of_supply": 20.1102,
     "pct_of_circulating": null
    },
    {
     "venue": "Jupiter Lend",
     "category": "Lending",
     "pct_of_supply": 12.4863,
     "pct_of_circulating": 15.6294
    },
    {
     "venue": "Kraken",
     "category": "Exchange",
     "pct_of_supply": 9.7228,
     "pct_of_circulating": 12.1702
    },
    {
     "venue": "Kamino Lend (Sentora xStocks market)",
     "category": "Lending",
     "pct_of_supply": 5.6041,
     "pct_of_circulating": 7.0147
    },
    {
     "venue": "Kamino Lend (xStocks market)",
     "category": "Lending",
     "pct_of_supply": 4.7733,
     "pct_of_circulating": 5.9748
    },
    {
     "venue": "Raydium CLMM pool (SPYx-USDC)",
     "category": "DEX pool",
     "pct_of_supply": 1.2166,
     "pct_of_circulating": 1.5228
    },
    {
     "venue": "Fireblocks custody (institution not public)",
     "category": "Individual wallets",
     "pct_of_supply": 1.1894,
     "pct_of_circulating": 1.4888
    },
    {
     "venue": "Wintermute (market maker)",
     "category": "Individual wallets",
     "pct_of_supply": 0.9925,
     "pct_of_circulating": 1.2423
    },
    {
     "venue": "Raydium CLMM pool (SPYx-STONK)",
     "category": "DEX pool",
     "pct_of_supply": 0.8394,
     "pct_of_circulating": 1.0507
    },
    {
     "venue": "Gate",
     "category": "Exchange",
     "pct_of_supply": 0.7834,
     "pct_of_circulating": 0.9807
    },
    {
     "venue": "OKX",
     "category": "Exchange",
     "pct_of_supply": 0.5431,
     "pct_of_circulating": 0.6798
    },
    {
     "venue": "Raydium pools (vault authority #2)",
     "category": "DEX pool",
     "pct_of_supply": 0.2317,
     "pct_of_circulating": 0.2901
    }
   ]
  },
  {
   "symbol": "TSLAx",
   "mint": "XsDoVfqeBukxuZHWhdvWHBhgEHjGNst4MLodqsJHzoB",
   "slot": 487814950,
   "rank_by_circulating_value": 5,
   "owners": 72434,
   "owners_excluding_issuer": 72433,
   "token_accounts_with_balance": 74503,
   "supply_raw": 22963250272098,
   "circulating_raw": 13362006112991,
   "multiplier": 1.0,
   "pct_of_supply": {
    "DEX pool": 1.3931,
    "Lending": 4.0604,
    "Unnamed program address": 1.4477,
    "Exchange": 14.1509,
    "Issuer": 41.8113,
    "Individual wallets": 37.1366
   },
   "pct_of_circulating": {
    "DEX pool": 2.3941,
    "Lending": 6.9781,
    "Unnamed program address": 2.4879,
    "Exchange": 24.319,
    "Individual wallets": 63.821
   },
   "defi_pct_of_circulating": 9.3721,
   "defi_venue_count": 4,
   "largest_defi_venue": "Kamino Lend (xStocks market)",
   "largest_defi_venue_share_of_defi": 49.1815,
   "venues": [
    {
     "venue": "xStocks issuer wallet",
     "category": "Issuer",
     "pct_of_supply": 41.8113,
     "pct_of_circulating": null
    },
    {
     "venue": "Kraken",
     "category": "Exchange",
     "pct_of_supply": 10.338,
     "pct_of_circulating": 17.7663
    },
    {
     "venue": "Kamino Lend (xStocks market)",
     "category": "Lending",
     "pct_of_supply": 2.6821,
     "pct_of_circulating": 4.6094
    },
    {
     "venue": "Bybit",
     "category": "Exchange",
     "pct_of_supply": 2.2493,
     "pct_of_circulating": 3.8656
    },
    {
     "venue": "Fireblocks custody (institution not public)",
     "category": "Individual wallets",
     "pct_of_supply": 1.8757,
     "pct_of_circulating": 3.2234
    },
    {
     "venue": "Jupiter Lend",
     "category": "Lending",
     "pct_of_supply": 1.3783,
     "pct_of_circulating": 2.3687
    },
    {
     "venue": "Raydium CLMM pool (TSLAx-USDC)",
     "category": "DEX pool",
     "pct_of_supply": 1.3443,
     "pct_of_circulating": 2.3103
    },
    {
     "venue": "Gate",
     "category": "Exchange",
     "pct_of_supply": 1.2346,
     "pct_of_circulating": 2.1218
    },
    {
     "venue": "Wintermute (market maker)",
     "category": "Individual wallets",
     "pct_of_supply": 0.3338,
     "pct_of_circulating": 0.5737
    },
    {
     "venue": "OKX",
     "category": "Exchange",
     "pct_of_supply": 0.3289,
     "pct_of_circulating": 0.5653
    },
    {
     "venue": "Raydium pools (vault authority #2)",
     "category": "DEX pool",
     "pct_of_supply": 0.0488,
     "pct_of_circulating": 0.0838
    }
   ]
  },
  {
   "symbol": "SPCXx",
   "mint": "Xs3oZwbHvqis4NYcf4YKWmEia2eC84wSiVrcYcTqpH8",
   "slot": 487814869,
   "rank_by_circulating_value": 2,
   "owners": 70930,
   "owners_excluding_issuer": 70929,
   "token_accounts_with_balance": 81492,
   "supply_raw": 55996437966323,
   "circulating_raw": 36800627222689,
   "multiplier": 1.0,
   "pct_of_supply": {
    "DEX pool": 0.6159,
    "Lending": 0.0,
    "Unnamed program address": 1.2828,
    "Exchange": 31.1818,
    "Issuer": 34.2804,
    "Individual wallets": 32.6391
   },
   "pct_of_circulating": {
    "DEX pool": 0.9372,
    "Lending": 0.0,
    "Unnamed program address": 1.952,
    "Exchange": 47.4468,
    "Individual wallets": 49.6641
   },
   "defi_pct_of_circulating": 0.9372,
   "defi_venue_count": 1,
   "largest_defi_venue": "Raydium pools (vault authority #2)",
   "largest_defi_venue_share_of_defi": 100.0,
   "venues": [
    {
     "venue": "xStocks issuer wallet",
     "category": "Issuer",
     "pct_of_supply": 34.2804,
     "pct_of_circulating": null
    },
    {
     "venue": "Kraken",
     "category": "Exchange",
     "pct_of_supply": 23.7298,
     "pct_of_circulating": 36.1076
    },
    {
     "venue": "Bybit",
     "category": "Exchange",
     "pct_of_supply": 6.5726,
     "pct_of_circulating": 10.0009
    },
    {
     "venue": "Fireblocks custody (institution not public)",
     "category": "Individual wallets",
     "pct_of_supply": 2.0559,
     "pct_of_circulating": 3.1282
    },
    {
     "venue": "Gate",
     "category": "Exchange",
     "pct_of_supply": 0.7574,
     "pct_of_circulating": 1.1524
    },
    {
     "venue": "Raydium pools (vault authority #2)",
     "category": "DEX pool",
     "pct_of_supply": 0.6159,
     "pct_of_circulating": 0.9372
    },
    {
     "venue": "OKX",
     "category": "Exchange",
     "pct_of_supply": 0.1221,
     "pct_of_circulating": 0.1858
    },
    {
     "venue": "Wintermute (market maker)",
     "category": "Individual wallets",
     "pct_of_supply": 0.0103,
     "pct_of_circulating": 0.0157
    }
   ]
  },
  {
   "symbol": "GOOGLx",
   "mint": "XsCPL9dNWBMvFtTmwcCA5v3xWPSMEBCszbQdiLLq6aN",
   "slot": 487815012,
   "rank_by_circulating_value": 7,
   "owners": 69113,
   "owners_excluding_issuer": 69111,
   "token_accounts_with_balance": 71055,
   "supply_raw": 16040176795376,
   "circulating_raw": 12101297147455,
   "multiplier": 1.0029181453141018,
   "pct_of_supply": {
    "DEX pool": 3.2908,
    "Lending": 3.9016,
    "Unnamed program address": 1.6956,
    "Exchange": 28.2557,
    "Issuer": 24.5563,
    "Individual wallets": 38.2999
   },
   "pct_of_circulating": {
    "DEX pool": 4.3619,
    "Lending": 5.1716,
    "Unnamed program address": 2.2475,
    "Exchange": 37.4528,
    "Individual wallets": 50.7662
   },
   "defi_pct_of_circulating": 9.5335,
   "defi_venue_count": 4,
   "largest_defi_venue": "Kamino Lend (xStocks market)",
   "largest_defi_venue_share_of_defi": 54.2464,
   "venues": [
    {
     "venue": "xStocks issuer wallet",
     "category": "Issuer",
     "pct_of_supply": 24.5563,
     "pct_of_circulating": null
    },
    {
     "venue": "Kraken",
     "category": "Exchange",
     "pct_of_supply": 13.1708,
     "pct_of_circulating": 17.4578
    },
    {
     "venue": "OKX",
     "category": "Exchange",
     "pct_of_supply": 6.9664,
     "pct_of_circulating": 9.234
    },
    {
     "venue": "Bybit",
     "category": "Exchange",
     "pct_of_supply": 6.8553,
     "pct_of_circulating": 9.0867
    },
    {
     "venue": "Kamino Lend (xStocks market)",
     "category": "Lending",
     "pct_of_supply": 3.9016,
     "pct_of_circulating": 5.1716
    },
    {
     "venue": "Raydium CLMM pool (GOOGLx-USDC)",
     "category": "DEX pool",
     "pct_of_supply": 2.0307,
     "pct_of_circulating": 2.6917
    },
    {
     "venue": "Gate",
     "category": "Exchange",
     "pct_of_supply": 1.2632,
     "pct_of_circulating": 1.6743
    },
    {
     "venue": "Fireblocks custody (institution not public)",
     "category": "Individual wallets",
     "pct_of_supply": 1.1901,
     "pct_of_circulating": 1.5774
    },
    {
     "venue": "Orca Whirlpool (GOOGLx-USDC)",
     "category": "DEX pool",
     "pct_of_supply": 1.1162,
     "pct_of_circulating": 1.4795
    },
    {
     "venue": "Wintermute (market maker)",
     "category": "Individual wallets",
     "pct_of_supply": 0.5981,
     "pct_of_circulating": 0.7928
    },
    {
     "venue": "Raydium pools (vault authority #2)",
     "category": "DEX pool",
     "pct_of_supply": 0.1439,
     "pct_of_circulating": 0.1908
    }
   ]
  }
 ],
 "unlabelled_large_owners": 0
};
