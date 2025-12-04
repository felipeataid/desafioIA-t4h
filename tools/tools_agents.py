# Tools para os Agentes do Banco Ágil

from typing import Dict
from tools import tools

MAX_AUTH_ATTEMPTS = 3 # Define o número máximo de tentativas de autenticação

session_states: Dict[str, Dict] = {} # Dicionário global para armazenar o estado da sessão de cada cliente


# Retorna ou inicializa o estado da sessão.
def get_session_state(session_id: str) -> Dict:
    """Retorna ou inicializa o estado da sessão."""
    # Se o ID da sessão não existir, cria o estado inicial.
    if session_id not in session_states:
        session_states[session_id] = {
            "tentativas_auth": 0,       # Contador de falhas de autenticação
            "bloqueado": False,         # Flag para bloqueio de segurança
            "autenticado": False,       # Status de autenticação
            "cpf": None,                # CPF do cliente autenticado
            "nome": None,               # Nome do cliente
            "score_credito": None,      # Score de crédito atual
            "limite_atual": None,       # Limite de crédito atual
            "cpf_pendente": None,       # Armazena CPF temporariamente
            "data_nascimento_pendente": None, # Armazena Data de Nasc. temporariamente
        }
    return session_states[session_id]

# Remove o estado da sessão.
def limpar_estado_sessao(session_id: str) -> None:
    """Remove o estado da sessão."""
    if session_id in session_states:
        del session_states[session_id]


# Retorna o CPF do cliente autenticado na sessão.
def obter_cpf_autenticado(session_id: str) -> str | None:
    """
    Retorna o CPF do cliente autenticado na sessão.
    Usado para identificar o user_id na memória do Agno.
    
    Returns:
        CPF do cliente se autenticado, None caso contrário.
    """
    state = get_session_state(session_id)
    # Verifica se a sessão está autenticada e se o CPF está preenchido.
    if state.get("autenticado") and state.get("cpf"):
        return state["cpf"]
    return None


# FERRAMENTAS DE TRIAGEM (AUTENTICAÇÃO)
# Cria ferramenta para registrar CPF na sessão.
def criar_ferramenta_registrar_cpf(session_id: str):
    # Usada quando cliente informa apenas o CPF.

    def registrar_cpf(cpf: str) -> str:
        """
        Registra o CPF do cliente na sessão atual.
        
        Use quando o cliente informar APENAS o CPF (sem data de nascimento).
        O CPF ficará salvo na sessão até que a data de nascimento seja informada.
        """
        state = get_session_state(session_id)
        
        if state["bloqueado"]:
            return "STATUS: BLOQUEADO. Acesso bloqueado por segurança."
        
        if state["autenticado"]:
            return f"STATUS: JA_AUTENTICADO. Cliente {state['nome']} já identificado."
        
        # Limpa CPF, mantendo apenas dígitos
        cpf_limpo = ''.join(filter(str.isdigit, cpf))
        state["cpf_pendente"] = cpf_limpo
        
        # Se a data de nascimento já estava pendente, tenta autenticar
        if state["data_nascimento_pendente"]:
            resultado = tools.valida_cpf_nascimento(cpf_limpo, state["data_nascimento_pendente"])
            if resultado["status"] == "ok":
                # Autenticação bem-sucedida
                state["autenticado"] = True
                state["cpf"] = cpf_limpo
                state["nome"] = resultado.get("nome", "Cliente")
                state["score_credito"] = resultado.get("score_credito")
                state["cpf_pendente"] = None
                state["data_nascimento_pendente"] = None
                return f"STATUS: SUCESSO. Cliente {state['nome']} autenticado. Score: {state['score_credito']}. Perguntar como pode ajudar."
        
        # Se falta a data, solicita
        return "STATUS: CPF_REGISTRADO. CPF salvo. Solicitar data de nascimento no formato DD/MM/AAAA."
    
    return registrar_cpf

# Cria ferramenta para registrar data de nascimento e tentar autenticação.
def criar_ferramenta_registrar_data_nascimento(session_id: str):
    # Usada quando cliente informa a data de nascimento.
    
    def registrar_data_nascimento(data_nascimento: str) -> str:
        """
        Registra a data de nascimento e tenta autenticar se já tiver CPF.
        
        Use quando o cliente informar a data de nascimento.
        Se o CPF já foi registrado anteriormente, a autenticação será feita automaticamente.
        """
        state = get_session_state(session_id)
        
        if state["bloqueado"]:
            return "STATUS: BLOQUEADO. Acesso bloqueado por segurança."
        
        if state["autenticado"]:
            return f"STATUS: JA_AUTENTICADO. Cliente {state['nome']} já identificado."
        
        state["data_nascimento_pendente"] = data_nascimento # Armazena a data pendente
        
        # Se o CPF já foi informado, tenta autenticar
        if state["cpf_pendente"]:
            resultado = tools.valida_cpf_nascimento(state["cpf_pendente"], data_nascimento)
            
            if resultado["status"] == "ok":
                # Autenticação bem-sucedida
                state["autenticado"] = True
                state["cpf"] = state["cpf_pendente"]
                state["nome"] = resultado.get("nome", "Cliente")
                state["score_credito"] = resultado.get("score_credito")
                state["cpf_pendente"] = None
                state["data_nascimento_pendente"] = None
                return f"STATUS: SUCESSO. Cliente {state['nome']} autenticado. Score: {state['score_credito']}. Perguntar como pode ajudar."
            
            # Falha na autenticação - incrementa tentativas
            state["tentativas_auth"] += 1
            tentativas_restantes = MAX_AUTH_ATTEMPTS - state["tentativas_auth"]
            
            state["cpf_pendente"] = None
            state["data_nascimento_pendente"] = None
            
            # Checa se esgotou as tentativas
            if tentativas_restantes <= 0:
                state["bloqueado"] = True
                return "STATUS: BLOQUEADO. Tentativas esgotadas. Orientar cliente a contatar Central 0800-123-4567."
            
            return f"STATUS: DADOS_INVALIDOS. Tentativas restantes: {tentativas_restantes}. Solicitar novamente CPF e data de nascimento."
        
        # Se falta o CPF, solicita
        return "STATUS: DATA_REGISTRADA. Data salva. Solicitar CPF com 11 dígitos."
    
    return registrar_data_nascimento

# Cria ferramenta de autenticação com controle de tentativas por sessão.
def criar_ferramenta_autenticacao(session_id: str):
    # Usada pelo Agente de Triagem.
    
    def autenticar_cliente(cpf: str, data_nascimento: str) -> str:
        """
        Autentica o cliente usando CPF e data de nascimento.
        
        Esta ferramenta valida as credenciais do cliente no sistema.
        Permite até 3 tentativas antes de bloquear o acesso por segurança.
        """
        state = get_session_state(session_id)
        
        if state["bloqueado"]:
            # Cliente bloqueado por tentativas esgotadas
            return "STATUS: BLOQUEADO. Acesso bloqueado por segurança. Orientar cliente a contatar Central 0800-123-4567."
        
        if state["autenticado"]:
            # Cliente já está autenticado
            return f"STATUS: JA_AUTENTICADO. Cliente {state['nome']} já identificado."
        
        # Tenta validar os dados no sistema
        resultado = tools.valida_cpf_nascimento(cpf, data_nascimento)
        
        if resultado["status"] == "ok":
            # Sucesso na autenticação
            state["autenticado"] = True
            state["cpf"] = cpf
            state["nome"] = resultado.get("nome", "Cliente")
            state["score_credito"] = resultado.get("score_credito")
            state["tentativas_auth"] = 0 # Reseta o contador
            return f"STATUS: SUCESSO. Cliente {state['nome']} autenticado. Score: {state['score_credito']}. Perguntar como pode ajudar."
        
        # Falha na autenticação - incrementa tentativas
        state["tentativas_auth"] += 1
        tentativas_restantes = MAX_AUTH_ATTEMPTS - state["tentativas_auth"]
        
        # Checa se esgotou as tentativas (<= 0)
        if tentativas_restantes <= 0:
            state["bloqueado"] = True
            return "STATUS: BLOQUEADO. Tentativas esgotadas. Orientar cliente a contatar Central 0800-123-4567."
        
        return f"STATUS: DADOS_INVALIDOS. Tentativas restantes: {tentativas_restantes}. Solicitar novamente CPF e data de nascimento."
    
    return autenticar_cliente

# Cria ferramenta para verificar se cliente está autenticado.
def criar_ferramenta_verificar_auth(session_id: str):
    # Usada por todos os agentes para validar sessão.
    
    def verificar_autenticacao() -> str:
        """
        Verifica se o cliente está autenticado na sessão atual.
        
        Use esta ferramenta ANTES de qualquer operação que requer autenticação.
        Retorna informações do cliente se autenticado.
        
        Retorna:
        String com o status da autenticação:
          - AUTENTICADO: Inclui nome, CPF e score do cliente
          - NAO_AUTENTICADO: Cliente precisa se identificar
          - BLOQUEADO: Acesso bloqueado, orientar contato com central
        """
        state = get_session_state(session_id)
        
        if state["bloqueado"]:
            # Acesso bloqueado por segurança
            return "STATUS: BLOQUEADO. Central: 0800-123-4567."
        
        if state["autenticado"]:
            # Retorna dados do cliente autenticado
            return f"STATUS: AUTENTICADO. Nome: {state['nome']}. CPF: {state['cpf']}. Score: {state['score_credito']}."
        
        # Cliente não autenticado
        return "STATUS: NAO_AUTENTICADO. Solicitar CPF e data de nascimento."
    
    return verificar_autenticacao

# Função auxiliar para formatar valores em Reais (BRL)
def _formatar_rs(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

# FERRAMENTAS DE CRÉDITO (LIMITE)
# Cria ferramenta de consulta de limite vinculada à sessão.
def criar_ferramenta_consultar_limite(session_id: str):
    # Usada pelo Agente de Crédito.
    
    def consultar_limite_credito() -> str:
        """
        Consulta o limite de crédito atual do cliente.
        
        O cliente DEVE estar autenticado para usar esta função.
        Retorna o limite formatado em reais brasileiros.
        """
        state = get_session_state(session_id)
        
        if not state["autenticado"]:
            # Exige autenticação para prosseguir
            return "RESULTADO: NAO_AUTENTICADO. Por favor, identifique-se primeiro com CPF e data de nascimento."
        
        # Chama a função de negócio para buscar o limite
        resultado = tools.consultando_limite(state["cpf"])
        
        if resultado["status"] == "ok":
            limite = resultado.get("limite_atual", 0)
            state["limite_atual"] = limite
            valor_formatado = _formatar_rs(limite)
            # Retorna o limite formatado
            return f"RESULTADO: SUCESSO. O limite de crédito atual do cliente é {valor_formatado}."
        
        return "RESULTADO: ERRO. Não foi possível consultar o limite. Por favor, tente novamente."
    
    return consultar_limite_credito

# Cria ferramenta de solicitação de limite vinculada à sessão.
def criar_ferramenta_solicitar_limite(session_id: str):
    # Usada pelo Agente de Crédito.
    
    def solicitar_aumento_limite(novo_limite: float) -> str:
        """
        Solicita aumento do limite de crédito para o valor especificado.
        
        O cliente DEVE estar autenticado para usar esta função.
        A aprovação depende do score de crédito do cliente.
        """
        state = get_session_state(session_id)
        
        if not state["autenticado"]:
            # Exige autenticação para prosseguir
            return "RESULTADO: NAO_AUTENTICADO. Por favor, identifique-se primeiro com CPF e data de nascimento."
        
        # Chama a função de negócio para processar a solicitação
        resultado = tools.solicitacao_de_limite(state["cpf"], novo_limite)
        
        if resultado["status"] == "ok":
            # Atualiza o limite na sessão se aprovado
            state["limite_atual"] = resultado.get("novo_limite", novo_limite)
            valor_formatado = _formatar_rs(novo_limite)
            return f"RESULTADO: APROVADO. O novo limite de {valor_formatado} foi aprovado com sucesso."
        
        # Lógica para pedido negado
        limite_maximo = resultado.get("limite_maximo_permitido", 0)
        valor_solicitado = _formatar_rs(novo_limite)
        valor_maximo = _formatar_rs(limite_maximo)
        return f"RESULTADO: NEGADO. O limite de {valor_solicitado} não pôde ser aprovado. O valor máximo disponível para seu perfil é {valor_maximo}. Sugestão: realize uma entrevista de crédito para aumentar seu score."
    
    return solicitar_aumento_limite

# FERRAMENTAS DE ENTREVISTA DE CRÉDITO (SCORE)
# Cria ferramenta de atualização de score após entrevista.
def criar_ferramenta_entrevista_credito(session_id: str):
    # Usada pelo Agente de Entrevista de Crédito.
    
    def atualizar_score_apos_entrevista(
        renda_mensal: float,
        tipo_emprego: str,
        despesas_mensais: float,
        numero_dependentes: int,
        possui_dividas: str
    ) -> str:
        """
        Atualiza o score de crédito do cliente após coletar informações financeiras.
        
        Use esta função APENAS após coletar TODAS as 5 informações necessárias
        do cliente durante a entrevista de crédito.
        """
        state = get_session_state(session_id)
        
        if not state["autenticado"]:
            # Exige autenticação para atualizar o score
            return "STATUS: NAO_AUTENTICADO. Autenticação necessária."
        
        # Chama a função de negócio para calcular e atualizar o score
        resultado = tools.atualizar_score_cliente(
            cpf=state["cpf"],
            renda=renda_mensal,
            tipo_emprego=tipo_emprego,
            despesas_mensais=despesas_mensais,
            dependentes=numero_dependentes,
            tem_dividas=possui_dividas
        )
        
        if resultado["status"] == "ok":
            # Atualiza o novo score na sessão
            novo_score = resultado.get("novo_score", 0)
            state["score_credito"] = novo_score
            return f"STATUS: SUCESSO. Novo score: {novo_score} pontos. Cliente apto a solicitar novo limite."
        
        mensagem_erro = resultado.get('mensagem', 'Erro no processamento.')
        return f"STATUS: ERRO. Motivo: {mensagem_erro}"
    
    return atualizar_score_apos_entrevista

# EXPORTAÇÃO DAS FERRAMENTAS
# Lista de funções a serem exportadas pelo módulo
__all__ = [
    "get_session_state",
    "limpar_estado_sessao",
    "session_states",
    "MAX_AUTH_ATTEMPTS",
    "criar_ferramenta_autenticacao",
    "criar_ferramenta_verificar_auth",
    "criar_ferramenta_consultar_limite",
    "criar_ferramenta_solicitar_limite",
    "criar_ferramenta_entrevista_credito",
]