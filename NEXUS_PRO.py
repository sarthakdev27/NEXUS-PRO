
import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
from datetime import datetime, time
from io import BytesIO
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

st.set_page_config(
    
# ===== THEME CONTROLLER =====

if "theme" not in st.session_state:
    st.session_state.theme = "Dark"

st.session_state.theme = st.session_state.get(
    "theme", "Dark"
)

    page_title="NEXUS PRO",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB = "nexus_pro.db"

DAYS = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]

PALETTE = {
    "Purple": "#A78BFA",
    "Blue": "#60A5FA",
    "Green": "#34D399",
    "Orange": "#FB923C",
    "Pink": "#F472B6",
    "Cyan": "#22D3EE",
    "Red": "#F87171"
}

# DATABASE

def connect():
    return sqlite3.connect(DB)

def initialize():
    with connect() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS classes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                day TEXT,
                subject TEXT,
                start TEXT,
                end TEXT,
                teacher TEXT,
                room TEXT,
                color TEXT
            )
        """)

initialize()

def get_data():
    with connect() as con:
        return pd.read_sql_query(
            "SELECT * FROM classes ORDER BY day, start",
            con
        )

def add_class(day, subject, start, end, teacher, room, color):
    with connect() as con:
        con.execute("""
            INSERT INTO classes
            (day, subject, start, end, teacher, room, color)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (day, subject, start, end, teacher, room, color))

def remove_class(cid):
    with connect() as con:
        con.execute("DELETE FROM classes WHERE id=?", (cid,))

def edit_class(cid, day, subject, start, end, teacher, room, color):
    with connect() as con:
        con.execute("""
            UPDATE classes
            SET day=?, subject=?, start=?, end=?,
                teacher=?, room=?, color=?
            WHERE id=?
        """, (day, subject, start, end, teacher, room, color, cid))

def has_conflict(day, start, end, exclude=None):
    data = get_data()
    data = data[data["day"] == day]

    for _, row in data.iterrows():
        if exclude is not None and row["id"] == exclude:
            continue

        if start < row["end"] and end > row["start"]:
            return True

    return False

def duration(start, end):
    a = datetime.strptime(start, "%H:%M")
    b = datetime.strptime(end, "%H:%M")
    return (b - a).total_seconds() / 3600

# PDF EXPORT

def create_pdf(data):
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4)
    )

    styles = getSampleStyleSheet()

    elements = [
        Paragraph("NEXUS PRO - WEEKLY TIMETABLE", styles["Title"]),
        Spacer(1, 20)
    ]

    rows = [[
        "Day", "Subject", "Start", "End", "Teacher", "Room"
    ]]

    for _, r in data.iterrows():
        rows.append([
            r["day"],
            r["subject"],
            r["start"],
            r["end"],
            r["teacher"] or "-",
            r["room"] or "-"
        ])

    table = Table(rows, repeatRows=1)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#31205E")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F1F5F9")),
        ("TEXTCOLOR", (0, 1), (-1, -1), colors.HexColor("#111827")),
        ("GRID", (0, 0), (-1, -1), .5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 9)
    ]))

    elements.append(table)
    doc.build(elements)

    buffer.seek(0)
    return buffer

# PREMIUM UI STYLING

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
    --background: #080B14;
    --panel: #111827;
    --border: rgba(255,255,255,.09);
}

html, body, [data-testid="stAppViewContainer"] {
    background: var(--background);
    color: #F8FAFC;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: #0D1220;
    border-right: 1px solid var(--border);
}

h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    letter-spacing: -1px;
}

.hero {
    background: linear-gradient(120deg,#26194C,#192B53,#103444);
    border: 1px solid rgba(167,139,250,.25);
    padding: 32px;
    border-radius: 22px;
    margin-bottom: 24px;
}

.hero small {
    color: #C4B5FD;
    font-weight: 800;
    letter-spacing: 2px;
}

.hero h1 {
    color: white;
    font-size: 35px;
    margin: 12px 0;
}

.hero p {
    color: #CBD5E1;
}

.metric {
    background: linear-gradient(145deg,#172136,#101725);
    border: 1px solid var(--border);
    border-radius: 17px;
    padding: 20px;
    min-height: 125px;
}

.metric-label {
    color: #94A3B8;
    font-size: 12px;
    font-weight: 700;
}

.metric-value {
    font-family: 'Space Grotesk';
    color: white;
    font-size: 30px;
    font-weight: 700;
    margin-top: 10px;
}

.metric-sub {
    color: #A78BFA;
    font-size: 11px;
    margin-top: 5px;
}

.class-card {
    background: #121B2D;
    border: 1px solid var(--border);
    border-left: 4px solid #A78BFA;
    border-radius: 13px;
    padding: 15px;
    margin: 9px 0;
    transition: .2s;
}

.class-card:hover {
    background: #19243A;
    transform: translateY(-2px);
}

.class-time {
    color: #A78BFA;
    font-size: 11px;
    font-weight: 800;
}

.class-name {
    color: white;
    font-size: 16px;
    font-weight: 700;
    margin: 7px 0;
}

.class-info {
    color: #94A3B8;
    font-size: 11px;
}

.day-title {
    color: #C4B5FD;
    font-size: 14px;
    font-weight: 800;
    padding-bottom: 10px;
    border-bottom: 1px solid var(--border);
    margin-top: 18px;
}

div.stButton > button {
    border-radius: 10px;
    font-weight: 700;
    transition: .2s;
}

div.stButton > button:hover {
    border-color: #A78BFA;
    color: #C4B5FD;
}

div[data-testid="stMetric"] {
    background: #121B2D;
    border: 1px solid var(--border);
    border-radius: 13px;
    padding: 14px;
}

hr {
    border-color: var(--border);
}

/* ===== NEXUS PRO ANIMATION ENGINE ===== */

html {
    scroll-behavior: smooth;
}

.stApp {
    animation: appFade 1s ease both;
}

@keyframes appFade {
    from {
        opacity: 0;
        transform: translateY(12px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* Animated background glow */

[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(
            circle at 10% 10%,
            rgba(124,58,237,.13),
            transparent 35%
        ),
        radial-gradient(
            circle at 90% 80%,
            rgba(6,182,212,.10),
            transparent 35%
        ),
        #080B14;
    background-size: 150% 150%;
    animation: backgroundMove 12s ease infinite alternate;
}

@keyframes backgroundMove {
    from {
        background-position: 0% 0%;
    }
    to {
        background-position: 100% 100%;
    }
}

/* Hero animation */

.hero {
    position: relative;
    overflow: hidden;
    animation: heroEnter .8s cubic-bezier(.2,.8,.2,1);
    box-shadow: 0 10px 45px rgba(124,58,237,.10);
}

.hero::before {
    content: "";
    position: absolute;
    top: -100%;
    left: -50%;
    width: 40%;
    height: 300%;
    background: linear-gradient(
        90deg,
        transparent,
        rgba(255,255,255,.12),
        transparent
    );
    transform: rotate(25deg);
    animation: heroShine 6s ease-in-out infinite;
}

@keyframes heroShine {
    0%, 65% { left: -60%; }
    100% { left: 150%; }
}

@keyframes heroEnter {
    from {
        opacity: 0;
        transform: translateY(25px) scale(.98);
    }
    to {
        opacity: 1;
        transform: translateY(0) scale(1);
    }
}

/* Metric cards */

.metric {
    transition: transform .3s ease,
                box-shadow .3s ease,
                border-color .3s ease;
    animation: cardEnter .7s ease both;
}

.metric:hover {
    transform: translateY(-8px);
    border-color: rgba(167,139,250,.6);
    box-shadow: 0 15px 40px rgba(124,58,237,.18);
}

@keyframes cardEnter {
    from {
        opacity: 0;
        transform: translateY(18px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* Timetable cards */

.class-card {
    transition: all .3s cubic-bezier(.2,.8,.2,1);
    animation: cardEnter .6s ease both;
}

.class-card:hover {
    transform: translateX(7px) scale(1.01);
    background: #1B2942;
    box-shadow: 0 10px 30px rgba(124,58,237,.15);
}

/* Buttons */

div.stButton > button {
    transition: all .25s ease;
    position: relative;
    overflow: hidden;
}

div.stButton > button:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 25px rgba(139,92,246,.25);
}

/* Sidebar */

[data-testid="stSidebar"] {
    transition: all .3s ease;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    transition: all .2s ease;
    border-radius: 9px;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(167,139,250,.12);
    transform: translateX(4px);
}

/* Smooth headings */

h1, h2, h3 {
    animation: headingEnter .6s ease both;
}

@keyframes headingEnter {
    from {
        opacity: 0;
        transform: translateY(10px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* Accessibility */

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration: .01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: .01ms !important;
        scroll-behavior: auto !important;
    }
}


/* ======================================
   NEXUS PRO - CLAUDE INSPIRED EXPERIENCE
====================================== */

/* WARM PREMIUM BACKGROUND */

[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(
            circle at 10% 5%,
            rgba(217,119,87,.10),
            transparent 35%
        ),
        radial-gradient(
            circle at 90% 90%,
            rgba(194,120,91,.08),
            transparent 35%
        ),
        #FAF8F5 !important;
    color: #292524 !important;
    transition: background .6s ease;
}

/* MAIN TEXT */

[data-testid="stAppViewContainer"] h1,
[data-testid="stAppViewContainer"] h2,
[data-testid="stAppViewContainer"] h3 {
    color: #302A27 !important;
    font-family: 'DM Sans', sans-serif !important;
    letter-spacing: -1px;
}

[data-testid="stAppViewContainer"] p {
    color: #70645E;
}

/* PREMIUM SIDEBAR */

[data-testid="stSidebar"] {
    background: #F1ECE6 !important;
    border-right: 1px solid #E5DDD5;
    box-shadow: 5px 0 30px rgba(80,55,40,.04);
}

[data-testid="stSidebar"] * {
    color: #40352F;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: 10px;
    border-radius: 12px;
    transition: all .3s ease;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: #E8DCD1;
    transform: translateX(4px);
}

/* HERO SECTION */

.hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(
        125deg,
        #F3E5DA,
        #EAD7C8,
        #F6EDE5
    ) !important;
    border: 1px solid #E6D4C5;
    border-radius: 24px;
    padding: 38px;
    box-shadow: 0 12px 40px rgba(120,75,45,.07);
    animation: gentleEntrance .9s ease both;
    transition: all .5s ease;
}

.hero:hover {
    transform: translateY(-3px);
    box-shadow: 0 18px 45px rgba(120,75,45,.12);
}

.hero small {
    color: #A65D42 !important;
    letter-spacing: 3px;
}

.hero h1 {
    color: #382A24 !important;
    font-size: 38px;
}

.hero p {
    color: #78645A !important;
}

/* SOFT SHIMMER */

.hero::after {
    content: "";
    position: absolute;
    top: 0;
    left: -100%;
    width: 50%;
    height: 100%;
    background: linear-gradient(
        100deg,
        transparent,
        rgba(255,255,255,.45),
        transparent
    );
    animation: softShimmer 8s ease-in-out infinite;
    pointer-events: none;
}

@keyframes softShimmer {
    0%, 70% { left: -100%; }
    100% { left: 150%; }
}

/* METRIC CARDS */

.metric {
    background: linear-gradient(
        145deg,
        #FFFFFF,
        #F8F3EE
    ) !important;
    border: 1px solid #EAE1D9;
    border-radius: 19px;
    box-shadow: 0 5px 20px rgba(80,55,40,.04);
    transition: all .35s cubic-bezier(.2,.8,.2,1);
}

.metric:hover {
    transform: translateY(-6px);
    box-shadow: 0 15px 35px rgba(120,75,45,.11);
    border-color: #D8B9A4;
}

.metric-label {
    color: #8D7669 !important;
}

.metric-value {
    color: #A65D42 !important;
}

.metric-sub {
    color: #A77B66 !important;
}

/* CLASS CARDS */

.class-card {
    background: #FFFFFF !important;
    border: 1px solid #EAE1D9;
    border-left: 4px solid #C47B5A;
    border-radius: 16px;
    padding: 18px;
    box-shadow: 0 4px 15px rgba(80,55,40,.04);
    transition: all .35s ease;
}

.class-card:hover {
    transform: translateY(-4px);
    background: #FFFCF9 !important;
    box-shadow: 0 12px 30px rgba(120,75,45,.10);
}

.class-time {
    color: #B46A4A !important;
}

.class-name {
    color: #382D27 !important;
}

.class-info {
    color: #8C7C72 !important;
}

.day-title {
    color: #A65D42 !important;
    border-color: #E5D9CE;
}

/* BUTTONS */

div.stButton > button {
    background: #A65D42 !important;
    color: #FFFFFF !important;
    border: 1px solid #A65D42 !important;
    border-radius: 12px;
    padding: 10px 18px;
    transition: all .3s ease;
}

div.stButton > button:hover {
    background: #884932 !important;
    color: white !important;
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(166,93,66,.20);
}

/* INPUTS */

[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stSelectbox"] div[data-baseweb="select"] {
    background: #FFFFFF !important;
    border-color: #E5D9CE !important;
    border-radius: 11px !important;
}

/* METRIC WIDGETS */

div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #EAE1D9;
    border-radius: 16px;
    padding: 16px;
}

/* ANALYTICS */

[data-testid="stPlotlyChart"] {
    background: #FFFFFF;
    border: 1px solid #EAE1D9;
    border-radius: 18px;
    padding: 10px;
    box-shadow: 0 5px 20px rgba(80,55,40,.04);
    transition: all .3s ease;
}

[data-testid="stPlotlyChart"]:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 30px rgba(120,75,45,.09);
}

/* PAGE TRANSITIONS */

[data-testid="stMainBlockContainer"] {
    animation: gentleEntrance .65s ease both;
}

@keyframes gentleEntrance {
    from {
        opacity: 0;
        transform: translateY(13px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* DIVIDERS */

hr {
    border-color: #E7DDD5 !important;
}

/* REDUCED MOTION */

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation: none !important;
        transition: none !important;
    }
}


/* ===== NEXUS PRO PURE DARK MODE ===== */

[data-testid="stAppViewContainer"],
[data-testid="stMain"],
.main {
    background: #080B14 !important;
    color: #F8FAFC !important;
}

[data-testid="stHeader"] {
    background: #080B14 !important;
}

[data-testid="stSidebar"] {
    background: #090D18 !important;
    border-right: 1px solid #20283A !important;
}

[data-testid="stAppViewContainer"] h1,
[data-testid="stAppViewContainer"] h2,
[data-testid="stAppViewContainer"] h3,
[data-testid="stAppViewContainer"] p {
    color: #F8FAFC !important;
}

/* Hero */

.hero {
    background: linear-gradient(
        135deg,
        #17132D,
        #15213B,
        #102B36
    ) !important;
    border: 1px solid #373052 !important;
}

.hero h1 {
    color: #FFFFFF !important;
}

.hero p {
    color: #CBD5E1 !important;
}

/* Metric cards */

.metric {
    background: linear-gradient(
        145deg,
        #151D30,
        #0D1422
    ) !important;
    border: 1px solid #27334A !important;
}

.metric-label {
    color: #94A3B8 !important;
}

.metric-value {
    color: #C4B5FD !important;
}

.metric-sub {
    color: #A78BFA !important;
}

/* Timetable */

.class-card {
    background: #121B2D !important;
    border-color: #29364D !important;
}

.class-name {
    color: #FFFFFF !important;
}

.class-info {
    color: #94A3B8 !important;
}

.class-time {
    color: #C4B5FD !important;
}

/* Inputs */

[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    background: #111827 !important;
    color: white !important;
    border-color: #374151 !important;
}

/* Tables */

[data-testid="stDataFrame"],
[data-testid="stTable"] {
    background: #111827 !important;
    color: white !important;
}

/* Charts */

[data-testid="stPlotlyChart"] {
    background: #111827 !important;
    border: 1px solid #29364D !important;
}

/* General containers */

[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: #29364D !important;
}

hr {
    border-color: #29364D !important;
}

</style>
""", unsafe_allow_html=True)


# REUSABLE UI COMPONENTS

def hero(tag, heading, subtitle):
    st.markdown(f"""
    <div class="hero">
        <small>{tag}</small>
        <h1>{heading}</h1>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def show_card(row):
    color = PALETTE.get(row["color"], "#A78BFA")

    st.markdown(f"""
    <div class="class-card" style="border-left-color:{color}">
        <div class="class-time">
            {row['start']} — {row['end']}
        </div>
        <div class="class-name">{row['subject']}</div>
        <div class="class-info">
            👨‍🏫 {row['teacher'] or 'No teacher'}
            &nbsp; · &nbsp;
            📍 {row['room'] or 'No room'}
        </div>
    </div>
    """, unsafe_allow_html=True)


# SIDEBAR NAVIGATION

# ===== DYNAMIC THEME STYLES =====

if st.session_state.theme == "Dark":

    theme_css = """
    <style>
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background: #080B14 !important;
        color: #F8FAFC !important;
    }

    [data-testid="stHeader"] {
        background: #080B14 !important;
    }

    [data-testid="stSidebar"] {
        background: #090D18 !important;
        border-right: 1px solid #27334A !important;
    }

    .hero {
        background: linear-gradient(
            135deg,#26194C,#192B53,#103444
        ) !important;
        border: 1px solid #373052 !important;
    }

    .hero h1 { color: #FFFFFF !important; }
    .hero p { color: #CBD5E1 !important; }

    .metric {
        background: linear-gradient(
            145deg,#172136,#101725
        ) !important;
        border: 1px solid #29364D !important;
    }

    .metric-label { color: #94A3B8 !important; }
    .metric-value { color: #C4B5FD !important; }
    .metric-sub { color: #A78BFA !important; }

    .class-card {
        background: #121B2D !important;
        border-color: #29364D !important;
    }

    .class-name { color: #FFFFFF !important; }
    .class-info { color: #94A3B8 !important; }
    .class-time { color: #C4B5FD !important; }

    [data-testid="stPlotlyChart"] {
        background: #111827 !important;
        border: 1px solid #29364D !important;
    }

    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea {
        background: #111827 !important;
        color: white !important;
        border-color: #374151 !important;
    }

    [data-testid="stAppViewContainer"] h1,
    [data-testid="stAppViewContainer"] h2,
    [data-testid="stAppViewContainer"] h3,
    [data-testid="stAppViewContainer"] p {
        color: #F8FAFC;
    }

    hr { border-color: #29364D !important; }
    </style>
    """

else:

    theme_css = """
    <style>
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background: #FAF8F5 !important;
        color: #292524 !important;
    }

    [data-testid="stHeader"] {
        background: #FAF8F5 !important;
    }

    [data-testid="stSidebar"] {
        background: #F1ECE6 !important;
        border-right: 1px solid #E5DDD5 !important;
    }

    .hero {
        background: linear-gradient(
            125deg,#F3E5DA,#EAD7C8,#F6EDE5
        ) !important;
        border: 1px solid #E6D4C5 !important;
    }

    .hero h1 { color: #382A24 !important; }
    .hero p { color: #78645A !important; }

    .metric {
        background: linear-gradient(
            145deg,#FFFFFF,#F8F3EE
        ) !important;
        border: 1px solid #EAE1D9 !important;
    }

    .metric-label { color: #8D7669 !important; }
    .metric-value { color: #A65D42 !important; }
    .metric-sub { color: #A77B66 !important; }

    .class-card {
        background: #FFFFFF !important;
        border-color: #EAE1D9 !important;
    }

    .class-name { color: #382D27 !important; }
    .class-info { color: #8C7C72 !important; }
    .class-time { color: #B46A4A !important; }

    [data-testid="stPlotlyChart"] {
        background: #FFFFFF !important;
        border: 1px solid #EAE1D9 !important;
    }

    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea {
        background: #FFFFFF !important;
        color: #292524 !important;
        border-color: #E5D9CE !important;
    }

    [data-testid="stAppViewContainer"] h1,
    [data-testid="stAppViewContainer"] h2,
    [data-testid="stAppViewContainer"] h3 {
        color: #302A27 !important;
    }

    [data-testid="stAppViewContainer"] p {
        color: #70645E !important;
    }

    hr { border-color: #E7DDD5 !important; }
    </style>
    """

st.markdown(theme_css, unsafe_allow_html=True)


with st.sidebar:
    
    st.markdown("### APPEARANCE")

    theme_choice = st.segmented_control(
        "Choose theme",
        options=["Dark", "Light"],
        default=st.session_state.theme,
        key="theme_selector"
    )

    if theme_choice != st.session_state.theme:
        st.session_state.theme = theme_choice
        st.rerun()


    st.markdown("""
    <div style="padding:15px 0 25px">
        <div style="font-size:29px;font-weight:800;
        font-family:Space Grotesk;color:white">
        ⚡ NEXUS<span style="color:#A78BFA">.</span>
        </div>
        <div style="color:#64748B;font-size:10px;
        letter-spacing:2px">
        SMART PRODUCTIVITY SYSTEM
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### WORKSPACE")

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "My Timetable",
            "Add Class",
            "AI Generator",
            "Manage Classes",
            "Analytics",
            "Settings"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    data = get_data()

    st.markdown("### QUICK OVERVIEW")
    st.metric("Total classes", len(data))

    st.metric(
        "Total subjects",
        data["subject"].nunique() if not data.empty else 0
    )

    st.divider()

    st.caption("NEXUS PRO v2.0")


# DASHBOARD

if page == "Dashboard":

    data = get_data()

    hero(
        "YOUR PERSONAL COMMAND CENTER",
        "Plan smarter. Achieve more. ⚡",
        "Your complete academic productivity dashboard."
    )

    today = datetime.now().strftime("%A")

    today_data = (
        data[data["day"] == today]
        if not data.empty else data
    )

    hours = (
        sum(
            duration(r["start"], r["end"])
            for _, r in data.iterrows()
        )
        if not data.empty else 0
    )

    subjects = (
        data["subject"].nunique()
        if not data.empty else 0
    )

    cols = st.columns(4)

    metrics = [
        ("TOTAL CLASSES", len(data), "This week"),
        ("STUDY HOURS", f"{hours:.1f}h", "Scheduled hours"),
        ("SUBJECTS", subjects, "Unique subjects"),
        ("TODAY", len(today_data), today)
    ]

    for col, (label, value, sub) in zip(cols, metrics):

        with col:

            st.markdown(f"""
            <div class="metric">
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value}</div>
                <div class="metric-sub">↗ {sub}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("## Today's Schedule")

    if today_data.empty:

        st.info("No classes today. Enjoy your free time!")

    else:

        for _, row in today_data.sort_values("start").iterrows():
            show_card(row)

    st.markdown("## Weekly Activity")

    if not data.empty:

        chart_data = (
            data.groupby("day")
            .size()
            .reindex(DAYS, fill_value=0)
            .reset_index()
        )

        chart_data.columns = ["Day", "Classes"]

        fig = px.bar(
            chart_data,
            x="Day",
            y="Classes",
            color="Classes",
            color_continuous_scale=["#31205E", "#A78BFA"],
            template="plotly_dark"
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            coloraxis_showscale=False,
            showlegend=False,
            height=300
        )

        st.plotly_chart(fig, use_container_width=True)

    else:

        st.info("Add classes to unlock analytics.")


# MY TIMETABLE

elif page == "My Timetable":

    hero(
        "WEEKLY PLANNER",
        "My Timetable 📅",
        "Your entire week, organized in one place."
    )

    data = get_data()

    selected = st.selectbox(
        "Choose a day",
        ["All Days"] + DAYS
    )

    filtered = (
        data[data["day"] == selected]
        if selected != "All Days"
        else data
    )

    if filtered.empty:

        st.info("No classes found.")

    else:

        if selected == "All Days":

            cols = st.columns(2)

            for i, day in enumerate(DAYS):

                day_data = filtered[
                    filtered["day"] == day
                ]

                if not day_data.empty:

                    with cols[i % 2]:

                        st.markdown(
                            f'<div class="day-title">{day.upper()}</div>',
                            unsafe_allow_html=True
                        )

                        for _, row in day_data.iterrows():
                            show_card(row)

        else:

            for _, row in filtered.iterrows():
                show_card(row)

    st.divider()

    a, b = st.columns(2)

    with a:

        st.download_button(
            "⬇ Download CSV",
            data.to_csv(index=False).encode("utf-8"),
            "NEXUS_Timetable.csv",
            "text/csv",
            use_container_width=True
        )

    with b:

        if not data.empty:

            st.download_button(
                "⬇ Download PDF",
                create_pdf(data),
                "NEXUS_Timetable.pdf",
                "application/pdf",
                use_container_width=True
            )

# ADD CLASS

elif page == "Add Class":

    hero(
        "CREATE NEW EVENT",
        "Add a Class ✨",
        "Build your perfect weekly routine."
    )

    with st.form("add_form"):

        subject = st.text_input(
            "Subject name",
            placeholder="Mathematics, Physics, Chemistry..."
        )

        c1, c2 = st.columns(2)

        with c1:
            day = st.selectbox("Day", DAYS)

        with c2:
            color = st.selectbox("Color", list(PALETTE.keys()))

        st.markdown("### Schedule")

        c3, c4 = st.columns(2)

        with c3:
            start = st.time_input("Start time", time(9, 0))

        with c4:
            end = st.time_input("End time", time(10, 0))

        c5, c6 = st.columns(2)

        with c5:
            teacher = st.text_input("Teacher")

        with c6:
            room = st.text_input("Room / Location")

        submit = st.form_submit_button(
            "⚡ Create Class",
            type="primary",
            use_container_width=True
        )

        if submit:

            s = start.strftime("%H:%M")
            e = end.strftime("%H:%M")

            if not subject.strip():

                st.error("Enter a subject name.")

            elif end <= start:

                st.error("End time must be after start time.")

            elif has_conflict(day, s, e):

                st.error("Time conflict detected!")

            else:

                add_class(
                    day,
                    subject.strip(),
                    s,
                    e,
                    teacher.strip(),
                    room.strip(),
                    color
                )

                st.success("Class created successfully!")
                st.balloons()


# AUTOMATIC TIMETABLE GENERATOR

elif page == "AI Generator":

    hero(
        "SMART SCHEDULE BUILDER",
        "Auto Timetable Generator 🤖",
        "Generate a weekly timetable using your preferences."
    )

    st.info(
        "Automatic rule-based scheduling. "
        "No external AI API required."
    )

    with st.form("generator"):

        subjects_input = st.text_area(
            "Subjects (separate with commas)",
            placeholder="Mathematics, Physics, Chemistry, English"
        )

        days = st.multiselect(
            "Study days",
            DAYS,
            default=DAYS[:5]
        )

        c1, c2 = st.columns(2)

        with c1:

            start_time = st.time_input(
                "Start time",
                time(8, 0)
            )

        with c2:

            finish_time = st.time_input(
                "Finish time",
                time(14, 0)
            )

        c3, c4 = st.columns(2)

        with c3:

            class_length = st.slider(
                "Class duration (minutes)",
                30, 120, 60, 15
            )

        with c4:

            break_length = st.slider(
                "Break duration (minutes)",
                0, 60, 15, 5
            )

        generate = st.form_submit_button(
            "✨ Generate Timetable",
            type="primary",
            use_container_width=True
        )

    if generate:

        subjects_list = [
            x.strip()
            for x in subjects_input.split(",")
            if x.strip()
        ]

        if not subjects_list:

            st.error("Enter at least one subject.")

        elif not days:

            st.error("Select at least one day.")

        elif finish_time <= start_time:

            st.error("Invalid time range.")

        else:

            generated = []

            start_minutes = (
                start_time.hour * 60 + start_time.minute
            )

            end_minutes = (
                finish_time.hour * 60 + finish_time.minute
            )

            for day_name in days:

                pointer = start_minutes

                for index, subject_name in enumerate(subjects_list):

                    finish = pointer + class_length

                    if finish > end_minutes:
                        break

                    s = f"{pointer//60:02d}:{pointer%60:02d}"
                    e = f"{finish//60:02d}:{finish%60:02d}"

                    generated.append({
                        "day": day_name,
                        "subject": subject_name,
                        "start": s,
                        "end": e,
                        "teacher": "",
                        "room": "",
                        "color": list(PALETTE.keys())[
                            index % len(PALETTE)
                        ]
                    })

                    pointer = finish + break_length

            if generated:

                st.session_state.generated = generated

                st.success(
                    f"{len(generated)} classes generated!"
                )

            else:

                st.error("Not enough time for classes.")

    if "generated" in st.session_state:

        generated = st.session_state.generated

        st.markdown("### Generated timetable")

        preview = pd.DataFrame(generated)

        st.dataframe(
            preview,
            use_container_width=True,
            hide_index=True
        )

        if st.button(
            "💾 Save Timetable",
            type="primary",
            use_container_width=True
        ):

            conflict_found = any(
                has_conflict(
                    r["day"],
                    r["start"],
                    r["end"]
                )
                for r in generated
            )

            if conflict_found:

                st.error(
                    "Conflicts with existing classes detected."
                )

            else:

                for r in generated:

                    add_class(
                        r["day"],
                        r["subject"],
                        r["start"],
                        r["end"],
                        r["teacher"],
                        r["room"],
                        r["color"]
                    )

                del st.session_state.generated

                st.success("Timetable saved!")
                st.rerun()

# MANAGE CLASSES

elif page == "Manage Classes":

    hero(
        "SCHEDULE MANAGEMENT",
        "Manage Classes 🛠️",
        "Edit, update and delete your classes."
    )

    data = get_data()

    if data.empty:

        st.info("No classes available.")

    else:

        search = st.text_input(
            "🔍 Search subject or teacher"
        )

        filtered = data[
            data["subject"].str.contains(
                search, case=False, na=False
            ) |
            data["teacher"].str.contains(
                search, case=False, na=False
            )
        ]

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        if not filtered.empty:

            cid = st.selectbox(
                "Select class",
                filtered["id"].tolist(),
                format_func=lambda x: (
                    f"#{x} - "
                    f"{filtered[filtered['id'] == x]['subject'].iloc[0]}"
                )
            )

            row = data[data["id"] == cid].iloc[0]

            edit_tab, delete_tab = st.tabs(
                ["✏️ Edit", "🗑️ Delete"]
            )

            with edit_tab:

                with st.form("edit_form"):

                    new_subject = st.text_input(
                        "Subject",
                        row["subject"]
                    )

                    c1, c2 = st.columns(2)

                    with c1:

                        new_day = st.selectbox(
                            "Day",
                            DAYS,
                            index=DAYS.index(row["day"])
                        )

                    with c2:

                        options = list(PALETTE.keys())

                        old_color = (
                            row["color"]
                            if row["color"] in options
                            else "Purple"
                        )

                        new_color = st.selectbox(
                            "Color",
                            options,
                            index=options.index(old_color)
                        )

                    c3, c4 = st.columns(2)

                    with c3:

                        new_start = st.time_input(
                            "Start",
                            datetime.strptime(
                                row["start"], "%H:%M"
                            ).time()
                        )

                    with c4:

                        new_end = st.time_input(
                            "End",
                            datetime.strptime(
                                row["end"], "%H:%M"
                            ).time()
                        )

                    new_teacher = st.text_input(
                        "Teacher",
                        row["teacher"] or ""
                    )

                    new_room = st.text_input(
                        "Room",
                        row["room"] or ""
                    )

                    save = st.form_submit_button(
                        "💾 Save Changes",
                        type="primary",
                        use_container_width=True
                    )

                    if save:

                        s = new_start.strftime("%H:%M")
                        e = new_end.strftime("%H:%M")

                        if not new_subject.strip():

                            st.error("Subject cannot be empty.")

                        elif new_end <= new_start:

                            st.error("Invalid time.")

                        elif has_conflict(
                            new_day, s, e, exclude=cid
                        ):

                            st.error("Time conflict detected.")

                        else:

                            edit_class(
                                cid,
                                new_day,
                                new_subject.strip(),
                                s,
                                e,
                                new_teacher.strip(),
                                new_room.strip(),
                                new_color
                            )

                            st.success("Updated successfully!")
                            st.rerun()

            with delete_tab:

                st.warning(
                    f"Delete {row['subject']} permanently?"
                )

                confirm = st.checkbox(
                    "Confirm deletion"
                )

                if st.button(
                    "Delete Class",
                    disabled=not confirm,
                    type="primary"
                ):

                    remove_class(cid)

                    st.success("Class deleted.")
                    st.rerun()


# ANALYTICS

elif page == "Analytics":

    hero(
        "PERFORMANCE INTELLIGENCE",
        "Study Analytics 📊",
        "Understand your study patterns."
    )

    data = get_data()

    if data.empty:

        st.info("Add classes to unlock analytics.")

    else:

        data["hours"] = data.apply(
            lambda r: duration(
                r["start"], r["end"]
            ),
            axis=1
        )

        total = data["hours"].sum()

        daily = (
            data.groupby("day")["hours"]
            .sum()
            .reindex(DAYS, fill_value=0)
            .reset_index()
        )

        daily.columns = ["Day", "Hours"]

        busiest = daily.loc[
            daily["Hours"].idxmax(), "Day"
        ]

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Weekly hours",
            f"{total:.1f}h"
        )

        c2.metric(
            "Daily average",
            f"{total/7:.1f}h"
        )

        c3.metric(
            "Busiest day",
            busiest
        )

        st.markdown("### Weekly study activity")

        fig = px.area(
            daily,
            x="Day",
            y="Hours",
            markers=True,
            template="plotly_dark",
            color_discrete_sequence=["#A78BFA"]
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=350
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.markdown("### Subject distribution")

        subjects = (
            data.groupby("subject")["hours"]
            .sum()
            .reset_index()
        )

        fig2 = px.pie(
            subjects,
            names="subject",
            values="hours",
            hole=.65,
            template="plotly_dark"
        )

        fig2.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            height=350
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

        st.markdown("### Subject breakdown")

        subjects["Share (%)"] = (
            subjects["hours"] / total * 100
        ).round(1)

        st.dataframe(
            subjects.sort_values(
                "hours",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )


# SETTINGS

elif page == "Settings":

    hero(
        "WORKSPACE CONFIGURATION",
        "Settings ⚙️",
        "Manage your NEXUS workspace and data."
    )

    data = get_data()

    st.markdown("### Database information")

    st.write(
        f"Saved classes: **{len(data)}**"
    )

    st.write("Database: `nexus_pro.db`")

    st.divider()

    st.markdown("### Download backup")

    st.download_button(
        "📥 Download CSV Backup",
        data.to_csv(index=False).encode("utf-8"),
        "NEXUS_Backup.csv",
        "text/csv"
    )

    if not data.empty:

        st.download_button(
            "📄 Download PDF Report",
            create_pdf(data),
            "NEXUS_Report.pdf",
            "application/pdf"
        )

    st.divider()

    st.markdown("### About NEXUS PRO")

    st.markdown("""
    **NEXUS PRO v2.0**

    - Python + Streamlit
    - SQLite local database
    - Interactive Plotly analytics
    - Automatic timetable generator
    - PDF and CSV export
    - Time conflict detection
    - Subject management

    Your timetable is stored locally.
    """)


# FOOTER

st.markdown("""
<br><hr>
<div style="text-align:center;color:#64748B;
font-size:11px;padding:15px">
    ⚡ NEXUS PRO | SMARTER PLANNING. BETTER RESULTS.
</div>
""", unsafe_allow_html=True)
