
from app.services.document_extractor import extract_document_sections
from app.services.chunking import chunk_document


file_path = "../docs/Test/EduFinAssist_Sample_Student_Profile.pdf"

sections = extract_document_sections(file_path)

chunks = chunk_document(
    sections=sections,
    source_filename="EduFinAssist_Sample_Student_Profile.pdf",
)

print(f"\nExtracted sections: {len(sections)}")
print(f"Generated chunks: {len(chunks)}")

for chunk in chunks:
    print("\n------------------------------")
    print(f"Chunk index: {chunk.chunk_index}")
    print(f"Page number: {chunk.page_number}")
    print(f"Token count: {chunk.token_count}")
    print(f"Content hash: {chunk.content_hash[:16]}...")
    print(f"Metadata: {chunk.source_metadata}")
    print(f"Content preview: {chunk.content[:150]}")
