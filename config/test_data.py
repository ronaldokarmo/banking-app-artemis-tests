"""Dados de Teste Centralizados - Test Data Management
======================================================

Este módulo centraliza TODOS os dados de teste (credenciais, valores esperados,
dados para testes negativos, etc.).

Princípios:
- Separar DADOS do CÓDIGO DE TESTE
- Fácil manutenção: mudar credenciais em 1 lugar
- Parametrização nativa do pytest
- Type hints para IDE autocomplete
- Extensível para data-driven testing (CSV, JSON, DB)
"""

from dataclasses import dataclass
from enum import Enum
from typing import Any

# =============================================================================
# ENUMS PARA TIPOS DE TESTE
# =============================================================================

class TestScenario(str, Enum):
    """Cenários de teste padronizados"""
    VALID_LOGIN = "valid_login"
    INVALID_CREDENTIALS = "invalid_credentials"
    EMPTY_CPF = "empty_cpf"
    EMPTY_PASSWORD = "empty_password"
    WRONG_PASSWORD = "wrong_password"
    LOGOUT = "logout"
    RELOGIN = "relogin"


class DeviceOrientation(str, Enum):
    """Orientação do device"""
    LANDSCAPE = "landscape"
    PORTRAIT = "portrait"


# =============================================================================
# CREDENCIAIS
# =============================================================================

@dataclass(frozen=True)
class Credentials:
    """Credenciais de teste imutáveis"""
    cpf: str
    password: str
    description: str
    scenario: TestScenario = TestScenario.VALID_LOGIN

    def __str__(self) -> str:
        return f"{self.description} (CPF: {self.cpf})"


# Credenciais VÁLIDAS (usuário demo do app)
VALID_USER = Credentials(
    cpf="123.456.789-00",
    password="1234",
    description="Usuário demo padrão do BankingApp",
    scenario=TestScenario.VALID_LOGIN
)

# Credenciais INVÁLIDAS para testes negativos (data-driven)
INVALID_CREDENTIALS: list[Credentials] = [
    Credentials(
        cpf="111.111.111-11",
        password="9999",
        description="CPF e senha completamente inválidos",
        scenario=TestScenario.INVALID_CREDENTIALS
    ),
    Credentials(
        cpf="",
        password="1234",
        description="CPF vazio, senha válida",
        scenario=TestScenario.EMPTY_CPF
    ),
    Credentials(
        cpf="123.456.789-00",
        password="",
        description="CPF válido, senha vazia",
        scenario=TestScenario.EMPTY_PASSWORD
    ),
    Credentials(
        cpf="123.456.789-00",
        password="wrong",
        description="CPF válido, senha incorreta",
        scenario=TestScenario.WRONG_PASSWORD
    ),
    Credentials(
        cpf="000.000.000-00",
        password="0000",
        description="CPF e senha zerados",
        scenario=TestScenario.INVALID_CREDENTIALS
    ),
]


# =============================================================================
# VALORES ESPERADOS NO APP (Ambiente de Teste)
# =============================================================================

@dataclass(frozen=True)
class ExpectedValues:
    """Valores esperados na UI do app - Single Source of Truth"""
    # Dashboard / Home
    balance: str = "R$ 14.350,00"
    balance_label: str = "Saldo em Conta Corrente"
    welcome_title: str = "Bem-vindo ao Banco Horizonte"
    home_title: str = "Banco Horizonte"  # Título do toolbar na Home

    # Mensagens de erro
    error_toast: str = "CPF ou senha inválidos. Use: 123.456.789-00 / 1234"
    error_password_field: str = "Senha incorreta"
    error_empty_field: str = "Campo obrigatório"

    # Estados dos botões
    enter_button_enabled_color: str = "#001F3F"  # Azul marinho
    enter_button_disabled_alpha: float = 0.6

    # Elementos do Dashboard
    quick_actions: tuple = ("PIX", "Pagar", "Transferir", "Cartões")
    bottom_nav_items: tuple = ("Início", "Pix", "Cartões", "Investir", "Menu")
    sidebar_cards: tuple = ("Cartão de Crédito", "Investimentos")
    transactions_section: str = "Últimas Movimentações"

    # Logout
    logout_icon_description: str = "Botão sair"  # content-desc do ícone ⏻
    logout_icon_unicode: str = "⏻"

    @property
    def balance_amount(self) -> str:
        """Alias para balance - compatibilidade com código existente"""
        return self.balance


# Instância global
EXPECTED = ExpectedValues()


# =============================================================================
# DADOS PARA TESTES DE REGRESSÃO / EDGE CASES
# =============================================================================

@dataclass(frozen=True)
class RegressionTestData:
    """Dados para testes de regressão e edge cases"""
    # Número de vezes para testar re-login (stress)
    relogin_iterations: int = 3

    # Timeouts específicos (segundos)
    app_launch_timeout: int = 15
    login_transition_timeout: int = 5
    logout_transition_timeout: int = 3
    screen_rotation_timeout: int = 5

    # Coordenadas relativas (fallback se dynamic locator falhar)
    # Base: tela 1920x1080 landscape
    cpf_field_rel: tuple = (0.15, 0.35)  # x%, y% da tela
    password_field_rel: tuple = (0.15, 0.55)
    enter_button_rel: tuple = (0.75, 0.50)
    logout_button_rel: tuple = (0.05, 0.05)


REGRESSION = RegressionTestData()


# =============================================================================
# HELPERS PARA PYTEST PARAMETRIZE
# =============================================================================

def get_valid_credentials() -> list[Credentials]:
    """Retorna lista de credenciais válidas para @pytest.mark.parametrize"""
    return [VALID_USER]


def get_invalid_credentials() -> list[Credentials]:
    """Retorna lista de credenciais inválidas para @pytest.mark.parametrize"""
    return INVALID_CREDENTIALS


def get_all_credentials() -> list[Credentials]:
    """Retorna todas as credenciais (válidas + inválidas)"""
    return [VALID_USER] + INVALID_CREDENTIALS


def credentials_to_parametrize(creds_list: list[Credentials]) -> list[dict[str, Any]]:
    """Converte lista de Credentials para formato do pytest parametrize

    Returns:
        Lista de dicts com keys: cpf, password, description, scenario
    """
    return [
        {
            "cpf": c.cpf,
            "password": c.password,
            "description": c.description,
            "scenario": c.scenario.value
        }
        for c in creds_list
    ]


# =============================================================================
# VALIDAÇÃO DE DADOS
# =============================================================================

def validate_test_data() -> dict:
    """Valida consistência dos dados de teste

    Returns:
        dict: {'valid': bool, 'issues': list[str]}
    """
    issues = []

    # Validar CPF formatado (regex básica)
    import re
    cpf_pattern = re.compile(r'^\d{3}\.\d{3}\.\d{3}-\d{2}$')

    for cred in [VALID_USER] + INVALID_CREDENTIALS:
        if cred.cpf and not cpf_pattern.match(cred.cpf):
            issues.append(f"CPF formato inválido: {cred.cpf} ({cred.description})")

    # Validar senha não vazia para credenciais válidas
    if not VALID_USER.password:
        issues.append("Senha do usuário válido está vazia")

    # Validar valores esperados não vazios
    if not EXPECTED.balance:
        issues.append("Saldo esperado não definido")
    if not EXPECTED.error_toast:
        issues.append("Mensagem de erro toast não definida")

    return {
        "valid": len(issues) == 0,
        "issues": issues
    }


# =============================================================================
# EXEMPLO DE USO EM TESTES
# =============================================================================

"""
# Em tests/test_login.py:

from config.test_data import (
    VALID_USER,
    INVALID_CREDENTIALS,
    EXPECTED,
    get_invalid_credentials,
    credentials_to_parametrize
)
import pytest

class TestLogin:

    def test_login_valido(self, login_screen):
        '''Usa credenciais válidas centralizadas'''
        home = login_screen.login(VALID_USER.cpf, VALID_USER.password)
        home.assert_balance_visible(EXPECTED.balance)

    @pytest.mark.parametrize("creds", credentials_to_parametrize(get_invalid_credentials()))
    def test_login_invalido(self, login_screen, creds):
        '''Testa múltiplas credenciais inválidas (data-driven)'''
        login_screen.enter_cpf(creds["cpf"]).enter_password(creds["password"]).tap_enter()
        login_screen.assert_error_toast(EXPECTED.error_toast)
        login_screen.assert_password_error(EXPECTED.error_password_field)
"""
