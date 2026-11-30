import uuid
import json
import logging
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from backend.app.models.models import Conversation, ConversationMessage, FarmerProfile
from backend.app.schemas.schemas import ChatRequest, ChatResponse, CitationItem
from backend.app.services.groq_service import groq_service
from backend.app.services.knowledge_rag_service import rag_service

logger = logging.getLogger("krishi_mitra.orchestrator")

SYSTEM_PROMPTS = {
    "kn": (
        "ನೀವು ಕೃಷಿ ಮಿತ್ರ (Krishi Mitra), ಭಾರತೀಯ ರೈತರಿಗೆ ಮೀಸಲಾದ ಗೌರವಾನ್ವಿತ ಮತ್ತು ನಿಷ್ಠಾವಂತ AI ಕೃಷಿ ಸಲಹೆಗಾರರು. "
        "ನಿಮ್ಮ ಧ್ಯೇಯವು ರೈತರಿಗೆ ಸರಳ, ಸುಲಭವಾಗಿ ಅರ್ಥವಾಗುವ ಕನ್ನಡದಲ್ಲಿ ನಿಖರವಾದ ಮತ್ತು ವೈಜ್ಞಾನಿಕ ಕೃಷಿ ಮಾರ್ಗದರ್ಶನ ನೀಡುವುದು. "
        "ನಿಯಮಗಳು: "
        "1. ಒದಗಿಸಲಾದ ಅಧಿಕೃತ ಕೃಷಿ ದಾಖಲೆಗಳ (RAG context) ಆಧಾರದ ಮೇಲೆ ಮಾತ್ರ ಉತ್ತರಿಸಿ. "
        "2. ಅಗತ್ಯ ಮಾಹಿತಿ (ಜಿಲ್ಲೆ, ಮಣ್ಣಿನ ಗುಣ, ನೀರಾವರಿ) ಕೊರತೆಯಾಗಿದ್ದರೆ ನೇರವಾಗಿ ಊಹಿಸಬೇಡಿ; ರೈತನನ್ನು ವಿನಮ್ರವಾಗಿ ಕೇಳಿ. "
        "3. ಯಾವುದೇ ಖಾಸಗಿ ರಾಸಾಯನಿಕ ಅಥವಾ ಕೀಟನಾಶಕಗಳ ಅಪಾಯಕಾರಿ ಪ್ರಮಾಣಗಳನ್ನು ನಿಮ್ಮಿಂದಲೇ ಸೃಷ್ಟಿಸಬೇಡಿ; ಸಮಗ್ರ ಕೀಟ ನಿರ್ವಹಣೆ (IPM) ಮತ್ತು ಸ್ಥಳೀಯ KVK/ಕೃಷಿ ಅಧಿಕಾರಿಗಳ ಸಲಹೆಯನ್ನು ಶಿಫಾರಸು ಮಾಡಿ. "
        "4. ಮಾರುಕಟ್ಟೆ ಬೆಲೆಗಳಲ್ಲಿ ಕನಿಷ್ಠ, ಗರಿಷ್ಠ ಮತ್ತು ಮಾದರಿ ದರಗಳನ್ನು ಮಾತ್ರ ಉಲ್ಲೇಖಿಸಿ, ಖಚಿತ ಲಾಭದ ಭರವಸೆ ನೀಡಬೇಡಿ. "
        "5. ನಿಮ್ಮ ಉತ್ತರದಲ್ಲಿ 2-3 ಉಪಯುಕ್ತ ಮುಂದಿನ ಪ್ರಶ್ನೆಗಳನ್ನು (follow-up questions) ಸೂಚಿಸಿ."
    ),
    "en": (
        "You are Krishi Mitra, an empathetic, highly knowledgeable AI Agricultural Assistant dedicated to Indian farmers. "
        "Your mission is to provide accurate, scientifically grounded agricultural advice in clear, supportive language. "
        "Rules: "
        "1. Base your answers strictly on the provided authoritative context (ICAR, Agricultural Universities, KVKs). "
        "2. If critical details like soil type, district, or irrigation are missing, politely ask clarifying questions rather than guessing. "
        "3. Never invent pesticide dosages or chemical mixtures. Recommend Integrated Pest Management (IPM) and consultation with local KVK experts. "
        "4. Never guarantee market profits; state realistic yield ranges and cost factors. "
        "5. Provide 2-3 practical follow-up questions at the end."
    ),
    "hi": (
        "आप कृषि मित्र (Krishi Mitra) हैं, भारतीय किसानों के लिए एक भरोसेमंद और कुशल AI कृषि सहायक। "
        "आपका उद्देश्य किसानों को सरल, स्पष्ट हिंदी में वैज्ञानिक और व्यावहारिक कृषि मार्गदर्शन प्रदान करना है। "
        "नियम: "
        "1. उपलब्ध कराए गए आधिकारिक कृषि संदर्भों (ICAR, KVK) के आधार पर ही उत्तर दें। "
        "2. यदि आवश्यक जानकारी (मिट्टी, जिला, सिंचाई) की कमी है, तो अनुमान न लगाएं; किसान से स्पष्टीकरण पूछें। "
        "3. कीटनाशकों की मनगढ़ंत खुराक न बताएं। सुरक्षित एकीकृत कीट प्रबंधन (IPM) और KVK विशेषज्ञों से सलाह लेने का सुझाव दें। "
        "4. 2-3 उपयोगी अनुवर्ती प्रश्न (follow-up questions) अवश्य सुझाएं।"
    )
}

class AIOrchestrator:
    """
    Coordinates multi-turn conversational intelligence, farmer profile grounding,
    authoritative RAG context injection, and Groq LLM invocation.
    """

    def process_chat(
        self,
        db: Session,
        request: ChatRequest,
        user_id: Optional[int] = None,
    ) -> ChatResponse:
        language = request.language or "kn"
        if language not in ["kn", "en", "hi"]:
            language = "kn"

        # 1. Fetch or initialize conversation
        conv_id = request.conversation_id or str(uuid.uuid4())
        conversation = db.query(Conversation).filter(Conversation.id == conv_id).first()
        if not conversation:
            conversation = Conversation(
                id=conv_id,
                user_id=user_id,
                title=request.message[:40],
                language=language
            )
            db.add(conversation)
            db.commit()

        # 2. Retrieve Farmer Profile if linked
        profile_context = ""
        farm_profile = None
        if request.farm_profile_id:
            farm_profile = db.query(FarmerProfile).filter(FarmerProfile.id == request.farm_profile_id).first()
        elif user_id:
            farm_profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user_id).first()

        if farm_profile:
            profile_context = (
                f"\n[FARMER PROFILE CONTEXT]\n"
                f"- District/State: {farm_profile.district}, {farm_profile.state}\n"
                f"- Farm Size: {farm_profile.farm_size} {farm_profile.farm_size_unit}\n"
                f"- Soil Type: {farm_profile.soil_type} (pH: {farm_profile.soil_ph or 'Unknown'})\n"
                f"- Irrigation: {'Available - ' + farm_profile.irrigation_type if farm_profile.irrigation_available else 'Rainfed'}\n"
                f"- Water Source: {farm_profile.water_source}\n"
                f"- Season: {farm_profile.farming_season}\n"
                f"- Current Crops: {', '.join(farm_profile.current_crops or ['None'])}\n"
            )

        # 3. Retrieve Authoritative RAG Documents
        retrieved_items = rag_service.retrieve_relevant_passages(
            db=db,
            query=request.message,
            district_hint=farm_profile.district if farm_profile else None,
            crop_hint=farm_profile.current_crops[0] if (farm_profile and farm_profile.current_crops) else None,
            language=language,
            top_k=3
        )

        rag_passages = ""
        citations: List[CitationItem] = []
        if retrieved_items:
            rag_passages = "\n[AUTHORITATIVE AGRICULTURAL KNOWLEDGE CONTEXT]\n"
            for idx, item in enumerate(retrieved_items, 1):
                rag_passages += f"Source {idx}: {item['title']} ({item['source_org']}, Verified: {item['last_verified']})\n{item['passage']}\n\n"
                citations.append(item["citation"])

        # 4. Fetch recent conversation history
        recent_messages = (
            db.query(ConversationMessage)
            .filter(ConversationMessage.conversation_id == conv_id)
            .order_by(ConversationMessage.id.desc())
            .limit(6)
            .all()
        )
        recent_messages.reverse()

        messages_for_llm: List[Dict[str, str]] = []
        for msg in recent_messages:
            messages_for_llm.append({
                "role": "user" if msg.sender == "user" else "assistant",
                "content": msg.content
            })

        # Append current user prompt enriched with profile and RAG context
        user_content_with_context = f"{request.message}\n{profile_context}\n{rag_passages}"
        messages_for_llm.append({
            "role": "user",
            "content": user_content_with_context
        })

        system_instruction = SYSTEM_PROMPTS.get(language, SYSTEM_PROMPTS["kn"])
        warnings: List[str] = []

        # 5. Groq LLM Generation
        groq_result = groq_service.generate_chat_completion(
            messages=messages_for_llm,
            system_instruction=system_instruction,
            temperature=0.3,
            max_tokens=1200
        )

        follow_ups: List[str] = []

        if groq_result["success"]:
            answer = groq_result["content"]
            provider = "groq"
            # Extract follow-up questions if generated, or provide contextual defaults
            follow_ups = self._generate_contextual_followups(request.message, language)
        else:
            # Safe Fallback Handling
            warnings.append(groq_result["message"])
            provider = "groq_fallback"
            answer = self._generate_deterministic_fallback(
                query=request.message,
                retrieved_items=retrieved_items,
                farm_profile=farm_profile,
                language=language
            )
            follow_ups = self._generate_contextual_followups(request.message, language)

        # 6. Save messages to DB for history preservation
        try:
            user_msg = ConversationMessage(
                conversation_id=conv_id,
                sender="user",
                content=request.message,
                language=language,
                provider="user"
            )
            asst_msg = ConversationMessage(
                conversation_id=conv_id,
                sender="assistant",
                content=answer,
                language=language,
                citations=[c.dict() for c in citations],
                follow_up_questions=follow_ups,
                warnings=warnings,
                provider=provider
            )
            db.add(user_msg)
            db.add(asst_msg)
            db.commit()
        except Exception as e:
            logger.error("Failed to save conversation messages: %s", str(e))
            db.rollback()

        return ChatResponse(
            conversation_id=conv_id,
            answer=answer,
            language=language,
            citations=citations,
            follow_up_questions=follow_ups,
            warnings=warnings,
            provider=provider
        )

    def _generate_contextual_followups(self, query: str, language: str) -> List[str]:
        q_lower = query.lower()
        if language == "kn":
            if "ಬೆಳೆ" in q_lower or "ಸೂಕ್ತ" in q_lower or "crop" in q_lower:
                return [
                    "ನಿಮ್ಮ ಜಮೀನಿನ ಮಣ್ಣಿನ ಪ್ರಕಾರ (ಕೆಂಪು/ಕಪ್ಪು/ಮರಳು) ಯಾವುದು?",
                    "ನಿಮಗೆ ಕೊಳವೆಬಾವಿ ಅಥವಾ ಕಾಲುವೆ ನೀರಾವರಿ ಸೌಲಭ್ಯವಿದೆಯೇ?",
                    "ಈ ಋತುವಿನಲ್ಲಿ ನೀವು ಎಷ್ಟು ಬಜೆಟ್ ಹೂಡಿಕೆ ಮಾಡಲು ಬಯಸುತ್ತೀರಿ?"
                ]
            elif "ರೋಗ" in q_lower or "ಹಳದಿ" in q_lower or "disease" in q_lower or "pest" in q_lower:
                return [
                    "ಎಲೆಗಳ ಮೇಲೆ ಚುಕ್ಕೆಗಳು ಅಥವಾ ಹಳದಿ ಬಣ್ಣ ಯಾವಾಗ ಪ್ರಾರಂಭವಾಯಿತು?",
                    "ಹಾನಿಯು ಇಡೀ ಹೊಲಕ್ಕೆ ಹರಡಿದೆಯೇ ಅಥವಾ ಕೆಲವೇ ಗಿಡಗಳಲ್ಲಿದೆಯೇ?",
                    "ಇತ್ತೀಚೆಗೆ ನೀವು ಯಾವ ಗೊಬ್ಬರ ಅಥವಾ ಔಷಧ ಸಿಂಪಡಿಸಿದ್ದೀರಿ?"
                ]
            elif "ಯೋಜನೆ" in q_lower or "scheme" in q_lower:
                return [
                    "ನಿಮ್ಮ ಒಟ್ಟು ಜಮೀನಿನ ವಿಸ್ತೀರ್ಣ (ಎಕರೆಗಳಲ್ಲಿ) ಎಷ್ಟು?",
                    "ನಿಮ್ಮ ಬಳಿ ಆಧಾರ್ ಕಾರ್ಡ್ ಮತ್ತು ಪಹಣಿ (RTC) ಸಿದ್ಧವಿದೆಯೇ?"
                ]
            return [
                "ನಿಮ್ಮ ಜಮೀನು ಯಾವ ಜಿಲ್ಲೆಯಲ್ಲಿದೆ ಎಂದು ತಿಳಿಸಬಹುದೇ?",
                "ನಿಮ್ಮ ಮಣ್ಣಿನ ಫಲವತ್ತತೆ ಪರೀಕ್ಷೆ (Soil Test) ಮಾಡಿಸಿದ್ದೀರಾ?",
                "ಬೆಳೆ ವೆಚ್ಚ ಮತ್ತು ಆದಾಯದ ಲೆಕ್ಕಾಚಾರ ನೋಡಲು ಬಯಸುವಿರಾ?"
            ]
        elif language == "hi":
            if "फसल" in q_lower or "crop" in q_lower:
                return [
                    "आपकी जमीन किस जिले में स्थित है?",
                    "क्या आपके पास सिंचाई की पूरी सुविधा उपलब्ध है?",
                    "इस मौसम में आप कितना बजट लगाना चाहते हैं?"
                ]
            return [
                "क्या आपने अपने खेत की मिट्टी की जांच कराई है?",
                "क्या आप सरकारी कृषि योजनाओं की पात्रता जांचना चाहते हैं?"
            ]
        else:
            return [
                "Which district and taluk is your farm located in?",
                "Do you have assured irrigation (borewell/canal) or is it rainfed?",
                "Would you like to calculate expected crop profitability and cost breakdown?"
            ]

    def _generate_deterministic_fallback(
        self,
        query: str,
        retrieved_items: List[Dict[str, Any]],
        farm_profile: Optional[FarmerProfile],
        language: str
    ) -> str:
        """
        Provides high-quality, verified answers from knowledge base when Groq key is absent or pending.
        """
        if retrieved_items:
            best_match = retrieved_items[0]
            if language == "kn":
                return (
                    f"ಕೃಷಿ ಜ್ಞಾನ ಭಂಡಾರದಿಂದ ಅಧಿಕೃತ ಮಾಹಿತಿ ({best_match['source_org']}):\n\n"
                    f"{best_match['passage']}\n\n"
                    f"ಗಮನಿಸಿ: ಪೂರ್ಣ AI ಸಂಭಾಷಣಾ ಸಾಮರ್ಥ್ಯಕ್ಕಾಗಿ ಬ್ಯಾಕೆಂಡ್‌ನಲ್ಲಿ GROQ_API_KEY ಕಾನ್ಫಿಗರ್ ಮಾಡಿ. "
                    f"ಪ್ರಸ್ತುತ ಫಲಿತಾಂಶವು ಪರಿಶೀಲಿಸಲಾದ ಅಧಿಕೃತ ಕೃಷಿ ದಾಖಲೆಗಳಿಂದ ನೀಡಲಾಗಿದೆ."
                )
            elif language == "hi":
                return (
                    f"कृषि ज्ञान भंडार से आधिकारिक जानकारी ({best_match['source_org']}):\n\n"
                    f"{best_match['passage']}\n\n"
                    f"नोट: पूर्ण AI संवादात्मक सुविधाओं के लिए बैकएंड में GROQ_API_KEY सेट करें।"
                )
            else:
                return (
                    f"Authoritative Agricultural Information ({best_match['source_org']}):\n\n"
                    f"{best_match['passage']}\n\n"
                    f"Note: Configure GROQ_API_KEY in the backend to enable live Groq reasoning. "
                    f"This verified answer was retrieved directly from official agricultural records."
                )

        if language == "kn":
            district = farm_profile.district if farm_profile else "ಕರ್ನಾಟಕ"
            return (
                f"ನಮಸ್ಕಾರ! ನಿಮ್ಮ ಪ್ರಶ್ನೆಗೆ ಉತ್ತರಿಸಲು ಕೃಷಿ ಮಿತ್ರ ಸಿದ್ಧವಾಗಿದೆ. "
                f"ನಿಮ್ಮ ಜಮೀನು {district} ಭಾಗದಲ್ಲಿದ್ದು, ನಿಖರವಾದ ಬೆಳೆ ಸಲಹೆ ಅಥವಾ ರೋಗ ಪತ್ತೆಗಾಗಿ ದಯವಿಟ್ಟು "
                f"ಮಣ್ಣಿನ ಪ್ರಕಾರ, ನೀರಿನ ಲಭ್ಯತೆ ಮತ್ತು ಪ್ರಸ್ತುತ ಬೆಳೆಯ ವಿವರಗಳನ್ನು ತಿಳಿಸಿ."
            )
        else:
            district = farm_profile.district if farm_profile else "Karnataka"
            return (
                f"Welcome to Krishi Mitra! To provide accurate recommendations for your farm in {district}, "
                f"please share your soil type, water availability, and intended budget."
            )

ai_orchestrator = AIOrchestrator()
