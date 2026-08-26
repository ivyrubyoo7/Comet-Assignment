import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.rag.chunker import chunk_documents
from app.rag.document_loader import load_knowledge_base


PROJECT_ROOT = Path(__file__).resolve().parents[1]
KNOWLEDGE_BASE = PROJECT_ROOT / "knowledge-base"

documents = load_knowledge_base(KNOWLEDGE_BASE)
chunks = chunk_documents(documents)

print(f"Documents: {len(documents)}")
print(f"Chunks: {len(chunks)}")
print()

for chunk in chunks:
    print("=" * 60)
    print(f"File: {chunk.filename}")
    print(f"Heading: {chunk.heading}")
    print(f"Characters: {len(chunk.content)}")
    print(chunk.content[:500])
    print()