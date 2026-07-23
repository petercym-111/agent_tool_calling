tools = [

    {
        "type": "function",

        "name": "get_weather",

        "description":
        "Retrieves current weather for a location.",

        "parameters": {

            "type": "object",

            "properties": {

                "location": {
                    "type": "string",
                    "description":
                    "City and country"
                },

                "units": {

                    "type": "string",

                    "enum": [
                        "celsius",
                        "fahrenheit"
                    ]

                }

            },

            "required": [
                "location",
                "units"
            ],

            "additionalProperties": False
        },

        "strict": True
    }
]