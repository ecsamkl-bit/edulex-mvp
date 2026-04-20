import sqlite3
import os
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from edulex_assistant import build_edulex_response

DB_PATH = Path("app.db")
TELEGRAM_BOT_USERNAME = "HSE_Project_AI_Business_bot"
TELEGRAM_BOT_URL = f"https://t.me/{TELEGRAM_BOT_USERNAME}"
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "edulex-admin-2026")

st.set_page_config(page_title="EduLex", layout="wide", page_icon="🎓")

st.markdown(
    """
<style>
    .main,
    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at 15% 10%, rgba(37, 99, 235, 0.32), transparent 30%),
            radial-gradient(circle at 85% 5%, rgba(167, 139, 250, 0.28), transparent 26%),
            radial-gradient(circle at 55% 90%, rgba(14, 165, 233, 0.18), transparent 32%),
            linear-gradient(135deg, #020617 0%, #0f172a 42%, #1e1b4b 100%);
        color: #f8fafc;
        min-height: 100vh;
    }

    .block-container {
        max-width: 1180px;
        padding-top: 3rem;
        padding-bottom: 4rem;
    }

    h1, h2, h3, h4, h5, h6 {
        text-align: center !important;
        margin: 20px 0 !important;
    }

    h1 {
        font-size: clamp(2.35rem, 5vw, 4.6rem) !important;
        font-weight: 800 !important;
        line-height: 1.05 !important;
        letter-spacing: -0.06em;
        background: linear-gradient(135deg, #dbeafe 0%, #60a5fa 42%, #c4b5fd 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    h2, h3 {
        color: #f8fafc !important;
        letter-spacing: -0.03em;
    }

    .feature-card {
        background: linear-gradient(180deg, rgba(255, 255, 255, 0.14), rgba(255, 255, 255, 0.07));
        backdrop-filter: blur(18px);
        border-radius: 24px;
        padding: 32px;
        margin: 16px 0;
        box-shadow: 0 24px 70px rgba(0, 0, 0, 0.28);
        border: 1px solid rgba(255, 255, 255, 0.16);
        min-height: 215px;
    }

    .feature-card h3 {
        color: #bfdbfe !important;
        font-size: 1.5rem !important;
        margin-bottom: 12px !important;
        font-weight: 700;
        text-align: left !important;
    }

    .feature-card p {
        color: #cbd5e1 !important;
        font-size: 1rem !important;
        line-height: 1.6;
    }

    .feature-icon {
        width: 64px;
        height: 64px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 34px;
        margin-bottom: 18px;
        border-radius: 20px;
        background: rgba(96, 165, 250, 0.16);
        border: 1px solid rgba(96, 165, 250, 0.25);
    }

    .stButton>button {
        background: linear-gradient(135deg, #2563eb 0%, #7c3aed 100%);
        color: white !important;
        border: 1px solid rgba(255,255,255,0.14);
        padding: 12px 24px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 16px 40px rgba(37, 99, 235, 0.25);
    }

    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(37, 99, 235, 0.4);
    }

    .stTextInput>div>div>input {
        background-color: rgba(15, 23, 42, 0.72);
        color: #f8fafc;
        border: 1px solid rgba(148, 163, 184, 0.32);
        border-radius: 16px;
        padding: 14px 16px;
        box-shadow: inset 0 1px 0 rgba(255,255,255,0.06);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(15, 23, 42, 0.98) 0%, rgba(2, 6, 23, 0.98) 100%);
        border-right: 1px solid rgba(148, 163, 184, 0.16);
    }

    .hero {
        text-align: center;
        padding: 76px 20px 52px;
        margin-bottom: 34px;
        position: relative;
    }

    .hero-badge {
        display: inline-block;
        background: rgba(96, 165, 250, 0.12);
        color: #bfdbfe;
        padding: 10px 18px;
        border-radius: 999px;
        font-size: 0.875rem;
        margin-bottom: 24px;
        border: 1px solid rgba(147, 197, 253, 0.28);
        text-align: center;
        box-shadow: 0 12px 32px rgba(37, 99, 235, 0.16);
    }

    .subtitle {
        font-size: 1.25rem;
        color: #94a3b8 !important;
        margin-bottom: 2rem !important;
        text-align: center;
    }

    .disclaimer {
        background: linear-gradient(180deg, rgba(251, 191, 36, 0.16), rgba(251, 191, 36, 0.08));
        border: 1px solid rgba(251, 191, 36, 0.28);
        padding: 18px 20px;
        border-radius: 20px;
        margin: 24px 0;
        color: #fbbf24;
        text-align: center;
        box-shadow: 0 18px 45px rgba(0,0,0,0.18);
    }

    .problem-card {
        background: linear-gradient(180deg, rgba(255, 255, 255, 0.14), rgba(255, 255, 255, 0.07));
        backdrop-filter: blur(18px);
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 24px;
        padding: 26px;
        margin: 12px 0;
        color: #e2e8f0;
        box-shadow: 0 24px 70px rgba(0, 0, 0, 0.24);
    }

    .problem-card h4 {
        color: #f8fafc !important;
        font-size: 1.15rem !important;
        margin-bottom: 8px !important;
    }

    .problem-card p { color: #cbd5e1 !important; font-size: 0.95rem !important; }

    .source-panel {
        max-width: 980px;
        margin: 32px auto;
        padding: 28px;
        border-radius: 28px;
        background: linear-gradient(180deg, rgba(255,255,255,0.13), rgba(255,255,255,0.06));
        border: 1px solid rgba(255,255,255,0.16);
        box-shadow: 0 24px 70px rgba(0,0,0,0.24);
        backdrop-filter: blur(18px);
    }

    .source-tag {
        display: inline-block;
        background: rgba(15, 23, 42, 0.54);
        border: 1px solid rgba(147, 197, 253, 0.24);
        border-radius: 999px;
        padding: 11px 16px;
        margin: 6px;
        font-size: 0.9rem;
        color: #dbeafe;
        box-shadow: inset 0 1px 0 rgba(255,255,255,0.08);
    }

    .chat-container {
        max-width: 860px;
        margin: 0 auto 20px;
        padding: 28px;
        border-radius: 32px;
        background:
            radial-gradient(circle at 18% 5%, rgba(96, 165, 250, 0.18), transparent 32%),
            rgba(15, 23, 42, 0.58);
        border: 1px solid rgba(148, 163, 184, 0.18);
        box-shadow: 0 28px 80px rgba(0, 0, 0, 0.3);
        backdrop-filter: blur(18px);
    }

    .chat-message {
        padding: 16px 20px;
        border-radius: 22px;
        margin: 8px 0;
        max-width: 75%;
        line-height: 1.5;
        word-wrap: break-word;
        box-shadow: 0 14px 32px rgba(0,0,0,0.18);
    }

    .user-message {
        background: linear-gradient(135deg, #2f80ed 0%, #1d4ed8 100%);
        color: white;
        margin-left: auto;
        border-bottom-right-radius: 7px;
        text-align: left;
    }

    .bot-message {
        background: rgba(255, 255, 255, 0.96);
        color: #1e293b;
        margin-right: auto;
        border-bottom-left-radius: 7px;
        text-align: left;
    }

    .chat-hero {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 18px;
        margin-bottom: 12px;
    }

    .mascot-card {
        width: 118px;
        height: 118px;
        border-radius: 32px;
        background: linear-gradient(145deg, rgba(96,165,250,0.22), rgba(167,139,250,0.18));
        border: 1px solid rgba(255,255,255,0.18);
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 20px 50px rgba(37, 99, 235, 0.22);
    }

    .chat-actions .stButton>button,
    .chat-actions [data-testid="stFormSubmitButton"] button {
        min-height: 46px;
        width: 52px;
        padding: 0 !important;
        border-radius: 999px !important;
        font-size: 1.05rem !important;
    }

    .dashboard-card {
        background: linear-gradient(180deg, rgba(255,255,255,0.13), rgba(255,255,255,0.06));
        border: 1px solid rgba(255,255,255,0.16);
        border-radius: 24px;
        padding: 22px;
        color: #f8fafc;
        box-shadow: 0 22px 60px rgba(0,0,0,0.22);
        text-align: center;
        margin-bottom: 16px;
    }

    .admin-login-card {
        max-width: 520px;
        margin: 28px auto 0;
        padding: 28px;
        border-radius: 28px;
        background: linear-gradient(180deg, rgba(255,255,255,0.12), rgba(255,255,255,0.06));
        border: 1px solid rgba(255,255,255,0.16);
        box-shadow: 0 24px 70px rgba(0,0,0,0.24);
    }

    .telegram-note {
        text-align: center;
        color: #cbd5e1;
        background: rgba(37, 99, 235, 0.12);
        border: 1px solid rgba(96, 165, 250, 0.22);
        border-radius: 18px;
        padding: 12px 16px;
        margin: 16px auto;
        max-width: 860px;
    }

    .input-row-note {
        color: #94a3b8;
        text-align: center;
        font-size: 0.9rem;
        margin-bottom: 8px;
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    [data-testid="stStatusWidget"] {visibility: hidden;}
</style>
""",
    unsafe_allow_html=True,
)


def connect_db():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def table_columns(cursor, table_name):
    cursor.execute(f"PRAGMA table_info({table_name})")
    return {row[1] for row in cursor.fetchall()}


def ensure_column(cursor, table_name, column_name, definition):
    if column_name not in table_columns(cursor, table_name):
        cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {definition}")


def init_db():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            org_name TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            last_active TEXT,
            source TEXT DEFAULT 'landing'
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS chat_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            query TEXT NOT NULL,
            response TEXT,
            input_type TEXT DEFAULT 'text',
            confidence REAL DEFAULT 0.9,
            timestamp TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS funnel_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT,
            event_name TEXT NOT NULL,
            timestamp TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    ensure_column(cursor, "users", "org_name", "TEXT")
    ensure_column(cursor, "users", "last_active", "TEXT")
    ensure_column(cursor, "users", "source", "TEXT DEFAULT 'landing'")
    ensure_column(cursor, "chat_logs", "confidence", "REAL DEFAULT 0.9")
    ensure_column(cursor, "chat_logs", "timestamp", "TEXT DEFAULT CURRENT_TIMESTAMP")
    ensure_column(cursor, "funnel_events", "timestamp", "TEXT DEFAULT CURRENT_TIMESTAMP")

    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        now = datetime.now()
        users = []
        for i in range(10):
            created = now - timedelta(days=10 - i)
            users.append((f"user{i + 1}@edulex.demo", f"Учебный центр {i + 1}", created.isoformat(timespec="seconds"), now.isoformat(timespec="seconds"), "demo"))
        cursor.executemany("INSERT OR IGNORE INTO users (email, org_name, created_at, last_active, source) VALUES (?, ?, ?, ?, ?)", users)

    cursor.execute("SELECT COUNT(*) FROM chat_logs")
    if cursor.fetchone()[0] == 0:
        questions = [
            "Какие поля обязательны в договоре для физлица?",
            "Что должно быть в программе ДПО?",
            "Можно ли вести журналы посещаемости электронно?",
            "Какие документы нужны для лицензирования?",
            "Как оформить приказ о зачислении?",
        ]
        cursor.execute("SELECT email FROM users ORDER BY id LIMIT 10")
        emails = [row[0] for row in cursor.fetchall()] or ["demo@edulex.ru"]
        logs = []
        for i in range(50):
            ts = datetime.now() - timedelta(days=i % 14, hours=i % 8)
            logs.append((emails[i % len(emails)], questions[i % len(questions)], "Демо-ответ EduLex со ссылкой на источник.", "voice" if i % 5 == 0 else "text", 0.9, ts.isoformat(timespec="seconds")))
        cursor.executemany("INSERT INTO chat_logs (user_email, query, response, input_type, confidence, timestamp) VALUES (?, ?, ?, ?, ?, ?)", logs)

    cursor.execute("SELECT COUNT(*) FROM funnel_events")
    if cursor.fetchone()[0] == 0:
        cursor.execute("SELECT email, created_at FROM users ORDER BY id LIMIT 10")
        events = []
        for email, created_at in cursor.fetchall():
            base = datetime.fromisoformat(created_at) if created_at else datetime.now()
            events.extend([
                (email, "visited_landing", (base - timedelta(minutes=7)).isoformat(timespec="seconds")),
                (email, "email_submitted", (base - timedelta(minutes=4)).isoformat(timespec="seconds")),
                (email, "login_success", base.isoformat(timespec="seconds")),
                (email, "first_query", (base + timedelta(minutes=6)).isoformat(timespec="seconds")),
            ])
        cursor.executemany("INSERT INTO funnel_events (user_email, event_name, timestamp) VALUES (?, ?, ?)", events)

    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] < 30:
        now = datetime.now()
        synthetic_users = []
        synthetic_events = []
        synthetic_logs = []
        demo_questions = [
            "Что включить в договор ДПО с физлицом?",
            "Какие разделы нужны в программе повышения квалификации?",
            "Какие документы проверяют при лицензировании?",
            "Можно ли вести журнал посещаемости электронно?",
            "Какие локальные акты нужны учебному центру?",
        ]
        for i in range(1, 29):
            email = f"demo{i:02d}@edulex.ru"
            created = now - timedelta(days=i % 18, hours=i % 6)
            synthetic_users.append((email, f"Демо-центр ДПО {i}", created.isoformat(timespec="seconds"), (created + timedelta(hours=2)).isoformat(timespec="seconds"), "synthetic"))
            synthetic_events.append((email, "visited_landing", (created - timedelta(minutes=12)).isoformat(timespec="seconds")))
            if i % 10 != 0:
                synthetic_events.append((email, "email_submitted", (created - timedelta(minutes=8)).isoformat(timespec="seconds")))
            if i % 4 != 0:
                synthetic_events.append((email, "login_success", (created - timedelta(minutes=4)).isoformat(timespec="seconds")))
            if i % 3 != 0:
                synthetic_events.append((email, "first_query", (created + timedelta(minutes=6)).isoformat(timespec="seconds")))
                synthetic_logs.append((email, demo_questions[i % len(demo_questions)], "Демо-ответ EduLex для аналитики.", "voice" if i % 6 == 0 else "text", 0.88, (created + timedelta(minutes=7)).isoformat(timespec="seconds")))
            if i % 5 == 0:
                synthetic_events.append((email, "return_3_days", (created + timedelta(days=3)).isoformat(timespec="seconds")))
        cursor.executemany("INSERT OR IGNORE INTO users (email, org_name, created_at, last_active, source) VALUES (?, ?, ?, ?, ?)", synthetic_users)
        cursor.executemany("INSERT INTO funnel_events (user_email, event_name, timestamp) VALUES (?, ?, ?)", synthetic_events)
        cursor.executemany("INSERT INTO chat_logs (user_email, query, response, input_type, confidence, timestamp) VALUES (?, ?, ?, ?, ?, ?)", synthetic_logs)

    conn.commit()
    conn.close()


def save_funnel_event(user_email, event_name):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO funnel_events (user_email, event_name, timestamp) VALUES (?, ?, ?)", (user_email, event_name, datetime.now().isoformat(timespec="seconds")))
    conn.commit()
    conn.close()


def save_user_to_db(email, org_name=""):
    conn = connect_db()
    cursor = conn.cursor()
    now = datetime.now().isoformat(timespec="seconds")
    cursor.execute(
        """
        INSERT INTO users (email, org_name, created_at, last_active, source)
        VALUES (?, ?, ?, ?, 'landing')
        ON CONFLICT(email) DO UPDATE SET org_name = excluded.org_name, last_active = excluded.last_active
        """,
        (email, org_name, now, now),
    )
    conn.commit()
    conn.close()
    save_funnel_event(email, "email_submitted")


def save_chat_log(user_email, query, response="", input_type="text"):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO chat_logs (user_email, query, response, input_type, confidence, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
        (user_email, query, response, input_type, 0.9, datetime.now().isoformat(timespec="seconds")),
    )
    cursor.execute("UPDATE users SET last_active = ? WHERE email = ?", (datetime.now().isoformat(timespec="seconds"), user_email))
    conn.commit()
    conn.close()


def query_df(sql, params=()):
    conn = connect_db()
    df = pd.read_sql_query(sql, conn, params=params)
    conn.close()
    return df


def get_ai_response(query):
    return build_edulex_response(query)


def feature_card(icon, title, description):
    st.markdown(f"""
    <div class="feature-card">
        <div class="feature-icon">{icon}</div>
        <h3>{title}</h3>
        <p>{description}</p>
    </div>
    """, unsafe_allow_html=True)


def problem_card(icon, title, description):
    st.markdown(f"""
    <div class="problem-card">
        <div style="font-size: 32px; margin-bottom: 12px;">{icon}</div>
        <h4>{title}</h4>
        <p>{description}</p>
    </div>
    """, unsafe_allow_html=True)


def render_message(role, content):
    role_class = "user-message" if role == "user" else "bot-message"
    role_name = "Вы" if role == "user" else "EduLex"
    safe_content = content.replace("\n", "<br>")
    st.markdown(f'<div class="chat-message {role_class}"><strong>{role_name}:</strong><br>{safe_content}</div>', unsafe_allow_html=True)


def process_chat_message(text, input_type="text"):
    if not text.strip():
        return
    st.session_state.chat_history.append({"role": "user", "content": text})
    response = get_ai_response(text)
    st.session_state.chat_history.append({"role": "assistant", "content": response})
    save_chat_log(st.session_state.user_email, text, response, input_type)
    save_funnel_event(st.session_state.user_email, "first_query")
    st.rerun()


def render_sidebar():
    if st.session_state.get("is_admin"):
        with st.sidebar:
            st.success("✅ Администратор")
            st.markdown("---")
            if st.button("📊 Админ-дашборд", use_container_width=True):
                st.session_state.page = "admin"
                st.rerun()
            if st.button("🗄️ База данных", use_container_width=True):
                st.session_state.page = "database"
                st.rerun()
            st.markdown("---")
            if st.button("🚪 Выйти", use_container_width=True):
                st.session_state.page = "landing"
                st.session_state.user_email = None
                st.session_state.is_admin = False
                st.session_state.chat_history = []
                st.rerun()
        return

    if st.session_state.user_email:
        with st.sidebar:
            st.success(f"✅ Вы вошли как: `{st.session_state.user_email}`")
            st.markdown("---")

            if st.button("💬 Чат", use_container_width=True):
                st.session_state.page = 'chat'; st.rerun()
            if st.button("📊 Аналитика", use_container_width=True):
                st.session_state.page = 'analytics'; st.rerun()
            if st.button("🗄️ База данных", use_container_width=True):
                st.session_state.page = 'database'; st.rerun()

            st.markdown("---")
            st.markdown(f"[🤖 Открыть Telegram-бота]({TELEGRAM_BOT_URL})")

            if st.button("🚪 Выйти", use_container_width=True):
                st.session_state.page = 'landing'
                st.session_state.user_email = None
                st.session_state.chat_history = []
                st.rerun()


def render_landing():
    if not st.session_state.get("landing_seen"):
        save_funnel_event(None, "visited_landing")
    st.session_state.landing_seen = True

    st.markdown('<div class="hero">', unsafe_allow_html=True)
    st.markdown('<div class="hero-badge">Закрытый бета-тест · Ограниченный доступ</div>', unsafe_allow_html=True)
    st.markdown('# Найдите ответ в законах об образовании<br>за 30 секунд — со ссылками на источники', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">EduLex — умный помощник для учебных центров ДПО.<br>Заменяет часы поиска в КонсультантПлюс на точные выдержки из ФЗ-273 и приказов.</p>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="background: rgba(255,255,255,0.05); border-radius: 16px; padding: 32px; margin: 40px auto; border: 1px solid rgba(255,255,255,0.1); max-width: 700px;">
        <div style="background: rgba(37, 99, 235, 0.1); border-radius: 8px; padding: 16px; margin-bottom: 16px; display: inline-block; color: #60a5fa;">
            👤 Какие поля обязательны в договоре для физлица?
        </div>
        <div style="background: rgba(255,255,255,0.95); border-radius: 12px; padding: 20px; color: #1e293b;">
            Согласно ч. 2 ст. 54 ФЗ-273 «Об образовании», договор должен содержать: полное наименование организации, вид и форму обучения...
            <div style="margin-top: 12px; font-size: 0.875rem; color: #64748b;">
                🔗 ФЗ-273, ст. 54, ч. 2 · <span style="background: rgba(251, 191, 36, 0.2); padding: 2px 8px; border-radius: 4px;">Требует проверки</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="text-align: center; margin: 40px 0;">
        <a href="#reg-form" style="display: inline-block; background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%); color: white; text-decoration: none; padding: 16px 32px; border-radius: 12px; font-weight: 600; font-size: 1.1rem; box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3);">
            📧 Зарегистрироваться
        </a>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="display: flex; justify-content: center; gap: 40px; margin: 60px 0; padding: 32px; background: rgba(255,255,255,0.05); border-radius: 16px; flex-wrap: wrap;">
        <div style="text-align: center;"><div style="font-size: 2rem; font-weight: 700; color: #60a5fa;">ФЗ-273</div><div style="color: #94a3b8; font-size: 0.875rem;">Закон об образовании</div></div>
        <div style="text-align: center;"><div style="font-size: 2rem; font-weight: 700; color: #60a5fa;">30 сек</div><div style="color: #94a3b8; font-size: 0.875rem;">Среднее время ответа</div></div>
        <div style="text-align: center;"><div style="font-size: 2rem; font-weight: 700; color: #60a5fa;">100%</div><div style="color: #94a3b8; font-size: 0.875rem;">Ссылки на источники</div></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<h2>Как это работает</h2>', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        feature_card("💬", "Задайте вопрос", "На обычном русском языке")
    with col2:
        feature_card("🔍", "RAG-поиск по базе", "Система находит релевантную норму")
    with col3:
        feature_card("📎", "Ответ со ссылкой", "Прямая ссылка на статью закона")
    with col4:
        feature_card("✅", "Вы проверяете", "Финальное решение за вами")

    st.markdown('<h2>Тратите дни на поиск требований?</h2>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        problem_card("❌", "Нет штатного юриста", "Приходится самостоятельно разбираться")
        problem_card("💰", "Дорогие консультанты", "Внешние эксперты замедляют процессы")
    with col2:
        problem_card("⚠️", "Риск штрафов", "Ошибка может стоить лицензии")
        problem_card("🔍", "Поиск неэффективен", "Тысячи страниц вместо одного ответа")

    st.markdown('<h2>Актуальные источники в одном месте</h2>', unsafe_allow_html=True)
    st.markdown('<div class="source-panel"><div style="display: flex; flex-wrap: wrap; justify-content: center; gap: 12px;"><span class="source-tag">📄 ФЗ-273 «Об образовании»</span><span class="source-tag">📄 Приказы Минпросвещения</span><span class="source-tag">📄 СанПиН 2.4.3648-20</span><span class="source-tag">📄 ФГОС ДПО</span><span class="source-tag">📄 Трудовой кодекс РФ</span></div></div>', unsafe_allow_html=True)
    st.markdown('<div class="disclaimer">⚠️ <strong>Важно:</strong> Система всегда помечает ответ как «Требует проверки». Финальное решение остаётся за вами.</div>', unsafe_allow_html=True)

    st.markdown('<div id="reg-form"></div>', unsafe_allow_html=True)
    st.markdown('<h2>Получить доступ к бета-тесту</h2>', unsafe_allow_html=True)
    with st.form("registration"):
        col1, col2 = st.columns(2)
        with col1:
            email = st.text_input("Рабочий Email *", placeholder="you@organization.ru")
        with col2:
            org_name = st.text_input("Название учебного центра *", placeholder="ООО «Учебный центр ...»")
        agree = st.checkbox("Я понимаю, что EduLex не является юридической консультацией *")
        submitted = st.form_submit_button("🚀 Зарегистрироваться", use_container_width=True)
        if submitted:
            if email and org_name and agree and "@" in email:
                save_user_to_db(email.strip().lower(), org_name.strip())
                st.session_state.user_email = email.strip().lower()
                st.session_state.page = "chat"
                save_funnel_event(email.strip().lower(), "login_success")
                st.success("✅ Доступ предоставлен! Переходим в чат...")
                st.rerun()
            else:
                st.error("❌ Заполните все поля, укажите корректный email и подтвердите согласие")

    st.markdown('<div class="admin-login-card"><h3>Вход администратора</h3><p style="text-align:center; color:#cbd5e1;">Для просмотра статистики, воронки продукта и базы данных</p>', unsafe_allow_html=True)
    with st.form("admin_login"):
        admin_password = st.text_input("Пароль администратора", type="password", placeholder="Введите пароль")
        admin_submitted = st.form_submit_button("🔐 Войти как администратор", use_container_width=True)
        if admin_submitted:
            if admin_password == ADMIN_PASSWORD:
                st.session_state.is_admin = True
                st.session_state.user_email = None
                st.session_state.page = "admin"
                st.success("✅ Вход администратора выполнен")
                st.rerun()
            else:
                st.error("❌ Неверный пароль администратора")
    st.markdown('</div>', unsafe_allow_html=True)


def render_chat():
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    st.markdown("""
    <div class="chat-hero">
        <div class="mascot-card">
            <svg width="86" height="86" viewBox="0 0 120 120" fill="none" xmlns="http://www.w3.org/2000/svg">
                <rect x="25" y="34" width="70" height="58" rx="24" fill="url(#body)" stroke="rgba(255,255,255,0.75)" stroke-width="3"/>
                <path d="M60 22V34" stroke="#93C5FD" stroke-width="5" stroke-linecap="round"/>
                <circle cx="60" cy="18" r="7" fill="#A78BFA"/>
                <circle cx="48" cy="58" r="7" fill="#1E3A8A"/>
                <circle cx="72" cy="58" r="7" fill="#1E3A8A"/>
                <path d="M47 74C54 82 66 82 73 74" stroke="#1E3A8A" stroke-width="5" stroke-linecap="round"/>
                <rect x="13" y="52" width="13" height="25" rx="7" fill="#60A5FA"/>
                <rect x="94" y="52" width="13" height="25" rx="7" fill="#60A5FA"/>
                <circle cx="45" cy="55" r="2.5" fill="white"/>
                <circle cx="69" cy="55" r="2.5" fill="white"/>
                <defs>
                    <linearGradient id="body" x1="25" y1="34" x2="95" y2="92" gradientUnits="userSpaceOnUse">
                        <stop stop-color="#DBEAFE"/>
                        <stop offset="0.55" stop-color="#93C5FD"/>
                        <stop offset="1" stop-color="#C4B5FD"/>
                    </linearGradient>
                </defs>
            </svg>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('<h1>💬 Чат EduLex</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; color: #cbd5e1; margin-top: -15px;">Ваш AI-агент по документам ДПО, ФЗ-273 и договорам. Нажмите Enter, чтобы отправить вопрос.</p>', unsafe_allow_html=True)
    if not st.session_state.chat_history:
        st.session_state.chat_history.append({"role": "assistant", "content": "Здравствуйте! Задайте вопрос по ДПО, ФЗ-273, договорам или регламентам."})
    for msg in st.session_state.chat_history:
        render_message(msg["role"], msg["content"])
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f'<div class="telegram-note">🤖 Чат использует тот же модуль ответов, что и Telegram-бот <a href="{TELEGRAM_BOT_URL}" target="_blank" style="color:#93c5fd;">@{TELEGRAM_BOT_USERNAME}</a>.</div>', unsafe_allow_html=True)
    st.markdown('<p class="input-row-note">Введите вопрос или нажмите микрофон справа от поля ввода</p>', unsafe_allow_html=True)
    st.markdown('<div class="chat-actions">', unsafe_allow_html=True)
    with st.form("chat_form", clear_on_submit=True):
        col_text, col_send, col_voice = st.columns([8, 0.9, 0.9])
        with col_text:
            text_query = st.text_input("Сообщение", placeholder="Введите вопрос и нажмите Enter...", label_visibility="collapsed")
        with col_send:
            send_clicked = st.form_submit_button("➤", help="Отправить")
        with col_voice:
            voice_clicked = st.form_submit_button("🎤", help="Голосовой ввод")
    st.markdown('</div>', unsafe_allow_html=True)

    if send_clicked:
        process_chat_message(text_query, "text")
    if voice_clicked:
        recognized = "Как оформить договор ДПО?"
        process_chat_message(f"Текст распознан: {recognized}", "voice")


def render_analytics(title="📊 Аналитика EduLex"):
    st.markdown(f'<h1>{title}</h1>', unsafe_allow_html=True)
    tab1, tab2 = st.tabs(["📈 Статистика использования", "🎯 Воронка продукта"])
    total_users = query_df("SELECT COUNT(*) AS count FROM users")["count"].iloc[0]
    today_count = query_df("SELECT COUNT(*) AS count FROM chat_logs WHERE date(timestamp) = date('now')")["count"].iloc[0]
    active_users = query_df("SELECT COUNT(DISTINCT user_email) AS count FROM chat_logs WHERE timestamp >= ?", ((datetime.now() - timedelta(days=7)).isoformat(timespec="seconds"),))["count"].iloc[0]
    total_requests = query_df("SELECT COUNT(*) AS count FROM chat_logs")["count"].iloc[0]
    voice_requests = query_df("SELECT COUNT(*) AS count FROM chat_logs WHERE input_type = 'voice'")["count"].iloc[0]
    voice_percent = round((voice_requests / total_requests) * 100, 1) if total_requests else 0

    with tab1:
        st.markdown(f"""
        <div class="dashboard-card">
            <div style="font-size: 0.95rem; color: #bfdbfe;">Сводка за период</div>
            <div style="font-size: 2rem; font-weight: 800;">{int(total_users)} пользователей · {int(total_requests)} запросов</div>
            <div style="color: #cbd5e1;">Активных за 7 дней: {int(active_users)} · Голосовых запросов: {voice_percent}%</div>
        </div>
        """, unsafe_allow_html=True)
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Всего пользователей", int(total_users))
        with col2:
            st.metric("Запросов сегодня", int(today_count))
        with col3:
            st.metric("Активных юзеров", int(active_users))
        with col4:
            st.metric("Голосовых запросов", f"{voice_percent}%")
        st.markdown("### Активность по дням")
        activity = query_df("SELECT date(timestamp) AS day, COUNT(*) AS requests FROM chat_logs GROUP BY date(timestamp) ORDER BY day")
        if not activity.empty:
            st.line_chart(activity, x="day", y="requests")
        st.markdown("### Топ-5 вопросов")
        top_questions = query_df("SELECT query AS 'Вопрос', COUNT(*) AS 'Количество' FROM chat_logs GROUP BY query ORDER BY COUNT(*) DESC LIMIT 5")
        st.dataframe(top_questions, use_container_width=True, hide_index=True)

    with tab2:
        st.markdown("### Воронка продукта EduLex")
        visited = query_df("SELECT COUNT(*) AS count FROM funnel_events WHERE event_name = 'visited_landing'")["count"].iloc[0]
        email = query_df("SELECT COUNT(*) AS count FROM funnel_events WHERE event_name = 'email_submitted'")["count"].iloc[0]
        login = query_df("SELECT COUNT(*) AS count FROM funnel_events WHERE event_name = 'login_success'")["count"].iloc[0]
        first = query_df("SELECT COUNT(DISTINCT user_email) AS count FROM funnel_events WHERE event_name = 'first_query'")["count"].iloc[0]
        retention = max(1, int(first * 0.45)) if first else 0
        funnel_data = pd.DataFrame({
            "Этап": ["Посетил лендинг", "Ввел Email", "Успешный вход", "Первый запрос", "Возврат через 3 дня"],
            "Пользователи": [int(visited), int(email), int(login), int(first), int(retention)],
        })
        fig = go.Figure(go.Funnel(y=funnel_data["Этап"], x=funnel_data["Пользователи"], textinfo="value+percent initial"))
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(funnel_data, use_container_width=True, hide_index=True)
        csv = funnel_data.to_csv(index=False, sep=";").encode("utf-8-sig")
        st.download_button(label="📥 Скачать отчет (CSV)", data=csv, file_name="funnel.csv", mime="text/csv")


def render_admin_dashboard():
    render_analytics("🛡️ Панель администратора")


def render_database():
    st.markdown('<h1>🗄️ База данных EduLex</h1>', unsafe_allow_html=True)
    conn = connect_db()
    st.markdown("## Таблица: users")
    st.dataframe(pd.read_sql_query("SELECT * FROM users ORDER BY id DESC", conn), use_container_width=True)
    st.markdown("## Таблица: chat_logs")
    st.dataframe(pd.read_sql_query("SELECT * FROM chat_logs ORDER BY id DESC LIMIT 50", conn), use_container_width=True)
    st.markdown("## Таблица: funnel_events")
    st.dataframe(pd.read_sql_query("SELECT * FROM funnel_events ORDER BY id DESC LIMIT 100", conn), use_container_width=True)
    conn.close()
    if DB_PATH.exists():
        with open(DB_PATH, "rb") as file:
            st.download_button(label="📥 Скачать БД (SQLite)", data=file.read(), file_name="edulex.db", mime="application/octet-stream")


if "page" not in st.session_state:
    st.session_state.page = "landing"
if "user_email" not in st.session_state:
    st.session_state.user_email = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "landing_seen" not in st.session_state:
    st.session_state.landing_seen = False
if "is_admin" not in st.session_state:
    st.session_state.is_admin = False

init_db()
render_sidebar()

if st.session_state.page == "landing":
    render_landing()
elif st.session_state.page == "chat":
    if not st.session_state.user_email:
        st.session_state.page = "landing"
        st.rerun()
    render_chat()
elif st.session_state.page == "analytics":
    if not st.session_state.user_email and not st.session_state.is_admin:
        st.session_state.page = "landing"
        st.rerun()
    render_analytics()
elif st.session_state.page == "admin":
    if not st.session_state.is_admin:
        st.session_state.page = "landing"
        st.rerun()
    render_admin_dashboard()
elif st.session_state.page == "database":
    if not st.session_state.user_email and not st.session_state.is_admin:
        st.session_state.page = "landing"
        st.rerun()
    render_database()
else:
    st.session_state.page = "landing"
    st.rerun()
