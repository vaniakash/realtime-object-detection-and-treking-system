# Real-Time Object Detection and Tracking System
## BCA 6th Semester — Project Report
### Sections 8 & 9

---

## SECTION 8: SOFTWARE REQUIREMENT SPECIFICATION (SRS)

### 8.1 Introduction and Purpose

The Software Requirement Specification (SRS) is one of the most critical documents produced during the software development lifecycle. It serves as the formal contract between the developer and the stakeholders — precisely defining what the system will do, who will use it, what hardware and software environment it will operate in, and what constraints it must work within. An SRS written before development begins provides the reference point against which the completed system is tested: if the delivered system satisfies every requirement in the SRS, the project is considered a success.

The SRS for the Real-Time Object Detection and Tracking System follows the **IEEE Std 830-1998** standard for Software Requirements Specifications, adapted to the academic context of a BCA semester project. All requirements are written using the standard template: **"The system shall [do something]"** — using "shall" to indicate mandatory requirements and "should" for desirable but optional features.

**Purpose of this SRS:**
- Provide a complete and unambiguous description of all system requirements.
- Serve as the baseline document for all testing activities (every test case maps back to at least one SRS requirement).
- Eliminate misunderstandings between the developer and the evaluating faculty.
- Document all constraints and assumptions that governed the design decisions.

---

### 8.2 Scope of the System

**System Name:** Real-Time Object Detection and Tracking System

**System Version:** 1.0

**Brief Description:** The system is a Python-based application that accepts live video input from a webcam, local video file, or RTSP IP camera stream; applies YOLOv8 object detection and DeepSORT multi-object tracking; streams the annotated video feed to a browser-based web dashboard; and provides real-time telemetry and user-configurable detection parameters. An optional SQLite database logs entry and exit events for historical review.

**What the System Will Do:**
- Detect and classify objects in video frames using YOLOv8n (80 COCO classes).
- Track detected objects across frames with persistent unique IDs using DeepSORT.
- Count entries and exits via a configurable virtual line.
- Stream annotated video to a browser via MJPEG over HTTP.
- Expose a REST API for telemetry and configuration.
- Allow runtime adjustment of confidence, resolution, frame skip, and class filter.

**What the System Will NOT Do:**
- Perform facial recognition or any biometric identification.
- Provide multi-camera simultaneous monitoring (scheduled as future enhancement).
- Operate as a cloud service or mobile application.
- Provide user authentication or multi-user access control.
- Generate automated email or SMS alerts (future enhancement).

---

### 8.3 Overall Description

#### 8.3.1 Product Perspective

The system is a **standalone, self-contained application** that runs on a single machine. It is not a component of a larger system, but it is designed with clear APIs and a modular architecture that would allow it to be integrated into larger surveillance platforms in the future.

The system interacts with:
- **Video hardware** (webcam via OpenCV VideoCapture).
- **AI model** (YOLOv8n weights file; auto-downloaded from Ultralytics on first run).
- **Web browser** (dashboard accessed via HTTP on localhost:5000).
- **SQLite database** (stats.db; created automatically on first run).

#### 8.3.2 Product Functions (Summary)

1. Video acquisition and preprocessing.
2. Real-time object detection (YOLOv8).
3. Multi-object tracking (DeepSORT or ByteTrack).
4. Virtual line-crossing counting.
5. Frame annotation (bounding boxes, labels, track IDs).
6. MJPEG video streaming to browser.
7. Real-time telemetry API (FPS, track count, entry/exit counts).
8. Runtime parameter configuration API.
9. Event logging to SQLite.
10. ONNX model export (offline utility).

#### 8.3.3 Product Constraints

- Must run on Python 3.11+.
- Primary hardware target is Apple Silicon (MPS); CPU fallback required.
- Dashboard must function without JavaScript frameworks (Vanilla JS only); Tailwind CSS loaded from CDN.
- System must be startable with a single command: `python app.py`.

---

### 8.4 User Characteristics

The system is designed to serve two categories of users:

| User Type | Technical Level | Interaction Method | Primary Need |
|---|---|---|---|
| End User (Monitor) | Low — no coding knowledge | Web browser dashboard | Watch live feed; read telemetry counts |
| Administrator | Medium — comfortable with CLI | Terminal + browser dashboard | Start/stop server; change video source; tune parameters |
| Developer | High — Python developer | Source code + CLI | Modify detection logic; add new features; run test scripts |

---

### 8.5 Functional Requirements

Functional requirements describe the specific behaviors and functions the system must provide.

| Req. ID | Requirement Statement | Priority |
|---|---|---|
| FR-01 | The system shall accept video input from a webcam (integer index), local file (path string), or RTSP URL | High |
| FR-02 | The system shall detect objects in each video frame using the YOLOv8n model | High |
| FR-03 | The system shall filter detections below a configurable confidence threshold (default: 0.40) | High |
| FR-04 | The system shall assign a unique, persistent integer track ID to each detected object using DeepSORT | High |
| FR-05 | The system shall draw bounding boxes and class labels on each detected object in the video frame | High |
| FR-06 | The system shall draw track IDs on each confirmed tracked object | High |
| FR-07 | The system shall stream the annotated video frame as an MJPEG feed accessible at `/video_feed` | High |
| FR-08 | The system shall expose a `/api/stats` endpoint that returns FPS, active track count, entry count, and exit count in JSON format | High |
| FR-09 | The system shall implement a virtual horizontal line at a configurable Y-coordinate for counting | High |
| FR-10 | The system shall increment the Entry counter when a tracked object crosses the virtual line from bottom-to-top | High |
| FR-11 | The system shall increment the Exit counter when a tracked object crosses the virtual line from top-to-bottom | High |
| FR-12 | The system shall prevent double-counting by using per-track-ID position memory | High |
| FR-13 | The system shall expose a `/api/config` POST endpoint to update runtime parameters (confidence, imgsz, frame skip, class filter, source) | Medium |
| FR-14 | The system shall expose a `/api/reset_counts` POST endpoint to reset entry/exit counters to zero | Medium |
| FR-15 | The system shall support class-specific filtering (only track objects whose class name matches the filter string) | Medium |
| FR-16 | The system shall support frame skipping (process every Nth frame; pass through intermediate frames unmodified) | Medium |
| FR-17 | The system shall log entry and exit events with timestamps to a SQLite database (`stats.db`) | Low |
| FR-18 | The system shall provide an offline ONNX export utility (`export_onnx.py`) | Low |

---

### 8.6 Non-Functional Requirements

Non-functional requirements define the quality attributes of the system — how well it performs its functions.

| Req. ID | Quality Attribute | Requirement | Metric |
|---|---|---|---|
| NFR-01 | Performance | System shall sustain ≥ 24 FPS (real-time threshold) at default settings | Measured by benchmark.py |
| NFR-02 | Latency | MJPEG stream latency shall not exceed 1 second behind live capture | Verified by observation |
| NFR-03 | Reliability | System shall run for ≥ 2 hours without crash or memory leak | Verified by extended run test |
| NFR-04 | Usability | Untrained users shall complete 4 core tasks in ≤ 2 minutes | Verified by UAT |
| NFR-05 | Portability | System shall run on macOS (MPS) and Linux/Windows (CPU fallback) | Verified by device detection logic |
| NFR-06 | Modularity | Each module (detector, tracker, visualizer) shall be independently importable and testable | Verified by unit test scripts |
| NFR-07 | Maintainability | All public methods shall have docstrings; code shall follow PEP 8 | Verified by code review |
| NFR-08 | Security | Dashboard shall only bind to 127.0.0.1 by default | Verified by Flask host config |
| NFR-09 | Accuracy | Counting accuracy shall be ≥ 95% on controlled test video (10 persons) | Verified by system test |
| NFR-10 | Startup Time | System shall be ready to serve within 10 seconds of starting `python app.py` | Measured on test hardware |

---

### 8.7 Hardware Requirements

| Component | Minimum Requirement | Recommended |
|---|---|---|
| Processor | Intel Core i5 (CPU-only mode) | Apple M-Series or NVIDIA GPU |
| RAM | 4 GB | 8 GB or more |
| Storage | 1 GB free space | 5 GB (for model weights, test videos, logs) |
| Camera | Any OpenCV-compatible webcam | 720p or higher resolution |
| Display | Any monitor | Full HD (1920×1080) for dashboard |
| Network | Not required (localhost operation) | LAN access if using IP cameras |

---

### 8.8 Software Requirements

| Software | Minimum Version | Purpose |
|---|---|---|
| macOS / Linux / Windows | macOS 13+ / Ubuntu 20.04+ / Win 10+ | Operating system |
| Python | 3.11 | Runtime language |
| PyTorch | 2.0+ | Deep learning inference |
| Ultralytics YOLOv8 | 8.0+ | Detection model library |
| deep-sort-realtime | 1.3+ | Tracking library |
| OpenCV (cv2) | 4.5+ | Video capture and drawing |
| Flask | 3.0+ | Web server |
| NumPy | 1.24+ | Array operations |
| Web Browser | Chrome 110+ / Firefox 115+ | Dashboard display |

---

### 8.9 System Architecture Overview

The system follows a **layered, pipeline architecture** with five logical layers:

```
┌─────────────────────────────────────────────┐
│         Layer 5: Presentation Layer          │
│     Browser Dashboard (HTML/JS/Tailwind)     │
└───────────────────┬─────────────────────────┘
                    │ HTTP (MJPEG + REST API)
┌───────────────────▼─────────────────────────┐
│          Layer 4: Application Layer          │
│        Flask Web Server (app.py)             │
└───────────────────┬─────────────────────────┘
                    │ Python function calls
┌───────────────────▼─────────────────────────┐
│           Layer 3: Logic Layer               │
│  Virtual Line Crossing | Config Manager      │
└──────┬────────────────────────────┬──────────┘
       │                            │
┌──────▼──────────┐    ┌────────────▼─────────┐
│  Layer 2a:      │    │  Layer 2b:            │
│  Detection      │    │  Tracking             │
│  (detector.py)  │    │  (tracker.py)         │
│  YOLOv8n        │    │  DeepSORT             │
└──────┬──────────┘    └────────────┬──────────┘
       └──────────────┬─────────────┘
┌─────────────────────▼───────────────────────┐
│          Layer 1: Input Layer                │
│     OpenCV VideoCapture (webcam/file/RTSP)   │
└─────────────────────────────────────────────┘
```

---

### 8.10 User Roles and Permissions

| Role | Dashboard Access | Config API | Reset Counts | Source Code |
|---|---|---|---|---|
| End User (Monitor) | ✅ Full | ✅ (via dashboard form) | ✅ (via button) | ❌ |
| Administrator | ✅ Full | ✅ | ✅ | ✅ (read) |
| Developer | ✅ Full | ✅ | ✅ | ✅ (read/write) |

*Note: In version 1.0, there is no authentication layer. All users with local network access have equal permissions. Role differentiation is documented for future implementation.*

---

### 8.11 External Interface Requirements

#### 8.11.1 User Interface
- The web dashboard is accessible via any modern browser at `http://127.0.0.1:5000`.
- The live video panel occupies the primary content area.
- Telemetry (FPS, Tracks, Entries, Exits) is displayed in color-coded metric cards.
- A Chart.js line graph displays rolling FPS history.
- A control panel allows adjustment of confidence, imgsz, frame skip, class filter, and video source.

#### 8.11.2 Hardware Interface
- Video input: OpenCV `VideoCapture(source)` where source is an integer (webcam index), a file path string, or an RTSP URL string.
- GPU acceleration: PyTorch MPS backend (`torch.backends.mps.is_available()`); automatic CPU fallback.

#### 8.11.3 Software Interface
- YOLOv8n model: loaded via `ultralytics.YOLO("yolov8n.pt")`.
- DeepSORT: instantiated via `deep_sort_realtime.deepsort_tracker.DeepSort`.
- Database: SQLite3 via Python's built-in `sqlite3` module; no ORM required.

#### 8.11.4 Communication Interface
- MJPEG stream: `Content-Type: multipart/x-mixed-replace; boundary=frame`
- REST API: HTTP/1.1 JSON responses; Content-Type: `application/json`
- Telemetry polling: Client-side `setInterval` calls `fetch('/api/stats')` every 500ms.

---

### 8.12 Constraints and Assumptions

**Constraints:**
- The system must start with a single command (`python app.py`) without manual configuration.
- YOLOv8n weights (`yolov8n.pt`) are auto-downloaded by Ultralytics on first run; internet access is required for this initial download only.
- The ONNX export requires the model to have been loaded at least once (weights file must exist locally).
- SQLite is used for simplicity; it does not support concurrent multi-process writes.

**Assumptions:**
- The target deployment environment has Python 3.11+ installed.
- The webcam is accessible to OpenCV (no DRM or hardware restrictions).
- The user's browser supports MJPEG streaming via `<img>` tag (all modern browsers do).
- The MPS backend is available (Apple M-Series Mac); if not, CPU mode is assumed.
- The system will be operated by a single user at a time (single-user, single-camera scope).

---

### 8.13 Summary

The SRS has provided a complete, unambiguous specification of the Real-Time Object Detection and Tracking System. Eighteen functional requirements and ten non-functional requirements have been formally documented, alongside hardware/software requirements, the system architecture, user roles, interface specifications, and constraints. This document served as the master reference for all testing activities — every test case in the Testing section (Section 15) maps to at least one requirement in this SRS, ensuring that the testing strategy provides complete coverage of the specified system behavior.

---

## SECTION 9: SOFTWARE ENGINEERING PARADIGM APPLIED

### 9.1 Introduction to Software Engineering Models

A software engineering paradigm (also called a Software Development Life Cycle model, or SDLC model) is a framework that defines the sequence of phases, activities, and outputs through which a software project progresses from an initial idea to a deployed, maintained product. Choosing the right SDLC model for a given project is one of the most important decisions a software engineer makes — the wrong model can lead to wasted effort, missed requirements, or a product that fails to meet user expectations.

Different SDLC models exist to address different types of projects. A large safety-critical system (like avionics software) demands the rigorous, documentation-heavy Waterfall model. A startup building a consumer app in a rapidly changing market benefits from the flexible, iterative Agile model. A research prototype may use a simple "code-and-fix" approach. The art of software engineering lies in recognizing which model fits the specific project's characteristics.

This section describes the SDLC model chosen for the Real-Time Object Detection and Tracking System, explains its structure and phases in detail, justifies the choice, and documents how each phase was applied in practice.

---

### 9.2 SDLC Model Used

**Model Selected: Iterative Waterfall Model**

The Iterative Waterfall Model is a hybrid approach that combines the disciplined, phase-structured progression of the classic Waterfall model with the controlled iteration capability of incremental development models. It was selected as the most appropriate paradigm for this project after evaluating four candidate models.

---

### 9.3 Candidate Models Evaluated

#### 9.3.1 Classic Waterfall Model

The Waterfall model, introduced by Winston Royce in 1970, progresses linearly through five phases: Requirements → Design → Implementation → Testing → Maintenance. Each phase must be completed before the next begins, and there is no formal mechanism to revisit earlier phases.

**Advantages:**
- Highly structured and easy to manage.
- Produces comprehensive documentation at each phase.
- Suitable when requirements are stable and well-understood.

**Disadvantages:**
- Inflexible — if a requirement changes or a design flaw is discovered during implementation, returning to the design phase is costly.
- Testing occurs very late in the lifecycle, meaning bugs discovered in testing may require redesigning large portions of the system.
- Delivers no working software until very late in the project.

**Assessment for this project:** The requirements for this project were reasonably well-understood (detect, track, count, display), but the technical integration challenges (DeepSORT format compatibility, MJPEG streaming) were uncertain and discovery-driven. Pure Waterfall was therefore too rigid.

#### 9.3.2 Agile (Scrum) Model

Agile is an iterative, incremental model that delivers working software in short "sprints" (2–4 weeks each). Requirements are maintained in a "backlog" and prioritized dynamically. Daily standups, sprint reviews, and retrospectives are core ceremonies.

**Advantages:**
- Highly flexible — requirements can change between sprints.
- Delivers working software early and frequently.
- Encourages collaboration and rapid feedback.

**Disadvantages:**
- Sprint ceremonies (standups, retrospectives, planning meetings) add overhead that is difficult for a solo developer.
- Works best with a co-located team of 3–9 people.
- Difficult to predict final delivery date.
- Requires a dedicated Product Owner role.

**Assessment for this project:** The solo developer context makes Agile ceremonies impractical. The fixed 16-week academic deadline also conflicts with Agile's flexible planning philosophy.

#### 9.3.3 Spiral Model

The Spiral Model, proposed by Barry Boehm, is a risk-driven model that progresses through cycles of planning, risk analysis, engineering, and evaluation. Each spiral pass represents one iteration of the system.

**Advantages:**
- Excellent risk management; risk analysis is a formal step in every cycle.
- Suitable for large, complex projects with significant uncertainty.

**Disadvantages:**
- Very complex and expensive to manage.
- Requires significant expertise in risk analysis.
- Overkill for a single-semester academic project.

**Assessment for this project:** Too complex for the scale of this project; better suited for enterprise-grade software.

#### 9.3.4 Iterative Waterfall Model (Selected)

The Iterative Waterfall is a pragmatic blend: the project progresses through the standard Waterfall phases (Requirements → Design → Implementation → Testing), but each major system component (module) goes through its own mini-Waterfall cycle. Within each module, the developer can iterate — build a prototype, test it, refine it — before integrating it with the rest of the system.

**Assessment for this project:** This model fits the project's characteristics perfectly, as detailed in Section 9.4.

---

### 9.4 Why This Paradigm Was Selected

The Iterative Waterfall model was chosen for the following specific reasons:

| Criterion | How Iterative Waterfall Fits |
|---|---|
| Stable top-level requirements | Core requirements (detect, track, count, stream) were defined upfront; Waterfall structure is appropriate |
| Technical uncertainty at module level | Iteration within each module allows discovery and refinement of technical details |
| Solo developer | No need for team coordination mechanisms; sequential phases are manageable alone |
| Fixed academic deadline | Waterfall's predictable phase structure makes it easy to plan against a fixed end date |
| Documentation requirements | Academic projects require comprehensive documentation; Waterfall produces phase-level deliverables |
| Early validation needed | Per-module unit tests (mini Waterfall cycles) catch integration problems early |
| Modular architecture | Each module (detector, tracker, Flask app) maps cleanly to one mini-Waterfall cycle |

---

### 9.5 Development Phases Under This Paradigm

The Iterative Waterfall as applied to this project had two levels:

**Level 1 — Project-Level Phases (Classic Waterfall structure):**

| Phase | Activities | Deliverable |
|---|---|---|
| Requirements | Interviews, analysis, SRS document | SRS (Section 8 of this report) |
| System Design | Architecture, UML, DFD, DB schema | Design documents (Section 10) |
| Implementation | All module coding + integration | Working application |
| Testing | Unit, integration, system, UAT | Test report (Section 15) |
| Documentation | Complete project report | This document |

**Level 2 — Module-Level Mini-Waterfall cycles (Iterative element):**

Each module followed its own internal cycle:

```
For each module in [Detector, Tracker, Flask Backend, Dashboard]:
    1. Design the module interface (define inputs, outputs, API)
    2. Implement the module
    3. Write and run the unit test
    4. If tests fail: debug and iterate back to step 2
    5. If tests pass: integrate with upstream modules
    6. Run integration tests
    7. If integration tests fail: debug and iterate
    8. If integration tests pass: module is complete → proceed to next module
```

This two-level structure gave the project the predictability of Waterfall at the project level while preserving the flexibility to iterate within each module.

---

### 9.6 Requirement Gathering Process

Under the Iterative Waterfall model, requirement gathering happens upfront and thoroughly before any design or implementation work begins.

**Methods used for this project:**

| Method | Description | Output |
|---|---|---|
| Literature Review | Study of YOLOv8, DeepSORT papers and documentation | Feature ideas and technical constraints |
| Informal Interviews | Conversations with 3 potential user types | Priority feature list (count people, show live feed) |
| Competitive Analysis | Review of 3 commercial surveillance tools | Differentiating features (web dashboard, open-source) |
| Problem Decomposition | Breaking the core problem into sub-problems | Initial functional requirements list |
| Feasibility Check | Verifying technical achievability of each requirement | Removal or deferral of infeasible requirements |

**Requirement Documentation:** Requirements were documented in IEEE 830 format in the SRS (Section 8), with explicit priority levels (High/Medium/Low) to guide implementation sequencing.

---

### 9.7 Design and Implementation Methodology

**Design Methodology:**

The design phase produced five categories of artifacts:
1. **Architecture diagram** — Component-level view of the system's five layers.
2. **UML diagrams** — Use Case, Class, Sequence, and Activity diagrams.
3. **Data Flow Diagrams** — Context-level and Level-0 DFDs.
4. **Database schema** — SQLite table definitions for event logging.
5. **UI wireframes** — Dashboard layout sketches.

**Implementation Methodology — Principles Applied:**

| Principle | Application in this Project |
|---|---|
| Separation of Concerns | detector.py, tracker.py, visualizer.py are strictly separated — each does one thing |
| Single Responsibility | Each class has one purpose: ObjectDetector detects, ObjectTracker tracks, Flask app serves |
| DRY (Don't Repeat Yourself) | `get_color(class_id)` is defined once in visualizer.py and used everywhere |
| Early Validation | Every module written with a corresponding test script before integration |
| Defensive Programming | `if result.boxes.id is not None` guards against empty detection frames crashing the tracker |
| Configuration over Hardcoding | Confidence, imgsz, frame skip, and class filter are runtime-configurable via API |

---

### 9.8 Testing Methodology

The testing strategy was planned upfront and aligned with the SDLC model's phases.

**Testing layers applied:**

| Test Layer | When Applied | Method |
|---|---|---|
| Unit Testing | After each module implementation | Dedicated test scripts (test_env.py, single_inference.py, etc.) |
| Integration Testing | After connecting two or more modules | test_pipeline.py, test_tracking.py |
| Performance Testing | After full system integration | benchmark.py |
| System Testing | After all features complete | End-to-end test cases against SRS requirements |
| UAT | After system testing | Three test users with structured task list |

Full test results are documented in Section 15 of this report.

---

### 9.9 Maintenance Process

While formal production maintenance is out of scope for an academic project, the system was designed with maintainability as a non-functional requirement. The following maintenance provisions are built in:

| Maintenance Type | Provision |
|---|---|
| Corrective (bug fixes) | Modular architecture isolates failures to one component |
| Adaptive (new model) | Swapping `yolov8n.pt` for a newer model requires only changing one line in detector.py |
| Perfective (new features) | Flask API and dashboard are designed for easy endpoint addition |
| Preventive (dependency updates) | `requirements.txt` with pinned versions enables controlled upgrade testing |

---

### 9.10 Advantages of the Chosen Paradigm

The Iterative Waterfall model delivered the following concrete benefits for this project:

1. **Predictable delivery:** The Waterfall structure at the project level made the 16-week deadline achievable and trackable. All 9 milestones were met on schedule.

2. **Early bug detection:** The per-module mini-Waterfall cycles meant that the critical DeepSORT format conversion bug (discovered during the module's integration test in Week 9) was caught and fixed before it could affect the Flask backend or dashboard development.

3. **Clear documentation trail:** Each Waterfall phase produced specific deliverables (requirements SRS, design diagrams, test reports), resulting in comprehensive academic documentation.

4. **Manageable for solo developer:** Unlike Agile, which requires coordination overhead across team members, the Iterative Waterfall can be executed efficiently by a single developer following a clear, sequential plan.

5. **Quality through structure:** The formal requirement of passing unit tests before integration prevented the accumulation of technical debt that commonly afflicts "just write code and fix it later" approaches.

---

### 9.11 Summary

This section has presented a thorough evaluation of four SDLC models (Classic Waterfall, Agile/Scrum, Spiral, and Iterative Waterfall) and documented the selection of the **Iterative Waterfall model** for the Real-Time Object Detection and Tracking System. The selection was justified based on the project's characteristics: stable top-level requirements, technical uncertainty at the module level, solo developer context, fixed deadline, and academic documentation requirements. Each phase of the model was applied rigorously — from requirement gathering through design, implementation, testing, and documentation — producing a well-structured, fully documented, and thoroughly tested final product delivered on schedule.

---

*End of Sections 8 and 9.*
*Document: BCA 6th Semester Mini Project — Real-Time Object Detection and Tracking System.*
*Academic Year: 2025–2026.*
