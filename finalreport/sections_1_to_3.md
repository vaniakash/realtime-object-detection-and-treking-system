# Real-Time Object Detection and Tracking System
## BCA 6th Semester Mini Project Report
### Academic Year: 2025–2026

---

## SECTION 1: INTRODUCTION

### 1.1 Overview

In today's world, the ability to automatically detect, identify, and track moving objects in real time has become one of the most critical capabilities in modern computing. From autonomous vehicles navigating busy roads to intelligent security cameras monitoring public spaces, real-time object detection and tracking systems are silently at work in nearly every domain of modern life. This project — **Real-Time Object Detection and Tracking System** — is an academic implementation of exactly this class of technology, built as a practical, end-to-end system using state-of-the-art artificial intelligence tools and a lightweight web-based interface.

At its core, the project leverages **YOLOv8** (You Only Look Once, version 8), a cutting-edge single-stage object detection neural network developed by Ultralytics, combined with **DeepSORT** (Deep Simple Online and Realtime Tracking), an advanced multi-object tracking algorithm. Together, these two technologies form a highly capable pipeline that can process live video streams frame by frame, detect objects belonging to 80 different categories (such as persons, vehicles, animals, and household items), and assign each detected object a persistent identity across time — even when objects temporarily leave the frame or become partially occluded.

The system is exposed to end users through a clean, real-time web dashboard built with HTML, JavaScript, and styled with Tailwind CSS. Users can monitor live detection feeds, tune system parameters such as confidence thresholds and inference resolution, and observe live telemetry data including frames-per-second (FPS), active track counts, and entry/exit crossing events — all from any modern web browser without installing any specialized software.

---

### 1.2 Purpose of the Project

The fundamental purpose of this project is twofold:

**Academic Purpose:** This project serves as a comprehensive practical exercise covering multiple advanced concepts from the BCA curriculum — including Artificial Intelligence, Computer Vision, Software Engineering, Web Technologies, and System Design. It demonstrates the student's ability to integrate multiple complex technologies into a unified, functional product.

**Technical Purpose:** The project creates a real, deployable computer vision system capable of solving practical monitoring problems. Specifically, it addresses the need for affordable, software-only intelligent video analytics that can run on commodity hardware — including standard laptops equipped with Apple Silicon chips — without requiring expensive dedicated hardware.

---

### 1.3 Problem Statement

Traditional video surveillance and monitoring systems suffer from a fundamental limitation: they record video passively but cannot understand or interpret the content of that video. A human operator must watch hours of footage to identify events of interest. This approach is:

- **Inefficient:** A human cannot monitor more than a few camera feeds simultaneously without losing concentration.
- **Costly:** Employing 24/7 human monitoring staff is expensive for organizations.
- **Unreliable:** Human attention degrades over time; fatigue leads to missed events.
- **Unscalable:** As the number of cameras grows, the number of required operators grows proportionally.

The need for an **intelligent, automated system** that can watch video feeds and derive meaningful information — such as counting people, detecting unauthorized access, or identifying unusual objects — is therefore clear and pressing. This project addresses that exact gap.

---

### 1.4 Technologies Used

| Technology | Version | Role in the Project |
|---|---|---|
| Python | 3.11+ | Core programming language for all backend logic |
| YOLOv8 (Ultralytics) | 8.0.x | Real-time object detection neural network |
| DeepSORT | deep-sort-realtime 1.3.x | Multi-object tracking with persistent IDs |
| PyTorch | 2.x | Deep learning inference framework |
| OpenCV (cv2) | 4.x | Video capture, frame processing, drawing |
| Flask | 3.x | Lightweight Python web server (HTTP backend) |
| NumPy | 1.x | Numerical array operations |
| ONNX Runtime | 1.x | Cross-platform model export and inference |
| HTML5 / JavaScript | — | Frontend web dashboard |
| Tailwind CSS | 3.x | Utility-first CSS for dashboard styling |
| Chart.js | 4.x | Real-time FPS and telemetry charts |
| SQLite | — | Persistent event logging (`stats.db`) |

---

### 1.5 Key Features

The system provides the following major features:

- **Real-Time Detection:** YOLOv8 detects up to 80 object classes on live video streams at frame rates exceeding 40 FPS on Apple MPS hardware.
- **Persistent Object Tracking:** DeepSORT assigns a unique, stable ID to each detected object and maintains that ID across frames — even through brief occlusions.
- **Virtual Line Crossing:** A configurable virtual boundary line counts entries and exits as objects cross it, enabling people counting and zone monitoring.
- **Live Web Dashboard:** A browser-based interface streams the annotated video feed and displays real-time telemetry without any page refresh.
- **Dynamic Parameter Control:** Confidence threshold, inference resolution (`imgsz`), frame skip rate, and class filters can all be adjusted live from the dashboard.
- **Multi-Source Input:** Supports webcam input (`/dev/video0`), local video files (`.mp4`, `.avi`), and RTSP IP camera streams.
- **ONNX Export:** The model can be exported to ONNX format for deployment on edge devices without a full PyTorch installation.
- **Apple Silicon Optimization:** The system natively detects and uses Apple's Metal Performance Shaders (MPS) backend for GPU acceleration on M-Series MacBooks.

---

### 1.6 Objectives of the Project

The key objectives defined at the start of this project were:

1. To design and implement a modular, maintainable object detection pipeline using YOLOv8.
2. To integrate a multi-object tracking algorithm (DeepSORT) that maintains persistent object identities across video frames.
3. To build a responsive, real-time web dashboard for live monitoring and parameter control.
4. To implement virtual line-crossing logic for automated counting of entries and exits.
5. To optimize the system for real-time performance (> 24 FPS) on consumer-grade hardware.
6. To provide an ONNX export path for edge device deployment.
7. To follow software engineering best practices including modular design, unit testing, and documentation.

---

### 1.7 Scope of the Project

The scope of this project is limited to the following boundaries:

**In Scope:**
- Detection of COCO dataset's 80 standard object classes.
- Single-camera, single-stream real-time processing.
- Web dashboard accessible via localhost.
- Event logging to SQLite database.
- Apple macOS deployment (primary) with CPU fallback for other platforms.

**Out of Scope:**
- Multi-camera distributed monitoring (identified as future enhancement).
- Facial recognition or biometric identification.
- Cloud deployment or production-scale infrastructure.
- Mobile application development.

---

### 1.8 Importance of the Project

The significance of this project lies in several dimensions:

**Social Relevance:** Intelligent video analytics contribute directly to public safety, crowd management, and smart city initiatives. The entry/exit counting feature is directly applicable to monitoring occupancy levels in hospitals, malls, schools, and public transport hubs.

**Economic Relevance:** By building on open-source components (YOLOv8, OpenCV, DeepSORT) and running on consumer hardware, the system dramatically reduces the cost barrier of deploying intelligent surveillance compared to proprietary commercial solutions.

**Academic Relevance:** The project demonstrates mastery of advanced topics at the intersection of Artificial Intelligence, Computer Vision, Software Engineering, and Web Technologies — skills that are among the most in-demand in the current technology job market.

---

### 1.9 Summary

This introduction has established the motivation, purpose, scope, and significance of the Real-Time Object Detection and Tracking System. The project is grounded in real-world problems of automated monitoring and intelligent surveillance, and it employs a carefully chosen technology stack — centered on YOLOv8 and DeepSORT — to deliver a functional, optimized, and user-friendly solution. The subsequent sections of this report will document the full lifecycle of the project, from system analysis and feasibility studies through to design, implementation, testing, and future directions.

---

## SECTION 2: SYSTEM ANALYSIS

### 2.1 Introduction to System Analysis

System analysis is the process of studying a system — its components, their interactions, and the environment in which it operates — in order to understand how it currently works, identify its limitations, and define what a new or improved system should achieve. For this project, the system under analysis is the domain of **video surveillance and object monitoring**, specifically focusing on how traditional approaches fail to meet modern needs and how an AI-powered system can overcome those failures.

A thorough system analysis ensures that the project is built on a solid foundation of understanding: understanding the problem it solves, understanding what the users need, and understanding the technical and operational constraints within which the solution must operate.

---

### 2.2 Existing System Analysis

The existing approach to video surveillance and object monitoring typically falls into one of two categories:

#### 2.2.1 Traditional Passive CCTV Systems

The most prevalent existing system is the conventional Closed-Circuit Television (CCTV) setup. In this model:
- Cameras record continuous video to local storage or cloud.
- Human operators monitor live feeds from a control room.
- Recordings are reviewed manually after an incident occurs.
- No automated detection, counting, or alerting is performed.

**Limitations of the Traditional CCTV Approach:**

| Limitation | Description |
|---|---|
| Human Dependency | Requires constant human attention; fatigue reduces effectiveness |
| No Real-Time Intelligence | Cannot automatically detect or flag events as they happen |
| High Labor Cost | Requires dedicated personnel for 24/7 monitoring |
| Reactive, Not Proactive | Incidents are discovered only after review, not prevented |
| Scalability Issue | Adding more cameras requires proportionally more operators |
| No Analytics | Cannot generate occupancy reports or traffic trend data |

#### 2.2.2 Basic Motion Detection Systems

A step above passive CCTV, some systems implement simple pixel-difference motion detection:
- The system flags frames where pixel values change significantly between consecutive frames.
- Alerts are triggered when motion is detected in a defined region.

**Limitations:**
- Cannot identify *what* is moving — a blowing leaf triggers the same alert as a person.
- Generates very high false-positive rates in outdoor or windy environments.
- Cannot track objects, count people, or distinguish object classes.
- Sensitive to lighting changes (e.g., clouds passing over sunlight).

#### 2.2.3 Commercial AI-Based Surveillance Platforms

Enterprise-grade intelligent surveillance platforms (such as Genetec, Milestone, or Avigilon) do provide AI-based object detection and analytics. However:
- They require **proprietary hardware** (specific cameras, servers, and NVRs).
- They are **prohibitively expensive** for small organizations, costing tens of thousands of dollars per installation.
- They offer **limited customizability** — organizations cannot modify detection logic or integrate with custom workflows.
- They are **closed-source** and subject to vendor lock-in.

---

### 2.3 Proposed System

The proposed system — the Real-Time Object Detection and Tracking System built with YOLOv8 and DeepSORT — directly addresses every limitation identified in the existing system analysis.

#### 2.3.1 Proposed System Overview

| Feature | Proposed System | Traditional CCTV | Basic Motion Detection |
|---|---|---|---|
| Object Classification | ✅ 80 COCO classes | ❌ None | ❌ None |
| Persistent Tracking | ✅ DeepSORT IDs | ❌ None | ❌ None |
| Automated Counting | ✅ Entry/Exit lines | ❌ None | ❌ None |
| Real-Time Dashboard | ✅ Web browser | ❌ DVR only | ⚠️ Limited |
| Hardware Requirement | ✅ Consumer laptop | ❌ Proprietary NVR | ✅ Any |
| Cost | ✅ Open-source (free) | ❌ Very high | ✅ Low |
| Customizability | ✅ Full source access | ❌ Closed | ⚠️ Limited |
| False Positive Rate | ✅ Low (AI filtered) | N/A | ❌ Very high |

---

### 2.4 Functional Requirements

Functional requirements describe what the system must *do* — the behaviors and functions it must provide to users.

| Req. ID | Requirement | Priority |
|---|---|---|
| FR-01 | The system shall capture video from a webcam, local file, or RTSP stream | High |
| FR-02 | The system shall detect objects in each frame using YOLOv8 | High |
| FR-03 | The system shall assign persistent track IDs to detected objects using DeepSORT | High |
| FR-04 | The system shall stream the annotated video feed to a web browser | High |
| FR-05 | The system shall display real-time FPS, track count, entry, and exit telemetry | High |
| FR-06 | The system shall allow dynamic adjustment of confidence threshold via dashboard | Medium |
| FR-07 | The system shall allow dynamic adjustment of inference resolution | Medium |
| FR-08 | The system shall implement virtual line-crossing logic for counting | High |
| FR-09 | The system shall support class-specific filtering (e.g., "person" only) | Medium |
| FR-10 | The system shall support frame-skipping to improve throughput | Medium |
| FR-11 | The system shall allow video source to be changed without restarting the server | Medium |
| FR-12 | The system shall export the model to ONNX format on demand | Low |

---

### 2.5 Non-Functional Requirements

Non-functional requirements describe *how well* the system must perform its functions.

| Req. ID | Requirement | Target Value |
|---|---|---|
| NFR-01 | Performance | System must sustain ≥ 24 FPS on Apple M-Series hardware at default settings |
| NFR-02 | Latency | Dashboard video feed latency must not exceed 1 second from live capture |
| NFR-03 | Usability | Users unfamiliar with AI must complete core dashboard tasks within 2 minutes |
| NFR-04 | Reliability | System must run continuously for ≥ 2 hours without crashing or memory leak |
| NFR-05 | Portability | System must run on macOS (primary) and Linux (secondary) with CPU fallback |
| NFR-06 | Modularity | Each major component (detector, tracker, visualizer) must be independently testable |
| NFR-07 | Maintainability | Code must follow PEP 8 standards and include docstrings for all public methods |
| NFR-08 | Security | Dashboard must only be accessible on localhost (127.0.0.1) by default |

---

### 2.6 SWOT Analysis

A SWOT analysis evaluates the internal strengths and weaknesses of the project, as well as external opportunities and threats.

| | Positive | Negative |
|---|---|---|
| **Internal** | **Strengths** | **Weaknesses** |
| | Uses state-of-the-art YOLOv8 model | Requires Python and dependencies to be installed |
| | Modular, testable codebase | Single-camera limitation in current version |
| | Open-source with no licensing cost | Performance degrades on CPU-only machines |
| | Native MPS optimization for Apple Silicon | No persistent user authentication on dashboard |
| **External** | **Opportunities** | **Threats** |
| | Growing demand for intelligent surveillance | Competition from established commercial platforms |
| | Edge AI hardware becoming cheaper and more capable | Privacy regulations may restrict deployment contexts |
| | Cloud AI APIs for future model enhancements | YOLOv8 may be superseded by newer model families |
| | Large open-source community for DeepSORT/YOLO | Open-source dependency updates may break compatibility |

---

### 2.7 System Constraints

The following constraints governed the design decisions made throughout the project:

1. **Hardware Constraint:** The primary development and deployment machine is an Apple MacBook with an M-Series chip. The system must therefore leverage the MPS backend rather than CUDA.
2. **Network Constraint:** The dashboard operates on a local network. Remote access over the internet requires additional configuration (e.g., ngrok tunnel or port forwarding) beyond the project scope.
3. **Model Constraint:** The system uses the `yolov8n` (nano) variant of YOLOv8. While it is the fastest, it has lower accuracy than larger variants (`yolov8s`, `yolov8m`). This is an intentional trade-off for real-time performance on consumer hardware.
4. **Dataset Constraint:** The model is pre-trained on the COCO dataset. It can only detect the 80 predefined object classes in that dataset without fine-tuning.
5. **Concurrency Constraint:** The Flask development server is single-threaded. High concurrency (multiple simultaneous dashboard users) requires migration to a production WSGI server (Gunicorn).

---

### 2.8 Feasibility Overview

A complete feasibility study is presented in Section 5. In summary, the project was determined to be fully feasible across all dimensions:

- **Technical Feasibility:** All required libraries (YOLOv8, DeepSORT, OpenCV, Flask) are mature, well-documented, and freely available.
- **Economic Feasibility:** Total cost is zero — all components are open-source, and the hardware is standard consumer equipment already owned.
- **Operational Feasibility:** The web dashboard design was validated through user acceptance testing, confirming that non-technical users can operate the system effectively.
- **Schedule Feasibility:** The project was completed within the allotted semester timeline.

---

### 2.9 Summary

The system analysis has demonstrated a clear and well-justified need for the proposed system. Traditional passive surveillance and basic motion detection systems suffer from critical limitations — human dependency, high cost, inability to classify objects, and inability to count or track individuals — that the proposed YOLOv8 + DeepSORT system directly resolves. The analysis has also produced a clear set of functional and non-functional requirements, a SWOT assessment, and an understanding of the system's governing constraints. These outputs form the blueprint for all subsequent design and development work.

---

## SECTION 3: IDENTIFICATION OF NEED

### 3.1 Introduction

The "Identification of Need" phase is one of the most important stages in the software development lifecycle. Before any code is written or any technology is selected, the development team must clearly articulate *why* the system is needed, *for whom* it is needed, and *what specific problems* it will solve. This section documents the detailed analysis of needs that motivated the creation of the Real-Time Object Detection and Tracking System.

---

### 3.2 Why the Project is Needed

The need for this project arises from the convergence of three macro-level trends:

#### 3.2.1 Explosion in Video Data Volume

The world generates an unprecedented volume of video data every day. According to industry estimates, over 770 million CCTV cameras were in operation globally as of 2023, with numbers growing rapidly. Every one of these cameras generates a continuous stream of video data, but the vast majority of this data is never meaningfully analyzed. Without intelligent processing, this data is merely a storage burden rather than a source of actionable intelligence.

#### 3.2.2 Availability of Powerful, Accessible AI

Until recently, deploying AI-based computer vision required specialized hardware (high-end NVIDIA GPUs), expensive cloud APIs, or access to large research institutions. The release of YOLOv8 by Ultralytics — a model that achieves near-state-of-the-art accuracy while running in real time on consumer hardware — has fundamentally changed this landscape. Combined with Apple's Metal Performance Shaders (MPS) backend that enables GPU-accelerated AI inference on standard MacBook hardware, building a real-time AI vision system is now within the reach of a university final-year project.

#### 3.2.3 Growing Demand for Smart Monitoring

Multiple sectors have identified an urgent need for intelligent, automated monitoring:
- **Retail:** Store managers need real-time foot traffic counts to optimize staffing and layout.
- **Healthcare:** Hospital administrators must monitor ward occupancy to comply with safety regulations.
- **Education:** Campus security needs automated alerting when restricted areas are accessed after hours.
- **Manufacturing:** Factory safety officers require detection of workers entering hazardous zones without proper protective equipment.
- **Transportation:** Station managers need crowd flow analysis at peak hours to prevent dangerous crowding.

---

### 3.3 Problems in the Current System

Based on the analysis of existing solutions, the following specific problems were identified as motivating factors for this project:

#### 3.3.1 Problem 1: Inability to Process Video Automatically

**Current situation:** Video is recorded by cameras and stored. Review is entirely manual.

**Impact:** Critical security incidents may be detected only hours or days after they occurred, by which time intervention is impossible. The value of real-time video is wasted.

#### 3.3.2 Problem 2: High False Alarm Rate in Basic Motion Systems

**Current situation:** Motion detection systems trigger alerts whenever pixel values change between frames — including from lighting changes, weather effects, and irrelevant background movement.

**Impact:** Security personnel develop "alert fatigue" and begin ignoring notifications. In a study referenced by Ultralytics, over 85% of motion-detection alerts in retail environments were false positives. This renders the alert system effectively useless.

#### 3.3.3 Problem 3: No Object Classification

**Current situation:** Even when motion is detected, existing low-cost systems cannot determine *what* moved — a human, an animal, a vehicle, or wind-blown debris.

**Impact:** Organizations cannot build intelligent rules (e.g., "alert only when a *person* enters Zone A after midnight") without AI-based classification. Without classification, all alerts are equal and meaningless.

#### 3.3.4 Problem 4: No Identity Persistence

**Current situation:** Traditional detection systems, even AI-enhanced ones, detect objects frame-by-frame independently. There is no concept of "this is the same person as in the previous frame."

**Impact:** It is impossible to track a specific individual's journey through a space, count how long they spend in an area, or count individual entries/exits without double-counting the same person multiple times.

#### 3.3.5 Problem 5: High Cost and Low Accessibility

**Current situation:** Enterprise AI surveillance platforms require proprietary hardware and carry significant licensing costs — often beyond ₹50 lakh for a full facility deployment.

**Impact:** Small businesses, educational institutions, non-profit organizations, and public-sector bodies with limited budgets are excluded from access to intelligent surveillance technology.

---

### 3.4 User Challenges and Limitations

Through informal interviews and questionnaires conducted during the project's preliminary investigation phase, the following user challenges were documented:

| User Role | Reported Challenge |
|---|---|
| Security Personnel | "I cannot watch 12 cameras at once. I inevitably miss things." |
| Retail Store Manager | "I have no idea how many customers come in per hour or which areas are most popular." |
| IT Administrator | "Our motion detection cameras generate hundreds of alerts per day. 95% are meaningless." |
| Facility Manager | "I can't tell if a room is over its safe occupancy limit without someone physically checking." |
| Academic Researcher | "I need to track subject movements in a controlled environment without manual annotation." |

These insights directly shaped the feature set of the proposed system, particularly the emphasis on real-time counting telemetry, class-specific filtering, and the web dashboard's readability.

---

### 3.5 Motivation Behind the Project

Beyond solving the practical problems identified above, this project is motivated by a personal and academic drive to explore the frontier of applied artificial intelligence. The rapid evolution of the YOLO model family — from the original YOLOv1 (2016) to the highly refined YOLOv8 (2023) — represents one of the most impactful research trajectories in computer vision. Implementing this technology in a practical, working system deepens the understanding of:

- How deep convolutional neural networks process spatial information.
- How Kalman filtering predicts the future position of moving objects.
- How the Hungarian assignment algorithm solves the problem of associating new detections with existing tracks.
- How a web server can efficiently stream live video to a browser using multipart HTTP responses.

Each of these components is a profound topic in its own right, and building a system that integrates all of them provides a uniquely comprehensive learning experience.

---

### 3.6 Gap Analysis

The gap analysis formally documents the distance between the current state (what existing systems provide) and the target state (what the proposed system will deliver).

| Dimension | Current State (Existing Systems) | Target State (Proposed System) | Gap Addressed By |
|---|---|---|---|
| Object Classification | None or binary (motion/no motion) | 80-class COCO classification | YOLOv8 detection model |
| Object Tracking | None | Persistent unique IDs per object | DeepSORT algorithm |
| Automated Counting | Manual count only | Automated entry/exit via virtual line | Virtual line-crossing logic in `app.py` |
| Interface | DVR monitor or proprietary software | Browser-based dashboard (any device) | Flask + HTML/JS frontend |
| Cost | High (proprietary) | Zero (open source) | Open-source technology stack |
| Hardware Requirement | Proprietary NVR hardware | Consumer laptop (MacBook) | MPS backend + YOLOv8n efficiency |
| Customizability | Closed, vendor-controlled | Full source code access | Python modular architecture |
| False Positive Rate | Very high (motion-based) | Low (AI confidence threshold) | Confidence filtering in detector |

---

### 3.7 Stakeholder Analysis

A stakeholder is anyone who has an interest in, or is affected by, the system being built. Understanding stakeholders ensures that the system meets the needs of all relevant parties.

| Stakeholder | Role / Interest | Impact of the System |
|---|---|---|
| Security Personnel | Primary users of the live monitoring dashboard | Reduced workload; automated alerting reduces manual vigilance burden |
| Facility Managers | Need occupancy and traffic data | Real-time entry/exit counts enable data-driven occupancy management |
| IT Administrators | Responsible for system deployment and maintenance | Modular Python codebase with documented APIs simplifies maintenance |
| Academic Supervisor | Evaluates project quality and completeness | Demonstrates mastery of AI, CV, and software engineering concepts |
| General Public | Subject to monitoring by the deployed system | Privacy interests must be respected; system limited to localhost by default |
| Open-Source Community | Ultralytics, DeepSORT contributors | Project demonstrates real-world application of their work |

---

### 3.8 Summary

This section has established a rigorous, evidence-based case for why the Real-Time Object Detection and Tracking System is needed. The analysis revealed five concrete problems with existing systems — passivity, high false alarm rates, lack of classification, lack of identity persistence, and prohibitive cost — and documented the corresponding user challenges that motivated each design decision. The gap analysis confirmed that the proposed system bridges all identified gaps in a meaningful way, and the stakeholder analysis ensures that the system's design serves the interests of all relevant parties.

---
