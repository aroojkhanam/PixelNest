# ⬡ PixelNest — Cloud-Native Photo Sharing Platform
### COM769 Coursework 2 | Ulster University / QAHE

> A scalable, cloud-native photo sharing platform built with **FastAPI + MongoDB + Vanilla HTML/CSS/JS**

---

## Tech Stack (Completely Different from PhotoShare)

| Layer | Technology |
|-------|-----------|
| Backend | Python + **FastAPI** (async) |
| Database | **MongoDB** (local) → **Azure Cosmos DB** (production) |
| Storage | Local filesystem → **Azure Blob Storage** |
| Auth | **argon2-cffi** password hashing + JWT |
| Frontend | **Pure HTML + CSS + Vanilla JavaScript** (no framework) |
| AI Features | Azure Computer Vision + Azure Language Sentiment |
| CI/CD | GitHub Actions |

---

## Run Locally (No MongoDB needed!)

The app includes a **JSON file fallback** — if MongoDB isn't installed, it automatically uses local JSON files as a database. So you can run it with just Python.

### Step 1 — Backend setup

```powershell
cd pixelnest\backend

python -m venv venv
venv\Scripts\activate

pip install fastapi uvicorn "pydantic[email]" pydantic-settings "python-jose[cryptography]" argon2-cffi python-multipart pillow python-dotenv

copy .env.example .env
python main.py
```

### Step 2 — Seed admin (new PowerShell window)

```powershell
Invoke-WebRequest -Uri http://127.0.0.1:8000/api/admin/seed -Method POST -UseBasicParsing
```

### Step 3 — Open the app

Open your browser and go to: **http://127.0.0.1:8000**

The frontend is served directly by FastAPI — no separate frontend server needed!

---

## With MongoDB (optional, better performance)

Install MongoDB Community: https://www.mongodb.com/try/download/community

It will auto-connect. No config change needed.

---

## User Roles

| Role | How to create | Can do |
|------|--------------|--------|
| Admin | `POST /api/admin/seed` | Everything |
| Creator | Admin creates via /admin.html | Upload, manage photos |
| Consumer | Self-register at /register.html | Browse, search, comment, rate |

Default admin: `admin / Admin@1234`

---

## Pages

| URL | Description |
|-----|-------------|
| `/` | Home — photo grid |
| `/login.html` | Sign in |
| `/register.html` | Consumer registration |
| `/upload.html` | Creator photo upload |
| `/dashboard.html` | Creator studio |
| `/admin.html` | Admin panel |
| `/search.html?q=...` | Search results |
| `/docs` | FastAPI auto-generated API docs |

---

## Azure Deployment

### Install extra packages for Azure
```powershell
pip install motor pymongo azure-storage-blob azure-ai-vision-imageanalysis azure-ai-textanalytics
```

### Add to .env
```
MONGO_URI=mongodb://your-cosmos-account:password@your-cosmos-account.mongo.cosmos.azure.com:10255/?ssl=true
AZURE_STORAGE_CONNECTION_STRING=DefaultEndpointsProtocol=https;AccountName=...
AZURE_VISION_KEY=your-key
AZURE_VISION_ENDPOINT=https://your-resource.cognitiveservices.azure.com/
```

---

## Advanced Features Implemented

1. **Azure AI Computer Vision** — auto-tags images, generates captions
2. **Azure Language Sentiment Analysis** — analyses comment sentiment (positive/negative/neutral) shown as emoji
3. **JWT Authentication** — stateless, role-based (admin/creator/consumer)
4. **argon2 Password Hashing** — memory-hard, more secure than bcrypt
5. **Thumbnail Generation** — Pillow generates 400×400 thumbnails on upload
6. **GitHub Actions CI/CD** — auto-test and deploy on push
