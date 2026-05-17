"""
src/tracker.py
--------------
PURPOSE:
    This file wraps the DeepSORT tracking algorithm and bridges it with our
    detector's output format.

DETECTION vs TRACKING (Important for viva):
    Detection alone answers: "WHERE is an object in THIS frame?"
    Tracking answers:        "Is the person in frame 5 the SAME as frame 1?"

HOW DeepSORT WORKS — Two independent signals:

1. Kalman Filter (Motion Prediction):
   ─────────────────────────────────
   - A mathematical model that PREDICTS where a moving object will be in the NEXT frame.
   - Example: If someone is walking right at 5px/frame, the Kalman filter predicts
     they'll be ~5px further right next frame.
   - This handles brief detection failures (e.g., a frame where YOLO misses the person).
   - Named after Rudolf Kálmán who invented it for NASA's Apollo program.

2. Appearance Embedding / ReID (Re-Identification):
   ──────────────────────────────────────────────────
   - A small neural network (MobileNet) extracts a 128-number vector from each
     detected object's cropped image region.
   - Think of it as a "visual fingerprint" — two images of the same person have
     very similar 128-number vectors even at different scales or lighting.
   - This lets the tracker RECOVER a track ID even after the person was occluded
     (e.g., walked behind a pillar and reappeared).

3. Hungarian Algorithm (Matching):
   ─────────────────────────────────
   - Takes all the new detections and all existing tracks, then finds the OPTIMAL
     assignment — which new detection corresponds to which old track.
   - "Optimal" = minimizes total mismatch across all pairs simultaneously.
"""

# DeepSort from the deep_sort_realtime package — an optimized Python implementation
from deep_sort_realtime.deepsort_tracker import DeepSort


class ObjectTracker:
    """
    Wraps DeepSORT and converts our detection dicts (from ObjectDetector)
    into the format DeepSORT expects, then converts DeepSORT's output back
    into our clean dict format. Acts as a "translator" between the two.
    """

    def __init__(self, max_age: int = 30):
        """
        Constructor — creates and configures the DeepSORT tracker.

        Args:
            max_age : How many consecutive MISSED frames before a track is permanently deleted.
                      30 frames ≈ 1 second at 30fps.
                      If a person walks behind a wall for <1 second, the same ID is recovered.
        """

        # Create the DeepSORT tracker with our chosen parameters
        self.tracker = DeepSort(
            max_age=max_age,
            # max_age: Track survives this many frames with zero detections.
            # After max_age misses → track is deleted and ID is gone.

            n_init=3,
            # n_init: A NEW track must be detected in 3 consecutive frames
            # before it's "confirmed". This prevents ghost tracks from a single
            # noisy detection being assigned a real ID.

            nms_max_overlap=1.0,
            # Non-Maximum Suppression overlap threshold inside DeepSORT.
            # Set to 1.0 (permissive) because YOLO already handles NMS
            # during inference — we don't want double-filtering.

            max_cosine_distance=0.3,
            # Maximum allowed difference between two appearance embeddings
            # for them to be considered the "same" person.
            # Cosine distance 0.0 = identical, 1.0 = completely different.
            # 0.3 = strict matching — avoids confusing two different people.

            nn_budget=None,
            # Maximum number of past appearance embeddings stored per track.
            # None = unlimited. More embeddings = better re-identification.

            override_track_class=None,
            # Leave as None — we don't override the class label system.

            embedder="mobilenet",
            # The neural network used to extract appearance embeddings.
            # MobileNet is lightweight and fast (designed for mobile devices).
            # Alternative: "clip_ViT-B/16" for better accuracy but slower.

            half=True,
            # Use FP16 (16-bit floating point) instead of FP32 (32-bit).
            # Cuts memory usage and speeds up the embedder on Apple Silicon.

            bgr=True,
            # Tell the embedder that our frames are in BGR color order
            # (OpenCV standard). If False, it would assume RGB and colors would
            # be wrong — causing poor appearance matching.

            embedder_gpu=False,
            # MPS (Apple GPU) is not supported by the embedder library.
            # It runs on CPU — still fast enough because MobileNet is tiny.
        )

    def update(self, detections: list, frame) -> list:
        """
        The main method — feed YOLO detections into DeepSORT and get back
        tracks with unique, stable IDs.

        FLOW:
          1. Convert our detection dicts → DeepSORT's expected format
          2. Call DeepSORT to update Kalman filters + match appearances
          3. Convert DeepSORT's Track objects back → our clean dict format

        Args:
            detections : List of dicts from ObjectDetector.detect()
                         Each dict has 'bbox', 'confidence', 'class_name'.
            frame      : The FULL BGR frame from OpenCV.
                         DeepSORT uses this to CROP each detected region
                         and extract appearance embeddings.

        Returns:
            List of CONFIRMED track dicts:
            {
              'track_id':   int   — stable unique ID across frames
              'bbox':       [x1, y1, x2, y2] — bounding box in pixels
              'class_name': str   — class label from the original detection
              'confidence': float — model confidence score
            }
            Only confirmed tracks (seen ≥ n_init=3 frames) are returned.
        """

        # ── STEP 1: Convert our format to DeepSORT's expected format ─────────
        # DeepSORT expects a list of tuples:
        # ( [left, top, width, height], confidence, class_name )
        #
        # IMPORTANT: DeepSORT wants (left, top, WIDTH, HEIGHT) — not x1,y1,x2,y2!
        # We must convert from corner format to (origin + size) format.
        ds_input = []
        for det in detections:
            x1, y1, x2, y2 = det["bbox"]
            w = x2 - x1    # width  = right  - left
            h = y2 - y1    # height = bottom - top
            # Pack into DeepSORT's expected tuple structure
            ds_input.append(([x1, y1, w, h], det["confidence"], det["class_name"]))

        # ── STEP 2: Update DeepSORT ───────────────────────────────────────────
        # This single call does a LOT internally:
        #   a) Crops each detection region from 'frame' to extract appearance embeddings
        #   b) Runs Kalman filter prediction for all existing tracks
        #   c) Runs the Hungarian algorithm to match detections → existing tracks
        #   d) Creates new tentative tracks for unmatched detections
        #   e) Deletes tracks that haven't been seen for max_age frames
        raw_tracks = self.tracker.update_tracks(ds_input, frame=frame)

        # ── STEP 3: Convert DeepSORT Track objects → our clean dict format ────
        active_tracks = []
        for track in raw_tracks:
            # Skip "tentative" tracks (seen < n_init=3 frames).
            # Only confirmed tracks have reliable IDs worth showing to the user.
            if not track.is_confirmed():
                continue

            # to_ltrb() = "to Left Top Right Bottom" = returns [x1, y1, x2, y2].
            # Cast each coordinate to int (pixels must be whole numbers for drawing).
            ltrb = track.to_ltrb()
            x1, y1, x2, y2 = [int(v) for v in ltrb]

            active_tracks.append({
                "track_id":   track.track_id,
                # track_id is an integer that stays the same for a person
                # across ALL frames — this is the core value of tracking.

                "bbox":       [x1, y1, x2, y2],

                "class_name": track.get_det_class() or "unknown",
                # get_det_class() returns the class name from the last
                # matching detection. Falls back to "unknown" if None.

                "confidence": track.get_det_conf() or 0.0,
                # get_det_conf() returns the confidence from the last detection.
            })

        return active_tracks
        # Returns [] (empty list) if no confirmed tracks exist this frame
