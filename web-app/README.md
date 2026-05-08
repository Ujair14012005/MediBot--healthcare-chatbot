# MediBot AI - Web Application

A full-stack medical diagnosis chatbot built with **FastAPI**, **React**, and **Tailwind CSS**.

## Project Structure

```
web-app/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── requirements.txt     # Python dependencies
│   ├── src/                  # ML inference code
│   │   ├── inference.py
│   │   ├── model.py
│   │   ├── nlp_engine.py
│   │   └── data_utils.py
│   ├── models/               # Trained model files
│   └── *.csv                 # Dataset files
│
└── frontend/
    ├── package.json
    ├── vite.config.js
    ├── tailwind.config.js
    ├── index.html
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── index.css
        └── components/
            ├── ChatMessage.jsx
            ├── DiagnosisResult.jsx
            ├── MedicineCard.jsx
            └── Sidebar.jsx
```

## Features

- 💬 **Conversational Chat Interface** - Natural chat UI with message history
- 🔬 **AI-Powered Diagnosis** - NLP + Deep Learning symptom analysis
- 💊 **Medicine Recommendations** - With images, reviews, and side effects
- 📊 **Visual Charts** - Confidence gauges and review pie charts
- 📄 **PDF Reports** - Downloadable diagnosis reports
- 🎨 **Modern UI** - Beautiful Tailwind CSS design

## Setup Instructions

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd web-app/backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # Linux/Mac
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Start the FastAPI server:
   ```bash
   python main.py
   ```

   Or with uvicorn:
   ```bash
   uvicorn main:app --reload --port 8000
   ```

   Backend will run at: `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd web-app/frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

   Frontend will run at: `http://localhost:5173`

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/api/health` | GET | API status and model info |
| `/api/diagnose` | POST | Analyze symptoms and get predictions |
| `/api/generate-pdf` | POST | Generate PDF diagnosis report |
| `/api/quick-prompts` | GET | Get list of quick symptom prompts |

### Example API Request

```bash
curl -X POST http://localhost:8000/api/diagnose \
  -H "Content-Type: application/json" \
  -d '{"symptoms": "headache and fever", "top_k": 3, "num_medicines": 3}'
```

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **PyTorch** - Deep learning model
- **scikit-learn** - TF-IDF NLP processing
- **FPDF2** - PDF generation

### Frontend
- **React 18** - UI library
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **Recharts** - Charts and visualizations
- **Axios** - HTTP client
- **Lucide React** - Icons

## Screenshots

The application features:
- Clean chat interface with user/bot messages
- Symptom chips showing identified symptoms
- Disease cards with severity badges
- Confidence gauge charts
- Medicine cards with images and review charts
- Collapsible side effects section
- PDF download functionality

## Disclaimer

⚠️ This is an **educational AI project**. It should NOT be used for actual medical diagnosis. Always consult a qualified healthcare professional for medical advice.

## License

This project is for educational purposes as part of an NLP & Deep Learning course.
