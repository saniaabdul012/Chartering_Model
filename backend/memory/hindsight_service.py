
import os
import json
import asyncio
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

from dotenv import load_dotenv
from hindsight_client import Hindsight


BACKEND_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BACKEND_DIR / ".env")

BANK_ID = "freightcast-demo"


class HindsightMemory:

    def __init__(self):
        self.api_key = os.getenv("HINDSIGHT_API_KEY")
        self.base_url = os.getenv("HINDSIGHT_BASE_URL")
        self.executor = ThreadPoolExecutor(max_workers=2)

    def _check_credentials(self):
        if not self.api_key or not self.base_url:
            raise ValueError("Hindsight credentials missing from backend/.env")

    def _run_async(self, operation):
        # Run Hindsight async SDK methods in a separate event loop.
        future = self.executor.submit(
            lambda: asyncio.run(operation())
        )
        return future.result()

    async def _retain_async(self, content):
        client = Hindsight(
            base_url=self.base_url,
            api_key=self.api_key
        )

        try:
            await client.aretain(
                bank_id=BANK_ID,
                content=json.dumps(content, default=str)
            )
        finally:
            await client.aclose()

    async def _recall_async(self, query):
        client = Hindsight(
            base_url=self.base_url,
            api_key=self.api_key
        )

        try:
            result = await client.arecall(
                bank_id=BANK_ID,
                query=query
            )

            return [memory.text for memory in result.results]
        finally:
            await client.aclose()

    def retain(self, content: dict):
        try:
            self._check_credentials()
            self._run_async(
                lambda: self._retain_async(content)
            )

            return {
                "success": True,
                "message": "Memory stored successfully"
            }

        except Exception as error:
            print(f"[Hindsight] Retain failed: {error}")
            return {
                "success": False,
                "message": "Memory storage failed"
            }

    def recall(self, query: str):
        try:
            self._check_credentials()
            memories = self._run_async(
                lambda: self._recall_async(query)
            )

            return {
                "success": True,
                "memories": memories
            }

        except Exception as error:
            print(f"[Hindsight] Recall failed: {error}")
            return {
                "success": False,
                "memories": []
            }


hindsight_memory = HindsightMemory()
