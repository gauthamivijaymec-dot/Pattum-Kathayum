"""Interactive browser widgets (no internet needed): the singing-bars song player."""
import html
import json

import audio_utils

_CSS = """
body{margin:0;font-family:"Segoe UI",system-ui,sans-serif;color:#1f2328;background:transparent}
.wrap{max-width:680px;margin:0 auto;text-align:center;padding:4px}
.title{font-weight:700;font-size:20px;color:#3a2f8f;margin-bottom:6px}
.bars{display:flex;align-items:flex-end;justify-content:center;gap:6px;height:130px;
  background:linear-gradient(160deg,#f4f1ff,#fff7ec);border:1px solid #e1dcf7;border-radius:16px;padding:14px 12px 10px}
.b{width:100%;max-width:46px;border-radius:10px 10px 4px 4px;background:#b9b1ee;transition:transform .12s,background .12s;transform-origin:bottom}
.b.on{background:linear-gradient(180deg,#ff8a4c,#5b4bc4);transform:scaleY(1.18) scaleX(1.08)}
.lyrics{margin:12px 6px 6px}
.ly{font-size:19px;line-height:1.5;padding:4px 10px;border-radius:10px;color:#6b7280;transition:all .2s}
.ly.on{color:#1f2328;background:#efeafd;font-weight:700;transform:scale(1.03)}
.ctl{display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin-top:8px}
.ctl button{font:inherit;font-size:15px;padding:8px 16px;border-radius:999px;border:1px solid #5b4bc4;background:#fff;color:#3a2f8f;cursor:pointer}
.ctl button.main{background:#5b4bc4;color:#fff}
.note{font-size:12.5px;color:#6b7280;margin-top:8px}
"""

_JS = """
const notes = __NOTES__, lines = __LINES__, beat = __BEAT__, vib = __VIB__;
let ctx = null, timers = [];
const bars = [...document.querySelectorAll('.b')], lys = [...document.querySelectorAll('.ly')];
function clearAll(){ timers.forEach(clearTimeout); timers = []; bars.forEach(b=>b.classList.remove('on')); lys.forEach(l=>l.classList.remove('on')); if (ctx){ctx.close(); ctx=null;} if(navigator.vibrate) navigator.vibrate(0); document.getElementById('play').textContent='▶ Play the song'; }
function play(){
  clearAll();
  ctx = new (window.AudioContext || window.webkitAudioContext)();
  document.getElementById('play').textContent = '■ Stop';
  let t = ctx.currentTime + 0.1, at = 0;
  notes.forEach((n, k) => {
    const dur = n.beats * beat;
    const o = ctx.createOscillator(), g = ctx.createGain();
    o.type = 'triangle'; o.frequency.value = n.freq;
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(0.3, t + 0.04);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur * 0.95);
    o.connect(g); g.connect(ctx.destination); o.start(t); o.stop(t + dur);
    const ln = Math.min(lines.length - 1, Math.floor(k * lines.length / notes.length));
    timers.push(setTimeout(() => {
      bars.forEach(b=>b.classList.remove('on')); bars[k].classList.add('on');
      lys.forEach((l,j)=>l.classList.toggle('on', j===ln));
    }, at * 1000));
    t += dur; at += dur;
  });
  timers.push(setTimeout(clearAll, at * 1000 + 300));
}
document.getElementById('play').onclick = () => { ctx ? clearAll() : play(); };
document.getElementById('vib').onclick = () => { if (navigator.vibrate) navigator.vibrate(vib); else alert('Vibration works on Android phones.'); };
"""


def song_player_html(title, lines, tune, bpm=100):
    pairs = audio_utils.clean_tune(tune)
    notes = [{"freq": round(audio_utils._freq(n), 2), "beats": float(b)} for n, b in pairs]
    lo = min(n["freq"] for n in notes)
    hi = max(n["freq"] for n in notes)
    bars = "".join(
        '<div class="b" style="height:%dpx"></div>'
        % (40 + int(70 * (n["freq"] - lo) / (hi - lo if hi > lo else 1)))
        for n in notes
    )
    lyr = "".join(f'<div class="ly">{html.escape(l)}</div>' for l in lines)
    js = (_JS.replace("__NOTES__", json.dumps(notes))
          .replace("__LINES__", json.dumps(lines, ensure_ascii=False).replace("</", "<\\/"))
          .replace("__BEAT__", str(60 / bpm))
          .replace("__VIB__", json.dumps(audio_utils.vibration_pattern(tune, bpm))))
    return (
        f"<style>{_CSS}</style><div class=\"wrap\"><div class=\"title\">{html.escape(title)}</div>"
        f'<div class="bars">{bars}</div><div class="lyrics">{lyr}</div>'
        '<div class="ctl"><button id="play" class="main">▶ Play the song</button>'
        '<button id="vib">📳 Feel the beat</button></div>'
        '<div class="note">The bars show the tune. Each bar lights up as its note plays, '
        "and so does the matching line of the song. Deaf and hard-of-hearing learners can feel the rhythm with the vibration button on a phone.</div></div>"
        f"<script>{js}</script>"
    )
