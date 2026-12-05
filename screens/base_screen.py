"""Base Screen - Classe Base para Page Objects (Screen Objects)
===============================================================

Implementa o padrão Screen Object (variação mobile do Page Object):
- Encapsula elementos e ações de uma tela
- Fluent interface (method chaining)
- Navegação retorna próximo Screen Object
- Waits explícitos e reutilizáveis
- Screenshots automáticos em falhas

Princípios:
- Single Responsibility: cada tela = uma classe
- Encapsulation: locators privados, actions públicas
- Composition: screens compõem elementos, não herdam
- Fluent API: métodos retornam self ou próxima tela
"""

import time
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, TypeVar

import uiautomator2 as u2

from config.settings import app, paths, uiautomator
from utils.wait_helpers import (
    wait_for_activity,
    wait_for_condition,
    wait_for_element,
)

# Type variable para Screen Objects
T = TypeVar('T', bound='BaseScreen')


@dataclass
class ScreenConfig:
    """Configuração opcional por tela"""
    activity_name: str = ""
    expected_orientation: str = "landscape"
    load_timeout: int = uiautomator.default_timeout
    verify_on_load: bool = True


class BaseScreen(ABC):
    """Classe base abstrata para todas as telas (Screen Objects)

    Uso:
        class LoginScreen(BaseScreen):
            def __init__(self, driver):
                super().__init__(driver, ScreenConfig(activity_name="MainSplitActivity"))

            def enter_cpf(self, cpf: str) -> "LoginScreen":
                self.type_text(self.locators.cpf_field, cpf)
                return self

            def tap_enter(self) -> "HomeScreen":
                self.click(self.locators.enter_button)
                return HomeScreen(self.driver)

    Padrão de navegação:
        login = LoginScreen(driver)
        home = login.enter_cpf("123").enter_password("1234").tap_enter()
        # home é HomeScreen, não LoginScreen!
    """

    def __init__(self, driver: u2.Device, config: ScreenConfig | None = None):
        self.driver = driver
        self.config = config or ScreenConfig()
        self._screenshot_counter = 0

        # Verificar se tela carregou (se configurado)
        if self.config.verify_on_load and self.config.activity_name:
            self.wait_for_screen_load()

    # =========================================================================
    # PROPRIEDADES ABSTRATAS (devem ser implementadas pelas subclasses)
    # =========================================================================

    @property
    @abstractmethod
    def locators(self) -> Any:
        """Retorna os seletores desta tela (ex: login, home do elements.py)"""
        pass

    @property
    @abstractmethod
    def screen_name(self) -> str:
        """Nome amigável da tela para logs/screenshots"""
        pass

    # =========================================================================
    # WAIT CONDITIONS REUTILIZÁVEIS
    # =========================================================================

    def _make_selector(self, selector: str) -> u2.UiObject:
        """Converte string seletor em UiObject do uiautomator2.

        Suporta formatos:
        - "pkg:id/resource" -> resourceId
        - "text=Texto" -> text
        - "desc=Texto" -> description
        - "class=Classe" -> className
        - Texto simples -> text (fallback)
        """
        if selector.startswith("text="):
            return self.driver(text=selector[5:])
        elif selector.startswith("desc="):
            return self.driver(description=selector[5:])
        elif selector.startswith("class="):
            return self.driver(className=selector[6:])
        elif ":id/" in selector:
            # resource-id format: "package:id/resource_name"
            return self.driver(resourceId=selector)
        else:
            # Fallback: assume text
            return self.driver(text=selector)

    def wait_for_element(self, selector: str, timeout: int | None = None) -> u2.UiObject:
        """Aguarda elemento aparecer e retorna o UiObject"""
        return wait_for_element(
            self.driver,
            self._make_selector(selector),
            timeout or self.config.load_timeout
        )

    def wait_for_activity(self, activity: str | None = None, timeout: int | None = None) -> bool:
        """Aguarda activity específica estar no topo"""
        return wait_for_activity(
            self.driver,
            activity or self.config.activity_name,
            timeout or self.config.load_timeout
        )

    def wait_for_screen_load(self) -> "BaseScreen":
        """Aguarda tela carregar completamente (activity + elementos chave)"""
        if self.config.activity_name:
            assert self.wait_for_activity(), f"{self.screen_name}: Activity {self.config.activity_name} não carregou"
        return self

    def wait_for_condition(self, condition: Callable[[], bool], timeout: int = 10,
                          interval: float = 0.5, message: str = "") -> bool:
        """Aguarda condição customizada"""
        return wait_for_condition(condition, timeout, interval, message)

    # =========================================================================
    # ACTIONS BÁSICAS (Wrapper com logging/error handling)
    # =========================================================================

    def click(self, selector: str, timeout: int | None = None) -> "BaseScreen":
        """Clica em elemento (com wait implícito)"""
        elem = self.wait_for_element(selector, timeout)
        elem.click()
        return self

    def click_by_coords(self, x: float, y: float) -> "BaseScreen":
        """Clica por coordenadas absolutas (fallback)

        Args:
            x, y: Coordenadas absolutas em pixels
        """
        self.driver.click(x, y)
        return self

    def click_relative(self, rel_x: float, rel_y: float) -> "BaseScreen":
        """Clica por coordenadas relativas (% da tela)

        Args:
            rel_x, rel_y: 0.0 a 1.0 (porcentagem da largura/altura)
        """
        info = self.driver.info
        x = int(info['displayWidth'] * rel_x)
        y = int(info['displayHeight'] * rel_y)
        self.driver.click(x, y)
        return self

    def type_text(self, selector: str, text: str, timeout: int | None = None,
                  hide_keyboard: bool = True) -> "BaseScreen":
        """Digita texto em campo - tenta set_text primeiro (EditText), fallback ADB input"""
        elem = self.wait_for_element(selector, timeout)
        elem.click()
        time.sleep(0.3)

        # Tentar set_text primeiro (funciona bem para EditText)
        try:
            elem.set_text(text)
            time.sleep(0.5)
            # Verificar se texto foi inserido corretamente
            actual = elem.get_text()
            if text.replace('.', '').replace('-', '') in actual.replace('.', '').replace('-', ''):
                if hide_keyboard:
                    self.hide_keyboard()
                return self
        except Exception:
            pass

        # Fallback: ADB input text
        import subprocess
        subprocess.run(['adb', 'shell', 'input', 'text', text], capture_output=True)
        time.sleep(0.5)

        if hide_keyboard:
            self.hide_keyboard()

        return self

    def get_text(self, selector: str, timeout: int | None = None) -> str:
        """Obtém texto de elemento"""
        elem = self.wait_for_element(selector, timeout)
        return elem.get_text()

    def is_element_present(self, selector: str, timeout: int = 2) -> bool:
        """Verifica se elemento existe (sem assert, retorna bool)"""
        try:
            return self.wait_for_element(selector, timeout) is not None
        except AssertionError:
            return False

    def is_element_visible(self, selector: str, timeout: int = 2) -> bool:
        """Verifica se elemento está visível"""
        elem = self.driver(selector)
        return elem.exists and elem.info.get('visible', False)

    def hide_keyboard(self) -> "BaseScreen":
        """Esconde teclado virtual"""
        try:
            self.driver.hide_keyboard()
        except Exception:
            self.driver.press('back')
        return self

    def press_back(self) -> "BaseScreen":
        """Pressiona botão voltar"""
        self.driver.press('back')
        return self

    def press_home(self) -> "BaseScreen":
        """Pressiona botão home"""
        self.driver.press('home')
        return self

    def swipe(self, x1: float, y1: float, x2: float, y2: float,
              duration: float = 0.5) -> "BaseScreen":
        """Swipe por coordenadas absolutas"""
        self.driver.swipe(x1, y1, x2, y2, duration)
        return self

    def swipe_relative(self, rel_x1: float, rel_y1: float,
                       rel_x2: float, rel_y2: float,
                       duration: float = 0.5) -> "BaseScreen":
        """Swipe por coordenadas relativas (% da tela)"""
        info = self.driver.info
        x1 = int(info['displayWidth'] * rel_x1)
        y1 = int(info['displayHeight'] * rel_y1)
        x2 = int(info['displayWidth'] * rel_x2)
        y2 = int(info['displayHeight'] * rel_y2)
        self.driver.swipe(x1, y1, x2, y2, duration)
        return self

    # =========================================================================
    # ASSERTIONS COMUNS (Fluent - retornam self para chaining)
    # =========================================================================

    def assert_element_present(self, selector: str, timeout: int | None = None,
                              message: str = "") -> "BaseScreen":
        """Assert que elemento está presente"""
        elem = self.wait_for_element(selector, timeout)
        assert elem is not None, message or f"{self.screen_name}: Elemento não encontrado: {selector}"
        return self

    def assert_element_text(self, selector: str, expected_text: str,
                           timeout: int | None = None,
                           exact: bool = False,
                           message: str = "") -> "BaseScreen":
        """Assert texto do elemento"""
        elem = self.wait_for_element(selector, timeout)
        assert elem is not None, message or f"{self.screen_name}: Elemento não encontrado: {selector}"
        actual = elem.get_text()
        if exact:
            assert actual == expected_text, message or f"Texto exato esperado: '{expected_text}', encontrado: '{actual}'"
        else:
            assert expected_text in actual, message or f"Texto esperado: '{expected_text}', encontrado: '{actual}'"
        return self

    def assert_element_contains_text(self, selector: str, substring: str,
                                     timeout: int | None = None) -> "BaseScreen":
        """Assert que elemento contém substring"""
        return self.assert_element_text(selector, substring, timeout, exact=False)

    def assert_activity(self, activity: str, timeout: int | None = None) -> "BaseScreen":
        """Assert que activity está no topo"""
        assert self.wait_for_activity(activity, timeout), f"Activity esperada: {activity}"
        return self

    def assert_toast(self, expected_text: str, timeout: float = 5.0) -> "BaseScreen":
        """Assert toast message"""
        toast = self.driver.toast.get_message(timeout, 1.0, expected_text)
        assert toast, f"Toast não apareceu: '{expected_text}'"
        return self

    # =========================================================================
    # SCREENSHOTS & DEBUG
    # =========================================================================

    def take_screenshot(self, name: str | None = None) -> str:
        """Captura screenshot e salva em pasta configurada

        Returns:
            Caminho do arquivo salvo
        """
        self._screenshot_counter += 1
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = name or f"{self.screen_name}_{self._screenshot_counter}_{timestamp}.png"
        filepath = paths.screenshots / filename

        self.driver.screenshot(str(filepath))
        return str(filepath)

    def dump_hierarchy(self, name: str | None = None) -> str:
        """Dump da hierarquia UI para debug"""
        self._screenshot_counter += 1
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = name or f"{self.screen_name}_hierarchy_{self._screenshot_counter}_{timestamp}.xml"
        filepath = paths.logs / filename

        xml = self.driver.dump_hierarchy()
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(xml)
        return str(filepath)

    def debug_print_elements(self, filter_pkg: bool = True) -> None:
        """Print elementos da tela (para debug/exploração)"""
        print(f"\n=== {self.screen_name} Elements ===")
        xml = self.driver.dump_hierarchy()
        import xml.etree.ElementTree as ET
        root = ET.fromstring(xml)

        pkg = self.driver.current_app().get('package', '')

        for elem in root.iter():
            rid = elem.get('resource-id', '')
            cls = elem.get('class', '')
            text = elem.get('text', '')
            desc = elem.get('content-desc', '')
            bounds = elem.get('bounds', '')

            if filter_pkg and pkg and pkg not in rid:
                continue

            if any(x in cls for x in ['EditText', 'Button', 'TextView', 'ImageView', 'ImageButton']):
                print(f"  class={cls} id={rid} text={text[:50]} desc={desc} bounds={bounds}")
        print("=== END ===\n")

    # =========================================================================
    # NAVEGAÇÃO ENTRE TELAS (Pattern: retorna próxima tela)
    # =========================================================================

    def navigate_to(self, screen_class: type[T], *args, **kwargs) -> T:
        """Factory para criar próxima tela (para navegação explícita)"""
        return screen_class(self.driver, *args, **kwargs)

    # =========================================================================
    # LIFECYCLE
    # =========================================================================

    def close_app(self) -> "BaseScreen":
        """Para o app atual"""
        import subprocess
        pkg = self.driver.app_current().get('package', '')
        if pkg:
            subprocess.run(['adb', 'shell', 'am', 'force-stop', pkg], capture_output=True)
        return self

    def restart_app(self, activity: str | None = None) -> "BaseScreen":
        """Reinicia app na activity especificada usando driver uiautomator2 (respeita device serial)"""
        current = self.driver.app_current()
        pkg = current.get('package', '')
        act = activity or self.config.activity_name
        if pkg:
            # Usa driver.app_stop/start que respeita o device serial da conexão
            self.driver.app_stop(pkg)
            time.sleep(1)
            self.driver.app_start(pkg, activity=act)
            time.sleep(3)
            self.wait_for_screen_load()
        return self

    def ensure_app_foreground(self, activity: str | None = None, timeout: int = 10) -> "BaseScreen":
        """Garante que o app está em foreground e na activity esperada.

        Usa uiautomator2 driver.app_start() que traz o app para foreground
        de forma mais confiável que ADB commands.

        Args:
            activity: Activity alvo (opcional, usa config.activity_name)
            timeout: Tempo máximo para aguardar activity

        Returns:
            self para chaining
        """
        target_activity = activity or self.config.activity_name
        if not target_activity:
            return self

        # Traz app para foreground (inicia se não estiver rodando)
        self.driver.app_start(self.driver.current_app().get('package', ''), activity=target_activity)

        # Aguarda activity estar no topo
        import time
        start = time.time()
        while time.time() - start < timeout:
            current = self.driver.app_current()
            current_activity = current.get("activity", "")
            if target_activity in current_activity:
                return self
            time.sleep(0.5)

        # Fallback: force restart
        pkg = self.driver.current_app().get('package', '')
        if pkg:
            self.driver.app_stop(pkg)
            time.sleep(1)
            self.driver.app_start(pkg, activity=target_activity)
            time.sleep(3)
            self.wait_for_screen_load()
        return self

    def ensure_login_screen(self, login_activity: str) -> "BaseScreen":
        """Garante que está na tela de login (para uso em fixtures).

        Se estiver na home, faz logout. Se app em background, traz para foreground.
        Se em outro estado, reinicia app.

        Nota: App usa Single Activity (MainSplitActivity) para login e home.
        A distinção é feita pelos elementos UI visíveis, não pela activity.
        """
        from config.settings import app
        current = self.driver.app_current()
        current_pkg = current.get("package", "")
        current_activity = current.get("activity", "")
        our_package = self.driver.app_current().get('package', '')

        if current_pkg != our_package:
            # App não é o nosso - inicia nosso app
            self.driver.app_start(our_package, activity=login_activity)
            self.wait_for_screen_load()
            return self

        # Verifica se está na tela de login (procura elementos de login)
        # Campo CPF é específico da tela de login - usa texto/hint pois resource-id não existe no emulador
        cpf_field = self.driver(text="CPF / Nome de Usuário")
        if cpf_field.exists:
            # Já está na tela de login
            return self

        # Verifica se está na home (procura elementos de home)
        # Botão logout no toolbar ou saldo são específicos da home - usa texto/unicode
        logout_button = self.driver(text="⏻")
        balance_amount = self.driver(textContains="R$")

        if logout_button.exists or balance_amount.exists:
            # Está na home - tenta logout
            try:
                from screens.home_screen import HomeScreen
                home = HomeScreen(self.driver)
                home.tap_logout()
                self.wait_for_screen_load()
                return self
            except Exception:
                pass  # Fall through para restart

        # Qualquer outro estado - reinicia
        self.restart_app(login_activity)
        return self


# =============================================================================
# MIXINS PARA FUNCIONALIDADES COMUNS
# =============================================================================

class HasToolbarMixin:
    """Mixin para telas com toolbar (logout, título)"""

    @property
    @abstractmethod
    def locators(self) -> Any:
        pass

    def tap_logout(self) -> "BaseScreen":
        """Clica no botão logout do toolbar (navigationIcon)"""
        self.click(self.locators.logout_button)
        return self

    def assert_toolbar_visible(self) -> "BaseScreen":
        """Assert toolbar visível"""
        # Verifica pelo menos um elemento do toolbar
        return self.assert_element_present(self.locators.logout_button)


class HasBottomNavMixin:
    """Mixin para telas com Bottom Navigation"""

    @property
    @abstractmethod
    def locators(self) -> Any:
        pass

    def tap_nav_inicio(self) -> "BaseScreen":
        self.click(self.locators.nav_inicio)
        return self

    def tap_nav_pix(self) -> "BaseScreen":
        self.click(self.locators.nav_pix)
        return self

    def tap_nav_cartoes(self) -> "BaseScreen":
        self.click(self.locators.nav_cartoes)
        return self

    def tap_nav_investir(self) -> "BaseScreen":
        self.click(self.locators.nav_investir)
        return self

    def tap_nav_menu(self) -> "BaseScreen":
        self.click(self.locators.nav_menu)
        return self

    def assert_bottom_nav_visible(self) -> "BaseScreen":
        """Assert bottom navigation visível"""
        self.assert_element_present(self.locators.bottom_navigation)
        self.assert_element_present(self.locators.nav_inicio)
        self.assert_element_present(self.locators.nav_pix)
        return self


class ScrollableMixin:
    """Mixin para telas com scroll (RecyclerView, NestedScrollView)"""

    def scroll_down(self, steps: int = 1) -> "BaseScreen":
        """Scroll para baixo"""
        for _ in range(steps):
            self.swipe_relative(0.5, 0.7, 0.5, 0.3)
            time.sleep(0.3)
        return self

    def scroll_up(self, steps: int = 1) -> "BaseScreen":
        """Scroll para cima"""
        for _ in range(steps):
            self.swipe_relative(0.5, 0.3, 0.5, 0.7)
            time.sleep(0.3)
        return self

    def scroll_to_text(self, text: str, max_swipes: int = 10) -> bool:
        """Scroll até encontrar texto"""
        for _ in range(max_swipes):
            if self.is_element_present(f'//*[@text="{text}"]'):
                return True
            self.scroll_down()
        return False
