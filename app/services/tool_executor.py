import json
import asyncio
import logging

from app.services.tool_registry import TOOL_REGISTRY

# Workflow for getting weather
# LLM
#  │
#  │ 我想调用 get_weather
#  ▼
# ToolExecutor
#  │
#  │ 去 Registry 找
#  ▼
# TOOL_REGISTRY
#  │
#  │ 找到 Python Function
#  ▼
# WeatherClient.get_weather()
#  │
#  │ 得到天气
#  ▼
# ToolExecutor
#  │
#  │ 包装结果
#  ▼
# LLM

# 这是真正执行tool 的module
# LLM service 只负责workflow/orchestration， tool executor 只负责执行tools


logger = logging.getLogger(__name__) # 把 error 保存进 python 的 log 里


class ToolExecutionError(Exception):
    pass

class UnknownToolError(Exception): # customize specific error for unknown tool
    pass

class ToolTimeoutError(Exception):
    pass

class ToolExecutor:

    TOOL_TIMEOUT = 10  # seconds

    async def execute(
        self,
        tool_call
    ):

        # These attributes come from the provider's function-call event, not
        # from our Python function directly.
        tool_name = tool_call.name
        # 这里就是取出
        # tool_name = "get_weather"
        # tool_call.name 就是 LLM 想调用哪个 Tool 的 placeholder。

        # get tool function name from registry
        # ".get" 就是从一个 dictionary 里面根据 key 去拿 value。
        tool_function = TOOL_REGISTRY.get(
            tool_name
        )

        if tool_function is None:

            # Failed when a model requests a name that was not exposed/ not in the registry list.
            raise UnknownToolError(
                f"Unknown tool: {tool_name}"
            )

        # LLM 返回的是 tool_call.arguments 里面是 String。 而不是 dict， 所以 json.loads 把 String 变成 dict
        # *** JSON 只是一种序列化格式（serialization format）/或者说数据的format，而不是数据本身。（数据要跟着 JSON 的 format 来写）
        # *** JSON String 就是根据 JSON 的 data format，真正带着数据的对象
        arguments = json.loads(
            tool_call.arguments
        )

        # This parses serialized arguments into keyword arguments.  Strict
        # schema mode helps, but production code should still catch
        # JSONDecodeError and validate values server-side before execution.
        # This parses serialized arguments into keyword arguments.  Strict
        # schema mode helps, but production code should still catch
        # JSONDecodeError and validate values server-side before execution.
        try:  # 如果整个 coroutine 一直没有响应超过 10秒，就会出现 error。 weather API 只是其中一个步骤
            result = await asyncio.wait_for(

                tool_function(**arguments),
                timeout = self.TOOL_TIMEOUT
            )

        except asyncio.TimeoutError as e:

            raise ToolTimeoutError(

                f"Tool '{tool_name}' timed out after "
                f"{self.TOOL_TIMEOUT} seconds."

            ) from e  # 让 log 显示更多有用的错误信息

        except Exception as e:

            logger.exception(  # logger 得到的信息更多，例如： 记录完整 Stack Trace， 记录 Original Exception (from e) 再输出到日志

                "Unexpected error while executing tool '%s'",
                tool_name,
            )

            raise ToolExecutionError(

                "Tool execution failed."
            ) from e

        return { # return back to Response API not user

            # 把 Tool 的执行结果包装成 Responses API 能继续处理的 event。
            "type": "function_call_output",

            "call_id": tool_call.call_id, # call id 让 LLM 知道哪一个result 对应哪一个 Tool

            # Tool output crosses an API boundary as text; registered tools
            # must return JSON-serializable values, not arbitrary objects.
            "output": json.dumps(result) # 这里把 dict 变回 String
        }
