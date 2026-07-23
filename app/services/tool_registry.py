from app.clients.weather_client import WeatherClient

weather_client = WeatherClient()

async def get_weather(
    location: str,
    units: str
):

    return await weather_client.get_weather(
        location=location,
        units=units
    )

TOOL_REGISTRY = {

    "get_weather": get_weather

}