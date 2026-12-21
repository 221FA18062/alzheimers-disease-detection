# AlzDetect — Technical Documentation

> **Comprehensive technical reference** for the Alzheimer Detection System.
> Last updated: 2026-02-19

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [System Architecture](#system-architecture)
3. [Tech Stack](#tech-stack)
4. [Project Structure](#project-structure)
5. [Backend Architecture](#backend-architecture)
6. [Frontend Architecture](#frontend-architecture)
7. [Machine Learning Pipeline](#machine-learning-pipeline)
8. [GenAI Explanation System](#genai-explanation-system)
9. [Database](#database)
10. [Authentication Flow](#authentication-flow)
11. [API Reference](#api-reference)
12. [Data Flow](#data-flow)
13. [Security](#security)
14. [How to Run](#how-to-run)
15. [Phase Status](#phase-status)

---

## Project Overview

**AlzDetect** is a full-stack web application for early Alzheimer's disease detection from brain MRI images. The system provides:

1. **Binary Detection** — Determines if Alzheimer's indicators are present in the MRI scan
2. **Severity Classification** — Classifies detected cases as Mild, Moderate, or Severe (3-class)
3. **AI-Powered Explanations** — Generates patient-friendly natural language explanations using GPT-4o-mini
4. **Prediction History** — Tracks all scan results with detailed view and on-demand re-explanation

The application follows a two-model inference pipeline: a binary classifier first decides if Alzheimer's is detected, and if positive, a severity classifier categorizes the severity level.

---

## System Architecture

```
┌───────────────────────────────────────────────────────────────┐
│                        FRONTEND                                │
│                    React 19 + Vite 7                           │
│  ┌─────────┐  ┌──────────┐  ┌─────────┐  ┌────────────┐     │
│  │ Landing  │  │   Auth   │  │Dashboard│  │  History   │     │
│  │  Page    │  │   Pages  │  │  Page   │  │   Page     │     │
│  └─────────┘  └──────────┘  └────┬────┘  └─────┬──────┘     │
│                                   │              │             │
│         AuthContext (JWT)  ───────┤              │             │
│         Axios + Interceptors ─────┤──────────────┤             │
└───────────────────────────────────┼──────────────┼─────────────┘
                                    │              │
                             HTTP REST API (JSON / multipart)
                                    │              │
┌───────────────────────────────────┼──────────────┼─────────────┐
│                        BACKEND   │              │              │
│                     Flask 3.1    ▼              ▼              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐     │
│  │ Auth BP  │  │Health BP │  │Predict BP│  │Explain BP│     │
│  │ /api/auth│  │/api/     │  │/api/     │  │/api/     │     │
│  └──────────┘  └──────────┘  └────┬─────┘  └────┬─────┘     │
│                                    │              │            │
│  ┌───────────────────┐    ┌───────┴───────┐  ┌───┴──────┐   │
│  │  SQLAlchemy ORM   │    │ Model Service │  │  OpenAI  │   │
│  │  (SQLite DB)      │    │ (TensorFlow)  │  │  Service │   │
│  └───────┬───────────┘    └───────┬───────┘  └───┬──────┘   │
│          │                        │               │           │
│    ┌─────┴─────┐           ┌──────┴──────┐   ┌───┴──────┐   │
│    │ alzheimer │           │ ML/v1/models│   │ OpenAI   │   │
│    │   .db     │           │ .h5 / .json │   │   API    │   │
│    └───────────┘           └─────────────┘   └──────────┘   │
└──────────────────────────────────────────────────────────────┘
```

---

## Tech Stack

### Backend

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| Web Framework | Flask | 3.1.0 | REST API server |
| ORM | Flask-SQLAlchemy | 3.1.1 | Database abstraction |
| Database Engine | SQLAlchemy | 2.0.46 | SQL toolkit |
| Database | SQLite | Built-in | File-based storage |
| Auth | Flask-JWT-Extended | 4.7.1 | JWT token handling |
| Password Hash | bcrypt | 4.3.0 | Secure password storage |
| CORS | Flask-CORS | 5.0.1 | Cross-origin requests |
| Config | python-dotenv | 1.1.0 | Environment variables |
| ML Runtime | TensorFlow | 2.20.0 | Model inference |
| Deep Learning API | Keras | 3.13.2 | High-level DL interface |
| Image Processing | Pillow | 12.1.1 | MRI preprocessing |
| Numerics | NumPy | 2.4.2 | Array operations |
| Model Files | h5py | 3.15.1 | HDF5 model loading |
| GenAI | OpenAI Python SDK | 2.21.0 | GPT API client |
| Blockchain | Web3.py | ≥6.0.0 | Ganache / Ethereum client |
| Blockchain | py-solc-x | ≥2.0.0 | Solidity compiler for contract |
| WSGI Server | Werkzeug | 3.1.5 | Development server |

### Frontend

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| UI Library | React | 19.2.0 | Component-based UI |
| Build Tool | Vite | 7.3.1 | Development & bundling |
| Routing | React Router DOM | 7.13.0 | Client-side navigation |
| HTTP Client | Axios | 1.13.5 | API communication |
| Styling | Vanilla CSS | — | Custom design system |
| Font | Inter | — | Typography (Google Fonts) |

### ML Training (Development Only)

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Framework | TensorFlow + Keras | Model training |
| Base Model | ResNet50 (ImageNet) | Transfer learning backbone (v1 pipeline) |
| Visualization | Matplotlib, Seaborn | Training plots |
| Metrics | scikit-learn | Confusion matrix, classification report |
| Notebooks | Jupyter | Interactive training (ML/v1/notebooks) |

---

## Project Structure

```
MRI Predictor/
├── .gitignore                 # Git ignore rules
├── README.md                  # Project overview & quick start
├── SETUP.md                   # Detailed setup instructions
├── TECHNICAL_DOCS.md          # This file — technical reference
│
├── ML/
│   ├── TRAINING_GUIDE.md      # How to train the models
│   ├── datasets/              # Training data (gitignored)
│   │
│   ├── v1/models/             # Trained v1 models (gitignored)
│   │   ├── binary_classifier.h5
│   │   ├── binary_classifier_classes.json
│   │   ├── severity_classifier.h5
│   │   └── severity_classifier_classes.json
│   │
│   └── v1/notebooks/
│       ├── 01_eda.ipynb                       # Data exploration
│       ├── 02_train_binary_classifier.ipynb   # Binary model (ResNet50)
│       └── 03_train_severity_classifier.ipynb # Severity (Mild/Moderate/Severe)
│
├── backend/
│   ├── .env                   # Environment variables (not in git)
│   ├── .env.example           # Template for .env
│   ├── .gitignore             # Backend-specific ignores
│   ├── requirements.txt       # Python dependencies (pinned)
│   ├── run.py                 # Entry point → port 5001
│   │
│   ├── app/
│   │   ├── __init__.py        # create_app() factory
│   │   ├── config.py          # Config classes (Dev/Prod)
│   │   ├── extensions.py      # db, jwt, cors singletons
│   │   │
│   │   ├── models/
│   │   │   ├── user.py        # User model
│   │   │   └── prediction.py  # Prediction model
│   │   │
│   │   ├── routes/
│   │   │   ├── auth.py        # Register, login, logout, me
│   │   │   ├── health.py      # Health check
│   │   │   ├── predict.py     # Upload + predict + history
│   │   │   └── explain.py     # AI explanation generation
│   │   │
│   │   └── services/
│   │       ├── model_service.py    # TF model loading + inference
│   │       └── openai_service.py   # OpenAI GPT calls
│   │
│   ├── uploads/               # Uploaded MRI images (gitignored)
│   └── instance/
│       └── alzheimer.db       # SQLite database (auto-created)
│
└── frontend/
    ├── package.json           # NPM dependencies
    ├── vite.config.js         # Vite config
    ├── index.html             # HTML shell
    │
    └── src/
        ├── main.jsx           # React entry (StrictMode + render)
        ├── App.jsx            # Router + AuthProvider wrapper
        ├── index.css          # Global CSS design system (~1650 lines)
        │
        ├── components/
        │   ├── Icons.jsx          # SVG icon components (13 icons)
        │   ├── Navbar.jsx         # Top navigation bar
        │   └── ProtectedRoute.jsx # Auth guard wrapper
        │
        ├── context/
        │   └── AuthContext.jsx    # Auth state + login/register/logout
        │
        ├── pages/
        │   ├── LandingPage.jsx    # Public landing page
        │   ├── LoginPage.jsx      # Login form
        │   ├── RegisterPage.jsx   # Registration form
        │   ├── DashboardPage.jsx  # Upload + results + sidebar
        │   └── HistoryPage.jsx    # History table + detail modal
        │
        └── services/
            └── api.js             # Axios instance + interceptors
```

---

## Backend Architecture

### App Factory Pattern

`app/__init__.py` implements the Flask application factory:

```python
def create_app(config_name=None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})

    # JWT blocklist for logout support
    jwt.token_in_blocklist_loader(is_token_revoked)

    # Register blueprints
    app.register_blueprint(auth_bp)       # /api/auth/*
    app.register_blueprint(health_bp)     # /api/health
    app.register_blueprint(predict_bp)    # /api/predict, /api/predictions
    app.register_blueprint(explain_bp)    # /api/explain
    app.register_blueprint(blockchain_bp) # /api/blockchain/status, /api/blockchain/verify/:id

    # Create database tables
    with app.app_context():
        db.create_all()

    return app
```

### Configuration System

`config.py` uses class-based configuration loaded from `.env`:

| Config Key | Source | Default |
|-----------|--------|---------|
| `SECRET_KEY` | `SECRET_KEY` env var | `"dev-secret-key"` |
| `SQLALCHEMY_DATABASE_URI` | `DATABASE_URL` env var | `"sqlite:///alzheimer.db"` |
| `JWT_SECRET_KEY` | `JWT_SECRET_KEY` env var | `"jwt-dev-secret-key"` |
| `JWT_ACCESS_TOKEN_EXPIRES` | `JWT_ACCESS_TOKEN_EXPIRES` env var | `3600` (1 hour) |
| `OPENAI_API_KEY` | `OPENAI_API_KEY` env var | `""` (empty) |

Inherits into `DevelopmentConfig` (DEBUG=True) and `ProductionConfig` (DEBUG=False). The binary classifier uses a fixed 0.5 threshold (no config key).

### Extensions (`extensions.py`)

Three shared singleton instances:
- `db = SQLAlchemy()` — ORM and database connection
- `jwt = JWTManager()` — JWT token verification
- `cors = CORS()` — Cross-origin request handling

### Entry Point

`run.py` starts the server on **port 5001** (port 5000 is used by macOS AirPlay Receiver):

```python
app = create_app()
app.run(host="0.0.0.0", port=5001, debug=True)
```

---

## Frontend Architecture

### Component Hierarchy

```
App (Router + AuthProvider)
├── Navbar
│   ├── Logo (BrainIcon)
│   ├── Nav Links (Dashboard, History) [if logged in]
│   ├── Username display [if logged in]
│   └── Auth Links (Login, Get Started) [if logged out]
│
├── LandingPage
│   ├── Hero Section (animated brain graphic)
│   └── Features Section (4 cards)
│
├── LoginPage
│   └── Auth Form (email, password)
│
├── RegisterPage
│   └── Auth Form (username, email, password, confirm)
│
├── DashboardPage [Protected]
│   ├── Upload Card
│   │   ├── Upload Zone (drag-and-drop + file input)
│   │   ├── Image Preview
│   │   └── Action Buttons (Clear, Analyze)
│   ├── Results View
│   │   ├── Binary Result Card (detected/clear + confidence bar)
│   │   ├── Severity Card (badge + breakdown bars)
│   │   └── AI Explanation Card (auto-loaded)
│   └── Sidebar: Recent Scans
│
└── HistoryPage [Protected]
    ├── Header (title + refresh)
    ├── History Table (clickable rows)
    └── Detail Modal
        ├── Detection Result
        ├── Severity Card
        ├── Metadata Grid (ID, date, filename)
        └── AI Explanation (on-demand)
```

### Routing

| Route | Component | Auth | Description |
|-------|-----------|:----:|-------------|
| `/` | LandingPage | No | Public landing with hero + features |
| `/login` | LoginPage | No | Login form |
| `/register` | RegisterPage | No | Registration form |
| `/dashboard` | DashboardPage | Yes | Upload + predict + results |
| `/history` | HistoryPage | Yes | Scan history table + detail modal |

### State Management

**AuthContext** provides global auth state:
- `user` — Current user object or null
- `loading` — True during initial token validation
- `login(email, password)` — Authenticates and stores JWT
- `register(username, email, password)` — Creates account
- `logout()` — Revokes JWT and clears state

**DashboardPage** manages local state for:
- File upload (file, preview, dragActive)
- Prediction (loading, result, error)
- Explanation (explanation, explanationLoading)
- History (history, historyLoading)

### API Service (`api.js`)

Axios instance with:

1. **Base URL**: `http://127.0.0.1:5001/api`
2. **Request Interceptor**: Attaches `Authorization: Bearer <token>` from localStorage
3. **Response Interceptor**: On 401 → clears auth → redirects to `/login`

Exported API modules:
- `authAPI` — register, login, logout, me
- `predictAPI` — predict (multipart upload), getHistory, getById
- `explainAPI` — explain

### Design System (`index.css`)

The CSS contains ~1,680 lines organized into:

- **CSS Variables** — Colors, spacing, radii, shadows
- **Base Styles** — Global resets, fonts (Inter), body background (dot-grid)
- **Component Styles** — Buttons, forms, cards, alerts
- **Layout Styles** — Navbar, auth pages, landing, dashboard, history
- **Animation Keyframes** — Brain rings (pulse, rotate), spinner, modal fade/slide
- **Responsive Breakpoints** — 900px (tablet), 600px (mobile)

Theme: Minimalist black & white with blue accent (`#2563eb`), layered on a soft gray background with subtle dot-grid pattern.

---

## Machine Learning Pipeline

### Overview

Two-model inference pipeline using **ResNet50 transfer learning** (v1 — Kaggle dataset):

```
MRI Image (224×224)
        │
        ▼
┌───────────────────┐
│  Binary Classifier │  → Sigmoid → Detected / NotDetected (threshold 0.5) + confidence
│ (ResNet50)        │
└───────────┬───────┘
            │
     if Detected
            │
            ▼
┌───────────────────┐
│ Severity Classifier│  → Softmax → Mild / Moderate / Severe + confidence
│ (ResNet50)        │
└───────────────────┘
```

### Model Details

| Model | Task | Input | Output | Architecture |
|-------|------|-------|--------|-------------|
| Binary Classifier | Detected vs NotDetected | 224×224×3 | Sigmoid (0-1), fixed 0.5 threshold | ResNet50 + Dense(1) |
| Severity Classifier | Mild / Moderate / Severe | 224×224×3 | Softmax (3 classes) | ResNet50 + Dense(3) |

### Image Preprocessing

Images are preprocessed with **ResNet50** normalization (must match training):

```python
from tensorflow.keras.applications.resnet50 import preprocess_input

img = Image.open(image_path).convert("RGB")
img = img.resize((224, 224), Image.LANCZOS)
img_array = np.array(img, dtype=np.float32)
img_array = np.expand_dims(img_array, axis=0)
img_array = preprocess_input(img_array)  # ResNet50 normalization
```

### Model Loading

Models are lazily loaded on first prediction from `ML/v1/models/`:

- `binary_classifier.h5` + `binary_classifier_classes.json`
- `severity_classifier.h5` + `severity_classifier_classes.json`

Class mapping JSON files map model output indices to human-readable labels (binary: Detected/NotDetected; severity: Mild/Moderate/Severe).

### Training Configuration (v1 notebooks)

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Image size | 224×224 | Standard for ResNet50 |
| Batch size | 32 | Fits in 8GB VRAM |
| Initial LR | 1e-3 | Frozen backbone stage |
| Fine-tune LR | 1e-5 | Unfreeze stage |
| Frozen epochs | 10 | ResNet50 backbone frozen |
| Fine-tune epochs | 15 | Top layers unfrozen |
| Optimizer | Adam | Standard for transfer learning |
| Early stopping | (per notebook) | Prevents overfitting |

### Dataset Mapping (v1 — Kaggle-style 4-class)

| Dataset class | Binary label | Severity label |
|---------------|:------------:|:--------------:|
| NonDemented | NotDetected | *(excluded from severity)* |
| VeryMildDemented | Detected | Mild |
| MildDemented | Detected | Moderate |
| ModerateDemented | Detected | Severe |

---

## GenAI Explanation System

### Architecture

The explanation system uses the **OpenAI GPT-4o-mini** model to generate patient-friendly explanations.

```
Prediction Result
  (detected, confidence, severity, severity_confidence)
        │
        ▼
┌─────────────────────────┐
│   openai_service.py     │
│   generate_explanation() │
│                          │
│   System Prompt:         │
│   "Compassionate medical │
│    AI assistant..."      │
│                          │
│   User Prompt:           │
│   - Detection result     │
│   - Severity level       │
│   - Confidence scores    │
│   - Format guidelines    │
└──────────┬──────────────┘
           │
           ▼
    OpenAI GPT-4o-mini
           │
           ▼
    Plain text explanation
    (2-3 sentences + next steps)
```

### Prompt Engineering

The prompt instructs GPT to:
1. Provide a **clear, empathetic explanation** of the results (2-3 sentences)
2. Explain **clinical meaning** (1-2 sentences)
3. Provide **recommended next steps** (2-3 bullet points)

Key guidelines enforced in the prompt:
- Use plain language a patient can understand
- Emphasize it's a screening tool, NOT a clinical diagnosis
- Recommend consulting a neurologist for detected cases
- Recommend routine check-ups for clear results
- Keep response under 150 words
- Return plain text (no markdown formatting)

### Parameters

| Parameter | Value |
|-----------|-------|
| Model | `gpt-4o-mini` |
| Temperature | 0.7 |
| Max tokens | 300 |

### Fallback Behavior

If the OpenAI API call fails (key missing, network error, rate limit):
- Backend returns an error response
- Frontend displays a hardcoded fallback explanation that summarizes the prediction result
- The prediction itself is NOT affected — it's computed locally

---

## Database

### Engine

**SQLite** via Flask-SQLAlchemy — file-based, zero-configuration. The database file is auto-created at `backend/instance/alzheimer.db` when the server starts.

### Schema

#### `users` Table

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | — |
| `username` | VARCHAR(80) | UNIQUE, NOT NULL, INDEXED | — |
| `email` | VARCHAR(120) | UNIQUE, NOT NULL, INDEXED | Stored lowercase |
| `password` | VARCHAR(255) | NOT NULL | bcrypt hash (60 chars) |
| `created_at` | DATETIME | DEFAULT `datetime.utcnow` | — |

#### `predictions` Table

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | — |
| `user_id` | INTEGER | FOREIGN KEY → users.id, NOT NULL, INDEXED | — |
| `image_filename` | VARCHAR(255) | NOT NULL | UUID-based filename |
| `detected` | BOOLEAN | NOT NULL | True=Alzheimer's detected |
| `confidence` | FLOAT | NOT NULL | Binary detection confidence (%) |
| `severity` | VARCHAR(20) | NULLABLE | Mild / Severe / null |
| `severity_confidence` | FLOAT | NULLABLE | Severity classification confidence (%) |
| `created_at` | DATETIME | DEFAULT `datetime.utcnow` | — |
| `tx_hash` | VARCHAR(66) | NULLABLE | Blockchain transaction hash (optional) |
| `block_number` | INTEGER | NULLABLE | Block number (optional) |
| `contract_address` | VARCHAR(42) | NULLABLE | Contract address (optional) |
| `explanation` | TEXT | NULLABLE | AI explanation (generated once, stored to save credits) |

#### Relationships

- **User → Predictions**: One-to-many via `user_id` foreign key
- SQLAlchemy backref: `user.predictions` (lazy dynamic query)

#### What Is Stored vs. What Is Not

| Data | Stored in DB? | Notes |
|------|:---:|-------|
| Detection result (bool) | ✅ | Persisted |
| Detection confidence (%) | ✅ | Persisted |
| Severity label | ✅ | Persisted |
| Severity confidence (%) | ✅ | Persisted |
| Image filename (UUID) | ✅ | Persisted + file saved to disk |
| Timestamp | ✅ | Auto-generated |
| Blockchain tx_hash, block_number, contract_address | ✅ | When Ganache is enabled |
| AI explanation text | ✅ | Generated once per prediction, stored to avoid repeated API calls |
| Severity breakdown scores | ❌ | Only returned in API response, not persisted |
| Original filename | ❌ | Replaced with UUID for security |

---

## Authentication Flow

### Registration

```
Frontend                          Backend
   │                                │
   │  POST /api/auth/register       │
   │  { username, email, password } │
   │───────────────────────────────►│
   │                                │── Validate input
   │                                │── Check uniqueness (email, username)
   │                                │── bcrypt.hashpw(password)
   │                                │── INSERT INTO users
   │  201 { message, user }         │
   │◄───────────────────────────────│
   │                                │
   │  navigate("/login")            │
```

### Login

```
Frontend                          Backend
   │                                │
   │  POST /api/auth/login          │
   │  { email, password }           │
   │───────────────────────────────►│
   │                                │── Find user by email
   │                                │── bcrypt.checkpw(password, hash)
   │                                │── create_access_token(identity=user.id)
   │  200 { access_token, user }    │
   │◄───────────────────────────────│
   │                                │
   │  localStorage.setItem(token)   │
   │  navigate("/dashboard")        │
```

### Token Validation (on page reload)

```
Frontend                          Backend
   │                                │
   │  GET /api/auth/me              │
   │  Authorization: Bearer <token> │
   │───────────────────────────────►│
   │                                │── Verify JWT signature
   │                                │── Check token not in blocklist
   │                                │── Find user by identity
   │  200 { user }                  │
   │◄───────────────────────────────│
```

### Logout

```
Frontend                          Backend
   │                                │
   │  POST /api/auth/logout         │
   │  Authorization: Bearer <token> │
   │───────────────────────────────►│
   │                                │── Extract JTI from token
   │                                │── BLOCKLIST.add(jti)
   │  200 { message }              │
   │◄───────────────────────────────│
   │                                │
   │  localStorage.clear()          │
   │  navigate("/login")            │
```

### JWT Blocklist Implementation

The blocklist is implemented as an **in-memory Python set** in `auth.py`:

```python
BLOCKLIST: set[str] = set()

def is_token_revoked(jwt_header, jwt_payload):
    return jwt_payload["jti"] in BLOCKLIST
```

This is registered with JWT via `jwt.token_in_blocklist_loader(is_token_revoked)` in the app factory.

> **Note**: This is adequate for a capstone demo. Production would use Redis for persistence across restarts.

---

## API Reference

### Health Check

| Method | Endpoint | Auth | Description |
|--------|----------|:----:|-------------|
| GET | `/api/health` | No | Server status check |

**Response** (200):
```json
{ "status": "ok", "message": "Alzheimer Detection API is running." }
```

### Authentication

#### POST `/api/auth/register`

**Request**:
```json
{ "username": "johndoe", "email": "john@example.com", "password": "secure123" }
```

**Validation Rules**:
- Username: min 3 characters
- Email: valid format (regex validated)
- Password: min 6 characters

**Response** (201):
```json
{ "message": "User registered successfully.", "user": { "id": 1, "username": "johndoe", "email": "john@example.com", "created_at": "..." } }
```

**Errors**: 400 (validation), 409 (duplicate email/username)

#### POST `/api/auth/login`

**Request**:
```json
{ "email": "john@example.com", "password": "secure123" }
```

**Response** (200):
```json
{
  "message": "Login successful.",
  "access_token": "eyJ...",
  "user": { "id": 1, "username": "johndoe", "email": "john@example.com", "created_at": "..." }
}
```

**Errors**: 400 (missing fields), 401 (invalid credentials)

#### POST `/api/auth/logout`

**Headers**: `Authorization: Bearer <token>`

**Response** (200):
```json
{ "message": "Logged out successfully." }
```

#### GET `/api/auth/me`

**Headers**: `Authorization: Bearer <token>`

**Response** (200):
```json
{ "user": { "id": 1, "username": "johndoe", "email": "john@example.com", "created_at": "..." } }
```

### Prediction

#### POST `/api/predict`

Upload an MRI image for prediction.

**Headers**: `Authorization: Bearer <token>`, `Content-Type: multipart/form-data`

**Request**: Form data with `file` field (JPG/PNG, max 10 MB)

**Response** (200):
```json
{
  "detected": true,
  "confidence": 98.5,
  "severity": "Severe",
  "severity_confidence": 87.3,
  "severity_scores": { "Mild": 12.7, "Severe": 87.3 },
  "prediction_id": 5,
  "image_filename": "a1b2c3d4e5f6.jpg"
}
```

**Errors**: 400 (no file, invalid type, too large), 503 (models not found), 500 (prediction failure)

#### GET `/api/predictions`

Get current user's prediction history (max 50, newest first).

**Headers**: `Authorization: Bearer <token>`

**Response** (200):
```json
{
  "predictions": [
    {
      "id": 3,
      "image_filename": "a1b2c3d4.jpg",
      "detected": true,
      "confidence": 100.0,
      "severity": "Severe",
      "severity_confidence": 87.3,
      "created_at": "2026-02-18T10:41:00"
    }
  ]
}
```

#### GET `/api/predictions/:id`

Get a single prediction by ID (must belong to current user).

**Headers**: `Authorization: Bearer <token>`

**Response** (200): Same as individual prediction object above.

**Errors**: 404 (not found or wrong user)

### Explanation

#### POST `/api/explain`

Generate an AI explanation for prediction results.

**Headers**: `Authorization: Bearer <token>`, `Content-Type: application/json`

**Request**:
```json
{
  "detected": true,
  "confidence": 98.5,
  "severity": "Severe",
  "severity_confidence": 87.3
}
```

**Response** (200):
```json
{
  "explanation": "The screening analysis indicates possible signs of Alzheimer's disease with a Severe classification..."
}
```

**Errors**: 400 (missing fields), 503 (OpenAI API key not set), 500 (API call failed)

### Blockchain (Ganache)

When `GANACHE_URL` is set and Ganache is running, the app compiles and deploys the `PredictionStorage` contract on startup and stores a hash of each prediction on-chain after saving to the database. The predict response includes a `blockchain` object when successful.

#### GET `/api/blockchain/status`

Get blockchain connection status (JWT required).

**Response** (200):
```json
{
  "available": true,
  "info": {
    "connected": true,
    "network_id": "5777",
    "block_number": 42,
    "contract_address": "0x...",
    "account": "0x..."
  }
}
```
When blockchain is unavailable: `{ "available": false, "info": null }`.

#### GET `/api/blockchain/verify/:prediction_id`

Verify a prediction's on-chain record matches the stored data (JWT required). Prediction must belong to the current user.

**Response** (200): `{ "verified": true|false, "details": { ... } }` or error (404, 503, 500).

---

## Data Flow

### Complete Prediction Flow

```
1. User selects/drops an MRI image
        │
2. Frontend validates (type: JPG/PNG, size: ≤10MB)
        │
3. POST /api/predict (multipart/form-data)
        │
4. Backend validates file and saves with UUID filename
        │
5. model_service.predict(filepath)
   ├── Load models (lazy, first call only)
   ├── Preprocess image (RGB, 224×224, EfficientNet normalize)
   ├── Binary classifier → detected (bool) + confidence
   └── If detected → Severity classifier → severity + scores
        │
6. Save result to predictions table
        │
6b. If Ganache is connected: store prediction hash on-chain; save tx_hash, block_number, contract_address on prediction
        │
7. Return JSON response to frontend (includes optional `blockchain` object)
        │
8. Frontend displays results (cards, bars, badges)
        │
9. Auto-trigger POST /api/explain
   ├── openai_service builds prompt from prediction data
   ├── GPT-4o-mini generates explanation
   └── Return explanation text
        │
10. Frontend displays AI explanation panel
        │
11. Refresh history sidebar
```

---

## Security

### Password Security
- Passwords hashed with **bcrypt** using random salt
- Original password never stored
- Comparison via `bcrypt.checkpw()`

### JWT Authentication
- Access tokens with 1-hour expiry
- Transported via `Authorization: Bearer` header
- JTI-based blocklist for logout support
- Identity stored as user ID (string)

### File Upload Security
- **File type validation**: Only JPG/JPEG/PNG allowed
- **File size limit**: 10 MB maximum
- **Filename sanitization**: Original filename replaced with UUID
- **Secure storage**: Files saved to `backend/uploads/` (gitignored)

### API Security
- All prediction/explanation routes require JWT
- User can only access their own predictions (user_id check)
- CORS configured for API routes

### Client-Side Security
- JWT stored in localStorage (adequate for demo)
- Token auto-cleared on 401 response
- Protected routes redirect to login

---

## How to Run

### Prerequisites

- **Python 3.10+** (Conda env: `MRI`)
- **Node.js 18+** and **npm 9+**
- **Trained ML models** in `ML/v2/models/` (binary + severity classifiers + JSON class files)
- **Backend `.env`** with at least: `SECRET_KEY`, `JWT_SECRET_KEY`, `OPENAI_API_KEY`  
  Optional: `GANACHE_URL` for blockchain (see [SETUP.md](./SETUP.md)).

### Backend

```bash
cd backend
conda activate MRI   # or: conda run -n MRI python run.py
python run.py
# → http://127.0.0.1:5001
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

For full setup, environment variables reference, ML models, OpenAI key, and optional Ganache, see **[SETUP.md](./SETUP.md)**.

---

## Phase Status

| Phase | Description | Status |
|-------|------------|--------|
| **Phase 1** | Project Scaffolding & Authentication | ✅ Complete |
| **Phase 2** | ML Model Training & Prediction API | ✅ Complete |
| **Phase 2.5** | Frontend Upload & Prediction Integration | ✅ Complete |
| **Phase 3** | GenAI Explanation (OpenAI GPT-4o-mini) | ✅ Complete |
| **Phase 4** | Blockchain Storage (Ganache) | ✅ Complete |
| **Phase 5** | Frontend Polish & Full Integration | ✅ Complete |
| **Phase 6** | Documentation & Setup Guide | ✅ Complete |
| **Phase 7** | Code Refinement & Bug Checking | ✅ Complete |
