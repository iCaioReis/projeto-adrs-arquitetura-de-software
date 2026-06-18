# Documento de Arquitetura do Sistema ERP: Loja de Roupas (Inventando Moda Kids)

**Autor:** Caio Eduardo Reis de Oliveira  
**Instituição:** Instituto Federal de Educação, Ciência e Tecnologia da Bahia (IFBA) – Campus Vitória da Conquista  
**Contato:** 202011190017@ifba.edu.br  

---

## Resumo
[cite_start]Este documento apresenta a definição arquitetural do software ERP para gerenciamento de loja de roupas chamado Inventando Moda Kids[cite: 5]. [cite_start]O documento foi criado a partir da especificação de requisitos do sistema, fazendo um mapeamento das suas necessidades funcionais e não-funcionais[cite: 6]. [cite_start]São discutidas as decisões de arquitetura adotadas e suas consequências através do modelo de Registro de Decisões Arquiteturais (ADRs), para garantir clareza e manutenção para as futuras evoluções do software[cite: 7].

---

## 1. Introdução
[cite_start]Este trabalho descreve a especificação e a modelagem estrutural do Sistema de Gerenciamento ERP Inventando Moda Kids[cite: 9]. [cite_start]O objetivo principal da aplicação é facilitar e concentrar o gerenciamento, de forma centralizada, todas as informações e dados de uma loja de vestuário infantil[cite: 10]. [cite_start]O escopo do sistema adota o controle total de usuários, clientes, fluxos de vendas, relatórios gerenciais, despesas financeiras, inventário de matérias-primas, ordens de produção e produtos acabados[cite: 11].

[cite_start]A construção desta arquitetura visa aumentar a agilidade operacional com as restrições físicas do ambiente de implantação, garantindo a manutenção e a portabilidade futura através do isolamento de responsabilidades[cite: 12].

---

## 2. Resumo dos Requisitos

[cite_start]Principais Requisitos Funcionais (RF) do sistema: [cite: 14]

* [cite_start]Requisitos Funcionais (RF) [cite: 15]
  * [cite_start]RF004: Inativar Produto [cite: 16]
  * [cite_start]RF005: Criar Nova Venda [cite: 17]
  * [cite_start]RF006: Pesquisar Vendas Fechadas [cite: 18]
  * [cite_start]RF013: Criar Nova Confecção [cite: 19]
  * [cite_start]RF014: Pesquisar Confecções [cite: 20]
  * [cite_start]RF021: Exibir Relatório de Vendas [cite: 21]

* [cite_start]Requisitos Não Funcionais (RNF) [cite: 22]
  * [cite_start]NF001: Usabilidade [cite: 22]
  * [cite_start]NF005: Agilidade na Execução das Operações [cite: 23]

---

## 3. Proposta Arquitetural
[cite_start]A arquitetura escolhida, exibida na Figura 1, para o ERP Inventando Moda Kids é o N-Camadas (Multi-tier), subdividido em três camadas principais: Apresentação (Client Side), Negócio (Server Side/API) e Persistência (Data Tier)[cite: 25].

### Justificativa da Escolha:
[cite_start]A escolha do padrão de arquitetura se justifica pela necessidade de isolar as operações e regras de negócio complexas dos computadores disponíveis na loja, que possuem limitação quanto ao desempenho, para servidores remotos apropriados, descentralizando o fardo do processamento dos mesmos[cite: 27].

[cite_start]Outro ponto considerado para escolha foi a manutenção da aplicação como um todo, se dividindo em componentes, que mitigam o risco na segurança da informação e garantem uma evolução sustentável a longo prazo do ecossistema do software[cite: 28].

### Descrição dos Componentes:
* [cite_start]Camada de Apresentação (Front-end WEB): Trata-se de uma interface web executada no navegador do cliente[cite: 30]. [cite_start]Se comunica de forma assíncrona com o servidor via protocolo HTTPS, focando na renderização fluida e na usabilidade do cliente[cite: 31];
* [cite_start]Camada de Negócio (Back-end RESTful API): Concentra todos os controladores, regras de negócio, validação da autenticação/autorização e fluxos de exceção da aplicação[cite: 32];
* [cite_start]Camada de Persistência (Banco de Dados Relacional): SGBD responsável pelo armazenamento, consistência de dados e execução de queries[cite: 33].

[cite_start]Os componentes descritos podem ser observados na figura 1 [cite: 34]

+-------------------------------------------------------------+
|                  Camada de Apresentação (SPA)               |
|       [Interface do Usuário] <-> [Componentes / Gerenc. Estado]  |
+-------------------------------------------------------------+
│ ▲
│ │ HTTPS
▼ │
+-------------------------------------------------------------+
|                    Camada de Negócio (API REST)             |
|          [Controllers] <-> [Services / Regras] <--> [Segurança] |
+-------------------------------------------------------------+
│ ▲
▼ │
+-------------------------------------------------------------+
|                  Camada de Persistência (SGBD)             |
|               [SGBD Relacional ACID] <--> [Tabelas / Índices] |
+-------------------------------------------------------------+

**Figura 1. Visão geral da arquitetura do sistema** [cite: 42]

---

## 4. Decisões Arquiteturais
Com base no que foi apresentado na Seção 2, abordarei as decisões arquiteturais tomadas que deverão ser implementadas[cite: 44]. Cada uma das subseções se trata de uma decisão, sendo uma ADR para cada[cite: 45].

### 4.1. ADR01: Escolha do Estilo Arquitetural N-Camadas
* **Contexto:** O sistema precisa separar as responsabilidades para garantir que a interface do utilizador seja leve em processamento, portátil e de fácil manutenção, enquanto as regras de negócio ficam protegidas e centralizadas, atendendo ao requisito não funcional de usabilidade[cite: 48].
* **Decisão:** Adotar o estilo arquitetural N-Camadas, dividindo a aplicação em Apresentação, Negócio e Dados[cite: 50].
* **Consequências:**
  * Consequência Positiva: Desacoplamento das aplicações, podendo haver evoluções de componentes isolados sem afetar os demais; Maior escalabilidade no sistema[cite: 52];
  * Consequência Ruim: Introduz latência ao sistema ao depender de redes externas; Pode haver custos adicionais na operação[cite: 53].

### 4.2. ADR02: Paginação Baseada no Servidor (Server-Side Pagination)
* **Contexto:** Os requisitos funcionais [RF006] (Pesquisar Vendas Fechadas) e [RF014] (Pesquisar Confecções) especificam listagens extensas de dados[cite: 55]. O tráfego massivo de registos históricos aumentaria o tempo de resposta do sistema, violando o requisito não funcional (Agilidade)[cite: 56].
* **Decisão:** Implementar a paginação ao nível da base de dados e do servidor[cite: 58]. O front-end solicitará blocos restritos sob demanda utilizando parâmetros de limite e deslocamento (limit/offset)[cite: 59].
* **Consequências:**
  * Consequência Positiva: Reduz o uso de memória RAM no computador do usuário[cite: 61];
  * Consequência Ruim: Aumento de complexidade na codificação do back-end e também do front-end para gerenciamento da paginação[cite: 62].

### 4.3. ADR03: Interceptador Síncrono de Re-autenticação Administrativa
* **Contexto:** O requisito funcional [RF004] (Inativar Produto) impõe uma restrição de segurança, onde o usuário Administrador deve inserir novamente sua senha para validar que possui autorização para efetuar a operação[cite: 64].
* **Decisão:** Implementar um interceptador de requisições de segurança (Middleware) no back-end, que seja focado em capturar e validar tokens de credenciais síncronos antes da execução de deleções ou inativações[cite: 66].
* **Consequências:**
  * Consequência Positiva: Proteção contra erros operacionais; Restringe funcionalidades críticas somente a usuários permitidos[cite: 68];
  * Consequência Ruim: Aumenta quantidade de requisições a API; Exige uma dependência maior entre os usuários do sistema[cite: 69].

### 4.4. ADR04: Isolamento de Consultas Otimizadas para Relatórios Gerenciais
* **Contexto:** O requisito funcional [RF021] (Exibir Relatório de Vendas) exige um processamento analítico para exibir estatísticas rápidas[cite: 71]. Executar operações matemáticas pesadas diretamente nas tabelas transacionais ativas violaria o requisito não funcional (Agilidade) durante picos de vendas[cite: 72].
* **Decisão:** Criar estruturas de projeção de dados (Views) indexadas na camada de persistência dedicadas exclusivamente à leitura do módulo de relatórios[cite: 74].
* **Consequências:**
  * Consequência Positiva: Carregamento rápido e de fácil visualização instantânea dos dados[cite: 76];
  * Consequência Ruim: Consumo maior de armazenamento para as views[cite: 77].

### 4.5. ADR05: Renderização de Interface Baseada em Single Page Application (SPA)
* **Contexto:** O requisito não-funcional (Usabilidade) prevê que o sistema deve ser otimizado para pessoas iniciantes, tendo uma experiência intuitiva, responsiva e de fácil aprendizado[cite: 79].
* **Decisão:** Desenvolver a Camada de Apresentação adotando o modelo arquitetural de Single Page Application (SPA), onde o recarregamento é feito dinamicamente via componentes JavaScript[cite: 81].
* **Consequências:**
  * Consequência Positiva: Transições de tela fluidas que simulam uma aplicação desktop nativa, facilitando o uso do sistema[cite: 83];
  * Consequência Ruim: Aumento do carregamento inicial da interface (First Load Delay), pois exige um carregamento maior de pacotes e componentes[cite: 84].

---

## 5. Análise Crítica e Trade-Offs
A arquitetura proposta para o ERP Inventando Moda Kids busca contemplar as necessidades de consciência, segurança dos dados e usabilidade do software[cite: 86]. Os principais compromissos técnicos (trade-offs) são: [cite: 87]

* Desempenho Local vs. Dependência de Rede: Ao delegar o processamento e armazenamento de dados para servidores externos aos computadores da loja, o desempenho é aumentado significativamente, porém, levanta uma dependência de uma rede de internet estável[cite: 88].
* Integridade dos Dados vs. Flexibilidade: A escolha por um banco de dados relacional com restrições ACID garante consistência dos dados, porém, acaba exigindo um processo mais rígido[cite: 89].
* Usabilidade Fluida vs. Tempo de Carregamento: A adoção de uma interface SPA garante que a navigation no sistema seja feita de forma fluída e melhora a usabilidade do usuário, porém, exige um tempo maior de carregamento da aplicação em seu primeiro uso, especialmente em casos de instabilidades na rede[cite: 90].

---

## 6. Conclusão
A arquitetura proposta atende de forma satisfatória os requisitos coletados para o ERP Inventando Moda Kids[cite: 92]. A combinação do modelo arquitetural N-Camadas com as decisões documentadas via ADRs garante que o sistema permaneça performático, seguro e modular[cite: 93].