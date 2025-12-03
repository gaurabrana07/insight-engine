# Automated Insight Engine (H-001)

> Transform raw AdTech data into **executive-ready PPTX presentations** with AI-driven insights, confidence scores, and evidence-backed recommendations — in under 60 seconds.

![Demo](https://img.shields.io/badge/Status-Hackathon%20Ready-brightgreen)
![Python](https://img.shields.io/badge/Python-3.9+-blue)
![React](https://img.shields.io/badge/React-18-61DAFB)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 🚀 Quick Start

### 1. Install Backend Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install Frontend Dependencies

```bash
cd frontend
npm install
```

### 3. Generate Sample Data

```bash
python generate_sample_data.py
```

### 4. Start the Backend

```bash
python main.py
# Server runs at http://localhost:8000
```

### 5. Start the Frontend

```bash
cd frontend
npm run dev
# App runs at http://localhost:3000
```

## 📊 Features

### Core Pipeline

- **📥 Data Ingestion**: CSV, Excel, JSON, YAML, Parquet, SQL databases
- **📈 KPI Computation**: CTR, CPM, CPC, CPA, ROAS, Conversion Rate
- **🔍 Anomaly Detection**: Rolling z-score based detection
- **💡 Insight Generation**: Rule-based + LLM-enhanced insights (Gemini/OpenAI)
- **📊 Auto Charts**: Trend lines, bar charts, KPI cards, comparisons
- **📑 Slide Assembly**: Professional PPTX generation
- **📄 PDF Reports**: Executive-ready PDF reports

### Modern React Frontend

- **🎨 Tailwind CSS**: Beautiful, responsive design with dark mode
- **⚡ Vite + React 18**: Fast development and production builds
- **🌊 Framer Motion**: Smooth animations and transitions
- **📊 Recharts**: Interactive data visualization
- **📁 Drag & Drop**: Easy file upload with react-dropzone

### Multi-Story Narratives

Generate 3 different perspectives:
- **📈 Growth**: Focus on opportunities and wins
- **⚠️ Risk**: Highlight issues and concerns
- **🎯 Optimization**: Action-oriented recommendations

### Evidence Layer

Every insight includes:
- Confidence score (0-100%)
- Supporting data snippet
- Exact query/calculation used

## 🏗️ Architecture

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  React UI   │───▶│  FastAPI    │───▶│  Pipeline   │
│  (Vite)     │    │  Backend    │    │  Engine     │
└─────────────┘    └─────────────┘    └─────────────┘
                                            │
                   ┌────────────────────────┼────────────────────────┐
                   ▼                        ▼                        ▼
            ┌─────────────┐          ┌─────────────┐          ┌─────────────┐
            │   Data      │          │   Insight   │          │   Chart     │
            │  Ingestion  │          │   Engine    │          │  Generator  │
            └─────────────┘          └─────────────┘          └─────────────┘
                   │                        │                        │
                   ▼                        ▼                        ▼
            ┌─────────────┐          ┌─────────────┐          ┌─────────────┐
            │    KPI      │          │   LLM       │          │   Slide     │
            │   Engine    │          │  (Optional) │          │  Generator  │
            └─────────────┘          └─────────────┘          └─────────────┘
```

## 📁 Project Structure

```
problem1/
├── main.py                 # FastAPI backend
├── pipeline.py             # Main orchestration
├── data_ingestion.py       # Multi-format ingestion + profiling
├── kpi_engine.py           # KPI calculations
├── insight_engine.py       # Anomaly detection + LLM insights
├── chart_generator.py      # Matplotlib charts
├── slide_generator.py      # python-pptx presentation
├── pdf_generator.py        # ReportLab PDF reports
├── generate_sample_data.py # Sample data generator
├── quick_start.py          # Demo script
├── config.py               # Configuration
├── requirements.txt        # Dependencies
├── .env.example            # Environment template
└── frontend/               # React Frontend
    ├── src/
    │   ├── components/     # UI components
    │   │   ├── ui/         # Base components (Button, Card, etc.)
    │   │   ├── Header.tsx
    │   │   ├── Footer.tsx
    │   │   ├── FileUpload.tsx
    │   │   ├── StorySelector.tsx
    │   │   ├── InsightCard.tsx
    │   │   ├── ProcessingSteps.tsx
    │   │   └── DownloadPanel.tsx
    │   ├── pages/
    │   │   ├── LandingPage.tsx   # Marketing landing page
    │   │   └── DashboardPage.tsx # Main app dashboard
    │   ├── lib/
    │   │   ├── api.ts      # API client
    │   │   └── utils.ts    # Utility functions
    │   ├── App.tsx
    │   ├── main.tsx
    │   └── index.css       # Tailwind styles
    ├── package.json
    ├── vite.config.ts
    └── tailwind.config.js
```

## 🔧 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/upload` | POST | Upload CSV/Excel/JSON file |
| `/generate/{job_id}` | POST | Generate report |
| `/regenerate` | POST | Regenerate with new story |
| `/download/{job_id}/pptx` | GET | Download PPTX |
| `/download/{job_id}/pdf` | GET | Download PDF |
| `/download/{job_id}/evidence` | GET | Download evidence JSON |
| `/job/{job_id}` | GET | Get job status |

## 📈 Demo Script (90 seconds)

1. **Intro (10s)**: "We built the Automated Insight Engine..."
2. **Upload (15s)**: Drop CSV, show data preview
3. **Generate (20s)**: Click generate, show progress
4. **Results (25s)**: Display insights with confidence scores
5. **Download (10s)**: Download PPTX, open slides
6. **Story Switch (10s)**: Switch to Risk story, regenerate

## 🎯 Metrics

- **Time-to-deck**: < 60 seconds
- **Insights generated**: 5-10 per report
- **Evidence coverage**: 100%
- **Chart types**: 4 (KPI cards, trends, bars, comparisons)

## 🔐 Privacy & Security

- PII-safe: No personal data sent to external APIs
- Evidence audit: Full trace of calculations
- Local mode: Works without LLM APIs

## 📝 License

MIT License - Built for H-001 Hackathon
