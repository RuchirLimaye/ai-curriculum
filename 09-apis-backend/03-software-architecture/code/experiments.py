from .implementation import InMemoryDocRepo, DocumentService
if __name__ == "__main__":
    svc = DocumentService(InMemoryDocRepo())
    print({"ingested": svc.ingest("d1", "  clean architecture  ")})
