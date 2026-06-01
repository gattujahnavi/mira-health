# MIRA — Medical Intelligence Robotic Automation
### Health Prediction Application | Junior AI/ML Developer Assessment

A full-stack health prediction application that collects patient blood test data and uses Google Gemini AI to generate personalised health risk assessments.

---

## 🗂 Project Structure

```
mira-health/
├── backend/
│   ├── main.py           ← FastAPI app — all CRUD routes
│   ├── database.py       ← SQLAlchemy models (SQLite/PostgreSQL)
│   ├── schemas.py        ← Pydantic input validation
│   ├── ai_service.py     ← Gemini AI health prediction logic
│   ├── seed_data.py      ← Sample data loader (optional)
│   ├── requirements.txt
│   └── .env.example      ← Copy to .env
└── frontend/
    └── templates/
        └── index.html    ← Complete UI (served by FastAPI)
```

---

## ⚙️ Tech Stack

| Layer | Technology | Why |
|---|---|---|
| Backend | FastAPI (Python) | Fast, modern, auto-generates API docs |
| Database | SQLite (SQLAlchemy ORM) | Zero-config, portable — can swap to PostgreSQL via .env |
| AI/ML API | Google Gemini 1.5 Flash | Free tier, accurate clinical reasoning |
| Frontend | Vanilla HTML/CSS/JS | No build step needed, clean dark clinical UI |
| Validation | Pydantic v2 | Robust input validation with clear error messages |

---

## 🚀 Setup Instructions

### Step 1 — Get a free Gemini API key
1. Go to → https://aistudio.google.com/app/apikey
2. Click **"Create API Key"**
3. Copy it for Step 3

### Step 2 — Install Python dependencies
```bash
cd backend
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Step 3 — Configure environment
```bash
cp .env.example .env
# Edit .env and set:
# GEMINI_API_KEY=your_key_here
```

### Step 4 — Run the app
```bash
uvicorn main:app --reload --port 8000
```

### Step 5 — Open in browser
```
http://localhost:8000
```

### (Optional) Load sample data
```bash
# With the server running, in a new terminal:
python seed_data.py
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/patients` | List all patients |
| POST | `/api/patients` | Create patient + generate AI remarks |
| GET | `/api/patients/{id}` | Get patient by ID |
| PUT | `/api/patients/{id}` | Update patient (re-generates AI if blood values changed) |
| DELETE | `/api/patients/{id}` | Delete patient |
| POST | `/api/patients/{id}/regenerate` | Force-regenerate AI assessment |

Interactive API docs: http://localhost:8000/docs

---

## ✅ Requirements Checklist

| Requirement | Implementation |
|---|---|
| Full Name field | ✅ With min-length validation |
| Date of Birth | ✅ Cannot be future date |
| Email Address | ✅ Regex format validation |
| Glucose | ✅ Numeric, positive |
| Haemoglobin | ✅ Numeric, 0–30 range |
| Cholesterol | ✅ Numeric, positive |
| Remarks (AI-generated) | ✅ Gemini API with fallback |
| **CRUD — Create** | ✅ POST /api/patients |
| **CRUD — Read** | ✅ GET /api/patients + detail modal |
| **CRUD — Update** | ✅ PUT /api/patients/{id} |
| **CRUD — Delete** | ✅ DELETE /api/patients/{id} |
| Data Validation | ✅ Pydantic + frontend JS validation |
| Persistent Storage | ✅ SQLite database via SQLAlchemy |
| AI/ML API Integration | ✅ Gemini 1.5 Flash + rule-based fallback |
| Health prediction in Remarks | ✅ Risk level + findings + recommendations |
| Clean UI | ✅ Dark clinical theme, responsive |

---

## 🤖 AI Integration Details

The AI service (`ai_service.py`) sends patient blood test values to Google Gemini with a structured clinical prompt:

**Prompt design:**
- Provides standard reference ranges so the model can compare values
- Requests structured output: Risk Level → Findings → Recommendations
- Instructs plain text output (no markdown)
- Limited to 120 words for concise, readable results

**Fallback:** If the API key is not set or Gemini is unavailable, a rule-based engine applies the same clinical reference ranges to generate an assessment — ensuring the app always works.

---

## 📊 Blood Test Reference Ranges Used

| Marker | Normal | Borderline | Abnormal |
|---|---|---|---|
| Glucose (fasting) | 70–99 mg/dL | 100–125 (pre-diabetic) | ≥126 (diabetic) |
| Haemoglobin | 12–17.5 g/dL | 11–12 | <11 (anaemia) |
| Cholesterol | <200 mg/dL | 200–239 | ≥240 (high) |

---

## 🛠 Switching to PostgreSQL

Change `.env`:
```
DATABASE_URL=postgresql://postgres:password@localhost:5432/mira_health
```

Run `pip install psycopg2-binary` and restart. No other code changes needed.
