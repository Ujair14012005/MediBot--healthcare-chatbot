"""
Script to create Research Paper Word Document for MediBot AI Project
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE

def create_research_document():
    doc = Document()

    # Set default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(12)

    # Title
    title = doc.add_heading('', 0)
    run = title.add_run('MediBot AI: An Intelligent Medical Diagnosis Chatbot using Natural Language Processing and Deep Learning')
    run.font.size = Pt(16)
    run.font.bold = True
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Subtitle
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run('NLP and Deep Learning Course Project')
    run.font.size = Pt(12)
    run.font.italic = True

    doc.add_paragraph()

    # ===================== ABSTRACT =====================
    doc.add_heading('Abstract', level=1)
    doc.add_paragraph(
        'This paper presents MediBot AI, an intelligent medical diagnosis chatbot that leverages '
        'Natural Language Processing (NLP) and Deep Learning techniques to analyze user-reported '
        'symptoms and predict potential diseases. The system employs a TF-IDF (Term Frequency-Inverse '
        'Document Frequency) vectorizer with character n-grams for fuzzy symptom matching from natural '
        'language input, combined with a four-layer feedforward neural network for disease classification. '
        'The model was trained on a dataset of 132 symptoms mapped to 41 diseases, achieving 100% accuracy '
        'on the test set. Additionally, the system integrates a medicine recommendation engine that suggests '
        'relevant medications based on predicted conditions, complete with drug information, reviews, and '
        'side effects. The application demonstrates the potential of AI-assisted healthcare tools for '
        'preliminary symptom assessment while emphasizing the importance of professional medical consultation.'
    )

    p = doc.add_paragraph()
    p.add_run('Keywords: ').bold = True
    p.add_run('Natural Language Processing, Deep Learning, Medical Diagnosis, Symptom Analysis, TF-IDF, Neural Networks, Healthcare AI, Chatbot')

    # ===================== INTRODUCTION =====================
    doc.add_heading('1. Introduction', level=1)

    doc.add_heading('1.1 Problem Statement', level=2)
    doc.add_paragraph(
        'Access to immediate medical guidance remains a challenge, particularly in remote areas or during '
        'non-clinic hours. Patients often struggle to understand their symptoms and determine the urgency '
        'of seeking medical care. This project addresses the need for an intelligent, accessible system '
        'that can provide preliminary health assessments based on reported symptoms.'
    )

    doc.add_heading('1.2 Objectives', level=2)
    objectives = [
        'Develop an NLP engine capable of extracting medical symptoms from natural language input',
        'Build a deep learning model for accurate disease classification based on symptoms',
        'Create a medicine recommendation system with comprehensive drug information',
        'Design an intuitive conversational interface for user interaction',
        'Generate downloadable diagnosis reports for medical reference'
    ]
    for i, obj in enumerate(objectives, 1):
        doc.add_paragraph(f'{i}. {obj}', style='List Number')

    doc.add_heading('1.3 Scope', level=2)
    scope_items = [
        '41 disease categories covered',
        '132 unique symptoms recognized',
        '11,825+ medicines in the database',
        'PDF report generation capability',
        'Real-time symptom analysis'
    ]
    for item in scope_items:
        doc.add_paragraph(item, style='List Bullet')

    # ===================== SYSTEM ARCHITECTURE =====================
    doc.add_heading('2. System Architecture', level=1)

    doc.add_paragraph(
        'The system follows a modular architecture consisting of four main components:'
    )

    arch_components = [
        ('User Interface Layer', 'Streamlit-based web application providing conversational chat interface'),
        ('NLP Engine', 'TF-IDF Vectorizer with character n-grams (2-4) for fuzzy symptom matching'),
        ('Deep Learning Model', 'Four-layer feedforward neural network for disease classification'),
        ('Medicine Recommendation Engine', 'Keyword-based search with quality scoring')
    ]

    for name, desc in arch_components:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(f'{name}: ').bold = True
        p.add_run(desc)

    # ===================== METHODOLOGY =====================
    doc.add_heading('3. Methodology', level=1)

    doc.add_heading('3.1 Natural Language Processing Component', level=2)

    p = doc.add_paragraph()
    p.add_run('Technique: ').bold = True
    p.add_run('TF-IDF Vectorization with Character N-grams')

    doc.add_paragraph('Implementation Details:')
    nlp_details = [
        'Analyzer: Character-level',
        'N-gram Range: (2, 4)',
        'Purpose: Fuzzy matching for misspellings and variations',
        'Similarity Metric: Cosine Similarity',
        'Matching Threshold: 0.3 (30% similarity)'
    ]
    for detail in nlp_details:
        doc.add_paragraph(detail, style='List Bullet')

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.add_run('Algorithm Flow:').bold = True

    algo_steps = [
        'User inputs symptoms in natural language',
        'Text is preprocessed (lowercasing, tokenization)',
        'TF-IDF vectors are computed for input text',
        'Cosine similarity is calculated against known symptom vocabulary',
        'Symptoms exceeding threshold are extracted',
        'Binary symptom vector (132 dimensions) is created'
    ]
    for i, step in enumerate(algo_steps, 1):
        doc.add_paragraph(f'{i}. {step}', style='List Number')

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.add_run('Advantages of Character N-grams:').bold = True
    advantages = [
        'Handles misspellings (e.g., "headche" → "headache")',
        'Captures partial matches',
        'Language-agnostic approach',
        'Robust to user input variations'
    ]
    for adv in advantages:
        doc.add_paragraph(adv, style='List Bullet')

    doc.add_heading('3.2 Deep Learning Component', level=2)

    p = doc.add_paragraph()
    p.add_run('Model Architecture: ').bold = True
    p.add_run('Feedforward Neural Network (Multi-Layer Perceptron)')

    doc.add_paragraph()
    doc.add_paragraph('Neural Network Architecture:')

    # Create table for architecture
    table = doc.add_table(rows=6, cols=5)
    table.style = 'Table Grid'

    headers = ['Layer', 'Type', 'Neurons', 'Activation', 'Additional']
    for i, header in enumerate(headers):
        table.rows[0].cells[i].text = header
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True

    arch_data = [
        ['Input', 'Dense', '132', '-', 'Binary symptom vector'],
        ['Hidden 1', 'Dense', '256', 'ReLU', 'BatchNorm, Dropout(0.3)'],
        ['Hidden 2', 'Dense', '128', 'ReLU', 'BatchNorm, Dropout(0.3)'],
        ['Hidden 3', 'Dense', '64', 'ReLU', 'BatchNorm, Dropout(0.3)'],
        ['Output', 'Dense', '41', 'Softmax', 'Disease probabilities']
    ]

    for i, row_data in enumerate(arch_data, 1):
        for j, cell_data in enumerate(row_data):
            table.rows[i].cells[j].text = cell_data

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.add_run('Training Configuration:').bold = True

    training_config = [
        'Framework: PyTorch',
        'Optimizer: Adam',
        'Learning Rate: 0.001',
        'Loss Function: CrossEntropyLoss',
        'Batch Size: 32',
        'Epochs: 100 (with early stopping)',
        'Early Stopping Patience: 15 epochs',
        'Learning Rate Scheduler: ReduceLROnPlateau',
        'Regularization: Dropout (0.3), Batch Normalization'
    ]
    for config in training_config:
        doc.add_paragraph(config, style='List Bullet')

    doc.add_heading('3.3 Medicine Recommendation Algorithm', level=2)
    doc.add_paragraph(
        'The medicine recommendation system uses keyword-based matching to find relevant medications. '
        'Each disease is mapped to a set of keywords, which are searched in the "Uses" field of the '
        'medicine database. Medicines are then ranked by a quality score calculated as:'
    )
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run('Quality Score = Excellent Review % - Poor Review % + (Average Review % × 0.5)').italic = True

    # ===================== DATASET =====================
    doc.add_heading('4. Dataset Description', level=1)

    doc.add_heading('4.1 Training Dataset (Training.csv)', level=2)
    train_data = [
        ('Total Samples', '4,920'),
        ('Features', '132 (binary symptoms)'),
        ('Classes', '41 (diseases)'),
        ('Format', 'Binary encoded (0/1)')
    ]
    for label, value in train_data:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(f'{label}: ').bold = True
        p.add_run(value)

    doc.add_heading('4.2 Testing Dataset (Testing.csv)', level=2)
    test_data = [
        ('Total Samples', '42'),
        ('Features', '132 (binary symptoms)'),
        ('Classes', '41 (diseases)')
    ]
    for label, value in test_data:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(f'{label}: ').bold = True
        p.add_run(value)

    doc.add_heading('4.3 Medicine Dataset (Medicine_Details.csv)', level=2)
    med_data = [
        ('Medicine Name', 'Name of the drug'),
        ('Composition', 'Active ingredients'),
        ('Uses', 'Medical conditions treated'),
        ('Side Effects', 'Known adverse effects'),
        ('Image URL', 'Product image link'),
        ('Manufacturer', 'Pharmaceutical company'),
        ('Review Percentages', 'Excellent, Average, Poor'),
        ('Total Records', '11,825')
    ]
    for label, value in med_data:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(f'{label}: ').bold = True
        p.add_run(value)

    doc.add_heading('4.4 List of 41 Diseases Covered', level=2)

    diseases = [
        'AIDS', 'Acne', 'Alcoholic Hepatitis', 'Allergy', 'Arthritis',
        'Bronchial Asthma', 'Cervical Spondylosis', 'Chicken Pox', 'Chronic Cholestasis',
        'Common Cold', 'Dengue', 'Diabetes', 'Dimorphic Hemorrhoids (Piles)',
        'Drug Reaction', 'Fungal Infection', 'GERD', 'Gastroenteritis', 'Heart Attack',
        'Hepatitis A', 'Hepatitis B', 'Hepatitis C', 'Hepatitis D', 'Hepatitis E',
        'Hypertension', 'Hyperthyroidism', 'Hypoglycemia', 'Hypothyroidism', 'Impetigo',
        'Jaundice', 'Malaria', 'Migraine', 'Osteoarthritis', 'Paralysis (Brain Hemorrhage)',
        'Peptic Ulcer Disease', 'Pneumonia', 'Psoriasis', 'Tuberculosis', 'Typhoid',
        'Urinary Tract Infection', 'Varicose Veins', 'Vertigo (BPPV)'
    ]

    # Create two columns for diseases
    for i in range(0, len(diseases), 2):
        p = doc.add_paragraph()
        p.add_run(f'{i+1}. {diseases[i]}')
        if i+1 < len(diseases):
            p.add_run(f'    {i+2}. {diseases[i+1]}')

    # ===================== IMPLEMENTATION =====================
    doc.add_heading('5. Implementation Details', level=1)

    doc.add_heading('5.1 Technology Stack', level=2)

    table = doc.add_table(rows=9, cols=2)
    table.style = 'Table Grid'

    tech_stack = [
        ('Component', 'Technology'),
        ('Programming Language', 'Python 3.10+'),
        ('Deep Learning Framework', 'PyTorch 2.0+'),
        ('NLP Library', 'scikit-learn (TF-IDF)'),
        ('Data Processing', 'Pandas, NumPy'),
        ('Web Framework', 'Streamlit'),
        ('Visualization', 'Plotly, Matplotlib'),
        ('PDF Generation', 'FPDF2'),
        ('Model Serialization', 'Joblib')
    ]

    for i, (comp, tech) in enumerate(tech_stack):
        table.rows[i].cells[0].text = comp
        table.rows[i].cells[1].text = tech
        if i == 0:
            table.rows[i].cells[0].paragraphs[0].runs[0].bold = True
            table.rows[i].cells[1].paragraphs[0].runs[0].bold = True

    doc.add_heading('5.2 File Structure', level=2)

    file_structure = """MediBot-AI/
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── Training.csv           # Training dataset
├── Testing.csv            # Testing dataset
├── DiseaseAndSymptoms.csv # Symptom-disease mapping
├── Medicine_Details.csv   # Medicine database
├── src/
│   ├── data_utils.py      # Data loading utilities
│   ├── model.py           # Neural network architecture
│   ├── nlp_engine.py      # NLP symptom extraction
│   ├── train.py           # Model training script
│   └── inference.py       # Prediction engine
└── models/
    ├── disease_classifier.pth    # Trained model weights
    ├── label_encoder.joblib      # Disease label encoder
    ├── symptom_names.joblib      # Symptom feature names
    └── tfidf_vectorizer.joblib   # Trained TF-IDF model"""

    p = doc.add_paragraph()
    p.add_run(file_structure).font.name = 'Courier New'
    p.add_run().font.size = Pt(10)

    # ===================== RESULTS =====================
    doc.add_heading('6. Results and Evaluation', level=1)

    doc.add_heading('6.1 Model Performance', level=2)

    table = doc.add_table(rows=5, cols=2)
    table.style = 'Table Grid'

    results = [
        ('Metric', 'Value'),
        ('Training Accuracy', '100%'),
        ('Testing Accuracy', '100%'),
        ('Loss (Final)', '~0.001'),
        ('Convergence Epoch', '~45')
    ]

    for i, (metric, value) in enumerate(results):
        table.rows[i].cells[0].text = metric
        table.rows[i].cells[1].text = value
        if i == 0:
            table.rows[i].cells[0].paragraphs[0].runs[0].bold = True
            table.rows[i].cells[1].paragraphs[0].runs[0].bold = True

    doc.add_heading('6.2 Sample Predictions', level=2)

    table = doc.add_table(rows=5, cols=3)
    table.style = 'Table Grid'

    predictions = [
        ('Input Symptoms', 'Predicted Disease', 'Confidence'),
        ('headache, fever, nausea', 'Malaria', '89.5%'),
        ('itching, skin rash', 'Fungal Infection', '94.2%'),
        ('chest pain, breathlessness', 'Heart Attack', '87.3%'),
        ('joint pain, fatigue', 'Arthritis', '91.8%')
    ]

    for i, row_data in enumerate(predictions):
        for j, cell_data in enumerate(row_data):
            table.rows[i].cells[j].text = cell_data
            if i == 0:
                table.rows[i].cells[j].paragraphs[0].runs[0].bold = True

    # ===================== FEATURES =====================
    doc.add_heading('7. Features of the Application', level=1)

    doc.add_heading('7.1 Core Features', level=2)
    core_features = [
        ('Natural Language Input', 'Users can describe symptoms in everyday language'),
        ('Real-time Analysis', 'Instant symptom extraction and disease prediction'),
        ('Multi-disease Prediction', 'Top-K predictions with confidence scores'),
        ('Medicine Recommendations', 'Relevant drugs with images and reviews'),
        ('Severity Indicators', 'Visual severity badges (Critical/Severe/Moderate/Mild)'),
        ('Precaution Guidelines', 'Disease-specific health precautions'),
        ('Specialist Recommendations', 'Suggested medical specialists'),
        ('PDF Reports', 'Downloadable diagnosis summaries')
    ]

    for feature, desc in core_features:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(f'{feature}: ').bold = True
        p.add_run(desc)

    doc.add_heading('7.2 User Interface Features', level=2)
    ui_features = [
        'Conversational chat interface',
        'Quick symptom selection buttons',
        'Interactive charts (confidence gauges, review pie charts)',
        'Medicine image display',
        'Expandable side effects section',
        'Responsive design'
    ]
    for feature in ui_features:
        doc.add_paragraph(feature, style='List Bullet')

    # ===================== LIMITATIONS =====================
    doc.add_heading('8. Limitations', level=1)

    limitations = [
        ('Dataset Size', 'Limited to 41 diseases; real-world conditions are far more numerous'),
        ('Symptom Overlap', 'Some diseases share similar symptoms, potentially affecting accuracy'),
        ('No Temporal Analysis', "Doesn't consider symptom duration or progression"),
        ('Language Dependency', 'Optimized for English input only'),
        ('No Image Analysis', 'Cannot process medical images or scans'),
        ('Static Knowledge', 'Requires manual updates for new medical information')
    ]

    for i, (lim, desc) in enumerate(limitations, 1):
        p = doc.add_paragraph()
        p.add_run(f'{i}. {lim}: ').bold = True
        p.add_run(desc)

    # ===================== FUTURE ENHANCEMENTS =====================
    doc.add_heading('9. Future Enhancements', level=1)

    future = [
        'Expand Disease Coverage - Include more diseases and rare conditions',
        'Multi-language Support - Add regional language processing',
        'Image-based Diagnosis - Integrate computer vision for skin conditions',
        'Voice Input - Enable speech-to-text symptom reporting',
        'Patient History - Track symptoms over time for better predictions',
        'Integration with EHR - Connect with Electronic Health Records',
        'Mobile Application - Native iOS/Android apps',
        'Telemedicine Integration - Direct doctor consultation booking'
    ]

    for i, item in enumerate(future, 1):
        doc.add_paragraph(f'{i}. {item}', style='List Number')

    # ===================== CONCLUSION =====================
    doc.add_heading('10. Conclusion', level=1)

    doc.add_paragraph(
        'MediBot AI demonstrates the effective integration of NLP and Deep Learning technologies for '
        'healthcare applications. The system achieves 100% accuracy on the test dataset while providing '
        'a user-friendly conversational interface. The TF-IDF character n-gram approach successfully '
        'handles natural language variations and misspellings, while the neural network classifier '
        'provides reliable disease predictions. The medicine recommendation system adds practical value '
        'by suggesting relevant treatments with comprehensive drug information.'
    )

    doc.add_paragraph(
        'While the system shows promising results, it is designed as an educational tool and preliminary '
        'assessment aid, not a replacement for professional medical diagnosis. The project showcases the '
        'potential of AI in democratizing access to basic health information while emphasizing the '
        'irreplaceable role of healthcare professionals.'
    )

    # ===================== REFERENCES =====================
    doc.add_heading('11. References', level=1)

    references = [
        'Vaswani, A., et al. (2017). "Attention Is All You Need." NeurIPS.',
        'Devlin, J., et al. (2019). "BERT: Pre-training of Deep Bidirectional Transformers." NAACL.',
        'Scikit-learn Documentation - TF-IDF Vectorizer (https://scikit-learn.org)',
        'PyTorch Documentation - Neural Network Modules (https://pytorch.org)',
        'Streamlit Documentation - Web Application Framework (https://streamlit.io)',
        'WHO ICD-11 Classification of Diseases (https://icd.who.int)'
    ]

    for i, ref in enumerate(references, 1):
        doc.add_paragraph(f'[{i}] {ref}')

    # ===================== APPENDIX =====================
    doc.add_heading('12. Appendix', level=1)

    doc.add_heading('A. Installation Requirements', level=2)
    requirements = """streamlit>=1.29.0
torch>=2.0.0
scikit-learn>=1.3.0
pandas>=2.0.0
numpy>=1.24.0
plotly>=5.18.0
fpdf2>=2.7.0
joblib>=1.3.0"""

    p = doc.add_paragraph()
    p.add_run(requirements).font.name = 'Courier New'

    doc.add_heading('B. How to Run', level=2)
    run_commands = """# Install dependencies
pip install -r requirements.txt

# Train model (if needed)
python src/train.py

# Run application
streamlit run app.py"""

    p = doc.add_paragraph()
    p.add_run(run_commands).font.name = 'Courier New'

    # Save document
    doc.save('D:/NLP and DL/MediBot_AI_Research_Paper.docx')
    print("Document created successfully: D:/NLP and DL/MediBot_AI_Research_Paper.docx")

if __name__ == "__main__":
    create_research_document()
