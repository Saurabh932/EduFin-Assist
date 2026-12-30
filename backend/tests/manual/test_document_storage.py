
from pathlib import Path

from app.services.document_storage import (
    get_storage_directory,
    save_document,
    delete_document_file,
)


def main():
    print("Testing default storage...")
    default_dir = get_storage_directory()

    print("Default:", default_dir)

    print("\nTesting knowledge storage...")
    knowledge_dir = get_storage_directory("storage/knowledge")

    print("Knowledge:", knowledge_dir)

    assert default_dir != knowledge_dir

    test_content = b"EduFin Assist storage test"

    # Test default storage
    default_name, default_path = save_document(
        test_content,
        ".pdf",
    )

    assert Path(default_path).exists()

    # Test knowledge storage
    knowledge_name, knowledge_path = save_document(
        test_content,
        ".pdf",
        storage_dir="storage/knowledge",
    )

    assert Path(knowledge_path).exists()

    print("\nBoth files saved successfully.")

    # Delete files from their respective directories
    delete_document_file(default_path)
    delete_document_file(
        knowledge_path,
        storage_dir="storage/knowledge",
    )

    assert not Path(default_path).exists()
    assert not Path(knowledge_path).exists()

    print("Both files deleted successfully.")
    print("\nAll storage tests passed!")


if __name__ == "__main__":
    main()
