"""Login Screen - Page Object para Tela de Login (MainSplitActivity)
=====================================================================

Encapsula todos os elementos e ações da tela de login.
Layout: Horizontal split (landscape)
- Lado ESQUERDO: Campos CPF (topo) + Senha (baixo)
- Lado DIREITO: Botão ENTRAR grande vertical

Padrão:
- Fluent interface (method chaining)
- Navegação retorna PRÓXIMA tela (HomeScreen)
- Assertions integradas
- Waits explícitos via BaseScreen
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import uiautomator2 as u2

from config.test_data import EXPECTED, Credentials
from screens.base_screen import BaseScreen, ScreenConfig
from screens.elements import login as login_elements
from utils.wait_helpers import DefaultTimeouts

if TYPE_CHECKING:
    from screens.home_screen import HomeScreen


class LoginScreen(BaseScreen):
    """Screen Object para tela de login do BankingApp"""

    def __init__(self, driver: u2.Device, config: ScreenConfig | None = None):
        # Config específica da tela de login
        screen_config = config or ScreenConfig(
            activity_name=".MainSplitActivity",
            expected_orientation="landscape",
            load_timeout=DefaultTimeouts.APP_LAUNCH,
            verify_on_load=True
        )
        super().__init__(driver, screen_config)

    # =========================================================================
    # PROPRIEDADES OBRIGATÓRIAS (BaseScreen)
    # =========================================================================

    @property
    def locators(self):
        return login_elements

    @property
    def screen_name(self) -> str:
        return "LoginScreen"

    # =========================================================================
    # ACTIONS - O que o usuário FAZ (fluentes, retornam self ou próxima tela)
    # =========================================================================

    def enter_cpf(self, cpf: str) -> LoginScreen:
        """Digita CPF no primeiro campo (painel esquerdo, topo)

        Remove formatação (pontos, traço) e digita apenas números.
        O app aplica a máscara automaticamente (123.456.789-00).
        """
        # Remove formatação se houver
        cpf_numbers = ''.join(filter(str.isdigit, cpf))
        self.type_text(self.locators.cpf_field, cpf_numbers)
        return self

    def enter_password(self, password: str) -> LoginScreen:
        """Digita senha no segundo campo (painel esquerdo, abaixo do CPF)"""
        self.type_text(self.locators.password_field, password)
        return self

    def tap_password_toggle(self) -> LoginScreen:
        """Clica no ícone de olho para mostrar/ocultar senha"""
        self.click(self.locators.password_toggle)
        return self

    def tap_enter(self) -> HomeScreen:
        """Clica no botão ENTRAR (painel direito, grande vertical) e navega para Home"""
        self.click(self.locators.enter_button)
        from screens.home_screen import HomeScreen
        from screens.elements import home as home_elements
        from utils.wait_helpers import DefaultTimeouts
        # Aguarda elemento da Home aparecer para garantir navegação completa
        home = HomeScreen(self.driver)
        home.wait_for_element(home_elements.balance_amount, DefaultTimeouts.ACTIVITY_TRANSITION)
        return home

    def login(self, cpf: str, password: str) -> HomeScreen:
        """Flow completo de login - retorna HomeScreen"""
        return self.enter_cpf(cpf).enter_password(password).tap_enter()

    def login_with_credentials(self, credentials: Credentials) -> HomeScreen:
        """Flow de login usando objeto Credentials"""
        return self.login(credentials.cpf, credentials.password)

    def clear_fields(self) -> LoginScreen:
        """Limpa ambos os campos (útil para testes negativos)"""
        self.driver.clear_text(self.locators.cpf_field)
        self.driver.clear_text(self.locators.password_field)
        return self

    # =========================================================================
    # ASSERTIONS - Validações do estado da tela (fluentes, retornam self)
    # =========================================================================

    def assert_is_displayed(self, timeout: int | None = None) -> LoginScreen:
        """Valida que tela de login está visível e carregada"""
        self.assert_element_present(self.locators.cpf_field, timeout)
        self.assert_element_present(self.locators.password_field, timeout)
        self.assert_element_present(self.locators.enter_button, timeout)
        self.assert_element_present(self.locators.welcome_title, timeout)
        self.assert_element_contains_text(
            self.locators.welcome_title,
            EXPECTED.welcome_title.split(" ")[0]
        )
        return self

    def assert_cpf_field_displayed(self) -> LoginScreen:
        """Valida campo CPF visível"""
        self.assert_element_present(self.locators.cpf_field)
        return self

    def assert_password_field_displayed(self) -> LoginScreen:
        """Valida campo senha visível"""
        self.assert_element_present(self.locators.password_field)
        return self

    def assert_enter_button_displayed(self) -> LoginScreen:
        """Valida botão ENTRAR visível"""
        self.assert_element_present(self.locators.enter_button)
        return self

    def assert_welcome_text_visible(self) -> LoginScreen:
        """Valida texto de boas-vindas"""
        self.assert_element_contains_text(self.locators.welcome_title, "Bem-vindo")
        return self

    def assert_cpf_formatted(self, expected_cpf: str) -> LoginScreen:
        """Valida se CPF foi formatado com máscara (123.456.789-00)"""
        actual = self._make_selector(self.locators.cpf_field).get_text()
        assert expected_cpf in actual, f"CPF não formatado: esperado {expected_cpf}, encontrado {actual}"
        return self

    def assert_error_toast(self, expected_msg: str | None = None) -> LoginScreen:
        """Valida toast de erro de credenciais inválidas"""
        msg = expected_msg or EXPECTED.error_toast
        toast = self.driver.toast.get_message(5.0, 1.0, msg)
        assert toast, f"Toast de erro não apareceu: {msg}"
        assert msg in toast, f"Toast diferente: esperado '{msg}', got '{toast}'"
        return self

    def assert_password_error(self, expected_msg: str | None = None) -> LoginScreen:
        """Valida erro no campo senha (TextInputLayout error)"""
        msg = expected_msg or EXPECTED.error_password_field
        self.assert_element_present(self.locators.password_error)
        self.assert_element_contains_text(self.locators.password_error, msg)
        return self

    def assert_password_layout_error_state(self) -> LoginScreen:
        """Valida que TextInputLayout está em estado de erro"""
        layout = self._make_selector(self.locators.password_layout)
        assert layout.exists, "Password layout não encontrado"
        self.assert_element_present(self.locators.password_error)
        return self

    def assert_fields_cleared(self) -> LoginScreen:
        """Valida que campos estão limpos/vazios (após logout)"""
        cpf_elem = self._make_selector(self.locators.cpf_field)
        pwd_elem = self._make_selector(self.locators.password_field)
        cpf_text = cpf_elem.get_text() if cpf_elem.exists else ""
        pwd_text = pwd_elem.get_text() if pwd_elem.exists else ""

        valid_cpf = cpf_text in ["", "CPF / Nome de Usuário"]
        valid_pwd = pwd_text in ["", "Senha", "••••", "****"]

        assert valid_cpf, f"CPF não limpo: '{cpf_text}'"
        assert valid_pwd, f"Senha não limpa: '{pwd_text}'"
        return self

    def assert_enter_button_disabled(self) -> LoginScreen:
        """Valida que botão ENTRAR está desabilitado (alpha reduzido)"""
        btn = self._make_selector(self.locators.enter_button)
        assert btn.exists, "Botão ENTRAR não encontrado"
        info = btn.info
        assert not info.get('enabled', True), "Botão ENTRAR deveria estar desabilitado"
        return self

    def assert_enter_button_enabled(self) -> LoginScreen:
        """Valida que botão ENTRAR está habilitado"""
        btn = self._make_selector(self.locators.enter_button)
        assert btn.exists, "Botão ENTRAR não encontrado"
        info = btn.info
        assert info.get('enabled', False), "Botão ENTRAR deveria estar habilitado"
        return self

    # =========================================================================
    # HELPERS ESPECÍFICOS
    # =========================================================================

    def get_cpf_text(self) -> str:
        """Retorna texto atual do campo CPF"""
        return self._make_selector(self.locators.cpf_field).get_text()

    def get_password_text(self) -> str:
        """Retorna texto atual do campo senha"""
        return self._make_selector(self.locators.password_field).get_text()

    def is_keyboard_visible(self) -> bool:
        """Verifica se teclado está visível"""
        try:
            windows = self.driver.windows()
            return any('InputMethod' in str(w) or 'ime' in str(w).lower() for w in windows)
        except Exception:
            return False

    def hide_keyboard_if_visible(self) -> LoginScreen:
        """Esconde teclado se visível"""
        if self.is_keyboard_visible():
            self.hide_keyboard()
        return self
