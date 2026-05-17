## SECTION 4: PRELIMINARY INVESTIGATION

### 4.1 Introduction

Preliminary investigation is the first formal step in the Software Development Life Cycle (SDLC). It is conducted before any detailed system analysis or design work begins. The purpose is to quickly assess whether a proposed project is worth pursuing — is it technically feasible, is it needed, and is it worth the time and effort required? This section documents the preliminary investigation carried out before the Real-Time Object Detection and Tracking System was formally approved and developed.

The preliminary investigation for this project was conducted over approximately one week and involved study of existing systems, review of relevant literature, informal interviews with potential users, and an initial assessment of available tools and technologies.

---

### 4.2 Study of the Existing System

The first step in the preliminary investigation was to examine existing solutions in the object detection and surveillance space to understand their capabilities and limitations. Three categories of existing systems were studied:

#### 4.2.1 Open-Source Computer Vision Libraries

**OpenCV (Open Source Computer Vision Library)** is the foundational tool for any computer vision work in Python. A thorough study of its documentation revealed that OpenCV provides:
- Video capture from cameras and files via `cv2.VideoCapture`.
- Basic drawing functions (`cv2.rectangle`, `cv2.putText`) for annotation.
- A built-in background subtractor (`cv2.createBackgroundSubtractorMOG2`) for motion detection.
- DNN module support for loading pre-trained models in Caffe, TensorFlow, and ONNX formats.

However, the study revealed that OpenCV's own DNN-based detection is significantly slower than specialized frameworks like Ultralytics YOLO, and its tracking support is limited to older algorithms (CSRT, KCF) that do not scale to multiple simultaneous objects reliably.

#### 4.2.2 YOLO Model Family Study

A comprehensive review of the YOLO (You Only Look Once) architecture family was conducted. Key findings:

| Model | Year | Notable Improvement |
|---|---|---|
| YOLOv1 | 2016 | First single-stage detector; fast but low accuracy |
| YOLOv3 | 2018 | Multi-scale detection; greatly improved small object recall |
| YOLOv4 | 2020 | CSPNet backbone; best accuracy/speed on COCO at the time |
| YOLOv5 | 2020 | PyTorch-native; very easy to use and deploy |
| YOLOv8 | 2023 | Anchor-free architecture; best-in-class accuracy and speed |

The investigation concluded that **YOLOv8** is the most appropriate choice for this project because:
- It is anchor-free, eliminating the need for manual anchor box tuning.
- It provides a unified API for detection, segmentation, pose estimation, and tracking.
- The nano variant (`yolov8n`) achieves real-time FPS even on Apple M-Series hardware via MPS.
- It is actively maintained by Ultralytics with regular bug fixes and improvements.

#### 4.2.3 Multi-Object Tracking Algorithm Review

The investigation examined three major tracking algorithms:

**SORT (Simple Online and Realtime Tracking):** Uses a Kalman filter for motion prediction and the Hungarian algorithm for detection-to-track assignment. Fast but loses tracks quickly due to occlusion, as it uses only bounding box position (no appearance features).

**DeepSORT:** Extends SORT by adding a deep appearance embedding (a small CNN that generates a 128-dimensional feature vector for each detected object). This appearance descriptor allows the tracker to re-identify an object even after it has been temporarily occluded or left the frame — a critical feature for reliable counting.

**ByteTrack:** A newer algorithm that associates *every* detection box (not just high-confidence ones) with existing tracks. It is natively integrated into YOLOv8 via `model.track()`. The investigation revealed that both DeepSORT and ByteTrack have been implemented in the project — DeepSORT for external tracking and ByteTrack via the native `tracker.py` — allowing comparison and flexibility.

**Conclusion:** DeepSORT was selected as the primary external tracker due to its superior re-identification capability, while the native ByteTrack integration was retained as a lower-latency alternative.

---

### 4.3 Data Collection Methods

The preliminary investigation used multiple data collection methods to gather information about user needs and system requirements:

#### 4.3.1 Literature Review
Academic papers, technical blog posts, and official library documentation were reviewed. Key references included the original YOLOv8 technical report by Ultralytics, the DeepSORT paper (Wojke et al., 2017), and the OpenCV documentation for video processing APIs.

#### 4.3.2 Informal Interviews
Informal discussions were held with three categories of potential users:
- A computer science student who had attempted a basic OpenCV motion detection project.
- A shop owner interested in foot traffic analysis.
- A college faculty member teaching computer vision concepts.

These interviews revealed the priority features: real-time visualization, ease of use without coding knowledge, and the ability to count people crossing a defined zone.

#### 4.3.3 Benchmark Testing
Early benchmark tests were run with a simple YOLOv8 detection script to establish baseline performance numbers on the target hardware (Apple M2 MacBook). Results showed ~54 FPS at `imgsz=640` using MPS, confirming that real-time performance was achievable.

#### 4.3.4 Competitive Analysis
Three commercial software tools were evaluated briefly: **Genetec Security Center**, **Milestone XProtect**, and **OpenVino's model zoo** applications. All were found to be either proprietary (first two) or requiring specialized hardware (OpenVino requiring Intel processors), confirming the gap in the market for an open-source, Apple Silicon-native solution.

---

### 4.4 Scope of the Project (Initial Definition)

Based on the preliminary investigation findings, the initial scope was defined as:

**Core Scope (Must Have):**
- YOLOv8-based real-time object detection on live video.
- DeepSORT-based multi-object tracking with persistent IDs.
- Web dashboard for live monitoring via browser.
- Entry/exit counting via virtual line.

**Extended Scope (Should Have, if time permits):**
- ONNX model export for edge deployment.
- Class filtering and confidence threshold adjustment.
- Frame-skipping and resolution controls.
- SQLite-based event logging.

**Out of Scope (Will Not Have in this version):**
- Multi-camera support.
- User authentication and access control.
- Cloud deployment and mobile app.

---

### 4.5 Initial Feasibility Analysis

The preliminary investigation included a quick feasibility check across three dimensions:

**Technical:** All required libraries (YOLOv8, DeepSORT, OpenCV, Flask) are freely available via `pip`. The hardware (Apple M2 MacBook) was confirmed via early benchmarks to sustain real-time performance. **Verdict: Feasible.**

**Economic:** No software licenses are required. The total additional cost of the project beyond the existing hardware is zero. **Verdict: Fully feasible.**

**Operational:** The web-based dashboard approach ensures that no special software needs to be installed by users — any browser-equipped device on the local network can access the system. **Verdict: Feasible.**

---

### 4.6 Risk Identification

The following risks were identified during preliminary investigation:

| Risk ID | Risk Description | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R-01 | DeepSORT appearance model too slow on CPU | Medium | High | Use ByteTrack as fallback; disable appearance model if needed |
| R-02 | MPS backend instability in early PyTorch versions | Medium | High | Pin to PyTorch 2.x; use CPU as fallback if MPS errors occur |
| R-03 | Flask development server cannot handle video streaming | Low | Medium | Use `threading=True` in Flask; migrate to Gunicorn if needed |
| R-04 | YOLOv8 API breaking changes across versions | Low | Medium | Pin Ultralytics version in `requirements.txt` |
| R-05 | Virtual line counting double-counts slow-moving objects | Medium | Medium | Use previous-position memory keyed on `track_id` |
| R-06 | Dashboard browser compatibility issues | Low | Low | Test on Chrome; use standard HTML5 and Fetch API only |

---

### 4.7 Summary

The preliminary investigation provided a strong, evidence-based justification for proceeding with the project. The study of existing systems confirmed that no suitable open-source, Apple-native alternative exists. The literature review validated the technology choices (YOLOv8 and DeepSORT). The data collection activities provided clear feature priorities. The initial feasibility analysis confirmed viability across all dimensions, and six project risks were identified and paired with mitigation strategies. The project was formally approved for full development following this investigation.

---

## SECTION 5: FEASIBILITY STUDY

### 5.1 Introduction

A feasibility study is a detailed, structured assessment of whether a proposed project can and should be built. It goes beyond the quick initial check performed during preliminary investigation to provide a thorough, documented evaluation across five standard dimensions: technical, economic, operational, schedule, and legal feasibility. This section presents the complete feasibility study conducted for the Real-Time Object Detection and Tracking System.

The purpose of the feasibility study is not merely to answer "can we build this?" but to answer "should we build this, given the constraints, costs, risks, and benefits involved?" A favorable feasibility study gives the project stakeholders the confidence to commit resources to full development.

---

### 5.2 Technical Feasibility

Technical feasibility assesses whether the required technology exists, is accessible, and is sufficient to meet the project's functional and non-functional requirements.

#### 5.2.1 Hardware Assessment

The primary development machine is an **Apple MacBook with an M-Series (Apple Silicon) processor**. This hardware provides:

| Resource | Specification | Adequacy for the Project |
|---|---|---|
| CPU | Apple M-Series (8-10 core ARM) | Adequate for preprocessing and Flask serving |
| GPU (MPS) | Apple Metal GPU (8-10 core) | Fully sufficient for YOLOv8n real-time inference |
| RAM | 8–16 GB unified memory | Sufficient; YOLOv8n model occupies ~6 MB in memory |
| Storage | 256 GB+ SSD | Sufficient; full project including model weights < 500 MB |
| Camera | Built-in FaceTime HD Camera | Adequate for demonstration; supports `cv2.VideoCapture(0)` |

The benchmark tests conducted during preliminary investigation confirmed that the hardware sustains **~54 FPS** at `imgsz=640` with MPS acceleration, which exceeds the 24 FPS real-time threshold by a comfortable margin.

**Verdict: Hardware is fully technically feasible.**

#### 5.2.2 Software and Library Assessment

All software components are open-source, mature, and actively maintained:

| Component | Version Used | Maturity | Support Status |
|---|---|---|---|
| Python | 3.11+ | Very High | Active LTS |
| Ultralytics YOLOv8 | 8.0.x | High | Actively maintained |
| deep-sort-realtime | 1.3.x | High | Stable |
| PyTorch | 2.x | Very High | Active, Apple MPS supported |
| OpenCV | 4.x | Very High | Long-term stable |
| Flask | 3.x | Very High | Active |
| NumPy | 1.x | Very High | Active LTS |

**Verdict: Software stack is fully technically feasible.**

#### 5.2.3 Key Technical Challenges and Solutions

**Challenge 1: Color format mismatch.**
OpenCV captures frames in BGR format, while YOLOv8 expects RGB input. The Ultralytics library handles this conversion internally, so no manual conversion is needed in the detection pipeline.

**Challenge 2: DeepSORT input format.**
DeepSORT expects bounding boxes in `[left, top, width, height]` format, while the detector outputs `[x1, y1, x2, y2]`. A format conversion step is implemented in `tracker.py`.

**Challenge 3: Thread safety for Flask video streaming.**
Flask's development server uses a single thread. Streaming video as multipart HTTP responses requires careful use of Python generators and the `Response(generate(), mimetype='multipart/x-mixed-replace')` pattern. This was studied and implemented successfully.

**Overall Technical Feasibility Verdict: FEASIBLE** ✅

---

### 5.3 Economic Feasibility

Economic feasibility evaluates whether the project is financially justified — specifically, whether the benefits it delivers are worth the costs it incurs.

#### 5.3.1 Development Cost Analysis

| Cost Category | Item | Cost (INR) |
|---|---|---|
| Hardware | Apple MacBook (pre-owned) | ₹0 (already owned) |
| Software | Python, YOLOv8, OpenCV, Flask, DeepSORT | ₹0 (open-source) |
| Cloud Services | None required | ₹0 |
| Dataset | COCO (pre-trained weights included) | ₹0 |
| Development Time | ~200 hours (student effort) | Academic context (no monetary cost) |
| **Total Direct Cost** | | **₹0** |

#### 5.3.2 Comparison with Commercial Alternatives

| Solution | Approximate Cost |
|---|---|
| Genetec Security Center (10-camera license) | ₹4,00,000 – ₹8,00,000 |
| Milestone XProtect Corporate (10-camera) | ₹3,00,000 – ₹6,00,000 |
| Custom Azure Video Analyzer (monthly) | ₹15,000 – ₹50,000/month |
| **This Project (open-source)** | **₹0** |

#### 5.3.3 Cost-Benefit Analysis

**Benefits Delivered:**
- Real-time object detection and classification (80 classes).
- Multi-object tracking with persistent IDs.
- Automated people counting (eliminates manual counting labor).
- Web-based dashboard accessible from any device.
- Edge-deployable ONNX export path.
- Full source code with no vendor lock-in.

**Estimated Annual Benefit (for a small retail organization):**
- Automated foot traffic counting eliminates need for manual counts: savings of ~₹50,000/year in labor.
- Improved security alerting reduces security staffing needs: savings of ~₹1,00,000/year.
- Total estimated annual benefit: **₹1,50,000+** for a 3-camera deployment.

**Return on Investment:** Since direct cost is ₹0, the ROI is effectively infinite.

**Overall Economic Feasibility Verdict: HIGHLY FEASIBLE** ✅

---

### 5.4 Operational Feasibility

Operational feasibility assesses whether the organization (or user base) has the ability to effectively use and operate the system once it is deployed.

#### 5.4.1 User Interface Assessment

The system's primary interface is a web browser-based dashboard. This choice is operationally significant because:
- No specialized software needs to be installed on user machines.
- The interface is accessible from any device with a modern browser (laptop, tablet, phone on local network).
- The dashboard uses large, color-coded telemetry metrics and clearly labeled controls, minimizing the learning curve.

User Acceptance Testing (documented in Section 16) confirmed that three untrained users completed all core dashboard tasks within 75 seconds on average and rated usability at 4.3/5.

#### 5.4.2 Training Requirements

| User Role | Training Required |
|---|---|
| End User (monitor dashboard) | < 15 minutes familiarization |
| Administrator (change video source, configure settings) | < 1 hour with user manual |
| Developer (modify source code) | Python and OpenCV knowledge required |

#### 5.4.3 Organizational Impact Assessment

| Impact Area | Assessment |
|---|---|
| Staff Workflow | Minimal disruption; dashboard supplements rather than replaces human judgment |
| Infrastructure | Requires one always-on machine running the Python server |
| Maintenance | Python virtual environment and dependency management; monthly updates recommended |
| Data Privacy | System operates on localhost; no data transmitted externally by default |

**Overall Operational Feasibility Verdict: FEASIBLE** ✅

---

### 5.5 Schedule Feasibility

Schedule feasibility evaluates whether the project can be completed within the available time frame.

#### 5.5.1 Available Timeline

The project was allocated one academic semester (approximately 16 weeks) for design, development, testing, and documentation.

#### 5.5.2 Actual Development Timeline

| Phase | Weeks | Activities |
|---|---|---|
| Preliminary Investigation | 1–2 | Literature review, tool evaluation, scope definition |
| System Analysis & Design | 3–4 | Requirements, architecture design, UML diagrams |
| Environment Setup | 5 | Python venv, dependency installation, hardware testing |
| Core Detection Module | 6–7 | `detector.py`, `single_inference.py`, unit testing |
| Tracking Integration | 8–9 | `tracker.py`, DeepSORT integration, `test_tracking.py` |
| Web Dashboard | 10–11 | Flask backend, HTML/JS frontend, live streaming |
| Line Crossing & Analytics | 12 | Entry/exit logic, telemetry, SQLite logging |
| Testing | 13–14 | All test suites (unit, integration, performance, UAT) |
| Documentation & Report | 15–16 | Full report writing, diagrams, bibliography |

**Verdict:** The project was completed within the 16-week semester timeline. All milestones were met on schedule.

**Overall Schedule Feasibility Verdict: FEASIBLE** ✅

---

### 5.6 Legal Feasibility

Legal feasibility evaluates whether the project complies with applicable laws, regulations, and ethical guidelines.

#### 5.6.1 Intellectual Property and Licensing

| Component | License | Commercial Use Allowed |
|---|---|---|
| Python | PSF License | Yes |
| Ultralytics YOLOv8 | AGPL-3.0 | Yes (with source sharing obligation) |
| deep-sort-realtime | MIT License | Yes |
| PyTorch | BSD License | Yes |
| OpenCV | Apache 2.0 | Yes |
| Flask | BSD License | Yes |

All components used in this project are licensed under open-source licenses that permit free use for academic and non-commercial purposes. The AGPL-3.0 license of Ultralytics YOLOv8 requires that any modifications be shared under the same license if the software is distributed as a service, but this is not applicable in the academic context of this project.

#### 5.6.2 Privacy and Data Protection Compliance

Video surveillance is subject to privacy regulations in many jurisdictions, including India's **Personal Data Protection Bill (2023)** and the European Union's **GDPR (General Data Protection Regulation)**.

Key compliance considerations:
- **Consent:** In academic settings, users in the camera's field of view should be informed that they are being recorded for research purposes.
- **Data Retention:** The system does not by default store raw video footage; only event counts are logged to SQLite.
- **Access Control:** The dashboard is limited to localhost by default, preventing unauthorized remote access.
- **Biometrics:** The system does not perform facial recognition or any biometric identification. It tracks objects by position and appearance similarity, not by identity.

**Overall Legal Feasibility Verdict: FEASIBLE (with appropriate usage disclosures)** ✅

---

### 5.7 Risk Analysis

A comprehensive risk analysis was conducted to identify, assess, and plan mitigations for all significant project risks.

| Risk | Likelihood | Impact | Severity | Mitigation Strategy |
|---|---|---|---|---|
| MPS backend instability | Medium | High | High | CPU fallback implemented in detector.py |
| DeepSORT tracking loss in crowds | Medium | Medium | Medium | `n_init=3` and `max_age=30` tuning |
| Flask streaming bottleneck | Low | Medium | Low | Generator-based MJPEG streaming used |
| Dependency version conflict | Low | High | Medium | Full `requirements.txt` with pinned versions |
| ONNX export incompatibility | Low | Low | Low | Opset 12 chosen for maximum compatibility |
| Double-counting at virtual line | Medium | High | High | Previous-position memory per track_id |

---

### 5.8 Summary

The feasibility study has evaluated the project across five critical dimensions and returned a favorable verdict on all five:

| Dimension | Verdict |
|---|---|
| Technical Feasibility | ✅ Fully Feasible |
| Economic Feasibility | ✅ Highly Feasible (zero cost) |
| Operational Feasibility | ✅ Feasible (confirmed by UAT) |
| Schedule Feasibility | ✅ Feasible (completed on time) |
| Legal Feasibility | ✅ Feasible (open-source, no biometrics) |

This comprehensive feasibility study provides strong justification for the project and documents the careful analysis that preceded all development work. The risk analysis ensures that potential issues were anticipated and mitigated before they could affect the project timeline or output quality.

---
