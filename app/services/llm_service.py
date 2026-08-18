# app/services/llm_service.py
import json

from app.clients.groq_client import groq_client

from app.services.tool_executor import ToolExecutor
from app.services.tools.tool_schemas import TOOLS


class AgentLoopLimitError(Exception):
    """Raised when the agent exceeds the maximum iterations."""

    pass


class LLMService:

    MAX_ITERATIONS = 5

    def __init__(self):

        self.client = groq_client

        self.tool_executor = ToolExecutor()

    async def chat(self, user_message: str):

        # -----------------------------------------
        # Agent state
        # -----------------------------------------

        input_items = [
            {
                "role": "user",
                "content": user_message,
            }
        ]

        # -----------------------------------------
        # Bounded Agent Loop
        # -----------------------------------------

        for iteration in range(self.MAX_ITERATIONS):

            print(
                f"\n========== ITERATION {iteration + 1} =========="
            )

            print("INPUT:")
            print(
                json.dumps(
                    input_items,
                    indent=2,
                    ensure_ascii=False,
                )
            )

            print("CALLING GROQ...")
            print("TOOLS:")
            print(TOOLS)

            print("TYPE:")
            print(type(TOOLS))

            print("TOOL TYPE:")
            print(type(TOOLS[0]))

            print("TOOL:")
            print(TOOLS[0])

            response =  await self.client.responses.create(
                model="openai/gpt-oss-120b",
                input=input_items,
                tools=TOOLS,
            )

            print("GROQ RESPONSE RECEIVED")

            print("OUTPUT:")
            print(response.output)

            ...

            # -----------------------------------------
            # Convert SDK objects into JSON-compatible
            # dictionaries before storing them.
            # -----------------------------------------

            response_output = [ # 把 OpenAI Python SDK 返回的 Pydantic object 转换成普通 Python dict，方便后续作为 JSON request body 再发送给 Responses API。
                item.model_dump(
                    exclude_none=True
                )
                for item in response.output
            ]

            # - Multi-Tool Agent Loop -
            # response.output
            #       ↓
            # SDK object
            #
            # model_dump()
            #       ↓
            # dict
            #
            # input_items
            #       ↓
            # Agent state
            #
            # responses.create()
            #       ↓
            # 下一轮 model execution

            # -----------------------------------------
            # Preserve model output.
            #
            # Example:
            #
            # function_call
            # message
            # etc.
            # -----------------------------------------

            input_items.extend(response_output) # 把 response.output 里面的多个 elements 追加到 input_items 这个 Python list 中, 把上一轮模型 output 纳入下一轮 state

            # -----------------------------------------
            # Find tool calls
            # -----------------------------------------

            tool_calls = [
                item
                for item in response.output
                if item.type == "function_call"
            ]

            # -----------------------------------------
            # No tool call = final answer
            # -----------------------------------------

            if not tool_calls:

                return response.output_text

            # -----------------------------------------
            # Execute tools
            # -----------------------------------------

            for tool_call in tool_calls:

                tool_result = await self.tool_executor.execute(
                    tool_call
                )

                # -----------------------------------------
                # ToolExecutor already returns a normal dict
                #
                # {
                #     "type": "function_call_output",
                #     "call_id": "...",
                #     "output": "..."
                # }
                # -----------------------------------------

                input_items.append(tool_result)

        # -----------------------------------------
        # Agent exceeded safety limit
        # -----------------------------------------

        raise AgentLoopLimitError(
            "Agent exceeded the maximum number of "
            f"iterations ({self.MAX_ITERATIONS})."
        )