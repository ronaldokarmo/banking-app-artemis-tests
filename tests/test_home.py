"""Testes Home/Dashboard - Screen Objects (UIAutomator2 Direto)
===============================================================

Testes da tela Home após login válido.
Usa HomeScreen com Mixins: HasToolbarMixin, HasBottomNavMixin, ScrollableMixin.

Markers: @pytest.mark.ui
"""

import pytest

from config.test_data import EXPECTED, VALID_USER
from screens import HomeScreen, LoginScreen

# =========================================================================
# TESTES: DASHBOARD HOME (Validações Visuais)
# =========================================================================

class TestHomeDashboard:
    """Validações elementos principais da tela Home."""

    @pytest.mark.ui
    def test_home_carregada_com_elementos(self, logged_in_home: HomeScreen):
        """Home carregada com todos elementos principais visíveis."""
        logged_in_home.assert_is_displayed()

    @pytest.mark.ui
    def test_saldo_visivel_valor_correto(self, logged_in_home: HomeScreen):
        """Saldo visível com valor esperado R$ 12.345,67."""
        logged_in_home.assert_balance_visible(EXPECTED.balance_amount)

    @pytest.mark.ui
    def test_saldo_valor_exato(self, logged_in_home: HomeScreen):
        """Saldo contém valor exato formatado."""
        balance_text = logged_in_home.get_balance_text()
        assert EXPECTED.balance_amount in balance_text
        assert "R$" in balance_text

    @pytest.mark.ui
    @pytest.mark.skip(reason="App não implementa toggle de visibilidade do saldo (ImageView não é clicável)")
    def test_toggle_saldo_funciona(self, logged_in_home: HomeScreen):
        """Toggle do olho alterna saldo visível/oculto - PULADO: feature não existe no app."""
        logged_in_home.assert_balance_toggle_works()

    @pytest.mark.ui
    @pytest.mark.skip(reason="App não implementa toggle de visibilidade do saldo (ImageView não é clicável)")
    def test_toggle_saldo_mostra_mascarado(self, logged_in_home: HomeScreen):
        """Após toggle, saldo mostra mascarado (••••) - PULADO: feature não existe no app."""
        # Estado inicial: visível
        assert logged_in_home.is_balance_visible()

        # Clica toggle
        logged_in_home.tap_balance_toggle()

        # Verifica mascarado
        logged_in_home.assert_balance_hidden()
        balance_text = logged_in_home.get_balance_text()
        assert any(c in balance_text for c in ["•", "*", "●"])

        # Clica toggle novamente -> volta visível
        logged_in_home.tap_balance_toggle()
        logged_in_home.assert_balance_visible(EXPECTED.balance_amount)

    @pytest.mark.ui
    def test_acoes_rapidas_visiveis(self, logged_in_home: HomeScreen):
        """4 ações rápidas visíveis: PIX, Transferência, Pagamentos, Investimentos."""
        logged_in_home.assert_quick_actions_visible()

    @pytest.mark.ui
    def test_bottom_nav_4_abas_visiveis(self, logged_in_home: HomeScreen):
        """Bottom navigation com 4 abas visíveis."""
        logged_in_home.assert_bottom_nav_visible()

    @pytest.mark.ui
    def test_logout_icone_no_toolbar_esquerdo(self, logged_in_home: HomeScreen):
        """Ícone logout (⏻) posicionado no CANTO ESQUERDO do toolbar."""
        logged_in_home.assert_toolbar_logout_visible()


# =========================================================================
# TESTES: NAVEGAÇÃO BOTTOM NAV
# =========================================================================

class TestHomeBottomNav:
    """Navegação entre abas do bottom navigation (Início, Pix, Cartões, Investir, Empréstimos)."""

    @pytest.mark.ui
    @pytest.mark.parametrize("tab", ["inicio", "pix", "cartoes", "investir", "emprestimos"])
    def test_navega_aba_bottom_nav(self, logged_in_home: HomeScreen, tab: str):
        """Navega para aba específica e valida seleção."""
        # Navega
        getattr(logged_in_home, f"tap_nav_{tab}")()

        # Valida aba selecionada
        logged_in_home.assert_bottom_nav_item_selected(tab)

    @pytest.mark.ui
    def test_navega_todas_abas_sequencial(self, logged_in_home: HomeScreen):
        """Navega por todas as abas em sequência."""
        tabs = ["inicio", "pix", "cartoes", "investir", "emprestimos", "inicio"]

        for tab in tabs:
            getattr(logged_in_home, f"tap_nav_{tab}")()
            logged_in_home.assert_bottom_nav_item_selected(tab)

    @pytest.mark.ui
    def test_aba_inicio_selecionada_por_padrao(self, logged_in_home: HomeScreen):
        """Aba 'Início' vem selecionada por padrão após login."""
        logged_in_home.assert_bottom_nav_item_selected("inicio")

    @pytest.mark.ui
    def test_get_selected_tab_retorna_nome(self, logged_in_home: HomeScreen):
        """get_selected_bottom_nav_tab retorna nome da aba ativa."""
        tab = logged_in_home.get_selected_bottom_nav_tab()
        assert tab in ["inicio", "pix", "cartoes", "investir", "emprestimos"]


# =========================================================================
# TESTES: AÇÕES RÁPIDAS (Quick Actions)
# =========================================================================

class TestHomeQuickActions:
    """Interações com bottom nav (são as 'ações rápidas' principais do app)."""

    @pytest.mark.ui
    @pytest.mark.parametrize("action", ["pix", "cartoes", "investir", "emprestimos"])
    def test_tap_quick_action(self, logged_in_home: HomeScreen, action: str):
        """Clica item do bottom nav (navega para aba)."""
        # Navega para a aba
        logged_in_home.tap_quick_action(action)

        # Ainda na Home (aba mudou)
        logged_in_home.assert_is_displayed()
        logged_in_home.assert_balance_visible(EXPECTED.balance_amount)

    @pytest.mark.ui
    def test_tap_nav_pix_metodo_direto(self, logged_in_home: HomeScreen):
        """tap_nav_pix() método direto funciona."""
        logged_in_home.tap_nav_pix()
        logged_in_home.assert_is_displayed()

    @pytest.mark.ui
    def test_tap_nav_cartoes_metodo_direto(self, logged_in_home: HomeScreen):
        """tap_nav_cartoes() método direto funciona."""
        logged_in_home.tap_nav_cartoes()
        logged_in_home.assert_is_displayed()

    @pytest.mark.ui
    def test_acao_invalida_levanta_erro(self, logged_in_home: HomeScreen):
        """tap_quick_action com nome inválido levanta ValueError."""
        with pytest.raises(ValueError, match="Ação rápida desconhecida"):
            logged_in_home.tap_quick_action("acao_inexistente")


# =========================================================================
# TESTES: SCROLL (ScrollableMixin)
# =========================================================================

class TestHomeScroll:
    """Scroll vertical na tela Home."""

    @pytest.mark.ui
    def test_scroll_down_up(self, logged_in_home: HomeScreen):
        """Scroll down e up funcionam sem erro."""
        logged_in_home.scroll_to_bottom()
        logged_in_home.scroll_to_top()
        logged_in_home.assert_is_displayed()


# =========================================================================
# TESTES: LOGOUT (Navegação Home -> Login)
# =========================================================================

class TestHomeLogout:
    """Logout a partir da Home."""

    @pytest.mark.ui
    def test_tap_logout_retorna_login_screen(self, logged_in_home: HomeScreen):
        """tap_logout() retorna LoginScreen (navegação correta)."""
        login = logged_in_home.tap_logout()

        assert isinstance(login, LoginScreen)
        login.assert_is_displayed()
        login.assert_fields_cleared()

    @pytest.mark.ui
    def test_logout_limpa_estado(self, logged_in_home: HomeScreen):
        """Logout limpa campos e remove sessão."""
        login = logged_in_home.tap_logout()
        login.assert_fields_cleared()

        # Login novamente funciona
        home = login.login_with_credentials(VALID_USER)
        home.assert_balance_visible(EXPECTED.balance_amount)


# =========================================================================
# TESTES: TOOLBAR (HasToolbarMixin)
# =========================================================================

class TestHomeToolbar:
    """Validações do toolbar (herdado de HasToolbarMixin)."""

    @pytest.mark.ui
    def test_toolbar_title_visivel(self, logged_in_home: HomeScreen):
        """Título do toolbar visível."""
        # assert_toolbar_title herdado do Mixin
        logged_in_home.assert_toolbar_title(EXPECTED.home_title)

    @pytest.mark.ui
    def test_toolbar_logout_posicao_esquerda(self, logged_in_home: HomeScreen):
        """Logout ícone posicionado à esquerda (x < 30% largura)."""
        logged_in_home.assert_toolbar_logout_visible()


# =========================================================================
# TESTES: ESTADO E HELPERS
# =========================================================================

class TestHomeHelpers:
    """Helpers e getters da HomeScreen."""

    @pytest.mark.ui
    def test_get_balance_text_retorna_string(self, logged_in_home: HomeScreen):
        """get_balance_text retorna string não vazia."""
        balance = logged_in_home.get_balance_text()
        assert isinstance(balance, str)
        assert len(balance) > 0

    @pytest.mark.ui
    def test_is_balance_visible_retorna_bool(self, logged_in_home: HomeScreen):
        """is_balance_visible retorna boolean."""
        visible = logged_in_home.is_balance_visible()
        assert isinstance(visible, bool)
        assert visible is True  # Estado inicial: visível

    @pytest.mark.ui
    def test_get_selected_bottom_nav_tab_retorna_str_ou_none(self, logged_in_home: HomeScreen):
        """get_selected_bottom_nav_tab retorna str ou None."""
        tab = logged_in_home.get_selected_bottom_nav_tab()
        assert tab is None or isinstance(tab, str)


# =========================================================================
# TESTES: INTEGRAÇÃO LOGIN -> HOME -> LOGOUT -> LOGIN
# =========================================================================

class TestHomeIntegracaoCompleta:
    """Fluxos completos atravessando Login <-> Home."""

    @pytest.mark.ui
    def test_ciclo_completo_login_home_logout_login(self, login_screen: LoginScreen):
        """Login -> Home -> Logout -> Login (2 ciclos)."""
        # Ciclo 1
        home1 = login_screen.login_with_credentials(VALID_USER)
        home1.assert_balance_visible(EXPECTED.balance_amount)

        login1 = home1.tap_logout()
        login1.assert_fields_cleared()

        # Ciclo 2
        home2 = login1.login_with_credentials(VALID_USER)
        home2.assert_balance_visible(EXPECTED.balance_amount)

        # Ambos são HomeScreen
        assert isinstance(home1, HomeScreen)
        assert isinstance(home2, HomeScreen)

    @pytest.mark.ui
    def test_multiplas_navegacoes_bottom_nav(self, logged_in_home: HomeScreen):
        """Múltiplas navegações bottom nav mantêm estado Home."""
        for _ in range(3):
            for tab in ["pix", "cartoes", "investir", "emprestimos", "inicio"]:
                if hasattr(logged_in_home, 'tap_nav_tab'):
                    logged_in_home.tap_nav_tab(tab)
                else:
                    getattr(logged_in_home, f"tap_nav_{tab}")()
                logged_in_home.assert_bottom_nav_item_selected(tab)

        # Estado preservado
        logged_in_home.assert_balance_visible(EXPECTED.balance_amount)
