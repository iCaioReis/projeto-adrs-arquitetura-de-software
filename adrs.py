from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv
from utilidades import carregar_adrs, calcular_metricas_documento
from ia import conectar_openia, ia_dimensionador_infraestrutura
import os

import logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s"
)

ARQUIVO_ADRs = "arquitetura/Documento_de_Arquitetura_do_Sistema_ERP__Loja_de_Roupas__Inventando_Moda_Kids.md"

NAME = "arch-IA"
mcp = FastMCP(NAME)
logger = logging.getLogger(NAME)

global adrs
adrs = None
global adrs_carregadas
adrs_carregadas = False

global ai_connection 
ai_connection = None

load_dotenv()

def conectar_ia():
    global ai_connection

    if ai_connection is None:
        openai_key = os.getenv("OPENAI_API_KEY")
        ai_connection = conectar_openia(openai_key)

    return ai_connection

def iniciar_adrs():
    global adrs
    global adrs_carregadas

    if not adrs or len(adrs) == 0:
        adrs_carregadas, adrs = carregar_adrs(ARQUIVO_ADRs)
        if adrs_carregadas:
            logger.info("adrs carregadas com sucesso")
        else:
            logger.error("não foi possível carregar as adrs")

    return adrs_carregadas, adrs    

@mcp.tool(
    name="dimensionador_infraestrutura_servidor",
    title="Dimensionador de Infraestrutura de Servidor via ADR",
    description="Utiliza IA para estimar recursos de hardware inicial para ERP com base em uma ADR."
)
def dimensionador_infraestrutura_servidor(id_adr):
    carregadas, adrs = iniciar_adrs()
    if not carregadas:
        return {"erro": "Não foi possível carregar as ADRs."}
    if id_adr not in adrs:
        return {"erro": f"ADR com id {id_adr} não encontrada."}

    return ia_dimensionador_infraestrutura(conectar_ia(), adrs[id_adr])

@mcp.tool(
    name="calculadora_metricas_documento",
    title="Calculadora de Métricas de Complexidade e Extensão do Documento",
    description="Calcula métricas quantitativas do arquivo ADR sem usar IA."
)
def calculadora_metricas_documento():
    carregadas, adrs = iniciar_adrs()
    if not carregadas:
        return {"erro": "Não foi possível carregar as ADRs."}

    return calcular_metricas_documento(adrs)

if __name__ == "__main__":
    try:
        iniciar_adrs()
        mcp.run()
    except Exception as e:
        raise
