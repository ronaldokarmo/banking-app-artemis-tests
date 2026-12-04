"""Allure Helpers - Integração Allure Reports
============================================

Helpers para enriquecer relatórios Allure com:
- Steps nomeados com screenshot automático em falha
- Anexos: screenshots, JSON, texto, HTML
- Decoradores para configurar testes

Requer: pip install allure-pytest allure-python-commons
Uso: pytest --alluredir=reports/allure && allure serve reports/allure
"""

import json
from collections.abc import Callable
from functools import wraps
from pathlib import Path
from typing import Any

import allure
from allure_commons.types import AttachmentType


class AllureHelper:
    """Helpers estáticos para Allure."""

    # ---------------------------------------------------------------------
    # STEPS
    # ---------------------------------------------------------------------

    @staticmethod
    def step(name: str, func: Callable, *args, **kwargs) -> Any:
        """Executa função dentro de step Allure com screenshot automático em falha.

        Uso:
            AllureHelper.step("Login válido", login_screen.login, cpf, pwd)
            AllureHelper.step("Valida saldo", home.assert_balance_visible, "R$ 12.345,67")
        """
        with allure.step(name):
            try:
                return func(*args, **kwargs)
            except Exception:
                # Tenta capturar screenshot do driver se disponível
                driver = kwargs.get('driver') or (args[0] if args and hasattr(args[0], 'screenshot') else None)
                if driver:
                    AllureHelper.attach_screenshot(f"Falha: {name}", driver=driver)
                raise

    @staticmethod
    def step_with_driver(name: str, driver, func: Callable, *args, **kwargs) -> Any:
        """Step explícito com driver para screenshot."""
        with allure.step(name):
            try:
                return func(*args, **kwargs)
            except Exception:
                AllureHelper.attach_screenshot(f"Falha: {name}", driver=driver)
                raise

    # ---------------------------------------------------------------------
    # ANEXOS (Attachments)
    # ---------------------------------------------------------------------

    @staticmethod
    def attach_screenshot(name: str, driver=None, path: Path = None,
                          full_page: bool = True) -> None:
        """Anexa screenshot ao relatório Allure.

        Args:
            name: Nome do anexo
            driver: UIAutomator2 device (para screenshot ao vivo)
            path: Path para arquivo PNG existente
            full_page: Se True, screenshot full page
        """
        if path and path.exists():
            allure.attach.file(
                str(path),
                name=name,
                attachment_type=AttachmentType.PNG,
                extension=".png"
            )
        elif driver:
            try:
                png_bytes = driver.screenshot(format="raw")
                allure.attach(
                    png_bytes,
                    name=name,
                    attachment_type=AttachmentType.PNG,
                    extension=".png"
                )
            except Exception as e:
                allure.attach(
                    f"Erro ao capturar screenshot: {e}",
                    name=f"{name}_error",
                    attachment_type=AttachmentType.TEXT
                )

    @staticmethod
    def attach_json(name: str, data: dict[str, Any], indent: int = 2) -> None:
        """Anexa JSON formatado (ex: task ARTEMIS, resultado, config)."""
        allure.attach(
            json.dumps(data, indent=indent, ensure_ascii=False, default=str),
            name=name,
            attachment_type=AttachmentType.JSON,
            extension=".json"
        )

    @staticmethod
    def attach_text(name: str, text: str) -> None:
        """Anexa texto simples (ex: task string, log, erro)."""
        allure.attach(
            text,
            name=name,
            attachment_type=AttachmentType.TEXT,
            extension=".txt"
        )

    @staticmethod
    def attach_html(name: str, html: str) -> None:
        """Anexa HTML (ex: report fragment, task renderizado)."""
        allure.attach(
            html,
            name=name,
            attachment_type=AttachmentType.HTML,
            extension=".html"
        )

    @staticmethod
    def attach_file(path: Path, name: str = None,
                    attachment_type: AttachmentType = None) -> None:
        """Anexa arquivo genérico."""
        allure.attach.file(
            str(path),
            name=name or path.name,
            attachment_type=attachment_type or AttachmentType.TEXT
        )

    # ---------------------------------------------------------------------
    # ANEXOS ESPECÍFICOS ARTEMIS
    # ---------------------------------------------------------------------

    @staticmethod
    def attach_artemis_task(task_string: str, name: str = "ARTEMIS Task") -> None:
        """Anexa task ARTEMIS como texto formatado."""
        AllureHelper.attach_text(name, task_string)

    @staticmethod
    def attach_artemis_result(result, name: str = "ARTEMIS Result") -> None:
        """Anexa resultado ARTEMIS como JSON."""
        if hasattr(result, 'to_dict'):
            AllureHelper.attach_json(name, result.to_dict())
        else:
            AllureHelper.attach_json(name, result)

    @staticmethod
    def attach_artemis_checkpoints(checkpoints: list, name: str = "Checkpoints") -> None:
        """Anexa lista de checkpoints."""
        data = [
            {"name": cp.name, "passed": cp.passed, "details": cp.details}
            for cp in checkpoints
        ]
        AllureHelper.attach_json(name, {"checkpoints": data})

    # ---------------------------------------------------------------------
    # METADADOS TESTE
    # ---------------------------------------------------------------------

    @staticmethod
    def set_test_metadata(
        feature: str = None,
        story: str = None,
        severity: str = "normal",
        owner: str = None,
        tags: list[str] = None,
        description: str = None
    ) -> None:
        """Define metadados do teste Allure (chamar no início do teste)."""
        if feature:
            allure.dynamic.feature(feature)
        if story:
            allure.dynamic.story(story)
        if severity:
            allure.dynamic.severity(severity)
        if owner:
            allure.dynamic.label("owner", owner)
        if tags:
            for tag in tags:
                allure.dynamic.tag(tag)
        if description:
            allure.dynamic.description(description)

    @staticmethod
    def add_parameter(name: str, value: Any) -> None:
        """Adiciona parâmetro ao teste (para testes parametrizados)."""
        allure.dynamic.parameter(name, str(value))

    @staticmethod
    def add_link(url: str, name: str = None, link_type: str = "link") -> None:
        """Adiciona link externo (ex: Jira, Confluence, PR)."""
        allure.dynamic.link(url, name=name or url, link_type=link_type)


# =========================================================================
# DECORADORES
# =========================================================================

def allure_test(
    title: str = None,
    feature: str = None,
    story: str = None,
    severity: str = "normal",
    owner: str = None,
    tags: list[str] = None,
    description: str = None
):
    """Decorador para configurar metadados Allure no teste.

    Uso:
        @allure_test(
            title="Login válido retorna Home",
            feature="Autenticação",
            story="Login happy path",
            severity="critical",
            tags=["ui", "smoke"]
        )
        def test_login(self, login_screen):
            ...
    """
    def decorator(func):
        if title:
            func = allure.title(title)(func)
        if feature:
            func = allure.feature(feature)(func)
        if story:
            func = allure.story(story)(func)
        if severity:
            func = allure.severity(severity)(func)
        if owner:
            func = allure.label("owner", owner)(func)
        if tags:
            for tag in tags:
                func = allure.tag(tag)(func)
        if description:
            func = allure.description(description)(func)
        return func
    return decorator


def allure_step(name: str):
    """Decorador para transformar função em step Allure.

    Uso:
        @allure_step("Digita CPF")
        def enter_cpf(self, cpf):
            self.type_text(self.locators.cpf_field, cpf)
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            with allure.step(name):
                return func(*args, **kwargs)
        return wrapper
    return decorator


# =========================================================================
# CONTEXT MANAGERS PARA STEPS COMPOSTOS
# =========================================================================

class AllureStepContext:
    """Context manager para steps aninhados com cleanup automático."""

    def __init__(self, name: str, driver=None):
        self.name = name
        self.driver = driver
        self.step_context = None

    def __enter__(self):
        self.step_context = allure.step(self.name)
        self.step_context.__enter__()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None and self.driver:
            # Falha: anexa screenshot
            AllureHelper.attach_screenshot(f"Falha: {self.name}", driver=self.driver)
        self.step_context.__exit__(exc_type, exc_val, exc_tb)

    def attach(self, name: str, data: Any, attachment_type: AttachmentType = AttachmentType.TEXT):
        """Anexa dado dentro do step."""
        if attachment_type == AttachmentType.JSON:
            AllureHelper.attach_json(name, data)
        elif attachment_type == AttachmentType.TEXT:
            AllureHelper.attach_text(name, str(data))
        elif attachment_type == AttachmentType.PNG:
            AllureHelper.attach_screenshot(name, driver=self.driver)


# =========================================================================
# HELPERS PARA SCREEN OBJECTS
# =========================================================================

def allure_screen_action(screen_method_name: str):
    """Decorador para métodos de Screen Object virar step Allure automaticamente.

    Uso na classe:
        @allure_screen_action("enter_cpf")
        def enter_cpf(self, cpf): ...
    """
    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            step_name = f"{self.screen_name}.{screen_method_name}"
            with allure.step(step_name):
                try:
                    return func(self, *args, **kwargs)
                except Exception:
                    # Tenta screenshot do driver da screen
                    if hasattr(self, 'driver'):
                        AllureHelper.attach_screenshot(f"Falha: {step_name}", driver=self.driver)
                    raise
        return wrapper
    return decorator


# =========================================================================
# EXEMPLO DE USO EM TESTES
# =========================================================================

"""
# Exemplo 1: Step simples
def test_login(self, login_screen):
    AllureHelper.step("Login válido", login_screen.login, "123.456.789-00", "1234")

# Exemplo 2: Step com driver para screenshot
def test_login(self, login_screen):
    AllureHelper.step_with_driver("Login", login_screen.driver, login_screen.login, "123", "1234")

# Exemplo 3: Decorador no teste
@allure_test(title="Login válido", feature="Auth", severity="critical")
def test_login(self, login_screen):
    home = login_screen.login("123.456.789-00", "1234")
    home.assert_balance_visible("R$ 12.345,67")

# Exemplo 4: Anexos ARTEMIS
def test_artemis_login(self, artemis_runner):
    task = LOGIN_VALIDO
    AllureHelper.attach_artemis_task(task)
    result = artemis_runner.run_flash(task)
    AllureHelper.attach_artemis_result(result)
    assert result.success
"""
