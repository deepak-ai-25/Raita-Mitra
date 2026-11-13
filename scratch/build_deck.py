import os
import pptx
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def create_deck(output_path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]
    
    # Palette definition
    COLOR_WHITE = RGBColor(255, 255, 255)
    COLOR_LIGHT = RGBColor(241, 245, 249)
    COLOR_MUTED = RGBColor(148, 163, 184)
    COLOR_SLATE = RGBColor(203, 213, 225)
    COLOR_CYAN = RGBColor(56, 189, 248)
    COLOR_ICE = RGBColor(186, 230, 253)
    COLOR_EMERALD = RGBColor(52, 211, 153)
    COLOR_GOLD = RGBColor(251, 191, 36)
    COLOR_RED = RGBColor(248, 113, 113)
    
    BG_CARD = RGBColor(10, 18, 38)
    BORDER_CARD = RGBColor(30, 58, 138)
    BORDER_CYAN = RGBColor(56, 189, 248)
    BORDER_RED = RGBColor(185, 28, 28)
    BORDER_GOLD = RGBColor(217, 119, 6)
    BORDER_EMERALD = RGBColor(16, 185, 129)
    
    FONT_SERIF = "Georgia"
    FONT_SANS = "Segoe UI"
    
    def set_card_style(shape, fill_color=BG_CARD, border_color=BORDER_CARD, border_width=1.0):
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
        if border_color:
            shape.line.color.rgb = border_color
            shape.line.width = Pt(border_width)
        else:
            shape.line.fill.background()

    # =========================================================================
    # SLIDE 1: Title Slide
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    s1.shapes.add_picture('scratch/generated_bg/bg_title.png', Inches(0), Inches(0), prs.slide_width, prs.slide_height)
    
    # Badge Pill: HackVally 2026
    pill = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.1), Inches(1.7), Inches(5.8), Inches(0.45))
    set_card_style(pill, fill_color=RGBColor(8, 20, 48), border_color=BORDER_CYAN, border_width=1.0)
    tf_pill = pill.text_frame
    tf_pill.word_wrap = True
    tf_pill.vertical_anchor = MSO_ANCHOR.MIDDLE
    p_pill = tf_pill.paragraphs[0]
    p_pill.text = "HackVally 2026 | AI/ML Track - Problem Statement 3"
    p_pill.alignment = PP_ALIGN.LEFT
    p_pill.font.name = FONT_SANS
    p_pill.font.size = Pt(11.5)
    p_pill.font.bold = True
    p_pill.font.color.rgb = COLOR_CYAN
    tf_pill.margin_left = Inches(0.2)
    
    # Title: RuralScan AI
    tb_title = s1.shapes.add_textbox(Inches(1.1), Inches(2.35), Inches(7.5), Inches(1.3))
    tf_title = tb_title.text_frame
    tf_title.word_wrap = True
    tf_title.margin_left = Inches(0)
    tf_title.margin_top = Inches(0)
    p_title = tf_title.paragraphs[0]
    p_title.text = "RuralScan AI"
    p_title.font.name = FONT_SERIF
    p_title.font.size = Pt(56)
    p_title.font.bold = True
    p_title.font.color.rgb = COLOR_WHITE
    
    # Accent cyan line below title
    acc_line = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.1), Inches(3.75), Inches(2.2), Inches(0.04))
    set_card_style(acc_line, fill_color=COLOR_CYAN, border_color=None)
    
    # Subtitle: AI-Powered Early Disease Screening for Rural Healthcare Centers
    tb_sub = s1.shapes.add_textbox(Inches(1.1), Inches(4.0), Inches(7.2), Inches(1.1))
    tf_sub = tb_sub.text_frame
    tf_sub.word_wrap = True
    tf_sub.margin_left = Inches(0)
    tf_sub.margin_top = Inches(0)
    p_sub = tf_sub.paragraphs[0]
    p_sub.text = "AI-Powered Early Disease Screening for Rural Healthcare Centers"
    p_sub.font.name = FONT_SANS
    p_sub.font.size = Pt(20)
    p_sub.font.bold = True
    p_sub.font.color.rgb = COLOR_ICE
    
    # Feature overview tags
    features = ["Chest X-Ray & Retinal AI", "Grad-CAM Heatmaps", "Works 100% Offline", "Monte Carlo Uncertainty"]
    for i, feat in enumerate(features):
        fx = Inches(1.1 + (i % 2) * 3.5)
        fy = Inches(5.25 + (i // 2) * 0.52)
        f_pill = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, fx, fy, Inches(3.3), Inches(0.42))
        set_card_style(f_pill, fill_color=RGBColor(10, 22, 45), border_color=RGBColor(30, 58, 110), border_width=1.0)
        ftf = f_pill.text_frame
        ftf.word_wrap = False
        ftf.vertical_anchor = MSO_ANCHOR.MIDDLE
        fp = ftf.paragraphs[0]
        fp.text = "✦  " + feat
        fp.font.name = FONT_SANS
        fp.font.size = Pt(11)
        fp.font.color.rgb = COLOR_SLATE
        ftf.margin_left = Inches(0.15)
        
    # Footer info
    tb_foot = s1.shapes.add_textbox(Inches(1.1), Inches(6.55), Inches(8.0), Inches(0.5))
    tf_foot = tb_foot.text_frame
    p_foot = tf_foot.paragraphs[0]
    p_foot.text = "AI assists clinical decision-making  •  Designed for resource-limited primary health centers"
    p_foot.font.name = FONT_SANS
    p_foot.font.size = Pt(10.5)
    p_foot.font.color.rgb = COLOR_MUTED

    # =========================================================================
    # SLIDE 2: Problem Statement & Our Solution
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    s2.shapes.add_picture('scratch/generated_bg/bg_content.png', Inches(0), Inches(0), prs.slide_width, prs.slide_height)
    
    # Header zone
    tb_sec2 = s2.shapes.add_textbox(Inches(0.9), Inches(0.55), Inches(11.5), Inches(0.35))
    tf_sec2 = tb_sec2.text_frame
    tf_sec2.margin_left = Inches(0); tf_sec2.margin_top = Inches(0)
    p_sec2 = tf_sec2.paragraphs[0]
    p_sec2.text = "01  /  DIAGNOSTIC LANDSCAPE"
    p_sec2.font.name = FONT_SANS
    p_sec2.font.size = Pt(10)
    p_sec2.font.bold = True
    p_sec2.font.color.rgb = COLOR_CYAN
    
    tb_head2 = s2.shapes.add_textbox(Inches(0.9), Inches(0.85), Inches(11.5), Inches(0.75))
    tf_head2 = tb_head2.text_frame
    tf_head2.margin_left = Inches(0); tf_head2.margin_top = Inches(0)
    p_head2 = tf_head2.paragraphs[0]
    p_head2.text = "Problem Statement & Our Solution"
    p_head2.font.name = FONT_SERIF
    p_head2.font.size = Pt(30)
    p_head2.font.bold = True
    p_head2.font.color.rgb = COLOR_WHITE
    
    # Left Card: !The Challenge
    card_chal = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(1.7), Inches(5.65), Inches(3.45))
    set_card_style(card_chal, fill_color=RGBColor(16, 12, 22), border_color=BORDER_RED, border_width=1.2)
    tf_c = card_chal.text_frame
    tf_c.word_wrap = True
    tf_c.margin_left = Inches(0.35); tf_c.margin_right = Inches(0.35)
    tf_c.margin_top = Inches(0.3); tf_c.margin_bottom = Inches(0.2)
    
    pc_h = tf_c.paragraphs[0]
    pc_h.text = "!The Challenge"
    pc_h.font.name = FONT_SANS
    pc_h.font.size = Pt(18)
    pc_h.font.bold = True
    pc_h.font.color.rgb = COLOR_RED
    pc_h.space_after = Pt(14)
    
    chal_bullets = [
        "Rural healthcare lacks trained specialists",
        "TB, pneumonia, diabetic retinopathy detected late",
        "1-2 weeks diagnostic delay, long travel distances",
        "Existing AI tools are untrustworthy black boxes"
    ]
    for b in chal_bullets:
        pb = tf_c.add_paragraph()
        pb.text = "•  " + b
        pb.font.name = FONT_SANS
        pb.font.size = Pt(12.5)
        pb.font.color.rgb = COLOR_LIGHT
        pb.space_after = Pt(9)
        
    # Right Card: ✓RuralScan AI Solution
    card_sol = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.78), Inches(1.7), Inches(5.65), Inches(3.45))
    set_card_style(card_sol, fill_color=RGBColor(8, 22, 42), border_color=BORDER_CYAN, border_width=1.2)
    tf_s = card_sol.text_frame
    tf_s.word_wrap = True
    tf_s.margin_left = Inches(0.35); tf_s.margin_right = Inches(0.35)
    tf_s.margin_top = Inches(0.3); tf_s.margin_bottom = Inches(0.2)
    
    ps_h = tf_s.paragraphs[0]
    ps_h.text = "✓RuralScan AI Solution"
    ps_h.font.name = FONT_SANS
    ps_h.font.size = Pt(18)
    ps_h.font.bold = True
    ps_h.font.color.rgb = COLOR_CYAN
    ps_h.space_after = Pt(14)
    
    sol_bullets = [
        "Dual-model system: Chest X-ray + Retinal screening",
        "Explainable AI with visual Grad-CAM heatmaps",
        "Immediate results: 10 minutes vs 1-2 weeks",
        "Optimized for old laptops, works offline"
    ]
    for b in sol_bullets:
        pb = tf_s.add_paragraph()
        pb.text = "•  " + b
        pb.font.name = FONT_SANS
        pb.font.size = Pt(12.5)
        pb.font.color.rgb = COLOR_LIGHT
        pb.space_after = Pt(9)

    # 3 Stat Cards across bottom
    stats_data = [
        {"val": "10 min", "label": "Diagnosis time", "sub": "(vs 1-2 weeks)", "color": COLOR_CYAN, "border": BORDER_CYAN},
        {"val": "94%", "label": "Sensitivity target", "sub": "(minimize missed cases)", "color": COLOR_EMERALD, "border": BORDER_EMERALD},
        {"val": "₹350", "label": "Total cost per screening", "sub": "(saves ₹1,450)", "color": COLOR_GOLD, "border": BORDER_GOLD}
    ]
    for i, st in enumerate(stats_data):
        sx = Inches(0.9 + i * 3.94)
        sy = Inches(5.35)
        sw = Inches(3.65)
        sh = Inches(1.6)
        scard = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, sx, sy, sw, sh)
        set_card_style(scard, fill_color=RGBColor(9, 18, 38), border_color=st["border"], border_width=1.2)
        stf = scard.text_frame
        stf.word_wrap = True
        stf.vertical_anchor = MSO_ANCHOR.MIDDLE
        stf.margin_left = Inches(0.25); stf.margin_right = Inches(0.25)
        
        p1 = stf.paragraphs[0]
        p1.text = st["val"]
        p1.font.name = FONT_SERIF
        p1.font.size = Pt(28)
        p1.font.bold = True
        p1.font.color.rgb = st["color"]
        p1.space_after = Pt(2)
        
        p2 = stf.add_paragraph()
        p2.text = st["label"]
        p2.font.name = FONT_SANS
        p2.font.size = Pt(12.5)
        p2.font.bold = True
        p2.font.color.rgb = COLOR_WHITE
        p2.space_after = Pt(1)
        
        p3 = stf.add_paragraph()
        p3.text = st["sub"]
        p3.font.name = FONT_SANS
        p3.font.size = Pt(11)
        p3.font.color.rgb = COLOR_MUTED

    # =========================================================================
    # SLIDE 3: What Makes RuralScan AI Unique
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    s3.shapes.add_picture('scratch/generated_bg/bg_content.png', Inches(0), Inches(0), prs.slide_width, prs.slide_height)
    
    tb_sec3 = s3.shapes.add_textbox(Inches(0.9), Inches(0.55), Inches(11.5), Inches(0.35))
    tf_sec3 = tb_sec3.text_frame
    tf_sec3.margin_left = Inches(0); tf_sec3.margin_top = Inches(0)
    p_sec3 = tf_sec3.paragraphs[0]
    p_sec3.text = "02  /  KEY DIFFERENTIATORS"
    p_sec3.font.name = FONT_SANS
    p_sec3.font.size = Pt(10)
    p_sec3.font.bold = True
    p_sec3.font.color.rgb = COLOR_CYAN
    
    tb_head3 = s3.shapes.add_textbox(Inches(0.9), Inches(0.85), Inches(11.5), Inches(0.75))
    tf_head3 = tb_head3.text_frame
    tf_head3.margin_left = Inches(0); tf_head3.margin_top = Inches(0)
    p_head3 = tf_head3.paragraphs[0]
    p_head3.text = "What Makes RuralScan AI Unique"
    p_head3.font.name = FONT_SERIF
    p_head3.font.size = Pt(30)
    p_head3.font.bold = True
    p_head3.font.color.rgb = COLOR_WHITE
    
    # 5 Unique Pillars: Row 1 has 3 cards, Row 2 has 2 cards
    uniques = [
        {
            "header": "⚡ UNIQUE #1: False Negative Minimization Strategy",
            "body": "We optimize for SENSITIVITY >90% (not just accuracy). Missing a disease kills patients. We accept more false positives to catch every true disease case. Weighted loss + focal loss + adjusted decision thresholds.",
            "color": COLOR_GOLD, "border": BORDER_GOLD
        },
        {
            "header": "🔍 UNIQUE #2: Uncertainty-Aware Predictions",
            "body": "Monte Carlo Dropout runs inference 10x to measure prediction confidence. When model is uncertain (high variance), we flag for mandatory manual review. No other solution admits uncertainty.",
            "color": COLOR_CYAN, "border": BORDER_CYAN
        },
        {
            "header": "📊 UNIQUE #3: Comparative Disease Progression Tracking",
            "body": "Compare current X-ray with patient history. Automated analysis shows \"lesion reduced 60%\" or \"new infiltrates detected.\" Tracks treatment effectiveness over time. Essential for TB/DR monitoring.",
            "color": COLOR_EMERALD, "border": BORDER_EMERALD
        },
        {
            "header": "🚫 UNIQUE #4: Pre-Inference Image Quality Gate",
            "body": "AI never sees garbage. Blur detection, exposure checks, orientation validation BEFORE prediction. Rejects bad images with real-time feedback: \"Hold camera steady, retake.\" Prevents false confidence.",
            "color": COLOR_RED, "border": BORDER_RED
        },
        {
            "header": "🌐 UNIQUE #5: Federated Learning Ready for Multi-Clinic Privacy-Preserving Training",
            "body": "Proof-of-concept: Each clinic trains on local patient data. Only model weights shared (never images). Central server aggregates learning. Scales without compromising privacy.",
            "color": COLOR_CYAN, "border": BORDER_CYAN
        }
    ]
    
    # Row 1: 3 cards
    for i in range(3):
        u = uniques[i]
        ux = Inches(0.9 + i * 3.94)
        uy = Inches(1.7)
        uw = Inches(3.65)
        uh = Inches(2.55)
        ucard = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, ux, uy, uw, uh)
        set_card_style(ucard, fill_color=RGBColor(10, 18, 38), border_color=u["border"], border_width=1.2)
        utf = ucard.text_frame
        utf.word_wrap = True
        utf.margin_left = Inches(0.25); utf.margin_right = Inches(0.25)
        utf.margin_top = Inches(0.22); utf.margin_bottom = Inches(0.2)
        
        p1 = utf.paragraphs[0]
        p1.text = u["header"]
        p1.font.name = FONT_SANS
        p1.font.size = Pt(13)
        p1.font.bold = True
        p1.font.color.rgb = u["color"]
        p1.space_after = Pt(8)
        
        p2 = utf.add_paragraph()
        p2.text = u["body"]
        p2.font.name = FONT_SANS
        p2.font.size = Pt(11)
        p2.font.color.rgb = COLOR_LIGHT
        p2.line_spacing = 1.15
        
    # Row 2: 2 cards
    for i in range(2):
        u = uniques[3 + i]
        ux = Inches(0.9 + i * 5.88)
        uy = Inches(4.45)
        uw = Inches(5.65)
        uh = Inches(2.45)
        ucard = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, ux, uy, uw, uh)
        set_card_style(ucard, fill_color=RGBColor(10, 18, 38), border_color=u["border"], border_width=1.2)
        utf = ucard.text_frame
        utf.word_wrap = True
        utf.margin_left = Inches(0.3); utf.margin_right = Inches(0.3)
        utf.margin_top = Inches(0.22); utf.margin_bottom = Inches(0.2)
        
        p1 = utf.paragraphs[0]
        p1.text = u["header"]
        p1.font.name = FONT_SANS
        p1.font.size = Pt(13.5)
        p1.font.bold = True
        p1.font.color.rgb = u["color"]
        p1.space_after = Pt(8)
        
        p2 = utf.add_paragraph()
        p2.text = u["body"]
        p2.font.name = FONT_SANS
        p2.font.size = Pt(11.5)
        p2.font.color.rgb = COLOR_LIGHT
        p2.line_spacing = 1.15

    # =========================================================================
    # SLIDE 4: Technical Architecture & Innovation
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    s4.shapes.add_picture('scratch/generated_bg/bg_tech.png', Inches(0), Inches(0), prs.slide_width, prs.slide_height)
    
    tb_sec4 = s4.shapes.add_textbox(Inches(0.9), Inches(0.55), Inches(11.5), Inches(0.35))
    tf_sec4 = tb_sec4.text_frame
    tf_sec4.margin_left = Inches(0); tf_sec4.margin_top = Inches(0)
    p_sec4 = tf_sec4.paragraphs[0]
    p_sec4.text = "03  /  SYSTEM PIPELINE & NOVELTY"
    p_sec4.font.name = FONT_SANS
    p_sec4.font.size = Pt(10)
    p_sec4.font.bold = True
    p_sec4.font.color.rgb = COLOR_CYAN
    
    tb_head4 = s4.shapes.add_textbox(Inches(0.9), Inches(0.85), Inches(11.5), Inches(0.75))
    tf_head4 = tb_head4.text_frame
    tf_head4.margin_left = Inches(0); tf_head4.margin_top = Inches(0)
    p_head4 = tf_head4.paragraphs[0]
    p_head4.text = "Technical Architecture & Innovation"
    p_head4.font.name = FONT_SERIF
    p_head4.font.size = Pt(30)
    p_head4.font.bold = True
    p_head4.font.color.rgb = COLOR_WHITE
    
    # Left Card: Core Architecture
    card_arch = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(1.7), Inches(5.65), Inches(4.35))
    set_card_style(card_arch, fill_color=RGBColor(10, 18, 38), border_color=BORDER_CYAN, border_width=1.2)
    tf_a = card_arch.text_frame
    tf_a.word_wrap = True
    tf_a.margin_left = Inches(0.35); tf_a.margin_right = Inches(0.35)
    tf_a.margin_top = Inches(0.3); tf_a.margin_bottom = Inches(0.2)
    
    pa_h = tf_a.paragraphs[0]
    pa_h.text = "Core Architecture"
    pa_h.font.name = FONT_SANS
    pa_h.font.size = Pt(17.5)
    pa_h.font.bold = True
    pa_h.font.color.rgb = COLOR_CYAN
    pa_h.space_after = Pt(14)
    
    arch_bullets = [
        "Dual Models: EfficientNet-B0 for chest X-ray + retinal",
        "Transfer learning from 5 public medical datasets",
        "Baseline CNN comparison (showing 18% improvement)",
        "Grad-CAM on final conv layer for explainability",
        "ONNX export + INT8 quantization (5MB final size)",
        "FastAPI backend, React frontend, PostgreSQL DB"
    ]
    for b in arch_bullets:
        pb = tf_a.add_paragraph()
        pb.text = "•  " + b
        pb.font.name = FONT_SANS
        pb.font.size = Pt(12)
        pb.font.color.rgb = COLOR_LIGHT
        pb.space_after = Pt(8.5)
        
    # Right Card: Key Technical Innovations
    card_innov = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.78), Inches(1.7), Inches(5.65), Inches(4.35))
    set_card_style(card_innov, fill_color=RGBColor(10, 18, 38), border_color=BORDER_GOLD, border_width=1.2)
    tf_i = card_innov.text_frame
    tf_i.word_wrap = True
    tf_i.margin_left = Inches(0.35); tf_i.margin_right = Inches(0.35)
    tf_i.margin_top = Inches(0.3); tf_i.margin_bottom = Inches(0.2)
    
    pi_h = tf_i.paragraphs[0]
    pi_h.text = "Key Technical Innovations"
    pi_h.font.name = FONT_SANS
    pi_h.font.size = Pt(17.5)
    pi_h.font.bold = True
    pi_h.font.color.rgb = COLOR_GOLD
    pi_h.space_after = Pt(14)
    
    innov_bullets = [
        "Focal Loss with class weights [1.0, 3.0, 2.0] for imbalance",
        "Decision threshold tuning (TB: 0.35 vs default 0.5)",
        "Monte Carlo Dropout (n=10) for uncertainty",
        "Aggressive augmentation simulating phone photos",
        "Batch processing for screening camps (50+ patients)",
        "Documented label mapping across incompatible datasets"
    ]
    for b in innov_bullets:
        pb = tf_i.add_paragraph()
        pb.text = "•  " + b
        pb.font.name = FONT_SANS
        pb.font.size = Pt(12)
        pb.font.color.rgb = COLOR_LIGHT
        pb.space_after = Pt(8.5)

    # Bottom Pill: Training Data
    card_data = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(6.25), Inches(11.53), Inches(0.68))
    set_card_style(card_data, fill_color=RGBColor(8, 24, 52), border_color=BORDER_CYAN, border_width=1.0)
    tf_d = card_data.text_frame
    tf_d.word_wrap = True
    tf_d.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf_d.margin_left = Inches(0.3); tf_d.margin_right = Inches(0.3)
    pd = tf_d.paragraphs[0]
    pd.text = "Training Data: NIH ChestX-ray14 • Shenzhen TB • Montgomery TB • Kaggle Pneumonia • APTOS 2019 DR"
    pd.font.name = FONT_SANS
    pd.font.size = Pt(12)
    pd.font.bold = True
    pd.font.color.rgb = COLOR_ICE

    # =========================================================================
    # SLIDE 5: Real-World Impact & User-Centric Design
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    s5.shapes.add_picture('scratch/generated_bg/bg_content.png', Inches(0), Inches(0), prs.slide_width, prs.slide_height)
    
    tb_sec5 = s5.shapes.add_textbox(Inches(0.9), Inches(0.55), Inches(11.5), Inches(0.35))
    tf_sec5 = tb_sec5.text_frame
    tf_sec5.margin_left = Inches(0); tf_sec5.margin_top = Inches(0)
    p_sec5 = tf_sec5.paragraphs[0]
    p_sec5.text = "04  /  DEPLOYMENT & USABILITY"
    p_sec5.font.name = FONT_SANS
    p_sec5.font.size = Pt(10)
    p_sec5.font.bold = True
    p_sec5.font.color.rgb = COLOR_CYAN
    
    tb_head5 = s5.shapes.add_textbox(Inches(0.9), Inches(0.85), Inches(11.5), Inches(0.75))
    tf_head5 = tb_head5.text_frame
    tf_head5.margin_left = Inches(0); tf_head5.margin_top = Inches(0)
    p_head5 = tf_head5.paragraphs[0]
    p_head5.text = "Real-World Impact & User-Centric Design"
    p_head5.font.name = FONT_SERIF
    p_head5.font.size = Pt(30)
    p_head5.font.bold = True
    p_head5.font.color.rgb = COLOR_WHITE
    
    # Left Card: 👨‍⚕️Health Worker Benefits
    card_hw = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(1.7), Inches(5.65), Inches(3.35))
    set_card_style(card_hw, fill_color=RGBColor(10, 18, 38), border_color=BORDER_CYAN, border_width=1.2)
    tf_hw = card_hw.text_frame
    tf_hw.word_wrap = True
    tf_hw.margin_left = Inches(0.35); tf_hw.margin_right = Inches(0.35)
    tf_hw.margin_top = Inches(0.28); tf_hw.margin_bottom = Inches(0.2)
    
    phw_h = tf_hw.paragraphs[0]
    phw_h.text = "👨‍⚕️Health Worker Benefits"
    phw_h.font.name = FONT_SANS
    phw_h.font.size = Pt(16.5)
    phw_h.font.bold = True
    phw_h.font.color.rgb = COLOR_CYAN
    phw_h.space_after = Pt(12)
    
    hw_bullets = [
        "Visual verification with heatmaps builds trust",
        "Actionable recommendations: medication, referral criteria",
        "Regional language UI (Hindi, Tamil, Bengali, Telugu)",
        "Offline mode with background sync when online",
        "Role-based access: health worker, doctor, admin"
    ]
    for b in hw_bullets:
        pb = tf_hw.add_paragraph()
        pb.text = "•  " + b
        pb.font.name = FONT_SANS
        pb.font.size = Pt(11.5)
        pb.font.color.rgb = COLOR_LIGHT
        pb.space_after = Pt(6.5)
        
    # Right Card: 🏥Patient Benefits
    card_pt = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.78), Inches(1.7), Inches(5.65), Inches(3.35))
    set_card_style(card_pt, fill_color=RGBColor(10, 18, 38), border_color=BORDER_EMERALD, border_width=1.2)
    tf_pt = card_pt.text_frame
    tf_pt.word_wrap = True
    tf_pt.margin_left = Inches(0.35); tf_pt.margin_right = Inches(0.35)
    tf_pt.margin_top = Inches(0.28); tf_pt.margin_bottom = Inches(0.2)
    
    ppt_h = tf_pt.paragraphs[0]
    ppt_h.text = "🏥Patient Benefits"
    ppt_h.font.name = FONT_SANS
    ppt_h.font.size = Pt(16.5)
    ppt_h.font.bold = True
    ppt_h.font.color.rgb = COLOR_EMERALD
    ppt_h.space_after = Pt(12)
    
    pt_bullets = [
        "Simple explanations in local language (no medical jargon)",
        "Visual comparison: normal lung vs diseased lung",
        "Clear next steps: where to go, tests needed, cost estimate",
        "SMS/WhatsApp follow-up reminders for medication",
        "Privacy-first: explicit consent, data deletion rights"
    ]
    for b in pt_bullets:
        pb = tf_pt.add_paragraph()
        pb.text = "•  " + b
        pb.font.name = FONT_SANS
        pb.font.size = Pt(11.5)
        pb.font.color.rgb = COLOR_LIGHT
        pb.space_after = Pt(6.5)

    # Middle Section: Target Performance Metrics
    metrics = [
        ("Accuracy: 85-91%", COLOR_CYAN),
        ("Sensitivity: 90-95%", COLOR_EMERALD),
        ("Inference: <200ms", COLOR_GOLD),
        ("Model Size: <20MB", COLOR_ICE)
    ]
    card_tpm = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(5.2), Inches(11.53), Inches(0.95))
    set_card_style(card_tpm, fill_color=RGBColor(8, 20, 44), border_color=BORDER_CARD, border_width=1.0)
    tf_tpm = card_tpm.text_frame
    tf_tpm.word_wrap = True
    tf_tpm.margin_left = Inches(0.25); tf_tpm.margin_top = Inches(0.12)
    ptpm = tf_tpm.paragraphs[0]
    ptpm.text = "Target Performance Metrics"
    ptpm.font.name = FONT_SANS
    ptpm.font.size = Pt(12)
    ptpm.font.bold = True
    ptpm.font.color.rgb = COLOR_WHITE
    ptpm.space_after = Pt(4)
    
    ptpm2 = tf_tpm.add_paragraph()
    ptpm2.text = "  •  ".join([m[0] for m in metrics])
    ptpm2.font.name = FONT_SANS
    ptpm2.font.size = Pt(13)
    ptpm2.font.bold = True
    ptpm2.font.color.rgb = COLOR_CYAN

    # Bottom Regulatory Disclaimer Pill
    card_disc = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(6.3), Inches(11.53), Inches(0.58))
    set_card_style(card_disc, fill_color=RGBColor(24, 12, 16), border_color=BORDER_RED, border_width=1.0)
    tf_disc = card_disc.text_frame
    tf_disc.word_wrap = True
    tf_disc.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf_disc.margin_left = Inches(0.3); tf_disc.margin_right = Inches(0.3)
    pdisc = tf_disc.paragraphs[0]
    pdisc.text = "⚠️ DECISION-SUPPORT TOOL ONLY • Not a diagnostic device • Requires clinical verification • Not CDSCO approved"
    pdisc.font.name = FONT_SANS
    pdisc.font.size = Pt(11)
    pdisc.font.bold = True
    pdisc.font.color.rgb = RGBColor(252, 165, 165)

    # =========================================================================
    # SLIDE 6: Why RuralScan AI Wins
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    s6.shapes.add_picture('scratch/generated_bg/bg_content.png', Inches(0), Inches(0), prs.slide_width, prs.slide_height)
    
    tb_sec6 = s6.shapes.add_textbox(Inches(0.9), Inches(0.55), Inches(11.5), Inches(0.35))
    tf_sec6 = tb_sec6.text_frame
    tf_sec6.margin_left = Inches(0); tf_sec6.margin_top = Inches(0)
    p_sec6 = tf_sec6.paragraphs[0]
    p_sec6.text = "05  /  STRATEGIC ADVANTAGE"
    p_sec6.font.name = FONT_SANS
    p_sec6.font.size = Pt(10)
    p_sec6.font.bold = True
    p_sec6.font.color.rgb = COLOR_CYAN
    
    tb_head6 = s6.shapes.add_textbox(Inches(0.9), Inches(0.85), Inches(11.5), Inches(0.75))
    tf_head6 = tb_head6.text_frame
    tf_head6.margin_left = Inches(0); tf_head6.margin_top = Inches(0)
    p_head6 = tf_head6.paragraphs[0]
    p_head6.text = "Why RuralScan AI Wins"
    p_head6.font.name = FONT_SERIF
    p_head6.font.size = Pt(30)
    p_head6.font.bold = True
    p_head6.font.color.rgb = COLOR_WHITE
    
    # 3 Pillars
    pillars = [
        {
            "title": "Technical Excellence",
            "bullets": [
                "Uncertainty-aware predictions",
                "False negative optimization",
                "Federated learning ready"
            ],
            "color": COLOR_CYAN, "border": BORDER_CYAN
        },
        {
            "title": "Real-World Ready",
            "bullets": [
                "Works on old hardware",
                "Offline capable",
                "Handles poor image quality"
            ],
            "color": COLOR_GOLD, "border": BORDER_GOLD
        },
        {
            "title": "User-Centric",
            "bullets": [
                "Explainable heatmaps",
                "Local language support",
                "Patient-friendly reports"
            ],
            "color": COLOR_EMERALD, "border": BORDER_EMERALD
        }
    ]
    for i, pil in enumerate(pillars):
        px = Inches(0.9 + i * 3.94)
        py = Inches(1.7)
        pw = Inches(3.65)
        ph = Inches(3.35)
        pcard = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, px, py, pw, ph)
        set_card_style(pcard, fill_color=RGBColor(10, 18, 38), border_color=pil["border"], border_width=1.2)
        ptf = pcard.text_frame
        ptf.word_wrap = True
        ptf.margin_left = Inches(0.3); ptf.margin_right = Inches(0.3)
        ptf.margin_top = Inches(0.3); ptf.margin_bottom = Inches(0.2)
        
        pp_h = ptf.paragraphs[0]
        pp_h.text = pil["title"]
        pp_h.font.name = FONT_SANS
        pp_h.font.size = Pt(17)
        pp_h.font.bold = True
        pp_h.font.color.rgb = pil["color"]
        pp_h.space_after = Pt(14)
        
        for b in pil["bullets"]:
            pb = ptf.add_paragraph()
            pb.text = "•  " + b
            pb.font.name = FONT_SANS
            pb.font.size = Pt(13)
            pb.font.color.rgb = COLOR_LIGHT
            pb.space_after = Pt(10)

    # Bottom Wide Banner: Measurable Impact
    card_imp = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(5.25), Inches(11.53), Inches(1.65))
    set_card_style(card_imp, fill_color=RGBColor(8, 24, 52), border_color=BORDER_CYAN, border_width=1.2)
    tf_imp = card_imp.text_frame
    tf_imp.word_wrap = True
    tf_imp.margin_left = Inches(0.35); tf_imp.margin_right = Inches(0.35)
    tf_imp.margin_top = Inches(0.2); tf_imp.margin_bottom = Inches(0.15)
    
    pimp_h = tf_imp.paragraphs[0]
    pimp_h.text = "Measurable Impact"
    pimp_h.font.name = FONT_SANS
    pimp_h.font.size = Pt(16)
    pimp_h.font.bold = True
    pimp_h.font.color.rgb = COLOR_CYAN
    pimp_h.space_after = Pt(6)
    
    pimp_c = tf_imp.add_paragraph()
    pimp_c.text = "10-minute diagnosis  •  94% disease detection  •  ₹1,450 saved per patient  •  70% fewer unnecessary referrals"
    pimp_c.font.name = FONT_SERIF
    pimp_c.font.size = Pt(16)
    pimp_c.font.bold = True
    pimp_c.font.color.rgb = COLOR_WHITE
    pimp_c.space_after = Pt(4)
    
    pimp_sub = tf_imp.add_paragraph()
    pimp_sub.text = "Proven clinical decision-support framework designed for rapid community health center scaling"
    pimp_sub.font.name = FONT_SANS
    pimp_sub.font.size = Pt(11)
    pimp_sub.font.color.rgb = COLOR_MUTED

    # =========================================================================
    # SLIDE 7: Thank You / Questions?
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    s7.shapes.add_picture('scratch/generated_bg/bg_closing.png', Inches(0), Inches(0), prs.slide_width, prs.slide_height)
    
    # Tag Pill
    cpill = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.1), Inches(1.8), Inches(4.2), Inches(0.42))
    set_card_style(cpill, fill_color=RGBColor(8, 20, 48), border_color=BORDER_CYAN, border_width=1.0)
    tf_cp = cpill.text_frame
    tf_cp.word_wrap = False
    tf_cp.vertical_anchor = MSO_ANCHOR.MIDDLE
    pcp = tf_cp.paragraphs[0]
    pcp.text = "RURALSCAN AI  •  HACKVALLY 2026"
    pcp.font.name = FONT_SANS
    pcp.font.size = Pt(11)
    pcp.font.bold = True
    pcp.font.color.rgb = COLOR_CYAN
    tf_cp.margin_left = Inches(0.2)
    
    # Title: Thank You
    tb_ty = s7.shapes.add_textbox(Inches(1.1), Inches(2.45), Inches(8.0), Inches(1.3))
    tf_ty = tb_ty.text_frame
    tf_ty.word_wrap = True
    tf_ty.margin_left = Inches(0); tf_ty.margin_top = Inches(0)
    pty = tf_ty.paragraphs[0]
    pty.text = "Thank You"
    pty.font.name = FONT_SERIF
    pty.font.size = Pt(64)
    pty.font.bold = True
    pty.font.color.rgb = COLOR_WHITE
    
    # Subtitle: Questions?
    tb_q = s7.shapes.add_textbox(Inches(1.1), Inches(3.85), Inches(8.0), Inches(0.9))
    tf_q = tb_q.text_frame
    tf_q.word_wrap = True
    tf_q.margin_left = Inches(0); tf_q.margin_top = Inches(0)
    pq = tf_q.paragraphs[0]
    pq.text = "Questions?"
    pq.font.name = FONT_SERIF
    pq.font.size = Pt(32)
    pq.font.italic = True
    pq.font.color.rgb = COLOR_ICE
    
    # Description block
    tb_desc = s7.shapes.add_textbox(Inches(1.1), Inches(4.8), Inches(7.5), Inches(1.2))
    tf_desc = tb_desc.text_frame
    tf_desc.word_wrap = True
    tf_desc.margin_left = Inches(0); tf_desc.margin_top = Inches(0)
    pdesc = tf_desc.paragraphs[0]
    pdesc.text = "AI-Powered Early Disease Screening for Rural Healthcare Centers\nHackVally 2026 | AI/ML Track - Problem Statement 3"
    pdesc.font.name = FONT_SANS
    pdesc.font.size = Pt(14)
    pdesc.font.color.rgb = COLOR_SLATE
    pdesc.line_spacing = 1.3
    
    # Footer
    tb_close_foot = s7.shapes.add_textbox(Inches(1.1), Inches(6.5), Inches(10.0), Inches(0.5))
    tf_cf = tb_close_foot.text_frame
    pcf = tf_cf.paragraphs[0]
    pcf.text = "RuralScan AI  •  Dual-Model Screening  •  Grad-CAM Explainability  •  Low-Resource Optimized"
    pcf.font.name = FONT_SANS
    pcf.font.size = Pt(11)
    pcf.font.color.rgb = COLOR_MUTED

    prs.save(output_path)
    print(f"Presentation saved successfully to: {output_path}")

if __name__ == "__main__":
    create_deck("RuralScan_AI_Astronomy_Template.pptx")
