# Evidence of verification

## 1. Data checks (one observation per series)

Each dashboard value comes from the GitHub Actions refresh log (run #2, 1 Dec 2026 01:54 UTC). Each source value was read on the original source page on 30 Nov 2026.

| Indicator | Date checked | Dashboard value | Source value | Source | Match? |
|---|---|---|---|---|---|
| Real GDP growth (% y/y) | 2025 | 7.8 | 7.8 | IMF World Economic Outlook | ✅ |
| Merchandise exports (US$ bn) | Sep 2026 | 44.368 | ____ | FRED XTEXVA01INM667S (OECD) | |
| Merchandise imports (US$ bn) | Sep 2026 | 72.892 | 72.892 | FRED XTIMVA01INM667S (OECD) | ✅ |
| Goods trade balance (US$ bn) | Sep 2026 | −28.525 | 44.368 − 72.892 = −28.524 | Calculated from exports and imports | ✅ (difference is rounding) |
| Current account (% GDP) | 2025 | −0.7 | −0.7 | IMF World Economic Outlook | ✅ |
| INR per USD | 23 Nov 2026 | 92.91 | ____ | FRED DEXINUS (Federal Reserve Board H.10) | |
| Real effective exchange rate (2020 = 100) | Oct 2026 | 91.28 | 91.28 | FRED RBINBIS (BIS) | ✅ |
| FX reserves excl. gold (US$ bn) | Sep 2026 | 631.72 | ____ | FRED TRESEGINM052N (IMF IFS) | |

Unit conversions: FRED reports exports and imports in US dollars (÷ 1,000,000,000 = billions) and reserves in millions of US dollars (÷ 1,000 = billions). The exchange rate needs no conversion.

## 2. Successful refresh

- [x] GitHub → Actions → Refresh data: runs #1 and #2 completed successfully (green).
- [x] Run #2 "Download all series" log shows `Refresh run finished: 8/8 series ok` with each series' latest date and value.
- [ ] Commit "Data refresh 2026-12-01 … UTC" visible in the repository, with the data folder holding 8 CSV files.
- [ ] Dashboard banner showing "Last successful data refresh" separately from each chart's latest observation date.
- [ ] Scheduled run (labelled "schedule") after 03:17 UTC, showing the refresh repeats automatically.
