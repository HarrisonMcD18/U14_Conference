import streamlit as st
import pandas as pd
import json
import os
from datetime import date
from copy import deepcopy
 
# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Box Score",
    page_icon="🏀",
    layout="wide",
    initial_sidebar_state="collapsed",
)
 
# ─── Data Files ───────────────────────────────────────────────────────────────
GAMES_FILE   = "games.json"
ROSTER_FILE  = "roster.json"
 
# ─── Helpers ──────────────────────────────────────────────────────────────────
def load_json(path, default):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return default
 
def save_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=2, default=str)
 
def empty_stat_row():
    return {"MIN": 0, "PTS": 0, "REB_OFF": 0, "REB_DEF": 0,
            "AST": 0, "TO": 0, "STL": 0, "BLK": 0, "PF": 0}
 
def sum_stats(rows):
    """Sum a list of stat dicts."""
    totals = empty_stat_row()
    for r in rows:
        for k in totals:
            totals[k] += r.get(k, 0)
    totals["REB"] = totals["REB_OFF"] + totals["REB_DEF"]
    return totals
 
def derive_team_metrics(game):
    """Return computed KPI metrics for use in analysis module."""
    ts = game["team_totals"]
    pts_for     = ts.get("PTS", 0)
    pts_against = game.get("pts_against", 0)
    possessions = game.get("possessions", 0)
    minutes     = game.get("minutes", 40)
    ast         = ts.get("AST", 0)
    to          = ts.get("TO", 0)
    to_gen      = game.get("to_gen", 0)
    three_made  = game.get("three_made", 0)
    three_att   = game.get("three_att", 0)
 
    pace      = round((possessions / minutes) * 40, 1) if minutes else 0
    ast_to    = round(ast / to, 2) if to > 0 else None
    three_pct = round((three_made / three_att) * 100, 1) if three_att else 0.0
 
    return {
        "pace": pace,
        "ppg": pts_for,
        "pts_against": pts_against,
        "ast_to_ratio": ast_to,
        "total_turnovers": to,
        "turnovers_generated": to_gen,
        "three_pct": three_pct,
    }
 
# ─── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Barlow:wght@300;400;500;600;700&display=swap');
 
*, body, [class*="css"] { font-family: 'Barlow', sans-serif; }
 
.stApp { background: #f5f2ed; color: #1a1a1a; }
 
[data-testid="stSidebar"] { background: #1a1a1a; }
 
/* ── Header ── */
.bs-header {
    background: #1a1a1a;
    color: #f5f2ed;
    padding: 28px 36px 20px;
    border-radius: 4px 4px 0 0;
    margin-bottom: 0;
}
.bs-team { font-family:'Bebas Neue',sans-serif; font-size:48px; letter-spacing:4px; color:#f0a500; line-height:1; }
.bs-meta { font-size:12px; letter-spacing:3px; color:#888; text-transform:uppercase; margin-top:2px; }
.bs-score-wrap { text-align:right; }
.bs-score { font-family:'Bebas Neue',sans-serif; font-size:72px; letter-spacing:2px; line-height:1; }
.bs-score-opp { color:#888; }
.bs-result-w { display:inline-block; background:#1f4a1f; color:#5dba5d; border:1px solid #5dba5d;
    padding:3px 12px; border-radius:2px; font-size:11px; font-weight:700; letter-spacing:3px; }
.bs-result-l { display:inline-block; background:#4a1f1f; color:#e05555; border:1px solid #e05555;
    padding:3px 12px; border-radius:2px; font-size:11px; font-weight:700; letter-spacing:3px; }
 
/* ── Quarter strip ── */
.qtr-strip {
    background: #111;
    padding: 10px 36px;
    display: flex;
    gap: 32px;
    align-items: center;
    font-family: 'Bebas Neue', sans-serif;
    letter-spacing: 2px;
    font-size: 15px;
    color: #888;
    margin-bottom: 0;
}
.qtr-val { color: #f5f2ed; font-size: 18px; }
 
/* ── Player table ── */
.bs-table-wrap {
    background: #fff;
    border: 1px solid #e0ddd8;
    border-radius: 0 0 4px 4px;
    overflow: hidden;
    margin-bottom: 24px;
}
.bs-table-head {
    background: #1a1a1a;
    color: #888;
    font-size: 10px;
    letter-spacing: 3px;
    text-transform: uppercase;
    padding: 8px 12px;
}
 
/* ── Section labels ── */
.sec-label {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 22px;
    letter-spacing: 3px;
    color: #1a1a1a;
    border-bottom: 2px solid #f0a500;
    padding-bottom: 4px;
    margin-bottom: 16px;
}
.sub-label {
    font-size: 11px;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #999;
    margin-bottom: 8px;
}
 
/* ── Totals row ── */
.totals-row {
    background: #1a1a1a;
    color: #f5f2ed;
    padding: 10px 16px;
    border-radius: 4px;
    display: flex;
    justify-content: space-between;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 1px;
    margin-top: 8px;
}
.totals-val { color: #f0a500; font-family: 'Bebas Neue', sans-serif; font-size: 18px; }
 
/* ── KPI pill ── */
.kpi-pill {
    background: #1a1a1a;
    color: #f5f2ed;
    border-radius: 4px;
    padding: 14px 18px;
    text-align: center;
}
.kpi-label { font-size: 10px; letter-spacing: 3px; text-transform: uppercase; color: #888; margin-bottom: 4px; }
.kpi-val   { font-family: 'Bebas Neue', sans-serif; font-size: 34px; color: #f0a500; line-height: 1; }
.kpi-sub   { font-size: 11px; color: #666; margin-top: 2px; }
 
/* ── Inputs ── */
[data-testid="stNumberInput"] input { background: #faf9f7 !important; border-color: #ddd !important; font-size:14px; }
[data-testid="stTextInput"] input   { background: #faf9f7 !important; border-color: #ddd !important; }
[data-testid="stSelectbox"] > div > div { background: #faf9f7 !important; border-color: #ddd !important; }
 
/* ── Buttons ── */
.stButton > button {
    background: #1a1a1a !important; color: #f5f2ed !important;
    border: none !important; border-radius: 3px !important;
    font-weight: 600 !important; letter-spacing: 1px;
}
.stButton > button:hover { background: #f0a500 !important; color: #1a1a1a !important; }
 
/* ── Tab styling ── */
[data-baseweb="tab"] { font-weight: 600; letter-spacing: 1px; }
 
/* ── Divider ── */
hr { border-color: #e0ddd8 !important; }
 
#MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)
 
 
# ─── Session State Init ───────────────────────────────────────────────────────
if "roster" not in st.session_state:
    st.session_state.roster = load_json(ROSTER_FILE, [])
 
if "player_stats" not in st.session_state:
    # {player_name: {q: stat_row}} for active game entry
    st.session_state.player_stats = {}
 
if "active_tab" not in st.session_state:
    st.session_state.active_tab = 0
 
 
# ══════════════════════════════════════════════════════════════════════════════
#  TOP NAV
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<p style="font-family:\'Bebas Neue\',sans-serif;font-size:36px;letter-spacing:4px;color:#1a1a1a;margin-bottom:0;">🏀 BOX SCORE TRACKER</p>', unsafe_allow_html=True)
st.markdown('<p style="font-size:11px;letter-spacing:3px;color:#999;text-transform:uppercase;margin-top:-8px;">U14 Basketball · Coaching System</p>', unsafe_allow_html=True)
 
tab_entry, tab_preview, tab_games, tab_roster = st.tabs([
    "📝  Game Entry", "📋  Box Score Preview", "📁  Saved Games", "👥  Roster"
])
 
 
# ══════════════════════════════════════════════════════════════════════════════
#  TAB: ROSTER MANAGEMENT
# ══════════════════════════════════════════════════════════════════════════════
with tab_roster:
    st.markdown('<p class="sec-label">SQUAD ROSTER</p>', unsafe_allow_html=True)
    st.caption("Add your players here first — they'll appear in every game entry.")
 
    col_add, col_list = st.columns([1, 2], gap="large")
 
    with col_add:
        with st.form("add_player_form", clear_on_submit=True):
            pname  = st.text_input("Player Name")
            pnum   = st.number_input("Jersey #", min_value=0, max_value=99, step=1)
            ppos   = st.selectbox("Position", ["PG", "SG", "SF", "PF", "C", "G", "F"])
            submitted = st.form_submit_button("Add Player", use_container_width=True)
            if submitted and pname.strip():
                roster = st.session_state.roster
                if not any(p["name"] == pname.strip() for p in roster):
                    roster.append({"name": pname.strip(), "number": int(pnum), "position": ppos})
                    save_json(ROSTER_FILE, roster)
                    st.success(f"Added #{int(pnum)} {pname.strip()}")
                else:
                    st.warning("Player already exists.")
 
    with col_list:
        roster = st.session_state.roster
        if roster:
            df_r = pd.DataFrame(roster)[["number", "name", "position"]].rename(
                columns={"number": "#", "name": "Name", "position": "Pos"})
            df_r = df_r.sort_values("#").reset_index(drop=True)
            st.dataframe(df_r, hide_index=True, use_container_width=True)
 
            remove_name = st.selectbox("Remove player", ["—"] + [p["name"] for p in roster])
            if st.button("Remove") and remove_name != "—":
                st.session_state.roster = [p for p in roster if p["name"] != remove_name]
                save_json(ROSTER_FILE, st.session_state.roster)
                st.success(f"Removed {remove_name}")
        else:
            st.info("No players yet — add your squad on the left.")
 
 
# ══════════════════════════════════════════════════════════════════════════════
#  TAB: GAME ENTRY
# ══════════════════════════════════════════════════════════════════════════════
with tab_entry:
    roster = st.session_state.roster
 
    if not roster:
        st.warning("⚠️ Add players to your roster first (Roster tab) before entering a game.")
        st.stop()
 
    st.markdown('<p class="sec-label">GAME DETAILS</p>', unsafe_allow_html=True)
 
    g1, g2, g3, g4 = st.columns(4)
    with g1:
        game_date = st.date_input("Date", value=date.today(), key="gd")
    with g2:
        opponent = st.text_input("Opponent", placeholder="e.g. Teesside Tigers", key="opp")
    with g3:
        location = st.selectbox("Location", ["Home", "Away", "Neutral"], key="loc")
    with g4:
        pts_against = st.number_input("Opponent Final Score", min_value=0, max_value=200, value=0, step=1, key="pta")
 
    st.markdown('<p class="sec-label" style="margin-top:16px;">QUARTER SCORES</p>', unsafe_allow_html=True)
    qc1, qc2, qc3, qc4, qc5 = st.columns(5)
    with qc1: q1 = st.number_input("Q1", 0, 100, 0, key="q1")
    with qc2: q2 = st.number_input("Q2", 0, 100, 0, key="q2")
    with qc3: q3 = st.number_input("Q3", 0, 100, 0, key="q3")
    with qc4: q4 = st.number_input("Q4", 0, 100, 0, key="q4")
    with qc5:
        total_pts = q1 + q2 + q3 + q4
        st.metric("Total", total_pts)
 
    st.markdown('<p class="sec-label" style="margin-top:16px;">TEAM CONTEXT STATS</p>', unsafe_allow_html=True)
    tc1, tc2, tc3, tc4 = st.columns(4)
    with tc1: possessions = st.number_input("Total Possessions", 0, 200, 60, key="poss")
    with tc2: minutes     = st.number_input("Game Length (mins)", 1, 60, 40, key="mins")
    with tc3: three_made  = st.number_input("3PT Made (Team)", 0, 50, 0, key="3m")
    with tc4: three_att   = st.number_input("3PT Attempted (Team)", 0, 50, 0, key="3a")
 
    tc5, tc6 = st.columns([1, 3])
    with tc5: to_gen = st.number_input("Turnovers Generated (Defensive)", 0, 100, 0, key="tog",
                                       help="Steals + forced opponent TOs")
 
    # ── Player stat entry ──────────────────────────────────────────────────
    st.markdown('<p class="sec-label" style="margin-top:16px;">PLAYER STATS</p>', unsafe_allow_html=True)
    st.caption("Enter per-quarter stats for each player. Totals calculate automatically.")
 
    # Choose active players for this game
    all_names = [p["name"] for p in roster]
    active_players = st.multiselect(
        "Players in this game",
        all_names,
        default=all_names,
        key="active_players"
    )
 
    STATS = ["MIN", "PTS", "REB_OFF", "REB_DEF", "AST", "TO", "STL", "BLK", "PF"]
    STAT_LABELS = ["MIN", "PTS", "O.REB", "D.REB", "AST", "TO", "STL", "BLK", "PF"]
 
    # Initialise session store for players
    for name in active_players:
        if name not in st.session_state.player_stats:
            st.session_state.player_stats[name] = {q: empty_stat_row() for q in [1, 2, 3, 4]}
 
    player_game_totals = {}  # name -> total stat dict
 
    for name in active_players:
        player = next((p for p in roster if p["name"] == name), {})
        num    = player.get("number", "—")
        pos    = player.get("position", "")
 
        with st.expander(f"#{num}  {name}  ·  {pos}", expanded=False):
            q_totals_per_stat = {s: 0 for s in STATS}
 
            qcols = st.columns(4)
            for qi, qcol in enumerate(qcols, start=1):
                with qcol:
                    st.markdown(f'<p class="sub-label">Quarter {qi}</p>', unsafe_allow_html=True)
                    for stat, label in zip(STATS, STAT_LABELS):
                        key = f"{name}_Q{qi}_{stat}"
                        val = st.number_input(
                            label, min_value=0, max_value=99,
                            value=st.session_state.player_stats[name][qi].get(stat, 0),
                            step=1, key=key
                        )
                        st.session_state.player_stats[name][qi][stat] = val
                        q_totals_per_stat[stat] += val
 
            # Show row totals
            reb_total = q_totals_per_stat["REB_OFF"] + q_totals_per_stat["REB_DEF"]
            trow_parts = " &nbsp;·&nbsp; ".join(
                [f"MIN <span class='totals-val'>{q_totals_per_stat['MIN']}</span>",
                 f"PTS <span class='totals-val'>{q_totals_per_stat['PTS']}</span>",
                 f"REB <span class='totals-val'>{reb_total}</span> ({q_totals_per_stat['REB_OFF']}/{q_totals_per_stat['REB_DEF']})",
                 f"AST <span class='totals-val'>{q_totals_per_stat['AST']}</span>",
                 f"TO <span class='totals-val'>{q_totals_per_stat['TO']}</span>",
                 f"STL <span class='totals-val'>{q_totals_per_stat['STL']}</span>",
                 f"BLK <span class='totals-val'>{q_totals_per_stat['BLK']}</span>",
                 f"PF <span class='totals-val'>{q_totals_per_stat['PF']}</span>"]
            )
            st.markdown(f'<div class="totals-row">{trow_parts}</div>', unsafe_allow_html=True)
 
            player_game_totals[name] = {**q_totals_per_stat, "REB": reb_total}
 
    # ── Team totals ────────────────────────────────────────────────────────
    if player_game_totals:
        st.markdown('<p class="sec-label" style="margin-top:20px;">LIVE TEAM TOTALS</p>', unsafe_allow_html=True)
        team_agg = {s: sum(player_game_totals[n].get(s, 0) for n in player_game_totals) for s in STATS}
        team_agg["REB"] = team_agg["REB_OFF"] + team_agg["REB_DEF"]
 
        tc = st.columns(9)
        for col, (s, l) in zip(tc, zip(STATS, STAT_LABELS)):
            with col:
                v = team_agg[s]
                extra = ""
                if s == "REB_OFF": l, v, extra = "O.REB", team_agg["REB_OFF"], ""
                if s == "REB_DEF": l, v, extra = "D.REB", team_agg["REB_DEF"], ""
                st.markdown(f"""
                <div class="kpi-pill">
                    <div class="kpi-label">{l}</div>
                    <div class="kpi-val">{v}</div>
                </div>""", unsafe_allow_html=True)
        st.markdown("")
 
    # ── Coach notes ────────────────────────────────────────────────────────
    st.markdown('<p class="sec-label" style="margin-top:16px;">COACH\'S NOTES</p>', unsafe_allow_html=True)
    notes = st.text_area("", placeholder="Key observations, standout performances, areas to address…", height=90, key="notes")
 
    st.markdown("")
    save_col, _ = st.columns([1, 3])
    with save_col:
        if st.button("💾  Save Game to Database", use_container_width=True):
            if not opponent.strip():
                st.error("Please enter an opponent name.")
            else:
                team_totals_save = {
                    s: sum(player_game_totals[n].get(s, 0) for n in player_game_totals)
                    for s in STATS
                } if player_game_totals else empty_stat_row()
                team_totals_save["REB"] = team_totals_save["REB_OFF"] + team_totals_save["REB_DEF"]
 
                game_record = {
                    # ── identifiers ──
                    "date":        str(game_date),
                    "opponent":    opponent.strip(),
                    "location":    location,
                    # ── scores ──
                    "pts_for":     total_pts,
                    "pts_against": pts_against,
                    "quarters":    {"Q1": q1, "Q2": q2, "Q3": q3, "Q4": q4},
                    # ── context ──
                    "possessions": possessions,
                    "minutes":     minutes,
                    "three_made":  three_made,
                    "three_att":   three_att,
                    "to_gen":      to_gen,
                    # ── aggregates ──
                    "team_totals": team_totals_save,
                    # ── player breakdowns ──
                    "players": {
                        name: {
                            "totals": player_game_totals[name],
                            "quarters": st.session_state.player_stats[name],
                        }
                        for name in active_players
                    },
                    # ── derived KPIs (for analysis module) ──
                    "notes": notes,
                }
                game_record["kpi_metrics"] = derive_team_metrics(game_record)
 
                games = load_json(GAMES_FILE, [])
                games.append(game_record)
                save_json(GAMES_FILE, games)
 
                # Clear player stats for next game
                st.session_state.player_stats = {}
                st.success(f"✅ Game vs {opponent.strip()} saved — {total_pts}–{pts_against}")
                st.balloons()
 
 
# ══════════════════════════════════════════════════════════════════════════════
#  TAB: BOX SCORE PREVIEW
# ══════════════════════════════════════════════════════════════════════════════
with tab_preview:
    games_all = load_json(GAMES_FILE, [])
 
    if not games_all:
        st.info("No saved games yet. Enter and save a game first.")
    else:
        game_labels = [
            f"{g['date']} · vs {g['opponent']} ({g['pts_for']}–{g['pts_against']})"
            for g in games_all
        ]
        selected_idx = st.selectbox("Select game", range(len(games_all)),
                                    format_func=lambda i: game_labels[i],
                                    index=len(games_all) - 1)
        g = games_all[selected_idx]
        kpi = g.get("kpi_metrics", {})
        result = "W" if g["pts_for"] > g["pts_against"] else "L"
        result_html = f'<span class="bs-result-w">WIN</span>' if result == "W" else f'<span class="bs-result-l">LOSS</span>'
        loc_icon = {"Home": "🏠", "Away": "✈️", "Neutral": "⚖️"}.get(g["location"], "")
        qt = g.get("quarters", {})
 
        # ── Header ──────────────────────────────────────────────────────────
        st.markdown(f"""
        <div class="bs-header">
            <div style="display:flex;justify-content:space-between;align-items:flex-end;">
                <div>
                    <div class="bs-team">U14 SQUAD</div>
                    <div class="bs-meta">{loc_icon} {g['location'].upper()} · {g['date']} · vs {g['opponent'].upper()}</div>
                    <div style="margin-top:10px;">{result_html}</div>
                </div>
                <div class="bs-score-wrap">
                    <span class="bs-score">{g['pts_for']}</span>
                    <span class="bs-score bs-score-opp"> – {g['pts_against']}</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
 
        # ── Quarter strip ────────────────────────────────────────────────────
        st.markdown(f"""
        <div class="qtr-strip">
            <span>Q1 <span class="qtr-val">{qt.get('Q1',0)}</span></span>
            <span>Q2 <span class="qtr-val">{qt.get('Q2',0)}</span></span>
            <span>Q3 <span class="qtr-val">{qt.get('Q3',0)}</span></span>
            <span>Q4 <span class="qtr-val">{qt.get('Q4',0)}</span></span>
            <span style="margin-left:auto; color:#f0a500;">
                FINAL &nbsp;<span class="qtr-val">{g['pts_for']} – {g['pts_against']}</span>
            </span>
        </div>
        """, unsafe_allow_html=True)
 
        # ── Player table ─────────────────────────────────────────────────────
        st.markdown('<div class="bs-table-wrap">', unsafe_allow_html=True)
        st.markdown("""
        <div class="bs-table-head">
            PLAYER STATS · FULL GAME
        </div>""", unsafe_allow_html=True)
 
        players_data = g.get("players", {})
        if players_data:
            rows = []
            roster_lookup = {p["name"]: p for p in load_json(ROSTER_FILE, [])}
            for name, pdata in players_data.items():
                t = pdata.get("totals", empty_stat_row())
                info = roster_lookup.get(name, {})
                rows.append({
                    "#":    info.get("number", "—"),
                    "Player": name,
                    "Pos":  info.get("position", "—"),
                    "MIN":  t.get("MIN", 0),
                    "PTS":  t.get("PTS", 0),
                    "REB":  t.get("REB", t.get("REB_OFF", 0) + t.get("REB_DEF", 0)),
                    "O.REB": t.get("REB_OFF", 0),
                    "D.REB": t.get("REB_DEF", 0),
                    "AST":  t.get("AST", 0),
                    "TO":   t.get("TO", 0),
                    "STL":  t.get("STL", 0),
                    "BLK":  t.get("BLK", 0),
                    "PF":   t.get("PF", 0),
                })
 
            # Team totals row
            tt = g.get("team_totals", {})
            rows.append({
                "#": "", "Player": "TEAM TOTALS", "Pos": "",
                "MIN":   tt.get("MIN", 0),
                "PTS":   tt.get("PTS", 0),
                "REB":   tt.get("REB", 0),
                "O.REB": tt.get("REB_OFF", 0),
                "D.REB": tt.get("REB_DEF", 0),
                "AST":   tt.get("AST", 0),
                "TO":    tt.get("TO", 0),
                "STL":   tt.get("STL", 0),
                "BLK":   tt.get("BLK", 0),
                "PF":    tt.get("PF", 0),
            })
 
            df_box = pd.DataFrame(rows)
            st.dataframe(df_box, hide_index=True, use_container_width=True, height=400)
 
        st.markdown('</div>', unsafe_allow_html=True)
 
        # ── KPI strip ────────────────────────────────────────────────────────
        st.markdown('<p class="sec-label" style="margin-top:20px;">GAME KPI METRICS</p>', unsafe_allow_html=True)
        ast_to_val = f"{kpi.get('ast_to_ratio'):.2f}" if kpi.get("ast_to_ratio") is not None else "∞"
        kpi_items = [
            ("PACE", kpi.get("pace", "—"), "poss / 40 min"),
            ("PPG", kpi.get("ppg", "—"), "points scored"),
            ("OPP PTS", kpi.get("pts_against", "—"), "points conceded"),
            ("AST / TO", ast_to_val, "ratio"),
            ("TEAM TO", kpi.get("total_turnovers", "—"), "committed"),
            ("TO GEN", kpi.get("turnovers_generated", "—"), "generated"),
            ("3PT%", f"{kpi.get('three_pct', 0)}%", f"{g.get('three_made',0)}/{g.get('three_att',0)} att"),
        ]
        kpi_cols = st.columns(len(kpi_items))
        for col, (lbl, val, sub) in zip(kpi_cols, kpi_items):
            with col:
                st.markdown(f"""
                <div class="kpi-pill">
                    <div class="kpi-label">{lbl}</div>
                    <div class="kpi-val">{val}</div>
                    <div class="kpi-sub">{sub}</div>
                </div>""", unsafe_allow_html=True)
 
        # ── Notes ────────────────────────────────────────────────────────────
        if g.get("notes"):
            st.markdown('<p class="sec-label" style="margin-top:20px;">COACH\'S NOTES</p>', unsafe_allow_html=True)
            st.markdown(f'<div style="background:#fff;border:1px solid #e0ddd8;border-radius:4px;padding:16px 20px;font-size:14px;color:#444;line-height:1.7;">{g["notes"]}</div>', unsafe_allow_html=True)
 
        st.markdown("")
        st.info("📸 **To share this box score:** Use Snipping Tool (Win) / Cmd+Shift+4 (Mac), or File → Print → Save as PDF in your browser.")
 
 
# ══════════════════════════════════════════════════════════════════════════════
#  TAB: SAVED GAMES
# ══════════════════════════════════════════════════════════════════════════════
with tab_games:
    games_all = load_json(GAMES_FILE, [])
    st.markdown('<p class="sec-label">ALL SAVED GAMES</p>', unsafe_allow_html=True)
 
    if not games_all:
        st.info("No games saved yet.")
    else:
        summary_rows = []
        for g in games_all:
            k = g.get("kpi_metrics", {})
            ast_to = k.get("ast_to_ratio")
            summary_rows.append({
                "Date":     g["date"],
                "Opponent": g["opponent"],
                "Loc":      g["location"],
                "Score":    f"{g['pts_for']}–{g['pts_against']}",
                "W/L":      "W" if g["pts_for"] > g["pts_against"] else "L",
                "Pace":     k.get("pace", "—"),
                "AST/TO":   f"{ast_to:.2f}" if ast_to is not None else "∞",
                "Team TO":  k.get("total_turnovers", "—"),
                "TO Gen":   k.get("turnovers_generated", "—"),
                "3PT%":     f"{k.get('three_pct', 0)}%",
            })
        df_sum = pd.DataFrame(summary_rows)
        st.dataframe(df_sum, hide_index=True, use_container_width=True)
 
        st.markdown("---")
        with st.expander("⚠️ Data Management"):
            st.warning("Permanently removes the most recently saved game.")
            if st.button("🗑️ Remove Last Game"):
                games_all.pop()
                save_json(GAMES_FILE, games_all)
                st.success("Last game removed. Refresh to update.")