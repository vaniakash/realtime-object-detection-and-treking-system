from fastapi import FastAPI
from fastapi.responses import StreamingResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from src.streamer import VideoStreamingEngine
import src.database as db
import src.face_registry as face_registry
import uvicorn
import asyncio
import os
import cv2
import numpy as np
import base64

app = FastAPI(title="YOLOv8 Real-Time Dashboard")

# Serve static files for the frontend, but make sure directory exists
if not os.path.exists("static"):
    os.makedirs("static")

app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize global tracking engine
# source "0" for webcam, will error gracefully in logs if no webcam
streamer = VideoStreamingEngine(source="0")

class SettingsRequest(BaseModel):
    confidence: float = None
    skip_frames: int = None
    imgsz: int = None
    source: str = None
    target_classes: list[str] = None

@app.get("/", response_class=HTMLResponse)
async def index():
    with open("static/index.html", "r") as f:
        return f.read()

async def generate_frames():
    """Generator for MJPEG stream. Automatically caps at ~30 stream FPS."""
    while True:
        frame = streamer.get_frame()
        if frame is not None:
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
        # Wait slightly to prevent streaming to the browser faster than needed
        await asyncio.sleep(0.033) 

@app.get("/video_feed")
def video_feed():
    return StreamingResponse(
        generate_frames(), 
        media_type="multipart/x-mixed-replace; boundary=frame"
    )

@app.get("/api/stats")
def get_stats():
    return JSONResponse(content=streamer.get_stats())

@app.post("/api/settings")
def update_settings(settings: SettingsRequest):
    streamer.update_settings(
        confidence=settings.confidence,
        skip_frames=settings.skip_frames,
        imgsz=settings.imgsz,
        source=settings.source,
        target_classes=settings.target_classes
    )
    return {"status": "success", "new_settings": streamer.get_stats()}

@app.get("/api/history")
def get_history(minutes: int = 60):
    return JSONResponse(content=db.get_recent_history(minutes))


class NamePersonRequest(BaseModel):
    track_id: int
    name: str


@app.post("/api/name_person")
def name_person(req: NamePersonRequest):
    """Assign a human name to a track ID and store in persons registry."""
    result = db.assign_name(req.track_id, req.name.strip())
    return JSONResponse(content={"status": "ok", **result})


@app.get("/api/persons")
def get_persons():
    """Return all named persons sorted by visit count."""
    return JSONResponse(content=db.get_all_persons())


# ── Face Registry Endpoints ──────────────────────────────────────────────────

@app.get("/api/snapshot")
def get_snapshot():
    """
    Returns the current live frame as a JPEG image.
    Used by the face registration UI to avoid canvas-taint MJPEG restrictions.
    """
    frame_bytes = streamer.get_frame()
    if frame_bytes is None:
        return JSONResponse(status_code=503, content={"error": "No frame available yet"})
    from fastapi.responses import Response
    return Response(content=frame_bytes, media_type="image/jpeg")


class RegisterFaceRequest(BaseModel):
    name: str
    image_b64: str   # base64-encoded JPEG from the browser webcam snapshot


@app.post("/api/register_face")
def register_face(req: RegisterFaceRequest):
    """Register a face from a base64-encoded image (taken from live feed snapshot)."""
    try:
        img_bytes = base64.b64decode(req.image_b64)
        img_array = np.frombuffer(img_bytes, dtype=np.uint8)
        bgr_image = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        if bgr_image is None:
            return JSONResponse(status_code=400, content={"error": "Could not decode image"})
        result = face_registry.register_face_from_image(req.name.strip(), bgr_image)
        return JSONResponse(content=result)
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})


@app.get("/api/face_registry")
def get_face_registry():
    """Return all registered persons in the face registry."""
    return JSONResponse(content=face_registry.get_registry_info())


class DeleteFaceRequest(BaseModel):
    name: str


@app.post("/api/delete_face")
def delete_face(req: DeleteFaceRequest):
    ok = face_registry.delete_person(req.name)
    return JSONResponse(content={"status": "ok" if ok else "not_found"})

if __name__ == "__main__":
    print("[Server] Starting FastAPI dashboard at http://localhost:8000")
    uvicorn.run("app:app", host="0.0.0.0", port=8000)
