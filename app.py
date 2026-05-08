"""
Conversation-based Medical Diagnosis Chatbot.
Features: Chat interface, medicine images, review charts, severity indicators, PDF reports
"""

import streamlit as st
import plotly.graph_objects as go
from fpdf import FPDF
from datetime import datetime
from src.inference import MedicalDiagnosisEngine
import random


# Page config
st.set_page_config(
    page_title="MediBot AI - Smart Health Assistant",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced CSS
st.markdown("""
<style>
    .main .block-container {
        padding-top: 1rem;
        max-width: 1000px;
    }

    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 15px;
        margin-bottom: 20px;
        text-align: center;
        color: white !important;
    }
    .main-header h1 { color: white !important; font-size: 2rem; margin-bottom: 5px; }
    .main-header p { color: rgba(255,255,255,0.9) !important; font-size: 1rem; }

    .symptom-chip {
        display: inline-block;
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        color: white !important;
        padding: 8px 14px;
        border-radius: 20px;
        margin: 3px;
        font-size: 13px;
        font-weight: 600;
    }

    .disease-card {
        background: white;
        border-radius: 12px;
        padding: 20px;
        margin: 15px 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
    .disease-card h3 { color: #1a1a1a !important; font-size: 1.3rem; margin-bottom: 10px; }
    .disease-card p { color: #444 !important; line-height: 1.5; }

    .severity-critical { background: linear-gradient(135deg, #ff416c 0%, #ff4b2b 100%); color: white !important; padding: 6px 12px; border-radius: 15px; font-weight: bold; font-size: 11px; }
    .severity-severe { background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white !important; padding: 6px 12px; border-radius: 15px; font-weight: bold; font-size: 11px; }
    .severity-moderate { background: linear-gradient(135deg, #fa709a 0%, #fee140 100%); color: #333 !important; padding: 6px 12px; border-radius: 15px; font-weight: bold; font-size: 11px; }
    .severity-mild { background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%); color: #333 !important; padding: 6px 12px; border-radius: 15px; font-weight: bold; font-size: 11px; }

    .medicine-card {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
        border-left: 4px solid #667eea;
    }
    .medicine-card h4 { color: #667eea !important; margin-bottom: 10px; }
    .medicine-card p { color: #333 !important; margin: 5px 0; font-size: 13px; }

    .precaution-item {
        background: #fff3e0;
        color: #333 !important;
        padding: 10px 15px;
        border-radius: 8px;
        margin: 5px 0;
        border-left: 3px solid #ff9800;
    }

    .bot-greeting {
        background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%);
        padding: 15px;
        border-radius: 12px;
        margin: 10px 0;
    }

    .stChatMessage { padding: 10px 0; }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_engine():
    """Load the diagnosis engine."""
    return MedicalDiagnosisEngine()


def get_severity_class(severity):
    """Get CSS class based on severity level."""
    severity_lower = severity.lower()
    if "critical" in severity_lower:
        return "severity-critical"
    elif "severe" in severity_lower:
        return "severity-severe"
    elif "moderate" in severity_lower:
        return "severity-moderate"
    return "severity-mild"


def parse_review_value(val):
    """Parse review percentage value, handling NaN and various formats."""
    import math
    try:
        # Convert to string and clean
        val_str = str(val).replace("%", "").strip()
        # Check for NaN strings
        if val_str.lower() in ['nan', 'none', '', 'null']:
            return None
        result = float(val_str)
        # Check for actual NaN
        if math.isnan(result):
            return None
        return result
    except:
        return None


def create_review_chart(excellent, average, poor):
    """Create a pie chart for medicine reviews."""
    exc = parse_review_value(excellent)
    avg = parse_review_value(average)
    pr = parse_review_value(poor)

    # If any value is invalid, use defaults
    if exc is None or avg is None or pr is None:
        exc, avg, pr = 33, 33, 34

    # Ensure we have positive values
    exc = max(0, exc)
    avg = max(0, avg)
    pr = max(0, pr)

    # If all zeros, use defaults
    if exc + avg + pr == 0:
        exc, avg, pr = 33, 33, 34

    fig = go.Figure(data=[go.Pie(
        labels=['Excellent', 'Average', 'Poor'],
        values=[exc, avg, pr],
        hole=0.4,
        marker_colors=['#4caf50', '#ff9800', '#f44336'],
        textinfo='percent',
        textfont_size=11
    )])
    fig.update_layout(
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2),
        margin=dict(t=10, b=10, l=10, r=10),
        height=180,
        paper_bgcolor='rgba(0,0,0,0)',
    )
    return fig


def create_confidence_gauge(confidence):
    """Create a gauge chart for confidence."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=confidence * 100,
        number={'suffix': "%", 'font': {'size': 20, 'color': '#1a1a1a'}},
        gauge={
            'axis': {'range': [0, 100]},
            'bar': {'color': "#667eea"},
            'steps': [
                {'range': [0, 30], 'color': "#ffebee"},
                {'range': [30, 70], 'color': "#fff3e0"},
                {'range': [70, 100], 'color': "#e8f5e9"}
            ],
        }
    ))
    fig.update_layout(height=150, margin=dict(t=20, b=10, l=20, r=20), paper_bgcolor='rgba(0,0,0,0)')
    return fig


def sanitize_text(text):
    """Remove characters that FPDF can't handle."""
    if not text:
        return "N/A"
    text = str(text)
    text = text.encode('latin-1', errors='replace').decode('latin-1')
    return text


def generate_pdf_report(results, user_input):
    """Generate a PDF report of the diagnosis."""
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

    # User Input
    pdf.set_font('Helvetica', 'B', 11)
    pdf.set_text_color(0, 0, 0)
    pdf.set_x(left_margin)
    pdf.cell(0, 7, 'Reported Symptoms:', ln=True)
    pdf.set_font('Helvetica', '', 9)
    pdf.set_x(left_margin)
    pdf.multi_cell(0, 5, sanitize_text(user_input[:400]))
    pdf.ln(4)

    # Matched Symptoms
    pdf.set_font('Helvetica', 'B', 11)
    pdf.set_x(left_margin)
    pdf.cell(0, 7, 'Identified Symptoms:', ln=True)
    pdf.set_font('Helvetica', '', 9)
    symptoms_text = ", ".join([s[0] for s in results["matched_symptoms"]])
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

    for pred in results["predictions"]:
        if pdf.get_y() > 250:
            pdf.add_page()

        pdf.set_font('Helvetica', 'B', 10)
        pdf.set_text_color(102, 126, 234)
        pdf.set_x(left_margin)
        pdf.cell(0, 6, f'{sanitize_text(pred["disease"])} ({pred["confidence"]:.1%} confidence)', ln=True)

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


def display_diagnosis_results(results, show_images, show_effects, msg_idx):
    """Display diagnosis results in chat."""
    # Matched symptoms
    st.markdown("### ✅ Identified Symptoms")
    symptoms_html = ""
    for symptom, conf in results["matched_symptoms"]:
        symptoms_html += f'<span class="symptom-chip">{symptom} ({conf:.0%})</span>'
    st.markdown(symptoms_html, unsafe_allow_html=True)

    st.divider()

    # Predictions
    st.markdown("### 🏥 Possible Conditions")

    for i, pred in enumerate(results["predictions"]):
        disease = pred["disease"]
        confidence = pred["confidence"]
        severity = pred.get("severity", "Unknown")
        description = pred.get("description", "")
        precautions = pred.get("precautions", [])
        specialist = pred.get("specialist", "General Physician")

        severity_class = get_severity_class(severity)

        st.markdown(f"""
        <div class="disease-card">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <h3>🏷️ {disease}</h3>
                <span class="{severity_class}">{severity}</span>
            </div>
            <p>{description}</p>
            <p><strong>👨‍⚕️ Specialist:</strong> {specialist}</p>
        </div>
        """, unsafe_allow_html=True)

        col_gauge, col_prec = st.columns([1, 2])
        with col_gauge:
            st.markdown("**Confidence:**")
            fig = create_confidence_gauge(confidence)
            st.plotly_chart(fig, use_container_width=True, key=f"gauge_{msg_idx}_{i}")

        with col_prec:
            st.markdown("**⚠️ Precautions:**")
            for prec in precautions[:4]:
                st.markdown(f'<div class="precaution-item">• {prec}</div>', unsafe_allow_html=True)

        # Medicines
        medicines = results["medicines"].get(disease, [])
        if medicines:
            with st.expander(f"💊 Recommended Medicines ({len(medicines)})", expanded=(i == 0)):
                for j, med in enumerate(medicines):
                    col_img, col_info, col_chart = st.columns([1, 2, 1])

                    with col_img:
                        if show_images and med.get('image_url'):
                            try:
                                st.image(med['image_url'], width=100)
                            except:
                                st.image("https://img.icons8.com/color/96/pill.png", width=70)
                        else:
                            st.image("https://img.icons8.com/color/96/pill.png", width=70)

                    with col_info:
                        st.markdown(f"""
                        <div class="medicine-card">
                            <h4>💊 {med['name']}</h4>
                            <p><strong>Composition:</strong> {str(med['composition'])[:120]}...</p>
                            <p><strong>Uses:</strong> {str(med['uses'])[:150]}...</p>
                            <p><strong>Manufacturer:</strong> {med['manufacturer']}</p>
                        </div>
                        """, unsafe_allow_html=True)

                    with col_chart:
                        st.markdown("**Reviews:**")
                        fig = create_review_chart(
                            med['excellent_review'],
                            med['average_review'],
                            med['poor_review']
                        )
                        st.plotly_chart(fig, use_container_width=True, key=f"review_{msg_idx}_{i}_{j}")

                    # Side effects
                    if show_effects and med.get('side_effects'):
                        with st.expander("⚠️ Side Effects", expanded=False):
                            side_effects_text = str(med['side_effects'])
                            effects_list = [e.strip() for e in side_effects_text.replace('\n', ' ').split('  ') if e.strip()]
                            if len(effects_list) <= 1:
                                effects_list = [e.strip() for e in side_effects_text.split(',') if e.strip()]

                            st.warning("**Common Side Effects:**")
                            for effect in effects_list[:8]:
                                if effect:
                                    st.write(f"• {effect}")
                            if len(effects_list) > 8:
                                st.caption(f"...and {len(effects_list) - 8} more")

                    st.divider()


def get_bot_response(user_message, engine, top_k, num_medicines):
    """Generate bot response based on user message."""
    user_lower = user_message.lower().strip()

    # Greeting responses
    greetings = ["hi", "hello", "hey", "good morning", "good afternoon", "good evening"]
    if any(g in user_lower for g in greetings) and len(user_lower) < 20:
        responses = [
            "Hello! 👋 I'm MediBot, your AI health assistant. How can I help you today?\n\nPlease describe your symptoms and I'll analyze them for you. For example: *'I have headache, fever and body pain'*",
            "Hi there! 🩺 I'm here to help you understand your symptoms.\n\nTell me what you're experiencing and I'll provide a preliminary analysis. Remember, this is for educational purposes only!",
            "Welcome! 👨‍⚕️ I'm MediBot AI. Share your symptoms with me and I'll help identify possible conditions.\n\nExample: *'I've been having chest pain and shortness of breath'*"
        ]
        return {"type": "text", "content": random.choice(responses)}

    # Help/instructions
    if user_lower in ["help", "what can you do", "how does this work", "?"]:
        return {"type": "text", "content": """I can help you analyze your symptoms! Here's how to use me:

**1️⃣ Describe your symptoms** - Tell me what you're feeling
   *Example: "I have itchy skin, rashes, and sneezing"*

**2️⃣ I'll analyze** - Using NLP & Deep Learning to identify symptoms

**3️⃣ Get results** - Possible conditions, medicines, and precautions

**4️⃣ Download report** - Get a PDF summary of your diagnosis

⚠️ **Remember:** This is for educational purposes only. Always consult a real doctor!"""}

    # Thanks/bye
    if any(word in user_lower for word in ["thank", "thanks", "bye", "goodbye"]):
        return {"type": "text", "content": "You're welcome! Take care and feel better soon! 🌟\n\nRemember to consult a healthcare professional for proper medical advice. Stay healthy! 💪"}

    # Clear/reset
    if user_lower in ["clear", "reset", "start over", "new"]:
        return {"type": "clear", "content": "Chat cleared! Let's start fresh. How can I help you today?"}

    # Analyze symptoms
    results = engine.predict(user_message, top_k=top_k, num_medicines=num_medicines)

    if "error" in results:
        return {"type": "text", "content": f"❌ {results['error']}\n\n💡 **Tip:** Try describing your symptoms more clearly.\n\nExamples:\n- *'headache, fever, and nausea'*\n- *'I have skin rash and itching'*\n- *'chest pain with difficulty breathing'*"}

    return {"type": "diagnosis", "content": results, "user_input": user_message}


def main():
    engine = load_engine()

    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🩺 MediBot AI</h1>
        <p>Conversational Health Assistant | NLP & Deep Learning</p>
    </div>
    """, unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.image("https://img.icons8.com/clouds/200/health-checkup.png", width=120)
        st.markdown("### ⚙️ Settings")

        top_k = st.slider("Predictions to show", 1, 5, 3)
        num_medicines = st.slider("Medicines per disease", 1, 5, 3)
        show_images = st.checkbox("Show medicine images", value=True)
        show_effects = st.checkbox("Show side effects", value=True)

        st.divider()

        st.markdown("### 📊 Model Info")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Diseases", "41")
        with col2:
            st.metric("Symptoms", "132")
        st.metric("Accuracy", "100%")

        st.divider()

        st.markdown("### 💬 Quick Prompts")
        quick_prompts = [
            "I have headache and fever",
            "Itchy skin with rashes",
            "Chest pain and breathing difficulty",
            "Joint pain and fatigue",
            "Stomach pain and nausea"
        ]

        for prompt in quick_prompts:
            if st.button(f"📝 {prompt}", key=f"qp_{prompt}", use_container_width=True):
                st.session_state.pending_message = prompt
                st.rerun()

        st.divider()

        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.results_store = {}
            st.rerun()

        st.divider()
        st.warning("⚠️ **Disclaimer:** This is an educational AI project. NOT for actual medical diagnosis.")

    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []
        # Welcome message
        st.session_state.messages.append({
            "role": "assistant",
            "type": "text",
            "content": "Hello! 👋 I'm **MediBot AI**, your intelligent health assistant.\n\n🔬 I use **NLP** and **Deep Learning** to analyze your symptoms and suggest possible conditions.\n\n**How to use me:**\n1. Describe your symptoms naturally\n2. I'll identify and analyze them\n3. Get possible conditions, medicines & precautions\n\n💬 **Try saying:** *'I have headache, fever and body pain'*\n\n⚠️ *Remember: This is for educational purposes only!*"
        })

    if "results_store" not in st.session_state:
        st.session_state.results_store = {}

    # Display chat messages
    for idx, message in enumerate(st.session_state.messages):
        with st.chat_message(message["role"]):
            if message["type"] == "text":
                st.markdown(message["content"])
            elif message["type"] == "diagnosis":
                results = message["content"]
                user_input = message.get("user_input", "")

                display_diagnosis_results(results, show_images, show_effects, idx)

                # PDF download button
                pdf_bytes = generate_pdf_report(results, user_input)
                st.download_button(
                    label="📄 Download PDF Report",
                    data=pdf_bytes,
                    file_name=f"diagnosis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf",
                    key=f"pdf_{idx}"
                )

    # Handle pending message from quick prompts
    if "pending_message" in st.session_state:
        pending = st.session_state.pending_message
        del st.session_state.pending_message

        # Add user message
        st.session_state.messages.append({"role": "user", "type": "text", "content": pending})

        # Get bot response
        response = get_bot_response(pending, engine, top_k, num_medicines)

        if response["type"] == "clear":
            st.session_state.messages = []
            st.session_state.messages.append({"role": "assistant", "type": "text", "content": response["content"]})
        else:
            st.session_state.messages.append({
                "role": "assistant",
                "type": response["type"],
                "content": response["content"],
                "user_input": response.get("user_input", "")
            })

        st.rerun()

    # Chat input
    if prompt := st.chat_input("Describe your symptoms... (e.g., 'I have headache and fever')"):
        # Add user message
        st.session_state.messages.append({"role": "user", "type": "text", "content": prompt})

        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)

        # Get bot response
        with st.chat_message("assistant"):
            with st.spinner("🔬 Analyzing your symptoms..."):
                response = get_bot_response(prompt, engine, top_k, num_medicines)

            if response["type"] == "clear":
                st.session_state.messages = []
                st.session_state.messages.append({"role": "assistant", "type": "text", "content": response["content"]})
                st.rerun()
            elif response["type"] == "text":
                st.markdown(response["content"])
                st.session_state.messages.append({
                    "role": "assistant",
                    "type": "text",
                    "content": response["content"]
                })
            else:
                results = response["content"]
                user_input = response.get("user_input", "")

                display_diagnosis_results(results, show_images, show_effects, len(st.session_state.messages))

                # PDF download
                pdf_bytes = generate_pdf_report(results, user_input)
                st.download_button(
                    label="📄 Download PDF Report",
                    data=pdf_bytes,
                    file_name=f"diagnosis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf",
                    key=f"pdf_new_{len(st.session_state.messages)}"
                )

                st.session_state.messages.append({
                    "role": "assistant",
                    "type": "diagnosis",
                    "content": results,
                    "user_input": user_input
                })

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #888; font-size: 12px;">
        <p>🧠 Neural Network + 📝 TF-IDF NLP | NLP & Deep Learning Course Project</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
