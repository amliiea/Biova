"""Tiny in-browser sound effects (no external audio files).

Uses Web Audio API so we don't need to ship/host copyrighted iOS sounds.
"""

import streamlit.components.v1 as components


def play_sfx(kind: str = "success") -> None:
    """Play a short UI sound effect.

    `kind` supported: success, correct, wrong.
    """

    kind = (kind or "success").lower()

    # Height 0 so it doesn't affect layout.
    components.html(
        f"""
        <script>
        (function() {{
          try {{
            const AudioCtx = window.AudioContext || window.webkitAudioContext;
            if (!AudioCtx) return;

            const ctx = new AudioCtx();
            if (ctx.state === 'suspended') {{
              // Some browsers (especially mobile) require a user gesture.
              // We still try; if blocked, it will just no-op.
              ctx.resume().catch(() => {{}});
            }}
            const now = ctx.currentTime;

            function beep(freq, start, duration, type='sine', gain=0.12) {{
              const osc = ctx.createOscillator();
              const g = ctx.createGain();
              osc.type = type;
              osc.frequency.setValueAtTime(freq, start);
              g.gain.setValueAtTime(0.0001, start);
              g.gain.exponentialRampToValueAtTime(gain, start + 0.005);
              g.gain.exponentialRampToValueAtTime(0.0001, start + duration);
              osc.connect(g);
              g.connect(ctx.destination);
              osc.start(start);
              osc.stop(start + duration);
            }}

            const kind = {kind!r};
            if (kind === 'wrong') {{
              beep(180, now + 0.00, 0.11, 'sawtooth', 0.10);
              beep(140, now + 0.06, 0.14, 'sawtooth', 0.10);
            }} else if (kind === 'correct') {{
              beep(740, now + 0.00, 0.07, 'sine', 0.10);
              beep(980, now + 0.07, 0.09, 'sine', 0.10);
            }} else {{
              // success / default: small "pop" + short sparkle
              beep(520, now + 0.00, 0.05, 'triangle', 0.10);
              beep(900, now + 0.06, 0.07, 'sine', 0.08);
            }}

            // Close context after sound ends.
            setTimeout(() => {{ try {{ ctx.close(); }} catch (e) {{}} }}, 450);
          }} catch (e) {{
            // Ignore autoplay restrictions or unsupported browsers.
          }}
        }})();
        </script>
        """,
        height=0,
        width=0,
    )

