import sys
from pptx import Presentation

sys.stdout.reconfigure(encoding='utf-8')
prs = Presentation('RuralScan_AI_Presentation.pptx')

required_sections = [
    ('Slide 1', [
        'RuralScan AI',
        'AI-Powered Early Disease Screening for Rural Healthcare Centers',
        'HackVally 2026 | AI/ML Track - Problem Statement 3'
    ]),
    ('Slide 2', [
        'Problem Statement & Our Solution',
        '!The Challenge',
        'Rural healthcare lacks trained specialists',
        'TB, pneumonia, diabetic retinopathy detected late',
        '1-2 weeks diagnostic delay, long travel distances',
        'Existing AI tools are untrustworthy black boxes',
        '✓RuralScan AI Solution',
        'Dual-model system: Chest X-ray + Retinal screening',
        'Explainable AI with visual Grad-CAM heatmaps',
        'Immediate results: 10 minutes vs 1-2 weeks',
        'Optimized for old laptops, works offline',
        '10 min',
        'Diagnosis time',
        '(vs 1-2 weeks)',
        '94%',
        'Sensitivity target',
        '(minimize missed cases)',
        '₹350',
        'Total cost per screening',
        '(saves ₹1,450)'
    ]),
    ('Slide 3', [
        'What Makes RuralScan AI Unique',
        '⚡ UNIQUE #1: False Negative Minimization Strategy',
        'We optimize for SENSITIVITY >90% (not just accuracy). Missing a disease kills patients. We accept more false positives to catch every true disease case. Weighted loss + focal loss + adjusted decision thresholds.',
        '🔍 UNIQUE #2: Uncertainty-Aware Predictions',
        'Monte Carlo Dropout runs inference 10x to measure prediction confidence. When model is uncertain (high variance), we flag for mandatory manual review. No other solution admits uncertainty.',
        '📊 UNIQUE #3: Comparative Disease Progression Tracking',
        'Compare current X-ray with patient history. Automated analysis shows "lesion reduced 60%" or "new infiltrates detected." Tracks treatment effectiveness over time. Essential for TB/DR monitoring.',
        '🚫 UNIQUE #4: Pre-Inference Image Quality Gate',
        'AI never sees garbage. Blur detection, exposure checks, orientation validation BEFORE prediction. Rejects bad images with real-time feedback: "Hold camera steady, retake." Prevents false confidence.',
        '🌐 UNIQUE #5: Federated Learning Ready for Multi-Clinic Privacy-Preserving Training',
        'Proof-of-concept: Each clinic trains on local patient data. Only model weights shared (never images). Central server aggregates learning. Scales without compromising privacy.'
    ]),
    ('Slide 4', [
        'Technical Architecture & Innovation',
        'Core Architecture',
        'Dual Models: EfficientNet-B0 for chest X-ray + retinal',
        'Transfer learning from 5 public medical datasets',
        'Baseline CNN comparison (showing 18% improvement)',
        'Grad-CAM on final conv layer for explainability',
        'ONNX export + INT8 quantization (5MB final size)',
        'FastAPI backend, React frontend, PostgreSQL DB',
        'Key Technical Innovations',
        'Focal Loss with class weights [1.0, 3.0, 2.0] for imbalance',
        'Decision threshold tuning (TB: 0.35 vs default 0.5)',
        'Monte Carlo Dropout (n=10) for uncertainty',
        'Aggressive augmentation simulating phone photos',
        'Batch processing for screening camps (50+ patients)',
        'Documented label mapping across incompatible datasets',
        'Training Data: NIH ChestX-ray14 • Shenzhen TB • Montgomery TB • Kaggle Pneumonia • APTOS 2019 DR'
    ]),
    ('Slide 5', [
        'Real-World Impact & User-Centric Design',
        '👨‍⚕️Health Worker Benefits',
        'Visual verification with heatmaps builds trust',
        'Actionable recommendations: medication, referral criteria',
        'Regional language UI (Hindi, Tamil, Bengali, Telugu)',
        'Offline mode with background sync when online',
        'Role-based access: health worker, doctor, admin',
        '🏥Patient Benefits',
        'Simple explanations in local language (no medical jargon)',
        'Visual comparison: normal lung vs diseased lung',
        'Clear next steps: where to go, tests needed, cost estimate',
        'SMS/WhatsApp follow-up reminders for medication',
        'Privacy-first: explicit consent, data deletion rights',
        'Target Performance Metrics',
        'Accuracy: 85-91%',
        'Sensitivity: 90-95%',
        'Inference: <200ms',
        'Model Size: <20MB',
        '⚠️ DECISION-SUPPORT TOOL ONLY • Not a diagnostic device • Requires clinical verification • Not CDSCO approved'
    ]),
    ('Slide 6', [
        'Why RuralScan AI Wins',
        'Technical Excellence',
        'Uncertainty-aware predictions',
        'False negative optimization',
        'Federated learning ready',
        'Real-World Ready',
        'Works on old hardware',
        'Offline capable',
        'Handles poor image quality',
        'User-Centric',
        'Explainable heatmaps',
        'Local language support',
        'Patient-friendly reports',
        'Measurable Impact',
        '10-minute diagnosis  •  94% disease detection  •  ₹1,450 saved per patient  •  70% fewer unnecessary referrals'
    ]),
    ('Slide 7', [
        'Thank You',
        'Questions?'
    ])
]

all_passed = True
for idx, (sname, items) in enumerate(required_sections):
    slide = prs.slides[idx]
    slide_text = ' '.join([p.text for shp in slide.shapes if shp.has_text_frame for p in shp.text_frame.paragraphs])
    for item in items:
        # Normalize whitespace
        item_norm = ' '.join(item.split()).lower()
        slide_norm = ' '.join(slide_text.split()).lower()
        if item_norm not in slide_norm:
            print(f'MISSING in {sname}: {item}')
            all_passed = False

if all_passed:
    print('VERIFICATION SUCCESSFUL: 100% of all required text, topics, bullets, numbers, and disclaimers are present under their exact topics!')
else:
    print('Some items failed verification.')
