# Smart Surveillance System - Pro Edition

Welcome to the Smart Surveillance System Pro, a full-stack application designed to process images and videos, detect specific objects using YOLOv8, generate PDF reports, and notify users of critical incidents.

## Features

- **Computer Vision Detections**: Uses YOLOv8 to identify various objects and hazards from uploaded videos and images.
- **Incident Reporting**: Automatically generates detailed PDF reports for each processed incident.
- **Role-based Authentication**: Secure JWT-based login for users and administrators.
- **Modern UI**: A responsive, fast React frontend built with Vite, Tailwind CSS, and Radix UI components.
- **Dashboard & Analytics**: View recent detections, system status, and aggregated statistics in real-time.

## Project Structure

This project is structured as a full-stack monorepo dividing the **Frontend React Web Client** from the **Backend Python FastAPI Server and AI Computer Vision Pipeline**.

### System Architecture & Data Flow

```mermaid
graph TD
    subgraph Frontend ["Frontend Web Client (frontend/)"]
        UI["React + Vite + Tailwind CSS"]
        Pages["Pages (src/pages/)"]
        Components["UI Components (src/components/)"]
        API_Client["Axios API Client (src/services/api.ts)"]
        UI --> Pages
        Pages --> Components
        Pages --> API_Client
    end

    subgraph Backend ["Backend API Server (backend/)"]
        FastAPI["FastAPI App (main.py)"]
        Auth["JWT Authentication (auth.py & auth_router.py)"]
        Routes["REST & Stream Routes (routes/)"]
        Services["Business Logic (services/)"]
        FastAPI --> Auth
        FastAPI --> Routes
        Routes --> Services
    end

    subgraph AI_Pipeline ["AI & Computer Vision Engine (backend/ai/)"]
        ModelLoader["YOLOv8 Model Loader (model_loader.py)"]
        Inference["Inference Pipeline (inference_pipeline.py)"]
        Detectors["Image / Video / Live Detectors"]
        CamManager["Camera Manager & Streams (camera_manager.py)"]
        ReportGen["PDF Report Generator (report_generator.py)"]
        Services --> Inference
        Inference --> ModelLoader
        Inference --> Detectors
        Services --> CamManager
        Services --> ReportGen
    end

    subgraph Storage ["Database & File Storage"]
        DB["SQLAlchemy ORM (models/ & database/)"]
        SQLite[("SQLite / SQL DB (sql_app.db)")]
        Uploads["Media Storage (uploads/)"]
        Reports["Generated PDFs (reports/)"]
        Services --> DB
        DB --> SQLite
        Detectors --> Uploads
        ReportGen --> Reports
    end

    API_Client <-->|REST API & Video Streams| FastAPI
```

### Complete Folder & File Hierarchy

```text
Project/
├── README.md                      # Project documentation and setup guide
├── sql_app.db                     # Root SQLite database instance
├── backend/                       # Python FastAPI backend & AI Pipeline
│   ├── main.py                    # FastAPI application entry point, middleware & CORS setup
│   ├── auth.py                    # JWT token creation, verification, and security dependencies
│   ├── create_admin.py            # Utility script to seed initial administrator account
│   ├── test_system.py             # Comprehensive system integration & pipeline tests
│   ├── requirements.txt           # Backend Python package dependencies
│   ├── yolov8n.pt / yolo26n.pt    # Pre-trained YOLOv8 neural network weights
│   ├── data.yaml                  # YOLO class dataset definitions and configuration
│   │
│   ├── ai/                        # Computer Vision & Machine Learning Pipeline
│   │   ├── model_loader.py        # Singleton YOLO model management and device initialization
│   │   ├── inference_pipeline.py  # Orchestrator for processing images, videos, and streams
│   │   ├── detector.py            # Base detection logic and bounding box drawing utilities
│   │   ├── image_detector.py      # Static image inference and object analysis
│   │   ├── video_detector.py      # Batch frame-by-frame video processing pipeline
│   │   ├── live_detector.py       # Real-time webcam and IP camera frame detection engine
│   │   ├── camera_manager.py      # Camera stream connection pool and RTSP frame grabber
│   │   ├── stream_processor.py    # Multi-threaded background stream processing
│   │   ├── stream_detector.py     # Lightweight stream frame analysis helpers
│   │   ├── report_generator.py    # ReportLab PDF report builder with detection statistics
│   │   └── utils.py               # Image transformation, resizing, and color helpers
│   │
│   ├── routes/                    # API Route Controllers (REST Endpoints)
│   │   ├── auth_router.py         # /api/auth: Login, registration, and user profile management
│   │   ├── api_detect_router.py   # /api/detect: Media upload and AI inference endpoints
│   │   ├── live_detection_router.py # /api/live-detection: Real-time detection sessions
│   │   ├── stream_router.py       # /api/stream: MJPEG live video feed streaming endpoints
│   │   ├── camera_router.py       # /api/cameras: Camera CRUD and connectivity management
│   │   ├── incidents_router.py    # /api/incidents: Incident logging, filtering, and review
│   │   ├── reports_router.py      # /api/reports: PDF report generation and download
│   │   ├── alerts_router.py       # /api/alerts: Security alert configurations and status
│   │   ├── notifications_router.py # /api/notifications: System notifications & broadcast logs
│   │   ├── admin_router.py        # /api/admin: Administrator tools, logs, and role management
│   │   └── detection_router.py    # /api/detections: Legacy/auxiliary detection query routes
│   │
│   ├── services/                  # Core Business Logic & Database Service Layers
│   │   ├── crud.py                # Database queries and transaction operations (Users, Incidents, etc.)
│   │   ├── camera_service.py      # High-level camera state operations and stream lifecycle
│   │   ├── alert_service.py       # Automated alert triggering and notification dispatcher
│   │   ├── detection_service.py   # Detection result formatting and persistence helper
│   │   ├── report_service.py      # Report metadata query and PDF request coordination
│   │   └── recording_service.py   # Video segment recording and storage management
│   │
│   ├── models/                    # SQLAlchemy Database ORM Models
│   │   └── __init__.py            # Schema definitions: User, Role, Camera, Incident, Alert, Notification
│   │
│   ├── database/                  # Database Connection Setup
│   │   └── __init__.py            # SQLAlchemy engine, session factory (`SessionLocal`), and `get_db`
│   │
│   ├── schemas/                   # Pydantic Data Validation & API Serialization Schemas
│   │   ├── __init__.py            # Pydantic request/response schemas (UserCreate, IncidentResponse, etc.)
│   │   └── camera.py              # Camera-specific Pydantic schemas and validation rules
│   │
│   ├── uploads/                   # Local storage directory for user-uploaded videos and images
│   └── reports/                   # Output storage directory for generated PDF incident reports
│
└── frontend/                      # React Single Page Application (SPA)
    ├── package.json               # Node dependencies, build scripts, and metadata
    ├── vite.config.ts             # Vite bundler, path aliases, and development server settings
    ├── index.html                 # HTML entry point and viewport setup
    │
    └── src/                       # Frontend TypeScript & React Source Code
        ├── main.tsx               # React DOM root render and context provider wrapping
        ├── App.tsx                # Root application container and global notification toasts
        ├── index.css              # Global Tailwind CSS directives and custom utility classes
        ├── App.css                # App-specific styling adjustments and animations
        │
        ├── pages/                 # Full-Page Application Views
        │   ├── Dashboard.tsx      # Main overview: real-time stats, system status, and charts
        │   ├── LiveDetection.tsx  # Interactive real-time object detection and feed display
        │   ├── LiveMonitoring.tsx # Multi-camera live grid monitoring interface
        │   ├── UploadAnalyze.tsx  # Drag-and-drop media upload and AI analysis interface
        │   ├── IncidentHistory.tsx # Filterable table and timeline of logged security incidents
        │   ├── CameraManagement.tsx # Add, edit, and configure IP/webcam camera sources
        │   ├── ReportsCenter.tsx  # Generate, view, and export PDF surveillance summaries
        │   ├── NotificationCenter.tsx # Live system alerts and notification management
        │   ├── ActivityLogs.tsx   # Audit trail of system events and user actions
        │   ├── AdminPanel.tsx     # Administrator controls and user access management
        │   ├── Profile.tsx        # User profile management and account settings
        │   ├── LandingPage.tsx    # Public welcome page and feature highlights
        │   ├── Login.tsx          # User login and JWT session initialization
        │   └── Register.tsx       # New user account registration form
        │
        ├── components/            # Reusable UI Components & Design System
        │   └── ui/                # Radix UI and custom styled widgets (Buttons, Modals, Cards)
        │
        ├── routes/                # Client-Side Routing & Navigation Guards
        │   ├── AppRoutes.tsx      # Central React Router route registry and layout mapping
        │   └── ProtectedRoute.tsx # Authentication wrapper verifying valid user session
        │
        ├── services/              # API Communication & External Integration
        │   └── api.ts             # Axios HTTP client, token interceptors, and backend endpoints
        │
        ├── context/               # Global React State Management
        │   └── AuthContext.tsx    # Authentication state, login/logout actions, and current user
        │
        ├── layouts/               # Page Layout Wrappers
        │   └── MainLayout.tsx     # Shared navigation sidebar, top header, and page container
        │
        ├── hooks/                 # Custom React Hooks
        │   └── useAuth.ts         # Hook to access authentication context across components
        │
        └── utils/                 # Frontend Helper Functions
            └── utils.ts           # Class name formatting (`cn`) and data parsing utilities
```

### Module Descriptions

#### Backend Modules (`backend/`)
- **`backend/main.py` & `auth.py`**: The entry point for the FastAPI server, setting up CORS middleware, exception handling, and JWT authentication security barriers.
- **`backend/ai/`**: The core computer vision module. It initializes the YOLOv8 model (`model_loader.py`), orchestrates processing (`inference_pipeline.py`), processes individual image/video feeds (`image_detector.py`, `video_detector.py`, `live_detector.py`), manages live camera connections (`camera_manager.py`), and compiles forensic detection metrics into downloadable PDF documents (`report_generator.py`).
- **`backend/routes/`**: RESTful and WebSocket/MJPEG controllers that expose backend features to the frontend. Organized by domain (such as authentication, AI detection, cameras, incidents, and reports).
- **`backend/services/`**: The business logic and database access layer. Contains database CRUD operations (`crud.py`) and specialized services for alerts, cameras, and reports to keep routes clean and modular.
- **`backend/models/` & `database/`**: Defines the database engine connection (`database/__init__.py`) and the relational database tables (`models/__init__.py`) for Users, Roles, Cameras, Incidents, Alerts, and Notifications using SQLAlchemy.
- **`backend/schemas/`**: Pydantic models ensuring strict data validation and serialization for API requests and responses.

#### Frontend Modules (`frontend/src/`)
- **`src/pages/`**: Contains the full application views. Key pages include **`Dashboard.tsx`** for aggregated metrics, **`LiveDetection.tsx`** for live AI camera analysis, **`UploadAnalyze.tsx`** for processing recorded footage, and **`IncidentHistory.tsx`** for reviewing past logs.
- **`src/routes/` & `src/layouts/`**: Manages client-side URL routing (`AppRoutes.tsx`) wrapped inside a cohesive responsive dashboard layout (`MainLayout.tsx`) and protected by session guards (`ProtectedRoute.tsx`).
- **`src/services/api.ts`**: A centralized Axios API communication layer that handles authentication headers, error interception, and data calls to the FastAPI backend.
- **`src/context/AuthContext.tsx`**: Provides application-wide user identity and authentication status to all components.
- **`src/components/ui/`**: Reusable design primitives and UI components built for responsive aesthetics and accessibility.

## Getting Started

### Prerequisites

- Node.js (v18+)
- Python (3.10+)

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On Unix/macOS
   source venv/bin/activate
   ```
3. Install the required Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the API server:
   ```bash
   uvicorn main:app --reload
   ```
   The backend API will be running at `http://localhost:8000`. You can access the Swagger documentation at `http://localhost:8000/docs`.

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install the required Node dependencies:
   ```bash
   npm install
   ```
3. Start the development server:
   ```bash
   npm run dev
   ```
   The frontend application will be running at the URL provided by Vite (typically `http://localhost:5173`).

## Usage

1. Create an admin or standard user account.
2. Upload video footage or images via the Incidents portal.
3. The AI inference pipeline will automatically process the media, extract detections, and log them into the system.
4. Download auto-generated PDF reports from the Reports Center.
