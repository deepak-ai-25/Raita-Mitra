import logging
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from backend.app.models.models import AgriculturalSource, KnowledgeDocument
from backend.app.schemas.schemas import CitationItem

logger = logging.getLogger("krishi_mitra.rag")

class KnowledgeRAGService:
    """
    Authoritative Agricultural Knowledge Retrieval Service (RAG).
    Grounds LLM responses with ICAR, UAS Bangalore, UAS Dharwad, and KVK publications.
    """

    def retrieve_relevant_passages(
        self,
        db: Session,
        query: str,
        crop_hint: Optional[str] = None,
        district_hint: Optional[str] = None,
        topic_hint: Optional[str] = None,
        language: str = "kn",
        top_k: int = 3,
    ) -> List[Dict[str, Any]]:
        """
        Retrieves authentic agricultural passages matching the user's query and farm context.
        """
        query_lower = query.lower()
        terms = [t.strip() for t in query_lower.split() if len(t.strip()) > 2]

        docs = db.query(KnowledgeDocument).join(AgriculturalSource).all()
        scored_results = []

        for doc in docs:
            score = 0
            title_text = doc.title.lower()
            content_text = (doc.content_kn if language == "kn" else doc.content_en).lower()
            keywords = [k.lower() for k in (doc.keywords or [])]

            # Matching query keywords
            for term in terms:
                if term in title_text:
                    score += 5
                if term in keywords:
                    score += 4
                if term in content_text:
                    score += 2

            # Context bonus
            if crop_hint and doc.source.crop:
                if crop_hint.lower() in doc.source.crop.lower():
                    score += 6

            if topic_hint and topic_hint.lower() in doc.topic.lower():
                score += 4

            if score > 0:
                passage_text = doc.content_kn if language == "kn" else doc.content_en
                scored_results.append({
                    "score": score,
                    "doc_id": doc.id,
                    "title": doc.title,
                    "topic": doc.topic,
                    "source_org": doc.source.publishing_org,
                    "url": doc.source.url,
                    "last_verified": doc.source.last_verified_date,
                    "passage": passage_text[:800],
                    "citation": CitationItem(
                        title=doc.title,
                        publishing_org=doc.source.publishing_org,
                        url=doc.source.url,
                        passage=passage_text[:250] + "...",
                        last_verified=doc.source.last_verified_date,
                    )
                })

        # Sort descending by score
        scored_results.sort(key=lambda x: x["score"], reverse=True)
        return scored_results[:top_k]

rag_service = KnowledgeRAGService()
