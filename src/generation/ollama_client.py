
import instructor
from openai import OpenAI
import os

from src.models.sql_response import SQLResponse


class OllamaClient:
    """Client for SQL generation and plain-text LLM responses."""

    def __init__(
        self,
        model: str = "llama3.2:3b",
        temperature: float = 0.1,
    ):
        self.model = model
        self.temperature = temperature

        # Standard OpenAI-compatible Ollama client.
        self.raw_client = OpenAI(
            base_url=os.getenv(
                "OLLAMA_BASE_URL",
                "http://localhost:11434/v1",
            ),
            api_key="ollama",
        )

        # Instructor client for structured SQL generation.
        self.client = instructor.from_openai(
            self.raw_client,
            mode=instructor.Mode.JSON,
        )

    def generate(self, prompt: str) -> str:
        """Generate structured SQL using Instructor."""

        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                response_model=SQLResponse,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
            )

            return response.sql.strip()

        except Exception as exc:
            raise RuntimeError(
                f"Ollama structured generation failed: {exc}"
            ) from exc

    def generate_text(self, prompt: str) -> str:
        """Generate an ordinary text response without SQLResponse validation."""

        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        try:
            response = self.raw_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
            )

            content = response.choices[0].message.content

            if not content or not content.strip():
                raise ValueError("Ollama returned an empty response.")

            return content.strip()

        except Exception as exc:
            raise RuntimeError(
                f"Ollama text generation failed: {exc}"
            ) from exc


if __name__ == "__main__":
    client = OllamaClient()

    prompt = (
        "Convert this question into SQL: "
        "Show all customers from New York."
    )

    print(client.generate(prompt))
