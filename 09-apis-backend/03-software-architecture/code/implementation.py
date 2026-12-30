from .fundamentals import DocumentRepo

class InMemoryDocRepo:
    def __init__(self) -> None:
        self._store: dict[str, str] = {}
    def save(self, doc_id: str, text: str) -> None:
        self._store[doc_id] = text
    def get(self, doc_id: str) -> str | None:
        return self._store.get(doc_id)

class DocumentService:
    def __init__(self, repo: DocumentRepo) -> None:
        self.repo = repo
    def ingest(self, doc_id: str, text: str) -> str:
        if not text.strip():
            raise ValueError("Empty document")
        clean = text.strip()
        self.repo.save(doc_id, clean)
        return clean
