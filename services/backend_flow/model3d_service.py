import base64
import json
import mimetypes
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[2]
ASSET_DIR = PROJECT_DIR / "models" / "backend_flow" / "3d"
SLUG_PER_HEWAN = {
    "Angsa": "angsa",
    "Ayam": "ayam",
    "Bebek": "bebek",
    "Iguana": "iguana",
    "Merak": "merak",
    "Merpati": "merpati",
    "Rusa": "rusa",
    "Rusa Tutul": "rusa tutul",
    "Kijang": "kijang",
}


def _di_dalam(folder, path):
    try:
        path.relative_to(folder)
    except ValueError:
        return False
    return True


def cari_model_hewan(nama):
    slug = SLUG_PER_HEWAN.get(nama)
    if slug is None:
        return None

    folder = ASSET_DIR.resolve()
    for ekstensi in (".glb", ".gltf"):
        kandidat = (folder / f"{slug}{ekstensi}").resolve()
        if _di_dalam(folder, kandidat) and kandidat.is_file():
            return kandidat
    return None


def lokasi_model_hewan(nama):
    path = cari_model_hewan(nama)
    if path is None:
        return None
    return path.relative_to(PROJECT_DIR.resolve()).as_posix()


def buat_html_model_3d(path):
    folder = ASSET_DIR.resolve()
    model_path = Path(path).resolve()
    if not _di_dalam(folder, model_path) or not model_path.is_file():
        raise ValueError("Aset 3D harus berupa file lokal di folder models/3d.")
    if model_path.suffix.lower() not in {".glb", ".gltf"}:
        raise ValueError("Format model 3D harus GLB atau GLTF.")

    aset = {}
    for file_path in model_path.parent.rglob("*"):
        if not file_path.is_file():
            continue
        relative = file_path.relative_to(model_path.parent).as_posix()
        mime_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
        encoded = base64.b64encode(file_path.read_bytes()).decode("ascii")
        aset[relative] = f"data:{mime_type};base64,{encoded}"

    payload = {
        "main": base64.b64encode(model_path.read_bytes()).decode("ascii"),
        "extension": model_path.suffix.lower(),
        "assets": aset,
    }
    payload_json = json.dumps(payload).replace("<", "\\u003c")

    return f"""<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    html, body, #viewer {{ width: 100%; height: 100%; margin: 0; overflow: hidden; }}
    #viewer {{ background: #f3f6f4; }}
    #status {{ position: absolute; inset: 12px auto auto 12px; font: 14px sans-serif; }}
  </style>
  <script type="importmap">
    {{"imports": {{
      "three": "https://cdn.jsdelivr.net/npm/three@0.169.0/build/three.module.js",
      "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.169.0/examples/jsm/"
    }}}}
  </script>
</head>
<body>
  <div id="viewer"></div>
  <div id="status">Memuat model 3D...</div>
  <script id="payload" type="application/json">{payload_json}</script>
  <script type="module">
    import * as THREE from "three";
    import {{ OrbitControls }} from "three/addons/controls/OrbitControls.js";
    import {{ GLTFLoader }} from "three/addons/loaders/GLTFLoader.js";

    const payload = JSON.parse(document.getElementById("payload").textContent);
    const status = document.getElementById("status");
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(45, 1, 0.01, 1000);
    const renderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true }});
    renderer.setPixelRatio(window.devicePixelRatio);
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    document.getElementById("viewer").appendChild(renderer.domElement);
    scene.add(new THREE.HemisphereLight(0xffffff, 0x667766, 2));
    const light = new THREE.DirectionalLight(0xffffff, 2);
    light.position.set(3, 5, 4);
    scene.add(light);
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;

    function resize() {{
      const container = document.getElementById("viewer");
      const width = container.clientWidth;
      const height = container.clientHeight;
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
      renderer.setSize(width, height);
    }}
    new ResizeObserver(resize).observe(document.getElementById("viewer"));
    resize();

    const manager = new THREE.LoadingManager();
    manager.setURLModifier((url) => {{
      const key = decodeURIComponent(url).replace(/^\\.\\//, "");
      return payload.assets[key] || url;
    }});
    const loader = new GLTFLoader(manager);
    const raw = Uint8Array.from(atob(payload.main), (char) => char.charCodeAt(0));
    const source = payload.extension === ".glb"
      ? raw.buffer
      : new TextDecoder().decode(raw);
    loader.parse(source, "", (gltf) => {{
      scene.add(gltf.scene);
      const bounds = new THREE.Box3().setFromObject(gltf.scene);
      const center = bounds.getCenter(new THREE.Vector3());
      const size = bounds.getSize(new THREE.Vector3());
      gltf.scene.position.sub(center);
      camera.position.set(size.length() * 1.6, size.length() * 0.8, size.length() * 1.6);
      camera.lookAt(0, 0, 0);
      controls.target.set(0, 0, 0);
      controls.update();
      status.remove();
    }}, (error) => {{
      status.textContent = "Model 3D tidak dapat dimuat.";
      console.error(error);
    }});

    function animate() {{
      requestAnimationFrame(animate);
      controls.update();
      renderer.render(scene, camera);
    }}
    animate();
  </script>
</body>
</html>"""
