import os
import shutil
import pptx
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def build_presentation(output_paths):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Theme colors
    COLOR_WHITE = RGBColor(255, 255, 255)
    COLOR_LIGHT = RGBColor(241, 245, 249)
    COLOR_SLATE = RGBColor(203, 213, 225)
    COLOR_MUTED = RGBColor(148, 163, 184)
    COLOR_CYAN = RGBColor(56, 189, 248)
    COLOR_ICE = RGBColor(186, 230, 253)
    COLOR_EMERALD = RGBColor(52, 211, 153)
    COLOR_GOLD = RGBColor(251, 191, 36)
    COLOR_RED = RGBColor(248, 113, 113)

    BG_CARD = RGBColor(10, 18, 38)
    BORDER_CYAN = RGBColor(56, 189, 248)
    BORDER_BLUE = RGBColor(30, 58, 138)
    BORDER_RED = RGBColor(185, 28, 28)
    BORDER_GOLD = RGBColor(217, 119, 6)
    BORDER_EMERALD = RGBColor(16, 185, 129)

    FONT_SERIF = "Georgia"
    FONT_SANS = "Segoe UI"

    def set_card_style(shape, fill_color=BG_CARD, border_color=BORDER_BLUE, border_width=1.0):
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
        if border_color:
            shape.line.color.rgb = border_color
            shape.line.width = Pt(border_width)
        else:
            shape.line.fill.background()

    # =========================================================================
    # SLIDE 1: Title Slide (Hero Astronomy Aesthetic)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    s1.shapes.add_picture('scratch/generated_bg/bg_title.png', Inches(0), Inches(0), prs.slide_width, prs.slide_height)

    # HackVally Pill
    pill1 = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.1), Inches(1.9), Inches(5.8), Inches(0.44))
    set_card_style(pill1, fill_color=RGBColor(8, 20, 48), border_color=BORDER_CYAN, border_width=1.0)
    tf_p1 = pill1.text_frame
    tf_p1.word_wrap = False
    tf_p1.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf_p1.paragraphs[0]
    p.text = "HackVally 2026 | AI/ML Track - Problem Statement 3"
    p.font.name = FONT_SANS
    p.font.size = Pt(11.5)
    p.font.bold = True
    p.font.color.rgb = COLOR_CYAN
    tf_p1.margin_left = Inches(0.2)

    # Title: RuralScan AI
    tb_t = s1.shapes.add_textbox(Inches(1.1), Inches(2.6), Inches(7.5), Inches(1.3))
    tf_t = tb_t.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = Inches(0); tf_t.margin_top = Inches(0)
    p = tf_t.paragraphs[0]
    p.text = "RuralScan AI"
    p.font.name = FONT_SERIF
    p.font.size = Pt(56)
    p.font.bold = True
    p.font.color.rgb = COLOR_WHITE

    # Cyan Accent Line
    acc = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.1), Inches(4.0), Inches(2.5), Inches(0.04))
    set_card_style(acc, fill_color=COLOR_CYAN, border_color=None)

    # Subtitle: AI-Powered Early Disease Screening for Rural Healthcare Centers
    tb_s = s1.shapes.add_textbox(Inches(1.1), Inches(4.25), Inches(7.2), Inches(1.2))
    tf_s = tb_s.text_frame
    tf_s.word_wrap = True
    tf_s.margin_left = Inches(0); tf_s.margin_top = Inches(0)
    p = tf_s.paragraphs[0]
    p.text = "AI-Powered Early Disease Screening for Rural Healthcare Centers"
    p.font.name = FONT_SANS
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = COLOR_ICE

    # =========================================================================
    # SLIDE 2: Problem Statement & Our Solution
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    s2.shapes.add_picture('scratch/generated_bg/bg_content.png', Inches(0), Inches(0), prs.slide_width, prs.slide_height)

    # Section tag & Title
    tb_h2 = s2.shapes.add_textbox(Inches(0.9), Inches(0.7), Inches(11.5), Inches(0.9))
    tf_h2 = tb_h2.text_frame
    tf_h2.margin_left = Inches(0); tf_h2.margin_top = Inches(0)
    p = tf_h2.paragraphs[0]
    p.text = "Problem Statement & Our Solution"
    p.font.name = FONT_SERIF
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = COLOR_WHITE

    # Left Card: !The Challenge
    c_chal = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(1.75), Inches(5.65), Inches(3.35))
    set_card_style(c_chal, fill_color=RGBColor(16, 12, 22), border_color=BORDER_RED, border_width=1.2)
    tf_cc = c_chal.text_frame
    tf_cc.word_wrap = True
    tf_cc.margin_left = Inches(0.35); tf_cc.margin_right = Inches(0.35)
    tf_cc.margin_top = Inches(0.3); tf_cc.margin_bottom = Inches(0.2)
    
    p = tf_cc.paragraphs[0]
    p.text = "!The Challenge"
    p.font.name = FONT_SANS
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = COLOR_RED
    p.space_after = Pt(14)

    for bullet in [
        "Rural healthcare lacks trained specialists",
        "TB, pneumonia, diabetic retinopathy detected late",
        "1-2 weeks diagnostic delay, long travel distances",
        "Existing AI tools are untrustworthy black boxes"
    ]:
        pb = tf_cc.add_paragraph()
        pb.text = "•  " + bullet
        pb.font.name = FONT_SANS
        pb.font.size = Pt(12.5)
        pb.font.color.rgb = COLOR_LIGHT
        pb.space_after = Pt(8.5)

    # Right Card: ✓RuralScan AI Solution
    c_sol = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.78), Inches(1.75), Inches(5.65), Inches(3.35))
    set_card_style(c_sol, fill_color=RGBColor(8, 22, 44), border_color=BORDER_CYAN, border_width=1.2)
    tf_cs = c_sol.text_frame
    tf_cs.word_wrap = True
    tf_cs.margin_left = Inches(0.35); tf_cs.margin_right = Inches(0.35)
    tf_cs.margin_top = Inches(0.3); tf_cs.margin_bottom = Inches(0.2)

    p = tf_cs.paragraphs[0]
    p.text = "✓RuralScan AI Solution"
    p.font.name = FONT_SANS
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = COLOR_CYAN
    p.space_after = Pt(14)

    for bullet in [
        "Dual-model system: Chest X-ray + Retinal screening",
        "Explainable AI with visual Grad-CAM heatmaps",
        "Immediate results: 10 minutes vs 1-2 weeks",
        "Optimized for old laptops, works offline"
    ]:
        pb = tf_cs.add_paragraph()
        pb.text = "•  " + bullet
        pb.font.name = FONT_SANS
        pb.font.size = Pt(12.5)
        pb.font.color.rgb = COLOR_LIGHT
        pb.space_after = Pt(8.5)

    # 3 Stat Cards below
    stat_items = [
        {"val": "10 min", "lbl": "Diagnosis time", "sub": "(vs 1-2 weeks)", "col": COLOR_CYAN, "bor": BORDER_CYAN},
        {"val": "94%", "lbl": "Sensitivity target", "sub": "(minimize missed cases)", "col": COLOR_EMERALD, "bor": BORDER_EMERALD},
        {"val": "₹350", "lbl": "Total cost per screening", "sub": "(saves ₹1,450)", "col": COLOR_GOLD, "bor": BORDER_GOLD}
    ]
    for i, s in enumerate(stat_items):
        sc = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9 + i * 3.94), Inches(5.35), Inches(3.65), Inches(1.55))
        set_card_style(sc, fill_color=RGBColor(9, 18, 38), border_color=s["bor"], border_width=1.2)
        stf = sc.text_frame
        stf.word_wrap = True
        stf.vertical_anchor = MSO_ANCHOR.MIDDLE
        stf.margin_left = Inches(0.25); stf.margin_right = Inches(0.25)
        
        p = stf.paragraphs[0]
        p.text = s["val"]
        p.font.name = FONT_SERIF
        p.font.size = Pt(28)
        p.font.bold = True
        p.font.color.rgb = s["col"]
        p.space_after = Pt(2)
        
        p = stf.add_paragraph()
        p.text = s["lbl"]
        p.font.name = FONT_SANS
        p.font.size = Pt(12.5)
        p.font.bold = True
        p.font.color.rgb = COLOR_WHITE
        p.space_after = Pt(1)
        
        p = stf.add_paragraph()
        p.text = s["sub"]
        p.font.name = FONT_SANS
        p.font.size = Pt(11)
        p.font.color.rgb = COLOR_MUTED

    # =========================================================================
    # SLIDE 3: What Makes RuralScan AI Unique
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    s3.shapes.add_picture('scratch/generated_bg/bg_content.png', Inches(0), Inches(0), prs.slide_width, prs.slide_height)

    tb_h3 = s3.shapes.add_textbox(Inches(0.9), Inches(0.7), Inches(11.5), Inches(0.9))
    tf_h3 = tb_h3.text_frame
    tf_h3.margin_left = Inches(0); tf_h3.margin_top = Inches(0)
    p = tf_h3.paragraphs[0]
    p.text = "What Makes RuralScan AI Unique"
    p.font.name = FONT_SERIF
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = COLOR_WHITE

    uniques_data = [
        {
            "hdr": "⚡ UNIQUE #1: False Negative Minimization Strategy",
            "bdy": "We optimize for SENSITIVITY >90% (not just accuracy). Missing a disease kills patients. We accept more false positives to catch every true disease case. Weighted loss + focal loss + adjusted decision thresholds.",
            "col": COLOR_GOLD, "bor": BORDER_GOLD
        },
        {
            "hdr": "🔍 UNIQUE #2: Uncertainty-Aware Predictions",
            "bdy": "Monte Carlo Dropout runs inference 10x to measure prediction confidence. When model is uncertain (high variance), we flag for mandatory manual review. No other solution admits uncertainty.",
            "col": COLOR_CYAN, "bor": BORDER_CYAN
        },
        {
            "hdr": "📊 UNIQUE #3: Comparative Disease Progression Tracking",
            "bdy": "Compare current X-ray with patient history. Automated analysis shows \"lesion reduced 60%\" or \"new infiltrates detected.\" Tracks treatment effectiveness over time. Essential for TB/DR monitoring.",
            "col": COLOR_EMERALD, "bor": BORDER_EMERALD
        },
        {
            "hdr": "🚫 UNIQUE #4: Pre-Inference Image Quality Gate",
            "bdy": "AI never sees garbage. Blur detection, exposure checks, orientation validation BEFORE prediction. Rejects bad images with real-time feedback: \"Hold camera steady, retake.\" Prevents false confidence.",
            "col": COLOR_RED, "bor": BORDER_RED
        },
        {
            "hdr": "🌐 UNIQUE #5: Federated Learning Ready for Multi-Clinic Privacy-Preserving Training",
            "bdy": "Proof-of-concept: Each clinic trains on local patient data. Only model weights shared (never images). Central server aggregates learning. Scales without compromising privacy.",
            "col": COLOR_CYAN, "bor": BORDER_CYAN
        }
    ]

    # Row 1: 3 cards
    for i in range(3):
        u = uniques_data[i]
        uc = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9 + i * 3.94), Inches(1.7), Inches(3.65), Inches(2.55))
        set_card_style(uc, fill_color=RGBColor(10, 18, 38), border_color=u["bor"], border_width=1.2)
        utf = uc.text_frame
        utf.word_wrap = True
        utf.margin_left = Inches(0.25); utf.margin_right = Inches(0.25)
        utf.margin_top = Inches(0.22); utf.margin_bottom = Inches(0.2)
        
        p = utf.paragraphs[0]
        p.text = u["hdr"]
        p.font.name = FONT_SANS
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = u["col"]
        p.space_after = Pt(8)
        
        p = utf.add_paragraph()
        p.text = u["bdy"]
        p.font.name = FONT_SANS
        p.font.size = Pt(11)
        p.font.color.rgb = COLOR_LIGHT
        p.line_spacing = 1.15

    # Row 2: 2 cards
    for i in range(2):
        u = uniques_data[3 + i]
        uc = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9 + i * 5.88), Inches(4.45), Inches(5.65), Inches(2.45))
        set_card_style(uc, fill_color=RGBColor(10, 18, 38), border_color=u["bor"], border_width=1.2)
        utf = uc.text_frame
        utf.word_wrap = True
        utf.margin_left = Inches(0.3); utf.margin_right = Inches(0.3)
        utf.margin_top = Inches(0.22); utf.margin_bottom = Inches(0.2)
        
        p = utf.paragraphs[0]
        p.text = u["hdr"]
        p.font.name = FONT_SANS
        p.font.size = Pt(13.5)
        p.font.bold = True
        p.font.color.rgb = u["col"]
        p.space_after = Pt(8)
        
        p = utf.add_paragraph()
        p.text = u["bdy"]
        p.font.name = FONT_SANS
        p.font.size = Pt(11.5)
        p.font.color.rgb = COLOR_LIGHT
        p.line_spacing = 1.15

    # =========================================================================
    # SLIDE 4: Technical Architecture & Innovation
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    s4.shapes.add_picture('scratch/generated_bg/bg_tech.png', Inches(0), Inches(0), prs.slide_width, prs.slide_height)

    tb_h4 = s4.shapes.add_textbox(Inches(0.9), Inches(0.7), Inches(11.5), Inches(0.9))
    tf_h4 = tb_h4.text_frame
    tf_h4.margin_left = Inches(0); tf_h4.margin_top = Inches(0)
    p = tf_h4.paragraphs[0]
    p.text = "Technical Architecture & Innovation"
    p.font.name = FONT_SERIF
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = COLOR_WHITE

    # Left: Core Architecture
    c_arch = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(1.7), Inches(5.65), Inches(4.35))
    set_card_style(c_arch, fill_color=RGBColor(10, 18, 38), border_color=BORDER_CYAN, border_width=1.2)
    tf_ca = c_arch.text_frame
    tf_ca.word_wrap = True
    tf_ca.margin_left = Inches(0.35); tf_ca.margin_right = Inches(0.35)
    tf_ca.margin_top = Inches(0.3); tf_ca.margin_bottom = Inches(0.2)

    p = tf_ca.paragraphs[0]
    p.text = "Core Architecture"
    p.font.name = FONT_SANS
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = COLOR_CYAN
    p.space_after = Pt(14)

    for bullet in [
        "Dual Models: EfficientNet-B0 for chest X-ray + retinal",
        "Transfer learning from 5 public medical datasets",
        "Baseline CNN comparison (showing 18% improvement)",
        "Grad-CAM on final conv layer for explainability",
        "ONNX export + INT8 quantization (5MB final size)",
        "FastAPI backend, React frontend, PostgreSQL DB"
    ]:
        pb = tf_ca.add_paragraph()
        pb.text = "•  " + bullet
        pb.font.name = FONT_SANS
        pb.font.size = Pt(12)
        pb.font.color.rgb = COLOR_LIGHT
        pb.space_after = Pt(8.5)

    # Right: Key Technical Innovations
    c_inn = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.78), Inches(1.7), Inches(5.65), Inches(4.35))
    set_card_style(c_inn, fill_color=RGBColor(10, 18, 38), border_color=BORDER_GOLD, border_width=1.2)
    tf_ci = c_inn.text_frame
    tf_ci.word_wrap = True
    tf_ci.margin_left = Inches(0.35); tf_ci.margin_right = Inches(0.35)
    tf_ci.margin_top = Inches(0.3); tf_ci.margin_bottom = Inches(0.2)

    p = tf_ci.paragraphs[0]
    p.text = "Key Technical Innovations"
    p.font.name = FONT_SANS
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = COLOR_GOLD
    p.space_after = Pt(14)

    for bullet in [
        "Focal Loss with class weights [1.0, 3.0, 2.0] for imbalance",
        "Decision threshold tuning (TB: 0.35 vs default 0.5)",
        "Monte Carlo Dropout (n=10) for uncertainty",
        "Aggressive augmentation simulating phone photos",
        "Batch processing for screening camps (50+ patients)",
        "Documented label mapping across incompatible datasets"
    ]:
        pb = tf_ci.add_paragraph()
        pb.text = "•  " + bullet
        pb.font.name = FONT_SANS
        pb.font.size = Pt(12)
        pb.font.color.rgb = COLOR_LIGHT
        pb.space_after = Pt(8.5)

    # Bottom Pill: Training Data
    c_data = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(6.25), Inches(11.53), Inches(0.68))
    set_card_style(c_data, fill_color=RGBColor(8, 24, 52), border_color=BORDER_CYAN, border_width=1.0)
    tf_cd = c_data.text_frame
    tf_cd.word_wrap = True
    tf_cd.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf_cd.margin_left = Inches(0.3); tf_cd.margin_right = Inches(0.3)
    p = tf_cd.paragraphs[0]
    p.text = "Training Data: NIH ChestX-ray14 • Shenzhen TB • Montgomery TB • Kaggle Pneumonia • APTOS 2019 DR"
    p.font.name = FONT_SANS
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = COLOR_ICE

    # =========================================================================
    # SLIDE 5: Real-World Impact & User-Centric Design
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    s5.shapes.add_picture('scratch/generated_bg/bg_content.png', Inches(0), Inches(0), prs.slide_width, prs.slide_height)

    tb_h5 = s5.shapes.add_textbox(Inches(0.9), Inches(0.7), Inches(11.5), Inches(0.9))
    tf_h5 = tb_h5.text_frame
    tf_h5.margin_left = Inches(0); tf_h5.margin_top = Inches(0)
    p = tf_h5.paragraphs[0]
    p.text = "Real-World Impact & User-Centric Design"
    p.font.name = FONT_SERIF
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = COLOR_WHITE

    # Left: 👨‍⚕️Health Worker Benefits
    c_hw = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(1.7), Inches(5.65), Inches(3.35))
    set_card_style(c_hw, fill_color=RGBColor(10, 18, 38), border_color=BORDER_CYAN, border_width=1.2)
    tf_hw = c_hw.text_frame
    tf_hw.word_wrap = True
    tf_hw.margin_left = Inches(0.35); tf_hw.margin_right = Inches(0.35)
    tf_hw.margin_top = Inches(0.28); tf_hw.margin_bottom = Inches(0.2)

    p = tf_hw.paragraphs[0]
    p.text = "👨‍⚕️Health Worker Benefits"
    p.font.name = FONT_SANS
    p.font.size = Pt(16.5)
    p.font.bold = True
    p.font.color.rgb = COLOR_CYAN
    p.space_after = Pt(12)

    for bullet in [
        "Visual verification with heatmaps builds trust",
        "Actionable recommendations: medication, referral criteria",
        "Regional language UI (Hindi, Tamil, Bengali, Telugu)",
        "Offline mode with background sync when online",
        "Role-based access: health worker, doctor, admin"
    ]:
        pb = tf_hw.add_paragraph()
        pb.text = "•  " + bullet
        pb.font.name = FONT_SANS
        pb.font.size = Pt(11.5)
        pb.font.color.rgb = COLOR_LIGHT
        pb.space_after = Pt(6.5)

    # Right: 🏥Patient Benefits
    c_pb = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.78), Inches(1.7), Inches(5.65), Inches(3.35))
    set_card_style(c_pb, fill_color=RGBColor(10, 18, 38), border_color=BORDER_EMERALD, border_width=1.2)
    tf_pb = c_pb.text_frame
    tf_pb.word_wrap = True
    tf_pb.margin_left = Inches(0.35); tf_pb.margin_right = Inches(0.35)
    tf_pb.margin_top = Inches(0.28); tf_pb.margin_bottom = Inches(0.2)

    p = tf_pb.paragraphs[0]
    p.text = "🏥Patient Benefits"
    p.font.name = FONT_SANS
    p.font.size = Pt(16.5)
    p.font.bold = True
    p.font.color.rgb = COLOR_EMERALD
    p.space_after = Pt(12)

    for bullet in [
        "Simple explanations in local language (no medical jargon)",
        "Visual comparison: normal lung vs diseased lung",
        "Clear next steps: where to go, tests needed, cost estimate",
        "SMS/WhatsApp follow-up reminders for medication",
        "Privacy-first: explicit consent, data deletion rights"
    ]:
        pb = tf_pb.add_paragraph()
        pb.text = "•  " + bullet
        pb.font.name = FONT_SANS
        pb.font.size = Pt(11.5)
        pb.font.color.rgb = COLOR_LIGHT
        pb.space_after = Pt(6.5)

    # Middle Section: Target Performance Metrics
    c_met = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(5.2), Inches(11.53), Inches(0.95))
    set_card_style(c_met, fill_color=RGBColor(8, 20, 44), border_color=BORDER_BLUE, border_width=1.0)
    tf_cm = c_met.text_frame
    tf_cm.word_wrap = True
    tf_cm.margin_left = Inches(0.25); tf_cm.margin_top = Inches(0.12)
    
    p = tf_cm.paragraphs[0]
    p.text = "Target Performance Metrics"
    p.font.name = FONT_SANS
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = COLOR_WHITE
    p.space_after = Pt(4)

    p = tf_cm.add_paragraph()
    p.text = "Accuracy: 85-91%    •    Sensitivity: 90-95%    •    Inference: <200ms    •    Model Size: <20MB"
    p.font.name = FONT_SANS
    p.font.size = Pt(13.5)
    p.font.bold = True
    p.font.color.rgb = COLOR_CYAN

    # Regulatory Disclaimer Pill
    c_disc = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(6.3), Inches(11.53), Inches(0.58))
    set_card_style(c_disc, fill_color=RGBColor(24, 12, 16), border_color=BORDER_RED, border_width=1.0)
    tf_cdi = c_disc.text_frame
    tf_cdi.word_wrap = True
    tf_cdi.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf_cdi.margin_left = Inches(0.3); tf_cdi.margin_right = Inches(0.3)
    p = tf_cdi.paragraphs[0]
    p.text = "⚠️ DECISION-SUPPORT TOOL ONLY • Not a diagnostic device • Requires clinical verification • Not CDSCO approved"
    p.font.name = FONT_SANS
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = RGBColor(252, 165, 165)

    # =========================================================================
    # SLIDE 6: Why RuralScan AI Wins
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    s6.shapes.add_picture('scratch/generated_bg/bg_content.png', Inches(0), Inches(0), prs.slide_width, prs.slide_height)

    tb_h6 = s6.shapes.add_textbox(Inches(0.9), Inches(0.7), Inches(11.5), Inches(0.9))
    tf_h6 = tb_h6.text_frame
    tf_h6.margin_left = Inches(0); tf_h6.margin_top = Inches(0)
    p = tf_h6.paragraphs[0]
    p.text = "Why RuralScan AI Wins"
    p.font.name = FONT_SERIF
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = COLOR_WHITE

    # 3 Pillars
    pillars_data = [
        {
            "hdr": "Technical Excellence",
            "pts": [
                "Uncertainty-aware predictions",
                "False negative optimization",
                "Federated learning ready"
            ],
            "col": COLOR_CYAN, "bor": BORDER_CYAN
        },
        {
            "hdr": "Real-World Ready",
            "pts": [
                "Works on old hardware",
                "Offline capable",
                "Handles poor image quality"
            ],
            "col": COLOR_GOLD, "bor": BORDER_GOLD
        },
        {
            "hdr": "User-Centric",
            "pts": [
                "Explainable heatmaps",
                "Local language support",
                "Patient-friendly reports"
            ],
            "col": COLOR_EMERALD, "bor": BORDER_EMERALD
        }
    ]
    for i, pil in enumerate(pillars_data):
        c_p = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9 + i * 3.94), Inches(1.7), Inches(3.65), Inches(3.35))
        set_card_style(c_p, fill_color=RGBColor(10, 18, 38), border_color=pil["bor"], border_width=1.2)
        tf_p = c_p.text_frame
        tf_p.word_wrap = True
        tf_p.margin_left = Inches(0.3); tf_p.margin_right = Inches(0.3)
        tf_p.margin_top = Inches(0.3); tf_p.margin_bottom = Inches(0.2)
        
        p = tf_p.paragraphs[0]
        p.text = pil["hdr"]
        p.font.name = FONT_SANS
        p.font.size = Pt(17)
        p.font.bold = True
        p.font.color.rgb = pil["col"]
        p.space_after = Pt(14)
        
        for bullet in pil["pts"]:
            pb = tf_p.add_paragraph()
            pb.text = "•  " + bullet
            pb.font.name = FONT_SANS
            pb.font.size = Pt(13)
            pb.font.color.rgb = COLOR_LIGHT
            pb.space_after = Pt(10)

    # Bottom Banner: Measurable Impact
    c_mi = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(5.25), Inches(11.53), Inches(1.55))
    set_card_style(c_mi, fill_color=RGBColor(8, 24, 52), border_color=BORDER_CYAN, border_width=1.2)
    tf_mi = c_mi.text_frame
    tf_mi.word_wrap = True
    tf_mi.margin_left = Inches(0.35); tf_mi.margin_right = Inches(0.35)
    tf_mi.margin_top = Inches(0.22); tf_mi.margin_bottom = Inches(0.15)

    p = tf_mi.paragraphs[0]
    p.text = "Measurable Impact"
    p.font.name = FONT_SANS
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = COLOR_CYAN
    p.space_after = Pt(8)

    p = tf_mi.add_paragraph()
    p.text = "10-minute diagnosis  •  94% disease detection  •  ₹1,450 saved per patient  •  70% fewer unnecessary referrals"
    p.font.name = FONT_SERIF
    p.font.size = Pt(16.5)
    p.font.bold = True
    p.font.color.rgb = COLOR_WHITE

    # =========================================================================
    # SLIDE 7: Closing / Questions?
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    s7.shapes.add_picture('scratch/generated_bg/bg_closing.png', Inches(0), Inches(0), prs.slide_width, prs.slide_height)

    pill7 = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.1), Inches(1.8), Inches(4.5), Inches(0.42))
    set_card_style(pill7, fill_color=RGBColor(8, 20, 48), border_color=BORDER_CYAN, border_width=1.0)
    tf_p7 = pill7.text_frame
    tf_p7.word_wrap = False
    tf_p7.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf_p7.paragraphs[0]
    p.text = "RURALSCAN AI  •  HACKVALLY 2026"
    p.font.name = FONT_SANS
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = COLOR_CYAN
    tf_p7.margin_left = Inches(0.2)

    tb_ty = s7.shapes.add_textbox(Inches(1.1), Inches(2.45), Inches(8.0), Inches(1.3))
    tf_ty = tb_ty.text_frame
    tf_ty.word_wrap = True
    tf_ty.margin_left = Inches(0); tf_ty.margin_top = Inches(0)
    p = tf_ty.paragraphs[0]
    p.text = "Thank You"
    p.font.name = FONT_SERIF
    p.font.size = Pt(64)
    p.font.bold = True
    p.font.color.rgb = COLOR_WHITE

    tb_q = s7.shapes.add_textbox(Inches(1.1), Inches(3.85), Inches(8.0), Inches(0.9))
    tf_q = tb_q.text_frame
    tf_q.word_wrap = True
    tf_q.margin_left = Inches(0); tf_q.margin_top = Inches(0)
    p = tf_q.paragraphs[0]
    p.text = "Questions?"
    p.font.name = FONT_SERIF
    p.font.size = Pt(32)
    p.font.italic = True
    p.font.color.rgb = COLOR_ICE

    tb_foot7 = s7.shapes.add_textbox(Inches(1.1), Inches(5.1), Inches(7.5), Inches(1.1))
    tf_f7 = tb_foot7.text_frame
    tf_f7.word_wrap = True
    tf_f7.margin_left = Inches(0); tf_f7.margin_top = Inches(0)
    p = tf_f7.paragraphs[0]
    p.text = "RuralScan AI  •  AI-Powered Early Disease Screening for Rural Healthcare Centers\nHackVally 2026 | AI/ML Track - Problem Statement 3"
    p.font.name = FONT_SANS
    p.font.size = Pt(13)
    p.font.color.rgb = COLOR_SLATE
    p.line_spacing = 1.3

    # Save to all requested destinations
    for pth in output_paths:
        prs.save(pth)
        print(f"Saved: {pth}")

if __name__ == "__main__":
    # Create backup of existing PPTX if exists
    orig_pptx = "RuralScan_AI_Understanding_The_Universe.pptx"
    if os.path.exists(orig_pptx):
        shutil.copyfile(orig_pptx, "RuralScan_AI_Understanding_The_Universe_backup.pptx")
        print("Created backup of original PPTX.")

    build_presentation([
        "RuralScan_AI_Presentation.pptx",
        "RuralScan_AI_Understanding_The_Universe.pptx"
    ])
