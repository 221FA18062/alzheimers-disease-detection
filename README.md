# 🧠 AlzDetect — Alzheimer's Disease Detection System

> AI-powered brain MRI analysis for early detection and severity classification of Alzheimer's disease.

---

## Overview

**AlzDetect** is a full-stack web application that enables users to upload brain MRI scans and receive instant AI-powered analysis. The system uses deep learning models trained via transfer learning (ResNet50, Kaggle-style dataset) to:

1. **Detect** whether Alzheimer's disease is present (binary classification)
2. **Classify severity** — Mild, Moderate, or Severe (3-class, when detected)
3. **Generate natural-language explanations** via OpenAI GPT-4o-mini
4. **Track prediction history** with detailed scan records

This project was developed as a capstone-level demonstration of an end-to-end ML-powered healthcare application.

---

## Tech Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| **Frontend** | React + Vite | React 19.x, Vite 7.x |
| **Styling** | Vanilla CSS | Custom design system |
| **HTTP Client** | Axios | 1.13.x |
| **Routing** | React Router DOM | 7.13.x |
| **Backend** | Flask (Python) | 3.1.0 |
| **Database** | SQLite via SQLAlchemy | 2.0.46 |
| **Auth** | JWT (flask-jwt-extended) | 4.7.1 |
| **Password Hashing** | bcrypt | 4.3.0 |
| **ML Framework** | TensorFlow + Keras | 2.20.0 |
| **ML Architecture** | ResNet50 transfer learning (v1 pipeline) | — |
| **GenAI** | OpenAI GPT-4o-mini | openai 2.21.0 |
| **Blockchain** | Ganache + Web3.py + py-solc-x | Optional |
| **Python Env** | Conda (env: `MRI`) | Python 3.10+ |

---

## Project Structure

```
MRI Predictor/
├── README.md                  ← You are here
├── SETUP.md                   ← Setup & installation guide
├── TECHNICAL_DOCS.md          ← Comprehensive technical documentation
│
├── ML/
│   ├── TRAINING_GUIDE.md      ← How to train the models
│   ├── datasets/              ← Training data (not in git)
│   └── v1/
│       ├── models/             ← Trained .h5 models + JSON (not in git)
│       └── notebooks/
│           ├── 01_eda.ipynb                       ← Exploratory Data Analysis
│           ├── 02_train_binary_classifier.ipynb   ← Binary model training
│           └── 03_train_severity_classifier.ipynb ← Severity model training
│
├── backend/
│   ├── .env / .env.example    ← Environment variables
│   ├── requirements.txt       ← Python dependencies
│   ├── run.py                 ← Flask entry point (port 5001)
│   └── app/
│       ├── __init__.py        ← App factory
│       ├── config.py          ← Configuration
│       ├── extensions.py      ← SQLAlchemy, JWT, CORS
│       ├── models/            ← User, Prediction models
│       ├── routes/            ← auth, predict, explain, health, blockchain
│       └── services/          ← model_service, openai_service, blockchain_service
│
└── frontend/
    ├── package.json           ← NPM dependencies
    ├── vite.config.js         ← Vite configuration
    └── src/
        ├── App.jsx            ← Router + AuthProvider
        ├── index.css          ← Global design system
        ├── components/        ← Navbar, ProtectedRoute, Icons
        ├── context/           ← AuthContext
        ├── pages/             ← Landing, Login, Register, Dashboard, History
        └── services/          ← api.js (Axios instance)
```

---

## Quick Start

### Prerequisites

| Requirement | Required? | Notes |
|-------------|:---------:|-------|
| **Python 3.10+** | ✅ Yes | Conda (env: `MRI`) recommended |
| **Node.js 18+** and **npm** | ✅ Yes | For frontend |
| **Trained ML models** | ✅ Yes | Place in `ML/v1/models/` — see [SETUP.md](SETUP.md#ml-models-setup) |
| **OpenAI API key** | ✅ Yes | For AI explanations; set in `backend/.env` |
| **Ganache** | ❌ Optional | For blockchain; set `GANACHE_URL` in `.env` to enable |

### 1. Clone & Setup

```bash
git clone <repository-url>
cd "MRI Predictor"
```

### 2. Backend

```bash
cd backend
cp .env.example .env          # Edit .env: OPENAI_API_KEY, SECRET_KEY, etc.
conda create -n MRI python=3.10 -y
conda activate MRI
pip install -r requirements.txt
python run.py                 # → http://127.0.0.1:5001
```

**Required in `.env`:** `SECRET_KEY`, `JWT_SECRET_KEY`, `OPENAI_API_KEY`.  
**Optional:** `GANACHE_URL` (e.g. `http://127.0.0.1:7545`) for blockchain.  
See **[SETUP.md](./SETUP.md)** for all environment variables.

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

### 4. Place Trained Models

Copy trained models to `ML/v1/models/`:
```
ML/v1/models/
├── binary_classifier.h5
├── binary_classifier_classes.json
├── severity_classifier.h5
└── severity_classifier_classes.json
```

See [SETUP.md](SETUP.md#ml-models-setup) and `ML/v1/notebooks/` for training.

> **Documentation:**  
> - **[SETUP.md](./SETUP.md)** — Prerequisites, step-by-step setup, environment variables, optional Ganache.  
> - **[TECHNICAL_DOCS.md](./TECHNICAL_DOCS.md)** — Architecture, API reference, database schema.

---

## Features

### 🔐 Authentication
- User registration with validation
- JWT-based login/logout
- Token auto-refresh and expiry handling
- Protected routes (frontend + backend)

### 🧪 MRI Prediction
- Drag-and-drop or file picker upload
- Image preview before analysis
- Binary detection: Alzheimer's Detected / Not Detected
- Severity classification: Mild / Moderate / Severe
- Visual confidence bars and severity breakdown

### 🤖 AI Explanation
- GPT-4o-mini generates patient-friendly explanations (detection result, severity, care suggestions)
- Generated once per prediction and stored in the database (no repeated API calls)
- Fallback text if OpenAI is unavailable
- On-demand "Generate" in history only when no explanation was stored yet

### 📊 Scan History
- Full prediction history table
- Click-to-view detail modal with:
  - Detection result + confidence
  - Severity classification
  - Scan metadata (ID, date, filename)
  - Blockchain tx hash when available
  - On-demand AI explanation
- Refresh button for latest data

### ⛓️ Blockchain (Ganache)
- Optional local Ethereum chain via Ganache
- Each diagnosis stored on-chain with a data hash; transaction hash returned and saved
- Dashboard and history show tx hash, block number, and contract address when connected

### 🎨 Design
- Minimalist black & white theme with blue accents
- Custom dot-grid background
- Inter font family
- Responsive design (mobile-friendly)
- Smooth animations and micro-interactions

---

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|:----:|-------------|
| GET | `/api/health` | No | Health check |
| POST | `/api/auth/register` | No | User registration |
| POST | `/api/auth/login` | No | Login, returns JWT |
| POST | `/api/auth/logout` | Yes | Revoke JWT |
| GET | `/api/auth/me` | Yes | Current user profile |
| POST | `/api/predict` | Yes | Upload MRI for prediction |
| GET | `/api/predictions` | Yes | User's prediction history |
| GET | `/api/predictions/:id` | Yes | Single prediction detail |
| POST | `/api/explain` | Yes | Generate AI explanation |
| GET | `/api/blockchain/status` | Yes | Blockchain connection status |
| GET | `/api/blockchain/verify/:id` | Yes | Verify prediction on chain |

---

## Database Schema

### `users` table
| Column | Type | Notes |
|--------|------|-------|
| id | INTEGER | Primary key |
| username | VARCHAR(80) | Unique, indexed |
| email | VARCHAR(120) | Unique, indexed, lowercase |
| password | VARCHAR(255) | bcrypt hash |
| created_at | DATETIME | Auto-generated |

### `predictions` table
| Column | Type | Notes |
|--------|------|-------|
| id | INTEGER | Primary key |
| user_id | INTEGER | Foreign key → users.id |
| image_filename | VARCHAR(255) | UUID-based filename |
| detected | BOOLEAN | True = Alzheimer's detected |
| confidence | FLOAT | Detection confidence (%) |
| severity | VARCHAR(20) | Mild / Severe / null |
| severity_confidence | FLOAT | Severity confidence (%) / null |
| created_at | DATETIME | Auto-generated |
| tx_hash | VARCHAR(66) | Blockchain transaction hash (optional) |
| block_number | INTEGER | Block number (optional) |
| contract_address | VARCHAR(42) | Contract address (optional) |
| explanation | TEXT | AI explanation text (stored once per prediction) |

---

## ML Models

| Model | Task | Architecture | Output |
|-------|------|-------------|--------|
| Binary Classifier | Detected vs Not Detected | ResNet50 (transfer learning), 0.5 threshold | Sigmoid probability |
| Severity Classifier | Mild / Moderate / Severe | ResNet50 (transfer learning) | Softmax (3 classes) |

**Dataset**: Kaggle-style 4-class MRI images; binary then 3-class severity. See [SETUP.md](SETUP.md#ml-models-setup) and `ML/v1/notebooks/` for training.

---

## License

This project is a capstone demonstration and is intended for educational purposes.
