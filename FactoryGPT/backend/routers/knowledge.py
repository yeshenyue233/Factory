from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.models import KnowledgeDocument
from backend.schemas import KnowledgeIngestRequest, KnowledgeSearchResponse
from backend.services.knowledge_service import ingest_document, search_knowledge

router = APIRouter(prefix="/api/v1/knowledge", tags=["knowledge"])


@router.post("/ingest")
def ingest(req: KnowledgeIngestRequest, db: Session = Depends(get_db)):
    doc = ingest_document(db, req.title, req.content, req.source, req.tags)
    return {"id": doc.id, "title": doc.title}


@router.get("/search", response_model=list[KnowledgeSearchResponse])
def search(q: str = Query(...), top_k: int = 5, db: Session = Depends(get_db)):
    hits = search_knowledge(db, q, top_k=top_k)
    return [
        {
            "title": h["title"],
            "content": h["content"],
            "score": h["score"],
            "source": h["source"],
            "tags": h["tags"],
        }
        for h in hits
    ]


@router.get("")
def list_docs(db: Session = Depends(get_db)):
    rows = db.query(KnowledgeDocument).order_by(KnowledgeDocument.created_at.desc()).all()
    return [{"id": r.id, "title": r.title, "source": r.source, "tags": r.tags} for r in rows]
