tools = [
    {
        "type": "function",
        "function": {
            "name": "get_horoscope",
            "description": "Get today's horoscope.",
            "parameters": {
                "type": "object",
                "properties": {
                    "sign": {
                        "type": "string",
                        "description": "Astrological sign"
                    }
                },
                "required": ["sign"],
                "additionalProperties": False,
            },
            "strict": True,
        },
    }
]