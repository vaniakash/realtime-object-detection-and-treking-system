import threading
import time
import cv2
from src.detector import ObjectDetector
from src.visualizer import draw_tracks
import src.database as db
import src.alerter as alerter
import src.face_registry as face_registry

class VideoStreamingEngine:
    def __init__(self, source="0", model_path="yolov8s.pt"):
        self.detector = ObjectDetector(model_path=model_path, confidence=0.4)
        
        # Thread-safe states
        self.lock = threading.Lock()
        self.source = int(source) if source.isdigit() else source
        
        self.latest_frame = None
        self.fps = 0.0
        self.track_count = 0
        self.is_running = True
        
        # Line-crossing telemetry
        self.entries = 0
        self.exits = 0
        self.track_history = {}   # track_id -> last centroid_x
        self.active_tracks_info = []  # List of {track_id, class_name, name} for dashboard
        
        # Adjustable parameters
        self.skip_frames = 0
        self.confidence = 0.45       # Higher default — yolov8s is more precise
        self.imgsz = 640             # Full resolution for better accuracy
        self.target_classes = []     # Empty means detect all
        
        # Start daemon thread
        self.thread = threading.Thread(target=self._capture_loop, daemon=True)
        self.thread.start()

        # Initialize face registry in background (downloads model on first run)
        threading.Thread(target=face_registry.initialize, daemon=True).start()
        
    def _capture_loop(self):
        print("[Streamer] Background tracking loop started.")
        alerter.alert_system_start()
        
        while self.is_running:
            # Safely grab the current source
            with self.lock:
                current_source = self.source
                
            cap = cv2.VideoCapture(current_source)
            if not cap.isOpened():
                print(f"[Streamer] Could not open source: {current_source}. Retrying in 3s...")
                time.sleep(3)
                continue
                
            frame_count = 0
            fps_start_time = time.time()
            last_tracks = []
            
            while self.is_running:
                # Check for source switch request
                with self.lock:
                    if self.source != current_source:
                        print(f"[Streamer] Switching source from {current_source} to {self.source}")
                        break  # Break inner loop to reload cap
                
                ret, frame = cap.read()
                if not ret:
                    # Video stream ended (e.g. mp4 file). Wait a bit and it will restart outer loop.
                    time.sleep(0.5)
                    break
                    
                # Safely get dynamic parameters
                with self.lock:
                    current_skip = self.skip_frames
                    current_confidence = self.confidence
                    current_imgsz = self.imgsz
                    current_classes = self.target_classes
                
                self.detector.confidence = current_confidence
                
                
                # Width logic for vertical mid-line crossing
                h, w = frame.shape[:2]
                mid_x = int(w / 2)
                
                # Inference
                if frame_count % (current_skip + 1) == 0:
                    tracks = self.detector.track(frame, tracker="bytetrack.yaml", imgsz=current_imgsz)
                    
                    # Filter by class
                    if current_classes:
                        tracks = [t for t in tracks if t['class_name'] in current_classes]
                        
                    # ── Object-in-hand detection ─────────────────────────
                    # Separate person tracks from non-person detections
                    person_tracks = [t for t in tracks if t['class_name'] == 'person']
                    object_tracks = [t for t in tracks if t['class_name'] != 'person']

                    for obj in object_tracks:
                        ox1, oy1, ox2, oy2 = obj['bbox']
                        for person in person_tracks:
                            px1, py1, px2, py2 = person['bbox']
                            if ox1 < px2 and ox2 > px1 and oy1 < py2 and oy2 > py1:
                                pname = db.get_name_for_track(person['track_id'])
                                alerter.alert_object_in_hand(pname, person['track_id'], obj['class_name'])

                    # ── Name lookup, face recognition & label enrichment ─────
                    face_results = face_registry.recognize_face(frame)
                    # Build a lookup: bbox overlap -> face name
                    def _face_for_track(tbbox):
                        tx1,ty1,tx2,ty2 = tbbox
                        tcx = (tx1+tx2)/2; tcy = (ty1+ty2)/2
                        for fr in face_results:
                            fx1,fy1,fx2,fy2 = fr['bbox']
                            if fx1<=tcx<=fx2 and fy1<=tcy<=fy2:
                                return fr
                        return None

                    enriched = []
                    for t in tracks:
                        db_name  = db.get_name_for_track(t['track_id'])
                        face_hit = _face_for_track(t['bbox'])
                        if face_hit:
                            face_name = face_hit['name']
                            is_known  = face_hit['is_known']
                        else:
                            face_name = None
                            is_known  = False  # no face detected for this track

                        # Decide display name: face name > db name > None
                        display_name = face_name if face_name and face_name != 'unknown' else (db_name or '')

                        # Send alert for unknown persons (only class='person')
                        if t['class_name'] == 'person' and face_results:
                            if not is_known and face_name == 'unknown':
                                alerter.alert_unknown_person(t['track_id'])

                        enriched.append({**t,
                                         'person_name': display_name,
                                         'is_known': is_known})

                    last_tracks = enriched

                else:
                    enriched = last_tracks

                with self.lock:
                    self.active_tracks_info = [
                        {'track_id': t['track_id'],
                         'class_name': t['class_name'],
                         'person_name': t.get('person_name', '')}
                        for t in enriched
                    ]

                for track in enriched:
                    tid = track['track_id']
                    x1, y1, x2, y2 = track['bbox']
                    cx = (x1 + x2) / 2
                    
                    last_cx = self.track_history.get(tid)
                    if last_cx is not None:
                        # Crossed left-to-right
                        if last_cx < mid_x and cx >= mid_x:
                            with self.lock:
                                self.entries += 1
                                _entries_snap = self.entries
                            threading.Thread(target=db.log_event, args=("ENTRY", tid, track['class_name'])).start()
                            alerter.alert_entry(tid, track['class_name'], _entries_snap)
                            # Repeat visitor check
                            name, visits, alerted = db.get_person_visit_count(tid)
                            if name and not alerted:
                                alerter.alert_repeat_visitor(name, visits)
                                if visits >= 3:
                                    db.mark_alert_sent(name)

                        # Crossed right-to-left
                        elif last_cx >= mid_x and cx < mid_x:
                            with self.lock:
                                self.exits += 1
                                _exits_snap = self.exits
                            threading.Thread(target=db.log_event, args=("EXIT", tid, track['class_name'])).start()
                            alerter.alert_exit(tid, track['class_name'], _exits_snap)
                            
                    self.track_history[tid] = cx
                    
                # ── Draw tracks with names ──────────────────────────────────
                draw_tracks(frame, enriched)

                # Crowd alert — check after drawing so we have final track count
                alerter.alert_crowd(len(tracks))
                
                # Draw the vertical line
                cv2.line(frame, (mid_x, 0), (mid_x, h), (0, 0, 255), 2)
                cv2.putText(frame, "ENTRY/EXIT LINE", (mid_x + 10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,0,255), 2)
                
                # FPS Calculation
                frame_count += 1
                if frame_count % 10 == 0:
                    elapsed = time.time() - fps_start_time
                    current_fps = 10 / elapsed if elapsed > 0 else 0.0
                    fps_start_time = time.time()
                    with self.lock:
                        self.fps = current_fps
                
                # Store frame 
                ret_jpg, buffer = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
                if ret_jpg:
                    with self.lock:
                        self.latest_frame = buffer.tobytes()
                        self.track_count = len(tracks)

            cap.release()

        print("[Streamer] Background tracking loop stopped.")
        
    def get_frame(self):
        with self.lock:
            return self.latest_frame
            
    def get_stats(self):
        with self.lock:
            return {
                "source": str(self.source),
                "fps": round(self.fps, 1),
                "track_count": self.track_count,
                "entries": self.entries,
                "exits": self.exits,
                "confidence": self.confidence,
                "skip_frames": self.skip_frames,
                "imgsz": self.imgsz,
                "target_classes": self.target_classes,
                "active_tracks": list(self.active_tracks_info)
            }
            
    def update_settings(self, confidence=None, skip_frames=None, imgsz=None, source=None, target_classes=None):
        with self.lock:
            if confidence is not None:
                self.confidence = float(confidence)
            if skip_frames is not None:
                self.skip_frames = int(skip_frames)
            if imgsz is not None:
                self.imgsz = int(imgsz)
            if source is not None and source != "":
                self.source = int(source) if source.isdigit() else source
            if target_classes is not None:
                self.target_classes = target_classes
    
    def stop(self):
        self.is_running = False
