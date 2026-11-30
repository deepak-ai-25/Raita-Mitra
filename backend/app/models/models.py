from sqlalchemy import (
    Column, Integer, String, Float, Boolean, Text, DateTime, ForeignKey, JSON
)
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from backend.app.core.database import Base

def utc_now():
    return datetime.now(timezone.utc)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    phone_or_email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(150), nullable=True)
    preferred_language = Column(String(10), default="kn")  # kn, en, hi
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    # Relationships
    profiles = relationship("FarmerProfile", back_populates="user", cascade="all, delete-orphan")
    conversations = relationship("Conversation", back_populates="user", cascade="all, delete-orphan")
    documents = relationship("UploadedDocument", back_populates="user", cascade="all, delete-orphan")
    crop_plans = relationship("CropPlan", back_populates="user", cascade="all, delete-orphan")
    assessments = relationship("SchemeEligibilityAssessment", back_populates="user", cascade="all, delete-orphan")


class FarmerProfile(Base):
    __tablename__ = "farmer_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    farm_name = Column(String(150), default="My Farm")
    state = Column(String(100), default="Karnataka")
    district = Column(String(100), default="Mandya")
    taluk = Column(String(100), nullable=True)
    village = Column(String(100), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)

    # Land details
    farm_size = Column(Float, default=2.0)
    farm_size_unit = Column(String(20), default="Acres")  # Acres, Guntas, Hectares

    # Soil characteristics
    soil_type = Column(String(100), default="Red Sandy Loam")  # Red Sandy Loam, Black Cotton, Clayey, Alluvial, Laterite
    soil_ph = Column(Float, nullable=True)
    nitrogen_level = Column(String(50), nullable=True)  # Low, Medium, High or kg/ha
    phosphorus_level = Column(String(50), nullable=True)
    potassium_level = Column(String(50), nullable=True)
    organic_carbon = Column(Float, nullable=True)

    # Water & Irrigation
    irrigation_available = Column(Boolean, default=True)
    irrigation_type = Column(String(100), default="Borewell Drip")  # Drip, Sprinkler, Flood, Rainfed
    water_source = Column(String(100), default="Borewell")  # Borewell, Canal, Open Well, Rainfed, Farm Pond

    # Crops & History
    current_crops = Column(JSON, default=list)  # list of strings
    previous_crops = Column(JSON, default=list)
    farming_season = Column(String(50), default="Kharif")  # Kharif, Rabi, Summer
    farming_type = Column(String(50), default="Conventional")  # Conventional, Organic, Natural, Mixed
    budget_range = Column(String(50), default="Medium")  # Low (<25k), Medium (25k-60k), High (>60k)

    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    user = relationship("User", back_populates="profiles")


class Crop(Base):
    __tablename__ = "crops"

    id = Column(Integer, primary_key=True, index=True)
    name_en = Column(String(100), unique=True, index=True, nullable=False)
    name_kn = Column(String(100), nullable=False)
    name_hi = Column(String(100), nullable=False)
    category = Column(String(50), default="Field Crop")  # Cereal, Pulse, Commercial, Oilseed, Horticulture, Spices

    # Agronomic conditions
    ideal_soil_types = Column(JSON, default=list)
    min_ph = Column(Float, default=6.0)
    max_ph = Column(Float, default=7.5)
    water_requirement_level = Column(String(50), default="Medium")  # Low, Medium, High
    irrigation_needed = Column(Boolean, default=False)
    duration_days_min = Column(Integer, default=90)
    duration_days_max = Column(Integer, default=120)
    suitable_seasons = Column(JSON, default=list)  # Kharif, Rabi, Summer
    suitable_districts = Column(JSON, default=list)  # ["All"] or specific Karnataka districts

    # Economics
    cost_per_acre_min = Column(Float, default=15000.0)
    cost_per_acre_max = Column(Float, default=25000.0)
    yield_per_acre_min = Column(Float, default=15.0)
    yield_per_acre_max = Column(Float, default=25.0)
    yield_unit = Column(String(30), default="Quintals/Acre")
    avg_market_price = Column(Float, default=2200.0)  # INR per quintal

    # Information & alternatives
    is_high_value_alternative = Column(Boolean, default=False)
    major_risks_en = Column(Text, nullable=True)
    major_risks_kn = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utc_now)

    guides = relationship("CropGuide", back_populates="crop", cascade="all, delete-orphan")


class CropGuide(Base):
    __tablename__ = "crop_guides"

    id = Column(Integer, primary_key=True, index=True)
    crop_id = Column(Integer, ForeignKey("crops.id"), nullable=False, index=True)
    stage_name = Column(String(100), nullable=False)
    stage_order = Column(Integer, default=1)
    days_from_sowing_start = Column(Integer, default=0)
    days_from_sowing_end = Column(Integer, default=15)
    instructions_en = Column(Text, nullable=False)
    instructions_kn = Column(Text, nullable=False)
    instructions_hi = Column(Text, nullable=False)
    inputs_needed = Column(String(255), nullable=True)
    warnings = Column(String(255), nullable=True)
    source_authority = Column(String(150), default="University of Agricultural Sciences, Bangalore (UASB)")

    crop = relationship("Crop", back_populates="guides")


class CropPlan(Base):
    __tablename__ = "crop_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    crop_id = Column(Integer, ForeignKey("crops.id"), nullable=False)
    crop_name = Column(String(100), nullable=False)
    planting_date = Column(DateTime, nullable=False)
    total_area = Column(Float, default=1.0)
    area_unit = Column(String(20), default="Acres")
    status = Column(String(50), default="ACTIVE")  # ACTIVE, COMPLETED, CANCELLED
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utc_now)

    user = relationship("User", back_populates="crop_plans")
    tasks = relationship("CropTask", back_populates="plan", cascade="all, delete-orphan")
    expenses = relationship("FarmExpense", back_populates="plan", cascade="all, delete-orphan")


class CropTask(Base):
    __tablename__ = "crop_tasks"

    id = Column(Integer, primary_key=True, index=True)
    crop_plan_id = Column(Integer, ForeignKey("crop_plans.id"), nullable=False, index=True)
    task_title_en = Column(String(200), nullable=False)
    task_title_kn = Column(String(200), nullable=False)
    task_description = Column(Text, nullable=True)
    due_date = Column(DateTime, nullable=False)
    priority = Column(String(20), default="MEDIUM")  # HIGH, MEDIUM, LOW
    status = Column(String(30), default="PENDING")  # PENDING, COMPLETED, SNOOZED
    rationale = Column(String(255), nullable=True)
    completed_at = Column(DateTime, nullable=True)

    plan = relationship("CropPlan", back_populates="tasks")


class FarmExpense(Base):
    __tablename__ = "farm_expenses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    crop_plan_id = Column(Integer, ForeignKey("crop_plans.id"), nullable=True)
    category = Column(String(50), nullable=False)  # Seeds, Fertilizer, Labor, Irrigation, Machinery, Harvest, Transport
    amount = Column(Float, nullable=False)
    description = Column(String(255), nullable=True)
    expense_date = Column(DateTime, default=utc_now)

    plan = relationship("CropPlan", back_populates="expenses")


class AgriculturalSource(Base):
    __tablename__ = "agricultural_sources"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    publishing_org = Column(String(150), nullable=False)  # ICAR, UAS Bangalore, UAS Dharwad, KVK, IMD, DAC&FW
    url = Column(String(500), nullable=True)
    publication_date = Column(String(50), nullable=True)
    last_verified_date = Column(String(50), default="2026-01-15")
    region = Column(String(100), default="Karnataka")
    crop = Column(String(100), nullable=True)
    topic = Column(String(100), nullable=False)  # Package of Practices, Pest Management, Soil Health, Schemes
    language = Column(String(10), default="kn")
    version = Column(String(50), default="2025-2026.1")

    documents = relationship("KnowledgeDocument", back_populates="source", cascade="all, delete-orphan")


class KnowledgeDocument(Base):
    __tablename__ = "knowledge_documents"

    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("agricultural_sources.id"), nullable=False, index=True)
    topic = Column(String(100), nullable=False)
    title = Column(String(255), nullable=False)
    content_en = Column(Text, nullable=False)
    content_kn = Column(Text, nullable=False)
    content_hi = Column(Text, nullable=True)
    keywords = Column(JSON, default=list)

    source = relationship("AgriculturalSource", back_populates="documents")


class GovernmentScheme(Base):
    __tablename__ = "government_schemes"

    id = Column(Integer, primary_key=True, index=True)
    scheme_code = Column(String(50), unique=True, index=True, nullable=False)
    official_name_en = Column(String(255), nullable=False)
    official_name_kn = Column(String(255), nullable=False)
    official_name_hi = Column(String(255), nullable=False)
    administering_authority = Column(String(150), nullable=False)
    description_en = Column(Text, nullable=False)
    description_kn = Column(Text, nullable=False)
    description_hi = Column(Text, nullable=True)
    benefits_summary = Column(Text, nullable=False)
    applicable_region = Column(String(100), default="Karnataka")
    required_documents = Column(JSON, default=list)
    application_procedure = Column(Text, nullable=True)
    official_url = Column(String(500), nullable=True)
    last_verified_date = Column(String(50), default="2026-01-20")
    is_active = Column(Boolean, default=True)

    rules = relationship("SchemeEligibilityRule", back_populates="scheme", cascade="all, delete-orphan")
    assessments = relationship("SchemeEligibilityAssessment", back_populates="scheme")


class SchemeEligibilityRule(Base):
    __tablename__ = "scheme_eligibility_rules"

    id = Column(Integer, primary_key=True, index=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id"), nullable=False, index=True)
    rule_code = Column(String(50), nullable=False)
    field_name = Column(String(100), nullable=False)  # farm_size, state, irrigation_available, soil_type, etc.
    operator = Column(String(20), nullable=False)  # LTE, GTE, EQ, IN, CONTAINS
    expected_value = Column(String(100), nullable=False)
    condition_description_en = Column(String(255), nullable=False)
    condition_description_kn = Column(String(255), nullable=False)
    is_mandatory = Column(Boolean, default=True)

    scheme = relationship("GovernmentScheme", back_populates="rules")


class SchemeEligibilityAssessment(Base):
    __tablename__ = "scheme_eligibility_assessments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id"), nullable=False, index=True)
    overall_status = Column(String(50), nullable=False)  # POTENTIALLY_ELIGIBLE, POTENTIALLY_INELIGIBLE, MORE_INFO_REQUIRED
    evaluation_details = Column(JSON, default=list)
    missing_fields = Column(JSON, default=list)
    evaluated_at = Column(DateTime, default=utc_now)

    user = relationship("User", back_populates="assessments")
    scheme = relationship("GovernmentScheme", back_populates="assessments")


class MarketObservation(Base):
    __tablename__ = "market_observations"

    id = Column(Integer, primary_key=True, index=True)
    commodity_name = Column(String(100), index=True, nullable=False)
    commodity_name_kn = Column(String(100), nullable=True)
    variety = Column(String(100), default="Common")
    market_center = Column(String(150), index=True, nullable=False)
    district = Column(String(100), index=True, nullable=False)
    state = Column(String(100), default="Karnataka")
    min_price = Column(Float, nullable=False)
    max_price = Column(Float, nullable=False)
    modal_price = Column(Float, nullable=False)
    price_unit = Column(String(30), default="Rs/Quintal")
    observation_date = Column(String(50), nullable=False)
    source = Column(String(100), default="AGMARKNET Official Portal")
    retrieved_at = Column(DateTime, default=utc_now)


class NearbyService(Base):
    __tablename__ = "nearby_services"

    id = Column(Integer, primary_key=True, index=True)
    service_type = Column(String(100), nullable=False)  # Soil Testing Lab, KVK, Raitha Samparka Kendra, Seed Center, APMC Mandi
    name = Column(String(200), nullable=False)
    district = Column(String(100), index=True, nullable=False)
    state = Column(String(100), default="Karnataka")
    address = Column(String(300), nullable=False)
    pin_code = Column(String(20), nullable=True)
    phone = Column(String(50), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    verified = Column(Boolean, default=True)


class UploadedDocument(Base):
    __tablename__ = "uploaded_documents"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    file_name = Column(String(255), nullable=False)
    file_type = Column(String(50), nullable=False)
    file_path = Column(String(500), nullable=False)
    document_category = Column(String(50), default="Soil Health Card")  # Soil Health Card, RTC / Pahani, Scheme Letter
    ocr_status = Column(String(50), default="SUCCESS")
    extracted_text = Column(Text, nullable=True)
    structured_data = Column(JSON, default=dict)
    plain_explanation = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utc_now)

    user = relationship("User", back_populates="documents")


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(String(64), primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    title = Column(String(200), default="New Farming Query")
    language = Column(String(10), default="kn")
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    user = relationship("User", back_populates="conversations")
    messages = relationship("ConversationMessage", back_populates="conversation", cascade="all, delete-orphan")


class ConversationMessage(Base):
    __tablename__ = "conversation_messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(String(64), ForeignKey("conversations.id"), nullable=False, index=True)
    sender = Column(String(20), nullable=False)  # user or assistant
    content = Column(Text, nullable=False)
    language = Column(String(10), default="kn")
    citations = Column(JSON, default=list)
    follow_up_questions = Column(JSON, default=list)
    warnings = Column(JSON, default=list)
    provider = Column(String(50), default="groq")
    created_at = Column(DateTime, default=utc_now)

    conversation = relationship("Conversation", back_populates="messages")
