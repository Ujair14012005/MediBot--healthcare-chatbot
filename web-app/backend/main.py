"""
FastAPI Backend for Medical Diagnosis Chatbot
Provides REST API endpoints for symptom analysis and disease prediction
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
import io
from datetime import datetime
from fpdf import FPDF

from src.inference import MedicalDiagnosisEngine

# Initialize FastAPI app
app = FastAPI(
    title="MediBot AI API",
    description="Medical Diagnosis Chatbot API powered by NLP & Deep Learning",
    version="1.0.0"
)

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load the diagnosis engine
engine = MedicalDiagnosisEngine()


# Request/Response Models
class SymptomRequest(BaseModel):
    symptoms: str
    top_k: int = 3
    num_medicines: int = 3


class MedicineInfo(BaseModel):
    name: str
    composition: str
    uses: str
    side_effects: Optional[str]
    image_url: Optional[str]
    manufacturer: str
    excellent_review: float
    average_review: float
    poor_review: float


class PredictionInfo(BaseModel):
    disease: str
    confidence: float
    severity: str
    description: str
    precautions: List[str]
    specialist: str


class DiagnosisResponse(BaseModel):
    matched_symptoms: List[dict]
    predictions: List[PredictionInfo]
    medicines: dict


class PDFRequest(BaseModel):
    symptoms: str
    matched_symptoms: List[dict]
    predictions: List[dict]


# Helper functions
def sanitize_text(text):
    """Remove characters that FPDF can't handle."""
    if not text:
        return "N/A"
    text = str(text)
    text = text.encode('latin-1', errors='replace').decode('latin-1')
    return text


def generate_pdf(symptoms: str, matched_symptoms: list, predictions: list) -> bytes:
    """Generate PDF report."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=25)
    pdf.add_page()

    left_margin = 20
    pdf.set_left_margin(left_margin)
    pdf.set_right_margin(20)

    # Header
    pdf.set_font('Helvetica', 'B', 18)
    pdf.set_text_color(102, 126, 234)
    pdf.set_x(left_margin)
    pdf.cell(0, 10, 'MediBot AI - Diagnosis Report', ln=True, align='C')

    pdf.set_font('Helvetica', '', 9)
    pdf.set_text_color(100, 100, 100)
    pdf.set_x(left_margin)
    pdf.cell(0, 6, f'Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', ln=True, align='C')
    pdf.ln(6)

    pdf.set_draw_color(102, 126, 234)
    pdf.line(left_margin, pdf.get_y(), pdf.w - 20, pdf.get_y())
    pdf.ln(6)

    # Reported Symptoms
    pdf.set_font('Helvetica', 'B', 11)
    pdf.set_text_color(0, 0, 0)
    pdf.set_x(left_margin)
    pdf.cell(0, 7, 'Reported Symptoms:', ln=True)
    pdf.set_font('Helvetica', '', 9)
    pdf.set_x(left_margin)
    pdf.multi_cell(0, 5, sanitize_text(symptoms[:400]))
    pdf.ln(4)

    # Identified Symptoms
    pdf.set_font('Helvetica', 'B', 11)
    pdf.set_x(left_margin)
    pdf.cell(0, 7, 'Identified Symptoms:', ln=True)
    pdf.set_font('Helvetica', '', 9)
    symptoms_text = ", ".join([s.get('symptom', s[0]) if isinstance(s, dict) else s[0] for s in matched_symptoms])
    pdf.set_x(left_margin)
    pdf.multi_cell(0, 5, sanitize_text(symptoms_text))
    pdf.ln(4)

    pdf.line(left_margin, pdf.get_y(), pdf.w - 20, pdf.get_y())
    pdf.ln(6)

    # Predictions
    pdf.set_font('Helvetica', 'B', 12)
    pdf.set_text_color(102, 126, 234)
    pdf.set_x(left_margin)
    pdf.cell(0, 7, 'Possible Conditions:', ln=True)
    pdf.ln(2)

    for pred in predictions:
        if pdf.get_y() > 250:
            pdf.add_page()

        pdf.set_font('Helvetica', 'B', 10)
        pdf.set_text_color(102, 126, 234)
        pdf.set_x(left_margin)
        confidence = pred.get('confidence', 0)
        pdf.cell(0, 6, f'{sanitize_text(pred.get("disease", "Unknown"))} ({confidence:.1%} confidence)', ln=True)

        pdf.set_font('Helvetica', '', 9)
        pdf.set_text_color(50, 50, 50)

        pdf.set_x(left_margin)
        pdf.cell(0, 5, f'Severity: {sanitize_text(pred.get("severity", "Unknown"))}', ln=True)

        description = sanitize_text(pred.get("description", "N/A"))[:120]
        pdf.set_x(left_margin)
        pdf.multi_cell(0, 5, f'Description: {description}...')

        pdf.set_x(left_margin)
        pdf.cell(0, 5, f'Specialist: {sanitize_text(pred.get("specialist", "General Physician"))}', ln=True)
        pdf.ln(4)

    # Disclaimer
    pdf.ln(6)
    pdf.set_fill_color(255, 249, 196)
    pdf.set_font('Helvetica', 'B', 8)
    pdf.set_text_color(150, 100, 0)
    pdf.set_x(left_margin)
    pdf.cell(0, 5, 'DISCLAIMER', ln=True, fill=True)
    pdf.set_font('Helvetica', '', 7)
    pdf.set_text_color(100, 100, 100)
    pdf.set_x(left_margin)
    pdf.multi_cell(0, 4, 'This report is for educational purposes only. Consult a healthcare professional.')

    return bytes(pdf.output())


# API Endpoints
@app.get("/")
async def root():
    """Health check endpoint."""
    return {"status": "ok", "message": "MediBot AI API is running"}


@app.get("/api/health")
async def health_check():
    """API health check."""
    return {
        "status": "healthy",
        "model_loaded": True,
        "diseases_count": 41,
        "symptoms_count": 132
    }


@app.post("/api/diagnose")
async def diagnose(request: SymptomRequest):
    """
    Analyze symptoms and return diagnosis predictions with medicine recommendations.
    """
    if not request.symptoms.strip():
        raise HTTPException(status_code=400, detail="Symptoms cannot be empty")

    results = engine.predict(
        request.symptoms,
        top_k=request.top_k,
        num_medicines=request.num_medicines
    )

    if "error" in results:
        raise HTTPException(status_code=400, detail=results["error"])

    # Format response
    formatted_symptoms = [
        {"symptom": s[0], "confidence": s[1]}
        for s in results["matched_symptoms"]
    ]

    return {
        "matched_symptoms": formatted_symptoms,
        "predictions": results["predictions"],
        "medicines": results["medicines"]
    }


@app.post("/api/generate-pdf")
async def generate_pdf_report(request: PDFRequest):
    """Generate and return PDF diagnosis report."""
    try:
        pdf_bytes = generate_pdf(
            request.symptoms,
            request.matched_symptoms,
            request.predictions
        )

        return StreamingResponse(
            io.BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=diagnosis_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF: {str(e)}")


@app.get("/api/quick-prompts")
async def get_quick_prompts():
    """Return list of quick symptom prompts."""
    return {
        "prompts": [
            "I have headache and fever",
            "Itchy skin with rashes",
            "Chest pain and breathing difficulty",
            "Joint pain and fatigue",
            "Stomach pain and nausea",
            "Continuous sneezing and runny nose",
            "Skin rash with itching",
            "High fever with body pain"
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
