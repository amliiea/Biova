"""BIOVA 3D Model Mapping Service
Maps identified flora and fauna classes to corresponding 3D .glb assets with existence validation.
"""
import streamlit as st
from pathlib import Path
from typing import Dict, Any

from services.config import THREED_DIR
from services.edukasi_service import get_education_info

@st.cache_data(show_spinner=False)
def get_model3d_info(category: str, class_name: str) -> Dict[str, Any]:
    """Retrieves 3D model path and animation metadata for an identified object.
    Never pretends an asset exists if it is not physically on disk.
    """
    category = category.lower()
    subfolder = "hewan" if category == "hewan" else "tumbuhan"
    project_dir = Path(__file__).resolve().parent.parent
    folder_candidates = [
        THREED_DIR / subfolder,
        THREED_DIR,
        project_dir / "models" / "backend_flow" / "3d",
        project_dir / "models" / "3d" / subfolder,
        project_dir / "models" / "3d",
    ]

    edu = get_education_info(category, class_name)

    raw_class = str(class_name or "").strip()
    normalized_class = raw_class.lower().replace(" ", "_")
    filename_candidates = []
    if edu:
        edu_filename = str(edu.get("model_3d_file") or "").strip()
        if edu_filename:
            filename_candidates.append(edu_filename)
        edu_id = str(edu.get("id") or "").strip()
        if edu_id:
            filename_candidates.append(f"{edu_id}.glb")
            filename_candidates.append(f"{edu_id}.gltf")
    if normalized_class:
        filename_candidates.append(f"{normalized_class}.glb")
        filename_candidates.append(f"{normalized_class}.gltf")

    resolved_path = None
    resolved_filename = None
    for folder_path in folder_candidates:
        for candidate in filename_candidates:
            name = candidate
            if name and not Path(name).suffix:
                name = f"{name}.glb"
            path = folder_path / name
            if path.exists():
                resolved_path = path
                resolved_filename = name
                break
        if resolved_path is not None:
            break

    exists = resolved_path is not None
    model_filename = resolved_filename or (filename_candidates[0] if filename_candidates else f"{normalized_class}.glb")

    # Animation configuration map
    animation_map = {
        "bird.glb": "Fly",
        "cat.glb": "Idle",
        "frog.glb": "Jump",
        "butterfly.glb": "Flap",
    }

    anim_name = animation_map.get(model_filename) if exists else None

    return {
        "model_path": resolved_path if exists else None,
        "exists": exists,
        "has_animation": bool(anim_name),
        "animation_name": anim_name,
        "filename": model_filename,
    }
