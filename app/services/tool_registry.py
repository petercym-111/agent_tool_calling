from app.clients.weather_client import WeatherClient
from app.clients.word_doc_client import WordClient

# For my backend to find the function name that return by LLM, searching the correct function name accordingly

# This shared gateway owns the external weather integration.
# 它负责: HTTP, URL, Query Parameters, JSON Parsing ; 它不负责：Tool Calling, LLM, Workflow
weather_client = WeatherClient()
word_client = WordClient()

# The tool function below stays thin. This is just a Tool Handler
async def get_weather(
    location: str,
    units: str
):

    # Keep these parameter names synchronized with `weather_tool.py`.  The executor
    # expands the model's JSON with `**arguments`, so a mismatch fails at
    # runtime with `TypeError`.
    # HTTP concerns remain isolated: means all HTTP put in client
    return await weather_client.get_weather(
        location=location,
        units=units
    )

async def get_word_doc(
    content: str,
    filename: str,
):
    return await word_client.create_document(
        content=content,
        filename=filename,
    )


TOOL_REGISTRY = {

    # This is an explicit allowlist, not dynamic dispatch.
    # Every key must exactly match a tool definition's `name` in `weather_tool.py`;
    # unknown names cannot cause arbitrary functions to be executed.
    # if LLM response with shutdown_server ; but the tool_registry here don't have name like that. It will not execute
    "get_weather": get_weather,
    "get_word_doc": get_word_doc,
}
