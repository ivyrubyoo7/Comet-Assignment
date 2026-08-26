import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.rag.document_loader import load_knowledge_base


PROJECT_ROOT = Path(__file__).resolve().parents[1]
KNOWLEDGE_BASE = PROJECT_ROOT / "knowledge-base"

documents = load_knowledge_base(KNOWLEDGE_BASE)

for document in documents:
    print("=" * 60)
    print(document.filename)
    print("METADATA:")
    print(document.metadata)
    print("CONTENT PREVIEW:")
    print(document.content[:300])
    print()