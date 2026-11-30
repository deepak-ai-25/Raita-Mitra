from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

# --- Auth Schemas ---
class UserCreate(BaseModel):
    phone_or_email: str
    password: str
    full_name: Optional[str] = None
    preferred_language: str = "kn"

class UserLogin(BaseModel):
    phone_or_email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]

class UserResponse(BaseModel):
    id: int
    phone_or_email: str
    full_name: Optional[str]
    preferred_language: str
    created_at: datetime

# --- Farmer Profile Schemas ---
class FarmerProfileBase(BaseModel):
    farm_name: str = "My Farm"
    state: str = "Karnataka"
    district: str = "Mandya"
    taluk: Optional[str] = None
    village: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    farm_size: float = 2.0
    farm_size_unit: str = "Acres"
    soil_type: str = "Red Sandy Loam"
    soil_ph: Optional[float] = 6.8
    nitrogen_level: Optional[str] = "Medium"
    phosphorus_level: Optional[str] = "Medium"
    potassium_level: Optional[str] = "High"
    organic_carbon: Optional[float] = 0.55
    irrigation_available: bool = True
    irrigation_type: str = "Drip"
    water_source: str = "Borewell"
    current_crops: List[str] = Field(default_factory=list)
    previous_crops: List[str] = Field(default_factory=list)
    farming_season: str = "Kharif"
    farming_type: str = "Conventional"
    budget_range: str = "Medium"

class FarmerProfileCreate(FarmerProfileBase):
    pass

class FarmerProfileUpdate(BaseModel):
    farm_name: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    taluk: Optional[str] = None
    village: Optional[str] = None
    farm_size: Optional[float] = None
    farm_size_unit: Optional[str] = None
    soil_type: Optional[str] = None
    soil_ph: Optional[float] = None
    nitrogen_level: Optional[str] = None
    phosphorus_level: Optional[str] = None
    potassium_level: Optional[str] = None
    organic_carbon: Optional[float] = None
    irrigation_available: Optional[bool] = None
    irrigation_type: Optional[str] = None
    water_source: Optional[str] = None
    current_crops: Optional[List[str]] = None
    previous_crops: Optional[List[str]] = None
    farming_season: Optional[str] = None
    farming_type: Optional[str] = None
    budget_range: Optional[str] = None

class FarmerProfileResponse(FarmerProfileBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# --- Chat & RAG Schemas ---
class CitationItem(BaseModel):
    title: str
    publishing_org: str
    url: Optional[str] = None
    passage: Optional[str] = None
    last_verified: Optional[str] = None

class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    language: Optional[str] = "kn"
    farm_profile_id: Optional[int] = None

class ChatResponse(BaseModel):
    conversation_id: str
    answer: str
    language: str
    citations: List[CitationItem] = Field(default_factory=list)
    follow_up_questions: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    provider: str = "groq"

# --- Crop Recommendation Schemas ---
class CropSuitabilityItem(BaseModel):
    crop_id: int
    crop_name: str
    crop_name_kn: str
    crop_name_hi: str
    category: str
    suitability_score: int  # 0-100%
    is_high_value_alternative: bool
    suitability_explanation: str
    soil_match: str
    water_requirements: str
    growing_duration_days: str
    planting_season: str
    estimated_cost_per_acre: str
    estimated_yield_per_acre: str
    major_risks: str
    citations: List[CitationItem] = Field(default_factory=list)

class CropRecommendationResponse(BaseModel):
    primary_recommendations: List[CropSuitabilityItem]
    high_value_alternatives: List[CropSuitabilityItem]
    farmer_profile_summary: Dict[str, Any]
    disclaimer: str

# --- Profitability Calculator Schemas ---
class CostBreakdown(BaseModel):
    seeds: float = 0.0
    land_preparation: float = 0.0
    fertilizers_and_manure: float = 0.0
    crop_protection_and_pesticides: float = 0.0
    irrigation_electricity: float = 0.0
    labor: float = 0.0
    machinery_rent: float = 0.0
    harvesting: float = 0.0
    packaging_and_bags: float = 0.0
    transportation: float = 0.0
    storage_and_market_cess: float = 0.0

class ScenarioResult(BaseModel):
    scenario: str  # "Conservative (Low)", "Expected (Modal)", "Optimistic (High)"
    yield_amount: float
    yield_unit: str
    price_per_unit: float
    gross_revenue: float
    total_costs: float
    net_return: float
    roi_percentage: float

class ProfitabilityInput(BaseModel):
    crop_name: str
    farm_area: float = 1.0
    area_unit: str = "Acres"
    expected_yield_per_acre: float
    yield_unit: str = "Quintals"
    farm_gate_price_per_unit: float
    costs: CostBreakdown

class ProfitabilityResponse(BaseModel):
    crop_name: str
    farm_area: float
    area_unit: str
    total_cost: float
    cost_per_area_unit: float
    gross_revenue: float
    net_return: float
    break_even_price: float
    roi_percentage: float
    break_even_yield: float
    scenarios: List[ScenarioResult]
    cost_breakdown_percentages: Dict[str, float]
    disclaimer: str

# --- Scheme Eligibility Schemas ---
class ConditionEvaluation(BaseModel):
    rule_code: str
    description: str
    field_name: str
    status: str  # SATISFIED, NOT_SATISFIED, UNKNOWN, NOT_APPLICABLE
    explanation: str

class SchemeEligibilityResult(BaseModel):
    scheme_id: int
    scheme_code: str
    scheme_name: str
    scheme_name_kn: str
    administering_authority: str
    overall_status: str  # POTENTIALLY_ELIGIBLE, POTENTIALLY_INELIGIBLE, MORE_INFO_REQUIRED
    status_explanation: str
    conditions: List[ConditionEvaluation]
    required_documents: List[str]
    benefits_summary: str
    application_procedure: Optional[str]
    official_url: Optional[str]
    last_verified_date: str

class SchemeAssessmentResponse(BaseModel):
    schemes: List[SchemeEligibilityResult]
    disclaimer: str

# --- Market Schemas ---
class MarketObservationItem(BaseModel):
    id: int
    commodity_name: str
    commodity_name_kn: Optional[str]
    variety: str
    market_center: str
    district: str
    state: str
    min_price: float
    max_price: float
    modal_price: float
    price_unit: str
    observation_date: str
    source: str
    retrieved_at: datetime

    class Config:
        from_attributes = True

# --- Calendar & Task Schemas ---
class CropTaskResponse(BaseModel):
    id: int
    task_title_en: str
    task_title_kn: str
    task_description: Optional[str]
    due_date: datetime
    priority: str
    status: str
    rationale: Optional[str]

    class Config:
        from_attributes = True

class CropPlanCreate(BaseModel):
    crop_id: int
    planting_date: datetime
    total_area: float = 1.0
    area_unit: str = "Acres"
    notes: Optional[str] = None

class CropPlanResponse(BaseModel):
    id: int
    crop_name: str
    planting_date: datetime
    total_area: float
    area_unit: str
    status: str
    tasks: List[CropTaskResponse] = Field(default_factory=list)

    class Config:
        from_attributes = True

# --- Document OCR Schemas ---
class DocumentUploadResponse(BaseModel):
    id: int
    file_name: str
    document_category: str
    ocr_status: str
    extracted_text: Optional[str]
    structured_data: Dict[str, Any]
    plain_explanation: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
