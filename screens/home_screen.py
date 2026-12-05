"""Home Screen - Page Object para Tela Home/Dashboard (HomeActivity)
====================================================================

Encapsula todos os elementos e ações da tela principal após login.
Layout: Landscape, dashboard com toolbar + bottom navigation

Estrutura:
- Toolbar (topo): Título + ícone logout (⏻) no CANTO ESQUERDO
- Área central: Saldo (valor + botão toggle olho), ações rápidas (PIX, Transferência, etc.)
- Bottom Navigation: Início, Extrato, Cartões, Perfil

Padrão:
- Fluent interface (method chaining)
- Navegação retorna PRÓXIMA tela (LoginScreen no logout)
- Herda Mixins: HasToolbarMixin, HasBottomNavMixin, ScrollableMixin
- Assertions integradas para validações de saldo e navegação
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import uiautomator2 as u2

from config.settings import app
from config.test_data import EXPECTED
from screens.base_screen import (
    BaseScreen,
    HasBottomNavMixin,
    HasToolbarMixin,
    ScreenConfig,
    ScrollableMixin,
)
from screens.elements import home as home_elements
from utils.wait_helpers import DefaultTimeouts

if TYPE_CHECKING:
    from screens.login_screen import LoginScreen


class HomeScreen(BaseScreen, HasToolbarMixin, HasBottomNavMixin, ScrollableMixin):
    """Screen Object para tela Home/Dashboard do BankingApp"""

    def __init__(self, driver: u2.Device, config: ScreenConfig | None = None):
        # Config específica da tela home - single activity app
        # Não espera activity change (mesma activity), espera elementos-chave
        screen_config = config or ScreenConfig(
            activity_name=app.home_activity,
            expected_orientation="landscape",
            load_timeout=DefaultTimeouts.ELEMENT_DEFAULT,
            verify_on_load=False  # Não verifica activity, verifica elementos no assert_is_displayed
        )
        super().__init__(driver, screen_config)

    # =========================================================================
    # PROPRIEDADES OBRIGATÓRIAS (BaseScreen)
    # =========================================================================

    @property
    def locators(self):
        return home_elements

    @property
    def screen_name(self) -> str:
        return "HomeScreen"

    # =========================================================================
    # ACTIONS - O que o usuário FAZ (fluentes, retornam self ou próxima tela)
    # =========================================================================

    def tap_logout(self) -> LoginScreen:
        """Clica no ícone de logout (⏻) no toolbar ESQUERDO e navega para Login"""
        # HasToolbarMixin já tem tap_logout(), mas sobrescrevemos para especificar coordenada
        self.click(self.locators.logout_button)
        from screens.login_screen import LoginScreen
        return LoginScreen(self.driver)

    def tap_balance_toggle(self) -> HomeScreen:
        """Clica no botão olho para mostrar/ocultar saldo"""
        self.click(self.locators.balance_toggle)
        return self

    def _click_nav_with_fallback(self, resource_id: str, text_fallback: str, rel_coords: tuple[float, float] | None = None) -> HomeScreen:
        """Clica no item do bottom nav com fallback: resource-id -> texto -> coordenadas relativas

        Args:
            resource_id: Seletor por resource-id (ex: pkg:id/nav_pix)
            text_fallback: Seletor por texto (ex: text=Pix)
            rel_coords: Tupla (x%, y%) para clique por coordenadas relativas (último recurso)
        """
        # Tentativa 1: resource-id
        try:
            self.click(resource_id)
            return self
        except Exception as e:
            print(f"  Fallback 1 falhou (resource-id): {e}")

        # Tentativa 2: texto
        try:
            self.click(text_fallback)
            return self
        except Exception as e:
            print(f"  Fallback 2 falhou (texto): {e}")

        # Tentativa 3: coordenadas relativas (se fornecidas)
        if rel_coords:
            try:
                self.click_relative(rel_coords[0], rel_coords[1])
                return self
            except Exception as e:
                print(f"  Fallback 3 falhou (coordenadas): {e}")

        # Se tudo falhou, relança erro
        raise AssertionError(f"Não foi possível clicar no bottom nav item (resource-id: {resource_id}, texto: {text_fallback})")

    def tap_nav_pix(self) -> HomeScreen:
        """Navega para aba Pix (bottom nav)"""
        # Coordenadas relativas aproximadas para Pix (aba 2 de 5 no bottom nav)
        return self._click_nav_with_fallback(
            self.locators.nav_pix,
            self.locators.nav_pix_by_text,
            (0.35, 0.95)  # ~35% largura, 95% altura (landscape)
        )

    def tap_nav_cartoes(self) -> HomeScreen:
        """Navega para aba Cartões (bottom nav)"""
        return self._click_nav_with_fallback(
            self.locators.nav_cartoes,
            self.locators.nav_cartoes_by_text,
            (0.50, 0.95)  # ~50% largura (aba 3 de 5)
        )

    def tap_nav_investir(self) -> HomeScreen:
        """Navega para aba Investir (bottom nav)"""
        return self._click_nav_with_fallback(
            self.locators.nav_investir,
            self.locators.nav_investir_by_text,
            (0.65, 0.95)  # ~65% largura (aba 4 de 5)
        )

    def tap_nav_emprestimos(self) -> HomeScreen:
        """Navega para aba Empréstimos (bottom nav)"""
        return self._click_nav_with_fallback(
            self.locators.nav_emprestimos,
            self.locators.nav_emprestimos_by_text,
            (0.80, 0.95)  # ~80% largura (aba 5 de 5)
        )

    def tap_nav_inicio(self) -> HomeScreen:
        """Navega para aba Início (bottom nav)"""
        return self._click_nav_with_fallback(
            self.locators.nav_inicio,
            self.locators.nav_inicio_by_text,
            (0.20, 0.95)  # ~20% largura (aba 1 de 5)
        )

    def tap_quick_action(self, action_name: str) -> HomeScreen:
        """Clica em ação rápida por nome (usa bottom nav: pix, cartoes, investir, emprestimos)"""
        action_map = {
            "pix": (self.locators.nav_pix, self.locators.nav_pix_by_text, (0.35, 0.95)),
            "cartoes": (self.locators.nav_cartoes, self.locators.nav_cartoes_by_text, (0.50, 0.95)),
            "investir": (self.locators.nav_investir, self.locators.nav_investir_by_text, (0.65, 0.95)),
            "emprestimos": (self.locators.nav_emprestimos, self.locators.nav_emprestimos_by_text, (0.80, 0.95)),
        }
        locators = action_map.get(action_name.lower())
        if locators:
            self._click_nav_with_fallback(locators[0], locators[1], locators[2])
        else:
            raise ValueError(f"Ação rápida desconhecida: {action_name}. Disponíveis: {list(action_map.keys())}")
        return self

    def scroll_to_bottom(self) -> HomeScreen:
        """Scroll até o final da tela (usa ScrollableMixin)"""
        self.scroll_down()
        return self

    def scroll_to_top(self) -> HomeScreen:
        """Scroll até o topo da tela"""
        self.scroll_up()
        return self

    # =========================================================================
    # ASSERTIONS - Validações do estado da tela (fluentes, retornam self)
    # =========================================================================

    def assert_is_displayed(self, timeout: int | None = None) -> HomeScreen:
        """Valida que tela home está visível e carregada"""
        # Verifica elementos principais
        self.assert_element_present(self.locators.balance_amount, timeout)
        self.assert_element_present(self.locators.balance_toggle, timeout)
        self.assert_element_present(self.locators.logout_button, timeout)
        self.assert_element_present(self.locators.bottom_navigation, timeout)
        # Verifica toolbar title (logo "Banco Horizonte")
        self.assert_toolbar_title("Banco Horizonte", timeout)
        return self

    def assert_toolbar_title(self, expected_title: str, timeout: int | None = None) -> HomeScreen:
        """Valida título do toolbar - tenta resource-id primeiro, fallback para texto flexível"""
        # Tenta resource-id (mais estável)
        try:
            self.assert_element_text(self.locators.toolbar_title, expected_title, timeout, exact=False)
            return self
        except AssertionError:
            pass

        # Fallback 1: tenta por texto exato
        try:
            self.assert_element_text(self.locators.toolbar_title_by_text, expected_title, timeout, exact=False)
            return self
        except AssertionError:
            pass

        # Fallback 2: busca por partial text (case-insensitive, contém)
        # Usa xpath para busca mais flexível
        try:
            xpath_selector = f'//*[contains(translate(@text, "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"), "{expected_title.lower()}")]'
            self.assert_element_present(xpath_selector, timeout)
            return self
        except AssertionError:
            pass

        # Fallback 3: busca por content-desc
        try:
            desc_selector = f'desc={expected_title}'
            self.assert_element_present(desc_selector, timeout)
            return self
        except AssertionError:
            pass

        # Se tudo falhou, relança erro original
        raise AssertionError(f"{self.screen_name}: Toolbar title '{expected_title}' não encontrado (resource-id, text, xpath, content-desc)")

    def assert_balance_visible(self, expected_balance: str | None = None) -> HomeScreen:
        """Valida que saldo está visível e opcionalmente confere valor"""
        self.assert_element_present(self.locators.balance_amount)
        if expected_balance:
            self.assert_element_contains_text(self.locators.balance_amount, expected_balance)
        elif EXPECTED.balance_amount:
            self.assert_element_contains_text(self.locators.balance_amount, EXPECTED.balance_amount)
        return self

    def assert_balance_hidden(self) -> HomeScreen:
        """Valida que saldo está oculto (mostra •••• ou ***)"""
        balance_text = self._make_selector(self.locators.balance_amount).get_text()
        assert any(char in balance_text for char in ["•", "*", "●"]), f"Saldo não oculto: '{balance_text}'"
        return self

    def assert_balance_toggle_works(self) -> HomeScreen:
        """Valida que toggle do saldo alterna entre visível/oculto"""
        # Estado inicial - assumir visível
        initial_text = self._make_selector(self.locators.balance_amount).get_text()

        # Clica toggle
        self.tap_balance_toggle()

        # Aguarda mudança
        import time
        time.sleep(0.5)

        # Verifica que mudou
        new_text = self._make_selector(self.locators.balance_amount).get_text()
        assert new_text != initial_text, f"Toggle não alterou saldo: antes='{initial_text}', depois='{new_text}'"

        # Clica de volta
        self.tap_balance_toggle()
        time.sleep(0.5)

        # Verifica retorno
        final_text = self._make_selector(self.locators.balance_amount).get_text()
        assert final_text == initial_text, f"Toggle não restaurou: esperado='{initial_text}', atual='{final_text}'"
        return self

    def assert_quick_actions_visible(self) -> HomeScreen:
        """Valida que ações rápidas principais estão visíveis (bottom nav: Início, Pix, Cartões, Investir, Empréstimos)"""
        self.assert_element_present(self.locators.nav_inicio)
        self.assert_element_present(self.locators.nav_pix)
        self.assert_element_present(self.locators.nav_cartoes)
        self.assert_element_present(self.locators.nav_investir)
        self.assert_element_present(self.locators.nav_emprestimos)
        return self

    def assert_quick_action_visible(self, action_name: str) -> HomeScreen:
        """Valida ação rápida específica visível (bottom nav)"""
        action_map = {
            "pix": self.locators.nav_pix,
            "cartoes": self.locators.nav_cartoes,
            "investir": self.locators.nav_investir,
            "emprestimos": self.locators.nav_emprestimos,
        }
        locator = action_map.get(action_name.lower())
        if locator:
            self.assert_element_present(locator)
        else:
            raise ValueError(f"Ação rápida desconhecida: {action_name}")
        return self

    def assert_bottom_nav_visible(self) -> HomeScreen:
        """Valida que bottom navigation está visível com 5 abas (Início, Pix, Cartões, Investir, Empréstimos)"""
        self.assert_element_present(self.locators.bottom_navigation)
        self.assert_element_present(self.locators.nav_inicio)
        # Para pix e cartoes, tenta resource-id e fallback por texto
        for locator in [self.locators.nav_pix, self.locators.nav_pix_by_text]:
            if self.is_element_present(locator):
                break
        else:
            assert False, "Aba Pix não encontrada"
        for locator in [self.locators.nav_cartoes, self.locators.nav_cartoes_by_text]:
            if self.is_element_present(locator):
                break
        else:
            assert False, "Aba Cartões não encontrada"
        self.assert_element_present(self.locators.nav_investir)
        self.assert_element_present(self.locators.nav_emprestimos)
        return self

    def assert_bottom_nav_item_selected(self, tab_name: str) -> HomeScreen:
        """Valida que item do bottom nav está selecionado - tenta resource-id, fallback para texto"""
        tab_map = {
            "inicio": (self.locators.nav_inicio, self.locators.nav_inicio_by_text),
            "pix": (self.locators.nav_pix, self.locators.nav_pix_by_text),
            "cartoes": (self.locators.nav_cartoes, self.locators.nav_cartoes_by_text),
            "investir": (self.locators.nav_investir, self.locators.nav_investir_by_text),
            "emprestimos": (self.locators.nav_emprestimos, self.locators.nav_emprestimos_by_text),
        }
        locators = tab_map.get(tab_name.lower())
        if not locators:
            raise ValueError(f"Aba desconhecida: {tab_name}. Disponíveis: {list(tab_map.keys())}")

        # Tenta resource-id primeiro
        element = self._make_selector(locators[0])
        if not element.exists:
            # Fallback: tenta por texto
            element = self._make_selector(locators[1])

        assert element.exists, f"Aba {tab_name} não encontrada (resource-id e texto)"
        info = element.info
        assert info.get('selected', False) or info.get('checked', False), f"Aba {tab_name} não está selecionada"
        return self

    def assert_toolbar_logout_visible(self) -> HomeScreen:
        """Valida que ícone logout (⏻) está visível no toolbar DIREITO"""
        self.assert_element_present(self.locators.logout_button)
        # Validar posição relativa (canto direito) - usa _make_selector
        element = self._make_selector(self.locators.logout_button)
        if element.exists:
            bounds = element.info.get('bounds', {})
            if bounds:
                center_x = (bounds.get('left', 0) + bounds.get('right', 0)) / 2
                screen_width = self.driver.window_size()[0]
                assert center_x > screen_width * 0.7, f"Logout não está no lado direito: x={center_x}"
        return self

    def assert_welcome_user(self, expected_name: str | None = None) -> HomeScreen:
        """Valida texto de boas-vindas ao usuário (se houver)"""
        # Procura por elemento de saudação personalizada
        welcome_elements = [
            self.locators.welcome_user if hasattr(self.locators, 'welcome_user') else None,
            self.locators.user_name if hasattr(self.locators, 'user_name') else None,
        ]
        for elem in welcome_elements:
            if elem and self.driver(elem).exists:
                text = self.driver(elem).get_text()
                if expected_name:
                    assert expected_name in text, f"Nome do usuário não confere: esperado '{expected_name}', got '{text}'"
                return self
        return self  # Sem elemento de boas-vindas personalizada, OK

    # =========================================================================
    # HELPERS ESPECÍFICOS
    # =========================================================================

    def get_balance_text(self) -> str:
        """Retorna texto do saldo atual"""
        return str(self._make_selector(self.locators.balance_amount).get_text())

    def is_balance_visible(self) -> bool:
        """Verifica se saldo está visível (não mascarado)"""
        text = self.get_balance_text()
        return not any(char in text for char in ["•", "*", "●"])

    def get_selected_bottom_nav_tab(self) -> str | None:
        """Retorna nome da aba selecionada no bottom nav"""
        tabs = {
            "inicio": self.locators.nav_inicio,
            "pix": self.locators.nav_pix,
            "cartoes": self.locators.nav_cartoes,
            "investir": self.locators.nav_investir,
            "emprestimos": self.locators.nav_emprestimos,
        }
        for name, locator in tabs.items():
            element = self._make_selector(locator)
            if element.exists:
                info = element.info
                if info.get('selected', False) or info.get('checked', False):
                    return name
        return None
