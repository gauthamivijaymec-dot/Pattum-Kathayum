"""
Paattum Kathayum - songs, stories and moves for every learner.
Bento-dashboard layout.  Run with: streamlit run app.py
"""

import html as H

import streamlit as st
import streamlit.components.v1 as components

import audio_utils
import dance_art
import lessons
import llm
import rooms
import widgets

st.set_page_config(
    page_title="Paattum Kathayum",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------
# Progress: XP, levels, badges
# ---------------------------------------------------------

BADGES = {
    "first": ("🌱", "First lesson"),
    "story": ("📖", "Storyteller"),
    "song": ("🎤", "Singer"),
    "dance": ("💃", "Dancer"),
    "cards": ("🃏", "Memory master"),
    "quiz": ("🏆", "Quiz champion"),
    "teach": ("👩‍🏫", "Teacher"),
}

# (achievement key, view name, label)
JOURNEY = [
    ("read", "understand", "📖 Understand"),
    ("story", "story", "🌾 Story"),
    ("song", "song", "🎶 Song"),
    ("dance", "dance", "💃 Dance"),
    ("cards", "cards", "🃏 Flashcards"),
    ("quiz", "quiz", "✅ Quiz"),
    ("teach", "teach", "🎤 Teach back"),
]

SAMPLE_SOURCE = (
    "Voltage is the push that moves electric charge in a circuit. "
    "Current is the amount of charge flowing per second. "
    "Resistance opposes the flow of current. "
    "Ohm's law states that V = I x R."
)

S = st.session_state
for k, v in {
    "xp": 0, "done": set(), "badges": set(), "view": "home",
    "story_p": 0, "fc_i": 0, "fc_flip": False, "fc_known": set(),
    "q_i": 0, "q_score": 0, "q_picked": None, "q_done": False,
}.items():
    S.setdefault(k, v)


def go(view):
    S.view = view


def award(key, xp, badge=None):
    """Give XP once per lesson for each achievement."""
    if key in S.done:
        return
    S.done.add(key)
    S.xp += xp
    if badge:
        S.badges.add(badge)
    icon, label = BADGES.get(badge, ("⭐", ""))
    st.toast(f"+{xp} XP" + (f" - new badge: {label}" if badge else ""), icon=icon)


def reset_progress_for_new_lesson():
    S.done = set()
    S.story_p = 0
    S.fc_i, S.fc_flip, S.fc_known = 0, False, set()
    S.q_i, S.q_score, S.q_picked, S.q_done = 0, 0, None, False


def load_lesson(lesson, material, lang):
    reset_progress_for_new_lesson()
    S.lesson, S.material, S.lesson_language = lesson, material, lang
    S.view = "home"
    award("start", 5, "first")


def load_sample(lang):
    load_lesson(lessons.sample_lesson(lang), SAMPLE_SOURCE, lang)


# ---------------------------------------------------------
# Settings (always visible at the top of the page)
# ---------------------------------------------------------

top_slot = st.container()  # brand bar is filled in later, once XP is known

with st.expander("👤 Learner & language settings", expanded=(S.view == "home")):
    c1, c2, c3 = st.columns(3)
    name = c1.text_input("Your name", value="Learner")
    language = c2.selectbox("Learn in", list(audio_utils.LANGUAGES), index=0)
    level = c3.selectbox(
        "Reading level",
        ["Simple (school)", "Medium (first-year college)", "Advanced"],
    )
    d1, d2, d3 = st.columns(3)
    has_key = llm.has_key()
    demo_mode = d1.toggle(
        "Demo mode (no AI key needed)",
        value=not has_key,
        help="Uses ready-made sample lessons that work offline.",
    )
    font_px = d2.slider("Text size", 15, 24, 17)
    contrast = d3.toggle("High contrast", value=False)
    if not has_key and not demo_mode:
        st.error("Google Gemini API key not found. Please check your .env file.")

# ---------------------------------------------------------
# Look and feel
# ---------------------------------------------------------

CSS = """
<style>
html, body, [class*="css"], .stMarkdown, p, li { font-size:__FONT__px !important; }
.stApp { background:#f3f1ea; }
.block-container { padding-top: 4rem; max-width: 1180px; }
#MainMenu, footer, .stAppDeployButton { visibility: hidden; }

.topbar { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom:4px; }
.brand { font-weight:800; font-size:1.3rem !important; color:#3a2f8f; }
.chips2 span { display:inline-block; background:#fff; border-radius:999px; padding:5px 14px; margin-left:8px;
  font-weight:600; font-size:.88rem !important; box-shadow:0 1px 3px rgba(0,0,0,.06); }
.greet { font-size:2rem !important; font-weight:800; margin:6px 0 0; color:__INK__; }
.subtle { color:#6b7280; margin:0 0 14px; }

/* ---------- bento tiles ---------- */
[class*="st-key-tile_"] { border-radius:26px; padding:20px 22px 16px; margin-bottom:14px; background:#fff;
  box-shadow:0 2px 0 rgba(0,0,0,.05); transition:transform .2s, box-shadow .2s; min-height:200px; border:__BORDER__; }
[class*="st-key-tile_"]:hover { transform:translateY(-4px); box-shadow:0 16px 28px rgba(58,47,143,.14); }
[class*="st-key-tile_"] * { color:var(--tc,#1f2328); }
[class*="st-key-tile_"] button { border-radius:999px !important; font-weight:700 !important; border:0 !important;
  background:rgba(255,255,255,.78) !important; box-shadow:0 2px 0 rgba(0,0,0,.08); }
[class*="st-key-tile_"] button:hover { filter:brightness(.96); }
[class*="st-key-tile_"] button:disabled { opacity:.45; }
.ttitle { font-weight:800; font-size:1.15rem !important; display:flex; justify-content:space-between; align-items:center; }
.tdesc { opacity:.8; font-size:.95rem !important; margin:2px 0 8px; }
.tdone { background:#1a7f4b; color:#fff !important; border-radius:50%; width:24px; height:24px; display:inline-flex; align-items:center; justify-content:center; font-size:.8rem !important; flex-shrink:0; }
.ttitle span:first-child { white-space:nowrap; }
.tprev { min-height:64px; display:flex; align-items:center; gap:6px; flex-wrap:wrap; margin-bottom:10px; overflow:hidden; max-height:64px; }

.st-key-tile_hero { --tc:#fff; background:linear-gradient(140deg,#5b4bc4,#3a2f8f 75%); min-height:270px; }
.st-key-tile_hero button { background:#fff !important; }
.st-key-tile_hero button * { color:#3a2f8f !important; }
.st-key-tile_hero [data-testid="stProgress"] * { color:#fff !important; }
.herok { opacity:.8; font-size:.85rem !important; letter-spacing:.06em; font-weight:700; }
.heroh { font-size:2.2rem !important; font-weight:800; line-height:1.15; margin:4px 0 6px; }
.st-key-tile_xp, .st-key-tile_badges { --tc:#3a2f8f; text-align:center; }
.st-key-tile_xp { min-height:270px; }
.st-key-tile_badges { min-height:270px; }
.st-key-tile_understand { --tc:#2c3489; background:#e5e8fb; }
.st-key-tile_story { --tc:#633806; background:#fdeed4; }
.st-key-tile_song { --tc:#085041; background:#d8f3e8; }
.st-key-tile_dance { --tc:#712B13; background:#fbe3da; }
.st-key-tile_cards { --tc:#2c3489; background:#e5e8fb; }
.st-key-tile_quiz { --tc:#72243E; background:#fbe1ea; }
.st-key-tile_teach { --tc:#4b2a7a; background:#efe3fb; }
.st-key-tile_room { --tc:#1f2328; background:#fff; }

.ring { width:110px; height:110px; border-radius:50%; margin:6px auto 8px; display:flex; align-items:center; justify-content:center; }
.ring b { background:#fff; width:80px; height:80px; border-radius:50%; display:flex; align-items:center; justify-content:center;
  font-size:1.6rem !important; color:#3a2f8f !important; }
.bgrow { display:flex; gap:6px; flex-wrap:wrap; justify-content:center; margin:8px 0; }
.bgrow span { font-size:1.55rem !important; }
.bars { display:flex; align-items:flex-end; gap:5px; height:50px; }
.bars i { width:12px; border-radius:5px; background:#1d9e75; animation:bars 1s ease-in-out infinite; transform-origin:bottom; }
.bars i:nth-child(2){animation-delay:.15s}.bars i:nth-child(3){animation-delay:.3s}.bars i:nth-child(4){animation-delay:.45s}
.bars i:nth-child(5){animation-delay:.6s}.bars i:nth-child(6){animation-delay:.75s}
@keyframes bars { 0%,100%{height:12px} 50%{height:48px} }
.sway { font-size:2.6rem !important; display:inline-block; animation:sway 1.4s ease-in-out infinite; }
@keyframes sway { 0%,100%{transform:rotate(-10deg)} 50%{transform:rotate(10deg)} }
.bigemo { font-size:2.6rem !important; }
.mini { background:#fff; border-radius:12px; padding:5px 12px; font-weight:700; font-size:.9rem !important; box-shadow:0 2px 6px rgba(0,0,0,.08); }

/* ---------- inside an activity ---------- */
.card { background:#fff; border:1px solid __CARDB__; border-radius:18px; padding:18px 22px; margin:8px 0 14px; }
.book { background:linear-gradient(160deg,#fffdf8,#f4f1ff); border:1px solid #e1dcf7; border-radius:22px;
  padding:28px 32px; min-height:180px; font-size:1.25em; line-height:1.75; text-align:center; }
.book .em { font-size:2.6rem !important; display:block; margin-bottom:6px; }
.fcard { border-radius:22px; padding:36px 24px; text-align:center; min-height:160px; display:flex; flex-direction:column;
  justify-content:center; border:2px solid #5b4bc4; }
.fcard.front { background:#f4f1ff; color:#3a2f8f; font-size:2rem !important; font-weight:800; }
.fcard.back { background:#fff7ec; border-color:#ff8a4c; font-size:1.35rem !important; }
.opt { border-radius:14px; padding:12px 16px; margin:6px 0; border:1.5px solid #cfccc2; background:#fff; }
.opt.good { background:#e8f6ee; border-color:#1a7f4b; font-weight:700; }
.opt.bad { background:#fdecea; border-color:#b42318; }
.opt.dim { opacity:.55; }
.xpcard { background:linear-gradient(120deg,#5b4bc4,#ff8a4c); color:#fff; border-radius:14px; padding:10px 14px;
  display:flex; justify-content:space-between; font-weight:700; margin-bottom:6px; }
.badge { display:inline-block; background:#efeafd; color:#3a2f8f; border-radius:999px; padding:3px 10px; margin:3px 4px 0 0;
  font-size:.85rem !important; font-weight:600; }
.journey { display:flex; flex-wrap:wrap; gap:8px; margin:6px 0 10px; }
.jstep { padding:6px 14px; border-radius:999px; border:1.5px solid #cfccc2; background:#fff; font-size:.9rem !important; }
.jstep.on { background:#5b4bc4; border-color:#5b4bc4; color:#fff; font-weight:700; }
.term { display:inline-block; background:#fff7ec; border:1px solid #ffd2b3; border-radius:12px; padding:6px 12px; margin:4px 6px 4px 0; }
.term b { color:#3a2f8f; }
.medal { font-size:1.4rem !important; }
div.stButton > button { border-radius:12px; font-weight:600; }
</style>
"""
st.markdown(
    CSS.replace("__FONT__", str(font_px))
    .replace("__INK__", "#000" if contrast else "#1f2328")
    .replace("__CARDB__", "#000" if contrast else "#e3e1da")
    .replace("__BORDER__", "2px solid #000" if contrast else "0"),
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# Helpers
# ---------------------------------------------------------


@st.cache_data(show_spinner=False)
def speak(text: str, lang: str) -> bytes:
    return audio_utils.text_to_speech(text, lang)


def listen(label: str, text: str, key: str):
    """A button that reads text aloud."""
    if st.button(f"🔊 {label}", key=key):
        try:
            with st.spinner("Preparing audio..."):
                st.audio(speak(text, S.get("lesson_language", language)), format="audio/mp3", autoplay=True)
        except Exception as e:
            st.warning(f"Could not make audio (internet needed). Details: {e}")


def read_material(uploaded) -> str:
    if uploaded is None:
        return ""
    if uploaded.name.lower().endswith(".pdf"):
        from pypdf import PdfReader

        return "\n".join((p.extract_text() or "") for p in PdfReader(uploaded).pages)
    return uploaded.read().decode("utf-8", errors="ignore")


def widget(html_code: str, height: int, scrolling=False):
    components.html(html_code, height=height, scrolling=scrolling)


# ---------------------------------------------------------
# Lesson sections (the content of each activity)
# ---------------------------------------------------------


def journey_bar():
    parts = []
    for key, _view, label in JOURNEY:
        on = " on" if key in S.done else ""
        mark = "✓ " if key in S.done else ""
        parts.append(f'<span class="jstep{on}">{mark}{label}</span>')
    pct = len([k for k, _v, _l in JOURNEY if k in S.done]) / len(JOURNEY)
    st.markdown(f'<div class="journey">{"".join(parts)}</div>', unsafe_allow_html=True)
    st.progress(pct, text=f"Lesson journey: {int(pct * 100)}% complete")


def section_understand(L):
    st.markdown(f'<div class="card">{H.escape(L["explanation"])}</div>', unsafe_allow_html=True)
    listen("Listen to explanation", L["explanation"], "l_exp")
    if L["key_terms"]:
        st.markdown("**Key terms**")
        st.markdown(
            "".join(
                f'<span class="term"><b>{H.escape(t["term"])}</b> · {H.escape(t["meaning"])}</span>'
                for t in L["key_terms"]
            ),
            unsafe_allow_html=True,
        )
    if st.button("✓ I understood this (+10 XP)", key="d_read"):
        award("read", 10)
        st.rerun()
    with st.expander("🔍 Check against the source text"):
        st.write(S.get("material", ""))
        st.caption("Stories and songs are memory aids. Always trust the source definition.")


def section_story(L):
    sents = lessons.split_sentences(L["story"]) or [L["story"]]
    pages = [" ".join(sents[i:i + 2]) for i in range(0, len(sents), 2)]
    S.story_p = min(S.story_p, len(pages) - 1)
    emojis = ["🌄", "🏞️", "🪨", "💧", "⚡", "🌟", "🎉", "🌈"]
    st.progress((S.story_p + 1) / len(pages), text=f"Page {S.story_p + 1} of {len(pages)}")
    st.markdown(
        f'<div class="book"><span class="em">{emojis[S.story_p % len(emojis)]}</span>{H.escape(pages[S.story_p])}</div>',
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns([1, 1, 2])
    if c1.button("⬅ Back", disabled=S.story_p == 0, key="st_b", use_container_width=True):
        S.story_p -= 1
        st.rerun()
    if S.story_p < len(pages) - 1:
        if c2.button("Next ➡", key="st_n", use_container_width=True):
            S.story_p += 1
            st.rerun()
    else:
        if c2.button("🏁 Finish (+10 XP)", key="st_f", use_container_width=True):
            award("story", 10, "story")
            st.rerun()
    with c3:
        listen("Read this page", pages[S.story_p], f"l_story_{S.story_p}")


def section_song(L):
    tune = audio_utils.clean_tune(L.get("hum"))
    lines = L["song"]["lines"] or ["La la la"]
    widget(widgets.song_player_html(L["song"]["title"], lines, tune), 480)
    c1, c2 = st.columns([1, 2])
    with c1:
        listen("Hear the lyrics", " ".join(lines), "l_song")
    with c2:
        if st.button("✓ I sang along (+10 XP)", key="d_song"):
            award("song", 10, "song")
            st.rerun()
    st.caption("Beat pattern (for deaf and hard-of-hearing learners):")
    st.markdown("`" + "  ".join("█" * max(1, round(b * 2)) for _, b in tune) + "`")


def section_dance(L):
    steps = L["dance_steps"]
    if not steps:
        st.info("This lesson has no dance moves.")
        return
    st.caption("Press **Start dancing** and follow the moves. Each move lasts a few seconds.")
    widget(dance_art.dance_player_html(steps), 560)
    with st.expander("See all moves at once"):
        widget(dance_art.dance_cards_html(steps), dance_art.cards_height(len(steps)), scrolling=True)
    c1, c2 = st.columns([1, 2])
    with c1:
        listen("Hear the moves", ". ".join(dance_art.step_text(x) for x in steps), "l_dance")
    with c2:
        if st.button("✓ I danced it (+10 XP)", key="d_dance"):
            award("dance", 10, "dance")
            st.rerun()


def section_cards(L):
    terms = L["key_terms"]
    if not terms:
        st.info("No key terms in this lesson.")
        return
    n = len(terms)
    known = S.fc_known
    st.progress(len(known) / n, text=f"{len(known)} of {n} cards learned")
    if len(known) >= n:
        award("cards", 15, "cards")
        st.success("🎉 You learned every card! Try the quiz next.")
        if st.button("↻ Study again", key="fc_again"):
            S.fc_known, S.fc_i, S.fc_flip = set(), 0, False
            st.rerun()
        return
    pending = [i for i in range(n) if i not in known]
    if S.fc_i not in pending:
        S.fc_i = pending[0]
    t = terms[S.fc_i]
    if S.fc_flip:
        st.markdown(f'<div class="fcard back">{H.escape(t["meaning"] or "(no meaning)")}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="fcard front">{H.escape(t["term"])}</div>', unsafe_allow_html=True)
        st.caption("Think of the meaning, then flip the card.")
    c1, c2, c3 = st.columns(3)
    if c1.button("🔄 Flip card", key="fc_flip_b", use_container_width=True):
        S.fc_flip = not S.fc_flip
        st.rerun()
    if c2.button("✅ I knew it", key="fc_know", use_container_width=True, disabled=not S.fc_flip):
        S.fc_known.add(S.fc_i)
        S.fc_flip = False
        st.rerun()
    if c3.button("🔁 Show me again", key="fc_again_b", use_container_width=True, disabled=not S.fc_flip):
        rest = [i for i in pending if i != S.fc_i]
        S.fc_i = rest[0] if rest else S.fc_i
        S.fc_flip = False
        st.rerun()


def section_quiz(L):
    qs = L["quiz"]
    if not qs:
        st.info("This lesson has no quiz.")
        return
    if S.q_done:
        total = len(qs)
        st.markdown(f"### 🎯 You scored {S.q_score} / {total}")
        st.progress(S.q_score / total)
        perfect = S.q_score == total
        award("quiz", S.q_score * 10, "quiz" if perfect else None)
        if perfect:
            st.success("Perfect score! 🏆 You are a Quiz Champion.")
            if "balloons" not in S.done:
                S.done.add("balloons")
                st.balloons()
        elif S.q_score >= total / 2:
            st.info("Good work! Revisit the story or song for the questions you missed, then try again.")
        else:
            st.warning("Keep going! Try the story, song and flashcards again, then retake the quiz.")
        code = S.get("room")
        if code and "room_saved" not in S.done:
            rooms.add_score(code, name, L.get("title", "Lesson"), S.q_score, total)
            S.done.add("room_saved")
            st.info(f"Score saved to room {code}.")
        if st.button("↻ Try the quiz again", key="q_retry"):
            S.q_i, S.q_score, S.q_picked, S.q_done = 0, 0, None, False
            S.done.discard("balloons")
            S.done.discard("room_saved")
            st.rerun()
        return

    i = min(S.q_i, len(qs) - 1)
    q = qs[i]
    st.progress(i / len(qs), text=f"Question {i + 1} of {len(qs)}")
    st.markdown(f"#### {q['q']}")
    if S.q_picked is None:
        for k, opt in enumerate(q["options"]):
            if st.button(opt, key=f"qo_{i}_{k}", use_container_width=True):
                S.q_picked = k
                if k == q["answer_index"]:
                    S.q_score += 1
                st.rerun()
    else:
        for k, opt in enumerate(q["options"]):
            if k == q["answer_index"]:
                cls, mark = "good", "✅ "
            elif k == S.q_picked:
                cls, mark = "bad", "❌ "
            else:
                cls, mark = "dim", ""
            st.markdown(f'<div class="opt {cls}">{mark}{H.escape(opt)}</div>', unsafe_allow_html=True)
        if S.q_picked == q["answer_index"]:
            st.success(f"Correct! {q['why']}")
        else:
            st.error(f"Not quite. {q['why']}")
        last = i == len(qs) - 1
        if st.button("See my score ➡" if last else "Next question ➡", key=f"q_next_{i}"):
            if last:
                S.q_done = True
            else:
                S.q_i += 1
            S.q_picked = None
            st.rerun()


# ---------------------------------------------------------
# Other views: teach back, study room, about, create
# ---------------------------------------------------------


def view_teach(L):
    st.markdown("### 🎤 Now you be the teacher")
    st.markdown(f"**{L['teach_back_prompt']}**")
    listen("Read the question aloud", L["teach_back_prompt"], "l_prompt")
    recording = st.audio_input("🎤 Record your explanation")
    typed = st.text_area("Or type your explanation")
    if st.button("Get feedback", type="primary"):
        answer = typed
        if recording is not None:
            try:
                with st.spinner("Listening..."):
                    answer = audio_utils.speech_to_text(recording.getvalue(), S.get("lesson_language", language))
                st.write(f"**You said:** {answer}")
            except Exception as e:
                st.warning(f"I couldn't understand the recording ({e}). You can type instead.")
        if not answer.strip():
            st.warning("Please record or type something first.")
            return
        terms = [t["term"] for t in L["key_terms"]]
        low = answer.lower()
        hit = [t for t in terms if t.lower().split("(")[0].strip() in low]
        if terms:
            st.markdown("**Key ideas you covered**")
            st.markdown(
                "".join(
                    f'<span class="term" style="{"background:#e8f6ee;border-color:#1a7f4b" if t in hit else ""}">'
                    f'{"✅" if t in hit else "⬜"} {H.escape(t)}</span>'
                    for t in terms
                ),
                unsafe_allow_html=True,
            )
        fb = None
        if demo_mode:
            fb = lessons.offline_feedback(L, answer)
            st.success(fb)
            st.caption("Demo feedback checks key ideas only. With a Gemini key, the tutor replies in full sentences.")
        else:
            try:
                with st.spinner("Thinking..."):
                    fb = lessons.give_feedback(S.get("material", ""), answer, S.get("lesson_language", language))
                st.success(fb)
                listen("Read the feedback aloud", fb, "l_fb")
            except Exception as e:
                st.error(f"Feedback error: {e}")
        if fb:
            award("teach", 20, "teach")


def view_room():
    code = S.get("room")
    if not code:
        st.markdown("### 👥 Learn together")
        st.caption("Create a room, share the 4-digit code, and compare quiz scores with classmates.")
        c1, c2 = st.columns(2)
        with c1:
            if st.button("➕ Create a room", use_container_width=True):
                S.room = rooms.create_room()
                st.rerun()
        with c2:
            join_code = st.text_input("Have a code? Enter it", max_chars=4)
            if st.button("Join", use_container_width=True) and join_code:
                if rooms.room_exists(join_code):
                    S.room = join_code
                    st.rerun()
                else:
                    st.error("No room with that code.")
        return

    st.success(f"You are in room **{code}**. Share this code with classmates.")

    @st.fragment(run_every=5)
    def room_view():
        left, right = st.columns([3, 2])
        with left:
            st.markdown("#### 💬 Room board")
            posts = rooms.get_posts(code)
            if not posts:
                st.caption("Nothing here yet. Say hello!")
            for p in posts:
                icon = {"story": "🌾", "song": "🎶"}.get(p["kind"], "💬")
                st.markdown(f"{icon} **{H.escape(p['name'])}**: {H.escape(p['text'])}")
            with st.form("post_form", clear_on_submit=True):
                msg = st.text_input("Write a question or note (in any language)")
                if st.form_submit_button("Post") and msg.strip():
                    rooms.add_post(code, name, "chat", msg.strip())
                    st.rerun(scope="fragment")
            lesson = S.get("lesson")
            if lesson:
                s1, s2 = st.columns(2)
                if s1.button("Share my story"):
                    rooms.add_post(code, name, "story", lesson["story"])
                    st.rerun(scope="fragment")
                if s2.button("Share my song"):
                    rooms.add_post(code, name, "song", " / ".join(lesson["song"]["lines"]))
                    st.rerun(scope="fragment")
        with right:
            st.markdown("#### 🏆 Scoreboard")
            board = rooms.leaderboard(code)
            if board:
                medals = ["🥇", "🥈", "🥉"]
                for n, r in enumerate(board):
                    m = medals[n] if n < 3 else f"{n + 1}."
                    st.markdown(
                        f'<div class="card" style="padding:8px 14px;margin:4px 0"><span class="medal">{m}</span> '
                        f'<b>{H.escape(r["name"])}</b> · {H.escape(r["topic"])} · {r["score"]}/{r["total"]}</div>',
                        unsafe_allow_html=True,
                    )
            else:
                st.caption("Take a quiz to appear here.")

    room_view()
    if st.button("Leave room"):
        del S["room"]
        st.rerun()


def view_about():
    a1, a2 = st.columns(2)
    with a1:
        st.markdown(
            """
### The problem
Many first-generation learners study in a language that is not their own, from textbooks that were
not written for them. Reading alone does not stick, and learners with hearing or reading difficulties
are often left out.

### Our idea
**Paattum Kathayum** (*songs and stories*) turns any lesson into a **story, a song, dance moves and a quiz**
in the learner's own language, reads it aloud, listens to spoken answers, and lets classmates learn together.

### Why it is inclusive
- 🗣️ Six Indian languages for reading and speaking
- 👂 Sound: read-aloud and a hummed tune
- 👀 Sight: animated moves, beat bars, large text, high contrast
- ✋ Touch: vibration pattern for the beat (Android phones)
"""
        )
    with a2:
        st.markdown(
            """
### Learning science inside
- **Multiple senses**: story, song and movement give several routes to remember one idea
- **Retrieval practice**: flashcards and a quiz with instant feedback
- **Teach-back**: explaining in your own words, checked against the source text
- **Motivation**: XP, levels, badges and study-room scoreboards

### Responsible AI
- The tutor explains **only what is in the source text** and never adds facts
- Every lesson has a **"Check against the source"** panel
- A teacher or native speaker should review generated lessons before class use

### Built with
Python · Streamlit · Google Gemini · gTTS · SpeechRecognition · SQLite · NumPy

### Roadmap
Offline voices · more subjects and boards · teacher dashboard · shared rooms over the internet
"""
        )


def view_create():
    if demo_mode:
        st.info("Demo mode: pick a ready-made sample lesson. Switch it off in the settings at the top to use your own text.")
        d1, d2 = st.columns(2)
        d1.button("▶ Malayalam sample (Ohm's law)", use_container_width=True, on_click=load_sample, args=("Malayalam",))
        d2.button("▶ English sample (Ohm's law)", use_container_width=True, on_click=load_sample, args=("English",))
        return
    text = st.text_area("Paste your lesson text here", height=180)
    uploaded = st.file_uploader("...or upload a .txt or .pdf file", type=["txt", "pdf"])
    material = read_material(uploaded) or text
    if st.button("✨ Build my lesson", disabled=not material.strip(), type="primary"):
        try:
            with st.spinner("Your tutor is composing the story, song and moves..."):
                L = lessons.build_lesson(material, language, level)
            load_lesson(L, material, language)
            st.rerun()
        except Exception as e:
            st.error(f"Something went wrong: {e}")


# ---------------------------------------------------------
# Dashboard (home)
# ---------------------------------------------------------


def tile(key, icon, title, desc, preview="", done=False, disabled=False, label="Open"):
    with st.container(key=f"tile_{key}"):
        badge = '<span class="tdone" title="Done">✓</span>' if done else ""
        st.markdown(
            f'<div class="ttitle"><span>{icon} {title}</span>{badge}</div>'
            f'<div class="tdesc">{desc}</div><div class="tprev">{preview}</div>',
            unsafe_allow_html=True,
        )
        st.button(label, key=f"open_{key}", on_click=go, args=(key,), disabled=disabled, use_container_width=True)


def next_view():
    for key, view, _l in JOURNEY:
        if key not in S.done:
            return view
    return "quiz"


def view_home():
    L = S.get("lesson")
    has = L is not None
    pct = len([k for k, _v, _l in JOURNEY if k in S.done]) / len(JOURNEY)
    level_no = S.xp // 100 + 1

    c_hero, c_xp, c_badges = st.columns([2, 1, 1])

    with c_hero:
        with st.container(key="tile_hero"):
            if has:
                st.markdown(
                    f'<div class="herok">YOUR LESSON</div><div class="heroh">{H.escape(L["title"])}</div>',
                    unsafe_allow_html=True,
                )
                st.progress(pct, text=f"{len([k for k, _v, _l in JOURNEY if k in S.done])} of {len(JOURNEY)} steps complete")
                b1, b2 = st.columns([3, 2])
                b1.button("Continue ▶", key="hero_go", on_click=go, args=(next_view(),), use_container_width=True)
                b2.button("＋ New lesson", key="hero_new", on_click=go, args=("create",), use_container_width=True)
            else:
                st.markdown(
                    '<div class="herok">START HERE</div>'
                    '<div class="heroh">Turn any lesson into a story, song, dance and quiz</div>'
                    '<div class="tdesc">In your own language. Pick a sample or paste your own text.</div>',
                    unsafe_allow_html=True,
                )
                if demo_mode:
                    h1, h2 = st.columns(2)
                    h1.button("▶ Malayalam sample", key="hero_ml", on_click=load_sample, args=("Malayalam",), use_container_width=True)
                    h2.button("▶ English sample", key="hero_en", on_click=load_sample, args=("English",), use_container_width=True)
                else:
                    st.button("✨ Create a lesson", key="hero_create", on_click=go, args=("create",), use_container_width=True)

    with c_xp:
        with st.container(key="tile_xp"):
            deg = int((S.xp % 100) * 3.6)
            st.markdown(
                f'<div class="ttitle" style="justify-content:center">⭐ Level {level_no}</div>'
                f'<div class="ring" style="background:conic-gradient(#5b4bc4 {deg}deg,#ece9df 0)"><b>{S.xp}</b></div>'
                f'<div class="tdesc">{100 - S.xp % 100} XP to level {level_no + 1}</div>',
                unsafe_allow_html=True,
            )

    with c_badges:
        with st.container(key="tile_badges"):
            icons = "".join(
                f'<span title="{lbl}" style="{"" if b in S.badges else "opacity:.22;filter:grayscale(1)"}">{ico}</span>'
                for b, (ico, lbl) in BADGES.items()
            )
            st.markdown(
                f'<div class="ttitle" style="justify-content:center">🏅 Badges</div><div class="bgrow">{icons}</div>'
                f'<div class="tdesc">{len(S.badges)} of {len(BADGES)} earned</div>',
                unsafe_allow_html=True,
            )

    off = not has
    terms = (L or {}).get("key_terms", [])[:2]
    chips = f'<span class="mini">{len((L or {}).get("key_terms", []))} key terms</span>' if has else ""
    first_term = H.escape(terms[0]["term"]) if terms else "Voltage"
    qn = len((L or {}).get("quiz", []))
    best = f'<span class="bigemo">{S.q_score}/{qn}</span>' if S.q_done else f'<span class="bigemo">{qn or "?"}</span> questions'

    r1 = st.columns(4)
    with r1[0]:
        tile("understand", "📖", "Understand", "Read it simply, with key terms", chips, "read" in S.done, off)
    with r1[1]:
        tile("story", "🌾", "Story book", "A picture-story to remember it", '<span class="bigemo">🏞️</span>', "story" in S.done, off)
    with r1[2]:
        tile("song", "🎶", "Song", "Sing along as the notes light up",
             '<div class="bars"><i></i><i></i><i></i><i></i><i></i><i></i></div>', "song" in S.done, off)
    with r1[3]:
        tile("dance", "💃", "Dance", "Follow the moves, step by step", '<span class="sway">💃</span>', "dance" in S.done, off)

    r2 = st.columns(4)
    with r2[0]:
        tile("cards", "🃏", "Flashcards", "Flip to learn the key terms", f'<span class="mini">{first_term} ↻</span>', "cards" in S.done, off)
    with r2[1]:
        tile("quiz", "✅", "Quiz", "Instant feedback on every answer", best, "quiz" in S.done, off)
    with r2[2]:
        tile("teach", "🎤", "Teach it back", "Explain it in your own voice", '<span class="bigemo">🎤</span>', "teach" in S.done, off)
    with r2[3]:
        code = S.get("room")
        prev = f'<span class="mini">Room {code}</span>' if code else '<span class="bigemo">👥</span>'
        tile("room", "👥", "Study room", "Learn together, compare scores", prev, False, False, "Open room" if code else "Create or join")

    st.button("💡 About this project", key="about_link", on_click=go, args=("about",))


# ---------------------------------------------------------
# Router
# ---------------------------------------------------------

TITLES = {
    "understand": "📖 Understand", "story": "🌾 Story book", "song": "🎶 Song", "dance": "💃 Dance",
    "cards": "🃏 Flashcards", "quiz": "✅ Quiz", "teach": "🎤 Teach it back", "room": "👥 Study room",
    "about": "💡 About Paattum Kathayum", "create": "✨ Create a lesson",
}
SECTIONS = {
    "understand": section_understand, "story": section_story, "song": section_song,
    "dance": section_dance, "cards": section_cards, "quiz": section_quiz,
}
ORDER = [v for _k, v, _l in JOURNEY]

lvl = S.xp // 100 + 1
top_slot.markdown(
    f'<div class="topbar"><div class="brand">🎵 Paattum Kathayum</div>'
    f'<div class="chips2"><span>🗣️ {H.escape(language)}</span><span>⭐ {S.xp} XP · Level {lvl}</span></div></div>',
    unsafe_allow_html=True,
)

view = S.view
L = S.get("lesson")

if view == "home":
    st.markdown(f'<div class="greet">Hello, {H.escape(name)} 👋</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="subtle">Pick up where you left off, or start something new.</p>',
        unsafe_allow_html=True,
    )
    view_home()
else:
    st.button("← Back to dashboard", key="back", on_click=go, args=("home",))
    st.markdown(f"## {TITLES.get(view, '')}")
    if view in SECTIONS or view == "teach":
        if not L:
            st.info("Load a lesson first from the dashboard.")
        else:
            journey_bar()
            if view == "teach":
                view_teach(L)
            else:
                SECTIONS[view](L)
            if view in ORDER and ORDER.index(view) < len(ORDER) - 1:
                nxt = ORDER[ORDER.index(view) + 1]
                st.divider()
                st.button(f"Next: {TITLES[nxt]} ➡", key="next_act", on_click=go, args=(nxt,))
    elif view == "room":
        view_room()
    elif view == "about":
        view_about()
    elif view == "create":
        view_create()
