# app/services/llm_service.py
import json
import logging

from app.clients.groq_client import groq_client

from app.services.tool_executor import ToolExecutor
from app.services.tools.tool_schemas import TOOLS


logger = logging.getLogger(__name__)

class EmptyModelResponseError(Exception):
    pass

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
            # Convert SDK output objects into
            # JSON-compatible dictionaries.
            #
            # These are required for preserving
            # Agent State in the next iteration.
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
            # Execute tools
            # -----------------------------------------

            if tool_calls:
                for tool_call in tool_calls:
                    tool_result = await self.tool_executor.execute(
                        tool_call
                    )

                    input_items.append(tool_result)

                continue

                # -----------------------------------------
                # ToolExecutor already returns a normal dict
                #
                # {
                #     "type": "function_call_output",
                #     "call_id": "...",
                #     "output": "..."
                # }
                # -----------------------------------------

            # -----------------------------------------
            # No tool calls means the model should
            # produce the final user-facing answer.
            # -----------------------------------------

            final_answer = response.output_text

            if not final_answer or not final_answer.strip():
                logger.error( # logger 只是创建日志记录；是否保存、保存在哪里，是 logging handler/configuration 决定的。如果像现在只要关闭terminal 记录就没了。
                              # logger.error() 里的 .error() 是用来记录一条 ERROR 级别的日志。
                    "!!!! Error !!!!: Model returned no tool call and no final answer."
                )

                raise EmptyModelResponseError(
                    "Model returned no tool call and no final answer."
                )

            return final_answer


        # -----------------------------------------
        # Agent exceeded safety limit
        # -----------------------------------------

        logger.error( # 一旦执行到logger，这些logger会显示error在terminal里，然后才执行它下面的代码
            "!!!! Error !!!!: Agent loop exceeded maximum iterations= %s",
            self.MAX_ITERATIONS,
        )

        raise AgentLoopLimitError(
            "Agent exceeded the maximum number of "
            f"iterations ({self.MAX_ITERATIONS})."
        )