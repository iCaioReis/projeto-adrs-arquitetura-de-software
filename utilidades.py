import re

TECHNICAL_TERMS = [
    "ERP", "REST", "API", "microserviços", "microservices", "nuvem", "cloud",
    "servidor", "banco de dados", "persistência", "cache", "autenticação",
    "autorização", "latência", "throughput", "CPU", "memória", "RAM", "disco",
    "contenedorização", "Docker", "Kubernetes", "escala", "escalabilidade",
    "resiliência", "deploy", "CI/CD", "middleware", "sincronização", "paginação",
    "serviços web", "front-end", "back-end"
]

NEGATIVE_KEYWORDS = [
    "dependência", "dependências", "limitação", "limitações", "risco",
    "complexidade", "baixa", "alto", "latência", "custo", "ineficiên",
    "ineficiência", "vulnerabilidade", "intermitente", "erro", "problema",
    "fragilidade", "necessidade", "exposição"
]


def separar_adrs(conteudo):
    padrao = r"### 4\.\d+\. (ADR\d+):(.*?)(?=### 4\.\d+\.|\Z)"
    
    blocos = re.findall(padrao, conteudo, re.DOTALL)
    
    adrs = {}
    for id_adr, content in blocos:
        contexto_match = re.search(r"\*\*Contexto:\*\*(.*?)\*\*Decisão:", content, re.DOTALL)
        decisao_match = re.search(r"\*\*Decisão:\*\*(.*?)\*\*Consequências:", content, re.DOTALL)
        status_match = re.search(r"\*\*Status:\*\*(.*?)(?:\*\*Consequências:|\Z)", content, re.DOTALL)
        consequencias_match = re.search(r"\*\*Consequências:\*\*(.*?)(?=### 4\.\d+\.|\Z)", content, re.DOTALL)
        
        consequencias = []
        if consequencias_match:
            raw = consequencias_match.group(1).strip()
            consequencias = [
                line.strip("- ").strip()
                for line in raw.splitlines()
                if line.strip().startswith("-") or line.strip().startswith("*")
            ]
        
        adr = {
            "id": id_adr,
            "titulo": "",
            "contexto": contexto_match.group(1).strip() if contexto_match else None,
            "decisao": decisao_match.group(1).strip() if decisao_match else None,
            "status": status_match.group(1).strip() if status_match else "Proposto",
            "consequencias": consequencias,
        }
        adrs[id_adr] = adr
    
    return adrs

def contar_termos_tecnicos(texto, termos=None):
    if termos is None:
        termos = TECHNICAL_TERMS

    mapa_contagem = {}
    texto = texto or ""
    for termo in termos:
        padrao = re.compile(rf"\b{re.escape(termo)}\b", re.IGNORECASE)
        contagem = len(padrao.findall(texto))
        if contagem:
            mapa_contagem[termo] = contagem

    total = sum(mapa_contagem.values())
    return total, mapa_contagem


def e_consequencia_negativa(texto):
    texto = texto.lower()
    return any(keyword in texto for keyword in NEGATIVE_KEYWORDS)


def calcular_metricas_documento(adrs):
    todas_decisoes = [adr.get("decisao", "") for adr in adrs.values()]
    sections_word_counts = [
        len(re.findall(r"\w+", decisao))
        for decisao in todas_decisoes if decisao
    ]
    tamanho_medio_decisao = (
        sum(sections_word_counts) / len(sections_word_counts)
        if sections_word_counts else 0
    )

    consequencias_positivas = []
    consequencias_negativas = []
    for adr in adrs.values():
        for consequencia in adr.get("consequencias", []):
            if e_consequencia_negativa(consequencia):
                consequencias_negativas.append(consequencia)
            else:
                consequencias_positivas.append(consequencia)

    palavras_positivas = sum(len(re.findall(r"\w+", c)) for c in consequencias_positivas)
    palavras_negativas = sum(len(re.findall(r"\w+", c)) for c in consequencias_negativas)

    texto_completo = "\n".join(
        [adr.get("contexto", "") or "" for adr in adrs.values()]
        + [adr.get("decisao", "") or "" for adr in adrs.values()]
        + [c for adr in adrs.values() for c in adr.get("consequencias", [])]
    )
    termos_tecnicos_total, termos_tecnicos_detalhes = contar_termos_tecnicos(texto_completo)

    return {
        "total_adrs": len(adrs),
        "palavras_consequencias_positivas": palavras_positivas,
        "palavras_consequencias_negativas": palavras_negativas,
        "consequencias_positivas": consequencias_positivas,
        "consequencias_negativas": consequencias_negativas,
        "termos_tecnicos_total": termos_tecnicos_total,
        "termos_tecnicos_por_tipo": termos_tecnicos_detalhes,
        "tamanho_medio_secao_decisao_palavras": round(tamanho_medio_decisao, 1),
    }


def carregar_adrs(arquivo):
    carregadas, adrs = False, []

    try:
        with open(arquivo, "r", encoding="utf-8") as a:
            adrs = separar_adrs(a.read())
            carregadas = True
    except Exception as e:
        print(f"erro carregando ADRs: {e}")

    return carregadas, adrs
