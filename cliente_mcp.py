from mcp.client.stdio import stdio_client
from mcp import ClientSession as session, StdioServerParameters as session_parameters
from ia import *

import asyncio

SYSTEM_PROMPT = """
Você é um arquiteto de software e deve decidir quando usar ferramentas.
Quando o usuário solicitar dimensionamento de infraestrutura de servidor:
- Use a tool dimensionador_infraestrutura_servidor
- A IA deve atuar como engenheiro DevOps e estimar RAM, CPU e largura de banda estável para hospedar a camada de negócio e persistência do ERP.

Quando o usuário solicitar métricas de complexidade ou extensão do documento ADR:
- Use a tool calculadora_metricas_documento
- Esta tool deve ser usada sem IA para calcular métricas quantitativas do arquivo ADR.

Sempre utilize ferramentas quando necessário.
"""

async def get_response(ai_connection, mensagem):
    params = session_parameters(command = "python", args = ["adrs.py"])
    async with stdio_client(params) as (read, write):
        async with session(read, write) as s:
            await s.initialize()
            
            list = await s.list_tools()
            arch_tools = [
                {
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description,
                        "parameters": tool.inputSchema
                    }
                } for tool in list.tools
            ]

            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": mensagem}
            ]

            # loop até a IA não precisar mais de tools
            while True:
                response = ai_connection.chat.completions.create(
                    model = MODEL,
                    messages = messages,
                    tools = arch_tools,
                    tool_choice = "auto"
                )

                choice = response.choices[0]

                if choice.finish_reason == "stop":
                    print(f"resposta final: {choice.message.content}")
                    break

                elif choice.finish_reason == "tool_calls":
                    messages.append(choice.message)

                    # executa TODAS as tools do turno antes de voltar para a IA
                    for tool in choice.message.tool_calls:
                        tool_response = await s.call_tool(
                            name = tool.function.name,
                            arguments = eval(tool.function.arguments)
                        )
                        print(f"tool '{tool.function.name}' executada")

                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool.id,
                            "name": tool.function.name,
                            "content": str(tool_response.content)
                        })

if __name__ == "__main__":
    load_dotenv()
    openai_key = os.getenv("OPENAI_API_KEY")

    asyncio.run(get_response(conectar_openia(openai_key), "Calcule as métricas de complexidade e extensão do documento de ADR"))


#Exemplos

# "Baseado na ADR01, qual é a recomendação de dimensionamento de infraestrutura?"
# "Calcule as métricas de complexidade e extensão do documento de ADR"