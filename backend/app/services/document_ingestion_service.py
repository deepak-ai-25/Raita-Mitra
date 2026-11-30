import os
import re
import csv
import json
import hashlib
import shutil
import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.models.models import KnowledgeDocumentSource, KnowledgeChunk
from backend.app.services.embedding_service import embedding_service

logger = logging.getLogger("krishi_mitra.ingestion")

def compute_sha256(filepath: str) -> str:
    hasher = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    return hasher.hexdigest()

def clean_text(raw: str) -> str:
    if not raw:
        return ""
    # Normalize excessive whitespace and special characters
    cleaned = re.sub(r"[ \t]+", " ", raw)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()

class DocumentIngestionService:
    """
    Agricultural Document Ingestion & Chunking Pipeline.
    Supports PDF, TXT, CSV, and JSON files with SHA-256 deduplication,
    semantic chunking, page number preservation, and multilingual vector embedding.
    """

    def __init__(self):
        self.storage_dir = os.path.abspath(settings.KNOWLEDGE_STORAGE_PATH)
        os.makedirs(self.storage_dir, exist_ok=True)

    def _extract_text_from_pdf(self, filepath: str) -> List[Dict[str, Any]]:
        """
        Extracts text from PDF page by page using pypdf.
        Returns a list of dicts: [{"page": 1, "text": "...", "heading": "..."}]
        """
        pages_content = []
        try:
            import pypdf
            reader = pypdf.PdfReader(filepath)
            for idx, page in enumerate(reader.pages, start=1):
                raw_text = page.extract_text() or ""
                cleaned = clean_text(raw_text)
                if cleaned:
                    # Detect potential heading from first line
                    lines = [ln.strip() for ln in cleaned.split("\n") if ln.strip()]
                    first_line = lines[0] if lines else f"Page {idx}"
                    heading = first_line[:120] if len(first_line) < 120 else f"Section (Page {idx})"
                    pages_content.append({
                        "page": idx,
                        "heading": heading,
                        "text": cleaned
                    })
        except Exception as e:
            logger.error("Error extracting text from PDF %s: %s", filepath, str(e))
            raise ValueError(f"Failed to extract text from PDF: {str(e)}")

        if not pages_content:
            raise ValueError("PDF contained no extractable text. Please ensure it is not an empty or DRM-locked file.")

        return pages_content

    def _extract_text_from_txt(self, filepath: str) -> List[Dict[str, Any]]:
        """
        Extracts sections from a TXT file.
        """
        encodings = ["utf-8", "utf-8-sig", "latin-1"]
        content = ""
        for enc in encodings:
            try:
                with open(filepath, "r", encoding=enc) as f:
                    content = f.read()
                break
            except UnicodeDecodeError:
                continue

        cleaned = clean_text(content)
        if not cleaned:
            raise ValueError("TXT file is empty.")

        # Split into sections based on markdown headers or double newlines
        sections = []
        raw_sections = re.split(r"\n(?=#{1,3}\s|[A-Z0-9\.\-]{3,}\n)", cleaned)
        for idx, sec in enumerate(raw_sections, start=1):
            sec_clean = sec.strip()
            if not sec_clean:
                continue
            first_line = sec_clean.split("\n")[0].replace("#", "").strip()
            heading = first_line[:120] if first_line else f"Section {idx}"
            sections.append({
                "page": 1,
                "heading": heading,
                "text": sec_clean
            })

        return sections or [{"page": 1, "heading": "Document Content", "text": cleaned}]

    def _extract_text_from_csv(self, filepath: str) -> List[Dict[str, Any]]:
        """
        Converts CSV tabular agricultural data into semantic textual descriptions.
        """
        rows_text = []
        try:
            with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                reader = csv.DictReader(f)
                headers = reader.fieldnames or []
                for idx, row in enumerate(reader, start=1):
                    # Format each row into a descriptive semantic sentence
                    items = [f"{k}: {v}" for k, v in row.items() if v and str(v).strip()]
                    if items:
                        sentence = f"Record {idx}: " + "; ".join(items)
                        rows_text.append({
                            "page": 1,
                            "heading": f"Data Record {idx}",
                            "text": sentence
                        })
        except Exception as e:
            logger.error("Failed to parse CSV %s: %s", filepath, str(e))
            raise ValueError(f"Invalid CSV structure: {str(e)}")

        if not rows_text:
            raise ValueError("CSV contains no valid data rows.")
        return rows_text

    def _extract_text_from_json(self, filepath: str) -> List[Dict[str, Any]]:
        """
        Converts JSON documents/records into semantic text chunks.
        """
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            raise ValueError(f"Invalid JSON file: {str(e)}")

        chunks = []
        if isinstance(data, list):
            for idx, item in enumerate(data, start=1):
                if isinstance(item, dict):
                    desc = "; ".join(f"{k}: {v}" for k, v in item.items() if v)
                else:
                    desc = str(item)
                chunks.append({
                    "page": 1,
                    "heading": f"Item {idx}",
                    "text": desc
                })
        elif isinstance(data, dict):
            for key, val in data.items():
                chunks.append({
                    "page": 1,
                    "heading": str(key),
                    "text": f"{key}: {val}" if not isinstance(val, (dict, list)) else f"{key}: {json.dumps(val, ensure_ascii=False)}"
                })
        else:
            chunks.append({"page": 1, "heading": "JSON Data", "text": str(data)})

        return chunks

    def chunk_extracted_sections(
        self,
        sections: List[Dict[str, Any]],
        chunk_size: int = 600,
        chunk_overlap: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Splits sections into semantic chunks with overlap while preserving page numbers and headings.
        """
        chunks = []
        chunk_index = 0

        for sec in sections:
            text = sec["text"]
            page = sec.get("page", 1)
            heading = sec.get("heading", "")

            # If section fits within chunk_size, keep it as single chunk
            if len(text) <= chunk_size:
                chunks.append({
                    "chunk_index": chunk_index,
                    "page_number": page,
                    "heading": heading,
                    "content": text
                })
                chunk_index += 1
                continue

            # Split by sentences or natural breaks
            sentences = re.split(r"(?<=[.!?\n])\s+", text)
            current_chunk = ""

            for sentence in sentences:
                if len(current_chunk) + len(sentence) <= chunk_size:
                    current_chunk += (" " if current_chunk else "") + sentence
                else:
                    if current_chunk.strip():
                        chunks.append({
                            "chunk_index": chunk_index,
                            "page_number": page,
                            "heading": heading,
                            "content": current_chunk.strip()
                        })
                        chunk_index += 1
                        # Overlap: keep tail of current_chunk
                        overlap_tail = current_chunk[-chunk_overlap:] if len(current_chunk) > chunk_overlap else ""
                        current_chunk = overlap_tail + (" " if overlap_tail else "") + sentence
                    else:
                        # Single very long sentence
                        chunks.append({
                            "chunk_index": chunk_index,
                            "page_number": page,
                            "heading": heading,
                            "content": sentence[:chunk_size].strip()
                        })
                        chunk_index += 1
                        current_chunk = sentence[chunk_size - chunk_overlap:]

            if current_chunk.strip():
                chunks.append({
                    "chunk_index": chunk_index,
                    "page_number": page,
                    "heading": heading,
                    "content": current_chunk.strip()
                })
                chunk_index += 1

        return chunks

    def ingest_file(
        self,
        db: Session,
        source_path: str,
        title: Optional[str] = None,
        publishing_org: str = "ICAR / State Agricultural Universities",
        source_url: Optional[str] = None,
        publication_date: Optional[str] = None,
        last_verified_date: Optional[str] = None,
        region: str = "Karnataka",
        crop: Optional[str] = None,
        topic: str = "Package of Practices",
        language: str = "kn",
        license_info: str = "Government Public Domain / CC-BY",
        force_reindex: bool = False
    ) -> Dict[str, Any]:
        """
        Full ingestion pipeline:
        1. Validates file and checks SHA-256 for duplicate detection.
        2. Safely copies file to managed knowledge storage.
        3. Extracts text based on file extension.
        4. Chunks text with page and heading tracking.
        5. Generates multilingual embeddings.
        6. Persists KnowledgeDocumentSource and KnowledgeChunks.
        """
        if not os.path.exists(source_path):
            raise FileNotFoundError(f"Source file not found: {source_path}")

        filename = os.path.basename(source_path)
        # Safe filename sanitization
        safe_filename = re.sub(r"[^a-zA-Z0-9_\-\.]", "_", filename)
        ext = safe_filename.split(".")[-1].lower() if "." in safe_filename else ""

        if ext not in ["pdf", "txt", "csv", "json"]:
            raise ValueError(f"Unsupported file format '{ext}'. Supported formats: PDF, TXT, CSV, JSON.")

        # Compute SHA-256 fingerprint for deduplication
        file_hash = compute_sha256(source_path)

        # Check existing duplicate
        existing_doc = db.query(KnowledgeDocumentSource).filter(KnowledgeDocumentSource.file_hash == file_hash).first()
        if existing_doc and not force_reindex:
            logger.info("Document '%s' already indexed with hash %s", filename, file_hash)
            return {
                "success": True,
                "document_id": existing_doc.id,
                "title": existing_doc.title,
                "total_chunks": existing_doc.total_chunks,
                "file_hash": file_hash,
                "message": f"Document '{existing_doc.title}' is already indexed in the knowledge base.",
                "duplicate": True
            }

        # Safe storage path
        destination_path = os.path.join(self.storage_dir, f"{file_hash[:12]}_{safe_filename}")
        if os.path.abspath(source_path) != os.path.abspath(destination_path):
            shutil.copy2(source_path, destination_path)

        doc_title = title or safe_filename.replace(f".{ext}", "").replace("_", " ").title()
        verified_date = last_verified_date or datetime.now(timezone.utc).strftime("%Y-%m-%d")

        # Create or update document record
        if existing_doc and force_reindex:
            doc_record = existing_doc
            # Remove old chunks
            db.query(KnowledgeChunk).filter(KnowledgeChunk.source_id == doc_record.id).delete()
            db.commit()
        else:
            doc_record = KnowledgeDocumentSource(
                file_hash=file_hash,
                original_filename=filename,
                stored_filepath=destination_path,
                file_type=ext,
                title=doc_title,
                publishing_org=publishing_org,
                source_url=source_url,
                publication_date=publication_date,
                last_verified_date=verified_date,
                region=region,
                crop=crop,
                topic=topic,
                language=language,
                license_info=license_info,
                status="PROCESSING",
                total_chunks=0
            )
            db.add(doc_record)
            db.commit()
            db.refresh(doc_record)

        try:
            # 1. Extract text
            if ext == "pdf":
                raw_sections = self._extract_text_from_pdf(destination_path)
            elif ext == "txt":
                raw_sections = self._extract_text_from_txt(destination_path)
            elif ext == "csv":
                raw_sections = self._extract_text_from_csv(destination_path)
            elif ext == "json":
                raw_sections = self._extract_text_from_json(destination_path)
            else:
                raise ValueError(f"Unknown extension {ext}")

            # 2. Chunk text
            chunks = self.chunk_extracted_sections(raw_sections, chunk_size=600, chunk_overlap=100)
            if not chunks:
                raise ValueError("No valid text chunks could be produced from document.")

            # 3. Generate Multilingual Embeddings in batch
            chunk_texts = [c["content"] for c in chunks]
            logger.info("Generating embeddings for %d chunks of '%s'...", len(chunks), doc_title)
            embeddings = embedding_service.embed_batch(chunk_texts)

            # 4. Save KnowledgeChunks
            chunk_records = []
            for item, emb in zip(chunks, embeddings):
                meta = {
                    "document_title": doc_title,
                    "publishing_org": publishing_org,
                    "source_url": source_url,
                    "last_verified_date": verified_date,
                    "page_number": item.get("page_number", 1),
                    "crop": crop,
                    "topic": topic,
                    "region": region,
                    "language": language
                }
                chunk_rec = KnowledgeChunk(
                    source_id=doc_record.id,
                    chunk_index=item["chunk_index"],
                    page_number=item.get("page_number", 1),
                    heading=item.get("heading"),
                    content=item["content"],
                    language=language,
                    embedding=emb,
                    metadata_json=meta
                )
                chunk_records.append(chunk_rec)

            db.bulk_save_objects(chunk_records)
            doc_record.total_chunks = len(chunk_records)
            doc_record.status = "INDEXED"
            doc_record.error_message = None
            db.commit()
            logger.info("Successfully ingested '%s' (%d chunks).", doc_title, len(chunk_records))

            return {
                "success": True,
                "document_id": doc_record.id,
                "title": doc_title,
                "total_chunks": len(chunk_records),
                "file_hash": file_hash,
                "message": f"Successfully ingested and indexed {len(chunk_records)} chunks.",
                "duplicate": False
            }

        except Exception as err:
            logger.exception("Ingestion failed for %s: %s", filename, str(err))
            doc_record.status = "FAILED"
            doc_record.error_message = str(err)
            db.commit()
            return {
                "success": False,
                "document_id": doc_record.id,
                "title": doc_title,
                "total_chunks": 0,
                "file_hash": file_hash,
                "message": f"Ingestion failed: {str(err)}",
                "duplicate": False
            }

document_ingestion_service = DocumentIngestionService()
