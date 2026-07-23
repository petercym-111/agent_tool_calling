import httpx


class WeatherClient:


    async def get_coordinates(
        self,
        location: str
    ):

        async with httpx.AsyncClient() as client:

            response = await client.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={
                    "name": location,
                    "count": 1
                }
            )

            data = response.json()


            result = data["results"][0]

            return {
                "latitude": result["latitude"],
                "longitude": result["longitude"]
            }


    async def get_weather(
        self,
        location: str,
        units: str
    ):

        coordinates = await self.get_coordinates(
            location
        )


        temperature_unit = (
            "fahrenheit"
            if units == "fahrenheit"
            else "celsius"
        )


        async with httpx.AsyncClient() as client:

            response = await client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": coordinates["latitude"],
                    "longitude": coordinates["longitude"],
                    "current_weather": True,
                    "temperature_unit": temperature_unit
                }
            )

            data = response.json()


            return {
                "location": location,
                "temperature": data["current_weather"]["temperature"],
                "unit": units
            }