# Real-Time Object Detection and Tracking System
## BCA 6th Semester — Project Report
### Sections 6 & 7

---

## SECTION 6: PROJECT PLANNING

### 6.1 Introduction to Project Planning

Project planning is the backbone of any successful software development effort. It is the process of defining what needs to be done, how it will be done, by whom, and by when. Without a solid plan, even the most technically skilled development team can produce a chaotic, delayed, or incomplete product. For this project — the Real-Time Object Detection and Tracking System — a systematic planning process was conducted before any code was written, ensuring that every development decision was intentional and every effort was directed toward the stated objectives.

Project planning in software engineering encompasses several interrelated activities: defining the project scope and objectives, breaking the work into manageable tasks, assigning responsibilities, estimating effort and duration, identifying risks, and establishing quality benchmarks. Each of these activities was performed for this project, and the outputs are documented in this section.

The planning process followed the **Project Management Body of Knowledge (PMBOK)** framework as a reference, adapted to the scale and academic context of a semester-long university project.

---

### 6.2 Objectives of Planning

The specific objectives of the planning phase for this project were:

1. **Define the project boundaries** — Establish what is in scope and what is explicitly excluded from the project.
2. **Break work into deliverables** — Decompose the project into concrete tasks with verifiable completion criteria.
3. **Sequence activities logically** — Ensure that tasks with dependencies (e.g., the tracker cannot be integrated before the detector is working) are ordered correctly.
4. **Estimate realistic timelines** — Allocate sufficient time to each task, including buffer for debugging and unexpected complexity.
5. **Identify and mitigate risks** — Anticipate technical, resource, and schedule risks before they become problems.
6. **Define quality standards** — Establish what "done" means for each deliverable, preventing scope creep and rework.
7. **Establish a monitoring mechanism** — Define how progress will be tracked and reported throughout the project.

---

### 6.3 Development Methodology

The development methodology defines the process framework used to build the software. After evaluating several models, the **Iterative Waterfall Model** was selected for this project.

#### 6.3.1 Why Iterative Waterfall?

The classic Waterfall model progresses linearly through phases: Requirements → Design → Implementation → Testing → Deployment. While structured and predictable, it is inflexible — once a phase is complete, revisiting it is costly.

The **Iterative Waterfall** (also called the Semi-Agile model) addresses this by allowing controlled iteration within phases. Each major system module (detector, tracker, Flask backend, dashboard) goes through its own mini-cycle of design → implement → test before being integrated with other modules.

**Reasons for choosing this model for this project:**

| Criterion | Justification |
|---|---|
| Clear requirements | Core requirements were well-understood from the start (detect, track, count, display) |
| Module independence | Each module (detector, tracker, visualizer) could be designed and tested independently |
| Academic timeline | A fixed 16-week semester imposed structure similar to Waterfall phases |
| Solo developer | Agile's sprint ceremonies (standups, retrospectives) add overhead without a team |
| Risk management | Iterative testing within each module caught bugs early without full Agile overhead |

#### 6.3.2 Development Model Phases

| Phase | Activities | Output |
|---|---|---|
| Requirements | Interviews, literature review, problem definition | Requirements specification |
| System Design | Architecture, UML diagrams, DB schema, UI wireframe | Design documents |
| Module Implementation | Coding each module with inline testing | Source code files |
| Module Testing | Unit and integration tests for each module | Test result reports |
| System Integration | Combining all modules into one running application | Integrated application |
| System Testing | End-to-end functional and performance testing | Testing report |
| Documentation | Report writing, README, docstrings | Final project report |

---

### 6.4 Work Breakdown Structure (WBS)

The Work Breakdown Structure decomposes the entire project into manageable work packages. Each item at the lowest level represents a concrete, assignable task with a clear deliverable.

```
Real-Time Object Detection & Tracking System [ROOT]
│
├── WP1: Investigation & Analysis
│   ├── WP1.1 Literature Review (YOLO, DeepSORT papers)
│   ├── WP1.2 Existing System Study
│   ├── WP1.3 User Needs Interviews
│   ├── WP1.4 Competitive Tool Analysis
│   └── WP1.5 Feasibility Study (Technical, Economic, Operational)
│
├── WP2: System Design
│   ├── WP2.1 High-Level Architecture Design
│   ├── WP2.2 UML Diagrams (Use Case, Class, Sequence, Activity)
│   ├── WP2.3 DFD (Context, Level-0, Level-1)
│   ├── WP2.4 Database Schema Design
│   └── WP2.5 UI/UX Wireframe Design
│
├── WP3: Environment Setup
│   ├── WP3.1 Python Virtual Environment Creation
│   ├── WP3.2 Dependency Installation & Verification
│   └── WP3.3 Project Folder Structure Setup
│
├── WP4: Core Detection Module
│   ├── WP4.1 ObjectDetector Class (detector.py)
│   ├── WP4.2 Visualizer Module (visualizer.py)
│   └── WP4.3 Unit Test (single_inference.py)
│
├── WP5: Tracking Module
│   ├── WP5.1 ObjectTracker Class (tracker.py)
│   ├── WP5.2 DeepSORT Integration
│   ├── WP5.3 Pipeline Integration Test (test_pipeline.py)
│   └── WP5.4 Full Tracking Test (test_tracking.py)
│
├── WP6: Flask Web Backend
│   ├── WP6.1 MJPEG Video Streaming Endpoint
│   ├── WP6.2 REST API (stats, config, reset)
│   ├── WP6.3 Virtual Line Crossing Logic
│   └── WP6.4 SQLite Event Logging
│
├── WP7: Web Dashboard Frontend
│   ├── WP7.1 HTML Layout (index.html)
│   ├── WP7.2 JavaScript Telemetry Polling (main.js)
│   ├── WP7.3 Chart.js Real-Time FPS Graph
│   └── WP7.4 Control Panel (forms, buttons)
│
├── WP8: Advanced Features
│   ├── WP8.1 ONNX Model Export Script
│   ├── WP8.2 Frame-Skip Optimization
│   ├── WP8.3 Class Filter Implementation
│   └── WP8.4 Dynamic imgsz Control
│
├── WP9: Testing
│   ├── WP9.1 Unit Tests
│   ├── WP9.2 Integration Tests
│   ├── WP9.3 Performance Benchmarks
│   ├── WP9.4 System Tests
│   └── WP9.5 User Acceptance Testing
│
└── WP10: Documentation
    ├── WP10.1 Code Docstrings
    ├── WP10.2 README.md
    └── WP10.3 Full Project Report
```

---

### 6.5 Team Roles and Responsibilities

This project was completed by a single student developer, requiring all software engineering roles to be fulfilled by one person. This reflects the comprehensive nature of a final-year project, which demands mastery across the full development lifecycle.

| Role | Responsibilities | Deliverables |
|---|---|---|
| Project Manager | Planning, scheduling, risk tracking, milestone monitoring | Project plan, WBS, risk log |
| Requirements Analyst | User interviews, requirement elicitation, gap analysis | Requirements specification |
| System Architect | Component design, technology decisions, API contracts | Architecture diagram, design docs |
| Backend Developer | detector.py, tracker.py, app.py, SQLite integration | Python source code modules |
| Frontend Developer | index.html, main.js, Tailwind CSS, Chart.js | Web dashboard |
| QA/Test Engineer | Test scripts, test execution, bug reporting, UAT | Test reports |
| Technical Writer | Project report, README, inline docstrings | Complete documentation |
| Faculty Supervisor | Guidance, review, evaluation | Feedback and final grade |

---

### 6.6 Resource Planning

#### 6.6.1 Human Resources

| Person | Role | Hours/Week | Total Hours |
|---|---|---|---|
| Student Developer | All development roles | ~12–15 hrs | ~200 hrs |
| Faculty Guide | Review and guidance | ~1 hr | ~16 hrs |
| UAT Participants (3) | Testing volunteers | 1 session | ~3 hrs total |

#### 6.6.2 Hardware Resources

| Resource | Specification | Usage |
|---|---|---|
| MacBook (Apple M-Series) | Primary development machine | All coding, testing, running |
| Built-in webcam (720p) | FaceTime HD camera | Live video feed testing |
| Sample test videos (.mp4) | Various scenes with people | Controlled detection/tracking tests |

#### 6.6.3 Software Resources

| Tool/Library | Version | Cost | Purpose |
|---|---|---|---|
| Python | 3.11+ | Free | Core language |
| Ultralytics YOLOv8 | 8.0.x | Free (AGPL) | Detection model |
| deep-sort-realtime | 1.3.x | Free (MIT) | Tracking algorithm |
| PyTorch | 2.x | Free | DL inference |
| OpenCV | 4.x | Free (Apache 2.0) | Video I/O, drawing |
| Flask | 3.x | Free | Web server |
| VS Code | Latest | Free | IDE |
| Git / GitHub | — | Free | Version control |

---

### 6.7 Risk Management Plan

Risk management involves identifying potential problems, assessing their likelihood and impact, and defining mitigation strategies before they occur.

| Risk ID | Risk Description | Likelihood | Impact | Mitigation Strategy | Owner |
|---|---|---|---|---|---|
| R-01 | MPS backend crashes or produces incorrect results | Medium | High | Implement CPU fallback; test both backends | Developer |
| R-02 | DeepSORT too slow with appearance model enabled | Medium | High | Disable appearance model; use bytetrack as fallback | Developer |
| R-03 | Flask dev server can't handle MJPEG streaming | Low | High | Use Response generator; test with threading=True | Developer |
| R-04 | Virtual line double-counts slow objects | Medium | High | Store prev-position per track_id | Developer |
| R-05 | Ultralytics API changes break existing code | Low | Medium | Pin version in requirements.txt | Developer |
| R-06 | Scope creep delays core deliverables | Medium | Medium | Strict WBS; defer non-core features to "future scope" | Project Manager |
| R-07 | Test hardware unavailable near deadline | Low | Medium | Develop self-contained test scripts with static images | QA Engineer |

**Risk Monitoring:** Risks were reviewed informally at the end of each development week. Any risk that materialized was logged and the mitigation strategy was activated.

---

### 6.8 Tools and Technologies Used

| Category | Technology | Justification |
|---|---|---|
| Object Detection | YOLOv8n | Fastest YOLO variant; real-time on Apple MPS |
| Object Tracking | DeepSORT | Re-ID capability prevents ID switches during occlusion |
| Deep Learning Runtime | PyTorch 2.x (MPS) | Native Apple Silicon GPU support |
| Video Processing | OpenCV 4.x | Industry standard; excellent Python binding |
| Web Backend | Flask 3.x | Lightweight; easy MJPEG streaming with generators |
| Frontend Styling | Tailwind CSS 3.x | Rapid utility-first styling; dark mode built-in |
| Charts | Chart.js 4.x | Lightweight real-time chart library |
| Event Storage | SQLite | Zero-config embedded DB; sufficient for single-node |
| Model Export | ONNX Runtime | Cross-platform edge deployment without PyTorch |
| Version Control | Git + GitHub | Industry standard; free for academic use |
| IDE | VS Code | Lightweight; excellent Python extension ecosystem |

---

### 6.9 Project Milestones

| ID | Milestone | Target Week | Achievement |
|---|---|---|---|
| M-01 | Preliminary investigation complete | Week 2 | ✅ On time |
| M-02 | Feasibility study approved | Week 4 | ✅ On time |
| M-03 | System design documents finalized | Week 6 | ✅ On time |
| M-04 | Detection module passing unit tests | Week 8 | ✅ On time |
| M-05 | Tracking integration passing tests | Week 9 | ✅ On time |
| M-06 | Web dashboard live and streaming | Week 11 | ✅ On time |
| M-07 | All advanced features implemented | Week 12 | ✅ On time |
| M-08 | All testing phases complete | Week 14 | ✅ On time |
| M-09 | Final project report submitted | Week 16 | ✅ On time |

All 9 planned milestones were achieved on schedule.

---

### 6.10 Quality Assurance Plan

Quality assurance (QA) ensures that the system meets its defined requirements and is free of critical defects before submission.

| QA Activity | Method | Standard |
|---|---|---|
| Code Quality | PEP 8 compliance; all public methods have docstrings | Verified using VS Code Python linter |
| Unit Test Coverage | Every module has at least one dedicated test script | All test scripts must exit with 0 errors |
| Performance Standard | System must sustain ≥ 24 FPS at default settings | Verified by benchmark.py |
| Usability Standard | UAT users complete core tasks without assistance | ≥ 80% task completion rate required |
| Entry/Exit Accuracy | Counting test must produce correct result | Exact count (10/10) required to pass |
| Documentation | All modules must have a README-referenced docstring | Verified before submission |

---

### 6.11 Summary

This section has documented a complete and rigorous project plan for the Real-Time Object Detection and Tracking System. The plan defined the development methodology (Iterative Waterfall), produced a full Work Breakdown Structure with 35+ discrete tasks, assigned responsibilities across all software engineering roles, inventoried all human and technical resources, identified 7 key risks with mitigation strategies, and established 9 measurable milestones — all of which were achieved on schedule. The quality assurance plan ensured that "done" was clearly defined for every deliverable. This planning rigor was a primary contributor to the project's successful, on-time completion.

---

## SECTION 7: PROJECT SCHEDULING

### 7.1 Introduction to Scheduling

Project scheduling is the process of translating the Work Breakdown Structure — a list of what needs to be done — into a time-ordered sequence of activities with start dates, end dates, and dependencies. While the WBS answers "What will be done?", the project schedule answers "When will it be done, and in what order?"

For a software project, scheduling is particularly important because software development activities are highly interdependent. You cannot integrate a tracker module that depends on detector output until the detector itself is working correctly. You cannot perform system testing until all individual modules have passed their unit tests. Identifying and respecting these dependencies is the core challenge of project scheduling.

This section documents the complete project schedule for the Real-Time Object Detection and Tracking System, including the activity list, duration estimates, dependency analysis, milestone schedule, resource allocation, critical path analysis, buffer planning, and monitoring methods.

---

### 7.2 Timeline Planning

The project was executed over **16 weeks** (one academic semester), running from the first week of the semester to submission in the final week.

**Key Scheduling Constraints:**
- Fixed end date: The project report and demonstration were due at the end of Week 16.
- Fixed start date: Week 1 commenced with the preliminary investigation.
- Resource constraint: A single developer meant no parallelism across different modules; tasks had to be scheduled sequentially.
- Academic constraint: Developer availability was reduced during mid-semester examinations (approximately Week 7-8).

---

### 7.3 Activity List and Duration

The following table lists all major activities, their estimated duration, and their scheduling position within the 16-week timeline.

| Activity ID | Activity Name | Duration (Days) | Scheduled Week(s) |
|---|---|---|---|
| A01 | Literature Review | 5 | 1 |
| A02 | User Interviews & Competitive Analysis | 3 | 2 |
| A03 | System Analysis (Existing vs Proposed) | 3 | 3 |
| A04 | Requirements Specification | 4 | 3–4 |
| A05 | Feasibility Study (all dimensions) | 4 | 4 |
| A06 | High-Level Architecture Design | 3 | 5 |
| A07 | UML Diagrams (Use Case, Class, Sequence) | 4 | 5–6 |
| A08 | DFD and ERD Design | 3 | 6 |
| A09 | UI/UX Wireframe Design | 2 | 6 |
| A10 | Environment Setup & Verification | 2 | 7 |
| A11 | ObjectDetector Class Implementation | 4 | 8 |
| A12 | Visualizer Module Implementation | 2 | 8 |
| A13 | Detector Unit Test (single_inference.py) | 1 | 8 |
| A14 | ObjectTracker Class Implementation | 3 | 9 |
| A15 | DeepSORT Integration | 2 | 9 |
| A16 | Pipeline Integration Test | 1 | 9 |
| A17 | Full Tracking Test | 1 | 9 |
| A18 | Flask App Backend Implementation | 4 | 10 |
| A19 | MJPEG Video Streaming | 2 | 10 |
| A20 | Dashboard HTML Layout | 2 | 11 |
| A21 | JavaScript Telemetry & Chart.js | 3 | 11 |
| A22 | Control Panel Implementation | 2 | 11 |
| A23 | Virtual Line Crossing Logic | 2 | 12 |
| A24 | ONNX Export Script | 1 | 12 |
| A25 | Frame Skip & Class Filter Features | 2 | 12 |
| A26 | Unit Testing (all modules) | 3 | 13 |
| A27 | Integration Testing | 2 | 13 |
| A28 | Performance Benchmarks | 2 | 14 |
| A29 | System Testing | 2 | 14 |
| A30 | User Acceptance Testing | 1 | 14 |
| A31 | Bug Fixing (post-testing) | 2 | 14 |
| A32 | Report Writing (Sections 1–10) | 5 | 15 |
| A33 | Report Writing (Sections 11–17) | 5 | 16 |
| A34 | Final Code Review & README | 1 | 16 |
| A35 | Submission Preparation | 1 | 16 |

**Total Estimated Effort:** ~200 person-hours across 16 weeks.

---

### 7.4 Task Dependency Analysis

Dependencies define the order in which activities must be performed. The table below identifies the predecessor(s) for each activity.

| Activity | Depends On | Dependency Type |
|---|---|---|
| A03 | A01, A02 | Finish-to-Start: analysis requires investigation findings |
| A04 | A03 | Finish-to-Start: requirements follow from system analysis |
| A05 | A04 | Finish-to-Start: feasibility evaluated against requirements |
| A06 | A05 | Finish-to-Start: architecture designed after feasibility confirmed |
| A07, A08, A09 | A06 | Finish-to-Start: detailed design follows high-level architecture |
| A10 | A06 | Finish-to-Start: environment setup uses technology decisions |
| A11, A12 | A10 | Finish-to-Start: coding starts after environment is ready |
| A13 | A11, A12 | Finish-to-Start: unit test requires implementation |
| A14, A15 | A13 | Finish-to-Start: tracker built after detector is validated |
| A16, A17 | A14, A15 | Finish-to-Start: integration test requires both modules |
| A18, A19 | A17 | Finish-to-Start: Flask backend built after pipeline is validated |
| A20–A22 | A18, A19 | Finish-to-Start: dashboard built on top of backend API |
| A23–A25 | A20–A22 | Finish-to-Start: advanced features added to complete system |
| A26, A27 | A25 | Finish-to-Start: testing begins after all features implemented |
| A28–A31 | A26, A27 | Finish-to-Start: system/performance tests after unit/integration |
| A32, A33 | A31 | Finish-to-Start: report written after testing is complete |
| A34, A35 | A32, A33 | Finish-to-Start: final review and submission last |

---

### 7.5 Gantt Chart Explanation

A Gantt chart is a horizontal bar chart that visualizes the project schedule. Each row represents an activity; the horizontal axis represents time (weeks). The bar length represents duration, and bars are positioned according to start and end dates.

The Gantt chart for this project has the following structure:

```
Week:         1    2    3    4    5    6    7    8    9   10   11   12   13   14   15   16
A01-A02      [====][===]
A03-A05                [====][====]
A06-A09                          [====][====]
A10                                        [==]
A11-A13                                         [====]
A14-A17                                              [===]
A18-A19                                                   [====]
A20-A22                                                        [====]
A23-A25                                                             [===]
A26-A27                                                                  [===]
A28-A31                                                                       [====]
A32-A33                                                                            [====]
A34-A35                                                                                 [=]
```

**Key observations from the Gantt chart:**
- The project follows a strictly sequential structure reflecting the single-developer constraint.
- The longest contiguous work stream is the development phase (Weeks 8–12), representing the highest-effort portion of the project.
- Testing (Weeks 13–14) is scheduled with sufficient time (2 weeks) to allow for bug fixing before the documentation phase begins.
- The documentation phase (Weeks 15–16) was scheduled last, ensuring that the report accurately reflects the final, tested implementation.

---

### 7.6 Milestone Scheduling

| Milestone | Scheduled Date | Actual Date | Variance |
|---|---|---|---|
| M-01: Investigation Complete | End of Week 2 | End of Week 2 | 0 days |
| M-02: Feasibility Approved | End of Week 4 | End of Week 4 | 0 days |
| M-03: Design Documents Final | End of Week 6 | End of Week 6 | 0 days |
| M-04: Detector Passing Tests | End of Week 8 | End of Week 8 | 0 days |
| M-05: Tracker Passing Tests | End of Week 9 | End of Week 9 | 0 days |
| M-06: Dashboard Live | End of Week 11 | End of Week 11 | 0 days |
| M-07: All Features Complete | End of Week 12 | End of Week 12 | 0 days |
| M-08: Testing Complete | End of Week 14 | End of Week 14 | 0 days |
| M-09: Report Submitted | End of Week 16 | End of Week 16 | 0 days |

**Result:** Zero schedule variance on all 9 milestones — the project was delivered exactly on time.

---

### 7.7 Resource Allocation Schedule

The following table shows how the single developer's time was allocated across different activity types each week:

| Week | Primary Focus | Hours Allocated |
|---|---|---|
| 1–2 | Research and Investigation | 25 hrs |
| 3–4 | Analysis and Requirements | 20 hrs |
| 5–6 | Design (Architecture, UML, DFD) | 22 hrs |
| 7 | Environment Setup | 8 hrs |
| 8–9 | Core Module Development | 30 hrs |
| 10–11 | Flask Backend + Dashboard | 28 hrs |
| 12 | Advanced Features | 18 hrs |
| 13–14 | Testing and Bug Fixing | 25 hrs |
| 15–16 | Documentation and Report | 24 hrs |
| **Total** | | **~200 hrs** |

---

### 7.8 Critical Path Analysis

The critical path is the longest sequence of dependent activities that determines the minimum project duration. Any delay on the critical path directly delays the project's final delivery date.

**Critical Path for this project:**

```
A01 → A02 → A03 → A04 → A05 → A06 → A10 → A11 → A13 → A14 → A17 → A18 → A22 → A25 → A27 → A31 → A33 → A35
```

**Critical Path Duration:** 16 weeks (the full project duration — confirming the schedule was tightly planned with no idle time on the critical path).

**Non-Critical Activities (with float):**

| Activity | Float (Days) | Explanation |
|---|---|---|
| A07–A09 (UML, DFD, Wireframes) | ~3 days | Design documents could take slightly longer without delaying coding start |
| A24 (ONNX Export Script) | ~5 days | ONNX export is an advanced feature; delay does not block core testing |
| A26 (Unit Tests for individual modules) | ~2 days | Some unit tests could be run slightly later without delaying system test |

**Key Insight:** The absence of large float values across most activities confirms that the project was planned as a tightly optimized schedule with very little slack — appropriate for a fixed-deadline academic project.

---

### 7.9 Buffer Time Planning

Buffer time (also known as "schedule reserve") is time allocated to absorb unexpected delays without missing the final deadline.

**Buffers Built into the Schedule:**

| Buffer Location | Duration | Purpose |
|---|---|---|
| End of Week 9 (after tracking tests) | 1 day | Absorb unexpected DeepSORT integration issues |
| End of Week 12 (after all features) | 2 days | Absorb unexpected bugs in advanced features |
| Week 14 (Bug Fixing — A31) | 2 days | Dedicated post-testing bug fix time |
| End of Week 16 (A34, A35) | 2 days | Final review and submission preparation |

**Total Buffer Time:** ~7 days across the 16-week schedule (~8.75% schedule reserve — within the industry-standard recommendation of 5–15% for well-understood projects).

---

### 7.10 Monitoring and Control Methods

Monitoring and control ensures that the project stays on track and that deviations are identified and corrected quickly.

**Methods Used:**

| Method | Frequency | Description |
|---|---|---|
| Weekly Progress Review | Weekly (end of each week) | Compared actual task completion against the schedule |
| Milestone Tracking | At each milestone | Binary check — milestone achieved or not |
| Test-Driven Checkpoints | After each module | Module not considered "complete" until its test script passes |
| Risk Log Review | Bi-weekly | Checked if any identified risks had materialized |
| Faculty Supervisor Check-In | Every 2–3 weeks | Brief progress update to the project guide |

**Corrective Action Process:** If a task was found to be running behind schedule during the weekly review, the corrective action was: (1) identify the specific blocker, (2) consult documentation or online resources to resolve it, (3) if unresolvable within 1 day, defer the feature to the "advanced features" phase and continue with the next critical path activity. This "never let one blocker stop all progress" principle proved highly effective in keeping the project on schedule.

---

### 7.11 Summary

This section has presented the complete project schedule for the Real-Time Object Detection and Tracking System. The schedule was derived from 35 discrete activities organized into a logical dependency network, spanning 16 weeks with approximately 200 person-hours of effort. The critical path was identified as a 16-week chain running from investigation through to final submission, with 7 days of distributed buffer time to absorb unexpected delays. All 9 project milestones were achieved with zero schedule variance, validating the accuracy and effectiveness of the scheduling process. The monitoring and control methods — weekly reviews, milestone tracking, and test-driven checkpoints — ensured that deviations were caught early and corrected before they could cascade.

---

