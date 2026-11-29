"""India Macro Monitor: Streamlit dashboard.

Reads the CSV files in data/, which a scheduled GitHub Action refreshes (see fetch_data.py).
"""

from __future__ import annotations

import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from series_config import SECTIONS, SERIES, SERIES_BY_ID

DATA_DIR = Path(__file__).parent / "data"
IST = timezone(timedelta(hours=5, minutes=30))

# Style (one blue series per chart, recessive grid, text in text inks)
BLUE = "#257de0"
NAVY = "#1f3d7a"
INK = "#191919"
MUTED = "#666666"
GRID = "#e6e6e6"
BAND = "rgba(120,120,120,0.10)"

SHORT_SOURCE = {
    "gdp_growth": "IMF • World Economic Outlook",
    "exports": "OECD MEI via FRED",
    "imports": "OECD MEI via FRED",
    "trade_balance": "OECD MEI via FRED • calculated",
    "current_account": "IMF • World Economic Outlook",
    "inr_usd": "Federal Reserve Board H.10 via FRED",
    "reer": "BIS via FRED",
    "fx_reserves": "IMF IFS via FRED",
}

st.set_page_config(page_title="India Macro Monitor", page_icon="📈", layout="wide")
st.markdown(
    f"""
    <style>
      .block-container {{max-width: 1180px; padding-top: 2rem;}}
      .section-title {{font-size: 1.9rem; font-weight: 600; color: {NAVY}; margin: 0.2rem 0 0.6rem 0;}}
      .chart-title {{font-size: 1.05rem; font-weight: 700; color: {INK}; margin-bottom: 0;}}
      .chart-sub {{font-size: 0.78rem; color: {MUTED}; margin: 0 0 0.2rem 0; line-height: 1.3;}}
      .foot {{display: flex; justify-content: space-between; font-size: 0.72rem; color: {MUTED}; margin-top: -0.9rem;}}
      .foot b {{color: {NAVY}; font-size: 0.8rem;}}
      .refresh {{background: #f4f7fb; border-left: 4px solid {NAVY}; padding: 0.6rem 0.9rem; border-radius: 4px; font-size: 0.9rem;}}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------- Data ----------

def _mtime_key() -> float:
    return max((p.stat().st_mtime for p in DATA_DIR.glob("*")), default=0.0)


@st.cache_data(ttl=600)
def load_all(_key: float) -> tuple[dict, dict, pd.DataFrame]:
    meta = json.loads((DATA_DIR / "metadata.json").read_text()) if (DATA_DIR / "metadata.json").exists() else {}
    frames = {}
    for s in SERIES:
        path = DATA_DIR / f"{s['id']}.csv"
        if path.exists():
            frames[s["id"]] = pd.read_csv(path, parse_dates=["date"])
    log_path = DATA_DIR / "refresh_log.csv"
    log = pd.read_csv(log_path) if log_path.exists() else pd.DataFrame()
    return frames, meta, log


frames, meta, log = load_all(_mtime_key())


def fmt_time(iso: str | None) -> str:
    if not iso:
        return "never"
    t = datetime.fromisoformat(iso)
    return f"{t.strftime('%d %b %Y, %H:%M')} UTC ({t.astimezone(IST).strftime('%H:%M')} IST)"


# ---------- Header ----------

st.markdown(f"<div style='font-size:2.3rem;font-weight:700;color:{NAVY}'>India Macro Monitor</div>", unsafe_allow_html=True)
st.markdown(
    "**Question:** *As India grows fast, are imports outpacing exports, and what does that mean for the "
    "trade balance, the current account and the rupee?*"
)

last_ok = meta.get("last_successful_refresh_utc")
st.markdown(
    f"<div class='refresh'>🔄 <b>Last successful data refresh:</b> {fmt_time(last_ok)}"
    f" &nbsp;|&nbsp; Last refresh attempt: {fmt_time(meta.get('last_run_utc'))} ({meta.get('last_run_result', 'n/a')})"
    f"<br><span style='color:{MUTED};font-size:0.8rem'>The data are re-downloaded every day at 03:17 UTC by a scheduled GitHub Action. "
    "The refresh time is when the sources were last checked. It is separate from each chart's <i>latest observation date</i> "
    "(bottom right of each chart), which is when the source last published a new value.</span></div>",
    unsafe_allow_html=True,
)

if not frames:
    st.error("No data files yet. Run the 'Refresh data' GitHub Action (or `python fetch_data.py`) once.")
    st.stop()

with st.sidebar:
    st.header("Settings")
    this_year = date.today().year
    start_year = st.slider("Sample start", 2010, this_year - 2, 2016,
                           help="All charts share this start year. Annual IMF series run to 2030 (projections).")
    show_proj = st.checkbox("Show IMF projections", value=True)
    st.caption("Exchange-rate conventions: the nominal rate is rupees per 1 US dollar (INR/USD), so higher = weaker rupee. "
               "The BIS real effective exchange rate is an index where higher = stronger rupee.")


# ---------- Charts ----------

def base_fig(height: int = 230) -> go.Figure:
    fig = go.Figure()
    fig.update_layout(
        height=height, margin=dict(l=6, r=10, t=14, b=6), plot_bgcolor="white", paper_bgcolor="white",
        showlegend=False, hovermode="x unified", font=dict(size=11, color=MUTED),
        xaxis=dict(showgrid=False, linecolor="#bbbbbb", ticks="outside", tickcolor="#bbbbbb"),
        yaxis=dict(gridcolor=GRID, griddash="dash", zeroline=False, tickformat=".1f"),
    )
    return fig


def chart(sid: str) -> tuple[go.Figure, str]:
    s = SERIES_BY_ID[sid]
    df = frames[sid].copy()
    df = df[df["date"].dt.year >= start_year]
    fig = base_fig()
    hover = "%{y:.2f}"
    if s["kind"] != "line_projection":
        fig.update_xaxes(dtick="M24", tickformat="%Y")

    if s["kind"] == "line_projection":
        this_year = date.today().year
        actual = df[df["date"].dt.year < this_year]
        proj = df[df["date"].dt.year >= this_year]
        if not show_proj:
            proj = proj.iloc[0:0]
        fig.add_scatter(x=actual["date"].dt.year, y=actual["value"], mode="lines+markers", name="Actual / IMF estimate",
                        line=dict(color=BLUE, width=2), marker=dict(size=5), hovertemplate=hover)
        if not proj.empty and not actual.empty:
            bridge = pd.concat([actual.tail(1), proj])
            fig.add_scatter(x=bridge["date"].dt.year, y=bridge["value"], mode="lines+markers", name="IMF projection",
                            line=dict(color=BLUE, width=2, dash="dash"), marker=dict(size=5, symbol="circle-open"),
                            hovertemplate=hover)
        fig.update_xaxes(dtick=2)
        if sid in ("current_account", "gdp_growth"):
            fig.add_hline(y=0, line=dict(color="#999999", width=1))
        # footer: value for the current year (an IMF projection) if shown, else latest actual
        if show_proj and not df[df["date"].dt.year == this_year].empty:
            row = df[df["date"].dt.year == this_year].iloc[-1]
            foot = f"{row['value']:.1f} · {this_year} IMF projection"
        else:
            row = actual.iloc[-1]
            foot = f"{row['value']:.1f} · {row['date'].year}"
        return fig, foot

    if s["kind"] == "line_fx":
        monthly = df.set_index("date")["value"].resample("MS").mean().dropna().reset_index()
        fig.add_scatter(x=monthly["date"], y=monthly["value"], mode="lines", line=dict(color=BLUE, width=2),
                        name="Monthly average", hovertemplate=hover)
        fig.update_yaxes(rangemode="tozero")
        last = df.iloc[-1]
        return fig, f"{last['value']:.2f} · {last['date'].strftime('%d %b %Y')}"

    fig.add_scatter(x=df["date"], y=df["value"], mode="lines", line=dict(color=BLUE, width=2),
                    name=s["title"], hovertemplate=hover)
    if s["kind"] == "line_zero":
        fig.add_hline(y=0, line=dict(color="#999999", width=1))
    elif s["kind"] == "line_index":
        fig.add_hline(y=100, line=dict(color="#888888", width=1, dash="dot"))
    else:
        fig.update_yaxes(rangemode="tozero")
    last = df.iloc[-1]
    return fig, f"{last['value']:.1f} · {last['date'].strftime('%b %Y')}"


def card(sid: str) -> None:
    s = SERIES_BY_ID[sid]
    sub = s["units"]
    if s["kind"] == "line_projection" and show_proj:
        sub += " • dashed = IMF projection"
    if s["kind"] == "line_index":
        sub = "Index, 2020 = 100 (dotted) • higher = stronger rupee in real terms"
    if s["kind"] == "line_fx":
        sub = "Rupees per US dollar, monthly average • higher = weaker rupee"
    st.markdown(f"<p class='chart-title'>{s['title']}</p><p class='chart-sub'>{sub}</p>", unsafe_allow_html=True)
    if sid not in frames:
        st.warning("No data yet for this series.")
        return
    fig, foot = chart(sid)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False}, key=f"fig_{sid}")
    st.markdown(f"<div class='foot'><span>{SHORT_SOURCE[sid]}</span><b>{foot}</b></div>", unsafe_allow_html=True)
    m = meta.get("series", {}).get(sid, {})
    with st.expander("About this chart"):
        st.markdown(
            f"- **Units:** {s['units']}\n"
            f"- **Frequency:** {s['frequency']}\n"
            f"- **Source:** [{s['source']}]({s['source_url']})\n"
            f"- **Latest observation date:** {m.get('latest_obs', 'n/a')} (value {m.get('latest_value', 'n/a')})\n"
            f"- **Transformation:** {s['transformation']}\n"
            f"- **Refresh status:** {m.get('status', 'n/a')}"
        )


tab_dash, tab_data = st.tabs(["Dashboard", "Data, refresh log and verification"])

with tab_dash:
    for title, ids in SECTIONS:
        with st.container(border=True):
            st.markdown(f"<div class='section-title'>India · {title}</div>", unsafe_allow_html=True)
            for row in (ids[:2], ids[2:]):
                cols = st.columns(2, gap="large")
                for col, sid in zip(cols, row):
                    with col:
                        card(sid)
        st.write("")

    st.caption(
        "Notes: IMF national-accounts and balance-of-payments data for India follow the April–March fiscal year; "
        "the IMF labels FY2025-26 as 2025. Annual values from the current calendar year onward are IMF World Economic "
        "Outlook projections. Trade charts cover goods only; services exports (IT, business services) mostly show up in "
        "the current account. The nominal exchange rate is rupees per US dollar (higher = weaker rupee); the real "
        "effective rate is an index (higher = stronger rupee)."
    )

with tab_data:
    st.subheader("Latest observation for each series")
    rows = []
    for s in SERIES:
        m = meta.get("series", {}).get(s["id"], {})
        rows.append({
            "Indicator": s["title"], "Units": s["units"], "Frequency": s["frequency"].split(" (")[0],
            "Latest observation": m.get("latest_obs"), "Latest value": m.get("latest_value"),
            "Status": m.get("status"), "Source page (check here)": s["source_url"], "API used": s["api_url"],
        })
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True,
                 column_config={"Source page (check here)": st.column_config.LinkColumn(),
                                "API used": st.column_config.LinkColumn()})

    st.subheader("Refresh log (most recent first)")
    if log.empty:
        st.info("No refresh runs logged yet.")
    else:
        st.dataframe(log.iloc[::-1].head(80), hide_index=True, use_container_width=True)
        st.download_button("Download full refresh log (CSV)", log.to_csv(index=False), "refresh_log.csv", "text/csv")

    st.subheader("Download chart data")
    pick = st.selectbox("Series", [s["id"] for s in SERIES], format_func=lambda i: SERIES_BY_ID[i]["title"])
    if pick in frames:
        st.download_button(f"Download {pick}.csv", frames[pick].to_csv(index=False), f"{pick}.csv", "text/csv")
