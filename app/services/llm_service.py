from openai import OpenAI

from app.services.tool import tools
from app.configuration import settings

client = OpenAI(api_key=settings.GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1")


class LLMService:

    @staticmethod
    def first_call(messages):

        return client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            tools=tools,
        )

    @staticmethod
    def second_call(messages):

        return client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            tools=tools,
        )