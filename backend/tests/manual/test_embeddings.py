
import numpy as np

from app.services.embedding_service import (
    generate_embedding,
    generate_embeddings,
    get_embedding_model,
)


def main():
    texts = [
        "The student completed a bachelor's degree in computer science.",
        "The applicant has an IELTS score of 7.5.",
        "The student wants to pursue a master's degree in Germany.",
    ]

    print("Generating batch embeddings...")

    embeddings = generate_embeddings(texts)

    print("\nBatch results:")
    print("Number of embeddings:", len(embeddings))
    print("Dimensions:", len(embeddings[0]))

    for index, embedding in enumerate(embeddings):
        print(
            f"Text {index + 1}: "
            f"Dimensions={len(embedding)}, "
            f"Norm={np.linalg.norm(embedding):.4f}"
        )

    print("\nTesting single embedding...")

    single_embedding = generate_embedding(
        "What are the student's academic qualifications?"
    )

    print("Single embedding dimensions:", len(single_embedding))

    print("\nTesting model caching...")

    model_one = get_embedding_model()
    model_two = get_embedding_model()

    print("Same model instance:", model_one is model_two)

    print("\nAll embedding tests completed.")


if __name__ == "__main__":
    main()
