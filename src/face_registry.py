"""
src/face_registry.py
Face registration and recognition module using InsightFace (ArcFace model).
- Registers known faces (Akash, guests, etc.) with their embeddings
- On each frame, compares detected faces against known embeddings
- Known person  → label only, NO email alert
- Unknown person → trigger email alert
"""

import os
import json
import threading
import numpy as np

# InsightFace is used for face detection + ArcFace embedding
from insightface.app import FaceAnalysis  # type: ignore[import-untyped]

# ── Configuration ─────────────────────────────────────────────────────────────
REGISTRY_PATH  = "face_registry.json"   # persisted on disk
MATCH_THRESHOLD = 0.45                  # cosine similarity threshold (0=different, 1=same)
                                        # 0.45 is strict but accurate for ArcFace

# ── Internal State ─────────────────────────────────────────────────────────────
_registry_lock = threading.Lock()  # protects _known_faces reads/writes
_recog_lock    = threading.Lock()  # protects recognize_face (one inference at a time)
_known_faces   = {}    # {name: [embedding_array, ...]}  (one person can have multiple photos)
_face_app      = None  # InsightFace FaceAnalysis app
_initialized   = False


def _get_app() -> FaceAnalysis:
    """Lazily initialize InsightFace. Downloads models on first call (~100MB)."""
    global _face_app, _initialized
    if not _initialized:
        print("[FaceRegistry] Loading InsightFace ArcFace model...")
        app = FaceAnalysis(
            name="buffalo_sc",           # lightweight model: detection + recognition
            providers=["CPUExecutionProvider"]  # MPS not yet supported by ONNX Runtime for InsightFace
        )
        app.prepare(ctx_id=0, det_size=(640, 640))
        _face_app = app
        _initialized = True
        print("[FaceRegistry] ✅ InsightFace ready.")
    return _face_app


def _load_registry():
    """Load saved face embeddings from disk."""
    global _known_faces
    if os.path.exists(REGISTRY_PATH):
        with open(REGISTRY_PATH, "r") as f:
            data = json.load(f)
        _known_faces = {
            name: [np.array(e, dtype=np.float32) for e in embeddings]
            for name, embeddings in data.items()
        }
        print(f"[FaceRegistry] Loaded {len(_known_faces)} known person(s): {list(_known_faces.keys())}")
    else:
        _known_faces = {}
        print("[FaceRegistry] No registry file found. Starting fresh.")


def _save_registry():
    """Persist face embeddings to disk as JSON."""
    with open(REGISTRY_PATH, "w") as f:
        json.dump(
            {name: [e.tolist() for e in embs] for name, embs in _known_faces.items()},
            f
        )

def _cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Returns cosine similarity between two L2-normalized embedding vectors."""
    a = a / (np.linalg.norm(a) + 1e-10)
    b = b / (np.linalg.norm(b) + 1e-10)
    return float(np.dot(a, b))


# ── Public API ─────────────────────────────────────────────────────────────────

def initialize():
    """Must be called once at startup before any other function."""
    _load_registry()
    _get_app()   # warm up the model


def register_face_from_image(name: str, bgr_image: np.ndarray) -> dict:
    """
    Register a person by extracting their face embedding from a BGR image.
    """
    app = _get_app()
    faces = app.get(bgr_image)

    if not faces:
        return {"status": "error", "message": "No face detected in the image. Please try again with better lighting."}

    face = max(faces, key=lambda f: f.det_score)
    embedding = face.embedding

    with _registry_lock:
        if name not in _known_faces:
            _known_faces[name] = []
        _known_faces[name].append(embedding)
        count = len(_known_faces[name])
        _save_registry()

    print(f"[FaceRegistry] ✅ Registered '{name}' (photo #{count}, score={face.det_score:.2f})")
    return {
        "status": "ok",
        "name": name,
        "total_photos": count,
        "message": f"Face registered for '{name}'. Photo #{count} saved."
    }


def recognize_face(bgr_image: np.ndarray) -> list[dict]:
    """
    Detect and recognize all faces in a BGR frame.
    Uses a separate recognition lock so API calls are never blocked.
    Returns immediately with empty list if another recognition is in progress.
    """
    # Non-blocking: skip if another frame is already being processed
    if not _recog_lock.acquire(blocking=False):
        return []
    try:
        app = _get_app()
        faces = app.get(bgr_image)
        results = []

        # Snapshot of known faces (no lock needed — read-only copy)
        known_snapshot = {n: list(embs) for n, embs in _known_faces.items()}

        for face in faces:
            bbox = [int(x) for x in face.bbox]
            query_emb = face.embedding

            best_name  = "unknown"
            best_score = 0.0

            for name, embeddings in known_snapshot.items():
                for stored_emb in embeddings:
                    score = _cosine_similarity(query_emb, stored_emb)
                    if score > best_score:
                        best_score = score
                        best_name  = name

            is_known = best_score >= MATCH_THRESHOLD

            results.append({
                "bbox":       bbox,
                "name":       best_name if is_known else "unknown",
                "similarity": round(best_score, 3),
                "is_known":   is_known
            })

        return results
    finally:
        _recog_lock.release()


def get_known_names() -> list[str]:
    """Return list of all registered person names."""
    return list(_known_faces.keys())


def get_registry_info() -> list[dict]:
    """Return registry summary for the dashboard. No lock needed — fast read."""
    return [
        {"name": name, "photos": len(embs)}
        for name, embs in _known_faces.items()
    ]


def delete_person(name: str) -> bool:
    """Remove a person from the registry."""
    with _registry_lock:
        if name in _known_faces:
            del _known_faces[name]
            _save_registry()
            print(f"[FaceRegistry] Deleted '{name}' from registry.")
            return True
        return False
