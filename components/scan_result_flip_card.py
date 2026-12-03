"""Self-contained flip card for the image classification result page."""

import base64
from html import escape
from io import BytesIO

from components.icons import get_icon_base64


def _card_photo_base64(image, max_px: int = 1000) -> str:
    """Display-size JPEG of the user's photo.

    The card shows the photo at most ~450px wide, so sending the full-resolution
    PNG (often 15-30 MB as base64 for a phone photo) only made the page slow.
    """
    from PIL import Image

    display = image.copy()
    display.thumbnail((max_px, max_px), Image.LANCZOS)
    if display.mode != "RGB":
        background = Image.new("RGB", display.size, (249, 247, 235))
        rgba = display.convert("RGBA")
        background.paste(rgba, mask=rgba.split()[-1])
        display = background
    buffer = BytesIO()
    display.save(buffer, format="JPEG", quality=88, optimize=True)
    return base64.b64encode(buffer.getvalue()).decode("ascii")


def build_scan_result_flip_card_html(
    *,
    image,
    title: str,
    species: str,
    class_label: str,
    description: str,
    confidence: float,
    model_bytes: bytes | None = None,
    additional_info: dict | None = None,
) -> str:
    """Build the responsive front/back result card as an isolated HTML document."""
    image_data = _card_photo_base64(image)
    mascot_data = get_icon_base64("smile.png") or ""
    model_data = (
        base64.b64encode(model_bytes).decode("ascii")
        if model_bytes
        else ""
    )

    safe = lambda value: escape(str(value or "-"), quote=True)
    safe_title = safe(title)
    safe_species = safe(species or title)
    safe_class = safe(class_label)
    safe_description = safe(description)
    confidence_text = f"{max(0.0, min(1.0, float(confidence))) * 100:.1f}%"
    model_script = (
        '<script type="module" src="https://ajax.googleapis.com/ajax/libs/model-viewer/3.4.0/model-viewer.min.js"></script>'
        if model_data
        else ""
    )
    model_face = (
        f'<model-viewer class="model-viewer" data-model="data:model/gltf-binary;base64,{model_data}" '
        f'alt="Model 3D {safe_species}" camera-controls auto-rotate shadow-intensity="1" exposure="1.0"></model-viewer>'
        if model_data else ""
    )
    additional_info = additional_info or {}
    info_parts = ['<section class="additional-info"><h3>Informasi Lainnya</h3>']
    if additional_info.get("ringkas"):
        info_parts.append(f'<p>{safe(additional_info["ringkas"])}</p>')
    characteristics = additional_info.get("ciri") or []
    if characteristics:
        info_parts.append('<h4>Ciri-ciri</h4><ul>')
        info_parts.extend(f'<li>{safe(item)}</li>' for item in characteristics)
        info_parts.append('</ul>')
    for label, key in (("Makanan", "makanan"), ("Habitat", "habitat")):
        if additional_info.get(key):
            info_parts.append(
                f'<p><strong>{label}:</strong> {safe(additional_info[key])}</p>'
            )
    facts = additional_info.get("fakta") or []
    if facts:
        info_parts.append('<h4>Fakta menarik</h4><ul>')
        info_parts.extend(f'<li>{safe(item)}</li>' for item in facts)
        info_parts.append('</ul>')
    info_parts.append('</section>')
    additional_info_html = "".join(info_parts) if len(info_parts) > 1 else ""
    back_content = (
        f'<h2 class="back-title">Model 3D</h2>'
        f'{model_face}'
        '<p class="model-instructions">Geser untuk memutar • Cubit untuk zoom</p>'
        f'<p class="model-confidence">Tingkat keyakinan: {confidence_text}</p>'
        f'{additional_info_html}'
        '<span class="flip-hint flip-hint-back">Sentuh kartu untuk kembali ↻</span>'
        if model_data
        else (
            '<div class="model-unavailable"><strong>Model 3D belum tersedia</strong></div>'
            '<span class="flip-hint flip-hint-back">Sentuh kartu untuk kembali ↻</span>'
        )
    )
    object_heading = (
        '<div class="object-heading">'
        '<p class="object-label">Objek Terdeteksi:</p>'
        f'<p class="object-name">{safe_title}</p>'
        '</div>'
        if model_data
        else ''
    )

    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{model_script}
<style>
* {{ box-sizing:border-box; }}
html, body {{ width:100%; height:auto; min-height:0; margin:0; overflow:hidden; background:transparent; }}
body {{ font-family:'Nunito Sans','Segoe UI',sans-serif; color:#263B28; }}
.stage {{ width:100%; height:auto; display:grid; place-items:center; perspective:1200px; }}
.flip-card {{
  position:relative; width:100%; height:auto; min-height:0;
  padding:0; border:0; border-radius:28px; background:transparent; color:inherit;
  cursor:pointer; text-align:center; transform-style:preserve-3d;
  transition:transform 680ms cubic-bezier(.22,1,.36,1); touch-action:manipulation;
  -webkit-tap-highlight-color:transparent;
}}
.flip-card.is-flipped {{ transform:rotateY(180deg); }}
.flip-card:focus-visible {{ outline:3px solid #4A6648; outline-offset:4px; }}
.face {{
  position:absolute; inset:0; display:flex; flex-direction:column; align-items:center;
  gap:14px; overflow:hidden; padding:30px clamp(20px,5vw,42px) 24px;
  border:0; border-radius:0; background:transparent;
  backface-visibility:hidden; -webkit-backface-visibility:hidden;
  box-shadow:none;
}}
.front {{ color:#263B28; transform:translateY(-20px); }}
.mascot {{
  width:88px;
  height:88px;
  object-fit:contain; flex:none;
}}
.front > :not(.mascot):not(.flip-hint) {{ position:relative; top:-30px; }}
.success-title {{
  margin:0; color:#4A6648; font-size:clamp(18px,4.5vw,26px); font-weight:800;
  line-height:1.2; transform:translateY(-10px);
}}
.object-heading {{ transform:translateY(-8px); }}
.object-label {{ margin:8px 0 0; color:#4A6648; font-size:16px; line-height:1.3; }}
.object-name {{ margin:0; color:#263B28; font-size:clamp(20px,5.5vw,32px); font-weight:900; line-height:1.15; overflow-wrap:anywhere; }}
.photo {{
  display:block; flex:0 0 auto; min-height:0; width:90%;
  height:clamp(340px,56svh,584px);
  object-fit:cover;
  border-radius:18px;
}}
.badge {{
  flex:none; max-width:100%; margin-top:0; padding:6px 16px; border:1px solid #4A6648;
  border-radius:999px; color:#4A6648; background:transparent; font-size:14px; line-height:1.25;
  overflow-wrap:anywhere;
}}
.description {{ width:calc(100% + 24px); margin:14px 0 0 -12px; text-align:left; }}
.description strong {{ display:block; margin-bottom:4px; color:#263B28; font-size:18px; }}
.description p {{
  margin:0; color:#4A6648; font-size:14px; line-height:1.45; overflow-wrap:anywhere;
  text-align:justify; text-justify:inter-word; text-align-last:left;
}}
.flip-hint {{
  flex:none; margin-top:auto; color:#4A6648; font-size:13px; font-weight:700;
  line-height:1.3;
}}
.front .flip-hint {{ transform:translateY(-35px); }}
.back {{
  transform:rotateY(180deg);
  align-items:stretch;
  text-align:center;
  padding:4px clamp(20px,5vw,42px) 24px;
  overflow:auto;
  -webkit-overflow-scrolling:touch;
}}
.back > :not(.flip-hint-back) {{ position:relative; top:0; }}
.back-title {{ margin:0 0 4px; color:#4A6648; font-size:22px; font-weight:800; text-align:center; }}
.back-subtitle {{ margin:0 0 2px; color:#263B28; font-size:18px; font-weight:400; text-align:center; overflow-wrap:anywhere; }}
.model-viewer {{ width:100%; height:220px; flex:0 0 220px; min-height:220px; border:0; border-radius:20px; background:transparent; --poster-color:transparent; }}
.back > .model-viewer {{ position:relative; top:-20px; margin-bottom:-20px; }}
.model-missing {{ width:100%; flex:1 1 auto; min-height:320px; display:grid; place-content:center; padding:24px; border:1px solid rgba(74,102,72,.25); border-radius:20px; background:rgba(249,247,235,.55); color:#4A6648; font-size:16px; line-height:1.5; }}
.model-unavailable {{ display:flex; flex:1 1 auto; flex-direction:column; align-items:center; justify-content:center; gap:10px; min-height:180px; padding:20px; color:#4A6648; font-size:15px; line-height:1.45; text-align:center; }}
.model-unavailable strong {{ color:#263B28; font-size:18px; }}
.model-unavailable .flip-hint-back {{ margin-top:14px; }}
.additional-info {{ width:100%; flex:0 0 auto; margin-top:12px; padding:12px 14px; border:0; border-radius:16px; background:#F9F7EB; color:#4A6648; text-align:justify; text-justify:inter-word; text-align-last:left; font-size:14px; line-height:1.4; overflow-wrap:anywhere; }}
.additional-info h3 {{ margin:0 0 6px; color:#263B28; font-size:17px; text-align:left; }}
.additional-info h4 {{ margin:8px 0 3px; color:#263B28; font-size:14px; text-align:left; }}
.additional-info p {{ margin:3px 0; }}
.additional-info ul {{ margin:3px 0 6px; padding-left:18px; }}
.additional-info li {{ margin:2px 0; }}
.model-class-badge {{
  align-self:center; flex:none; max-width:100%; margin-top:-8px; padding:6px 18px;
  border:1px solid #4A6648; border-radius:999px; color:#4A6648;
  background:transparent; font-size:16px; font-weight:400; line-height:1.2;
  overflow-wrap:anywhere;
}}
.model-instructions {{
  margin:12px 0 0;
  width:100%;
  color:#4A6648;
  font-size:12px;
  line-height:1.4;
  text-align:left;
}}
.model-confidence {{
  margin:0;
  width:100%;
  color:#263B28;
  font-size:14px;
  font-weight:700;
  text-align:left;
}}
.flip-hint-back {{ align-self:center; margin-top:auto; transform:translateY(0); }}
@media (max-width:430px) {{
  .face {{ gap:6px; padding:6px 20px 8px; }}
  .back {{ padding:4px 20px 8px; }}
  .mascot {{
    width:88px;
    height:88px;
  }}
  .photo {{ width:100%; height:clamp(250px,44svh,320px); }}
  .description {{ margin-top:8px; }}
  .description {{ width:calc(100% + 16px); margin-left:-8px; }}
  .model-viewer {{ height:220px; flex-basis:220px; min-height:220px; }}
  .additional-info {{ font-size:14px; line-height:1.4; }}
}}
@media (prefers-reduced-motion:reduce) {{ .flip-card {{ transition-duration:1ms; }} }}
</style>
</head>
<body>
<div class="stage">
  <div class="flip-card" role="button" tabindex="0" aria-label="Balik kartu untuk melihat informasi objek" aria-pressed="false">
    <span class="face front" aria-hidden="false">
      <img class="mascot" src="data:image/png;base64,{mascot_data}" alt="Maskot BIOVA">
      <h1 class="success-title">Objek Berhasil Terdeteksi!</h1>
      {object_heading}
      <img class="photo" src="data:image/jpeg;base64,{image_data}" alt="Foto objek yang berhasil dikenali">
      <span class="badge">{safe_class}</span>
      <div class="description"><strong>Deskripsi Singkat:</strong><p>{safe_description}</p></div>
      <span class="flip-hint">Sentuh kartu untuk melihat informasi lainnya ↻</span>
    </span>
    <span class="face back" aria-hidden="true">
      {back_content}
    </span>
  </div>
</div>
<script>
const card = document.querySelector('.flip-card');
const front = card.querySelector('.front');
const back = card.querySelector('.back');
const modelViewer = card.querySelector('.model-viewer');

function playFlipClickSfx() {{
  try {{
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;
    const ctx = new AudioCtx();
    if (ctx.state === 'suspended') ctx.resume().catch(() => {{}});
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const g = ctx.createGain();
    osc.type = 'triangle';
    osc.frequency.setValueAtTime(620, now);
    g.gain.setValueAtTime(0.0001, now);
    g.gain.exponentialRampToValueAtTime(0.09, now + 0.004);
    g.gain.exponentialRampToValueAtTime(0.0001, now + 0.055);
    osc.connect(g);
    g.connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.06);
    setTimeout(() => {{ try {{ ctx.close(); }} catch (e) {{}} }}, 200);
  }} catch (e) {{
    // Ignore autoplay restrictions.
  }}
}}
function measureFace(face) {{
  const oldPosition = face.style.position;
  const oldInset = face.style.inset;
  const oldHeight = face.style.height;
  face.style.position = 'relative';
  face.style.inset = 'auto';
  face.style.height = 'auto';
  // Ukur tinggi visual konten (bukan tinggi layout sebelum elemen di-shift ke atas).
  const faceRect = face.getBoundingClientRect();
  const computed = window.getComputedStyle(face);
  const paddingBottom = parseFloat(computed.paddingBottom) || 0;
  let maxBottom = faceRect.top;
  Array.from(face.children).forEach((child) => {{
    const rect = child.getBoundingClientRect();
    if (rect.height > 0) maxBottom = Math.max(maxBottom, rect.bottom);
  }});
  const measured = Math.ceil(Math.max(0, (maxBottom - faceRect.top) + paddingBottom));
  face.style.position = oldPosition;
  face.style.inset = oldInset;
  face.style.height = oldHeight;
  return measured;
}}
function fitCardToContent() {{
  const activeFace = card.classList.contains('is-flipped') ? back : front;
  const height = measureFace(activeFace);
  card.style.height = `${{height}}px`;
}}
requestAnimationFrame(() => requestAnimationFrame(fitCardToContent));
window.addEventListener('load', fitCardToContent);
window.addEventListener('resize', fitCardToContent);
document.querySelectorAll('img').forEach((image) => image.addEventListener('load', fitCardToContent));
if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitCardToContent);
card.addEventListener('click', () => {{
  playFlipClickSfx();
  const flipped = card.classList.toggle('is-flipped');
  card.setAttribute('aria-pressed', String(flipped));
  card.setAttribute('aria-label', flipped ? 'Balik kartu untuk kembali ke hasil' : 'Balik kartu untuk melihat informasi objek');
  front.setAttribute('aria-hidden', String(flipped));
  back.setAttribute('aria-hidden', String(!flipped));
  if (flipped && modelViewer && !modelViewer.dataset.loaded) {{
    modelViewer.setAttribute('src', modelViewer.dataset.model);
    modelViewer.dataset.loaded = 'true';
  }}
  requestAnimationFrame(fitCardToContent);
}});
card.addEventListener('keydown', (event) => {{
  if (event.target.closest('.model-viewer')) return;
  if (event.key === 'Enter' || event.key === ' ') {{
    event.preventDefault();
    card.click();
  }}
}});
if (modelViewer) {{
  modelViewer.addEventListener('click', (event) => event.stopPropagation());
}}
</script>
</body>
</html>"""
