import json

from pydantic import ValidationError

from app.schemas.extraction import ExtractionPayload
from app.services.llm_provider import (
    OllamaProvider,
    LLMProviderError,
)


SYSTEM_PROMPT = """
You are a document information extraction engine.

Your task is to extract information from the supplied student document.

Rules:

1. Extract only information explicitly present in the document.
2. Never invent or assume missing information.
3. Use null for fields that are not available.
4. Identify the document type.
5. Return missing fields relevant to the identified document type.
6. Identify conflicting values or suspicious inconsistencies.
7. Confidence scores must be between 0 and 1.
8. Confidence scores are estimates, not verified probabilities.
9. Do not make admission, scholarship, or loan eligibility decisions.
10. Return only structured JSON matching the provided schema.
"""


class AIExtractionError(Exception):
    pass


class AIExtractionService:

    def __init__(self) -> None:
        self.provider = OllamaProvider()

    async def extract(self, document_text: str) -> ExtractionPayload:

        if not document_text.strip():
            raise AIExtractionError("Document text is empty.")

        user_prompt = f"""
Extract structured information from this document.

DOCUMENT TEXT:
--------------------
{document_text}
--------------------

Return the extracted information using the required JSON schema.
"""

        try:
            response = await self.provider.generate_json(
                system_prompt=SYSTEM_PROMPT,
                user_prompt=user_prompt,
                json_schema=ExtractionPayload.model_json_schema(),
            )

            parsed_json = json.loads(response)

            return ExtractionPayload.model_validate(parsed_json)

        except LLMProviderError as exc:
            raise AIExtractionError(str(exc)) from exc

        except (json.JSONDecodeError, ValidationError) as exc:
            raise AIExtractionError(
                "The AI response did not satisfy the extraction schema."
            ) from exc