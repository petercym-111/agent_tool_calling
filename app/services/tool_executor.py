import json


class ToolExecutor:

    @staticmethod
    def execute(tool_call):

        if tool_call.function.name == "get_horoscope":

            args = json.loads(tool_call.function.arguments)

            return {
                "tool_call_id": tool_call.id,
                "content": {
                    "horoscope": f"{args['sign']}: Next Tuesday you will befriend a baby otter."
                }
            }

        raise ValueError("Unknown Tool")