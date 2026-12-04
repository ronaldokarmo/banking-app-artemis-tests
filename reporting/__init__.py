"""Reporting Package - Relatórios e Evidências
=============================================

Infraestrutura de relatórios:
- allure_helpers.py: Integração Allure (steps, screenshots, anexos)
- html_reporter.py: Report HTML standalone (sem dependência Allure)

Uso:
    from reporting import AllureHelper, HTMLReporter

    # Allure
    AllureHelper.step("Login", login_screen.login, cpf, pwd)
    AllureHelper.attach_screenshot("Home", driver)

    # HTML Standalone
    reporter = HTMLReporter(paths.reports)
    reporter.add_result(TestResult(...))
    report_path = reporter.generate()
"""

from reporting.allure_helpers import AllureHelper, allure_test
from reporting.html_reporter import HTMLReporter, TestResult

__all__ = [
    "AllureHelper",
    "allure_test",
    "HTMLReporter",
    "TestResult",
]
