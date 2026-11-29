# India Macro Monitor

A Streamlit dashboard of eight Indian macro indicators. A scheduled GitHub Action refreshes the data every day.

**Question:** As India grows fast, are imports outpacing exports, and what does that mean for the trade balance, the current account and the rupee?

## Indicators

| # | Indicator | Units | Frequency | Source | Transformation |
|---|---|---|---|---|---|
| 1 | Real GDP growth | % y/y | Annual (fiscal year) | IMF WEO (DataMapper API, `NGDP_RPCH`) | None; current year onward = IMF projection |
| 2 | Merchandise exports | US$ bn per month, SA | Monthly | OECD MEI via FRED (`XTEXVA01INM667S`) | ÷ 1e9 |
| 3 | Merchandise imports | US$ bn per month, SA | Monthly | OECD MEI via FRED (`XTIMVA01INM667S`) | ÷ 1e9 |
| 4 | Goods trade balance | US$ bn per month | Monthly | Calculated from 2 and 3 | Exports − imports |
| 5 | Current account balance | % of GDP | Annual (fiscal year) | IMF WEO (`BCA_NGDPD`) | None; current year onward = IMF projection |
| 6 | Nominal exchange rate | INR per 1 USD | Daily | Federal Reserve Board H.10 via FRED (`DEXINUS`) | Monthly average on chart; rise = rupee depreciation |
| 7 | Real effective exchange rate | Index, 2020 = 100 | Monthly | BIS via FRED (`RBINBIS`) | None; rise = rupee real appreciation |
| 8 | FX reserves excl. gold | US$ bn, end of month | Monthly | IMF IFS via FRED (`TRESEGINM052N`) | ÷ 1,000 (published in US$ millions) |

Sample period: 2010 onward (2016 by default on screen, adjustable). The WEO series run to 2030 and include projections. Trade series cover goods only; services exports appear in the current account.

## How the refresh works

1. `.github/workflows/refresh.yml` runs every day at 03:17 UTC, and you can also start it with the **Run workflow** button.
2. It runs `fetch_data.py`, which downloads every series and writes `data/<series>.csv`, `data/metadata.json` and a new block of rows in `data/refresh_log.csv`.
3. The workflow commits the `data/` folder. Streamlit Community Cloud picks up the commit and the app shows the new data.
4. The app shows the **last successful refresh** time (when all 8 sources were last downloaded) separately from each chart's **latest observation date** (when the source last published a value).
5. If a source is down, its previous data are kept, the failure is logged and the workflow run turns red.

## Files

- `app.py`: the Streamlit app
- `fetch_data.py`: downloads, transforms and logs
- `series_config.py`: indicator definitions (units, frequency, source, transformation)
- `.github/workflows/refresh.yml`: the scheduled refresh
- `data/`: filled in by the first refresh

## Setup

1. Create a new **public** GitHub repository and upload all the files, keeping the `.github/workflows` folder path.
2. Go to **Settings → Actions → General → Workflow permissions**, choose **Read and write permissions** and save.
3. Go to **Actions → Refresh data → Run workflow** and wait for the green check. The `data/` folder now holds real data.
4. At share.streamlit.io choose **Create app**, select the repository, branch `main` and file `app.py`. Under **Advanced settings**, choose Python 3.12, then **Deploy**.

## Credits

Code written with Claude (Anthropic), November 2026. Indicator choice, prompts and data checks by the author.
