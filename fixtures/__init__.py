"""Fixtures Package - Fixtures Pytest Centrais
==============================================

Fixtures reutilizáveis para todos os testes:
- driver: UIAutomator2 device (session scope)
- login_screen/home_screen: Screen Objects (function scope)
- logged_in_home: HomeScreen já logado
- artemis_runner: Wrapper execução ARTEMIS
- cleanup automático: screenshots em falha

Uso:
    # Em testes, apenas declare o fixture como parâmetro
    def test_login(self, login_screen):
        home = login_screen.login_with_credentials(VALID_USER)
        ...
"""

# Fixtures são auto-descobertas pelo pytest via conftest.py
# Este arquivo apenas marca o pacote

__all__ = []
