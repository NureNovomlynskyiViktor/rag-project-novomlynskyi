"""Single Ollama request. Citation validation belongs to the next stage."""
from src.generation.prompt import build_messages


class LocalGenerator:
    def __init__(self, settings, *, client=None):
        self.params = settings["generation"]
        if client is None:
            from ollama import Client
            client = Client(host=self.params["base_url"], timeout=180.0)
        self.client = client

    def generate(self, query, hits):
        response = self.client.chat(
            model=self.params["model"],
            messages=build_messages(query, hits),
            options={"temperature": self.params["temperature"],
                     "num_ctx": self.params["context_window"], "num_predict": 160},
            stream=False, keep_alive="10m",
        )
        return (response.message.content or "").strip()
