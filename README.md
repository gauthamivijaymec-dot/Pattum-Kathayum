# Paattum Kathayum v3 (Songs and Stories)

Turns any lesson into a story book, a song with a sing-along player, follow-along dance moves,
flashcards and a quiz, in the learner's own language. Earn XP and badges, teach it back by voice,
and compare scores in study rooms.

## Run it
Double-click `run.bat` (first run installs everything), or:

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    streamlit run app.py

Put your key in a `.env` file: `GEMINI_API_KEY=your_key`
(optional: `GEMINI_MODEL=gemini-3.5-flash-lite`, `GEMINI_FALLBACK_MODEL=gemini-3.5-flash`).
No key? Leave **Demo mode** on to use the offline Malayalam and English sample lessons.

## What is new in v3
- Bento dashboard home: a hero card with Continue, XP ring, badges, and a colored tile for every activity
- Each activity opens on its own page with a back button and a Next button
- Settings (name, language, text size, contrast, demo mode) live in the collapsible sidebar

## Also in v2
- Redesigned interface: hero banner, lesson journey bar, XP, levels and badges
- Story book with pages, flashcards with flip, one-question-at-a-time quiz with instant feedback
- Song player: notes light up in time with the lyrics (works offline)
- Follow-along dance player with a timer and animated stick figures
- Accessibility: text size, high contrast, beat pattern, vibration
- Demo-proof AI layer: automatic retries on "busy" errors and a fallback model
- Offline demo mode with ready-made lessons and basic feedback
- About tab for judges: problem, idea, learning science, responsible AI, roadmap
