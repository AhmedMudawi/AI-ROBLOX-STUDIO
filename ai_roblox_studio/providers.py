"""Optional generation providers; local deterministic provider is the default."""
from __future__ import annotations
import os


class StoryProvider:
    name = "local-template"
    def generate(self, title: str, minutes: float, scenes: int) -> dict:
        return {"title": title, "logline": f"A small Roblox crew follows a mysterious signal and discovers {title.lower()}.", "provider": self.name}


class OpenAIStoryProvider(StoryProvider):
    name = "openai"
    def __init__(self):
        from openai import OpenAI
        self.client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    def generate(self, title: str, minutes: float, scenes: int) -> dict:
        prompt = (f"Create a family-friendly Roblox-style cinematic premise for {title!r}, {minutes} minutes, "
                  f"with {scenes} scenes. Return a logline only. Avoid real brands and copyrighted characters.")
        response = self.client.responses.create(model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"), input=prompt)
        return {"title": title, "logline": response.output_text.strip(), "provider": self.name}


def story_provider(name: str = "local") -> StoryProvider:
    if name == "openai":
        if not os.getenv("OPENAI_API_KEY"):
            raise RuntimeError("OPENAI_API_KEY is missing; configure it as a Kaggle Secret or environment variable.")
        return OpenAIStoryProvider()
    return StoryProvider()

