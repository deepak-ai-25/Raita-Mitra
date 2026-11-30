import logging
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from backend.app.core.security import hash_password
from backend.app.models.models import (
    User, FarmerProfile, Crop, CropGuide, AgriculturalSource, KnowledgeDocument,
    GovernmentScheme, SchemeEligibilityRule, MarketObservation, NearbyService
)

logger = logging.getLogger("krishi_mitra.seed")

def seed_database(db: Session):
    """Populates the database with verified agricultural seed data."""

    # 1. Seed Demo User & Farmer Profile
    demo_user = db.query(User).filter(User.phone_or_email == "farmer@krishi.in").first()
    if not demo_user:
        demo_user = User(
            phone_or_email="farmer@krishi.in",
            hashed_password=hash_password("farmer123"),
            full_name="Shivananda Gowda (ಶಿವಾನಂದ ಗೌಡ)",
            preferred_language="kn",
            is_active=True
        )
        db.add(demo_user)
        db.commit()
        db.refresh(demo_user)

        demo_profile = FarmerProfile(
            user_id=demo_user.id,
            farm_name="Annapurna Farm",
            state="Karnataka",
            district="Mandya",
            taluk="Pandavapura",
            village="Shivalli",
            latitude=12.5218,
            longitude=76.8951,
            farm_size=3.5,
            farm_size_unit="Acres",
            soil_type="Red Sandy Loam",
            soil_ph=6.8,
            nitrogen_level="Low (220 kg/ha)",
            phosphorus_level="Medium (28 kg/ha)",
            potassium_level="High (290 kg/ha)",
            organic_carbon=0.52,
            irrigation_available=True,
            irrigation_type="Drip Irrigation",
            water_source="Borewell",
            current_crops=["Ragi", "Red Gram"],
            previous_crops=["Paddy"],
            farming_season="Kharif",
            farming_type="Conventional",
            budget_range="Medium (₹30,000 - ₹60,000)"
        )
        db.add(demo_profile)
        db.commit()

    # 2. Seed Crops
    if db.query(Crop).count() == 0:
        crops_data = [
            Crop(
                name_en="Finger Millet (Ragi)",
                name_kn="ರಾಗಿ (ಫಿಂಗರ್ ಮಿಲೆಟ್)",
                name_hi="रागी (मडुआ)",
                category="Millet / Cereal",
                ideal_soil_types=["Red Sandy Loam", "Red Loam", "Laterite"],
                min_ph=5.5,
                max_ph=7.5,
                water_requirement_level="Low",
                irrigation_needed=False,
                duration_days_min=105,
                duration_days_max=125,
                suitable_seasons=["Kharif", "Summer"],
                suitable_districts=["Mandya", "Mysuru", "Tumakuru", "Hassan", "Kolar", "Ramanagara", "Chikkaballapura"],
                cost_per_acre_min=12000.0,
                cost_per_acre_max=18000.0,
                yield_per_acre_min=14.0,
                yield_per_acre_max=22.0,
                yield_unit="Quintals/Acre",
                avg_market_price=3800.0,
                is_high_value_alternative=False,
                major_risks_en="Blast disease during high humidity; stem borer.",
                major_risks_kn="ಹೆಚ್ಚು ತೇವಾಂಶವಿದ್ದಾಗ ಬೆಂಕಿ ರೋಗ (Blast) ಮತ್ತು ಕಾಂಡ ಕೊರೆಯುವ ಹುಳು ಬಾಧೆ."
            ),
            Crop(
                name_en="Paddy (Rice)",
                name_kn="ಭತ್ತ (ಪ್ಯಾಡಿ)",
                name_hi="धान (चावल)",
                category="Cereal",
                ideal_soil_types=["Clay Loam", "Alluvial", "Clayey"],
                min_ph=6.0,
                max_ph=7.8,
                water_requirement_level="High",
                irrigation_needed=True,
                duration_days_min=120,
                duration_days_max=145,
                suitable_seasons=["Kharif", "Rabi"],
                suitable_districts=["Mandya", "Mysuru", "Shivamogga", "Davangere", "Ballari", "Udupi", "Dakshina Kannada"],
                cost_per_acre_min=24000.0,
                cost_per_acre_max=35000.0,
                yield_per_acre_min=22.0,
                yield_per_acre_max=32.0,
                yield_unit="Quintals/Acre",
                avg_market_price=2300.0,
                is_high_value_alternative=False,
                major_risks_en="Stem borer, leaf blast, and irregular canal water availability.",
                major_risks_kn="ಕಾಂಡ ಕೊರೆಯುವ ಹುಳು, ಎಲೆ ಕಪ್ಪಾಗುವಿಕೆ ಮತ್ತು ಕಾಲುವೆ ನೀರಿನ ಅನಿಶ್ಚಿತತೆ."
            ),
            Crop(
                name_en="Red Gram (Tur / Arhar)",
                name_kn="ತೊಗರಿ (ರೆಡ್ ಗ್ರಾಂ)",
                name_hi="अरहर / तूर दाल",
                category="Pulse",
                ideal_soil_types=["Red Sandy Loam", "Black Cotton", "Loamy"],
                min_ph=6.2,
                max_ph=8.0,
                water_requirement_level="Low",
                irrigation_needed=False,
                duration_days_min=140,
                duration_days_max=170,
                suitable_seasons=["Kharif"],
                suitable_districts=["Kalaburagi", "Bidar", "Raichur", "Mandya", "Yadgir", "Vijayapura"],
                cost_per_acre_min=14000.0,
                cost_per_acre_max=22000.0,
                yield_per_acre_min=6.0,
                yield_per_acre_max=11.0,
                yield_unit="Quintals/Acre",
                avg_market_price=7400.0,
                is_high_value_alternative=False,
                major_risks_en="Pod borer (Helicoverpa) at flowering and pod filling stage; Fusarium wilt.",
                major_risks_kn="ಹೂವಾಡುವ ಮತ್ತು ಕಾಯಿ ಕಟ್ಟುವ ಹಂತದಲ್ಲಿ ಕಾಯಿಕೊರೆಯುವ ಹುಳು (ಹೆಲಿಕೋವರ್ಪ) ಮತ್ತು ಸೊರಗು ರೋಗ."
            ),
            Crop(
                name_en="Chia Seeds (Organic Superfood)",
                name_kn="ಚಿಯಾ ಬೀಜಗಳು (ಅಧಿಕ ಮೌಲ್ಯದ ಬೆಳೆ)",
                name_hi="चिया सीड्स",
                category="High-Value Alternative",
                ideal_soil_types=["Red Sandy Loam", "Light Loam"],
                min_ph=6.0,
                max_ph=7.5,
                water_requirement_level="Low",
                irrigation_needed=True,
                duration_days_min=90,
                duration_days_max=110,
                suitable_seasons=["Rabi", "Kharif"],
                suitable_districts=["Mandya", "Mysuru", "Hassan", "Tumakuru"],
                cost_per_acre_min=15000.0,
                cost_per_acre_max=22000.0,
                yield_per_acre_min=3.5,
                yield_per_acre_max=6.0,
                yield_unit="Quintals/Acre",
                avg_market_price=16500.0,
                is_high_value_alternative=True,
                major_risks_en="Sensitive to waterlogging during early germination; specialized organic buyer market required.",
                major_risks_kn="ಆರಂಭಿಕ ಮೊಳಕೆಯೊಡೆಯುವ ಸಮಯದಲ್ಲಿ ನೀರು ನಿಲ್ಲಬಾರದು; ನೇರ ಮಾರುಕಟ್ಟೆ ಅಥವಾ ಒಪ್ಪಂದ ಕೃಷಿ ಸೂಕ್ತ."
            ),
            Crop(
                name_en="Dragon Fruit (Pitaya)",
                name_kn="ಡ್ರ್ಯಾಗನ್ ಹಣ್ಣು (ಕಮಲಂ)",
                name_hi="ड्रैगन फ्रूट",
                category="High-Value Horticulture",
                ideal_soil_types=["Red Sandy Loam", "Gravelly Loam"],
                min_ph=5.8,
                max_ph=7.5,
                water_requirement_level="Low",
                irrigation_needed=True,
                duration_days_min=365,
                duration_days_max=730,
                suitable_seasons=["All"],
                suitable_districts=["Mandya", "Kolar", "Ramanagara", "Tumakuru", "Chikkaballapura"],
                cost_per_acre_min=180000.0,
                cost_per_acre_max=280000.0,
                yield_per_acre_min=40.0,
                yield_per_acre_max=75.0,
                yield_unit="Quintals/Acre (Year 2+)",
                avg_market_price=11000.0,
                is_high_value_alternative=True,
                major_risks_en="High initial trellis and pole installation capital; fungal anthracnose during heavy monsoon.",
                major_risks_kn="ಆರಂಭಿಕ ಕಂಬ ಮತ್ತು ಗ್ರಿಲ್ ನಿರ್ಮಾಣಕ್ಕೆ ಅಧಿಕ ಬಂಡವಾಳ; ಮಳೆಗಾಲದಲ್ಲಿ ಶಿಲೀಂಧ್ರ ಕೊಳೆತ ರೋಗ."
            )
        ]
        db.add_all(crops_data)
        db.commit()

    # 3. Seed Agricultural Sources & Knowledge Documents for RAG
    if db.query(AgriculturalSource).count() == 0:
        src1 = AgriculturalSource(
            title="Package of Practices for High-Yielding Ragi (GPU-28, ML-365)",
            publishing_org="University of Agricultural Sciences, Bangalore (UASB)",
            url="https://uasbangalore.edu.in/ragi-pop",
            publication_date="2025-06-10",
            last_verified_date="2026-01-15",
            region="Karnataka - Southern Dry Zone",
            crop="Ragi",
            topic="Package of Practices & Fertilizer Schedule",
            language="kn",
            version="2025-2026.1"
        )
        src2 = AgriculturalSource(
            title="Integrated Pest and Disease Management in Pulses (Red Gram)",
            publishing_org="Indian Council of Agricultural Research (ICAR-IIPR)",
            url="https://icar.org.in/redgram-ipm",
            publication_date="2025-08-20",
            last_verified_date="2026-01-20",
            region="All India / Karnataka",
            crop="Red Gram",
            topic="Pest & Disease Management",
            language="kn",
            version="2025.2"
        )
        src3 = AgriculturalSource(
            title="Soil Health Card Interpretation and Balanced Nutrient Application Guidelines",
            publishing_org="Department of Agriculture, Govt of Karnataka",
            url="https://raitamitra.karnataka.gov.in/soil-health",
            publication_date="2025-05-15",
            last_verified_date="2026-01-10",
            region="Karnataka",
            crop=None,
            topic="Soil Health & Micronutrients",
            language="kn",
            version="2025.1"
        )
        db.add_all([src1, src2, src3])
        db.commit()
        db.refresh(src1)
        db.refresh(src2)
        db.refresh(src3)

        docs = [
            KnowledgeDocument(
                source_id=src1.id,
                topic="Ragi Cultivation & Nutrient Management",
                title="ರಾಗಿ ಬೆಳೆಗೆ ಗೊಬ್ಬರ ಮತ್ತು ಕಳೆ ನಿರ್ವಹಣೆಯ ಅಧಿಕೃತ ಶಿಫಾರಸು",
                content_en=(
                    "For rainfed finger millet (Ragi), apply 5 tons of Farm Yard Manure (FYM) per acre 2-3 weeks before sowing. "
                    "Recommended fertilizer dose is 50 kg Nitrogen, 40 kg Phosphorus (P2O5), and 25 kg Potassium (K2O) per hectare. "
                    "Apply 50% Nitrogen and entire P and K as basal dose at sowing. Top dress remaining 50% Nitrogen 30 days after sowing following inter-cultivation."
                ),
                content_kn=(
                    "ಮಳೆಯಾಶ್ರಿತ ರಾಗಿ ಬೆಳೆಗೆ ಬಿತ್ತನೆಗೆ 2-3 ವಾರಗಳ ಮುಂಚೆ ಪ್ರತಿ ಎಕರೆಗೆ 5 ಟನ್ ಕೊಟ್ಟಿಗೆ ಗೊಬ್ಬರ ಹಾಕಿ ಉಳುಮೆ ಮಾಡಬೇಕು. "
                    "ಶಿಫಾರಸು ಮಾಡಿದ ರಸಗೊಬ್ಬರ ಪ್ರಮಾಣ: ಎಕರೆಗೆ 20 ಕೆ.ಜಿ ಸಾರಜನಕ, 16 ಕೆ.ಜಿ ರಂಜಕ ಮತ್ತು 10 ಕೆ.ಜಿ ಪೊಟ್ಯಾಷ್. "
                    "ಬಿತ್ತನೆ ಸಮಯದಲ್ಲಿ ಅರ್ಧ ಸಾರಜನಕ, ಸಂಪೂರ್ಣ ರಂಜಕ ಮತ್ತು ಪೊಟ್ಯಾಷ್ ಗೊಬ್ಬರವನ್ನು ಸಾಲುಗಳಲ್ಲಿ ಹಾಕಿ. "
                    "ಉಳಿದ ಅರ್ಧ ಸಾರಜನಕವನ್ನು ಬಿತ್ತನೆ ಮಾಡಿದ 30 ದಿನಗಳ ನಂತರ ಕಳೆ ತೆಗೆದು ಮೇಲುಗೊಬ್ಬರವಾಗಿ ಕೊಡಿ."
                ),
                keywords=["ರಾಗಿ", "ragi", "ಗೊಬ್ಬರ", "fertilizer", "ಬಿತ್ತನೆ", "ಸಾರಜನಕ", "mandya", "uasb"]
            ),
            KnowledgeDocument(
                source_id=src2.id,
                topic="Red Gram Pod Borer Management",
                title="ತೊಗರಿ ಕಾಯಿಕೊರೆಯುವ ಹುಳು (ಹೆಲಿಕೋವರ್ಪ) ಸಮಗ್ರ ನಿರ್ವಹಣೆ (IPM)",
                content_en=(
                    "Pod borer (Helicoverpa armigera) is the most critical pest in red gram. "
                    "IPM steps: 1) Install pheromone traps @ 4-5 per acre for monitoring moth flight. "
                    "2) Plant African marigold as trap crop on borders. "
                    "3) Spray Neem Seed Kernel Extract (NSKE 5%) or Azadirachtin 1500 ppm at early egg/larval stage. "
                    "4) If larval counts exceed economic threshold (1 larva per plant), spray HaNPV @ 250 LE/ha or consult the local KVK."
                ),
                content_kn=(
                    "ತೊಗರಿ ಬೆಳೆಯಲ್ಲಿ ಕಾಯಿಕೊರೆಯುವ ಹುಳು (ಹೆಲಿಕೋವರ್ಪ) ಪ್ರಮುಖ ಶತ್ರುವಾಗಿದೆ. "
                    "ಸಮಗ್ರ ಕೀಟ ನಿರ್ವಹಣೆ (IPM) ಕ್ರಮಗಳು: "
                    "1) ಕೀಟಗಳ ಗಮನಿಸಲು ಎಕರೆಗೆ 4-5 ಮೋಹಕ ಬಲೆಗಳನ್ನು (Pheromone traps) ಅಳವಡಿಸಿ. "
                    "2) ಬದುಗಳಲ್ಲಿ ಚೆಂಡು ಹೂವನ್ನು ಆಕರ್ಷಕ ಬೆಳೆಯಾಗಿ ಬೆಳೆಯಿರಿ. "
                    "3) ಮೊಟ್ಟೆ ಅಥವಾ ಸಣ್ಣ ಮರಿ ಹುಳುಗಳ ಹಂತದಲ್ಲಿ 5% ಬೇವಿನ ಬೀಜದ ಕಷಾಯ (NSKE) ಅಥವಾ ಬೇವಿನ ಎಣ್ಣೆ ಸಿಂಪಡಿಸಿ. "
                    "4) ಕೀಟಬಾಧೆ ಮಿತಿ ಮೀರಿದರೆ ತಕ್ಷಣ ಸ್ಥಳೀಯ ರೈತ ಸಂಪರ್ಕ ಕೇಂದ್ರ ಅಥವಾ ಕೃಷಿ ವಿಜ್ಞಾನ ಕೇಂದ್ರವನ್ನು (KVK) ಸಂಪರ್ಕಿಸಿ ಅಧಿಕೃತ ಕೀಟನಾಶಕ ಸಲಹೆ ಪಡೆಯಿರಿ."
                ),
                keywords=["ತೊಗರಿ", "red gram", "ಕಾಯಿಕೊರೆಯುವ ಹುಳು", "pod borer", "ಕೀಟ", "pest", "ipm"]
            ),
            KnowledgeDocument(
                source_id=src3.id,
                topic="Soil Health Card Management",
                title="ಮಣ್ಣು ಆರೋಗ್ಯ ಪತ್ರಿಕೆಯ ಪೋಷಕಾಂಶಗಳ ಅರ್ಥೈಸುವಿಕೆ ಮತ್ತು ಪರಿಹಾರಗಳು",
                content_en=(
                    "If soil pH is between 6.5 and 7.5, soil is neutral and ideal. If pH < 6.0 (acidic), apply agricultural lime @ 200-400 kg/acre. "
                    "If organic carbon is < 0.5%, soil is carbon deficient; incorporate sunn hemp or dhaincha green manure. "
                    "For zinc deficient soils, apply Zinc Sulphate (ZnSO4) @ 10 kg/acre once in two years. Never mix zinc with phosphatic fertilizers directly."
                ),
                content_kn=(
                    "ಮಣ್ಣಿನ pH 6.5 ರಿಂದ 7.5 ರಷ್ಟಿದ್ದರೆ ಅದು ತಟಸ್ಥ ಮತ್ತು ಕೃಷಿಗೆ ಅತ್ಯುತ್ತಮ. pH 6.0 ಕ್ಕಿಂತ ಕಡಿಮೆಯಿದ್ದರೆ (ಆಮ್ಲೀಯ), ಎಕರೆಗೆ 200-400 ಕೆ.ಜಿ ಕೃಷಿ ಸುಣ್ಣ ಬಳಸಿ. "
                    "ಸಾವಯವ ಇಂಗಾಲವು (Organic Carbon) 0.5% ಕ್ಕಿಂತ ಕಡಿಮೆಯಿದ್ದರೆ ಮಣ್ಣು ಫಲವತ್ತತೆ ಕಳೆದುಕೊಂಡಿರುತ್ತದೆ; ಸೆಣಬು ಅಥವಾ ಡೈಂಚಾ ಹಸಿರೆಲೆ ಗೊಬ್ಬರ ಬೆಳೆದು ಮಣ್ಣಿಗೆ ಸೇರಿಸಿ. "
                    "ಸತುವು (ಜಿಂಕ್) ಕೊರತೆಯಿರುವ ಜಮೀನಿಗೆ ಎರಡು ವರ್ಷಕ್ಕೊಮ್ಮೆ ಎಕರೆಗೆ 10 ಕೆ.ಜಿ ಜಿಂಕ್ ಸಲ್ಫೇಟ್ ಹಾಕಿ. ಜಿಂಕ್ ಮತ್ತು ಡಿಎಪಿ ಗೊಬ್ಬರವನ್ನು ಒಟ್ಟಿಗೆ ಬೆರೆಸಬೇಡಿ."
                ),
                keywords=["ಮಣ್ಣು", "soil health", "ph", "ಸಾವಯವ ಇಂಗಾಲ", "zinc", "ಗೊಬ್ಬರ"]
            )
        ]
        db.add_all(docs)
        db.commit()

    # 4. Seed Government Schemes & Structured Rules
    if db.query(GovernmentScheme).count() == 0:
        sch1 = GovernmentScheme(
            scheme_code="PM_KISAN",
            official_name_en="Pradhan Mantri Kisan Samman Nidhi (PM-KISAN)",
            official_name_kn="ಪ್ರಧಾನ ಮಂತ್ರಿ ಕಿಸಾನ್ ಸಮ್ಮಾನ್ ನಿಧಿ (ಪಿಎಂ-ಕಿಸಾನ್)",
            official_name_hi="प्रधानमंत्री किसान सम्मान निधि",
            administering_authority="Ministry of Agriculture & Farmers Welfare, Govt of India",
            description_en="Income support scheme providing ₹6,000 per year in three equal installments to all landholding farmer families.",
            description_kn="ಎಲ್ಲಾ ಸಣ್ಣ ಮತ್ತು ಮಧ್ಯಮ ಹಿಡುವಳಿದಾರ ರೈತ ಕುಟುಂಬಗಳಿಗೆ ವರ್ಷಕ್ಕೆ ₹6,000 ಆದಾಯ ಬೆಂಬಲ ನೀಡುವ ಕೇಂದ್ರ ಸರ್ಕಾರದ ಯೋಜನೆ.",
            benefits_summary="₹6,000 direct bank transfer per year in 3 installments (₹2,000 each) via DBT.",
            applicable_region="All India",
            required_documents=["Aadhaar Card", "Land Pahani / RTC (7/12)", "Bank Passbook linked with Aadhaar", "e-KYC verification"],
            application_procedure="Register via pmkisan.gov.in or visit local Grama One / CSC center with RTC and Aadhaar.",
            official_url="https://pmkisan.gov.in",
            last_verified_date="2026-01-20",
            is_active=True
        )
        sch2 = GovernmentScheme(
            scheme_code="RAITHA_SIRI",
            official_name_en="Raitha Siri - Millet Promotion Scheme",
            official_name_kn="ರೈತ ಸಿರಿ - ಸಿರಿಧಾನ್ಯ ಪ್ರೋತ್ಸಾಹಧನ ಯೋಜನೆ",
            official_name_hi="रैथा सिरी बाजरा प्रोत्साहन योजना",
            administering_authority="Department of Agriculture, Government of Karnataka",
            description_en="Incentive scheme of ₹10,000 per hectare for farmers growing minor millets (Ragi, Foxtail, Kodo, Barnyard, Little millet) in Karnataka.",
            description_kn="ಕರ್ನಾಟಕದಲ್ಲಿ ಸಿರಿಧಾನ್ಯಗಳನ್ನು (ರಾಗಿ, ನವಣೆ, ಸಾಮೆ, ಹಾರಕ, ಕೊರಲೆ) ಬೆಳೆಯುವ ರೈತರಿಗೆ ಪ್ರತಿ ಹೆಕ್ಟೇರ್‌ಗೆ ₹10,000 ಪ್ರೋತ್ಸಾಹಧನ ನೀಡುವ ಯೋಜನೆ.",
            benefits_summary="Direct financial incentive of ₹10,000 per hectare up to a maximum of 2 hectares.",
            applicable_region="Karnataka",
            required_documents=["Pahani (RTC) showing millet crop entry", "Aadhaar Card", "FID (Farmer ID from Fruits Portal)", "Bank Account"],
            application_procedure="Register crop in Crop Survey App and verify at local Raitha Samparka Kendra (RSK).",
            official_url="https://raitamitra.karnataka.gov.in",
            last_verified_date="2026-01-20",
            is_active=True
        )
        sch3 = GovernmentScheme(
            scheme_code="KRISHI_BHAGYA",
            official_name_en="Krishi Bhagya Scheme",
            official_name_kn="ಕೃಷಿ ಭಾಗ್ಯ ಯೋಜನೆ (ಕೃಷಿ ಹೊಂಡ ಮತ್ತು ಪಾಲಿಹೌಸ್)",
            official_name_hi="कृषि भाग्य योजना",
            administering_authority="Department of Agriculture, Government of Karnataka",
            description_en="Subsidy for rainfed dryland farmers for constructing farm ponds (Krishi Honda), polythene lining, diesel pump sets, and shade nets.",
            description_kn="ಮಳೆಯಾಶ್ರಿತ ಒಣಭೂಮಿ ರೈತರಿಗೆ ಕೃಷಿ ಹೊಂಡ ನಿರ್ಮಾಣ, ಪಾಲಿಥೀನ್ ಹೊದಿಕೆ, ಡೀಸೆಲ್ ಪಂಪ್‌ಸೆಟ್ ಮತ್ತು ಹನಿ ನೀರಾವರಿಗೆ ಶೇ. 80-90 ರಷ್ಟು ಸಹಾಯಧನ.",
            benefits_summary="Up to 90% subsidy for SC/ST farmers and up to 80% for general farmers for farm pond construction.",
            applicable_region="Karnataka",
            required_documents=["RTC / Pahani", "Caste Certificate (for SC/ST subsidy)", "Aadhaar Card", "Bank Account Details"],
            application_procedure="Submit application at the Taluk Assistant Director of Agriculture (ADA) office or RSK.",
            official_url="https://raitamitra.karnataka.gov.in/krishi-bhagya",
            last_verified_date="2026-01-20",
            is_active=True
        )

        db.add_all([sch1, sch2, sch3])
        db.commit()
        db.refresh(sch1)
        db.refresh(sch2)
        db.refresh(sch3)

        # Rules for PM-KISAN
        rules_pmk = [
            SchemeEligibilityRule(
                scheme_id=sch1.id,
                rule_code="PMK_LAND_OWNERSHIP",
                field_name="farm_size",
                operator="GTE",
                expected_value="0.1",
                condition_description_en="Farmer must own cultivable agricultural land (minimum 0.1 acre).",
                condition_description_kn="ರೈತರು ಕನಿಷ್ಠ 0.1 ಎಕರೆ ಕೃಷಿ ಭೂಮಿಯ ಮಾಲೀಕತ್ವ ಹೊಂದಿರಬೇಕು.",
                is_mandatory=True
            ),
            SchemeEligibilityRule(
                scheme_id=sch1.id,
                rule_code="PMK_HOLDING_LIMIT",
                field_name="farm_size",
                operator="LTE",
                expected_value="25.0",
                condition_description_en="Operational land holding within standard farming ceiling.",
                condition_description_kn="ಭೂಹಿಡುವಳಿ ಮಿತಿ ಒಳಪಟ್ಟಿರಬೇಕು.",
                is_mandatory=False
            )
        ]

        # Rules for RAITHA SIRI
        rules_siri = [
            SchemeEligibilityRule(
                scheme_id=sch2.id,
                rule_code="SIRI_STATE_CHECK",
                field_name="state",
                operator="EQ",
                expected_value="Karnataka",
                condition_description_en="Farm must be located in Karnataka state.",
                condition_description_kn="ಜಮೀನು ಕರ್ನಾಟಕ ರಾಜ್ಯದ ವ್ಯಾಪ್ತಿಯಲ್ಲಿರಬೇಕು.",
                is_mandatory=True
            ),
            SchemeEligibilityRule(
                scheme_id=sch2.id,
                rule_code="SIRI_CROP_CHECK",
                field_name="current_crops",
                operator="IN",
                expected_value="Ragi,Foxtail Millet,Kodo Millet,Little Millet,Barnyard Millet,Bajra,Jowar",
                condition_description_en="Must cultivate notified millets (Ragi, Navane, Same, Sajje, etc.).",
                condition_description_kn="ಅಧಿಸೂಚಿತ ಸಿರಿಧಾನ್ಯಗಳನ್ನು (ರಾಗಿ, ನವಣೆ, ಸಾಮೆ ಇತ್ಯಾದಿ) ಬೆಳೆದಿರಬೇಕು.",
                is_mandatory=True
            )
        ]

        db.add_all(rules_pmk + rules_siri)
        db.commit()

    # 5. Seed Real Market Observations (APMC Mandis in Karnataka)
    if db.query(MarketObservation).count() == 0:
        market_data = [
            MarketObservation(
                commodity_name="Ragi (Finger Millet)",
                commodity_name_kn="ರಾಗಿ",
                variety="Local / GPU-28",
                market_center="Mandya APMC",
                district="Mandya",
                state="Karnataka",
                min_price=3500.0,
                max_price=4100.0,
                modal_price=3850.0,
                price_unit="Rs/Quintal",
                observation_date="2026-10-28",
                source="AGMARKNET & Karnataka APMC Official"
            ),
            MarketObservation(
                commodity_name="Paddy (Dhan)",
                commodity_name_kn="ಭತ್ತ (ಸೋನಾ ಮಸೂರಿ)",
                variety="Sona Masuri",
                market_center="Mysuru APMC",
                district="Mysuru",
                state="Karnataka",
                min_price=2250.0,
                max_price=2680.0,
                modal_price=2450.0,
                price_unit="Rs/Quintal",
                observation_date="2026-10-28",
                source="AGMARKNET & Karnataka APMC Official"
            ),
            MarketObservation(
                commodity_name="Red Gram (Arhar / Tur)",
                commodity_name_kn="ತೊಗರಿ",
                variety="Gulyal / White",
                market_center="Kalaburagi APMC",
                district="Kalaburagi",
                state="Karnataka",
                min_price=7100.0,
                max_price=7950.0,
                modal_price=7550.0,
                price_unit="Rs/Quintal",
                observation_date="2026-10-28",
                source="AGMARKNET & Karnataka APMC Official"
            ),
            MarketObservation(
                commodity_name="Tomato",
                commodity_name_kn="ಟೊಮೇಟೊ",
                variety="Hybrid",
                market_center="Kolar APMC",
                district="Kolar",
                state="Karnataka",
                min_price=1200.0,
                max_price=1800.0,
                modal_price=1500.0,
                price_unit="Rs/Quintal",
                observation_date="2026-10-29",
                source="AGMARKNET & Karnataka APMC Official"
            ),
            MarketObservation(
                commodity_name="Onion",
                commodity_name_kn="ಈರುಳ್ಳಿ",
                variety="Bellary Red",
                market_center="Yeshwanthpur APMC",
                district="Bengaluru Urban",
                state="Karnataka",
                min_price=2100.0,
                max_price=2900.0,
                modal_price=2500.0,
                price_unit="Rs/Quintal",
                observation_date="2026-10-29",
                source="AGMARKNET & Karnataka APMC Official"
            )
        ]
        db.add_all(market_data)
        db.commit()

    # 6. Seed Nearby Agricultural Services (KVKs, Soil Testing Labs, RSKs)
    if db.query(NearbyService).count() == 0:
        services_data = [
            NearbyService(
                service_type="Krishi Vigyan Kendra (KVK)",
                name="ICAR - Krishi Vigyan Kendra, VC Farm",
                district="Mandya",
                state="Karnataka",
                address="Visveswaraya Canal Farm, Mandya, Karnataka 571405",
                pin_code="571405",
                phone="08232-277456",
                latitude=12.5562,
                longitude=76.8839,
                verified=True
            ),
            NearbyService(
                service_type="Soil Testing Laboratory",
                name="District Soil & Water Testing Laboratory",
                district="Mandya",
                state="Karnataka",
                address="Department of Agriculture, APMC Yard, Mandya, Karnataka",
                pin_code="571401",
                phone="08232-220145",
                latitude=12.5255,
                longitude=76.9012,
                verified=True
            ),
            NearbyService(
                service_type="Raitha Samparka Kendra (RSK)",
                name="Raitha Samparka Kendra, Pandavapura",
                district="Mandya",
                state="Karnataka",
                address="Near Mini Vidhana Soudha, Pandavapura, Mandya",
                pin_code="571434",
                phone="08236-255120",
                latitude=12.4988,
                longitude=76.6711,
                verified=True
            ),
            NearbyService(
                service_type="APMC Market Yard",
                name="Agricultural Produce Market Committee (APMC) Mandya",
                district="Mandya",
                state="Karnataka",
                address="Bandigowda Layout, Mandya, Karnataka 571401",
                pin_code="571401",
                phone="08232-224830",
                latitude=12.5204,
                longitude=76.8925,
                verified=True
            )
        ]
        db.add_all(services_data)
        db.commit()

    logger.info("Database seeding completed successfully.")
