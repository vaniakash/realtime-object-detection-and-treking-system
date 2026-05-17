"""
src/detector.py
---------------
PURPOSE:
    This file is responsible for loading the YOLOv8 neural network model and
    running object detection on a single video frame.

    WHY SEPARATE? — Keeping detection logic in its own file (class) means
    the rest of the project (tracker, streamer) doesn't care HOW detection
    works internally. We can swap YOLOv8 for ONNX or another model later
    without rewriting any other file. This is called the "Single Responsibility Principle".
"""

# torch is PyTorch — the deep learning framework that powers YOLOv8 internally.
# We only use it here to check WHICH hardware device is available.
import torch

# YOLO comes from the 'ultralytics' library — the official YOLOv8 package.
# This one import gives us the entire detection model.
from ultralytics import YOLO


class ObjectDetector:
    """
    A class that wraps the YOLOv8 model and exposes two clean methods:
      - detect()  → find objects in one frame (no tracking IDs)
      - track()   → find + track objects using ByteTrack (gives stable IDs)
    """

    def __init__(self, model_path: str = "yolov8n.pt", confidence: float = 0.4):
        """
        Constructor — runs once when we create an ObjectDetector object.

        Args:
            model_path : Path to the YOLOv8 weights file (.pt).
                         'yolov8n.pt' = nano model (smallest, fastest).
                         'yolov8s.pt' = small model (more accurate, used in production).
                         If the file doesn't exist locally, ultralytics auto-downloads it.
            confidence : Minimum confidence threshold (0.0 to 1.0).
                         E.g. 0.4 means only keep detections where the model
                         is at least 40% sure. Lower = more detections but
                         more false positives.
        """

        # ── STEP 1: Choose the best available compute device ──────────────────
        # MPS = Metal Performance Shaders — Apple's GPU framework (macOS only).
        # If the Mac GPU is available, use it for faster inference.
        # Otherwise fall back to CPU (slower but always available).
        if torch.backends.mps.is_available():
            self.device = "mps"    # Apple Silicon GPU (M1/M2/M3)
        else:
            self.device = "cpu"    # Standard CPU fallback

        print(f"[Detector] Using device: {self.device.upper()}")

        # ── STEP 2: Load the YOLOv8 model weights ────────────────────────────
        # YOLO() reads the .pt file and builds the neural network in memory.
        # This is the "brain" of our detection system.
        self.model = YOLO(model_path)

        # Store the confidence threshold — we'll use it every time detect() runs.
        self.confidence = confidence

    def detect(self, frame):
        """
        Run YOLOv8 inference on a SINGLE video frame.
        This gives us bounding boxes and class labels but NO tracking IDs.

        Args:
            frame : A NumPy array of shape (Height x Width x 3) in BGR color
                    format — exactly what cv2.VideoCapture.read() returns.

        Returns:
            A Python list of dicts. Each dict represents one detected object:
            {
              'bbox':       [x1, y1, x2, y2]  — top-left + bottom-right corners (pixels)
              'confidence': 0.87               — how sure the model is (0.0 to 1.0)
              'class_id':   0                  — numeric index in COCO class list
              'class_name': 'person'           — human-readable label
            }
        """

        # Run inference on the frame.
        # 'verbose=False' stops ultralytics from printing per-frame logs to console.
        # 'conf=self.confidence' tells YOLO to filter low-confidence results internally.
        results = self.model(frame, device=self.device, conf=self.confidence, verbose=False)

        detections = []

        # results is always a list (one item per input image).
        # Since we pass one frame, results[0] is the only result.
        result = results[0]

        # Loop over every detected bounding box in this frame
        for box in result.boxes:
            # box.xyxy returns a tensor [[x1, y1, x2, y2]].
            # .tolist() converts it from a GPU tensor to a normal Python list.
            # x1,y1 = top-left corner;  x2,y2 = bottom-right corner (in pixels).
            x1, y1, x2, y2 = box.xyxy[0].tolist()

            # box.conf[0] is the confidence score (e.g. 0.87 = 87% sure).
            # .item() converts a 1-element tensor to a plain Python float.
            confidence = box.conf[0].item()

            # box.cls[0] is the class index (e.g. 0 = person in COCO).
            class_id = int(box.cls[0].item())

            # self.model.names is a dict like {0: 'person', 1: 'bicycle', ...}
            # mapping class index → human readable string.
            class_name = self.model.names[class_id]

            # Pack all info into a clean dict and add it to our list
            detections.append({
                "bbox":       [int(x1), int(y1), int(x2), int(y2)],  # integer pixels
                "confidence": round(confidence, 2),   # 2 decimal places (e.g. 0.87)
                "class_id":   class_id,
                "class_name": class_name,
            })

        return detections   # Empty list if nothing was detected in this frame

    def track(self, frame, persist=True, tracker="bytetrack.yaml", imgsz=480):
        """
        Run YOLOv8 NATIVE tracking on a single frame using ByteTrack.

        HOW IT DIFFERS FROM detect():
          - detect() gives a fresh list of boxes with no memory between frames.
          - track()  assigns a stable integer 'track_id' to each object so the
            same person keeps the same ID across all frames — that's tracking.

        ByteTrack is faster than DeepSORT (no neural ReID step) and is the
        recommended tracker from the ultralytics team.

        Args:
            frame   : BGR frame (same as detect())
            persist : If True, the tracker remembers state between calls
                      (needed for track IDs to be stable — always True in production).
            tracker : Which algorithm config to use. 'bytetrack.yaml' is fast & accurate.
            imgsz   : Image size (pixels) to resize frame to before inference.
                      Smaller = faster but loses small object detail.

        Returns:
            List of track dicts:
            {
              'track_id':   5           — stable ID (same person = same ID every frame)
              'bbox':       [x1,y1,x2,y2]
              'class_name': 'person'
              'confidence': 0.91
            }
        """

        # model.track() is ultralytics' built-in tracking — runs detection +
        # ByteTrack in one call, no external library needed.
        results = self.model.track(
            frame,
            persist=persist,   # Keep tracker state between frames (crucial!)
            tracker=tracker,   # Algorithm config file
            device=self.device,
            conf=self.confidence,
            imgsz=imgsz,
            verbose=False      # Suppress console output
        )

        active_tracks = []
        result = results[0]   # We passed one frame, so only one result

        # result.boxes.id will be None if no objects were detected this frame.
        # We must check for None before trying to iterate.
        if result.boxes.id is not None:
            # Convert all tensor outputs to plain Python lists in one go
            boxes      = result.boxes.xyxy.tolist()    # [[x1,y1,x2,y2], ...]
            confidences = result.boxes.conf.tolist()   # [0.91, 0.73, ...]
            class_ids  = result.boxes.cls.tolist()     # [0.0, 0.0, 2.0, ...]
            track_ids  = result.boxes.id.tolist()      # [1.0, 2.0, 5.0, ...]

            # zip() lets us iterate all 4 lists together in lockstep
            for box, conf, cls_id, track_id in zip(boxes, confidences, class_ids, track_ids):
                x1, y1, x2, y2 = box
                class_name = self.model.names[int(cls_id)]  # e.g. 'person'

                active_tracks.append({
                    "track_id":   int(track_id),    # cast float → int (e.g. 5.0 → 5)
                    "bbox":       [int(x1), int(y1), int(x2), int(y2)],
                    "class_name": class_name,
                    "confidence": round(conf, 2),
                })

        # Returns empty list [] if nothing was detected this frame
        return active_tracks
