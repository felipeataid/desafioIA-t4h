import os
import csv
import streamlit as st
import uuid
from websockets.sync.client import connect
from websockets.exceptions import ConnectionClosed

# --- Configuração da Página ---
NOME_BANCO = "Banco Ágil" 
COR_PRIMARIA = "#19375e"

st.set_page_config(
    page_title=f"{NOME_BANCO} - Internet Banking",
    page_icon="🏦",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# --- Funções de Dados ---
def ler_dados_clientes():
    """Lê o CSV e retorna uma lista de dicionários com os clientes."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    caminho_csv = os.path.join(base_dir, 'data', 'clientes.csv')
    clientes = []
    
    try:
        with open(caminho_csv, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader):
                if i >= 3: break
                clientes.append({
                    "nome": row.get('nome', 'Cliente'),
                    "cpf": row.get('cpf', 'N/A'),
                    "nasc": row.get('data_nascimento', 'N/A')
                })
    except Exception:
        return []
    
    return clientes

def formatar_tabela_boas_vindas(clientes):
    """Gera a string da tabela Markdown para a home."""
    if not clientes:
        return "| Erro | Não foi possível | carregar dados |"
    
    linhas = []
    for c in clientes:
        linhas.append(f"| {c['nome']} | `{c['cpf']}` | `{c['nasc']}` |")
    return "\n".join(linhas)

# --- CSS (Correção Visual Completa) ---
st.markdown(f"""
<style>
    /* 1. Configuração Global de Cores e Fontes */
    :root {{
        --primary-color: {COR_PRIMARIA};
        --background-color: #ffffff;
        --secondary-background-color: #f0f2f6;
        --text-color: #1e1e1e;
        --font: "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    }}
    
    /* Reset Geral */
    .stApp {{
        background-color: #FFFFFF !important;
        color: #1e1e1e !important;
        font-family: var(--font) !important;
    }}
    
    /* Esconde elementos padrão */
    #MainMenu, footer, header {{visibility: hidden;}}
    .stDeployButton {{display: none;}}

    /* 2. Estilização da Barra de Input (Modo Escuro na Digitação) */
    /* O container do fundo da barra */
    [data-testid="stBottom"] {{
        background-color: #0e1117 !important; /* Fundo escuro para a barra */
        border-top: 1px solid #303030;
        padding-bottom: 1rem;
    }}
    
    /* A caixa de texto em si */
    [data-testid="stChatInput"] {{
        border-radius: 20px !important;
        border: 1px solid #4a4a4a !important;
        background-color: #1e1e1e !important; /* Fundo um pouco mais claro que a barra */
        box-shadow: 0px 2px 5px rgba(0,0,0,0.2);
    }}
    
    /* O texto que você digita */
    [data-testid="stChatInput"] textarea {{
        color: #FFFFFF !important; /* LETRA BRANCA */
        caret-color: #FFFFFF !important; /* CURSOR BRANCO */
        font-size: 1rem !important;
    }}

    /* O texto de placeholder ("Digite sua mensagem...") */
    [data-testid="stChatInput"] textarea::placeholder {{
        color: #cccccc !important; /* Cinza claro */
        opacity: 1; /* Garante que a cor seja aplicada */
    }}

    /* 3. Estilo da Tabela e Códigos (Modo Claro) */
    code {{
        background-color: #e8f0fe !important;
        color: {COR_PRIMARIA} !important;
        font-weight: 600 !important;
        border: 1px solid #d0d7de !important;
        border-radius: 4px;
        font-size: 0.9rem !important;
        padding: 2px 4px !important;
    }}
    
    th, td {{
        border-bottom: 1px solid #d0d7de !important;
        font-size: 0.95rem !important;
        padding: 12px !important;
    }}
    
    th {{
        background-color: #f1f3f4 !important;
        color: #1e1e1e !important;
        font-weight: 700 !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}

    /* 4. Header Personalizado */
    .bank-header {{
        text-align: center;
        padding: 1rem 0 3rem 0;
        margin-bottom: 2rem;
    }}
    
    .bank-logo {{
        font-size: 3.5rem;
        margin-bottom: 0.5rem;
        display: inline-block;
        filter: drop-shadow(0 2px 4px rgba(0,0,0,0.1));
    }}
    
    .bank-name {{
        font-size: 2.5rem;
        font-weight: 800;
        color: {COR_PRIMARIA} !important;
        margin: 0;
        letter-spacing: -0.5px;
    }}
    
    .bank-tagline {{
        font-size: 1.1rem;
        color: #555 !important;
        margin-top: 0.5rem;
        font-weight: 500;
    }}
    
    /* 5. Mensagens do Chat (Modo Claro - O "Inverso") */
    .stChatMessage {{
        background: transparent !important;
        border: none !important;
    }}
    
    /* Balão do Usuário */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {{
        background-color: #f1f3f4 !important; /* Fundo Cinza Claro */
        border-radius: 18px;
        border-top-right-radius: 4px;
        padding: 15px !important;
        margin-bottom: 10px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
        max-width: 85%;
        margin-left: auto; /* Alinha à direita */
    }}
    
    /* Balão do Banco */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {{
        background-color: #ffffff !important; /* Fundo Branco */
        border-radius: 18px;
        border-top-left-radius: 4px;
        padding: 15px !important;
        margin-bottom: 10px;
        border: 1px solid #e0e0e0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        max-width: 85%;
    }}
    
    /* Texto das mensagens */
    [data-testid="stChatMessage"] p, 
    [data-testid="stChatMessage"] li,
    [data-testid="stChatMessage"] div {{
        color: #1e1e1e !important; /* LETRA ESCURA */
        font-size: 1rem !important;
        line-height: 1.5;
    }}

    /* Sidebar */
    [data-testid="stSidebar"] {{
        background-color: #f8f9fa !important;
        border-right: 1px solid #e0e0e0;
    }}
    
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {{
        color: {COR_PRIMARIA} !important;
    }}
    
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] span {{
        color: #333 !important;
        font-size: 0.95rem !important;
    }}

    /* Botões */
    .stButton > button {{
        background-color: {COR_PRIMARIA} !important;
        color: white !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        height: 3rem;
        border: none !important;
        transition: all 0.2s;
    }}

    .stButton > button:hover {{
        background-color: #152a45 !important; /* Um pouco mais escuro no hover */
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }}
    
</style>
""", unsafe_allow_html=True)

# --- Configurações ---
BACKEND_WS_BASE = os.getenv("BACKEND_WS_URL", "ws://localhost:8000/chat/ws").rstrip("/")
STREAM_END_TOKEN = os.getenv("STREAM_END_TOKEN", "__STREAM_END__")

# Carrega clientes
lista_clientes = ler_dados_clientes()

WELCOME_MESSAGE = f"""Seja bem-vindo ao **{NOME_BANCO}**! 

---

**Clientes para teste (Dados reais do CSV):**

| Nome | CPF | Nascimento |
|------|-----|------------|
{formatar_tabela_boas_vindas(lista_clientes)}

---

*Diga como podemos te ajudar hoje.*

*Digite **Finalizar** a qualquer momento para encerrar.*"""

SESSION_START_INFO = """✅ **Sessão iniciada!** Aguarde a resposta do atendente..."""

END_MESSAGE = f"""Atendimento encerrado. Obrigado por utilizar o **{NOME_BANCO}**!

Digite **Iniciar** para um novo atendimento."""


# --- Estado da Sessão ---
def init_session():
    defaults = {
        "client_id": str(uuid.uuid4()),
        "messages": [],
        "ws": None,
        "connected": False,
        "welcome_sent": False,
        "session_active": False
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

def close_connection():
    if st.session_state.get("ws"):
        try: st.session_state.ws.close()
        except: pass
    st.session_state.ws = None
    st.session_state.connected = False

def end_session():
    close_connection()
    st.session_state.session_active = False

def reset_all():
    close_connection()
    st.session_state.messages = []
    st.session_state.client_id = str(uuid.uuid4())
    st.session_state.ws = None
    st.session_state.connected = False
    st.session_state.welcome_sent = False
    st.session_state.session_active = False

# --- WebSocket ---
def get_connection(client_id: str):
    if st.session_state.ws: return st.session_state.ws
    try:
        ws = connect(f"{BACKEND_WS_BASE}/{client_id}", open_timeout=15)
        st.session_state.ws = ws
        st.session_state.connected = True
        return ws
    except:
        st.session_state.connected = False
        return None

def send_message(message: str, client_id: str) -> str:
    ws = get_connection(client_id)
    if not ws: return "Não foi possível conectar ao servidor."
    try:
        ws.send(message)
        chunks = []
        while True:
            data = ws.recv()
            if data == STREAM_END_TOKEN: break
            if data and data.strip(): chunks.append(data)
        return "".join(chunks) if chunks else "Sem resposta do servidor."
    except ConnectionClosed:
        st.session_state.ws = None
        st.session_state.connected = False
        return "Conexão perdida. Tente novamente."
    except Exception as e:
        st.session_state.ws = None
        st.session_state.connected = False
        return f"Erro: {str(e)}"

# --- Inicialização ---
init_session()

# --- Header Visual ---
st.markdown(f"""
<div class="bank-header">
    <div class="bank-logo">🏦</div>
    <h1 class="bank-name">{NOME_BANCO}</h1>
    <p class="bank-tagline">Atendimento Bancário Inteligente</p>
    <div class="session-id" style="color: #888; font-size: 0.7rem; margin-top: 1rem;">ID: {st.session_state.client_id}</div>
</div>
""", unsafe_allow_html=True)

# --- Sidebar ---
with st.sidebar:
    st.markdown("### Controles")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Limpar"):
            reset_all()
            st.rerun()
    with col2:
        if st.button("🔌 Reconectar"):
            close_connection()
            st.rerun()
    
    st.divider()
    status = "🟢 Ativo" if st.session_state.session_active else "⚪ Aguardando"
    st.markdown(f"**Status:** {status}")
    st.divider()
    
    st.markdown("### Clientes Teste")
    if lista_clientes:
        for cliente in lista_clientes:
            with st.expander(cliente['nome']):
                st.code(f"{cliente['cpf']}\n{cliente['nasc']}")
    else:
        st.warning("Nenhum cliente carregado.")

# --- Boas-Vindas ---
if not st.session_state.welcome_sent and not st.session_state.messages:
    st.session_state.messages.append({"role": "assistant", "content": WELCOME_MESSAGE})
    st.session_state.welcome_sent = True

# --- Renderização do Histórico ---
for msg in st.session_state.messages:
    avatar = "👤" if msg["role"] == "user" else "🏦"
    
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# --- Input do Usuário ---
if prompt := st.chat_input("Digite sua mensagem..."):
    # 1. Comandos de Sistema
    if prompt.strip().lower() in ["iniciar", "inicio", "começar", "start", "olá", "ola", "oi"]:
        st.session_state.messages.append({"role": "user", "content": prompt})
        reset_all()
        st.session_state.session_active = True
        
        st.session_state.messages.append({"role": "assistant", "content": SESSION_START_INFO})
        
        # Acorda o agente
        response = send_message("Iniciar", st.session_state.client_id)
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.rerun()
    
    elif prompt.strip().lower() in ["finalizar", "encerrar", "sair", "fim"]:
        st.session_state.messages.append({"role": "user", "content": prompt})
        end_session()
        st.session_state.messages.append({"role": "assistant", "content": END_MESSAGE})
        st.rerun()
    
    # 2. Mensagem Normal
    else:
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        if not st.session_state.session_active:
            response = "Por favor, digite **Iniciar** para começar o atendimento."
            st.session_state.messages.append({"role": "assistant", "content": response})
        else:
            with st.spinner("Processando..."):
                response = send_message(prompt, st.session_state.client_id)
            
            st.session_state.messages.append({"role": "assistant", "content": response})
        
        st.rerun()