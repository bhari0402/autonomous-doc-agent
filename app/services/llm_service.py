import asyncio
import os
import logging

import httpx
from google import genai
from google.genai.errors import ClientError


logger = logging.getLogger(__name__)

GEMINI_MODEL = "gemini-3-flash-preview"
OLLAMA_MODEL = "qwen3:4b"
OLLAMA_URL = "http://localhost:11434/api/chat"


class LLMService:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY environment variable is not set."
            )

        self.client = genai.Client(api_key=api_key)
        self.model = GEMINI_MODEL

    async def generate(self, prompt: str) -> str:
        try:
            return await self._generate_with_gemini(prompt)

        except ClientError as error:
            if error.code == 429:
                logger.warning(
                    "Gemini quota exceeded. Falling back to Ollama."
                )

                return await self._generate_with_ollama(prompt)

            raise

        except Exception:
            logger.exception(
                "Gemini failed. Falling back to Ollama."
            )

            return await self._generate_with_ollama(prompt)

    async def _generate_with_gemini(
        self,
        prompt: str,
    ) -> str:

        response = await asyncio.to_thread(
            self.client.models.generate_content,
            model=GEMINI_MODEL,
            contents=prompt,
        )

        if not response.text:
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        return response.text

    async def _generate_with_ollama(
        self,
        prompt: str,
    ) -> str:

        payload = {
            "model": OLLAMA_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            "stream": False,
        }

        timeout = httpx.Timeout(
            connect=10.0,
            read=300.0,
            write=30.0,
            pool=10.0,
        )

        async with httpx.AsyncClient(
            timeout=timeout
        ) as client:

            response = await client.post(
                OLLAMA_URL,
                json=payload,
            )

            response.raise_for_status()

            data = response.json()

            return data["message"]["content"]