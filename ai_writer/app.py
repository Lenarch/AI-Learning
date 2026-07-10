# app.py  –  AI Yazar  |  Ollama + Streamlit
# ============================================================

import streamlit as st
from datetime import datetime

from database       import init_db, save_conversation, get_all_conversations, get_conversation, delete_conversation, delete_all_conversations
from ollama_client  import is_ollama_running, get_available_models, chat_stream
from exporters      import export_txt, export_pdf, get_stats
from prompts        import SYSTEM_PROMPTS, WRITING_SUBTYPES, WRITING_SUBTYPE_PROMPTS, MODES_INFO

# ─────────────────────────────────────────────────────────────
# Sayfa yapılandırması  (MUTLAKA ilk Streamlit çağrısı olmalı)
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Yazar | Yapay Zeka Asistanı",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────
# Premium CSS
# ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Google Font ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Genel ── */
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.stApp {
    background: linear-gradient(135deg, #0d0d1a 0%, #0f0f2e 40%, #0d1a2e 100%);
    min-height: 100vh;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: rgba(15,10,40,0.95) !important;
    border-right: 1px solid rgba(124,58,237,0.25) !important;
    backdrop-filter: blur(20px);
}
[data-testid="stSidebar"] * { color: #e2e8f0 !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(124,58,237,0.4); border-radius: 10px; }

/* ── Logo & başlık ── */
.logo-container {
    text-align: center;
    padding: 24px 16px 16px;
    border-bottom: 1px solid rgba(124,58,237,0.2);
    margin-bottom: 16px;
}
.logo-title {
    font-size: 1.55rem;
    font-weight: 700;
    background: linear-gradient(135deg, #a78bfa, #60a5fa, #34d399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -0.5px;
}
.logo-sub {
    font-size: 0.72rem;
    color: #64748b !important;
    margin-top: 2px;
    letter-spacing: 1px;
    text-transform: uppercase;
}

/* ── Ollama durum bandı ── */
.status-badge {
    display: inline-flex; align-items: center; gap: 6px;
    padding: 5px 12px; border-radius: 20px;
    font-size: 0.75rem; font-weight: 600; letter-spacing: 0.3px;
}
.status-ok  { background: rgba(52,211,153,0.15); color: #34d399 !important; border: 1px solid rgba(52,211,153,0.3); }
.status-err { background: rgba(239,68,68,0.15);  color: #f87171 !important; border: 1px solid rgba(239,68,68,0.3); }

/* ── Mod seçici butonları ── */
.stButton > button {
    border-radius: 10px !important;
    border: 1px solid rgba(124,58,237,0.3) !important;
    background: rgba(124,58,237,0.08) !important;
    color: #c4b5fd !important;
    transition: all 0.2s ease !important;
    font-weight: 500 !important;
    font-size: 0.85rem !important;
}
.stButton > button:hover {
    background: rgba(124,58,237,0.25) !important;
    border-color: rgba(124,58,237,0.6) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 20px rgba(124,58,237,0.3) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* ── Aktif mod butonu ── */
.active-mode > button {
    background: linear-gradient(135deg, rgba(124,58,237,0.4), rgba(79,70,229,0.4)) !important;
    border-color: rgba(124,58,237,0.7) !important;
    box-shadow: 0 0 15px rgba(124,58,237,0.3) !important;
    color: #fff !important;
}

/* ── Select / Slider ── */
.stSelectbox label, .stSlider label, .stRadio label { color: #94a3b8 !important; font-size: 0.8rem !important; }
.stSelectbox > div > div {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(124,58,237,0.3) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
}
.stSlider > div > div > div { background: #7c3aed !important; }

/* ── Chat mesajları ── */
[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.06) !important;
    border-radius: 14px !important;
    padding: 12px 16px !important;
    margin-bottom: 12px !important;
    backdrop-filter: blur(10px);
    animation: fadeIn 0.3s ease;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]),
[data-testid="stChatMessage"]:has(.user-avatar) {
    border-left: 3px solid #60a5fa !important;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]),
[data-testid="stChatMessage"]:has(.assistant-avatar) {
    border-left: 3px solid #a78bfa !important;
}
@keyframes fadeIn {
    from { opacity: 0; transform: translateY(6px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* ── Markdown içeriği ── */
[data-testid="stMarkdownContainer"] {
    color: #e2e8f0 !important;
    font-size: 0.95rem !important;
    line-height: 1.7 !important;
}
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3 {
    color: #a78bfa !important;
    font-weight: 700 !important;
}
[data-testid="stMarkdownContainer"] code {
    background: rgba(124,58,237,0.15) !important;
    color: #c4b5fd !important;
    border-radius: 5px !important;
    padding: 2px 6px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.85em !important;
}
[data-testid="stMarkdownContainer"] pre {
    background: rgba(13,13,26,0.8) !important;
    border: 1px solid rgba(124,58,237,0.3) !important;
    border-radius: 10px !important;
    padding: 14px !important;
}
[data-testid="stMarkdownContainer"] pre code {
    background: transparent !important;
    color: #e2e8f0 !important;
    padding: 0 !important;
}

/* ── Chat input ── */
[data-testid="stChatInput"] {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(124,58,237,0.4) !important;
    border-radius: 14px !important;
    color: #e2e8f0 !important;
    backdrop-filter: blur(10px);
}
[data-testid="stChatInput"]:focus-within {
    border-color: rgba(124,58,237,0.8) !important;
    box-shadow: 0 0 0 2px rgba(124,58,237,0.2) !important;
}
.stChatInput textarea { color: #e2e8f0 !important; }

/* ── İstatistik kartları ── */
.stat-bar {
    display: flex; gap: 10px; flex-wrap: wrap;
    margin: 8px 0 16px;
}
.stat-chip {
    background: rgba(124,58,237,0.1);
    border: 1px solid rgba(124,58,237,0.25);
    border-radius: 20px;
    padding: 4px 12px;
    font-size: 0.75rem;
    color: #a78bfa;
    font-weight: 500;
}

/* ── Karşılama ekranı ── */
.welcome-title {
    font-size: 2.6rem;
    font-weight: 800;
    background: linear-gradient(135deg, #a78bfa 0%, #60a5fa 50%, #34d399 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    text-align: center;
    margin-bottom: 8px;
    letter-spacing: -1px;
}
.welcome-sub {
    text-align: center;
    color: #64748b;
    font-size: 1rem;
    margin-bottom: 40px;
}
.feature-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(124,58,237,0.2);
    border-radius: 16px;
    padding: 24px;
    text-align: center;
    transition: all 0.25s ease;
    cursor: default;
}
.feature-card:hover {
    border-color: rgba(124,58,237,0.5);
    background: rgba(124,58,237,0.08);
    transform: translateY(-3px);
    box-shadow: 0 8px 30px rgba(124,58,237,0.2);
}
.feature-icon { font-size: 2rem; margin-bottom: 10px; }
.feature-name { font-size: 1rem; font-weight: 700; color: #c4b5fd; margin-bottom: 6px; }
.feature-desc { font-size: 0.82rem; color: #64748b; line-height: 1.5; }

/* ── Geçmiş öğeleri ── */
.history-item {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(124,58,237,0.15);
    border-radius: 10px;
    padding: 10px 12px;
    margin-bottom: 6px;
    cursor: pointer;
    transition: all 0.2s;
    font-size: 0.82rem;
}
.history-item:hover {
    border-color: rgba(124,58,237,0.4);
    background: rgba(124,58,237,0.1);
}
.history-date { color: #475569; font-size: 0.7rem; margin-top: 2px; }

/* ── Bölüm başlıkları (sidebar) ── */
.section-label {
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: #475569 !important;
    margin: 16px 0 8px;
}

/* ── Expander ── */
.streamlit-expanderHeader { color: #94a3b8 !important; }

/* ── Divider ── */
hr { border-color: rgba(124,58,237,0.15) !important; }

/* Gizle: Streamlit default header/footer */
#MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# Başlangıç / Session State
# ─────────────────────────────────────────────────────────────
init_db()

def _init_state():
    defaults = {
        "messages":       [],
        "mode":           "writing",
        "language":       "tr",
        "conv_id":        None,
        "conv_title":     "",
        "writing_sub":    "📝 Blog Yazısı",
        "temperature":    0.7,
        "max_tokens":     2048,
        "model":          None,
        "refresh_models": True,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

_init_state()
lang = st.session_state.language
L    = lang  # kısayol


# ─────────────────────────────────────────────────────────────
# Yardımcı fonksiyonlar
# ─────────────────────────────────────────────────────────────

def new_chat():
    st.session_state.messages   = []
    st.session_state.conv_id    = None
    st.session_state.conv_title = ""

def load_conv(cid: int):
    c = get_conversation(cid)
    if c:
        st.session_state.messages   = c["messages"]
        st.session_state.mode       = c["mode"]
        st.session_state.language   = c["language"]
        st.session_state.conv_id    = cid
        st.session_state.conv_title = c["title"]

def mode_icon(m: str) -> str:
    return MODES_INFO[m][L]["icon"]

def mode_name(m: str) -> str:
    return MODES_INFO[m][L]["name"]

def auto_title(messages: list) -> str:
    for m in messages:
        if m["role"] == "user":
            return m["content"][:50].strip() + ("…" if len(m["content"]) > 50 else "")
    return "Yeni Sohbet"

def build_system_prompt() -> str:
    base = SYSTEM_PROMPTS[L][st.session_state.mode]
    if st.session_state.mode == "writing":
        sub_key = WRITING_SUBTYPES[L].get(st.session_state.writing_sub, "blog")
        extra   = WRITING_SUBTYPE_PROMPTS.get(sub_key, "")
        return base + f"\n\n**Şu an seçili tür:** {st.session_state.writing_sub}\n{extra}"
    return base

def full_stats_text() -> str:
    all_text = " ".join(m["content"] for m in st.session_state.messages if m["role"] == "assistant")
    return all_text

UI_TEXT = {
    "tr": {
        "new_chat":      "✨ Yeni Sohbet",
        "mode_label":    "MOD",
        "model_label":   "Model",
        "no_model":      "⚠️ Model bulunamadı",
        "settings":      "⚙️ Ayarlar",
        "temp_label":    "Sıcaklık",
        "tokens_label":  "Max Token",
        "lang_label":    "DİL",
        "history":       "GEÇMİŞ",
        "no_history":    "Henüz sohbet yok.",
        "del_all":       "🗑️ Tümünü Sil",
        "export":        "DIŞA AKTAR",
        "dl_txt":        "📄 TXT İndir",
        "dl_pdf":        "📑 PDF İndir",
        "no_export":     "Dışa aktarılacak mesaj yok.",
        "stats":         "İstatistik",
        "words":         "kelime",
        "chars":         "karakter",
        "read":          "dk okuma",
        "writing_type":  "Yazı Türü",
        "placeholder":   "Mesajınızı yazın…",
        "status_ok":     "● Ollama Bağlı",
        "status_err":    "● Ollama Bağlı Değil",
        "welcome_title": "🧠 AI Yazar",
        "welcome_sub":   "Ollama destekli güçlü yapay zeka asistanı",
        "choose_mode":   "Başlamak için sol taraftan bir mod seçin.",
        "ollama_warn":   "⚠️ **Ollama bağlantısı yok!** Lütfen terminalde `ollama serve` komutunu çalıştırın.",
        "thinking":      "Düşünüyor…",
        "saved":         "✅ Konuşma kaydedildi",
    },
    "en": {
        "new_chat":      "✨ New Chat",
        "mode_label":    "MODE",
        "model_label":   "Model",
        "no_model":      "⚠️ No models found",
        "settings":      "⚙️ Settings",
        "temp_label":    "Temperature",
        "tokens_label":  "Max Tokens",
        "lang_label":    "LANGUAGE",
        "history":       "HISTORY",
        "no_history":    "No conversations yet.",
        "del_all":       "🗑️ Delete All",
        "export":        "EXPORT",
        "dl_txt":        "📄 Download TXT",
        "dl_pdf":        "📑 Download PDF",
        "no_export":     "No messages to export.",
        "stats":         "Statistics",
        "words":         "words",
        "chars":         "chars",
        "read":          "min read",
        "writing_type":  "Writing Type",
        "placeholder":   "Type your message…",
        "status_ok":     "● Ollama Connected",
        "status_err":    "● Ollama Disconnected",
        "welcome_title": "🧠 AI Writer",
        "welcome_sub":   "Powerful AI assistant powered by Ollama",
        "choose_mode":   "Select a mode from the left panel to get started.",
        "ollama_warn":   "⚠️ **No Ollama connection!** Please run `ollama serve` in your terminal.",
        "thinking":      "Thinking…",
        "saved":         "✅ Conversation saved",
    }
}
T = UI_TEXT[L]

# ─────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────
with st.sidebar:

    # Logo
    st.markdown("""
    <div class="logo-container">
        <div class="logo-title">🧠 AI Yazar</div>
        <div class="logo-sub">Ollama • Streamlit • Python</div>
    </div>
    """, unsafe_allow_html=True)

    # Ollama durumu
    ollama_ok = is_ollama_running()
    if ollama_ok:
        st.markdown(f'<div style="text-align:center;margin-bottom:12px"><span class="status-badge status-ok">{T["status_ok"]}</span></div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div style="text-align:center;margin-bottom:12px"><span class="status-badge status-err">{T["status_err"]}</span></div>', unsafe_allow_html=True)

    # Yeni sohbet
    if st.button(T["new_chat"], use_container_width=True, key="btn_new_chat"):
        new_chat()
        st.rerun()

    st.markdown("---")

    # ── Mod seçimi ──
    st.markdown(f'<div class="section-label">{T["mode_label"]}</div>', unsafe_allow_html=True)
    for m_key in ["writing", "code_analysis", "software_advisor"]:
        m_info = MODES_INFO[m_key][L]
        is_active = st.session_state.mode == m_key
        btn_class = "active-mode" if is_active else ""
        col_wrap = st.container()
        if is_active:
            col_wrap.markdown(f'<div class="active-mode">', unsafe_allow_html=True)
        if col_wrap.button(
            m_info["name"],
            key=f"mode_{m_key}",
            use_container_width=True,
            help=m_info["desc"],
        ):
            st.session_state.mode = m_key
            st.rerun()

    # ── Yazı türü (sadece yazı modunda) ──
    if st.session_state.mode == "writing":
        st.markdown(f'<div class="section-label" style="margin-top:10px">{T["writing_type"]}</div>', unsafe_allow_html=True)
        subtypes = list(WRITING_SUBTYPES[L].keys())
        idx = subtypes.index(st.session_state.writing_sub) if st.session_state.writing_sub in subtypes else 0
        st.session_state.writing_sub = st.selectbox(
            "",
            subtypes,
            index=idx,
            label_visibility="collapsed",
            key="writing_sub_sel",
        )

    st.markdown("---")

    # ── Model seçimi ──
    st.markdown(f'<div class="section-label">{T["model_label"]}</div>', unsafe_allow_html=True)
    if ollama_ok:
        models = get_available_models()
        if models:
            if st.session_state.model not in models:
                st.session_state.model = models[0]
            sel_idx = models.index(st.session_state.model) if st.session_state.model in models else 0
            st.session_state.model = st.selectbox("", models, index=sel_idx, label_visibility="collapsed", key="model_sel")
        else:
            st.warning(T["no_model"])
            st.session_state.model = None
    else:
        st.error(T["no_model"])
        st.session_state.model = None

    # ── Ayarlar ──
    with st.expander(T["settings"]):
        st.session_state.temperature = st.slider(
            T["temp_label"], 0.0, 1.5, st.session_state.temperature, 0.05, key="temp_sl"
        )
        st.session_state.max_tokens = st.slider(
            T["tokens_label"], 256, 8192, st.session_state.max_tokens, 256, key="tok_sl"
        )

    st.markdown("---")

    # ── Dil ──
    st.markdown(f'<div class="section-label">{T["lang_label"]}</div>', unsafe_allow_html=True)
    lang_choice = st.radio("", ["🇹🇷 Türkçe", "🇬🇧 English"], index=0 if L == "tr" else 1, label_visibility="collapsed", horizontal=True, key="lang_radio")
    new_lang = "tr" if "Türkçe" in lang_choice else "en"
    if new_lang != st.session_state.language:
        st.session_state.language = new_lang
        st.rerun()

    st.markdown("---")

    # ── Dışa aktarma ──
    st.markdown(f'<div class="section-label">{T["export"]}</div>', unsafe_allow_html=True)
    if st.session_state.messages:
        ts   = datetime.now().strftime("%Y%m%d_%H%M")
        ttl  = st.session_state.conv_title or "sohbet"
        msgs = [m for m in st.session_state.messages if m["role"] in ("user", "assistant")]

        st.download_button(
            T["dl_txt"],
            data=export_txt(msgs, ttl),
            file_name=f"ai_yazar_{ts}.txt",
            mime="text/plain",
            use_container_width=True,
            key="dl_txt_btn",
        )
        st.download_button(
            T["dl_pdf"],
            data=export_pdf(msgs, ttl),
            file_name=f"ai_yazar_{ts}.pdf",
            mime="application/pdf",
            use_container_width=True,
            key="dl_pdf_btn",
        )
    else:
        st.caption(T["no_export"])

    st.markdown("---")

    # ── Geçmiş ──
    st.markdown(f'<div class="section-label">{T["history"]}</div>', unsafe_allow_html=True)
    history = get_all_conversations()
    if not history:
        st.caption(T["no_history"])
    else:
        for conv in history[:20]:
            mode_ic = mode_icon(conv["mode"])
            col1, col2 = st.columns([6, 1])
            with col1:
                if st.button(
                    f"{mode_ic} {conv['title'][:30]}",
                    key=f"hist_{conv['id']}",
                    use_container_width=True,
                    help=conv["updated_at"],
                ):
                    load_conv(conv["id"])
                    st.rerun()
            with col2:
                if st.button("✕", key=f"del_{conv['id']}", help="Sil"):
                    delete_conversation(conv["id"])
                    if st.session_state.conv_id == conv["id"]:
                        new_chat()
                    st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button(T["del_all"], use_container_width=True, key="del_all_btn"):
            delete_all_conversations()
            new_chat()
            st.rerun()

# ─────────────────────────────────────────────────────────────
# ANA İÇERİK
# ─────────────────────────────────────────────────────────────

# Ollama yoksa uyarı
if not ollama_ok:
    st.warning(T["ollama_warn"])

# Başlık
current_mode_info = MODES_INFO[st.session_state.mode][L]
st.markdown(
    f"<h2 style='color:#a78bfa;font-weight:700;margin-bottom:4px'>"
    f"{current_mode_info['icon']} {current_mode_info['name']}</h2>"
    f"<p style='color:#475569;font-size:0.85rem;margin-bottom:16px'>{current_mode_info['desc']}</p>",
    unsafe_allow_html=True,
)

# ── Karşılama ekranı ──
if not st.session_state.messages:
    st.markdown(f"""
    <div class="welcome-title">{T['welcome_title']}</div>
    <div class="welcome-sub">{T['welcome_sub']}</div>
    """, unsafe_allow_html=True)

    cols = st.columns(3)
    features = [
        ("✍️", "Yazı Asistanı" if L == "tr" else "Writing Assistant",
         "Blog, makale, hikaye,\nşiir ve daha fazlası" if L == "tr" else "Blog, article, story,\npoem and more"),
        ("🔍", "Kod Analizi" if L == "tr" else "Code Analysis",
         "Çözülen problemlerin\nderinlemesine analizi" if L == "tr" else "Deep dive into\nsolved code problems"),
        ("💡", "Yazılım Danışmanı" if L == "tr" else "Software Advisor",
         "Alana göre dil & framework\nönerileri ve sebepleri" if L == "tr" else "Language & framework\nrecommendations with reasons"),
    ]
    for col, (icon, name, desc) in zip(cols, features):
        col.markdown(f"""
        <div class="feature-card">
            <div class="feature-icon">{icon}</div>
            <div class="feature-name">{name}</div>
            <div class="feature-desc">{desc}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown(f"<p style='text-align:center;color:#475569;margin-top:32px;font-size:0.9rem'>{T['choose_mode']}</p>", unsafe_allow_html=True)

# ── Mesajları göster ──
for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar="👤" if msg["role"] == "user" else "🤖"):
        st.markdown(msg["content"])

# ── İstatistik bandı ──
if st.session_state.messages:
    all_asst = " ".join(m["content"] for m in st.session_state.messages if m["role"] == "assistant")
    if all_asst.strip():
        s = get_stats(all_asst)
        st.markdown(
            f'<div class="stat-bar">'
            f'<span class="stat-chip">📊 {s["words"]} {T["words"]}</span>'
            f'<span class="stat-chip">🔤 {s["chars"]} {T["chars"]}</span>'
            f'<span class="stat-chip">⏱️ ~{s["reading_min"]} {T["read"]}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )

# ─────────────────────────────────────────────────────────────
# CHAT INPUT & RESPONSE
# ─────────────────────────────────────────────────────────────
user_input = st.chat_input(T["placeholder"], key="chat_input")

if user_input and user_input.strip():
    if not ollama_ok:
        st.error(T["ollama_warn"])
        st.stop()
    if not st.session_state.model:
        st.error("Model seçili değil. Lütfen sol panelden model seçin.")
        st.stop()

    # Kullanıcı mesajını ekle
    st.session_state.messages.append({"role": "user", "content": user_input.strip()})
    with st.chat_message("user", avatar="👤"):
        st.markdown(user_input.strip())

    # Sistem promptu oluştur
    system_prompt = build_system_prompt()
    api_messages  = [{"role": "system", "content": system_prompt}] + [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages
        if m["role"] in ("user", "assistant")
    ]

    # Yanıt üret (stream)
    with st.chat_message("assistant", avatar="🤖"):
        placeholder = st.empty()
        full_response = ""
        with st.spinner(T["thinking"]):
            for chunk in chat_stream(
                model       = st.session_state.model,
                messages    = api_messages,
                temperature = st.session_state.temperature,
                max_tokens  = st.session_state.max_tokens,
            ):
                full_response += chunk
                placeholder.markdown(full_response + "▌")

        placeholder.markdown(full_response)

    # Asistan yanıtını ekle
    st.session_state.messages.append({"role": "assistant", "content": full_response})

    # Otomatik kaydet
    if not st.session_state.conv_title:
        st.session_state.conv_title = auto_title(st.session_state.messages)

    msgs_to_save = [m for m in st.session_state.messages if m["role"] in ("user", "assistant")]
    st.session_state.conv_id = save_conversation(
        title    = st.session_state.conv_title,
        mode     = st.session_state.mode,
        language = st.session_state.language,
        messages = msgs_to_save,
        conv_id  = st.session_state.conv_id,
    )

    st.rerun()
