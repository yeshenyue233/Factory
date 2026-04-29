from sqlalchemy.orm import Session
from backend.models import KnowledgeDocument
from backend.tools.search import tfidf_search


def ingest_document(db: Session, title: str, content: str, source: str = "manual", tags=None) -> KnowledgeDocument:
    tags = tags or []
    doc = KnowledgeDocument(title=title, content=content, source=source, tags=tags)
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


def search_knowledge(db: Session, query: str, top_k: int = 5):
    rows = db.query(KnowledgeDocument).all()
    docs = [
        {"id": r.id, "title": r.title, "content": r.content, "source": r.source, "tags": r.tags or []}
        for r in rows
    ]
    return tfidf_search(query, docs, top_k=top_k)
