"""Screens Package - Page Objects / Screen Objects
==================================================

Este pacote contém todos os Screen Objects do projeto.
Cada tela do app tem sua própria classe encapsulando elementos e ações.

Estrutura:
- base_screen.py: Classe base abstrata + mixins
- elements.py: Seletores centralizados (Single Source of Truth)
- login_screen.py: Screen Object da tela de login
- home_screen.py: Screen Object da tela home/dashboard

Padrão de uso:
    from screens import LoginScreen, HomeScreen
    from screens.elements import login, home, artemis_desc

    login_screen = LoginScreen(driver)
    home_screen = login_screen.login(cpf, password)
    home_screen.assert_balance_visible()
"""

from screens.base_screen import (
    BaseScreen,
    HasBottomNavMixin,
    HasToolbarMixin,
    ScreenConfig,
    ScrollableMixin,
)
from screens.elements import (
    artemis_desc,
    get_all_selectors,
    get_selector,
    validate_selectors,
)
from screens.elements import (
    common as common_elements,
)
from screens.elements import (
    home as home_elements,
)

# Importar elements para fácil acesso
from screens.elements import (
    login as login_elements,
)
from screens.home_screen import HomeScreen

# Screen Objects específicos
from screens.login_screen import LoginScreen

__all__ = [
    # Base
    "BaseScreen",
    "ScreenConfig",
    "HasToolbarMixin",
    "HasBottomNavMixin",
    "ScrollableMixin",

    # Elements (instâncias globais)
    "login_elements",
    "home_elements",
    "common_elements",
    "artemis_desc",

    # Helpers
    "get_selector",
    "get_all_selectors",
    "validate_selectors",

    # Screen Objects
    "LoginScreen",
    "HomeScreen",
]
