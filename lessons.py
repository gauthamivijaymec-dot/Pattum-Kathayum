"""The 'teacher brain': prompts that turn study material into a personal lesson,
plus a cleaner that makes any AI answer safe for the app to show."""
import json
import re
from pathlib import Path

import dance_art
import llm

POSES = "clap, raise, wave, stomp, jump, turn, sway, point"

LESSON_SYSTEM = """You are a warm, patient teacher from a family of teachers.
You explain ONLY what is in the source text. Never add facts that are not in it.
Write for a first-generation learner studying in {language}.
Keep technical terms in English, followed by a short {language} meaning in brackets.
Reading level: {level}. Use short sentences and everyday examples."""

LESSON_PROMPT = """Source text:
\"\"\"{material}\"\"\"

Build a lesson in {language}. Return JSON with exactly these keys:
- "title": short title
- "explanation": 5-8 simple sentences
- "key_terms": list of 3-6 objects {{"term": English term, "meaning": short meaning in {language}}}
- "story": a short everyday story (6-8 short sentences) that makes the main idea easy to picture
- "song": {{"title": str, "lines": 4 short rhyming lines in {language} that carry the key facts}}
- "hum": list of 8-12 pairs [note, beats], notes like "C4","D4","E4","G4" (C major only), beats 0.5, 1 or 2
- "dance_steps": list of 3-4 objects {{"concept": the concept it teaches, "move": one simple body gesture described in {language}, "pose": the stick-figure animation that best matches the move, EXACTLY one of: {poses}}}. The pose MUST match what the move says (clapping -> "clap", arms up -> "raise", spinning -> "turn", and so on)
- "quiz": list of 4 objects {{"q": str, "options": [4 strings], "answer_index": 0-3, "why": short reason}}
- "teach_back_prompt": one friendly question asking the learner to explain the idea in her own words"""

FEEDBACK_SYSTEM = """You are a kind tutor. A learner explained an idea in her own words.
Use ONLY the source text to judge her. Reply in {language}, in 3-4 short sentences:
1) say what she got right, 2) gently name one missing or wrong point, 3) end with one 'But why?' style question.
Never be harsh. Keep technical terms in English."""


# ---------- safety net: make any AI answer fit what the app expects ----------
def _s(x) -> str:
    if x is None:
        return ""
    if isinstance(x, str):
        return x.strip()
    if isinstance(x, dict):
        return " - ".join(_s(v) for v in x.values() if _s(v))
    if isinstance(x, (list, tuple)):
        return " ".join(_s(v) for v in x if _s(v))
    return str(x)


def normalize_lesson(raw: dict) -> dict:
    raw = raw if isinstance(raw, dict) else {}

    terms = []
    for t in raw.get("key_terms") or []:
        if isinstance(t, dict):
            term = _s(t.get("term") or t.get("word") or next(iter(t.values()), ""))
            meaning = _s(t.get("meaning") or t.get("definition") or "")
        else:
            term, meaning = _s(t), ""
        if term:
            terms.append({"term": term, "meaning": meaning})

    song = raw.get("song")
    if isinstance(song, dict):
        lines = [_s(l) for l in (song.get("lines") or []) if _s(l)]
        stitle = _s(song.get("title")) or "Song"
    else:
        lines = [l.strip() for l in _s(song).split("\n") if l.strip()]
        stitle = "Song"

    steps = []
    for i, s in enumerate(raw.get("dance_steps") or []):
        concept, move, pose = dance_art.normalize(s, i)
        steps.append({"concept": concept, "move": move, "pose": pose})

    quiz = []
    for q in raw.get("quiz") or []:
        if not isinstance(q, dict):
            continue
        opts = [_s(o) for o in (q.get("options") or []) if _s(o)]
        if len(opts) < 2 or not _s(q.get("q")):
            continue
        try:
            ai = int(q.get("answer_index", 0))
        except (TypeError, ValueError):
            ai = 0
        quiz.append({"q": _s(q.get("q")), "options": opts,
                     "answer_index": min(max(ai, 0), len(opts) - 1),
                     "why": _s(q.get("why"))})

    return {
        "title": _s(raw.get("title")) or "Your lesson",
        "explanation": _s(raw.get("explanation")),
        "key_terms": terms,
        "story": _s(raw.get("story")),
        "song": {"title": stitle, "lines": lines},
        "hum": raw.get("hum"),
        "dance_steps": steps,
        "quiz": quiz,
        "teach_back_prompt": _s(raw.get("teach_back_prompt")) or "Explain the idea in your own words.",
    }


def build_lesson(material: str, language: str, level: str) -> dict:
    system = LESSON_SYSTEM.format(language=language, level=level)
    prompt = LESSON_PROMPT.format(material=material[:6000], language=language, poses=POSES)
    return normalize_lesson(llm.ask_json(system, prompt))


def give_feedback(material: str, learner_answer: str, language: str) -> str:
    system = FEEDBACK_SYSTEM.format(language=language)
    prompt = f'Source text:\n"""{material[:4000]}"""\n\nLearner said:\n"""{learner_answer}"""'
    return llm.ask(system, prompt, max_tokens=700)


def offline_feedback(lesson: dict, learner_answer: str) -> str:
    """Demo-mode tutor: no AI, just checks which key terms the learner mentioned."""
    ans = learner_answer.lower()
    terms = [t["term"] for t in lesson.get("key_terms", [])]
    hit = [t for t in terms if t.lower().split("(")[0].strip() in ans]
    miss = [t for t in terms if t not in hit]
    if not terms:
        return "Thank you for explaining! Compare your answer with the source text below."
    msg = f"You mentioned {len(hit)} of {len(terms)} key ideas"
    msg += f" ({', '.join(hit)})." if hit else "."
    if miss:
        msg += f" Try adding: {miss[0]}. But why does {miss[0]} matter in this lesson?"
    else:
        msg += " Excellent, you covered every key idea! Can you give a real-life example?"
    return msg


def sample_lesson(language: str = "Malayalam") -> dict:
    name = "sample_lesson_en.json" if language == "English" else "sample_lesson.json"
    data = json.loads(Path(__file__).with_name(name).read_text(encoding="utf-8"))
    return normalize_lesson(data)


def split_sentences(text: str) -> list:
    parts = re.split(r"(?<=[.!?।])\s+", (text or "").strip())
    return [p.strip() for p in parts if p.strip()]
