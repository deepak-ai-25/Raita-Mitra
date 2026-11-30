import os
import shutil
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Response
from fastapi.responses import Response
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.core.security import verify_password, hash_password, create_access_token, decode_access_token
from backend.app.models.models import (
    User, FarmerProfile, Crop, CropGuide, CropPlan, CropTask,
    MarketObservation, GovernmentScheme, UploadedDocument, Conversation, ConversationMessage
)
from backend.app.schemas.schemas import (
    UserCreate, UserLogin, Token, UserResponse,
    FarmerProfileCreate, FarmerProfileUpdate, FarmerProfileResponse,
    ChatRequest, ChatResponse,
    CropRecommendationResponse,
    ProfitabilityInput, ProfitabilityResponse,
    SchemeAssessmentResponse,
    MarketObservationItem,
    CropPlanCreate, CropPlanResponse,
    DocumentUploadResponse
)
from backend.app.services.ai_orchestrator import ai_orchestrator
from backend.app.services.crop_recommendation_service import crop_recommendation_service
from backend.app.services.profitability_service import profitability_service
from backend.app.services.scheme_eligibility_service import scheme_eligibility_service
from backend.app.services.market_service import market_service
from backend.app.services.calendar_service import calendar_service
from backend.app.services.document_service import document_service
from backend.app.services.report_service import report_service
from backend.app.services.nearby_service import nearby_service
from backend.app.services.weather_service import weather_service
from backend.app.services.groq_service import groq_service

api_router = APIRouter(prefix="/v1")

# --- Dependencies ---
def get_current_user_optional(db: Session = Depends(get_db)) -> Optional[User]:
    # Return demo user if exists for smooth unauthenticated usage, or None
    user = db.query(User).filter(User.phone_or_email == "farmer@krishi.in").first()
    return user

# --- Health & Diagnostics ---
@api_router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "app": "Krishi Mitra",
        "version": "1.0.0",
        "groq_configured": groq_service.is_configured(),
        "groq_model": groq_service.model,
    }

# --- Auth Endpoints ---
@api_router.post("/auth/register", response_model=Token)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.phone_or_email == user_in.phone_or_email).first()
    if existing:
        raise HTTPException(status_code=400, detail="User already registered with this phone/email.")

    user = User(
        phone_or_email=user_in.phone_or_email,
        hashed_password=hash_password(user_in.password),
        full_name=user_in.full_name or "Farmer",
        preferred_language=user_in.preferred_language,
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": str(user.id), "phone": user.phone_or_email})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "phone_or_email": user.phone_or_email,
            "full_name": user.full_name,
            "preferred_language": user.preferred_language
        }
    }

@api_router.post("/auth/login", response_model=Token)
def login(login_in: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.phone_or_email == login_in.phone_or_email).first()
    if not user or not verify_password(login_in.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid phone/email or password.")

    token = create_access_token({"sub": str(user.id), "phone": user.phone_or_email})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "phone_or_email": user.phone_or_email,
            "full_name": user.full_name,
            "preferred_language": user.preferred_language
        }
    }

# --- 26. Required Groq Chat Endpoint ---
@api_router.post("/chat", response_model=ChatResponse)
def chat_with_assistant(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    user_id = current_user.id if current_user else None
    return ai_orchestrator.process_chat(db=db, request=request, user_id=user_id)

@api_router.get("/chat/conversations")
def list_conversations(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    user_id = current_user.id if current_user else None
    convs = db.query(Conversation).order_by(Conversation.updated_at.desc()).limit(20).all()
    return [
        {
            "id": c.id,
            "title": c.title,
            "language": c.language,
            "created_at": c.created_at,
            "updated_at": c.updated_at
        }
        for c in convs
    ]

@api_router.get("/chat/history/{conversation_id}")
def get_conversation_history(
    conversation_id: str,
    db: Session = Depends(get_db)
):
    msgs = (
        db.query(ConversationMessage)
        .filter(ConversationMessage.conversation_id == conversation_id)
        .order_by(ConversationMessage.created_at.asc())
        .all()
    )
    return [
        {
            "id": m.id,
            "sender": m.sender,
            "content": m.content,
            "language": m.language,
            "citations": m.citations or [],
            "follow_up_questions": m.follow_up_questions or [],
            "warnings": m.warnings or [],
            "provider": m.provider,
            "created_at": m.created_at
        }
        for m in msgs
    ]

# --- Farmer Profile Endpoints ---
@api_router.get("/profile", response_model=Optional[FarmerProfileResponse])
def get_farmer_profile(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    if not current_user:
        return None
    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == current_user.id).first()
    return profile

@api_router.post("/profile", response_model=FarmerProfileResponse)
def save_farmer_profile(
    profile_in: FarmerProfileCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required")

    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == current_user.id).first()
    if profile:
        # Update existing
        for k, v in profile_in.dict().items():
            setattr(profile, k, v)
    else:
        # Create new
        profile = FarmerProfile(**profile_in.dict(), user_id=current_user.id)
        db.add(profile)

    db.commit()
    db.refresh(profile)
    return profile

# --- Crop Recommendations & Cultivation Guides ---
@api_router.get("/crops/recommendations", response_model=CropRecommendationResponse)
def get_crop_recommendations(
    season: Optional[str] = None,
    district: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == current_user.id).first() if current_user else None
    return crop_recommendation_service.evaluate_suitability(
        db=db,
        profile=profile,
        season_override=season,
        district_override=district
    )

@api_router.get("/crops")
def list_crops(db: Session = Depends(get_db)):
    crops = db.query(Crop).all()
    return crops

@api_router.get("/crops/{crop_id}/guide")
def get_crop_guide(crop_id: int, db: Session = Depends(get_db)):
    crop = db.query(Crop).filter(Crop.id == crop_id).first()
    if not crop:
        raise HTTPException(status_code=404, detail="Crop not found")
    guides = db.query(CropGuide).filter(CropGuide.crop_id == crop_id).order_by(CropGuide.stage_order.asc()).all()
    return {
        "crop_name": crop.name_en,
        "crop_name_kn": crop.name_kn,
        "category": crop.category,
        "stages": guides
    }

# --- Deterministic Profitability Calculator ---
@api_router.post("/calculator/profitability", response_model=ProfitabilityResponse)
def calculate_profitability(input_data: ProfitabilityInput):
    return profitability_service.calculate_crop_profitability(input_data)

# --- Government Scheme Discovery & Rule Eligibility ---
@api_router.get("/schemes")
def list_schemes(db: Session = Depends(get_db)):
    schemes = db.query(GovernmentScheme).filter(GovernmentScheme.is_active == True).all()
    return schemes

@api_router.post("/schemes/evaluate", response_model=SchemeAssessmentResponse)
def evaluate_schemes(
    extra_answers: Optional[Dict[str, Any]] = None,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == current_user.id).first() if current_user else None
    return scheme_eligibility_service.evaluate_all_schemes(
        db=db,
        profile=profile,
        extra_answers=extra_answers
    )

# --- Market Prices ---
@api_router.get("/market/prices", response_model=List[MarketObservationItem])
def get_market_prices(
    commodity: Optional[str] = None,
    district: Optional[str] = None,
    state: Optional[str] = "Karnataka",
    limit: int = 50,
    db: Session = Depends(get_db)
):
    return market_service.query_prices(db=db, commodity=commodity, district=district, state=state, limit=limit)

@api_router.get("/market/summary")
def get_market_summary(commodity: str, db: Session = Depends(get_db)):
    return market_service.get_commodity_summary(db=db, commodity=commodity)

# --- Crop Calendar & Tasks ---
@api_router.post("/calendar/plans", response_model=CropPlanResponse)
def create_crop_plan(
    plan_in: CropPlanCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    user_id = current_user.id if current_user else 1
    return calendar_service.create_crop_plan(db=db, user_id=user_id, data=plan_in)

@api_router.get("/calendar/plans", response_model=List[CropPlanResponse])
def get_user_crop_plans(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    user_id = current_user.id if current_user else 1
    plans = db.query(CropPlan).filter(CropPlan.user_id == user_id).order_by(CropPlan.id.desc()).all()
    return plans

@api_router.put("/calendar/tasks/{task_id}/status")
def update_task_status(
    task_id: int,
    status: str,
    db: Session = Depends(get_db)
):
    updated = calendar_service.update_task_status(db=db, task_id=task_id, status=status)
    if not updated:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"success": True, "task_id": updated.id, "status": updated.status}

# --- Document OCR & Explanation ---
@api_router.post("/documents/upload", response_model=DocumentUploadResponse)
def upload_agricultural_document(
    file: UploadFile = File(...),
    document_category: str = Form("Soil Health Card"),
    language: str = Form("kn"),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    user_id = current_user.id if current_user else 1
    os.makedirs("uploads", exist_ok=True)
    saved_path = os.path.join("uploads", file.filename)

    with open(saved_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # OCR and field parsing
    extracted_info = document_service.extract_document(saved_path, document_category=document_category)

    # Groq Plain-Language Multilingual Explanation
    explanation = document_service.generate_plain_explanation(
        extracted_text=extracted_info["extracted_text"],
        structured_data=extracted_info["structured_data"],
        language=language
    )

    doc_record = UploadedDocument(
        user_id=user_id,
        file_name=file.filename,
        file_type=file.content_type or "application/octet-stream",
        file_path=saved_path,
        document_category=document_category,
        ocr_status=extracted_info["ocr_status"],
        extracted_text=extracted_info["extracted_text"],
        structured_data=extracted_info["structured_data"],
        plain_explanation=explanation
    )
    db.add(doc_record)
    db.commit()
    db.refresh(doc_record)

    return doc_record

@api_router.get("/documents", response_model=List[DocumentUploadResponse])
def get_user_documents(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    user_id = current_user.id if current_user else 1
    return db.query(UploadedDocument).filter(UploadedDocument.user_id == user_id).all()

# --- Nearby Agricultural Directory ---
@api_router.get("/nearby/services")
def get_nearby_services(
    district: Optional[str] = None,
    service_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    return nearby_service.search_services(db=db, district=district, service_type=service_type)

# --- Weather Advisories ---
@api_router.get("/weather")
def get_weather(district: str = "Mandya"):
    return weather_service.get_weather_forecast(district=district)

# --- Report Exports ---
@api_router.post("/reports/export")
def export_report(
    payload: Dict[str, Any]
):
    fmt = payload.get("format", "txt").lower()
    title = payload.get("title", "Agricultural Advisory Report")
    lang = payload.get("language", "en")

    if fmt == "pdf":
        pdf_bytes = report_service.generate_pdf_report(title=title, data=payload, language=lang)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=krishi_mitra_{title.lower().replace(' ', '_')}.pdf"}
        )
    else:
        txt_content = report_service.generate_txt_report(title=title, data=payload, language=lang)
        return Response(
            content=txt_content,
            media_type="text/plain; charset=utf-8",
            headers={"Content-Disposition": f"attachment; filename=krishi_mitra_{title.lower().replace(' ', '_')}.txt"}
        )
