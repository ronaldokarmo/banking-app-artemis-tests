"""Login Tasks - ARTEMIS Natural Language Tasks para Login/Logout
================================================================

Tasks em linguagem natural pura (strings) para execução via ARTEMIS Flash/Pro.
Cada task é uma string que descreve o fluxo completo em termos de UI visível.

Uso:
    from tasks.login_tasks import LOGIN_VALIDO, LOGOUT, LOGIN_INVALIDO

    # ARTEMIS Flash (reativo, simples)
    result = mobile_run_task(task=LOGIN_VALIDO, mode="flash")

    # ARTEMIS Pro (planejado, verificado)
    result = mobile_run_task(task=LOGIN_VALIDO, mode="pro", verification_level="checkpoints")

Estrutura das tasks:
- Referenciam artemis_desc (descritores legíveis)
- Usam EXPECTED para mensagens esperadas
- Não contêm código - apenas descrição comportamental
"""

from config.test_data import EXPECTED
from screens.elements import artemis_desc

# =========================================================================
# TASK 1: LOGIN VÁLIDO (Happy Path)
# =========================================================================

LOGIN_VALIDO = f"""
OBJETIVO: Realizar login válido no BankingApp e chegar na tela Home.

CONTEXTO INICIAL: App instalado, na tela de login (MainSplitActivity, landscape).

PASSOS:
1. Aguardar a tela de login carregar completamente.
   - Verificar: "{artemis_desc.LOGIN_SCREEN}" visível
   - Verificar: Título "Bem-vindo" visível
   - Verificar: Campo CPF visível ({artemis_desc.CPF_FIELD})
   - Verificar: Campo Senha visível ({artemis_desc.PASSWORD_FIELD})
   - Verificar: Botão ENTRAR visível ({artemis_desc.ENTER_BUTTON})

2. Digitar CPF válido no campo CPF (painel esquerdo, topo).
   - CPF: "123.456.789-00" (formato com máscara)
   - Ação: Tocar no {artemis_desc.CPF_FIELD} e digitar
   - Verificar: CPF aparece formatado no campo

3. Digitar senha válida no campo Senha (painel esquerdo, abaixo do CPF).
   - Senha: "1234"
   - Ação: Tocar no {artemis_desc.PASSWORD_FIELD} e digitar
   - Verificar: Senha mascarada (●●●●)

4. Tocar no botão ENTRAR (painel direito, grande vertical).
   - Ação: Tocar no {artemis_desc.ENTER_BUTTON}
   - Aguardar: Transição para tela Home (HomeActivity)

5. Validar chegada na tela Home.
   - Verificar: Activity ".HomeActivity" no foreground
   - Verificar: Saldo visível ({artemis_desc.BALANCE_AMOUNT}) contendo "R$ 12.345,67"
   - Verificar: Botão toggle do saldo ({artemis_desc.BALANCE_TOGGLE}) visível
   - Verificar: Ícone logout (⏻) no CANTO SUPERIOR ESQUERDO do toolbar ({artemis_desc.LOGOUT_ICON})
   - Verificar: Bottom navigation com 4 abas ({artemis_desc.BOTTOM_NAV})

RESULTADO ESPERADO: Login realizado com sucesso, usuário na tela Home logado.
"""

LOGIN_VALIDO_MINIMAL = f"""
Login válido rápido:
1. Tela de login carregada (MainSplitActivity)
2. Digitar CPF "123.456.789-00" no {artemis_desc.CPF_FIELD}
3. Digitar senha "1234" no {artemis_desc.PASSWORD_FIELD}
4. Tocar {artemis_desc.ENTER_BUTTON}
5. Verificar HomeActivity com saldo "R$ 12.345,67" e logout no toolbar esquerdo
"""


# =========================================================================
# TASK 2: LOGOUT (Usuário logado → Tela de Login)
# =========================================================================

LOGOUT = f"""
OBJETIVO: Realizar logout da tela Home e voltar para tela de Login.

CONTEXTO INICIAL: Usuário logado na tela Home (HomeActivity, landscape).

PASSOS:
1. Validar estado inicial na Home.
   - Verificar: Activity ".HomeActivity"
   - Verificar: Saldo visível
   - Verificar: Ícone logout (⏻) no CANTO SUPERIOR ESQUERDO do toolbar ({artemis_desc.LOGOUT_ICON})

2. Tocar no ícone de logout (⏻) no toolbar ESQUERDO.
   - Ação: Tocar no {artemis_desc.LOGOUT_ICON}
   - Aguardar: Transição para tela de Login (MainSplitActivity)

3. Validar chegada na tela de Login (estado limpo pós-logout).
   - Verificar: Activity ".MainSplitActivity"
   - Verificar: Título "Bem-vindo" visível
   - Verificar: Campo CPF visível e LIMPO (sem texto pré-preenchido)
   - Verificar: Campo Senha visível e LIMPO
   - Verificar: Botão ENTRAR visível
   - Verificar: NÃO há toast de erro

RESULTADO ESPERADO: Logout realizado, usuário na tela de login com campos limpos.
"""

LOGOUT_MINIMAL = f"""
Logout:
1. Na Home (HomeActivity), tocar {artemis_desc.LOGOUT_ICON} (toolbar esquerdo)
2. Verificar MainSplitActivity carregada
3. Verificar campos CPF e Senha limpos
"""


# =========================================================================
# TASK 3: LOGIN INVÁLIDO (Credenciais erradas)
# =========================================================================

LOGIN_INVALIDO = f"""
OBJETIVO: Tentar login com credenciais inválidas e validar mensagem de erro.

CONTEXTO INICIAL: App na tela de login (MainSplitActivity).

CENÁRIOS DE DADOS (usar um por execução):
- CPF inválido: "111.111.111-11" + Senha: "1234"
- CPF válido: "123.456.789-00" + Senha inválida: "9999"
- CPF inválido: "999.999.999-99" + Senha inválida: "0000"
- CPF vazio + Senha: "1234"
- CPF: "123.456.789-00" + Senha vazia

PASSOS (para cada cenário):
1. Aguardar tela de login carregada.
   - Verificar: {artemis_desc.LOGIN_SCREEN} visível

2. Digitar CPF do cenário no {artemis_desc.CPF_FIELD}.
   - Se CPF vazio: pular este passo

3. Digitar Senha do cenário no {artemis_desc.PASSWORD_FIELD}.
   - Se Senha vazia: pular este passo

4. Tocar no {artemis_desc.ENTER_BUTTON}.

5. Validar erro de credenciais.
   - Aguardar: Toast com mensagem "{EXPECTED.error_toast}" aparecer
   - Verificar: Toast contém "CPF ou senha inválidos" (ou similar)
   - Verificar: Permanece na tela de login (MainSplitActivity)
   - Verificar: Campo Senha pode mostrar erro inline ("{EXPECTED.error_password_field}")

RESULTADO ESPERADO: Login falha com toast de erro, usuário permanece na tela de login.
"""

LOGIN_INVALIDO_CPF = f"""
Login inválido - CPF errado:
1. Tela login carregada
2. Digitar "111.111.111-11" no {artemis_desc.CPF_FIELD}
3. Digitar "1234" no {artemis_desc.PASSWORD_FIELD}
3. Tocar {artemis_desc.ENTER_BUTTON}
4. Verificar toast "{EXPECTED.error_toast}"
5. Verificar permanece em MainSplitActivity
"""

LOGIN_INVALIDO_SENHA = f"""
Login inválido - Senha errada:
1. Tela login carregada
2. Digitar "123.456.789-00" no {artemis_desc.CPF_FIELD}
3. Digitar "9999" no {artemis_desc.PASSWORD_FIELD}
4. Tocar {artemis_desc.ENTER_BUTTON}
5. Verificar toast "{EXPECTED.error_toast}"
6. Verificar erro inline no campo senha: "{EXPECTED.error_password_field}"
"""


# =========================================================================
# TASK 4: RELOGIN (Logout + Login válido em sequência)
# =========================================================================

RELOGIN = f"""
OBJETIVO: Fluxo completo: Login válido → Logout → Login válido novamente.

CONTEXTO INICIAL: App na tela de login (MainSplitActivity).

PASSOS:
--- PRIMEIRO LOGIN ---
1. Executar fluxo LOGIN_VALIDO (passos 1-5)
2. Confirmar: HomeActivity com saldo visível

--- LOGOUT ---
3. Executar fluxo LOGOUT (passos 1-3)
4. Confirmar: MainSplitActivity com campos limpos

--- SEGUNDO LOGIN ---
5. Digitar CPF "123.456.789-00" no {artemis_desc.CPF_FIELD}
6. Digitar senha "1234" no {artemis_desc.PASSWORD_FIELD}
7. Tocar {artemis_desc.ENTER_BUTTON}
8. Verificar: HomeActivity com saldo "R$ 12.345,67"
9. Verificar: Ícone logout (⏻) no toolbar esquerdo
10. Verificar: Bottom navigation presente

RESULTADO ESPERADO: Dois ciclos completos de login/logout funcionando corretamente.
"""

RELOGIN_MINIMAL = f"""
Relogin (login → logout → login):
1. Login válido: CPF "123.456.789-00" + senha "1234" → Home
2. Logout: tocar {artemis_desc.LOGOUT_ICON} → Login screen limpa
3. Login válido novamente: mesmo CPF/senha → Home com saldo
"""


# =========================================================================
# TASK 5: VALIDAÇÕES ESPECÍFICAS DE UI (para checkpoints Pro)
# =========================================================================

VALIDAR_TELA_LOGIN_CARREGADA = f"""
Checkpoint: Tela de login carregada corretamente.
Verificar:
- Activity: .MainSplitActivity
- Orientação: Landscape
- Elementos visíveis:
  * {artemis_desc.WELCOME_TEXT} com texto "Bem-vindo"
  * {artemis_desc.CPF_FIELD} (painel esquerdo, topo)
  * {artemis_desc.PASSWORD_FIELD} (painel esquerdo, centro)
  * {artemis_desc.ENTER_BUTTON} (painel direito, vertical)
  * {artemis_desc.PASSWORD_TOGGLE} (olho no campo senha)
"""

VALIDAR_TELA_HOME_CARREGADA = f"""
Checkpoint: Tela Home carregada corretamente após login.
Verificar:
- Activity: .HomeActivity
- Orientação: Landscape
- Elementos visíveis:
  * Saldo: {artemis_desc.BALANCE_AMOUNT} com valor "R$ 12.345,67"
  * Toggle saldo: {artemis_desc.BALANCE_TOGGLE}
  * Logout: {artemis_desc.LOGOUT_ICON} no CANTO SUPERIOR ESQUERDO toolbar
  * Ações rápidas: PIX, Transferência, Pagamentos, Investimentos
  * Bottom Nav: {artemis_desc.BOTTOM_NAV} com 4 abas (Início, Extrato, Cartões, Perfil)
"""

VALIDAR_CAMPOS_LIMPOS_POS_LOGOUT = f"""
Checkpoint: Campos limpos após logout.
Verificar:
- {artemis_desc.CPF_FIELD}: vazio ou placeholder "CPF / Nome de Usuário"
- {artemis_desc.PASSWORD_FIELD}: vazio ou placeholder "Senha"
- {artemis_desc.ENTER_BUTTON}: visível
- NENHUM toast de erro visível
"""

VALIDAR_BOTAO_ENTRAR_ESTADOS = f"""
Checkpoint: Estados do botão ENTRAR.
Cenário 1 - Campos vazios:
- {artemis_desc.ENTER_BUTTON} DESABILITADO (alpha reduzido, não clicável)

Cenário 2 - CPF preenchido, senha vazia:
- {artemis_desc.ENTER_BUTTON} DESABILITADO

Cenário 3 - CPF vazio, senha preenchida:
- {artemis_desc.ENTER_BUTTON} DESABILITADO

Cenário 4 - Ambos preenchidos:
- {artemis_desc.ENTER_BUTTON} HABILITADO (clicável)
"""

VALIDAR_TOGGLE_SENHA = f"""
Checkpoint: Toggle mostrar/ocultar senha.
1. Digitar "1234" no {artemis_desc.PASSWORD_FIELD}
2. Verificar: Texto mascarado (●●●●)
3. Tocar {artemis_desc.PASSWORD_TOGGLE}
4. Verificar: Texto visível "1234"
5. Tocar {artemis_desc.PASSWORD_TOGGLE} novamente
6. Verificar: Texto mascarado (●●●●)
"""

VALIDAR_TOGGLE_SALDO = f"""
Checkpoint: Toggle mostrar/ocultar saldo na Home.
1. Na Home, verificar saldo visível "R$ 12.345,67"
2. Tocar {artemis_desc.BALANCE_TOGGLE}
3. Verificar: Saldo mascarado (•••• ou ****)
4. Tocar {artemis_desc.BALANCE_TOGGLE} novamente
5. Verificar: Saldo visível "R$ 12.345,67"
"""

VALIDAR_BOTTOM_NAV_NAVEGACAO = f"""
Checkpoint: Navegação bottom nav funcional.
Para cada aba (Início, Extrato, Cartões, Perfil):
1. Tocar aba no {artemis_desc.BOTTOM_NAV}
2. Verificar: Aba fica selecionada (destacada)
3. Verificar: Conteúdo correspondente carrega
4. Voltar para Início
"""

VALIDAR_ORIENTACAO_LANDSCAPE = """
Checkpoint: App mantém orientação landscape em todas as telas.
Verificar em:
- Login (MainSplitActivity): Landscape
- Home (HomeActivity): Landscape
- Transições: Não rotaciona para portrait
"""


# =========================================================================
# REGISTRO DE TODAS AS TASKS (para descoberta dinâmica)
# =========================================================================

ALL_TASKS = {
    "login_valido": LOGIN_VALIDO,
    "login_valido_minimal": LOGIN_VALIDO_MINIMAL,
    "logout": LOGOUT,
    "logout_minimal": LOGOUT_MINIMAL,
    "login_invalido": LOGIN_INVALIDO,
    "login_invalido_cpf": LOGIN_INVALIDO_CPF,
    "login_invalido_senha": LOGIN_INVALIDO_SENHA,
    "relogin": RELOGIN,
    "relogin_minimal": RELOGIN_MINIMAL,
    # Checkpoints
    "validar_tela_login": VALIDAR_TELA_LOGIN_CARREGADA,
    "validar_tela_home": VALIDAR_TELA_HOME_CARREGADA,
    "validar_campos_limpos": VALIDAR_CAMPOS_LIMPOS_POS_LOGOUT,
    "validar_botao_entrar": VALIDAR_BOTAO_ENTRAR_ESTADOS,
    "validar_toggle_senha": VALIDAR_TOGGLE_SENHA,
    "validar_toggle_saldo": VALIDAR_TOGGLE_SALDO,
    "validar_bottom_nav": VALIDAR_BOTTOM_NAV_NAVEGACAO,
    "validar_orientacao": VALIDAR_ORIENTACAO_LANDSCAPE,
}

TASK_CATEGORIES = {
    "happy_path": ["login_valido", "logout", "relogin"],
    "negative": ["login_invalido", "login_invalido_cpf", "login_invalido_senha"],
    "checkpoints": [
        "validar_tela_login", "validar_tela_home", "validar_campos_limpos",
        "validar_botao_entrar", "validar_toggle_senha", "validar_toggle_saldo",
        "validar_bottom_nav", "validar_orientacao"
    ],
    "minimal": ["login_valido_minimal", "logout_minimal", "relogin_minimal"],
}


def get_task(name: str) -> str:
    """Retorna task por nome (KeyError se não existir)"""
    return ALL_TASKS[name]


def get_tasks_by_category(category: str) -> list:
    """Retorna lista de nomes de tasks por categoria"""
    return TASK_CATEGORIES.get(category, [])


def list_all_tasks() -> dict:
    """Retorna dict com todas as tasks disponíveis"""
    return {name: task[:100] + "..." for name, task in ALL_TASKS.items()}


# =========================================================================
# HELPER PARA COMPOSIÇÃO DINÂMICA (usado pelo task_builder.py)
# =========================================================================

class TaskTemplate:
    """Template para construir tasks dinamicamente"""

    @staticmethod
    def login(cpf: str = "123.456.789-00", password: str = "1234") -> str:
        """Gera task de login com credenciais customizadas"""
        return f"""
Login customizado:
1. Tela login carregada
2. Digitar "{cpf}" no {artemis_desc.CPF_FIELD}
3. Digitar "{password}" no {artemis_desc.PASSWORD_FIELD}
4. Tocar {artemis_desc.ENTER_BUTTON}
5. Verificar HomeActivity com saldo "{EXPECTED.balance_amount}"
"""

    @staticmethod
    def login_invalid(cpf: str, password: str, expected_error: str | None = None) -> str:
        """Gera task de login inválido com credenciais customizadas"""
        error = expected_error or EXPECTED.error_toast
        return f"""
Login inválido customizado:
1. Tela login carregada
2. Digitar "{cpf}" no {artemis_desc.CPF_FIELD}
3. Digitar "{password}" no {artemis_desc.PASSWORD_FIELD}
4. Tocar {artemis_desc.ENTER_BUTTON}
5. Verificar toast "{error}"
6. Verificar permanece em MainSplitActivity
"""

    @staticmethod
    def multi_login(logins: list[tuple[str, str]]) -> str:
        """Gera task de múltiplos logins sequenciais (para stress test)

        logins: lista de tuplas (cpf, password)
        """
        steps = ["Iniciar na tela de login"]
        for i, (cpf, pwd) in enumerate(logins, 1):
            steps.extend([
                f"{i*3-2}. Digitar \"{cpf}\" no {artemis_desc.CPF_FIELD}",
                f"{i*3-1}. Digitar \"{pwd}\" no {artemis_desc.PASSWORD_FIELD}",
                f"{i*3}. Tocar {artemis_desc.ENTER_BUTTON} e verificar Home",
                f"{i*3+1}. Logout: tocar {artemis_desc.LOGOUT_ICON} e verificar Login screen limpa",
            ])
        return "\n".join(steps)


# Exemplo de uso:
# task = TaskTemplate.login("999.999.999-99", "0000")
# task = TaskTemplate.login_invalid("111.111.111-11", "1234")
# task = TaskTemplate.multi_login([("123.456.789-00", "1234"), ("111.111.111-11", "1234")])
