"""Element Locators Centralizados - Single Source of Truth para Seletores
========================================================================

Este módulo centraliza TODOS os seletores (locators) dos elementos da UI.
Mudança no app = mudar APENAS aqui, não caçar em dezenas de testes.

Princípios:
- Resource IDs do app (estáveis, não mudam com layout)
- Content descriptions para acessibilidade
- Text seletors como fallback
- Coordenadas relativas como último recurso (fallback)
- Agrupados por tela/funcionalidade
- Type hints para IDE autocomplete
"""

from dataclasses import dataclass

from config.settings import app

# =============================================================================
# SELETORES POR TELA - Usando resource-id do app (MAIS ESTÁVEL)
# =============================================================================

@dataclass(frozen=True)
class LoginSelectors:
    """Seletores da tela de Login (MainSplitActivity)

    Layout: Horizontal split
    - Lado ESQUERDO: Campos de entrada (CPF topo, Senha abaixo)
    - Lado DIREITO: Botão ENTRAR grande vertical
    """
    pkg = app.package

    # --- Campos de Entrada (Painel Esquerdo) - Usando texto/hint como primário (resource-ids não existem no emulador) ---
    cpf_field: str = "text=CPF / Nome de Usuário"
    """EditText: CPF / Nome de Usuário (hint)"""

    password_field: str = "text=Senha"
    """EditText: Senha (hint), com ícone de olho para toggle"""

    password_toggle: str = f"{pkg}:id/ivPasswordToggle"
    """ImageButton: Ícone olho mostrar/ocultar senha"""

    password_layout: str = f"{pkg}:id/tilPassword"
    """TextInputLayout: Container do campo senha (para error state)"""

    password_error: str = f"{pkg}:id/textinput_error"
    """TextView: Texto de erro 'Senha incorreta'"""

    # --- Botão de Ação (Painel Direito) ---
    enter_button: str = "text=ENTRAR"
    """Button: ENTRAR (grande, vertical, azul marinho #001F3F)"""

    # --- Textos Informativos ---
    welcome_title: str = "text=Bem-vindo ao Banco Horizonte"
    """TextView: 'Bem-vindo ao Banco Horizonte'"""

    welcome_subtitle: str = f"{pkg}:id/tvWelcomeSubtitle"
    """TextView: Texto secundário de boas-vindas"""

    # --- Seletores Alternativos (fallback por resource-id, se existirem) ---
    cpf_by_resource: str = f"{pkg}:id/etCpf"
    password_by_resource: str = f"{pkg}:id/etPassword"
    enter_by_resource: str = f"{pkg}:id/btnLogin"
    welcome_by_resource: str = f"{pkg}:id/tvWelcomeTitle"

    # --- Coordenadas Relativas (FALLBACK - % da tela landscape 1920x1080) ---
    cpf_field_rel: tuple[float, float] = (0.15, 0.35)
    password_field_rel: tuple[float, float] = (0.15, 0.55)
    enter_button_rel: tuple[float, float] = (0.75, 0.50)


@dataclass(frozen=True)
class HomeSelectors:
    """Seletores da tela Home / Dashboard (HomeActivity)

    Layout: Landscape com painel direito scrollável
    - Toolbar topo com logout (navigationIcon) à esquerda
    - Card 'Conta Corrente' com saldo e toggle visibilidade
    - Grid 2x2 ações rápidas
    - Cards laterais: Cartão Crédito + Investimentos
    - Lista 'Últimas Movimentações'
    - Bottom Navigation fixa
    """
    pkg = app.package

    # --- Toolbar / Header ---
    logout_button: str = f"{pkg}:id/btnLogout"
    """TextView: Botão 'Sair' no toolbar (canto superior direito)"""

    toolbar_title: str = f"{pkg}:id/tvToolbarTitle"
    """TextView: Título do toolbar 'Banco Horizonte' (por resource-id - mais estável)"""

    # Fallback por texto se resource-id não funcionar
    toolbar_title_by_text: str = "text=Banco Horizonte"

    # --- Card Conta Corrente (Principal) ---
    balance_label: str = f"{pkg}:id/tvBalanceLabel"
    """TextView: 'Saldo em Conta Corrente'"""

    balance_amount: str = f"{pkg}:id/tvBalanceAmount"
    """TextView: Valor do saldo (ex: 'R$ 12.345,67')"""

    balance_toggle: str = f"{pkg}:id/btnToggleBalance"
    """ImageView: Ícone olho mostrar/ocultar saldo"""

    balance_card: str = f"{pkg}:id/cvBalance"
    """CardView: Container do card Conta Corrente"""

    # --- Ações Rápidas (Bottom Navigation - 5 abas) ---
    # As "ações rápidas" principais são as abas do bottom nav
    quick_actions_grid: str = f"{pkg}:id/bottomNav"
    """FrameLayout: Container da navegação inferior (ações rápidas principais)"""

    # --- Cards Laterais ---
    credit_card_card: str = f"{pkg}:id/cvBalance"
    """CardView: Mesmo container do saldo (layout compartilhado)"""

    investments_card: str = "text=Investimentos"
    """Card Investimentos (por texto)"""

    # --- Últimas Movimentações ---
    transactions_label: str = "text=Últimas Movimentações"
    """TextView: 'Últimas Movimentações'"""

    transactions_list: str = f"{pkg}:id/rvTransactions"
    """RecyclerView: Lista de transações"""

    transaction_item: str = f"{pkg}:id/itemTransaction"
    """ViewHolder: Item individual da lista"""

    # --- Bottom Navigation (Fixa no painel direito) ---
    nav_inicio: str = f"{pkg}:id/nav_home"
    """NavigationItem: Início (ícone casa)"""

    nav_pix: str = f"{pkg}:id/nav_pix"
    """NavigationItem: Pix (ícone QR/code)"""

    nav_cartoes: str = f"{pkg}:id/nav_cards"
    """NavigationItem: Cartões (ícone cartão)"""

    nav_investir: str = f"{pkg}:id/nav_invest"
    """NavigationItem: Investir (ícone gráfico)"""

    nav_emprestimos: str = f"{pkg}:id/nav_loans"
    """NavigationItem: Empréstimos (ícone dinheiro)"""

    bottom_navigation: str = f"{pkg}:id/bottomNav"
    """FrameLayout: Container da navegação inferior"""

    # --- Fallback seletores por texto (para quando resource-id não funciona) ---
    nav_pix_by_text: str = "text=Pix"
    nav_cartoes_by_text: str = "text=Cartões"
    nav_investir_by_text: str = "text=Investir"
    nav_emprestimos_by_text: str = "text=Empréstimos"
    nav_inicio_by_text: str = "text=Início"

    # --- Seletores Alternativos (fallback) ---
    logout_by_unicode: str = "⏻"
    balance_by_text: str = "R$"
    transactions_by_text: str = "Últimas Movimentações"

    # --- Coordenadas Relativas (FALLBACK) ---
    logout_button_rel: tuple[float, float] = (0.05, 0.05)
    balance_amount_rel: tuple[float, float] = (0.30, 0.25)
    balance_toggle_rel: tuple[float, float] = (0.55, 0.25)


@dataclass(frozen=True)
class CommonSelectors:
    """Seletores comuns/reutilizáveis entre telas"""

    # Toast messages
    toast_message: str = "android.widget.Toast"

    # Dialogs
    alert_dialog: str = "android.app.AlertDialog"
    dialog_message: str = "android:id/message"
    dialog_button_positive: str = "android:id/button1"
    dialog_button_negative: str = "android:id/button2"

    # Keyboard
    keyboard_view: str = "android.inputmethodservice.KeyboardView"

    # Progress/Loading
    progress_bar: str = "android.widget.ProgressBar"
    progress_circular: str = f"{app.package}:id/progressCircular"

    # Swipe Refresh
    swipe_refresh: str = f"{app.package}:id/swipeRefresh"

    # Error states genéricos
    error_text: str = f"{app.package}:id/textinput_error"
    error_icon: str = f"{app.package}:id/textinput_error_icon"
    helper_text: str = f"{app.package}:id/textinput_helper_text"


@dataclass(frozen=True)
class ARTEMISDescriptors:
    """Descritores em linguagem natural para ARTEMIS (tasks)

    Usados nas tasks descritivas (strings) para o ARTEMIS entender.
    Diferente dos seletores técnicos acima - estes são para LLM.
    """

    # Login Screen
    LOGIN_SCREEN = "tela de login horizontal com campos à esquerda e botão à direita"
    CPF_FIELD = "primeiro campo de texto no painel esquerdo, hint 'CPF / Nome de Usuário'"
    PASSWORD_FIELD = "segundo campo de texto no painel esquerdo, hint 'Senha', ícone de cadeado"
    PASSWORD_TOGGLE = "ícone de olho no campo senha para mostrar/ocultar"
    ENTER_BUTTON = "botão ENTRAR grande vertical no painel direito, cor azul marinho"
    WELCOME_TEXT = "texto 'Bem-vindo ao Banco Horizonte' no topo esquerdo"

    # Home Screen
    HOME_SCREEN = "HomeActivity em landscape com dashboard no painel direito"
    BALANCE_CARD = "card 'Conta Corrente' com saldo visível"
    BALANCE_AMOUNT = "valor do saldo formatado como moeda brasileira"
    BALANCE_TOGGLE = "ícone de olho ao lado do saldo para mostrar/ocultar"
    LOGOUT_ICON = "ícone power off (⏻) no CANTO SUPERIOR ESQUERDO do toolbar (navigationIcon)"
    QUICK_ACTIONS = "grid 2x2 com botões: PIX, Pagar, Transferir, Cartões"
    BOTTOM_NAV = "barra inferior com: Início, Pix, Cartões, Investir, Menu"
    TRANSACTIONS = "lista 'Últimas Movimentações' com transações"
    CREDIT_CARD = "card 'Cartão de Crédito'"
    INVESTMENTS = "card 'Investimentos'"

    # Transições
    LOGIN_TRANSITION = "animação de transição para HomeActivity (~1-2s)"
    LOGOUT_TRANSITION = "retorno à tela de login com campos limpos"

    # Erros
    ERROR_TOAST = "toast 'CPF ou senha inválidos. Use: 123.456.789-00 / 1234'"
    PASSWORD_ERROR = "campo senha com erro 'Senha incorreta'"


# =============================================================================
# INSTÂNCIAS GLOBAIS - Importar diretamente:
# from screens.elements import login, home, common, artemis_desc
# =============================================================================

login = LoginSelectors()
home = HomeSelectors()
common = CommonSelectors()
artemis_desc = ARTEMISDescriptors()


# =============================================================================
# HELPERS PARA BUSCA DINÂMICA
# =============================================================================

def get_selector(screen: str, element: str) -> str:
    """Busca seletor por nome (útil para debug/logs dinâmicos)

    Args:
        screen: 'login' | 'home' | 'common'
        element: nome do atributo (ex: 'cpf_field', 'balance_amount')

    Returns:
        String do seletor ou vazio se não encontrado
    """
    selectors_map = {
        "login": login,
        "home": home,
        "common": common,
    }

    obj = selectors_map.get(screen)
    if obj and hasattr(obj, element):
        return getattr(obj, element)
    return ""


def get_all_selectors(screen: str) -> dict:
    """Retorna todos os seletores de uma tela como dict (para debug)"""
    selectors_map = {
        "login": login,
        "home": home,
        "common": common,
    }

    obj = selectors_map.get(screen)
    if not obj:
        return {}

    return {
        k: v for k, v in obj.__dict__.items()
        if not k.startswith('_') and not callable(v)
    }


# =============================================================================
# VALIDAÇÃO DE SELETORES
# =============================================================================

def validate_selectors() -> dict:
    """Valida se seletores não estão vazios e seguem padrões

    Returns:
        dict: {'valid': bool, 'issues': list[str]}
    """
    issues = []

    # Verificar se todos os resource-ids contêm o package name
    for name, obj in [("login", login), ("home", home)]:
        for attr_name in dir(obj):
            if attr_name.startswith('_') or callable(getattr(obj, attr_name)):
                continue
            value = getattr(obj, attr_name)
            if isinstance(value, str) and value.startswith(app.package + ":id/"):
                continue
            elif isinstance(value, str) and (":" in value or "." in value):
                # Pode ser content-desc ou class name
                continue
            elif isinstance(value, tuple):
                # Coordenadas relativas
                continue
            elif value and not (value.startswith("android.") or value == app.package):
                issues.append(f"{name}.{attr_name}: seletor não padrão: {value}")

    return {
        "valid": len(issues) == 0,
        "issues": issues
    }
