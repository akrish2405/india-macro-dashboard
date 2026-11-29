"""Indicator definitions shared by fetch_data.py and app.py.

Every series comes from a primary or official source:
  - IMF World Economic Outlook (DataMapper API)
  - IMF International Financial Statistics, via FRED (St. Louis Fed)
  - OECD Main Economic Indicators, via FRED
  - Bank for International Settlements effective exchange rates, via FRED
  - Federal Reserve Board H.10 release, via FRED
"""

SAMPLE_START = "2010-01-01"  # covers the 2013 taper tantrum, COVID, and the 2022 commodity shock

SERIES = [
    {
        "id": "gdp_growth",
        "title": "Real GDP growth",
        "fetcher": "imf_datamapper",
        "code": "NGDP_RPCH",
        "units": "% change, year over year (constant prices)",
        "frequency": "Annual (India fiscal year, April to March; FY2025-26 is labelled 2025)",
        "source": "IMF, World Economic Outlook (DataMapper API)",
        "source_url": "https://www.imf.org/external/datamapper/NGDP_RPCH@WEO/IND",
        "api_url": "https://www.imf.org/external/datamapper/api/v1/NGDP_RPCH/IND",
        "transformation": "None; published as a growth rate by the IMF. Years from the current calendar year onward are IMF projections and are drawn dashed.",
        "kind": "line_projection",
    },
    {
        "id": "exports",
        "title": "Merchandise exports",
        "fetcher": "fred",
        "code": "XTEXVA01INM667S",
        "scale": 1e-09,
        "units": "US$ billions per month, seasonally adjusted",
        "frequency": "Monthly",
        "source": "OECD Main Economic Indicators (international trade in goods), via FRED (Federal Reserve Bank of St. Louis)",
        "source_url": "https://fred.stlouisfed.org/series/XTEXVA01INM667S",
        "api_url": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=XTEXVA01INM667S",
        "transformation": "Divided by 1e9 to show US$ billions. Goods only (services exports are excluded).",
        "kind": "line",
    },
    {
        "id": "imports",
        "title": "Merchandise imports",
        "fetcher": "fred",
        "code": "XTIMVA01INM667S",
        "scale": 1e-09,
        "units": "US$ billions per month, seasonally adjusted",
        "frequency": "Monthly",
        "source": "OECD Main Economic Indicators (international trade in goods), via FRED (Federal Reserve Bank of St. Louis)",
        "source_url": "https://fred.stlouisfed.org/series/XTIMVA01INM667S",
        "api_url": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=XTIMVA01INM667S",
        "transformation": "Divided by 1e9 to show US$ billions. Goods only.",
        "kind": "line",
    },
    {
        "id": "trade_balance",
        "title": "Goods trade balance",
        "fetcher": "fred_diff",
        "code": "XTEXVA01INM667S-XTIMVA01INM667S",
        "scale": 1e-09,
        "units": "US$ billions per month (negative = deficit)",
        "frequency": "Monthly",
        "source": "Calculated from the OECD export and import series above, via FRED",
        "source_url": "https://fred.stlouisfed.org/series/XTEXVA01INM667S",
        "api_url": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=XTEXVA01INM667S",
        "transformation": "Exports minus imports, in months where both are published; divided by 1e9.",
        "kind": "line_zero",
    },
    {
        "id": "current_account",
        "title": "Current account balance",
        "fetcher": "imf_datamapper",
        "code": "BCA_NGDPD",
        "units": "% of GDP",
        "frequency": "Annual (India fiscal year)",
        "source": "IMF, World Economic Outlook (DataMapper API)",
        "source_url": "https://www.imf.org/external/datamapper/BCA_NGDPD@WEO/IND",
        "api_url": "https://www.imf.org/external/datamapper/api/v1/BCA_NGDPD/IND",
        "transformation": "None. Negative = deficit. Years from the current calendar year onward are IMF projections and are drawn dashed.",
        "kind": "line_projection",
    },
    {
        "id": "inr_usd",
        "title": "Nominal exchange rate: rupees per US dollar",
        "fetcher": "fred",
        "code": "DEXINUS",
        "units": "Indian rupees per 1 US dollar (INR/USD)",
        "frequency": "Daily (business days); charted as monthly averages",
        "source": "Federal Reserve Board, H.10 release (noon buying rates in New York), via FRED",
        "source_url": "https://fred.stlouisfed.org/series/DEXINUS",
        "api_url": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXINUS",
        "transformation": "Quotation: price of one US dollar in rupees, so a RISE means the rupee DEPRECIATES. Daily values are averaged to months for the chart; the latest daily value is reported separately.",
        "kind": "line_fx",
    },
    {
        "id": "reer",
        "title": "Real effective exchange rate",
        "fetcher": "fred",
        "code": "RBINBIS",
        "scale": 1,
        "units": "Index, 2020 = 100 (broad basket of trading partners, CPI-based)",
        "frequency": "Monthly",
        "source": "Bank for International Settlements (BIS) effective exchange rate indices, via FRED",
        "source_url": "https://fred.stlouisfed.org/series/RBINBIS",
        "api_url": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=RBINBIS",
        "transformation": "None. Opposite convention to the INR/USD chart: a RISE means the rupee has APPRECIATED in real terms against India's trading partners (Indian goods become less price-competitive). The dotted line marks the 2020 base of 100.",
        "kind": "line_index",
    },
    {
        "id": "fx_reserves",
        "title": "Foreign exchange reserves (excluding gold)",
        "fetcher": "fred",
        "code": "TRESEGINM052N",
        "scale": 0.001,
        "units": "US$ billions, end of month",
        "frequency": "Monthly",
        "source": "IMF International Financial Statistics, via FRED (Federal Reserve Bank of St. Louis)",
        "source_url": "https://fred.stlouisfed.org/series/TRESEGINM052N",
        "api_url": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=TRESEGINM052N",
        "transformation": "Published in US$ millions; divided by 1,000 to show US$ billions. Not seasonally adjusted.",
        "kind": "line",
    },
]

SECTIONS = [
    ("Growth and trade flows", ["gdp_growth", "exports", "imports", "trade_balance"]),
    (
        "External balance and the rupee",
        ["current_account", "inr_usd", "reer", "fx_reserves"],
    ),
]

SERIES_BY_ID = {s["id"]: s for s in SERIES}
