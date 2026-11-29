# Prompt used to build the dashboard

Model: Claude Opus 5.5 (Claude app) · Date: 29 November 2026

These are the instructions given to the AI coding agent, combined into one prompt. The country choice, the question, the hosting choice and the visual style reference came from me.

---

Build an economic monitoring dashboard for **India** that answers this question: *As India grows fast, are imports outpacing exports, and what does that mean for the trade balance, the current account and the rupee?* (My starting question was "How is international trade affected by the high growth happening in India?")

**Data**
- Use 4–8 indicators from reliable primary sources only (central banks, national statistical agencies, international organisations such as the IMF and OECD). No secondary sources.
- Use: real GDP growth, monthly merchandise exports and imports (US$ billions), the goods trade balance (exports minus imports), the current account balance (% of GDP), the INR/USD exchange rate, the BIS real effective exchange rate and foreign exchange reserves.
- Sources: IMF World Economic Outlook DataMapper API (GDP growth, current account), OECD Main Economic Indicators via FRED (exports, imports), Federal Reserve Board H.10 via FRED (INR/USD), BIS via FRED (real effective exchange rate) and IMF International Financial Statistics via FRED (reserves). No API keys.
- The sample should start in 2010 so recent developments can be read against the 2013 taper tantrum, COVID and the 2022 commodity-price shock.

**Presentation**
- Python + Streamlit, with all files at the top level of a GitHub repo, deployed on Streamlit Community Cloud with Python 3.12.
- Follow the attached example layout: sections titled "India · <theme>", each a 2×2 grid of simple single-line charts. Each chart has a title, a units subtitle, the source at bottom left and the latest value · date at bottom right.
- For each chart, report the units, data frequency, source and latest observation date, and explain any transformation. State the exchange-rate quotation conventions: the nominal rate is rupees per US dollar (higher = weaker rupee), while the real effective rate is an index (higher = stronger rupee). Draw IMF projections differently from actual data.

**Automation and verification**
- A scheduled GitHub Action should re-download all data daily, commit it, and log every run (series, status, rows, latest observation, latest value).
- Display the date and time of the last successful refresh separately from the latest observation dates.
- If a source fails, keep the previous data, log the failure and make the run fail visibly.
- Include a tab listing each series' latest observation with a link to the original source page for manual checking, plus the refresh log.
- Test the code before delivering it, and give me a README with setup steps and a template for documenting my data checks.
