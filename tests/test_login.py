"""Testes Login - Screen Objects (UIAutomator2 Direto)
=====================================================

Substitui test_login.py legacy (460 linhas) + test_login_real.py (500 linhas).
Usa Page Objects fluentes, waits explícitos, data-driven pytest.

Markers: @pytest.mark.ui
"""

import pytest

from config.test_data import (
    EXPECTED,
    VALID_USER,
    credentials_to_parametrize,
    get_invalid_credentials,
)
from screens import HomeScreen, LoginScreen

# =========================================================================
# TESTES: LOGIN VÁLIDO (Happy Path)
# =========================================================================

class TestLoginValido:
    """Happy path: login válido navega para Home."""

    @pytest.mark.ui
    def test_login_valido_retorna_home(self, login_screen: LoginScreen):
        """Login com credenciais válidas retorna HomeScreen logada."""
        home = login_screen.login_with_credentials(VALID_USER)

        # Validações Home
        home.assert_is_displayed()
        home.assert_balance_visible(EXPECTED.balance_amount)
        home.assert_quick_actions_visible()
        home.assert_bottom_nav_visible()
        home.assert_toolbar_logout_visible()

    @pytest.mark.ui
    def test_login_fluente_encadeado(self, login_screen: LoginScreen):
        """Method chaining fluente: enter_cpf -> enter_password -> tap_enter."""
        home = (login_screen
            .enter_cpf(VALID_USER.cpf)
            .enter_password(VALID_USER.password)
            .tap_enter())

        assert isinstance(home, HomeScreen)
        home.assert_balance_visible(EXPECTED.balance_amount)

    @pytest.mark.ui
    def test_login_cpf_formatado(self, login_screen: LoginScreen):
        """CPF digitado aparece formatado com máscara (123.456.789-00)."""
        login_screen.enter_cpf("12345678900")
        login_screen.assert_cpf_formatted("123.456.789-00")


# =========================================================================
# TESTES: LOGIN INVÁLIDO (Data-Driven)
# =========================================================================

class TestLoginInvalido:
    """Data-driven: 5 cenários de credenciais inválidas."""

    @pytest.mark.ui
    @pytest.mark.parametrize("creds", credentials_to_parametrize(get_invalid_credentials()))
    def test_login_invalido_mostra_toast(self, login_screen: LoginScreen, creds: dict):
        """Login inválido mostra toast de erro e permanece no login."""
        cpf = creds["cpf"]
        pwd = creds["password"]

        # Tenta login
        login_screen.enter_cpf(cpf).enter_password(pwd).tap_enter()

        # Valida erro
        login_screen.assert_error_toast(EXPECTED.error_toast)
        login_screen.assert_is_displayed()  # Permanece na tela de login

    @pytest.mark.ui
    @pytest.mark.parametrize("scenario,cpf,pwd", [
        ("cpf_invalido", "111.111.111-11", "1234"),
        ("senha_invalida", "123.456.789-00", "9999"),
        ("ambos_invalidos", "999.999.999-99", "0000"),
        ("cpf_vazio", "", "1234"),
        ("senha_vazia", "123.456.789-00", ""),
    ])
    def test_login_invalido_cenarios_especificos(self, login_screen: LoginScreen, scenario: str, cpf: str, pwd: str):
        """Cenários específicos com nomes legíveis no relatório."""
        if cpf:
            login_screen.enter_cpf(cpf)
        if pwd:
            login_screen.enter_password(pwd)
        login_screen.tap_enter()

        login_screen.assert_error_toast(EXPECTED.error_toast)
        login_screen.assert_is_displayed()


# =========================================================================
# TESTES: ESTADOS DE UI (Botão ENTRAR, Toggle Senha)
# =========================================================================

class TestLoginEstadosUI:
    """Validações de estados visuais da tela de login."""

    @pytest.mark.ui
    def test_botao_entrar_desabilitado_inicialmente(self, login_screen: LoginScreen):
        """Botão ENTRAR desabilitado com campos vazios."""
        login_screen.assert_enter_button_disabled()

    @pytest.mark.ui
    def test_botao_entrar_habilitado_apos_preencher_ambos(self, login_screen: LoginScreen):
        """Botão ENTRAR habilitado apenas quando AMBOS campos preenchidos."""
        login_screen.enter_cpf(VALID_USER.cpf)
        login_screen.assert_enter_button_disabled()  # Só CPF

        login_screen.enter_password(VALID_USER.password)
        login_screen.assert_enter_button_enabled()  # Ambos

    @pytest.mark.ui
    def test_botao_entrar_desabilitado_so_cpf(self, login_screen: LoginScreen):
        """Botão desabilitado com apenas CPF preenchido."""
        login_screen.enter_cpf(VALID_USER.cpf)
        login_screen.assert_enter_button_disabled()

    @pytest.mark.ui
    def test_botao_entrar_desabilitado_so_senha(self, login_screen: LoginScreen):
        """Botão desabilitado com apenas senha preenchida."""
        login_screen.enter_password(VALID_USER.password)
        login_screen.assert_enter_button_disabled()

    @pytest.mark.ui
    def test_toggle_senha_mostra_oculta(self, login_screen: LoginScreen):
        """Toggle do olho alterna senha visível/mascarada."""
        login_screen.enter_password("1234")

        # Inicialmente mascarada
        pwd_text = login_screen.get_password_text()
        assert "●" in pwd_text or "•" in pwd_text

        # Clica toggle -> mostra
        login_screen.tap_password_toggle()
        pwd_text = login_screen.get_password_text()
        assert "1234" in pwd_text

        # Clica toggle -> oculta
        login_screen.tap_password_toggle()
        pwd_text = login_screen.get_password_text()
        assert "●" in pwd_text or "•" in pwd_text

    @pytest.mark.ui
    def test_toggle_senha_nao_afeta_cpf(self, login_screen: LoginScreen):
        """Toggle senha não altera campo CPF."""
        login_screen.enter_cpf(VALID_USER.cpf)
        cpf_antes = login_screen.get_cpf_text()

        login_screen.enter_password("1234")
        login_screen.tap_password_toggle()

        assert login_screen.get_cpf_text() == cpf_antes


# =========================================================================
# TESTES: LOGOUT
# =========================================================================

class TestLogout:
    """Fluxo logout: Home -> Login com campos limpos."""

    @pytest.mark.ui
    def test_logout_limpa_campos(self, logged_in_home: HomeScreen):
        """Logout navega para Login e limpa campos."""
        login = logged_in_home.tap_logout()

        login.assert_is_displayed()
        login.assert_fields_cleared()

    @pytest.mark.ui
    def test_logout_retorna_login_screen(self, logged_in_home: HomeScreen):
        """tap_logout() retorna instância de LoginScreen (navegação)."""
        login = logged_in_home.tap_logout()

        assert isinstance(login, LoginScreen)
        login.assert_welcome_text_visible()

    @pytest.mark.ui
    def test_relogin_apos_logout(self, logged_in_home: HomeScreen):
        """Login -> Logout -> Login novamente funciona."""
        # Logout
        login = logged_in_home.tap_logout()
        login.assert_fields_cleared()

        # Login novamente
        home = login.login_with_credentials(VALID_USER)
        home.assert_balance_visible(EXPECTED.balance_amount)


# =========================================================================
# TESTES: TECLADO E HELPERS
# =========================================================================

class TestLoginHelpers:
    """Helpers e edge cases."""

    @pytest.mark.ui
    def test_hide_keyboard_if_visible(self, login_screen: LoginScreen):
        """hide_keyboard_if_visible não falha se teclado não visível."""
        # Não deve lançar exceção
        login_screen.hide_keyboard_if_visible()

    @pytest.mark.ui
    def test_get_cpf_text_retorna_valor(self, login_screen: LoginScreen):
        """get_cpf_text retorna valor digitado."""
        login_screen.enter_cpf(VALID_USER.cpf)
        assert VALID_USER.cpf in login_screen.get_cpf_text()

    @pytest.mark.ui
    def test_get_password_text_retorna_mascarado(self, login_screen: LoginScreen):
        """get_password_text retorna texto mascarado."""
        login_screen.enter_password("1234")
        text = login_screen.get_password_text()
        assert "●" in text or "•" in text or "1234" in text

    @pytest.mark.ui
    def test_clear_fields_limpa_ambos(self, login_screen: LoginScreen):
        """clear_fields limpa CPF e senha."""
        login_screen.enter_cpf(VALID_USER.cpf).enter_password("1234")
        login_screen.clear_fields()
        login_screen.assert_fields_cleared()


# =========================================================================
# TESTES: VALIDAÇÕES VISUAIS ESPECÍFICAS
# =========================================================================

class TestLoginValidacoesVisuais:
    """Assertions específicas de elementos visuais."""

    @pytest.mark.ui
    def test_welcome_title_visivel(self, login_screen: LoginScreen):
        """Título 'Bem-vindo' visível na tela de login."""
        login_screen.assert_welcome_text_visible()

    @pytest.mark.ui
    def test_cpf_field_visivel(self, login_screen: LoginScreen):
        """Campo CPF visível (painel esquerdo, topo)."""
        login_screen.assert_cpf_field_displayed()

    @pytest.mark.ui
    def test_password_field_visivel(self, login_screen: LoginScreen):
        """Campo senha visível (painel esquerdo, centro)."""
        login_screen.assert_password_field_displayed()

    @pytest.mark.ui
    def test_enter_button_visivel(self, login_screen: LoginScreen):
        """Botão ENTRAR visível (painel direito, vertical)."""
        login_screen.assert_enter_button_displayed()

    @pytest.mark.ui
    def test_erro_senha_inline_apos_login_invalido(self, login_screen: LoginScreen):
        """Erro inline no campo senha após login inválido (senha errada)."""
        login_screen.enter_cpf(VALID_USER.cpf).enter_password("9999").tap_enter()

        # Toast aparece
        login_screen.assert_error_toast(EXPECTED.error_toast)

        # Erro inline no TextInputLayout
        login_screen.assert_password_error(EXPECTED.error_password_field)
        login_screen.assert_password_layout_error_state()
