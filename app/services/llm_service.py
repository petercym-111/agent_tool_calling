from app.clients.groq_client import groq_client
from app.services.tools import tools
from app.services.tool_executor import ToolExecutor


class LLMService:


    def __init__(self):

        self.executor = ToolExecutor()



    async def chat(self, user_message: str):


        response = groq_client.responses.create(

            model="llama-3.3-70b-versatile",

            input=user_message,

            tools=tools

        )


        # 保存第一次 response output
        input_items = response.output


        tool_results = []


        for item in response.output:


            if item.type == "function_call":


                result = await self.executor.execute(
                    item
                )


                tool_results.append(result)



        # 没有 tool call
        if not tool_results:

            return response.output_text



        # 第二次请求
        final_response = groq_client.responses.create(

            model="llama-3.3-70b-versatile",

            input=[

                {
                    "role": "user",
                    "content": user_message
                },

                *input_items,

                *tool_results

            ],

            tools=tools

        )


        return final_response.output_text