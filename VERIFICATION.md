# Evidence of verification

## 1. Data checks (one observation per series)

For each series, open the source page (links are also in the app's **Data, refresh log and verification** tab). Find the same date there and compare it with the dashboard value at full precision (the bottom-right value is rounded).

| Indicator | Date checked | Dashboard value | Source value | Source page | Match? |
|---|---|---|---|---|---|
| Real GDP growth (% y/y) | 2025 | | | [IMF WEO](https://www.imf.org/external/datamapper/NGDP_RPCH@WEO/IND) | |
| Merchandise exports (US$ bn) | Aug 2026 | | 46.048 * | [FRED XTEXVA01INM667S](https://fred.stlouisfed.org/series/XTEXVA01INM667S) | |
| Merchandise imports (US$ bn) | Sep 2026 | | 72.892 * | [FRED XTIMVA01INM667S](https://fred.stlouisfed.org/series/XTIMVA01INM667S) | |
| Goods trade balance (US$ bn) | Aug 2026 | | −25.644 † | calculated from the two rows above | |
| Current account (% GDP) | 2025 | | −0.7 * | [IMF WEO](https://www.imf.org/external/datamapper/BCA_NGDPD@WEO/IND) | |
| INR per USD | latest day | | | [FRED DEXINUS](https://fred.stlouisfed.org/series/DEXINUS) | |
| Real effective exchange rate | Oct 2026 | | 91.28 * | [FRED RBINBIS](https://fred.stlouisfed.org/series/RBINBIS) | |
| FX reserves (US$ bn) | Jul 2026 | | 588.163 * | [FRED TRESEGINM052N](https://fred.stlouisfed.org/series/TRESEGINM052N) | |

\* Read directly from the source on 29 Nov 2026 while the dashboard was being built (exports 46,048,400,000 USD; imports 72,892,320,000 USD; reserves 588,163.26 USD million). Re-check on the day you submit, because sources revise data.

† August 2026 exports (46,048,400,000) minus August 2026 imports (71,692,700,000), both read from FRED on 29 Nov 2026 = −25.644 US$ bn. This checks the dashboard's calculation as well as the data.

## 2. Successful refresh

- [ ] Screenshot of **GitHub → Actions → Refresh data** showing a green run, with its date and time.
- [ ] Screenshot of that run's **Download all series** step log, showing `8/8 series ok` and each series' latest date and value.
- [ ] Screenshot of the commit "Data refresh YYYY-MM-DD HH:MM UTC" in the repository history.
- [ ] Screenshot of the dashboard banner showing **Last successful data refresh** and the latest observation dates on the charts.
- [ ] Optional: a second run the next day (scheduled, not manual). It shows the refresh time moving forward while unchanged series keep the same latest observation date. That proves the schedule works even when no new data are released.
| Indicator | Date checked | Dashboard value | Source value | Source | Match? |
|---|---|---|---|---|---|
| Real GDP growth (% y/y) | 2025 | 7.8 | 7.8 | IMF WEO | ✅ |
| Merchandise exports (US$ bn) | Sep 2026 | 44.368 | | FRED XTEXVA01INM667S | |
| Merchandise imports (US$ bn) | Sep 2026 | 72.892 | 72.892 | FRED XTIMVA01INM667S | ✅ |
| Goods trade balance (US$ bn) | Sep 2026 | −28.525 | 44.368 − 72.892 = −28.524 | Calculated | ✅ (rounding) |
| Current account (% GDP) | 2025 | −0.7 | −0.7 | IMF WEO | ✅ |
| INR per USD | 23 Nov 2026 | 92.91 | | FRED DEXINUS | |
| Real effective exchange rate | Oct 2026 | 91.28 | 91.28 | BIS via FRED | ✅ |
| FX reserves (US$ bn) | Sep 2026 | 631.72 | | FRED TRESEGINM052N | |
