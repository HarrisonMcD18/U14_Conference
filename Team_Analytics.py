import streamlit as st
import pandas as pd
import json
import os
import plotly.graph_objects as go
from plotly.subplots import make_subplots
 
# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Team Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)
 
# ─── Data ─────────────────────────────────────────────────────────────────────
GAMES_FILE = "games.json"
 
def load_games():
    if os.path.exists(GAMES_FILE):
        with open(GAMES_FILE) as f:
            return json.load(f)
    return []
 
# ─── Design tokens (matches Box_Score.py dark theme) ─────────────────────────
GOLD    = "#f0a500"
GOLD_DIM= "#a87200"
WHITE   = "#e8e4dc"
GREY    = "#888888"
DARK    = "#13131f"
DARKER  = "#0d0d1a"
PANEL   = "#1a1a2e"
RED     = "#e05555"
GREEN   = "#5dba5d"
BLUE    = "#4a8fff"
PURPLE  = "#9b6dff"
TEAL    = "#3dd6c8"
GRID    = "#1e1e2e"
 
# ─── CSS ──────────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Barlow:wght@300;400;500;600;700&display=swap');
 
*, body, [class*="css"] {{ font-family: 'Barlow', sans-serif; }}
.stApp {{ background: {DARKER}; color: {WHITE}; }}
[data-testid="stSidebar"] {{ background: #0a0a0f; }}
 
/* page title */
.page-title {{
    font-family: 'Bebas Neue', sans-serif;
    font-size: 44px;
    letter-spacing: 5px;
    color: {WHITE};
    line-height: 1;
    margin-bottom: 0;
}}
.page-sub {{
    font-size: 11px;
    letter-spacing: 3px;
    color: {GREY};
    text-transform: uppercase;
    margin-top: 2px;
    margin-bottom: 0;
}}
 
/* season summary bar */
.summary-bar {{
    background: {DARK};
    border: 1px solid {GRID};
    border-radius: 6px;
    padding: 20px 28px;
    display: flex;
    gap: 40px;
    align-items: center;
    margin-bottom: 28px;
}}
.sum-block {{ text-align: center; }}
.sum-val {{
    font-family: 'Bebas Neue', sans-serif;
    font-size: 38px;
    color: {GOLD};
    line-height: 1;
}}
.sum-label {{
    font-size: 10px;
    letter-spacing: 2px;
    color: {GREY};
    text-transform: uppercase;
    margin-top: 2px;
}}
.sum-divider {{
    width: 1px;
    height: 48px;
    background: {GRID};
}}
 
/* section header */
.sec {{
    font-family: 'Bebas Neue', sans-serif;
    font-size: 20px;
    letter-spacing: 3px;
    color: {GOLD};
    margin-bottom: 12px;
    margin-top: 8px;
}}
 
/* metric card grid */
.m-card {{
    background: {DARK};
    border: 1px solid {GRID};
    border-radius: 6px;
    padding: 16px 20px;
    height: 100%;
}}
.m-card-label {{
    font-size: 10px;
    letter-spacing: 2px;
    color: {GREY};
    text-transform: uppercase;
    margin-bottom: 6px;
}}
.m-card-val {{
    font-family: 'Bebas Neue', sans-serif;
    font-size: 40px;
    color: {WHITE};
    line-height: 1;
}}
.m-card-sub {{
    font-size: 11px;
    color: {GREY};
    margin-top: 4px;
}}
.m-card-trend-up   {{ color: {GREEN}; font-size: 11px; margin-top: 4px; font-weight: 600; }}
.m-card-trend-down {{ color: {RED};   font-size: 11px; margin-top: 4px; font-weight: 600; }}
.m-card-trend-flat {{ color: {GREY};  font-size: 11px; margin-top: 4px; }}
 
/* game detail card */
.game-card {{
    background: {DARK};
    border: 1px solid {GRID};
    border-left: 3px solid {GOLD};
    border-radius: 4px;
    padding: 14px 18px;
    margin-bottom: 10px;
}}
.game-card-opp {{
    font-weight: 700;
    font-size: 15px;
    color: {WHITE};
    letter-spacing: 1px;
}}
.game-card-meta {{
    font-size: 11px;
    color: {GREY};
    letter-spacing: 1px;
    margin-top: 2px;
}}
.badge-w {{ color: {GREEN}; font-weight: 700; font-size: 13px; letter-spacing: 2px; }}
.badge-l {{ color: {RED};   font-weight: 700; font-size: 13px; letter-spacing: 2px; }}
 
/* drilldown stat rows */
.drill-row {{
    display: flex;
    justify-content: space-between;
    padding: 7px 0;
    border-bottom: 1px solid {GRID};
    font-size: 13px;
}}
.drill-label {{ color: {GREY}; }}
.drill-val   {{ color: {WHITE}; font-weight: 600; }}
 
/* tabs */
[data-baseweb="tab"] {{ font-weight: 600; letter-spacing: 1px; color: {GREY}; }}
[aria-selected="true"] {{ color: {GOLD} !important; }}
 
/* buttons */
.stButton > button {{
    background: {DARK} !important;
    color: {WHITE} !important;
    border: 1px solid {GRID} !important;
    border-radius: 4px !important;
    font-weight: 600 !important;
    letter-spacing: 1px;
}}
.stButton > button:hover {{
    border-color: {GOLD} !important;
    color: {GOLD} !important;
}}
 
/* selectbox */
[data-testid="stSelectbox"] > div > div {{
    background: {DARK} !important;
    border-color: {GRID} !important;
    color: {WHITE} !important;
}}
 
#MainMenu, footer, header {{ visibility: hidden; }}
</style>
""", unsafe_allow_html=True)
 
 
# ─── Chart helper ─────────────────────────────────────────────────────────────
def make_fig(height=300):
    fig = go.Figure()
    fig.update_layout(
        paper_bgcolor=DARK,
        plot_bgcolor=DARK,
        font=dict(family="Barlow", color=GREY, size=11),
        margin=dict(l=12, r=16, t=64, b=40),
        height=height,
        xaxis=dict(gridcolor=GRID, showgrid=True, zeroline=False,
                   tickfont=dict(size=10), tickangle=-20),
        yaxis=dict(gridcolor=GRID, showgrid=True, zeroline=False,
                   tickfont=dict(size=10)),
        showlegend=True,
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=10), orientation="h",
                    yanchor="top", y=1.18, xanchor="left", x=0),
    )
    return fig
 
def avg_line(fig, y_vals, label, color=GREY):
    avg = sum(y_vals) / len(y_vals)
    fig.add_hline(y=avg, line=dict(color=color, dash="dash", width=1),
                  annotation_text=f"avg {avg:.1f}",
                  annotation_font_color=color, annotation_font_size=10)
    return avg
 
def trend_arrow(vals):
    """Return (symbol, css_class) based on last 3 vs previous 3 games."""
    if len(vals) < 4:
        return "—", "m-card-trend-flat"
    recent = sum(vals[-3:]) / 3
    prev   = sum(vals[:-3][-3:]) / max(len(vals[:-3][-3:]), 1)
    if recent > prev * 1.03:
        return "▲ improving", "m-card-trend-up"
    elif recent < prev * 0.97:
        return "▼ declining", "m-card-trend-down"
    return "● steady", "m-card-trend-flat"
 
 
# ══════════════════════════════════════════════════════════════════════════════
#  LOAD & PREPARE DATA
# ══════════════════════════════════════════════════════════════════════════════
raw = load_games()
 
st.markdown('<p class="page-title">TEAM ANALYTICS</p>', unsafe_allow_html=True)
st.markdown('<p class="page-sub">Newcastle Eagles U14 · Season Overview</p>', unsafe_allow_html=True)
 
if not raw:
    st.markdown("<br>", unsafe_allow_html=True)
    st.info("No games recorded yet. Head to the Box Score tracker to log your first game.")
    st.stop()
 
# Build flat dataframe
rows = []
for i, g in enumerate(raw):
    k   = g.get("kpi_metrics", {})
    tt  = g.get("team_totals", {})
    ast = k.get("ast_to_ratio")
    rows.append({
        "game_num":   i + 1,
        "label":      f"G{i+1} {g['opponent'][:8]}",
        "date":       g["date"],
        "opponent":   g["opponent"],
        "location":   g["location"],
        "pts_for":    g.get("pts_for", 0),
        "pts_against":g.get("pts_against", 0),
        "result":     "W" if g.get("pts_for", 0) > g.get("pts_against", 0) else "L",
        "pace":       k.get("pace", 0),
        "ast_to":     ast if ast is not None else 0,
        "ast_to_raw": ast,
        "to":         k.get("total_turnovers", 0),
        "to_gen":     k.get("turnovers_generated", 0),
        "three_pct":  k.get("three_pct", 0),
        "three_made": g.get("three_made", 0),
        "three_att":  g.get("three_att", 0),
        "reb":        tt.get("REB", 0),
        "reb_off":    tt.get("REB_OFF", 0),
        "reb_def":    tt.get("REB_DEF", 0),
        "ast":        tt.get("AST", 0),
        "stl":        tt.get("STL", 0),
        "blk":        tt.get("BLK", 0),
        "ppg":        g.get("pts_for", 0),
    })
 
df = pd.DataFrame(rows)
n  = len(df)
wins = (df["result"] == "W").sum()
losses = n - wins
 
# ── Season summary bar ────────────────────────────────────────────────────────
avg_ppg     = df["pts_for"].mean()
avg_opp     = df["pts_against"].mean()
avg_pace    = df["pace"].mean()
avg_to      = df["to"].mean()
avg_3pct    = df["three_pct"].mean()
avg_ast_to  = df["ast_to"].mean()
avg_reb     = df["reb"].mean()
avg_to_gen  = df["to_gen"].mean()
pt_diff     = avg_ppg - avg_opp
 
st.markdown(f"""
<div class="summary-bar">
    <div class="sum-block">
        <div class="sum-val">{wins}–{losses}</div>
        <div class="sum-label">Record</div>
    </div>
    <div class="sum-divider"></div>
    <div class="sum-block">
        <div class="sum-val">{avg_ppg:.1f}</div>
        <div class="sum-label">Avg PPG</div>
    </div>
    <div class="sum-divider"></div>
    <div class="sum-block">
        <div class="sum-val" style="color:{'#5dba5d' if pt_diff >= 0 else '#e05555'}">
            {'+' if pt_diff >= 0 else ''}{pt_diff:.1f}
        </div>
        <div class="sum-label">Point Diff</div>
    </div>
    <div class="sum-divider"></div>
    <div class="sum-block">
        <div class="sum-val">{avg_pace:.1f}</div>
        <div class="sum-label">Avg Pace</div>
    </div>
    <div class="sum-divider"></div>
    <div class="sum-block">
        <div class="sum-val">{avg_ast_to:.2f}</div>
        <div class="sum-label">AST/TO</div>
    </div>
    <div class="sum-divider"></div>
    <div class="sum-block">
        <div class="sum-val">{avg_to:.1f}</div>
        <div class="sum-label">Avg TO</div>
    </div>
    <div class="sum-divider"></div>
    <div class="sum-block">
        <div class="sum-val">{avg_3pct:.1f}%</div>
        <div class="sum-label">3PT%</div>
    </div>
    <div class="sum-divider"></div>
    <div class="sum-block">
        <div class="sum-val">{avg_reb:.1f}</div>
        <div class="sum-label">Avg REB</div>
    </div>
    <div class="sum-divider"></div>
    <div class="sum-block">
        <div class="sum-val">{n}</div>
        <div class="sum-label">Games</div>
    </div>
</div>
""", unsafe_allow_html=True)
 
# ══════════════════════════════════════════════════════════════════════════════
#  TABS: OVERVIEW  |  DRILLDOWN
# ══════════════════════════════════════════════════════════════════════════════
tab_overview, tab_drill = st.tabs(["📈  Season Trends", "🔍  Game Drilldown"])
 
 
# ────────────────────────────────────────────────────────────────────────────
#  OVERVIEW TAB
# ────────────────────────────────────────────────────────────────────────────
with tab_overview:
 
    labels = df["label"].tolist()
 
    # ── Row 1: Scoring + Pace ────────────────────────────────────────────────
    st.markdown('<p class="sec">SCORING & TEMPO</p>', unsafe_allow_html=True)
    col1, col2 = st.columns(2, gap="medium")
 
    with col1:
        fig = make_fig()
        fig.update_layout(title=dict(text="Points For vs Against", font=dict(
            family="Bebas Neue", size=15, color=WHITE), x=0, y=1.0, yanchor="bottom", pad=dict(b=8)))
        fig.add_trace(go.Scatter(x=labels, y=df["pts_for"], name="Our pts",
            line=dict(color=GOLD, width=2.5), mode="lines+markers",
            marker=dict(size=7, symbol=["star" if r == "W" else "circle" for r in df["result"]])))
        fig.add_trace(go.Scatter(x=labels, y=df["pts_against"], name="Opp pts",
            line=dict(color=RED, width=2, dash="dot"), mode="lines+markers",
            marker=dict(size=6)))
        avg_line(fig, df["pts_for"].tolist(), "avg", GOLD_DIM)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
 
        t_sym, t_cls = trend_arrow(df["pts_for"].tolist())
        st.markdown(f'<p class="{t_cls}">Scoring trend: {t_sym}</p>', unsafe_allow_html=True)
 
    with col2:
        fig = make_fig()
        fig.update_layout(title=dict(text="Game Pace (Poss / 40 min)", font=dict(
            family="Bebas Neue", size=15, color=WHITE), x=0, y=1.0, yanchor="bottom", pad=dict(b=8)))
        fig.add_trace(go.Scatter(x=labels, y=df["pace"], name="Pace",
            line=dict(color=TEAL, width=2.5), mode="lines+markers",
            marker=dict(size=7),
            fill="tozeroy", fillcolor="rgba(61,214,200,0.06)"))
        avg_line(fig, df["pace"].tolist(), "avg", TEAL)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
 
        t_sym, t_cls = trend_arrow(df["pace"].tolist())
        st.markdown(f'<p class="{t_cls}">Pace trend: {t_sym}</p>', unsafe_allow_html=True)
 
    st.markdown("<br>", unsafe_allow_html=True)
 
    # ── Row 2: Turnover control ──────────────────────────────────────────────
    st.markdown('<p class="sec">TURNOVER CONTROL</p>', unsafe_allow_html=True)
    col3, col4 = st.columns(2, gap="medium")
 
    with col3:
        fig = make_fig()
        fig.update_layout(title=dict(text="AST / TO Ratio", font=dict(
            family="Bebas Neue", size=15, color=WHITE), x=0, y=1.0, yanchor="bottom", pad=dict(b=8)))
        bar_colors = [GREEN if v >= 1.0 else RED for v in df["ast_to"]]
        fig.add_trace(go.Bar(x=labels, y=df["ast_to"], name="AST/TO",
            marker_color=bar_colors, opacity=0.85,
            text=[f"{v:.2f}" for v in df["ast_to"]],
            textposition="outside", textfont=dict(size=10, color=GREY)))
        fig.add_hline(y=1.0, line=dict(color=GREY, dash="dash", width=1),
                      annotation_text="breakeven 1.0", annotation_font_color=GREY,
                      annotation_font_size=10)
        fig.update_layout(showlegend=False, yaxis=dict(range=[0, max(df["ast_to"].max() * 1.3, 2)]))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
 
        t_sym, t_cls = trend_arrow(df["ast_to"].tolist())
        st.markdown(f'<p class="{t_cls}">AST/TO trend: {t_sym}</p>', unsafe_allow_html=True)
 
    with col4:
        fig = make_fig()
        fig.update_layout(title=dict(text="Turnovers Committed vs Generated", font=dict(
            family="Bebas Neue", size=15, color=WHITE), x=0, y=1.0, yanchor="bottom", pad=dict(b=8)))
        fig.add_trace(go.Bar(x=labels, y=df["to"], name="Committed",
            marker_color=RED, opacity=0.8))
        fig.add_trace(go.Bar(x=labels, y=df["to_gen"], name="Generated",
            marker_color=GREEN, opacity=0.8))
        fig.update_layout(barmode="group")
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
 
        # TO margin
        to_margin = df["to_gen"] - df["to"]
        avg_margin = to_margin.mean()
        margin_cls = "m-card-trend-up" if avg_margin >= 0 else "m-card-trend-down"
        margin_sym = "▲" if avg_margin >= 0 else "▼"
        st.markdown(f'<p class="{margin_cls}">Avg TO margin: {margin_sym} {avg_margin:+.1f} per game</p>',
                    unsafe_allow_html=True)
 
    st.markdown("<br>", unsafe_allow_html=True)
 
    # ── Row 3: Defence + 3PT ─────────────────────────────────────────────────
    st.markdown('<p class="sec">DEFENCE & SHOOTING</p>', unsafe_allow_html=True)
    col5, col6 = st.columns(2, gap="medium")
 
    with col5:
        fig = make_fig()
        fig.update_layout(title=dict(text="Defensive Pressure (STL + TO Generated)", font=dict(
            family="Bebas Neue", size=15, color=WHITE), x=0, y=1.0, yanchor="bottom", pad=dict(b=8)))
        fig.add_trace(go.Scatter(x=labels, y=df["to_gen"], name="TO generated",
            line=dict(color=BLUE, width=2.5), mode="lines+markers", marker=dict(size=7)))
        fig.add_trace(go.Scatter(x=labels, y=df["stl"], name="Steals",
            line=dict(color=PURPLE, width=2, dash="dot"), mode="lines+markers",
            marker=dict(size=6)))
        avg_line(fig, df["to_gen"].tolist(), "avg TO gen", BLUE)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
 
        t_sym, t_cls = trend_arrow(df["to_gen"].tolist())
        st.markdown(f'<p class="{t_cls}">Defensive pressure trend: {t_sym}</p>', unsafe_allow_html=True)
 
    with col6:
        fig = make_fig()
        fig.update_layout(title=dict(text="3-Point Shooting %", font=dict(
            family="Bebas Neue", size=15, color=WHITE), x=0, y=1.0, yanchor="bottom", pad=dict(b=8)))
        fig.add_trace(go.Scatter(x=labels, y=df["three_pct"], name="3PT%",
            line=dict(color=GOLD, width=2.5), mode="lines+markers",
            marker=dict(size=7),
            fill="tozeroy", fillcolor="rgba(240,165,0,0.07)"))
        fig.add_hline(y=33.3, line=dict(color=GREY, dash="dash", width=1),
                      annotation_text="33% baseline", annotation_font_color=GREY,
                      annotation_font_size=10)
        fig.update_layout(yaxis=dict(range=[0, 100], ticksuffix="%"))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
 
        t_sym, t_cls = trend_arrow(df["three_pct"].tolist())
        st.markdown(f'<p class="{t_cls}">3PT% trend: {t_sym}</p>', unsafe_allow_html=True)
 
    st.markdown("<br>", unsafe_allow_html=True)
 
    # ── Row 4: Rebounding ────────────────────────────────────────────────────
    st.markdown('<p class="sec">REBOUNDING</p>', unsafe_allow_html=True)
    col7, col8 = st.columns(2, gap="medium")
 
    with col7:
        fig = make_fig()
        fig.update_layout(title=dict(text="Total Rebounds per Game", font=dict(
            family="Bebas Neue", size=15, color=WHITE), x=0, y=1.0, yanchor="bottom", pad=dict(b=8)))
        fig.add_trace(go.Bar(x=labels, y=df["reb_off"], name="Offensive",
            marker_color=GOLD, opacity=0.85))
        fig.add_trace(go.Bar(x=labels, y=df["reb_def"], name="Defensive",
            marker_color=BLUE, opacity=0.85))
        fig.update_layout(barmode="stack")
        avg_line(fig, df["reb"].tolist(), "avg total", GREY)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
 
        t_sym, t_cls = trend_arrow(df["reb"].tolist())
        st.markdown(f'<p class="{t_cls}">Rebounding trend: {t_sym}</p>', unsafe_allow_html=True)
 
    with col8:
        # Win/Loss breakdown across key metrics
        fig = make_fig(height=260)
        fig.update_layout(title=dict(text="Avg Stats: Wins vs Losses", font=dict(
            family="Bebas Neue", size=15, color=WHITE), x=0, y=1.0, yanchor="bottom", pad=dict(b=8)))
 
        w_df = df[df["result"] == "W"]
        l_df = df[df["result"] == "L"]
 
        metrics   = ["PPG", "TO", "AST/TO", "3PT%", "REB", "TO Gen"]
        w_vals = [
            w_df["pts_for"].mean() if len(w_df) else 0,
            w_df["to"].mean()      if len(w_df) else 0,
            w_df["ast_to"].mean()  if len(w_df) else 0,
            w_df["three_pct"].mean() if len(w_df) else 0,
            w_df["reb"].mean()     if len(w_df) else 0,
            w_df["to_gen"].mean()  if len(w_df) else 0,
        ]
        l_vals = [
            l_df["pts_for"].mean() if len(l_df) else 0,
            l_df["to"].mean()      if len(l_df) else 0,
            l_df["ast_to"].mean()  if len(l_df) else 0,
            l_df["three_pct"].mean() if len(l_df) else 0,
            l_df["reb"].mean()     if len(l_df) else 0,
            l_df["to_gen"].mean()  if len(l_df) else 0,
        ]
 
        fig.add_trace(go.Bar(name="Wins", x=metrics,
            y=[round(v, 1) for v in w_vals],
            marker_color=GREEN, opacity=0.85))
        fig.add_trace(go.Bar(name="Losses", x=metrics,
            y=[round(v, 1) for v in l_vals],
            marker_color=RED, opacity=0.85))
        fig.update_layout(barmode="group",
            xaxis=dict(tickangle=0, tickfont=dict(size=10)))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        st.markdown(f'<p class="m-card-trend-flat">Wins vs losses stat comparison</p>',
                    unsafe_allow_html=True)
 
    st.markdown("<br>", unsafe_allow_html=True)
 
    # ── Season averages summary cards ────────────────────────────────────────
    st.markdown('<p class="sec">SEASON AVERAGES</p>', unsafe_allow_html=True)
    card_data = [
        ("PPG",          f"{avg_ppg:.1f}",     f"Opp avg: {avg_opp:.1f}",      df["pts_for"].tolist()),
        ("Pace",         f"{avg_pace:.1f}",    "poss / 40 min",                df["pace"].tolist()),
        ("AST/TO",       f"{avg_ast_to:.2f}",  "playmaking ratio",             df["ast_to"].tolist()),
        ("Team TO",      f"{avg_to:.1f}",      "committed per game",           [-x for x in df["to"].tolist()]),
        ("TO Generated", f"{avg_to_gen:.1f}",  "defensive per game",           df["to_gen"].tolist()),
        ("3PT%",         f"{avg_3pct:.1f}%",   f"{df['three_made'].sum()}/{df['three_att'].sum()} att season",
                                                                                df["three_pct"].tolist()),
        ("Rebounds",     f"{avg_reb:.1f}",     f"Off {df['reb_off'].mean():.1f} / Def {df['reb_def'].mean():.1f}",
                                                                                df["reb"].tolist()),
        ("Steals",       f"{df['stl'].mean():.1f}", "per game",                df["stl"].tolist()),
    ]
    cols = st.columns(4, gap="medium")
    for i, (label, val, sub, trend_vals) in enumerate(card_data):
        with cols[i % 4]:
            t_sym, t_cls = trend_arrow(trend_vals)
            st.markdown(f"""
            <div class="m-card">
                <div class="m-card-label">{label}</div>
                <div class="m-card-val">{val}</div>
                <div class="m-card-sub">{sub}</div>
                <div class="{t_cls}">{t_sym}</div>
            </div>
            <br>
            """, unsafe_allow_html=True)
 
 
# ────────────────────────────────────────────────────────────────────────────
#  DRILLDOWN TAB
# ────────────────────────────────────────────────────────────────────────────
with tab_drill:
    st.markdown('<p class="sec">SELECT GAME</p>', unsafe_allow_html=True)
 
    game_labels = [
        f"G{r['game_num']} · {r['date']} · vs {r['opponent']} ({r['pts_for']}–{r['pts_against']}) {r['result']}"
        for _, r in df.iterrows()
    ]
    selected = st.selectbox("", range(len(game_labels)),
                            format_func=lambda i: game_labels[i],
                            label_visibility="collapsed")
 
    g_row = df.iloc[selected]
    g_raw = raw[selected]
    qt    = g_raw.get("quarters", {})
    tt    = g_raw.get("team_totals", {})
 
    result_col = GREEN if g_row["result"] == "W" else RED
    result_word = "WIN" if g_row["result"] == "W" else "LOSS"
 
    # ── Game header ──────────────────────────────────────────────────────────
    hc1, hc2, hc3 = st.columns([2, 1, 2], gap="medium")
 
    with hc1:
        st.markdown(f"""
        <div class="m-card">
            <div class="m-card-label">vs</div>
            <div style="font-family:'Bebas Neue',sans-serif;font-size:32px;color:{WHITE};letter-spacing:2px;line-height:1;">
                {g_row['opponent'].upper()}
            </div>
            <div class="m-card-sub">{g_row['date']} · {g_row['location']}</div>
        </div>
        """, unsafe_allow_html=True)
 
    with hc2:
        st.markdown(f"""
        <div class="m-card" style="text-align:center; border-color:{result_col};">
            <div style="font-family:'Bebas Neue',sans-serif;font-size:52px;color:{WHITE};line-height:1;">
                {int(g_row['pts_for'])}
            </div>
            <div style="font-size:13px;color:{GREY};">–</div>
            <div style="font-family:'Bebas Neue',sans-serif;font-size:36px;color:{GREY};line-height:1;">
                {int(g_row['pts_against'])}
            </div>
            <div style="color:{result_col};font-weight:700;font-size:13px;letter-spacing:3px;margin-top:6px;">
                {result_word}
            </div>
        </div>
        """, unsafe_allow_html=True)
 
    with hc3:
        st.markdown(f"""
        <div class="m-card">
            <div class="m-card-label">Quarter breakdown</div>
            <div style="display:flex;gap:16px;margin-top:8px;">
                {''.join(f'<div style="text-align:center;"><div style="font-family:Bebas Neue,sans-serif;font-size:26px;color:{GOLD};line-height:1;">{qt.get(q,0)}</div><div style="font-size:10px;letter-spacing:2px;color:{GREY};">{q}</div></div>' for q in ["Q1","Q2","Q3","Q4"])}
            </div>
        </div>
        """, unsafe_allow_html=True)
 
    st.markdown("<br>", unsafe_allow_html=True)
 
    # ── KPI strip for selected game vs season avg ────────────────────────────
    st.markdown('<p class="sec">GAME vs SEASON AVERAGE</p>', unsafe_allow_html=True)
 
    kpi_compare = [
        ("Pace",       g_row["pace"],      avg_pace,    "{:.1f}",  False),
        ("PPG",        g_row["pts_for"],   avg_ppg,     "{:.0f}",  False),
        ("AST/TO",     g_row["ast_to"],    avg_ast_to,  "{:.2f}",  False),
        ("TO",         g_row["to"],        avg_to,      "{:.0f}",  True),   # lower = better
        ("TO Gen",     g_row["to_gen"],    avg_to_gen,  "{:.0f}",  False),
        ("3PT%",       g_row["three_pct"], avg_3pct,    "{:.1f}%", False),
        ("Rebounds",   g_row["reb"],       avg_reb,     "{:.0f}",  False),
    ]
 
    kpi_cols = st.columns(len(kpi_compare), gap="small")
    for col, (label, game_val, season_avg, fmt, lower_better) in zip(kpi_cols, kpi_compare):
        with col:
            diff = game_val - season_avg
            better = (diff < 0) if lower_better else (diff > 0)
            worse  = (diff > 0) if lower_better else (diff < 0)
            val_color = GREEN if better else (RED if worse else WHITE)
            diff_str = f"{'+' if diff >= 0 else ''}{fmt.format(diff)}"
            st.markdown(f"""
            <div class="m-card" style="text-align:center; padding: 12px 8px;">
                <div class="m-card-label">{label}</div>
                <div style="font-family:'Bebas Neue',sans-serif;font-size:30px;color:{val_color};line-height:1;">
                    {fmt.format(game_val)}
                </div>
                <div style="font-size:10px;color:{GREY};margin-top:4px;">
                    avg {fmt.format(season_avg)}
                </div>
                <div style="font-size:11px;color:{val_color};font-weight:600;margin-top:2px;">
                    {diff_str}
                </div>
            </div>
            """, unsafe_allow_html=True)
 
    st.markdown("<br>", unsafe_allow_html=True)
 
    # ── Player breakdown for this game ───────────────────────────────────────
    players_data = g_raw.get("players", {})
    if players_data:
        st.markdown('<p class="sec">PLAYER BREAKDOWN</p>', unsafe_allow_html=True)
 
        p_rows = []
        for pname, pdata in players_data.items():
            t = pdata.get("totals", {})
            p_rows.append({
                "Player": pname,
                "MIN": t.get("MIN", 0),
                "PTS": t.get("PTS", 0),
                "REB": t.get("REB", t.get("REB_OFF", 0) + t.get("REB_DEF", 0)),
                "AST": t.get("AST", 0),
                "TO":  t.get("TO", 0),
                "STL": t.get("STL", 0),
                "BLK": t.get("BLK", 0),
                "PF":  t.get("PF", 0),
            })
 
        p_df = pd.DataFrame(p_rows).sort_values("PTS", ascending=False).reset_index(drop=True)
        st.dataframe(p_df, hide_index=True, use_container_width=True)
 
        # Top performers callouts
        if len(p_df) > 0:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<p class="sec">GAME STANDOUTS</p>', unsafe_allow_html=True)
            s1, s2, s3 = st.columns(3, gap="medium")
            with s1:
                top_scorer = p_df.loc[p_df["PTS"].idxmax()]
                st.markdown(f"""
                <div class="m-card">
                    <div class="m-card-label">Top Scorer</div>
                    <div style="font-family:'Bebas Neue',sans-serif;font-size:22px;color:{GOLD};">
                        {top_scorer['Player']}
                    </div>
                    <div style="font-family:'Bebas Neue',sans-serif;font-size:36px;color:{WHITE};line-height:1;">
                        {int(top_scorer['PTS'])} PTS
                    </div>
                </div>""", unsafe_allow_html=True)
            with s2:
                top_reb = p_df.loc[p_df["REB"].idxmax()]
                st.markdown(f"""
                <div class="m-card">
                    <div class="m-card-label">Top Rebounder</div>
                    <div style="font-family:'Bebas Neue',sans-serif;font-size:22px;color:{GOLD};">
                        {top_reb['Player']}
                    </div>
                    <div style="font-family:'Bebas Neue',sans-serif;font-size:36px;color:{WHITE};line-height:1;">
                        {int(top_reb['REB'])} REB
                    </div>
                </div>""", unsafe_allow_html=True)
            with s3:
                top_ast = p_df.loc[p_df["AST"].idxmax()]
                st.markdown(f"""
                <div class="m-card">
                    <div class="m-card-label">Top Playmaker</div>
                    <div style="font-family:'Bebas Neue',sans-serif;font-size:22px;color:{GOLD};">
                        {top_ast['Player']}
                    </div>
                    <div style="font-family:'Bebas Neue',sans-serif;font-size:36px;color:{WHITE};line-height:1;">
                        {int(top_ast['AST'])} AST
                    </div>
                </div>""", unsafe_allow_html=True)
 
    # ── Coach notes ──────────────────────────────────────────────────────────
    if g_raw.get("notes"):
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<p class="sec">COACH\'S NOTES</p>', unsafe_allow_html=True)
        st.markdown(f"""
        <div style="background:{DARK};border:1px solid {GRID};border-left:3px solid {GOLD};
            border-radius:4px;padding:16px 20px;font-size:14px;color:{WHITE};line-height:1.8;">
            {g_raw['notes']}
        </div>""", unsafe_allow_html=True)
 
    # ── Context stats ────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    with st.expander("Raw game context stats"):
        ctx = {
            "Possessions": g_raw.get("possessions", "—"),
            "Game length (mins)": g_raw.get("minutes", "—"),
            "3PT Made": g_raw.get("three_made", "—"),
            "3PT Attempted": g_raw.get("three_att", "—"),
            "TO Generated": g_raw.get("to_gen", "—"),
        }
        for k, v in ctx.items():
            st.markdown(f"""
            <div class="drill-row">
                <span class="drill-label">{k}</span>
                <span class="drill-val">{v}</span>
            </div>""", unsafe_allow_html=True)
 