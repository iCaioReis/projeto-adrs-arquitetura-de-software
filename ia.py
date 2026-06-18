from openai import OpenAI
import json

from dotenv import load_dotenv
import os
import re

MODEL = "gpt-4o"

def conectar_openia(key):
    client = OpenAI(api_key=key)
    return client

def ia_dimensionador_infraestrutura(connection, adr):
    prompt = f"""
Você é um engenheiro de DevOps.
A partir da seguinte ADR de arquitetura, gere uma estimativa técnica inicial de hardware
(memória RAM, CPU e largura de banda mínima de rede estável) necessária para hospedar a camada de negócio
persistência do ERP de forma resiliente.

ADR:
ID: {adr.get('id')}
Título: {adr.get('titulo')}
Contexto: {adr.get('contexto')}
Decisão: {adr.get('decisao')}
Status: {adr.get('status')}
Consequências: {', '.join(adr.get('consequencias', []))}

Retorne apenas um JSON válido com os campos:
- "id"
- "titulo"
- "ram_gb"
- "cpu_cores"
- "network_mbps"
- "observacoes"

Não inclua texto adicional antes ou depois do JSON.
"""

    response = connection.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    recomendacao = None
    if response and len(response.choices):
        recomendacao = response.choices[0].message.content
        match = re.search(r'{.*}', recomendacao, re.DOTALL)
        if match:
            recomendacao = match.group(0)

    if not recomendacao:
        raise ValueError("Resposta de IA não contém JSON válido")

    return json.loads(recomendacao)

if __name__ == "__main__":
    load_dotenv()
    openai_key = os.getenv("OPENAI_API_KEY")

    connection = conectar_openia(openai_key)
    sample_adr = {
        "id": "ADR-02",
        "titulo": "Uso de Lazy Loading",
        "contexto": "Necessidade de eficiência em dispositivos móveis.",
        "decisao": "Carregamento incremental de dados através de mecanismo de paginação de dados.",
        "status": "Proposto",
        "consequencias": ["Melhor desempenho", "Maior complexidade"],
    }

    recomendacoes = ia_dimensionador_infraestrutura(connection, sample_adr)
    print(f"dimensionamento: {recomendacoes}")
