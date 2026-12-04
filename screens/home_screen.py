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
        # Config específica da tela home
        screen_config = config or ScreenConfig(
            activity_name=".HomeActivity",
            expected_orientation="landscape",
            load_timeout=DefaultTimeouts.ACTIVITY_TRANSITION,
            verify_on_load=True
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

    def tap_pix(self) -> HomeScreen:
        """Clica no botão PIX (ação rápida) - permanece na home"""
        self.click(self.locators.pix_button)
        return self

    def tap_transfer(self) -> HomeScreen:
        """Clica no botão Transferência - permanece na home"""
        self.click(self.locators.transfer_button)
        return self

    def tap_payments(self) -> HomeScreen:
        """Clica no botão Pagamentos - permanece na home"""
        self.click(self.locators.payments_button)
        return self

    def tap_investments(self) -> HomeScreen:
        """Clica no botão Investimentos - permanece na home"""
        self.click(self.locators.investments_button)
        return self

    def tap_nav_inicio(self) -> HomeScreen:
        """Navega para aba Início (bottom nav)"""
        self.tap_bottom_nav("inicio")
        return self

    def tap_nav_extrato(self) -> HomeScreen:
        """Navega para aba Extrato (bottom nav)"""
        self.tap_bottom_nav("extrato")
        return self

    def tap_nav_cartoes(self) -> HomeScreen:
        """Navega para aba Cartões (bottom nav)"""
        self.tap_bottom_nav("cartoes")
        return self

    def tap_nav_perfil(self) -> HomeScreen:
        """Navega para aba Perfil (bottom nav)"""
        self.tap_bottom_nav("perfil")
        return self

    def tap_quick_action(self, action_name: str) -> HomeScreen:
        """Clica em ação rápida por nome (pix, transfer, payments, investments)"""
        action_map = {
            "pix": self.locators.pix_button,
            "transfer": self.locators.transfer_button,
            "payments": self.locators.payments_button,
            "investments": self.locators.investments_button,
        }
        locator = action_map.get(action_name.lower())
        if locator:
            self.click(locator)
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
        # Verifica toolbar title
        self.assert_toolbar_title(EXPECTED.home_title)
        return self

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
        balance_text = self.driver(self.locators.balance_amount).get_text()
        assert any(char in balance_text for char in ["•", "*", "●"]), f"Saldo não oculto: '{balance_text}'"
        return self

    def assert_balance_toggle_works(self) -> HomeScreen:
        """Valida que toggle do saldo alterna entre visível/oculto"""
        # Estado inicial - assumir visível
        initial_text = self.driver(self.locators.balance_amount).get_text()

        # Clica toggle
        self.tap_balance_toggle()

        # Aguarda mudança
        import time
        time.sleep(0.5)

        # Verifica que mudou
        new_text = self.driver(self.locators.balance_amount).get_text()
        assert new_text != initial_text, f"Toggle não alterou saldo: antes='{initial_text}', depois='{new_text}'"

        # Clica de volta
        self.tap_balance_toggle()
        time.sleep(0.5)

        # Verifica retorno
        final_text = self.driver(self.locators.balance_amount).get_text()
        assert final_text == initial_text, f"Toggle não restaurou: esperado='{initial_text}', atual='{final_text}'"
        return self

    def assert_quick_actions_visible(self) -> HomeScreen:
        """Valida que todas as ações rápidas estão visíveis"""
        self.assert_element_present(self.locators.pix_button)
        self.assert_element_present(self.locators.transfer_button)
        self.assert_element_present(self.locators.payments_button)
        self.assert_element_present(self.locators.investments_button)
        return self

    def assert_quick_action_visible(self, action_name: str) -> HomeScreen:
        """Valida ação rápida específica visível"""
        action_map = {
            "pix": self.locators.pix_button,
            "transfer": self.locators.transfer_button,
            "payments": self.locators.payments_button,
            "investments": self.locators.investments_button,
        }
        locator = action_map.get(action_name.lower())
        if locator:
            self.assert_element_present(locator)
        else:
            raise ValueError(f"Ação rápida desconhecida: {action_name}")
        return self

    def assert_bottom_nav_visible(self) -> HomeScreen:
        """Valida que bottom navigation está visível com 4 abas"""
        self.assert_element_present(self.locators.bottom_navigation)
        self.assert_element_present(self.locators.nav_inicio)
        self.assert_element_present(self.locators.nav_extrato)
        self.assert_element_present(self.locators.nav_cartoes)
        self.assert_element_present(self.locators.nav_perfil)
        return self

    def assert_bottom_nav_item_selected(self, tab_name: str) -> HomeScreen:
        """Valida que item do bottom nav está selecionado"""
        tab_map = {
            "inicio": self.locators.nav_inicio,
            "extrato": self.locators.nav_extrato,
            "cartoes": self.locators.nav_cartoes,
            "perfil": self.locators.nav_perfil,
        }
        locator = tab_map.get(tab_name.lower())
        if locator:
            element = self.driver(locator)
            assert element.exists, f"Aba {tab_name} não encontrada"
            info = element.info
            assert info.get('selected', False) or info.get('checked', False), f"Aba {tab_name} não está selecionada"
        else:
            raise ValueError(f"Aba desconhecida: {tab_name}")
        return self

    def assert_toolbar_logout_visible(self) -> HomeScreen:
        """Valida que ícone logout (⏻) está visível no toolbar ESQUERDO"""
        self.assert_element_present(self.locators.logout_button)
        # Validar posição relativa (canto esquerdo)
        element = self.driver(self.locators.logout_button)
        if element.exists:
            bounds = element.info.get('bounds', {})
            if bounds:
                center_x = (bounds.get('left', 0) + bounds.get('right', 0)) / 2
                screen_width = self.driver.window_size()[0]
                assert center_x < screen_width * 0.3, f"Logout não está no lado esquerdo: x={center_x}"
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
        return self.driver(self.locators.balance_amount).get_text()

    def is_balance_visible(self) -> bool:
        """Verifica se saldo está visível (não mascarado)"""
        text = self.get_balance_text()
        return not any(char in text for char in ["•", "*", "●"])

    def get_selected_bottom_nav_tab(self) -> str | None:
        """Retorna nome da aba selecionada no bottom nav"""
        tabs = {
            "inicio": self.locators.nav_inicio,
            "extrato": self.locators.nav_extrato,
            "cartoes": self.locators.nav_cartoes,
            "perfil": self.locators.nav_perfil,
        }
        for name, locator in tabs.items():
            element = self.driver(locator)
            if element.exists:
                info = element.info
                if info.get('selected', False) or info.get('checked', False):
                    return name
        return None
