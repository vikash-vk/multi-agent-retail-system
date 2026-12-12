from pathlib import Path
from config import pc, INDEX_NAME, NAMESPACE

documents_path = Path(__file__).resolve().parent.parent / "documents"

records = []

for file in documents_path.glob("*.txt"):
    content = file.read_text(encoding="utf-8")       # read_text -> reads the extire content into a single string

    sections = content.strip().split("\n\n")

    title = sections[0]
    chunks = sections[1:]

    for i, chunk in enumerate(chunks, start=1):

        record = {
            "_id": f"{file.stem}_{i}",                # file.stem -> returns the filename without extension (like .txt) 
            "chunk-text": f"{title}\n{chunk}",
            "source": file.name,                      # file.name -> returns the filename with the extension
            "policy_type": file.stem
        }

        records.append(record)

index = pc.index(name=INDEX_NAME)  # taget index

response = index.documents.upsert(
    namespace=NAMESPACE,
    documents=records
)