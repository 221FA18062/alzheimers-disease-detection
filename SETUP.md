# Setup & Installation Guide

> Step-by-step instructions to set up and run AlzDetect locally.  
> **Status:** End-to-end tested (auth, prediction, explanation, history, optional blockchain).  
> **Client install:** `backend/requirements.txt` is generated from `pip freeze` for reproducible installs on the client's machine.

---

## Table of Contents

1. [Requirements at a Glance](#requirements-at-a-glance)
2. [Prerequisites](#prerequisites)
3. [Backend Setup](#backend-setup)
4. [Environment Variables Reference](#environment-variables-reference)
5. [Frontend Setup](#frontend-setup)
6. [ML Models Setup](#ml-models-setup)
7. [OpenAI API Key Setup](#openai-api-key-setup)
8. [Blockchain (Ganache) Setup (Optional)](#blockchain-ganache-setup-optional)
9. [Running the Application](#running-the-application)
10. [Verifying the Setup](#verifying-the-setup)
11. [Troubleshooting](#troubleshooting)

---

## Requirements at a Glance

| Category | Required? | What you need |
|----------|:---------:|---------------|
| **Python** | ✅ Yes | 3.10+ (Conda env `MRI` recommended) |
| **Node.js & npm** | ✅ Yes | Node 18+, npm 9+ |
| **Trained ML models** | ✅ Yes | v1 `.h5` models + JSON class files in `ML/v1/models/` |
| **OpenAI API key** | ✅ Yes | For AI explanations; set `OPENAI_API_KEY` in `backend/.env` |
| **Secret keys** | ✅ Yes | `SECRET_KEY`, `JWT_SECRET_KEY` in `backend/.env` (use strong random strings) |
| **Ganache** | ❌ Optional | Local blockchain; set `GANACHE_URL` in `.env` to enable |

---

## Prerequisites

### Software Requirements

| Software | Version | Purpose |
|----------|---------|---------|
| Python | 3.10+ | Backend runtime |
| Conda (Anaconda/Miniconda) | Latest | Python environment manager (recommended) |
| Node.js | 18+ | Frontend runtime |
| npm | 9+ | Package manager (comes with Node.js) |
| Git | Latest | Version control |

### Hardware Requirements (for ML Training)

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| GPU | Any CUDA-capable GPU | RTX 4060ti (8GB VRAM) |
| RAM | 8 GB | 16 GB |
| Disk | 1 GB free | 2 GB free |

> **Note**: GPU is only needed for training. The backend can run inference on CPU (slower but functional).

---

## Backend Setup

### 1. Create Conda Environment

```bash
# Create a new environment named 'MRI' with Python 3.10
conda create -n MRI python=3.10 -y

# Activate the environment
conda activate MRI
```

### 2. Install Python Dependencies

```bash
cd backend
pip install -r requirements.txt
```

The `requirements.txt` file is generated from `pip freeze` in the project's Conda env (`MRI`) so that installing on the client's machine uses the same package versions and avoids version drift. If you need to regenerate it: `conda activate MRI && pip freeze > requirements.txt` (then replace any `package @ file:///...` line with a normal PyPI version, e.g. `packaging>=24.0`).

This installs all dependencies from `requirements.txt`, including:

| Package | Version | Purpose |
|---------|---------|---------|
| Flask | 3.1.0 | Web framework |
| flask-cors | 5.0.1 | Cross-origin resource sharing |
| flask-jwt-extended | 4.7.1 | JWT authentication |
| flask-sqlalchemy | 3.1.1 | ORM for database |
| Werkzeug | 3.1.5 | WSGI utilities |
| bcrypt | 4.3.0 | Password hashing |
| PyJWT | 2.11.0 | JWT encoding/decoding |
| SQLAlchemy | 2.0.46 | Database toolkit |
| python-dotenv | 1.1.0 | Environment variable loading |
| tensorflow | 2.20.0 | ML model inference |
| numpy | 2.4.2 | Numerical computing |
| Pillow | 12.1.1 | Image processing |
| h5py | 3.15.1 | HDF5 model file support |
| keras | 3.13.2 | Deep learning API |
| openai | 2.21.0 | OpenAI API client (explanations) |
| web3 | 7.14.1 | Ethereum/Ganache client (blockchain) |
| py-solc-x | 2.0.5 | Solidity compiler (blockchain contract) |

### 3. Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env
```

Edit `.env` with your actual values. See [Environment Variables Reference](#environment-variables-reference) below for every variable.

**Minimal required `.env`:**

```env
# Flask
FLASK_ENV=development
SECRET_KEY=<generate-a-random-string>

# JWT
JWT_SECRET_KEY=<generate-another-random-string>
JWT_ACCESS_TOKEN_EXPIRES=3600

# Database
DATABASE_URL=sqlite:///alzheimer.db

# OpenAI (required for AI explanations)
OPENAI_API_KEY=sk-proj-your-api-key-here

# Blockchain (optional — leave empty or omit to disable)
GANACHE_URL=http://127.0.0.1:7545
```

#### Generating Secret Keys

You can generate secure random keys using Python:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 4. Verify Backend Setup

```bash
# Run the backend server
conda run -n MRI python run.py
```

You should see:
```
 * Running on http://127.0.0.1:5001
 * Debug mode: on
```

Test the health endpoint:
```bash
curl http://127.0.0.1:5001/api/health
# → {"message":"Alzheimer Detection API is running.","status":"ok"}
```

---

## Environment Variables Reference

All backend configuration is read from `backend/.env`. This table lists every variable.

| Variable | Required? | Default | Description |
|----------|:---------:|---------|--------------|
| `FLASK_ENV` | No | `development` | `development` or `production` |
| `SECRET_KEY` | Yes | (none) | Flask secret key; use a long random string |
| `JWT_SECRET_KEY` | Yes | (none) | Secret for signing JWTs; use a long random string |
| `JWT_ACCESS_TOKEN_EXPIRES` | No | `3600` | Token lifetime in seconds (e.g. 3600 = 1 hour) |
| `DATABASE_URL` | No | `sqlite:///alzheimer.db` | SQLAlchemy database URL |
| `OPENAI_API_KEY` | Yes | (none) | OpenAI API key (starts with `sk-proj-...`) for AI explanations |
| `GANACHE_URL` | No | `http://127.0.0.1:7545` | Ganache RPC URL; leave empty or omit to disable blockchain |

**Required for minimal run:** `SECRET_KEY`, `JWT_SECRET_KEY`, `OPENAI_API_KEY`. The binary classifier uses a fixed 0.5 decision threshold (no env variable).  
**Optional:** `GANACHE_URL` — if set and Ganache is running, predictions are stored on-chain and tx hash is returned.

---

## Frontend Setup

### 1. Install Node Dependencies

```bash
cd frontend
npm install
```

This installs:
- **react 19.x** — UI library
- **react-dom 19.x** — DOM rendering
- **react-router-dom 7.x** — Client-side routing
- **axios 1.x** — HTTP client
- **vite 7.x** — Dev server & build tool
- **eslint** — Code linting

### 2. Start Development Server

```bash
npm run dev
```

You should see:
```
VITE v7.x.x  ready in Xms

➜  Local:   http://localhost:5173/
```

### 3. Configuration

The frontend is configured to connect to the backend at `http://127.0.0.1:5001/api`. This is set in `src/services/api.js`:

```javascript
const API_BASE_URL = "http://127.0.0.1:5001/api";
```

If your backend runs on a different port, update this constant.

---

## ML Models Setup

**Pipeline (v1 — Kaggle dataset, ResNet50):**
- Backbone: **ResNet50**
- Input: `224×224` RGB with ResNet50 preprocessing
- Binary classes: `Detected`, `NotDetected` (fixed 0.5 threshold)
- Severity classes: `Mild`, `Moderate`, `Severe` (3-class, only when Detected)

### Required model files

Place trained files in:

```
ML/v1/models/
├── binary_classifier.h5
├── binary_classifier_classes.json
├── severity_classifier.h5
└── severity_classifier_classes.json
```

The backend loads models only from `ML/v1/models/`. Inference uses ResNet50 `preprocess_input` and a fixed 0.5 decision threshold for the binary classifier.

### Training notebooks

`ML/v1/notebooks/`:
- `01_eda.ipynb` — Exploratory data analysis
- `02_train_binary_classifier.ipynb` — Binary model (ResNet50)
- `03_train_severity_classifier.ipynb` — Severity model (Mild / Moderate / Severe)

---

## OpenAI API Key Setup

The AI explanation feature requires an OpenAI API key.

### 1. Get an API Key

1. Visit [platform.openai.com](https://platform.openai.com)
2. Create an account or sign in
3. Navigate to **API Keys** → **Create new secret key**
4. Copy the key (starts with `sk-proj-...`)

### 2. Add to Backend

Edit `backend/.env`:
```env
OPENAI_API_KEY=sk-proj-your-api-key-here
```

### 3. Cost Estimate

The system uses **GPT-4o-mini**, which is very affordable:
- ~$0.15 per 1M input tokens
- ~$0.60 per 1M output tokens
- Each explanation ≈ 500 tokens total
- **Estimated cost**: ~$0.0003 per explanation

### 4. Fallback Behavior

If the API key is missing or invalid:
- The backend returns an error from `/api/explain`
- The frontend shows a built-in fallback explanation text
- All other features (upload, prediction, history) work normally

---

## Blockchain (Ganache) Setup (Optional)

Blockchain storage is **optional**. If you skip it, the app works normally; predictions are just not written to a chain.

### 1. Install and start Ganache

- **GUI:** Download [Ganache](https://trufflesuite.com/ganache/) and start a workspace. Note the RPC URL (e.g. `http://127.0.0.1:7545`).
- **CLI:** `npm install -g ganache` then run `ganache` and use the URL it prints (e.g. `http://127.0.0.1:7545`).

### 2. Configure backend

In `backend/.env` set:

```env
GANACHE_URL=http://127.0.0.1:7545
```

Use the exact URL Ganache shows (port may differ).

### 3. Restart backend

Restart the Flask server. On first request that uses the chain, the app will compile and deploy the `PredictionStorage` contract. After that, each new prediction will be stored on-chain and the response will include `blockchain.tx_hash`, `block_number`, and `contract_address`.

### 4. Disable blockchain

Leave `GANACHE_URL` empty or remove it from `.env`. The app will run without blockchain features; no errors.

---

## Running the Application

### Start Both Servers

**Terminal 1 — Backend:**
```bash
cd backend
conda run -n MRI python run.py
# → http://127.0.0.1:5001
```

**Terminal 2 — Frontend:**
```bash
cd frontend
npm run dev
# → http://localhost:5173
```

### Access the Application

1. Open **http://localhost:5173** in your browser
2. Click **Get Started** to register a new account (you are logged in automatically after signup)
3. Or sign in with existing credentials
4. Upload an MRI image on the Dashboard and click **Analyze Scan**
5. View results, AI explanation, and (if Ganache is on) blockchain tx hash
6. Open **History** to see past scans and stored explanations

---

## Verifying the Setup

Run through this checklist to confirm everything is working:

### ✅ Backend Checks

| Check | Command/URL | Expected Result |
|-------|------------|-----------------|
| Server running | `curl http://127.0.0.1:5001/api/health` | `{"status":"ok"}` |
| Register | POST `/api/auth/register` with user data | 201 response |
| Login | POST `/api/auth/login` with credentials | JWT token returned |
| Models loaded | Upload any image to `/api/predict` | Prediction result |

### ✅ Frontend Checks

| Check | Action | Expected Result |
|-------|--------|-----------------|
| Landing page | Visit `http://localhost:5173` | Hero section with brain graphic |
| Register | Fill form and submit | Redirected to Dashboard (auto-login) |
| Login | Enter credentials | Redirected to Dashboard |
| Upload | Drag or select an MRI image | Image preview shown |
| Predict | Click "Analyze Scan" | Results with confidence and severity (if detected) |
| Explanation | After prediction | AI-generated text (stored once per scan) |
| History | Click "History" in navbar | Table of past predictions |
| Detail modal | Click any history row | Modal with result, stored explanation, optional tx hash |
| Blockchain (optional) | With Ganache on, run a prediction | "Blockchain Record" with tx hash on dashboard and in history |

---

## Troubleshooting

### Common Issues

| Problem | Cause | Solution |
|---------|-------|----------|
| `ModuleNotFoundError: tensorflow` | Wrong Python env | Run `conda activate MRI` first |
| `Port 5001 already in use` | Another process using it | Kill it: `lsof -ti:5001 \| xargs kill` |
| Backend returns 503 on predict | Models not found | Place v1 `.h5` models and JSON class files in `ML/v1/models/` |
| `OPENAI_API_KEY not set` | Missing `.env` value | Add key to `backend/.env` |
| Frontend shows CORS error | Backend not running | Start backend first |
| `npm install` fails | Node.js version too old | Upgrade to Node.js 18+ |
| SQLite locked | Multiple writers | Restart backend |
| Blank page on frontend | Build error | Check terminal for errors |
| Blockchain init skipped | Ganache not running or wrong URL | Start Ganache; set `GANACHE_URL` in `.env`; restart backend |
| No "Blockchain Record" after predict | Blockchain disabled or Ganache down | Optional feature; app works without it |
| Explanation not saving in history | Old DB without `explanation` column | Backend auto-adds column on startup; restart once |

### Resetting the Database

To start fresh, delete the SQLite database:

```bash
rm backend/instance/alzheimer.db
# Restart the backend — tables are auto-created
```

### Clearing Uploaded Files

```bash
rm -rf backend/uploads/*
```

### Clearing Python and Build Caches

If you see stale or odd behavior after code changes, clear caches and restart:

```bash
# Backend: remove Python bytecode cache
find backend -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null

# Frontend: remove Vite cache (optional)
rm -rf frontend/node_modules/.vite
```
