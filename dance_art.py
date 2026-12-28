"""
Animated stick-figure cards for dance steps.
No images, API keys or internet needed: each figure is a small SVG
animated with CSS, chosen by keywords in the step text.
"""

import html
import re

# (animation name, keywords in English and a few in Malayalam)
_POSES = [
    ("clap",  ["clap", "കൈയടി", "കൈ കൊട്ട"]),
    ("wave",  ["wave", "കൈ വീശ"]),
    ("stomp", ["stomp", "foot", "kick", "step", "കാൽ", "ചവിട്ട"]),
    ("jump",  ["jump", "hop", "leap", "ചാട"]),
    ("turn",  ["turn", "spin", "circle", "twirl", "round", "തിരി", "കറങ്"]),
    ("sway",  ["sway", "rock", "side to side", "left and right", "ആട"]),
    ("point", ["point", "forward", "ചൂണ്ട"]),
    ("raise", ["raise", "lift", "up", "high", "sky", "reach", "stretch", "spread",
               "wide", "touch", "head", "toes", "ഉയർ"]),
]

_ORDER = ["raise", "clap", "stomp", "turn", "wave", "jump", "sway", "point"]

_CSS = """
body{margin:0;font-family:"Segoe UI",system-ui,sans-serif;color:#1f2328;background:transparent}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:12px}
.card{border:1px solid #d9d6cc;border-radius:12px;padding:10px 10px 12px;background:#fffdf8;text-align:center}
.card svg{width:120px;height:150px}
.num{display:inline-block;background:#5b4bc4;color:#fff;border-radius:50%;width:24px;height:24px;
     line-height:24px;font-size:13px;margin-bottom:4px}
.txt{font-size:14px;line-height:1.35}
.con{font-weight:600;font-size:14px;color:#3a2f8f;margin-bottom:2px}
.tag{font-size:12px;color:#6b7280;margin-top:3px}
svg *{stroke:#3a2f8f;stroke-width:5;stroke-linecap:round;fill:none}
svg .head{fill:#fff;stroke-width:5}
svg .ground{stroke:#d9d6cc;stroke-width:3}
.arm,.leg,.fig,.body{animation-duration:1.2s;animation-iteration-count:infinite;animation-timing-function:ease-in-out}
.armL{transform-origin:50px 44px}.armR{transform-origin:50px 44px}
.legL,.legR{transform-origin:50px 82px}

/* raise: both arms go up and come down */
.raise .armL{animation-name:raiseL}.raise .armR{animation-name:raiseR}
@keyframes raiseL{0%,100%{transform:rotate(10deg)}50%{transform:rotate(165deg)}}
@keyframes raiseR{0%,100%{transform:rotate(-10deg)}50%{transform:rotate(-165deg)}}

/* clap: hands meet above the head */
.clap .armL{animation-name:clapL}.clap .armR{animation-name:clapR}
@keyframes clapL{0%,100%{transform:rotate(120deg)}50%{transform:rotate(172deg)}}
@keyframes clapR{0%,100%{transform:rotate(-120deg)}50%{transform:rotate(-172deg)}}

/* wave: arms sweep from side to up */
.wave .armL{animation-name:waveL}.wave .armR{animation-name:waveR}
@keyframes waveL{0%,100%{transform:rotate(95deg)}50%{transform:rotate(145deg)}}
@keyframes waveR{0%,100%{transform:rotate(-145deg)}50%{transform:rotate(-95deg)}}

/* stomp: right leg lifts and drops */
.stomp .armL{transform:rotate(25deg)}.stomp .armR{transform:rotate(-25deg)}
.stomp .legR{animation-name:stomp}
@keyframes stomp{0%,100%{transform:rotate(0)}50%{transform:rotate(-38deg)}}

/* jump: whole body hops */
.jump .armL{transform:rotate(150deg)}.jump .armR{transform:rotate(-150deg)}
.jump .fig{animation-name:jump}
@keyframes jump{0%,100%{transform:translateY(0)}50%{transform:translateY(-16px)}}

/* turn: figure flips around like it is spinning */
.turn .armL{transform:rotate(70deg)}.turn .armR{transform:rotate(-70deg)}
.turn .fig{animation-name:turn;animation-duration:2.4s;transform-origin:50px 80px}
@keyframes turn{0%,100%{transform:scaleX(1)}25%{transform:scaleX(.35)}50%{transform:scaleX(-1)}75%{transform:scaleX(-.35)}}

/* sway: leans left and right */
.sway .armL{transform:rotate(40deg)}.sway .armR{transform:rotate(-40deg)}
.sway .fig{animation-name:sway;transform-origin:50px 112px}
@keyframes sway{0%,100%{transform:rotate(-9deg)}50%{transform:rotate(9deg)}}

/* point: one arm out, then to the sky */
.point .armL{transform:rotate(15deg)}
.point .armR{animation-name:point}
@keyframes point{0%,100%{transform:rotate(-95deg)}50%{transform:rotate(-165deg)}}
"""

_FIGURE = """
<svg viewBox="0 0 100 130" aria-hidden="true">
  <line class="ground" x1="15" y1="116" x2="85" y2="116"/>
  <g class="fig">
    <g class="leg legL"><line x1="50" y1="82" x2="40" y2="114"/></g>
    <g class="leg legR"><line x1="50" y1="82" x2="60" y2="114"/></g>
    <line class="body" x1="50" y1="34" x2="50" y2="82"/>
    <g class="arm armL"><line x1="50" y1="44" x2="50" y2="72"/></g>
    <g class="arm armR"><line x1="50" y1="44" x2="50" y2="72"/></g>
    <circle class="head" cx="50" cy="22" r="11"/>
  </g>
</svg>
"""


VALID = set(_ORDER)


def _has(low, word):
    if word.isascii():
        return re.search(r"\b" + re.escape(word), low) is not None
    return word in low


def _pose_for(text, index):
    low = text.lower()
    for name, words in _POSES:
        if any(_has(low, w) for w in words):
            return name
    # No keyword found (for example another language): cycle so the
    # figures still move differently from step to step.
    return _ORDER[index % len(_ORDER)]


def normalize(step, index=0):
    """Return (concept, move_text, pose) for a step given as text or a dict."""
    if isinstance(step, dict):
        pose = str(step.get("pose", "")).strip().lower()
        concept = str(step.get("concept", "") or step.get("term", "")).strip()
        move = str(step.get("move") or step.get("gesture") or step.get("step")
                   or step.get("description") or "").strip()
        if not move:
            move = " - ".join(str(v) for k, v in step.items()
                              if k not in ("pose", "concept"))
        if pose not in VALID:
            pose = _pose_for(move + " " + concept, index)
        return concept, move, pose
    text = str(step)
    return "", text, _pose_for(text, index)


def step_text(step):
    """Plain text of a step, used for the read-aloud button."""
    concept, move, _ = normalize(step)
    return (concept + ": " if concept else "") + move


def dance_cards_html(steps):
    """Return one self-contained HTML page with an animated card per step."""
    cards = []
    for i, step in enumerate(steps):
        concept, move, pose = normalize(step, i)
        head = f'<div class="con">{html.escape(concept)}</div>' if concept else ""
        cards.append(
            f'<div class="card {pose}">{_FIGURE}'
            f'<div><span class="num">{i + 1}</span></div>{head}'
            f'<div class="txt">{html.escape(move)}</div>'
            f'<div class="tag">{pose}</div></div>'
        )
    return f"<style>{_CSS}</style><div class=\"grid\">{''.join(cards)}</div>"


def cards_height(count):
    """Rough iframe height for the grid (about 3 cards per row)."""
    rows = max(1, -(-count // 3))
    return rows * 290 + 20


# ---------------------------------------------------------------
# Follow-along player: one big figure, auto-advancing with a timer
# ---------------------------------------------------------------
_PLAYER_CSS = """
.player{max-width:640px;margin:0 auto;text-align:center;padding:6px 4px 10px}
.stage{background:linear-gradient(160deg,#f4f1ff,#fff7ec);border:1px solid #e1dcf7;border-radius:18px;padding:14px 10px 6px}
.stage svg{width:210px;height:260px}
.pcon{font-weight:700;color:#3a2f8f;font-size:20px;margin-top:6px;min-height:26px}
.pmove{font-size:18px;line-height:1.4;margin:2px 14px 8px;min-height:50px}
.dots{display:flex;justify-content:center;gap:8px;margin:6px 0 8px}
.dot{width:12px;height:12px;border-radius:50%;background:#d9d6cc;transition:all .25s}
.dot.on{background:#5b4bc4;transform:scale(1.35)}.dot.done{background:#8f84e0}
.bar{height:8px;background:#ece9df;border-radius:6px;overflow:hidden;margin:0 14px 12px}
.bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,#5b4bc4,#ff8a4c);border-radius:6px}
.ctl{display:flex;gap:8px;justify-content:center;flex-wrap:wrap;align-items:center}
.ctl button,.ctl select{font:inherit;font-size:15px;padding:8px 16px;border-radius:999px;border:1px solid #5b4bc4;
  background:#fff;color:#3a2f8f;cursor:pointer}
.ctl button.main{background:#5b4bc4;color:#fff}
.ctl button:hover{filter:brightness(.95)}
.fin{color:#1a7f4b;font-weight:700;font-size:18px;min-height:24px;margin-top:8px}
"""

_PLAYER_JS = """
const steps = __STEPS__;
let i = 0, playing = false, t = 0, speed = 1, timer = null, finished = false;
const STEP_S = 6;
const stage = document.getElementById('stage'), bar = document.getElementById('barfill');
function draw(){
  stage.className = 'stage ' + steps[i].pose;
  document.getElementById('pcon').textContent = steps[i].concept || ('Move ' + (i+1));
  document.getElementById('pmove').textContent = steps[i].move;
  document.querySelectorAll('.dot').forEach((d,k)=>{ d.className='dot'+(k===i?' on':(k<i?' done':'')); });
  document.getElementById('fin').textContent = finished ? '🎉 Great dancing! You finished all moves.' : '';
  document.getElementById('play').textContent = playing ? '⏸ Pause' : (finished ? '↻ Dance again' : '▶ Start dancing');
}
function go(n){ i = (n + steps.length) % steps.length; t = 0; finished = false; bar.style.width='0'; draw(); }
function tick(){
  t += 0.1 * speed; bar.style.width = Math.min(100, t / STEP_S * 100) + '%';
  if (t >= STEP_S){
    if (i === steps.length - 1){ playing = false; finished = true; clearInterval(timer); bar.style.width='100%'; draw(); return; }
    go(i + 1);
  }
}
function toggle(){
  if (finished){ go(0); }
  playing = !playing; clearInterval(timer);
  if (playing) timer = setInterval(tick, 100);
  draw();
}
document.getElementById('play').onclick = toggle;
document.getElementById('prev').onclick = () => go(i - 1);
document.getElementById('next').onclick = () => go(i + 1);
document.getElementById('speed').onchange = (e) => { speed = parseFloat(e.target.value); };
const dots = document.getElementById('dots');
steps.forEach((_, k) => { const d = document.createElement('span'); d.className = 'dot'; d.onclick = () => go(k); dots.appendChild(d); });
draw();
"""


def dance_player_html(steps):
    """A follow-along dance player (self-contained, works offline)."""
    import json
    items = []
    for i, s in enumerate(steps):
        concept, move, pose = normalize(s, i)
        items.append({"concept": concept, "move": move, "pose": pose})
    data = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")
    js = _PLAYER_JS.replace("__STEPS__", data)
    return (
        f"<style>{_CSS}{_PLAYER_CSS}</style>"
        f'<div class="player"><div class="stage" id="stage">{_FIGURE}</div>'
        '<div class="pcon" id="pcon"></div><div class="pmove" id="pmove"></div>'
        '<div class="dots" id="dots"></div>'
        '<div class="bar"><i id="barfill"></i></div>'
        '<div class="ctl"><button id="prev">⏮ Back</button>'
        '<button id="play" class="main">▶ Start dancing</button>'
        '<button id="next">Next ⏭</button>'
        '<select id="speed" aria-label="Speed"><option value="0.7">Slow</option>'
        '<option value="1" selected>Normal</option><option value="1.6">Fast</option></select></div>'
        '<div class="fin" id="fin"></div></div>'
        f"<script>{js}</script>"
    )
