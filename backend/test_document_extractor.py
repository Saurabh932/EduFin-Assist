
from app.services.document_extractor import extract_document_sections

sections = extract_document_sections(
    "../docs/Test/EduFinAssist_Sample_Student_Profile.pdf"
)

print(f"\nTotal sections: {len(sections)}\n")

for section in sections:
    print(
        f"Page: {section.page_number}, "
        f"Characters: {len(section.text)}, "
        f"Metadata: {section.metadata}"
    )
