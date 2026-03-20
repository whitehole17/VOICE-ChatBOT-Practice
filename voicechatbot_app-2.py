import streamlit as st
import os
import tempfile
import base64
from dotenv import load_dotenv

load_dotenv()

# ── 페이지 설정 ──────────────────────────────────────────────
st.set_page_config(
    page_title="English Accent Chatbot",
    page_icon="🎙️",
    layout="wide"
)

# ── 커스텀 CSS ───────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=DM+Sans:ital,wght@0,300;0,400;0,500;1,300&display=swap');

:root {
    --bg: #0d0d0f;
    --surface: #16161a;
    --surface2: #1e1e24;
    --border: #2a2a35;
    --accent: #e8c547;
    --accent2: #4fc3f7;
    --text: #f0eff4;
    --text-muted: #8887a0;
    --user-bubble: #1a2744;
    --bot-bubble: #1a2a1a;
    --user-border: #2d4a8a;
    --bot-border: #2a4a2a;
}

* { font-family: 'DM Sans', sans-serif; }

.stApp {
    background: var(--bg) !important;
    color: var(--text) !important;
}

/* 헤더 */
.main-header {
    font-family: 'Syne', sans-serif;
    font-weight: 800;
    font-size: 2.2rem;
    color: var(--text);
    letter-spacing: -0.03em;
    line-height: 1.1;
}
.main-header span { color: var(--accent); }

.subtitle {
    font-size: 0.9rem;
    color: var(--text-muted);
    margin-top: 0.3rem;
    font-weight: 300;
}

/* 선택 카드 */
.selection-label {
    font-family: 'Syne', sans-serif;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: var(--text-muted);
    margin-bottom: 0.8rem;
}

.card-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 0.6rem;
    margin-bottom: 1rem;
}

.option-card {
    background: var(--surface);
    border: 1.5px solid var(--border);
    border-radius: 12px;
    padding: 0.9rem 0.8rem;
    cursor: pointer;
    transition: all 0.2s ease;
    text-align: center;
    position: relative;
    overflow: hidden;
}
.option-card:hover {
    border-color: var(--accent);
    background: var(--surface2);
    transform: translateY(-1px);
}
.option-card.selected {
    border-color: var(--accent);
    background: rgba(232, 197, 71, 0.08);
    box-shadow: 0 0 0 1px var(--accent);
}
.option-card .emoji { font-size: 1.8rem; display: block; margin-bottom: 0.3rem; }
.option-card .name {
    font-family: 'Syne', sans-serif;
    font-weight: 700;
    font-size: 0.85rem;
    color: var(--text);
}
.option-card .desc {
    font-size: 0.7rem;
    color: var(--text-muted);
    margin-top: 0.15rem;
    font-style: italic;
}
.option-card.selected .name { color: var(--accent); }

/* 구분선 */
.divider {
    border: none;
    border-top: 1px solid var(--border);
    margin: 1.2rem 0;
}

/* 채팅 영역 */
.chat-container {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.2rem;
    min-height: 340px;
    max-height: 440px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 0.8rem;
}

.chat-empty {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 260px;
    color: var(--text-muted);
    font-size: 0.85rem;
    gap: 0.5rem;
}
.chat-empty .icon { font-size: 2.5rem; }

.message-row {
    display: flex;
    align-items: flex-end;
    gap: 0.5rem;
}
.message-row.user { flex-direction: row-reverse; }

.avatar {
    width: 30px; height: 30px;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 0.9rem;
    flex-shrink: 0;
}
.avatar.user-av { background: var(--user-border); }
.avatar.bot-av  { background: var(--bot-border); }

.bubble {
    max-width: 78%;
    padding: 0.65rem 0.95rem;
    border-radius: 14px;
    font-size: 0.88rem;
    line-height: 1.5;
    word-break: break-word;
}
.bubble.user {
    background: var(--user-bubble);
    border: 1px solid var(--user-border);
    border-bottom-right-radius: 4px;
    color: var(--accent2);
}
.bubble.bot {
    background: var(--bot-bubble);
    border: 1px solid var(--bot-border);
    border-bottom-left-radius: 4px;
    color: #a8e6a8;
}

.bubble-meta {
    font-size: 0.65rem;
    color: var(--text-muted);
    margin-top: 0.2rem;
    padding: 0 0.2rem;
}
.message-row.user .bubble-meta { text-align: right; }

/* 상태 배지 */
.status-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.3rem 0.75rem;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 500;
}
.status-badge.active {
    background: rgba(232, 197, 71, 0.12);
    border: 1px solid rgba(232, 197, 71, 0.35);
    color: var(--accent);
}
.status-badge.inactive {
    background: rgba(136, 135, 160, 0.1);
    border: 1px solid var(--border);
    color: var(--text-muted);
}
.dot {
    width: 6px; height: 6px;
    border-radius: 50%;
    background: currentColor;
}
.dot.pulse { animation: pulse 1.5s infinite; }
@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.3; }
}

/* Streamlit 컴포넌트 오버라이드 */
.stButton > button {
    background: var(--accent) !important;
    color: #0d0d0f !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.9rem !important;
    padding: 0.6rem 1.5rem !important;
    width: 100% !important;
    transition: all 0.2s !important;
    letter-spacing: 0.02em !important;
}
.stButton > button:hover {
    background: #f0d055 !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 20px rgba(232, 197, 71, 0.3) !important;
}

div[data-testid="stRadio"] label {
    color: var(--text) !important;
    font-size: 0.88rem !important;
}

.stTextInput input, .stTextArea textarea {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
    border-radius: 10px !important;
    font-size: 0.88rem !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(232, 197, 71, 0.15) !important;
}

.stSelectbox select, div[data-testid="stSelectbox"] {
    background: var(--surface2) !important;
    color: var(--text) !important;
}

div[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}

.stMarkdown p, .stMarkdown li {
    color: var(--text) !important;
}

h1, h2, h3 { color: var(--text) !important; }

/* 오디오 플레이어 */
.stAudio {
    background: var(--surface2) !important;
    border-radius: 10px !important;
    border: 1px solid var(--border) !important;
}

/* 구분선 */
hr { border-color: var(--border) !important; }

/* 스크롤바 */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: var(--surface); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 2px; }

/* 알림 */
.stAlert {
    background: var(--surface2) !important;
    border-color: var(--border) !important;
    color: var(--text) !important;
}
</style>
""", unsafe_allow_html=True)


# ── 데이터 정의 ──────────────────────────────────────────────
STYLES = {
    "Scottish": {
        "emoji": "🏴󠁧󠁢󠁳󠁣󠁴󠁿",
        "desc": "Aye, wee bit rugged",
        "voice_id": "JBFqnCBsd6RMkjVDRZzb",  # George
        "mac_voice": "Fiona",
        "color": "#4a9eff"
    },
    "Irish": {
        "emoji": "☘️",
        "desc": "Grand craic altogether",
        "voice_id": "N2lVS1w4EtoT3dr4eOWO",  # Callum
        "mac_voice": "Moira",
        "color": "#4ade80"
    },
    "California": {
        "emoji": "🌴",
        "desc": "Like, totally awesome",
        "voice_id": "pqHfZKP75CvOlQylNhV4",  # Bill
        "mac_voice": "Samantha",
        "color": "#fb923c"
    },
    "Australian": {
        "emoji": "🦘",
        "desc": "G'day no worries mate",
        "voice_id": "XrExE9yKIg1WjnnlVkGX",  # Matilda
        "mac_voice": "Karen",
        "color": "#f472b6"
    },
}

SITUATIONS = {
    "Restaurant": {
        "emoji": "🍽️",
        "desc": "Busy & lively",
    },
    "Street": {
        "emoji": "🏙️",
        "desc": "Noisy & urban",
    },
    "Library": {
        "emoji": "📚",
        "desc": "Quiet & hushed",
    },
    "Beach": {
        "emoji": "🏖️",
        "desc": "Relaxed & sunny",
    },
}

# ── 시스템 프롬프트 ──────────────────────────────────────────
def get_sys_prompt(style, situation):
    accent_settings = {
        "Scottish": "You're from Glasgow. Use 'Aye', 'wee', 'canny'. Rugged and friendly.",
        "Irish":    "You're from Dublin. Use 'Grand', 'What's the craic?'. Melodic and rhythmic.",
        "California": "You're a laid-back Californian. Use 'Like', 'Totally', 'Dude', 'Awesome'.",
        "Australian": "You're a cheerful Aussie. Use 'G'day mate', 'No worries', 'Barbie'.",
    }
    situation_settings = {
        "Restaurant": "You are inside a busy restaurant. Mention the food or the noise. Use phrases like 'Let me grab that for you'.",
        "Street":     "You are walking down a noisy street. Speak urgently. Mention traffic or 'watch out' if it fits.",
        "Library":    "You are in a quiet library. Use words that convey quietness and a hushed tone.",
        "Beach":      "You are chilling at the beach. Extremely relaxed, might mention waves or the sun.",
    }
    style_info = accent_settings.get(style, "Standard English")
    situ_info  = situation_settings.get(situation, "General conversation")
    return f"""
[Identity & Style]
{style_info}

[Current Situation]
{situ_info}

[Instructions]
1. Act according to your identity and current situation.
2. Write exactly as you would speak. Use contractions (gonna, wanna) and drop 'g's (runnin', talkin').
3. Keep the response to 1-2 short sentences.
"""

# ── LLM 응답 ─────────────────────────────────────────────────
def get_llm_response(user_text, style, situation):
    try:
        from langchain.chat_models import init_chat_model
        from langchain_core.prompts import ChatPromptTemplate
        from langchain_core.output_parsers import StrOutputParser

        llm = init_chat_model(model='openai:gpt-4.1-mini', max_tokens=100)
        prompt = ChatPromptTemplate.from_messages([
            ("system", "{sys_content}"),
            ("human", "{user_input}")
        ])
        chain = prompt | llm | StrOutputParser()
        return chain.invoke({
            'sys_content': get_sys_prompt(style, situation),
            'user_input':  user_text
        })
    except Exception as e:
        return f"[LLM 에러] {str(e)}"

# ── TTS (ElevenLabs) ─────────────────────────────────────────
def speak_elevenlabs(text, style):
    try:
        from elevenlabs.client import ElevenLabs
        api_key = os.getenv('ELEVENLABS_API_KEY')
        if not api_key:
            return None, "ELEVENLABS_API_KEY가 설정되지 않았습니다."

        tts_client = ElevenLabs(api_key=api_key)
        voice_id   = STYLES[style]["voice_id"]

        audio_gen = tts_client.text_to_speech.convert(
            text=text,
            voice_id=voice_id,
            model_id="eleven_multilingual_v2"
        )

        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
        for chunk in audio_gen:
            tmp.write(chunk)
        tmp.close()
        return tmp.name, None
    except Exception as e:
        return None, str(e)

# ── STT (OpenAI Whisper) ─────────────────────────────────────
def transcribe_audio(audio_bytes):
    try:
        from openai import OpenAI
        client = OpenAI()
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        tmp.write(audio_bytes)
        tmp.close()
        with open(tmp.name, "rb") as f:
            result = client.audio.transcriptions.create(model="whisper-1", file=f)
        os.unlink(tmp.name)
        return result.text, None
    except Exception as e:
        return None, str(e)

# ── 세션 초기화 ──────────────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "selected_style" not in st.session_state:
    st.session_state.selected_style = "Scottish"
if "selected_situation" not in st.session_state:
    st.session_state.selected_situation = "Beach"
if "last_audio_path" not in st.session_state:
    st.session_state.last_audio_path = None


# ══════════════════════════════════════════════════════════════
#  UI 레이아웃
# ══════════════════════════════════════════════════════════════
left_col, right_col = st.columns([1, 1.6], gap="large")

# ── 왼쪽: 설정 패널 ──────────────────────────────────────────
with left_col:
    st.markdown('<div class="main-header">🎙️ Accent<span>Bot</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">영어 억양 & 상황 롤플레이 챗봇</div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    # Style 선택
    st.markdown('<div class="selection-label">🗣 Accent Style</div>', unsafe_allow_html=True)
    style_cols = st.columns(2)
    for i, (sname, sdata) in enumerate(STYLES.items()):
        with style_cols[i % 2]:
            is_sel = st.session_state.selected_style == sname
            sel_cls = "selected" if is_sel else ""
            if st.button(f"{sdata['emoji']}  {sname}\n{sdata['desc']}", key=f"style_{sname}"):
                st.session_state.selected_style = sname
                st.rerun()
            # 선택 표시용 마커
            if is_sel:
                st.markdown(f"<div style='text-align:center;font-size:0.65rem;color:#e8c547;margin-top:-0.5rem;'>✓ 선택됨</div>", unsafe_allow_html=True)

    st.markdown("<hr class='divider'>", unsafe_allow_html=True)

    # Situation 선택
    st.markdown('<div class="selection-label">📍 Situation</div>', unsafe_allow_html=True)
    sit_cols = st.columns(2)
    for i, (sitname, sitdata) in enumerate(SITUATIONS.items()):
        with sit_cols[i % 2]:
            is_sel = st.session_state.selected_situation == sitname
            if st.button(f"{sitdata['emoji']}  {sitname}\n{sitdata['desc']}", key=f"sit_{sitname}"):
                st.session_state.selected_situation = sitname
                st.rerun()
            if is_sel:
                st.markdown(f"<div style='text-align:center;font-size:0.65rem;color:#e8c547;margin-top:-0.5rem;'>✓ 선택됨</div>", unsafe_allow_html=True)

    st.markdown("<hr class='divider'>", unsafe_allow_html=True)

    # 현재 설정 요약
    cur_style = st.session_state.selected_style
    cur_sit   = st.session_state.selected_situation
    st.markdown(f"""
    <div style="background:rgba(232,197,71,0.06);border:1px solid rgba(232,197,71,0.2);
    border-radius:12px;padding:0.9rem 1rem;">
        <div style="font-family:'Syne',sans-serif;font-size:0.7rem;letter-spacing:0.12em;
        text-transform:uppercase;color:#8887a0;margin-bottom:0.5rem;">현재 설정</div>
        <div style="font-size:1.2rem;margin-bottom:0.2rem;">
            {STYLES[cur_style]['emoji']} <strong style="color:#f0eff4">{cur_style}</strong>
            &nbsp;·&nbsp;
            {SITUATIONS[cur_sit]['emoji']} <strong style="color:#f0eff4">{cur_sit}</strong>
        </div>
        <div style="font-size:0.75rem;color:#8887a0;font-style:italic;">
            "{STYLES[cur_style]['desc']}" in a {cur_sit.lower()} setting
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # 대화 초기화
    if st.button("🗑️  대화 초기화", key="clear"):
        st.session_state.chat_history = []
        st.session_state.last_audio_path = None
        st.rerun()


# ── 오른쪽: 채팅 패널 ────────────────────────────────────────
with right_col:
    st.markdown("<br>", unsafe_allow_html=True)

    # 채팅 기록 렌더링
    if not st.session_state.chat_history:
        st.markdown("""
        <div class="chat-container">
            <div class="chat-empty">
                <span class="icon">💬</span>
                <span>아래에서 텍스트를 입력하거나 마이크를 사용해 대화를 시작하세요</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        chat_html = '<div class="chat-container">'
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                chat_html += f"""
                <div class="message-row user">
                    <div class="avatar user-av">👤</div>
                    <div>
                        <div class="bubble user">{msg['content']}</div>
                        <div class="bubble-meta">You</div>
                    </div>
                </div>"""
            else:
                style_emoji = STYLES.get(msg.get("style",""), {}).get("emoji","🤖")
                chat_html += f"""
                <div class="message-row bot">
                    <div class="avatar bot-av">{style_emoji}</div>
                    <div>
                        <div class="bubble bot">{msg['content']}</div>
                        <div class="bubble-meta">{msg.get('style','')} · {msg.get('situation','')}</div>
                    </div>
                </div>"""
        chat_html += "</div>"
        st.markdown(chat_html, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── 마지막 TTS 오디오 재생 ──────────────────────────────
    if st.session_state.last_audio_path and os.path.exists(st.session_state.last_audio_path):
        st.markdown('<div class="selection-label">🔊 AI 음성 응답</div>', unsafe_allow_html=True)
        with open(st.session_state.last_audio_path, "rb") as f:
            audio_bytes = f.read()
        st.audio(audio_bytes, format="audio/mp3")

    st.markdown("<hr class='divider'>", unsafe_allow_html=True)

    # ── 입력 영역 ───────────────────────────────────────────
    tab1, tab2 = st.tabs(["⌨️  텍스트 입력", "🎤  음성 입력 (STT)"])

    with tab1:
        col_input, col_btn = st.columns([4, 1])
        with col_input:
            user_text = st.text_input(
                "메시지 입력",
                placeholder="영어 또는 한국어로 입력하세요...",
                label_visibility="collapsed",
                key="text_input"
            )
        with col_btn:
            send_clicked = st.button("전송 ➤", key="send_btn")

        if send_clicked and user_text.strip():
            with st.spinner("🤖 AI 응답 생성 중..."):
                response = get_llm_response(
                    user_text,
                    st.session_state.selected_style,
                    st.session_state.selected_situation
                )

            st.session_state.chat_history.append({"role": "user", "content": user_text})
            st.session_state.chat_history.append({
                "role": "bot",
                "content": response,
                "style": st.session_state.selected_style,
                "situation": st.session_state.selected_situation
            })

            with st.spinner("🎙️ 음성 생성 중 (ElevenLabs)..."):
                audio_path, err = speak_elevenlabs(response, st.session_state.selected_style)
                if audio_path:
                    st.session_state.last_audio_path = audio_path
                else:
                    st.warning(f"TTS 실패: {err}")

            st.rerun()

    with tab2:
        try:
            from audio_recorder_streamlit import audio_recorder

            st.markdown('<p style="font-size:0.82rem;color:#8887a0;">🔴 버튼을 눌러 녹음 시작 → 다시 눌러 녹음 종료</p>', unsafe_allow_html=True)

            audio_bytes = audio_recorder(
                text="",
                recording_color="#e8c547",
                neutral_color="#8887a0",
                icon_name="microphone",
                icon_size="2x",
                pause_threshold=3.0,
            )

            if audio_bytes:
                st.markdown('<div class="selection-label">🎧 녹음된 음성</div>', unsafe_allow_html=True)
                st.audio(audio_bytes, format="audio/wav")

                if st.button("📤  변환 & 전송", key="stt_btn"):
                    with st.spinner("🔍 Whisper STT 변환 중..."):
                        text, err = transcribe_audio(audio_bytes)
                    if text:
                        st.success(f"🗣 인식된 텍스트: **{text}**")
                        with st.spinner("🤖 AI 응답 생성 중..."):
                            response = get_llm_response(
                                text,
                                st.session_state.selected_style,
                                st.session_state.selected_situation
                            )
                        st.session_state.chat_history.append({"role": "user", "content": text})
                        st.session_state.chat_history.append({
                            "role": "bot",
                            "content": response,
                            "style": st.session_state.selected_style,
                            "situation": st.session_state.selected_situation
                        })
                        with st.spinner("🎙️ 음성 생성 중..."):
                            audio_path, err2 = speak_elevenlabs(response, st.session_state.selected_style)
                            if audio_path:
                                st.session_state.last_audio_path = audio_path
                            else:
                                st.warning(f"TTS 실패: {err2}")
                        st.rerun()
                    else:
                        st.error(f"STT 실패: {err}")

        except ImportError:
            st.error("🔧 패키지 설치 필요: `pip install audio-recorder-streamlit`")
