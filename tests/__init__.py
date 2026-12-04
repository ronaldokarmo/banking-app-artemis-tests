"""Tests Package - Testes da Nova Arquitetura
=============================================

Testes organizados por categoria:
- test_login.py: Testes Login (Screen Objects + parametrize data-driven)
- test_home.py: Testes Home/Dashboard (Screen Objects)
- test_login_artemis.py: Testes ARTEMIS (Flash/Pro + TaskBuilder)

Markers:
- @pytest.mark.ui: Testes UIAutomator2 (Screen Objects)
- @pytest.mark.flash: Testes ARTEMIS Flash
- @pytest.mark.pro: Testes ARTEMIS Pro
- @pytest.mark.slow: Testes lentos
- @pytest.mark.integration: Testes integração completos

Uso:
    pytest tests/artemis/tests/test_login.py -v -m ui
    pytest tests/artemis/tests/test_login_artemis.py -v -m flash
    pytest tests/artemis/tests/test_login_artemis.py -v -m pro
"""

# Testes auto-descobertos pelo pytest
__all__ = []
