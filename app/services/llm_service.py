from app.clients.groq_client import groq_client
from app.services.tools import tools
from app.services.tool_executor import ToolExecutor

# LLM service 只负责workflow/orchestration， tool executor 只负责执行tools

class LLMService:

    def __init__(self): # Constructor Dependency Injection

        # Orchestration and execution have separate responsibilities: this
        # service decides when a tool is needed, while ToolExecutor decides
        # which allowlisted callable is allowed to run.
        self.executor = ToolExecutor()
        # Here the object of ToolExecutor() needs to be instantiated

    async def chat(self, user_message: str):

        # First model turn: it may answer in text or emit one or more
        # `function_call` events.  Passing `tools` to declares capabilities; it
        # does not automatically execute a tool on this server.
        response = groq_client.responses.create(

            model="llama-3.3-70b-versatile",

            input=user_message,

            tools=tools
        )

        # LLM 第一次返回的 response
        # Preserve the model's first-turn output (reasoning, tool calls,
        # messages, etc.) so the second Responses API call can continue
        # from the exact same conversation state.
        input_items = response.output
        # “Response API” 里的 response.output 不是单单只有 text「一个回答」，而是 LLM 在一轮推理中，可能产生一个或多个 events。 因此 response.output 包括所有 events
        # 包括的 event 可能有： message, function_call, reasoning, computer_call, image_generation_call。 LLM 执行整个推理步骤所产生/调用的所有 event/动作。
        # 比如你叫它输出 message 罢了， event 可能只有 message， 但 tool calling 包含很多调用， 所以 message 还是 function calling 这些在哪一步进行了， 没人知道。 因此需要 loop

        # Each tool output becomes a separate function-call-output event for
        # the next model turn.  Multiple independent calls are supported.
        tool_results = []

        # Execute only structured function-call events;
        # 其他不相关的 events （例如 reasoning、message， plain text） 全部保留原样。
        for item in input_items:
        # 为什么这里需要 loop？
        # 因为一次 Responses API， 可能产生多个 Event
        # 如果直接使用 response.output[0]， 以下是可能返回来的 event list
        # [
        #     reasoning,
        #
        #     function_call(weather),
        #
        #     function_call(calendar),
        #
        #     message
        # ]
        # 万一返回来的是 reasoning， 而不是 function_call(weather)， 就直接error。
        # Loop 也可以让 multi-tool 能够一个一个 loop

            if item.type == "function_call":
            # 不是每一个返回来的 item 都是 tool
            # 可能 Item1= Reasoning， Item2= Function call， Item3= message

                result = await self.executor.execute(
                    item
                    # 这里的workflow
                    # LLM
                    # ↓
                    # JSON
                    # ↓
                    # Python
                    # ↓
                    # HTTP
                    # ↓
                    # Open-Meteo
                    # ↓
                    # Python
                    # ↓
                    # JSON
                )

                tool_results.append(result)

        # 没有 tool call，LLM 就不会执行任何tools， 而是直接返回response
        if not tool_results:

            return response.output_text

        # 第二次请求
        final_response = groq_client.responses.create(

            model="llama-3.3-70b-versatile",

            input=[

                # This is the causal trace the model needs: original request,
                # the provider's call event(s), then correlated tool outputs.
                {
                    "role": "user",
                    "content": user_message
                },

                *input_items, # Iterable Unpacking：把 list 里面每一个 element 放进新的 list。
                # 例如：
                # numbers = [1,2,3]
                #
                # new = [
                #
                #     0,
                #
                #     *numbers,
                #
                #     4
                # ]
                # 得到 [0,1,2,3,4] ； 而不是 [0,[1,2,3],4]
                *tool_results

            ],
            tools=tools
        )

        # This handles exactly one execution round.  A
        # production agent that permits chained tools needs a bounded loop,
        # timeouts/cancellation, and a maximum tool-call budget.
        return final_response.output_text
