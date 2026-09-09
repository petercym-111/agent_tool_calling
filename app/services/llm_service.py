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

    MAX_ITERATIONS = 5 # can be access by instance object "self.MAX_ITERATIONS" or directly class attribute "LLMService.MAX_ITERATIONS"
                       # But using class attribute can change the state of the origin value, so it's not recommend
                       # using instance object will not change its origin value, as it just apply to one specific object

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

            for index, item in enumerate(response.output):
                print(
                    f"\n--- OUTPUT ITEM {index} ---"
                )

                print(
                    "TYPE:",
                    item.type,
                )

                print(
                    item.model_dump_json(
                        indent=2,
                        exclude_none=True,
                    )
                )



            # -----------------------------------------
            # Convert SDK output objects into
            # JSON-compatible dictionaries.
            #
            # These are required for preserving
            # Agent State in the next iteration.
            # -----------------------------------------
            # # 1. 转换数据格式，创建新的字典列表
            # # 此时还没有修改 input_items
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

            # 2. 把这些字典逐个加入当前 chat 的历史列表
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
                # 3. 如果还有tool_call就进入下一轮循环时，把更新后的历史再次发送给模型（上面的response）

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