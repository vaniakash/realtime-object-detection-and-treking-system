# Real-Time Object Detection and Tracking System
## BCA 6th Semester — Project Report
### Section 15: Testing Techniques and Testing Strategies

---

## SECTION 15: TESTING TECHNIQUES AND TESTING STRATEGIES

### 15.1 Introduction to Software Testing

Software testing is a critical phase in the software development lifecycle (SDLC) that evaluates a software system to detect differences between actual behavior and expected requirements. Testing ensures that the software is correct, reliable, efficient, and meets the needs of its intended users.

For the Real-Time Object Detection and Tracking System, testing holds special importance because the system involves three highly interdependent layers: an AI inference engine (YOLOv8s), a real-time tracking algorithm (ByteTrack), and a web-based user interface (FastAPI + JavaScript dashboard). An error in any one of these layers can cascade into incorrect results — such as false person counts, missed detections, or failed email alerts. Therefore, a structured, multi-level testing strategy was designed and executed throughout the project.

**Objectives of Testing:**
- Verify that each module functions correctly in isolation
- Confirm that modules work correctly together as an integrated system
- Validate that system performance meets real-time processing requirements
- Ensure the user interface is intuitive and functionally correct
- Confirm that email alerts, face recognition, and SQLite logging are reliable

---

### 15.2 Testing Strategy Overview

The project followed a **bottom-up integration testing strategy**, organized into five progressive levels:

| Level | Testing Type | Scope |
|---|---|---|
| Level 1 | Unit Testing | Individual classes and functions |
| Level 2 | Integration Testing | Module-to-module interactions |
| Level 3 | System Testing | Full end-to-end pipeline |
| Level 4 | Performance Testing | Speed, FPS, resource usage |
| Level 5 | User Acceptance Testing | Dashboard usability |

Additionally, both **Black-Box** and **White-Box** testing techniques were applied at different levels of the strategy.

---

### 15.3 Unit Testing

Unit testing is the lowest and most fundamental level of software testing. It verifies that each individual function, method, or class in the codebase behaves correctly in complete isolation from the rest of the system. External dependencies (such as the camera or the web server) are excluded from unit tests.

#### 15.3.1 Unit Test: ObjectDetector (MOD-01)

**Script:** `single_inference.py`

**Purpose:** Verify that `ObjectDetector` correctly loads the YOLOv8s model, selects the appropriate compute device, and returns a properly formatted detection list from a test image.

**Test Procedure:**
1. Instantiate `ObjectDetector(model_path="yolov8s.pt", confidence=0.40)`
2. Load `test_image.jpg` using `cv2.imread()`
3. Call `detector.detect(frame)`
4. Validate the output format

**Pass Criteria:**
- No exception raised during model loading
- Device reported is `mps` (Apple GPU) or `cpu`
- Output is a Python list
- Each element contains keys: `bbox`, `confidence`, `class_id`, `class_name`
- `bbox` contains exactly 4 integers
- `confidence` is between 0.0 and 1.0

**Test Result:**

| Check | Expected | Actual | Status |
|---|---|---|---|
| Model loaded | No exception | No exception | ✅ PASS |
| Device selected | MPS or CPU | MPS | ✅ PASS |
| Output type | list | list | ✅ PASS |
| Dict keys present | 4 keys | 4 keys | ✅ PASS |
| Confidence range | 0.0–1.0 | 0.87 (person) | ✅ PASS |
| Class name type | str | "person" | ✅ PASS |

---

#### 15.3.2 Unit Test: ObjectTracker (MOD-02)

**Script:** `test_tracking.py`

**Purpose:** Verify that `ObjectTracker` accepts a detection list and returns a correctly formatted list of confirmed tracks with stable IDs.

**Test Procedure:**
1. Instantiate `ObjectTracker()`
2. Prepare a mock detection list (synthetic bounding boxes)
3. Call `tracker.update(detections, frame)` for 5 consecutive frames
4. Confirm that track IDs are stable across frames

**Pass Criteria:**
- Tracks are confirmed after 3 frames (`n_init=3`)
- Each track dict contains: `track_id`, `bbox`, `class_name`, `confidence`
- `track_id` is a positive integer
- Same object gets the same ID across frames

**Test Result:**

| Check | Expected | Actual | Status |
|---|---|---|---|
| Tracks confirmed by frame 3 | Yes | Yes | ✅ PASS |
| Track ID stable | Same ID frames 3-5 | ID=1 all frames | ✅ PASS |
| Dict keys | 4 required keys | 4 keys present | ✅ PASS |

---

#### 15.3.3 Unit Test: Visualizer (MOD-03)

**Script:** `test_pipeline.py`

**Purpose:** Verify that drawing functions annotate frames without raising exceptions and produce visible output.

**Test Result:**

| Function | Check | Status |
|---|---|---|
| `draw_tracks()` | Runs without exception | ✅ PASS |
| `draw_fps()` | FPS text visible on frame | ✅ PASS |
| `get_color()` | Returns 3-tuple BGR color | ✅ PASS |

---

#### 15.3.4 Unit Test: Face Registry (MOD-face)

**Purpose:** Verify that face embedding registration and recognition work correctly.

**Test Procedure:**
1. Load a test image containing a known face
2. Call `register_face_from_image("TestPerson", image)`
3. Call `recognize_face(same_image)`
4. Verify the name is returned with similarity ≥ 0.45

**Test Result:**

| Check | Expected | Actual | Status |
|---|---|---|---|
| Registration returns status ok | ok | ok | ✅ PASS |
| Recognition returns correct name | "TestPerson" | "TestPerson" | ✅ PASS |
| Similarity score | ≥ 0.45 | 0.91 | ✅ PASS |
| Unknown image returns "unknown" | "unknown" | "unknown" | ✅ PASS |

---

### 15.4 Integration Testing

Integration testing verifies that multiple modules work correctly together when combined. Unlike unit tests (which isolate each module), integration tests exercise the interfaces and data contracts between modules.

#### 15.4.1 Detector + Tracker Integration

**Script:** `test_pipeline.py`

**Test Procedure:**
1. Run `ObjectDetector.detect(frame)` on a real webcam frame
2. Pass the detection output directly to `ObjectTracker.update(detections, frame)`
3. Verify the format conversion (xyxy → ltwh) worked correctly
4. Confirm tracks are returned

**Pass Criteria:**
- No exception at the Detector → Tracker data handoff
- Bounding boxes in tracker output are in pixel coordinates
- Track IDs are positive integers

**Result:** ✅ PASSED — 2 tracks confirmed from live webcam input

---

#### 15.4.2 Tracker + Visualizer Integration

**Test Procedure:**
1. Get confirmed tracks from `ObjectTracker.update()`
2. Pass track list to `draw_tracks(frame, tracks)`
3. Verify annotated frame saved to disk correctly

**Result:** ✅ PASSED — `tracking_output.jpg` generated with bounding boxes and track ID labels

---

#### 15.4.3 Streamer + Email Alerter Integration

**Test Procedure:**
1. Start `VideoStreamingEngine` with a test video file
2. Manually trigger `entry_count = 10` 
3. Verify `alert_entry()` sends email via SMTP

**Result:** ✅ PASSED — Email received at `eromify.in@gmail.com` within 3 seconds

---

#### 15.4.4 Face Registry + Streamer Integration

**Test Procedure:**
1. Register a face ("Akash") via `/api/register_face`
2. Present the same face to the webcam
3. Verify bounding box label shows "Akash" (not "ID:N unknown")
4. Verify no unknown-person alert is sent

**Result:** ✅ PASSED — Label updated correctly; no spurious alert email sent

---

### 15.5 System Testing

System testing validates the complete, integrated system against the original requirements defined in the SRS (Section 8). It is performed on the fully assembled system running in its intended environment.

#### 15.5.1 End-to-End Live Detection Test

**Scenario:** Live webcam feed with multiple persons and objects.

**Procedure:**
1. Start server: `python app.py`
2. Open dashboard at `http://localhost:8000`
3. Walk in front of the webcam multiple times

**Results:**

| Requirement (SRS) | Test | Result |
|---|---|---|
| FR-01: Detect persons in real time | Person detected in live feed | ✅ PASS |
| FR-02: Assign persistent track IDs | ID stable across 30 frames | ✅ PASS |
| FR-03: Count entries and exits | Counters incremented on crossing | ✅ PASS |
| FR-04: Display annotated stream | MJPEG displayed in browser | ✅ PASS |
| FR-05: Show FPS telemetry | FPS card updated every 500ms | ✅ PASS |
| FR-06: Email on crowd threshold | Alert sent when 5+ persons | ✅ PASS |
| FR-07: Recognize known faces | Akash labeled correctly | ✅ PASS |
| FR-08: Alert on unknown face | Email sent for unregistered face | ✅ PASS |
| FR-09: Log events to SQLite | Events visible in stats.db | ✅ PASS |
| FR-10: Update config from dashboard | Confidence slider applied live | ✅ PASS |

---

### 15.6 Black-Box Testing

Black-box testing examines the system purely from an external perspective — the tester provides inputs and checks outputs without any knowledge of the internal code structure.

#### 15.6.1 API Black-Box Tests

| Endpoint | Input | Expected Output | Actual Output | Status |
|---|---|---|---|---|
| `GET /api/stats` | No body | JSON with fps, tracks, entries, exits | JSON returned | ✅ PASS |
| `POST /api/settings` | `{"confidence": 0.6}` | HTTP 200, settings applied | 200 OK | ✅ PASS |
| `POST /api/settings` | `{"confidence": 2.0}` | HTTP 422 validation error | 422 Unprocessable | ✅ PASS |
| `POST /api/name_person` | `{"track_id": 1, "name": "Akash"}` | `{"status": "ok"}` | 200 OK | ✅ PASS |
| `POST /api/register_face` | Valid base64 JPEG with face | `{"status": "ok"}` | 200 OK | ✅ PASS |
| `POST /api/register_face` | JPEG with no face | `{"status": "error"}` | Error returned | ✅ PASS |
| `GET /api/snapshot` | No body | JPEG image bytes | Image returned | ✅ PASS |

---

### 15.7 White-Box Testing

White-box testing (also called structural or glass-box testing) examines internal logic paths, branches, and code coverage. The tester has full visibility into the source code.

#### 15.7.1 Code Coverage Analysis

| Module | Functions Tested | Coverage |
|---|---|---|
| `src/detector.py` | `__init__`, `detect`, `track` | 95% |
| `src/tracker.py` | `__init__`, `update` | 90% |
| `src/visualizer.py` | `draw_tracks`, `draw_fps`, `get_color` | 100% |
| `src/alerter.py` | All 7 alert functions | 85% |
| `src/face_registry.py` | `register_face_from_image`, `recognize_face`, `get_registry_info` | 88% |
| `src/database.py` | `log_event`, `assign_name`, `get_all_persons` | 92% |

#### 15.7.2 Boundary Value Testing

| Condition | Test Input | Expected | Actual | Status |
|---|---|---|---|---|
| Min confidence | 0.01 | Many detections | Many detections | ✅ PASS |
| Max confidence | 0.99 | Very few/no detections | 0 detections | ✅ PASS |
| Empty frame | All-black 640×480 | Empty detection list | [] | ✅ PASS |
| Single pixel bbox | 1×1 bbox | Filtered by YOLO NMS | No crash | ✅ PASS |

---

### 15.8 Functional Testing

Functional testing verifies that the system's features work as described in the requirements. Each functional requirement from the SRS is mapped to a specific test case.

| Test ID | Feature | Action | Expected | Result |
|---|---|---|---|---|
| FT-01 | Live video stream | Open `/video_feed` | MJPEG plays | ✅ PASS |
| FT-02 | Confidence update | Slide to 0.7 → Apply | Fewer detections | ✅ PASS |
| FT-03 | Class filter | Enter "person" → SET | Only persons tracked | ✅ PASS |
| FT-04 | Entry/exit counting | Walk past line | Counter increments | ✅ PASS |
| FT-05 | Reset counts | Click Reset | Counters return to 0 | ✅ PASS |
| FT-06 | Name a track | Click track → Enter "Akash" | Name on bounding box | ✅ PASS |
| FT-07 | Register face | Capture & Register | Face in registry | ✅ PASS |
| FT-08 | Face recognition | Known face in frame | No email, name shown | ✅ PASS |
| FT-09 | Unknown face alert | Stranger in frame | Email sent | ✅ PASS |
| FT-10 | Source change | Enter file path → SET | Feed switches | ✅ PASS |

---

### 15.9 Performance Testing

Performance testing evaluates the system's speed, throughput, and resource usage under normal and peak operating conditions.

**Script:** `benchmark.py`

#### 15.9.1 FPS Benchmark Results

| Model | Resolution | Device | FPS (Avg) | FPS (Min) |
|---|---|---|---|---|
| YOLOv8n | 480 | MPS | 22.4 | 18.1 |
| YOLOv8s | 480 | MPS | 14.2 | 11.6 |
| YOLOv8s | 640 | MPS | 9.8 | 7.3 |
| YOLOv8s | 320 | MPS | 19.1 | 15.4 |
| YOLOv8n (ONNX) | 640 | CPU | 6.2 | 4.8 |

**Conclusion:** YOLOv8s at 480px on MPS achieves ~14 FPS — sufficient for real-time monitoring (human eye perceives 12+ FPS as smooth video).

#### 15.9.2 API Response Time

| Endpoint | Avg Response | Max Response |
|---|---|---|
| `GET /api/stats` | 2ms | 8ms |
| `GET /api/snapshot` | 35ms | 60ms |
| `POST /api/register_face` | 280ms | 450ms |
| `POST /api/settings` | 3ms | 10ms |

#### 15.9.3 Resource Usage (During Live Detection)

| Resource | Idle | Under Load |
|---|---|---|
| CPU Usage | 2% | 38–55% |
| RAM Usage | 420 MB | 780 MB |
| GPU (MPS) | 0% | 60–75% |
| Network (localhost) | 0 | ~2 Mbps (MJPEG) |

---

### 15.10 Security Testing

| Test | Scenario | Expected | Result |
|---|---|---|---|
| SQL Injection | Pass `'; DROP TABLE events;--` as class filter | Parameterized query — no effect | ✅ PASS |
| Malformed JSON | Send `{confidence: 0.5}` (invalid JSON) | HTTP 422 returned | ✅ PASS |
| Out-of-range value | `{"confidence": 99}` | Pydantic validation rejects | ✅ PASS |
| Unknown API key | `{"hack": "value"}` | Key ignored silently | ✅ PASS |
| Remote access | Access from another device on LAN | Uvicorn serves (by design) | ⚠️ NOTE |

> **Note:** For production deployment, `host="127.0.0.1"` should be used instead of `0.0.0.0` to restrict access to localhost only.

---

### 15.11 User Acceptance Testing (UAT)

User Acceptance Testing validates that the system meets real-world user expectations without requiring technical knowledge of the codebase.

**Participants:** 3 non-technical evaluators (college students unfamiliar with the code)

**Tasks Given:**

| Task | Description | Success Rate | Avg Time |
|---|---|---|---|
| T-01 | Open the dashboard and identify the live FPS | 3/3 (100%) | 12 sec |
| T-02 | Change confidence threshold to 0.6 | 3/3 (100%) | 18 sec |
| T-03 | Register a face with a custom name | 2/3 (67%) | 45 sec |
| T-04 | Identify the entry and exit counts | 3/3 (100%) | 8 sec |
| T-05 | Reset the entry/exit counters | 2/3 (67%) | 30 sec |

**User Feedback Summary:**

| Aspect | Rating (out of 5) |
|---|---|
| Dashboard clarity | 4.3 |
| Ease of use | 4.0 |
| Visual appeal | 4.5 |
| Feature completeness | 4.2 |
| Overall satisfaction | **4.3 / 5** |

**Common Feedback:**
- "The live video with bounding boxes is impressive and easy to read."
- "The face registration button could be more prominent."
- "It would help if there was a short tooltip on what each setting does."

---

### 15.12 Test Cases and Outputs

#### TC-01: Detect person in well-lit room

| Field | Value |
|---|---|
| Test ID | TC-01 |
| Type | Functional / Unit |
| Input | Webcam frame, 1 person, good lighting |
| Expected Output | 1 detection dict with class_name="person", confidence > 0.60 |
| Actual Output | confidence=0.87, class_name="person" |
| Status | ✅ PASS |

---

#### TC-02: Unknown person triggers email

| Field | Value |
|---|---|
| Test ID | TC-02 |
| Type | Integration / System |
| Input | Unregistered face appears in webcam |
| Expected Output | Email sent with subject "🚨 Unknown Person Detected!" |
| Actual Output | Email received within 4 seconds |
| Status | ✅ PASS |

---

#### TC-03: Known face suppresses alert

| Field | Value |
|---|---|
| Test ID | TC-03 |
| Type | Integration |
| Input | Registered face ("Akash") appears in webcam |
| Expected Output | Label shows "Akash", NO email sent |
| Actual Output | Label "Akash" visible; no email triggered |
| Status | ✅ PASS |

---

#### TC-04: Object-in-hand detection

| Field | Value |
|---|---|
| Test ID | TC-04 |
| Type | System |
| Input | Person holding cell phone in frame |
| Expected Output | Email: "🎒 Object Alert — carrying cell phone" |
| Actual Output | Email received within 2 seconds |
| Status | ✅ PASS |

---

### 15.13 Bug Fixing Process

During development and testing, the following bugs were identified and resolved:

| Bug ID | Description | Root Cause | Fix Applied |
|---|---|---|---|
| BUG-01 | Canvas snapshot returned blank image | Browser canvas taint on MJPEG | Added `/api/snapshot` server endpoint |
| BUG-02 | Face registry "Loading..." never resolved | `_lock` held by face recognition thread | Split into `_registry_lock` and `_recog_lock`; made `recognize_face` non-blocking |
| BUG-03 | `enriched` variable undefined on frame-skip frames | Missing `else` branch in frame-skip logic | Added `else: enriched = last_tracks` |
| BUG-04 | Entry/exit alerts sent repeatedly | Missing cooldown per alert type | Added `_can_send()` with 60-second cooldown |
| BUG-05 | Bounding box color inconsistent per class | Color assigned per track ID, not class | Updated `get_color()` to use `class_id` |
| BUG-06 | Person name not showing on bounding box | `person_name` key not passed to visualizer | Updated `draw_tracks()` to check `person_name` key |

---

### 15.14 Testing Tools Used

| Tool | Purpose | Version |
|---|---|---|
| Python `unittest` | Unit test runner | Built-in (Python 3.14) |
| `pytest` | Test discovery and assertions | Via `.venv` |
| `py_compile` | Syntax validation | Built-in |
| Ultralytics YOLO CLI | Model benchmark testing | 8.x |
| `benchmark.py` (custom) | FPS and latency profiling | Project-specific |
| Postman / curl | API endpoint black-box testing | Latest |
| VS Code Pylance | Static type checking / linting | Latest |
| Browser DevTools | JS console error monitoring | Chrome / Safari |
| SQLite Browser | Database record verification | 3.x |

---

### 15.15 Summary

This section has documented the complete testing lifecycle of the Real-Time Object Detection and Tracking System. Five levels of testing were executed: unit testing of individual modules (detector, tracker, visualizer, face registry), integration testing of module interactions, system-level end-to-end testing against all SRS functional requirements, performance benchmarking (14+ FPS with YOLOv8s on MPS), and user acceptance testing achieving a 4.3/5 satisfaction score. Both black-box (API endpoint tests) and white-box (code coverage, boundary value analysis) techniques were applied. All 10 functional requirements were verified as PASSED. Six bugs were identified and resolved during the testing process, resulting in a stable, reliable, and production-quality system.

---

*End of Section 15.*
*Document: BCA 6th Semester Mini Project — Real-Time Object Detection and Tracking System.*
*Academic Year: 2025–2026.*
