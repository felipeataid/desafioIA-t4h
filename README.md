# 🏦 Assistente Bancário - Banco Ágil

<div align="center">

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)
![Agno](https://img.shields.io/badge/Agno-2.3.4-green)
![FastAPI](https://img.shields.io/badge/FastAPI-0.123-teal?logo=fastapi)
![Streamlit](https://img.shields.io/badge/Streamlit-1.51-red?logo=streamlit)

**Assistente Virtual Inteligente com Arquitetura Multi-Agentes**

</div>

---

## 📋 Índice
- [Link para teste via streamlit cloud](https://bancoagilasistente.streamlit.app/)
- [Visão Geral](#-visão-geral)
- [Arquitetura do Sistema](#-arquitetura-do-sistema)
- [Funcionalidades Implementadas](#-funcionalidades-implementadas)
- [Desafios Enfrentados e Soluções](#-desafios-enfrentados-e-soluções)
- [Escolhas Técnicas e Justificativas](#-escolhas-técnicas-e-justificativas)
- [Tutorial de Execução](#-tutorial-de-execução)
- [Estrutura do Código](#-estrutura-do-código)

---

## 🎯 Visão Geral

O **Banco Ágil** é um assistente bancário virtual desenvolvido com arquitetura de **Time de Agentes Especializados** utilizando o framework **Agno**. O sistema simula um atendimento bancário completo, oferecendo:

- **Autenticação segura** via CPF e data de nascimento
- **Consulta e solicitação de limite de crédito**
- **Entrevista de crédito** para atualização de score
- **Consulta de cotações de câmbio** em tempo real
- **Interface de chat moderna** com Streamlit
- **Persistência de sessão via websocket e SQLite** com FastAPI

### Objetivos do Projeto

1. Demonstrar arquitetura multi-agentes com delegação inteligente
2. Implementar fluxos bancários realistas com validações de segurança
3. Criar interface de chat moderna e responsiva
4. Garantir persistência de sessão e histórico de conversas


---

## 🏗 Arquitetura do Sistema

### Diagrama de Arquitetura

```
┌─────────────────────────────────────────────────────────────────────┐
│                         FRONTEND (Streamlit)                         │
│                    Interface de Chat - Porta 8501                    │
└───────────────────────────────┬─────────────────────────────────────┘
                                │ WebSocket
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         BACKEND (FastAPI)                            │
│                      API REST/WS - Porta 8000                        │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │                    WebSocket Manager                         │    │
│  │              Gerencia conexões por client_id                 │    │
│  └─────────────────────────────┬───────────────────────────────┘    │
└────────────────────────────────┼────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     TEAM DE AGENTES (Agno)                          │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │                   🎯 COORDENADOR (Team Leader)               │    │
│  │         Roteia mensagens para o agente especializado         │    │
│  │              Padrão: Passthrough (respond_directly)          │    │
│  └───────────┬─────────────┬─────────────┬─────────────┬───────┘    │
│              │             │             │             │            │
│              ▼             ▼             ▼             ▼            │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐   │
│  │  🔐 TRIAGEM │ │  💳 CRÉDITO │ │ 📋 ENTREVISTA│ │  💱 CÂMBIO  │   │
│  │             │ │             │ │             │ │             │   │
│  │ Autenticação│ │   Limite    │ │   Score     │ │  Cotações   │   │
│  │ CPF + Data  │ │  Consulta   │ │ 5 Perguntas │ │ Tempo Real  │   │
│  │ 3 Tentativas│ │  Aumento    │ │ Atualização │ │ TavilyTools │   │
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         CAMADA DE DADOS                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────────┐  │
│  │ clientes.csv│  │score_credito│  │ solicitacoes_aumento_limite │  │
│  │             │  │  _base.csv  │  │           .csv              │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────────┘  │
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │              SQLite (agno_sessions.db)                       │    │
│  │         Persistência de sessões e histórico Agno             │    │
│  └─────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────┘
```

### Fluxo de Dados

```
1. Usuário envia mensagem via Streamlit
                    ↓
2. WebSocket transmite para FastAPI
                    ↓
3. processar_mensagem() obtém/cria Team
                    ↓
4. Coordenador analisa e roteia para agente
                    ↓
5. Agente especializado executa ferramentas
                    ↓
6. Ferramentas acessam/modificam dados CSV
                    ↓
7. Resposta retorna pelo WebSocket
                    ↓
8. Streamlit renderiza mensagem formatada
```

### Agentes e Responsabilidades

| Agente | ID | Função | Ferramentas |
|--------|-----|--------|-------------|
| **Triagem** | `triagem` | Autenticação do cliente | `autenticar_cliente`, `registrar_cpf`, `registrar_data_nascimento`, `verificar_autenticacao` |
| **Crédito** | `credito` | Consulta e aumento de limite | `consultar_limite_credito`, `solicitar_aumento_limite`, `verificar_autenticacao` |
| **Entrevista** | `entrevista` | Coleta dados e atualiza score | `atualizar_score_apos_entrevista`, `verificar_autenticacao` |
| **Câmbio** | `cambio` | Cotações em tempo real | `TavilyTools` (busca web), `verificar_autenticacao` |

### Padrão Passthrough (Agno v2.x)

O Team utiliza o padrão **Passthrough** para roteamento:

```python
Team(
    respond_directly=True,           # Resposta vai direto para usuário
    determine_input_for_members=False, # Input não é modificado pelo líder
    share_member_interactions=True,   # Histórico compartilhado
)
```

Este padrão garante:
- Respostas mais rápidas (sem processamento intermediário)
- Preservação do tom e formatação de cada agente
- Histórico consistente entre todos os membros

---

## ✨ Funcionalidades Implementadas

### 1. 🔐 Autenticação Segura

- Validação de CPF (11 dígitos) + Data de Nascimento
- Suporte a entrada de dados separados ou juntos (Cliente pode enviar CPF e Data em mensagens distintas)
- **Limite de 3 tentativas** com bloqueio automático
- Persistência de dados parciais na sessão (CPF/Data pendente são salvos em uma variavel de estado por sessão)

```
Fluxo de Autenticação:
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   Cliente    │───▶│ registrar_cpf│───▶│ Aguarda Data │
│ informa CPF  │    │   (salva)    │    │              │
└──────────────┘    └──────────────┘    └──────┬───────┘
                                               │
                                               ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   Sucesso!   │◀───│  Autentica   │◀───│Cliente informa│
│ Bem-vindo(a) │    │ automaticamente│   │    Data      │
└──────────────┘    └──────────────┘    └──────────────┘
```

### 2. 💳 Gestão de Limite de Crédito

- **Consulta de limite atual** formatado em reais (R$ XX.XXX,XX)
- **Solicitação de aumento** com análise baseada em score
- Aprovação automática se dentro da faixa permitida
- Sugestão de entrevista quando negado

**Tabela de Limites por Score:** (valores fictícios para demonstração, armazenados nos arquivos CSV)

| Score | Limite Máximo |
|-------|---------------|
| 0-299 | R$ 5.000,00 |
| 300-599 | R$ 10.000,00 |
| 600-799 | R$ 15.000,00 |
| 800-1000 | R$ 25.000,00 |

### 3. 📋 Entrevista de Crédito

Coleta 5 informações financeiras para recalcular o score:

1. **Renda mensal bruta** (valor em R$)
2. **Tipo de emprego** (Formal/Autônomo/Desempregado)
3. **Despesas fixas mensais** (valor em R$)
4. **Número de dependentes** (0, 1, 2 ou 3+)
5. **Possui dívidas ativas** (Sim/Não)

**Fórmula do Score:** ( com base no desafio proposto )
```
score = (renda / (despesas + 1)) × 30 
      + bonus_emprego 
      + bonus_dependentes 
      + bonus_dividas
```

| Fator | Valores |
|-------|---------|
| Emprego | Formal: +300, Autônomo: +200, Desempregado: 0 |
| Dependentes | 0: +100, 1: +80, 2: +60, 3+: +30 |
| Dívidas | Não: +100, Sim: -100 |

### 4. 💱 Consulta de Câmbio

- Cotações em tempo real via **TavilyTools** (busca web)
- Moedas suportadas: USD, EUR, GBP, ARS
- Apresentação em tabela com valores de compra e venda
- Avisos sobre taxas e IOF

### 5. 🎨 Interface de Usuário

- **Tema bancário** light
- Chat responsivo com avatares diferenciados
- Comandos especiais: `Iniciar` e `Finalizar`
- Exibição de clientes de teste para demonstração
- Sessão com ID único visível

---

## 🧩 Desafios Enfrentados e Soluções

### Desafio 1: Persistência de Dados de Autenticação

**Problema:** O modelo perdia o CPF informado quando o cliente enviava a data de nascimento em uma mensagem separada e reiniciava a conversa .

**Solução:** Criação de ferramentas específicas com estado de sessão, que nos permitiu salvar em variaveis de estado os dados parciais e autenticar quando ambos estivessem presentes.

```python
# Aqui estamos persistindo os dados e salvando ele em um dicionário global por sessão
session_states[session_id] = {
    "cpf_pendente": None,
    "data_nascimento_pendente": None,
}

# Criada uma ferramenta para registrar o CPF do cliente
def registrar_cpf(cpf: str) -> str:
    state["cpf_pendente"] = cpf
    if state["data_nascimento_pendente"]:
        # Já tem data, autenticar!
        return autenticar()
    return "CPF salvo. Informe a data."
```

### Desafio 2: Formatação de Respostas (Listas e Valores)

**Problema:** Os bullet points apareciam na mesma linha, valores monetários não formatados corretamente, textos quebrados.

**Solução:** 
1. Instruções explícitas de formatação para cada agente 
2. Função auxiliar `_formatar_reais()` para valores monetários
3. Uso de hífens `-` em vez de bullets `•` para compatibilidade Markdown
4. Ajustes no frontend Streamlit para renderização correta fazendo a formatação da resposta recebida do modelo (GPT).

```python
def _formatar_reais(valor: float) -> str:
    """R$ 15.000,50 (padrão brasileiro)"""
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
```

### Desafio 3: Tratamento de erros de API 

**Problema:** Comunicação entre a API do OpenAI que retornava os erros (429 -> limite, 404 -> não encontrado).

**Solução:** Ter um tratamento de erro ao processar a mensagem, que quando ele processava a mensagem e recebia um erro da API, ele retornava uma mensagem amigável ao usuário e conexao e fechada na interface.

```python
# agent/agents.py
except Exception as e:
        error_str = str(e).lower()
        # Tratar erros específicos da API
        if "no response from" in error_str:
            error_msg = "Desculpe, não consegui processar sua solicitação. Poderia reformular ou tentar novamente?"
        elif "500" in error_str or "internal" in error_str:
            error_msg = "O serviço está temporariamente indisponível. Por favor, tente novamente em alguns segundos."
        elif "429" in error_str or "rate" in error_str:
            error_msg = "Muitas solicitações. Por favor, aguarde um momento e tente novamente."
        elif "401" in error_str or "403" in error_str or "unauthorized" in error_str:
            error_msg = "Erro de configuração do sistema. Entre em contato com o suporte."
        else:
            error_msg = "Desculpe, não foi possível processar sua solicitação. Tente novamente."
        return False, error_msg
```

### Desafio 4: Contexto Entre Mensagens (Histórico e Memória)

**Problema:** O agente não lembrava de informações anteriores da conversa, não havia persistência de histórico/estado da sessão, e não memorizava preferências ou fatos sobre o cliente entre sessões.

**Solução:** Configuração do Agno com histórico de sessão + **Memória Automática** (`enable_user_memories=True`). O Agno extrai e armazena automaticamente fatos relevantes sobre cada cliente (ex: "prefere atendimento rápido", "interessado em aumento de limite"), isolados por `user_id` (CPF).

```python
Agent(
    add_history_to_context=True,  # Inclui histórico no prompt
    num_history_runs=10,           # Ajustável conforme necessidade
)

Team(
    share_member_interactions=True,  # Compartilha entre agentes
    db=SqliteDb(db_file="..."),      # Persiste em banco de dados SQLite
    enable_user_memories=True,       # Memória automática por cliente
)

# No processar_mensagem, usa CPF como user_id para isolar memórias
response = team.run(mensagem, session_id=session_id, user_id=cpf_autenticado)
```

**Benefícios da Memória Automática:**
- Lembra preferências do cliente entre sessões
- Fatos extraídos automaticamente (sem código adicional)
- Isolamento por CPF (cada cliente tem sua própria memória)
- Persistido no mesmo SQLite das sessões

### Desafio 5: Roteamento para Agente Correto

**Problema:** O coordenador às vezes enviava para o agente errado ou assumia a responsabilidade.

**Solução:** Instruções detalhadas de roteamento com matriz de decisão e palavras-chave para cada agente especializado quanto mais específico melhor.

```python
instructions = """
## MATRIZ DE ROTEAMENTO

### → TRIAGEM
- Saudações, CPF, data de nascimento
- Cliente NÃO autenticado

### → CRÉDITO  
- "limite", "crédito", "aumentar"
- Cliente AUTENTICADO

### → ENTREVISTA
- "score", "entrevista", "melhorar"

### → CÂMBIO
- "dólar", "euro", "cotação"
"""
```

### Desafio 6: Placeholder vs Nome Real

**Problema:** O agente respondia literalmente `[NOME]` em vez do nome do cliente.

**Solução:** Uso de placeholders `{nome}`, `{score}`, `{limite}` com instruções claras de que são valores do retorno das ferramentas para os agentes substituírem na resposta final, para evitar confusão.

```python
instructions = """
A ferramenta retorna: "STATUS: SUCESSO. Cliente {nome} autenticado."
Use {nome} (valor real do retorno) na sua resposta.
"""
```

---

## 🔧 Escolhas Técnicas e Justificativas

### Framework de Agentes: Agno
A escolha do framework **Agno** deve-se à sua capacidade superior de orquestração de times de agentes e gestão de estado. Diferente de outras soluções, o Agno permite implementar nativamente o padrão de roteamento "Passthrough", onde o agente coordenador delega a tarefa, mas permite que o especialista responda diretamente ao usuário. Isso reduz a latência e preserva a "persona" do assistente, além de simplificar a integração de ferramentas complexas através de docstrings Python padrão.

| Critério | Justificativa |
|----------|---------------|
| **Orquestração** | Arquitetura de *Team* com delegação inteligente sem perda de contexto |
| **Simplicidade** | Definição de ferramentas (Tools) baseada puramente em funções Python |
| **Memória** | Gestão automática de histórico e persistência robusta via SQLite |
| **Flexibilidade** | Agnosticismo quanto ao LLM, facilitando a troca de modelos (OpenAI, Gemini, etc.) |


### Modelo de IA: GPT-4.1 Mini (OpenAI)
O projeto utiliza o modelo **GPT-4.1 Mini** da OpenAI. A decisão por este modelo baseou-se na necessidade de alta confiabilidade para um ambiente de dados críticos (bancários). Este modelo apresenta taxas de alucinação significativamente menores em produção comparado a concorrentes da mesma categoria, oferecendo maior segurança nas validações de regras de negócio. A temperatura foi ajustada para **0.5**, um ponto de equilíbrio estratégico que garante a precisão técnica das operações financeiras sem sacrificar a naturalidade e a fluidez humana necessária para um atendimento empático.

| Critério | Justificativa |
|----------|---------------|
| **Confiabilidade** | Menor índice de alucinações e erros em ambientes de produção críticos |
| **Segurança** | Melhor aderência a instruções de sistema (System Prompts) complexos |
| **Performance** | Otimizado para baixa latência em tarefas de raciocínio lógico |
| **Temperature** | **0.5** (Equilíbrio entre precisão de dados e naturalidade humana) |

### Backend: FastAPI

Foi escolhido o FastAPI por sua alta performance, suporte nativo a WebSockets, facilidade de criação de APIs RESTful e documentação automática via Swagger, o que agilizou o desenvolvimento e testes da API do assistente bancário, nos fornecendo uma redução significativa no tempo de desenvolvimento, pois suas ferramentas nativas facilitam a criação de endpoints e a integração com o Agno.

| Critério | Justificativa |
|----------|---------------|
| **WebSocket** | Suporte nativo para chat em tempo real |
| **Async** | Alto throughput de conexões |
| **Validação** | Pydantic integrado |
| **Docs** | Swagger automático |

### Frontend: Streamlit

Streamlit foi escolhido por sua simplicidade na criação de interfaces web interativas, especialmente para aplicações de chat. Sua capacidade de renderizar componentes nativos de chat e personalizar o tema com CSS facilitou a criação de uma interface amigável e responsiva para o assistente bancário.

| Critério | Justificativa |
|----------|---------------|
| **Rapidez** | Protótipo funcional rápido |
| **Chat** | Componentes nativos (`st.chat_*`) |
| **Tema** | CSS customizável |

### Armazenamento: CSV + SQLite

Os dados dos clientes e solicitações foram armazenados em arquivos CSV pela sua simplicidade e facilidade de edição manual para demonstração (Conforme Solicitado). Já as sessões do Agno foram persistidas em SQLite para garantir robustez e integridade dos dados das sessões e histórico de interações.

| Dado | Formato | Justificativa |
|------|---------|---------------|
| Clientes | CSV | Fácil edição manual, demonstração |
| Solicitações | CSV | Log simples de operações |
| Sessões Agno | SQLite | Persistência robusta do framework |

---

## 🚀 Tutorial de Execução

### Pré-requisitos

- Chave de API do **OpenAI ChatGPT** (https://platform.openai.com/api-keys)
- (Opcional) Chave da **Tavily** para cotações de câmbio(https://app.tavily.com/home)

### Execução Local

```bash
# Crie ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou: venv\Scripts\activate  # Windows

# Instale dependências
pip install -r requirements.txt

# Configure variáveis
export OPENAI_API_KEY=sua_chave

# Execute backend (terminal 1)
python main.py

# Execute frontend (terminal 2)
streamlit run frontend/streamlit_frontend.py
```

#### Teste o Assistente

**Clientes de Teste Disponíveis:**

> **Nota:** Os valores abaixo refletem o estado atual dos CSVs. Scores e limites podem variar conforme uso do sistema. Ao reiniciar com CSVs vazios, os valores padrão do `scripts/generate_csv.py` serão aplicados.

| Nome | CPF | Data de Nascimento | Score | Limite Atual |
|------|-----|-------------------|-------|-------------|
| Eduardo Martins | `85296374120` | `22/03/1993` | 720 | R$ 12.500,00 |
| Beatriz Moreira | `45612378955` | `09/10/1998` | 701 | R$ 7.800,00 |
| Rafael Azevedo | `77411233509` | `28/06/2001` | 612 | R$ 5.000,00 |

**Fluxo de Teste Sugerido:**

```
1. Digite: Iniciar
2. Informe: 12345678901
3. Informe: 13/02/1995
4. Peça: Qual meu limite?
5. Solicite: Quero aumentar para 15000
6. Se negado: Fazer entrevista
7. Responda as 5 perguntas
8. Peça: Cotação do dólar
9. Digite: Finalizar
```

### Execução Local

```bash
# Crie ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou: venv\Scripts\activate  # Windows

# Instale dependências
pip install -r requirements.txt

# Configure variáveis
export OPENAI_API_KEY=sua_chave

# Execute backend (terminal 1)
python main.py

# Execute frontend (terminal 2)
streamlit run frontend/streamlit_frontend.py
```

---

## 📁 Estrutura do Código

```
desafioIA-t4h/
│
├── 📂 agents/                    # Camada de Agentes
│   ├── agents.py               # Definição dos 4 agentes + Team
│   ├── constants.py            # Constantes (tokens, configs)
│
├── 📂 tools/                    # Ferramentas dos Agentes
│   ├── tools_agents.py  # Factories de tools por sessão
│   ├── tools.py                # Lógica de negócio (validação, score)
│   └── __init__.py
│
├── 📂 services/                 # Serviços de Infraestrutura
│   ├── clientes.py             # CRUD de clientes (CSV)
│   ├── websocket_manager.py    # Gerenciador de conexões WS
│   └── __init__.py             # Helpers (normalização, limites)
│
├── 📂 routes/                   # Rotas da API
│   └── chat_rotas.py           # Endpoint WebSocket /chat/ws
│
├── 📂 middlewares/              # Middlewares FastAPI
│   └── login_conexao.py        # Logging de conexões
│
├── 📂 frontend/                 # Interface de Usuário
│   └── streamlit_frontend.py      # Chat com tema bancário
│
├── 📂 data/                     # Dados Persistidos
│   ├── clientes.csv            # Base de clientes
│   ├── score_credito_base.csv  # Faixas de score/limite
│   ├── solicitacoes_aumento_limite.csv      # Log de solicitações
│   └── agno_sessions.db        # Sessões do Agno (SQLite)
│
├── 📂 scripts/                  # Scripts Auxiliares
│   └── generate_csv.py          # Gera dados iniciais
│
├── streamlit_app.py             # 🆕 Entry point Streamlit Cloud
├── main.py                      # Entrypoint FastAPI
├── requirements.txt             # Dependências Python
├── .env                         # Exemplo de variáveis
└── README.md                    # Esta documentação
```

### Responsabilidades por Módulo

| Módulo | Responsabilidade |
|--------|------------------|
| `agents/` | Orquestração de agentes, instruções, roteamento |
| `tools/` | Lógica de negócio, validações, cálculos |
| `services/` | Acesso a dados, WebSocket, helpers |
| `routes/` | Endpoints HTTP/WebSocket |
| `frontend/` | Interface visual, tema, UX |
| `data/` | Persistência de estado e histórico |

## 👨‍💻 Autor

**Felipe Pedreira**
---

<div align="center">

**🏦 Banco Ágil**

</div>
