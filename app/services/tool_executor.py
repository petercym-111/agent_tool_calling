import json

from app.services.tool_registry import TOOL_REGISTRY



class ToolExecutor:


    async def execute(
        self,
        tool_call
    ):


        tool_name = tool_call.name


        tool_function = TOOL_REGISTRY.get(
            tool_name
        )


        if tool_function is None:

            raise Exception(
                f"Unknown tool: {tool_name}"
            )


        arguments = json.loads(
            tool_call.arguments
        )


        result = await tool_function(
            **arguments
        )


        return {

            "type": "function_call_output",

            "call_id": tool_call.call_id,

            "output": json.dumps(result)

        }