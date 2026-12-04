#!/usr/bin/env python3
"""
Pytest Configuration - BankingApp ARTEMIS Tests
================================================

Root conftest.py - clean entry point that delegates to fixtures package.
All fixtures are defined in fixtures/conftest.py using the new architecture.

This file only handles:
- Pytest configuration hooks
- Command line options
- Markers registration
- Global setup/teardown
"""

import os
from pathlib import Path

import pytest

# ============================================================================
# PYTEST CONFIGURATION HOOKS
# ============================================================================

def pytest_configure(config):
    """Configuração inicial do pytest - registra markers customizados."""
    markers = [
        ("artemis", "teste requer ARTEMIS MCP server"),
        ("device", "teste requer device físico conectado"),
        ("slow", "teste de execução longa (>30s)"),
        ("regression", "teste de regressão completa"),
        ("smoke", "teste rápido de fumaça (<10s)"),
        ("flash", "ARTEMIS Flash mode (reativo, rápido)"),
        ("pro", "ARTEMIS Pro mode (planejado, checkpoints)"),
        ("ui", "teste UIAutomator2 direto (Screen Objects)"),
        ("integration", "teste integrando Screen Objects + ARTEMIS"),
    ]
    for name, description in markers:
        config.addinivalue_line("markers", f"{name}: {description}")


def pytest_addoption(parser):
    """Opções de linha de comando customizadas para ARTEMIS."""
    parser.addoption(
        "--device-serial",
        action="store",
        default=os.getenv("ARTEMIS_DEVICE", "L3AXB601B0748ZL"),
        help="Serial do device Android (ex: L3AXB601B0748ZL)",
    )
    parser.addoption(
        "--artemis-mode",
        action="store",
        default=os.getenv("ARTEMIS_MODE", "flash"),
        choices=["flash", "pro"],
        help="Modo ARTEMIS: flash (rápido) ou pro (completo com checkpoints)",
    )
    parser.addoption(
        "--verification-level",
        action="store",
        default=os.getenv("ARTEMIS_VERIFICATION", "checkpoints"),
        choices=["off", "final", "checkpoints", "strict"],
        help="Nível de verificação do ARTEMIS Pro",
    )
    parser.addoption(
        "--artemis-host",
        action="store",
        default=os.getenv("ARTEMIS_HOST", "localhost"),
        help="Host do servidor MCP ARTEMIS",
    )
    parser.addoption(
        "--artemis-port",
        action="store",
        default=os.getenv("ARTEMIS_PORT", "8080"),
        help="Porta do servidor MCP ARTEMIS",
    )
    parser.addoption(
        "--report-dir",
        action="store",
        default=os.getenv("ARTEMIS_REPORT_DIR", "reports"),
        help="Diretório para relatórios HTML/Allure",
    )
    parser.addoption(
        "--screenshots-dir",
        action="store",
        default=os.getenv("ARTEMIS_SCREENSHOTS_DIR", "screenshots"),
        help="Diretório para screenshots de falha",
    )


# ============================================================================
# SESSION FIXTURES (configuração global)
# ============================================================================

@pytest.fixture(scope="session")
def device_serial(pytestconfig) -> str:
    """Serial do device Android."""
    return pytestconfig.getoption("--device-serial")


@pytest.fixture(scope="session")
def artemis_mode(pytestconfig) -> str:
    """Modo ARTEMIS (flash/pro)."""
    return pytestconfig.getoption("--artemis-mode")


@pytest.fixture(scope="session")
def verification_level(pytestconfig) -> str:
    """Nível de verificação do ARTEMIS Pro."""
    return pytestconfig.getoption("--verification-level")


@pytest.fixture(scope="session")
def artemis_host(pytestconfig) -> str:
    """Host do servidor MCP ARTEMIS."""
    return pytestconfig.getoption("--artemis-host")


@pytest.fixture(scope="session")
def artemis_port(pytestconfig) -> str:
    """Porta do servidor MCP ARTEMIS."""
    return pytestconfig.getoption("--artemis-port")


@pytest.fixture(scope="session")
def report_dir(pytestconfig) -> Path:
    """Diretório para relatórios."""
    return Path(pytestconfig.getoption("--report-dir"))


@pytest.fixture(scope="session")
def screenshots_dir(pytestconfig) -> Path:
    """Diretório para screenshots."""
    return Path(pytestconfig.getoption("--screenshots-dir"))


# ============================================================================
# GLOBAL SETUP/TEARDOWN
# ============================================================================

@pytest.fixture(scope="session", autouse=True)
def check_device_connection(device_serial):
    """Verifica se device está conectado antes dos testes (autouse)."""
    import subprocess
    try:
        result = subprocess.run(
            ["adb", "devices"],
            capture_output=True, text=True, timeout=10
        )
        if device_serial not in result.stdout:
            pytest.skip(
                f"Device {device_serial} não encontrado. "
                f"Conecte o device e autorize USB debugging.\n"
                f"Devices disponíveis:\n{result.stdout}"
            )
        print(f"\n✅ Device {device_serial} conectado e autorizado")
    except FileNotFoundError:
        pytest.skip("ADB não encontrado no PATH. Instale Android SDK platform-tools.")
    except subprocess.TimeoutExpired:
        pytest.skip("Timeout ao executar 'adb devices'")


@pytest.fixture(scope="session", autouse=True)
def ensure_directories(report_dir, screenshots_dir):
    """Garante que diretórios de output existem."""
    report_dir.mkdir(parents=True, exist_ok=True)
    screenshots_dir.mkdir(parents=True, exist_ok=True)


# ============================================================================
# HOOKS PARA RELATÓRIOS E EVIDÊNCIAS
# ============================================================================

def pytest_runtest_makereport(item, call):
    """Hook para capturar informações extras no relatório."""
    if call.when == "call":
        if hasattr(item, "funcargs") and "device_serial" in item.funcargs:
            item.user_properties.append(("device", item.funcargs["device_serial"]))
        if hasattr(item, "funcargs") and "artemis_mode" in item.funcargs:
            item.user_properties.append(("artemis_mode", item.funcargs["artemis_mode"]))


def pytest_sessionfinish(session, exitstatus):
    """Hook executado ao final da sessão de testes."""
    print(f"\n{'='*60}")
    print(f"Sessão de testes finalizada - Exit status: {exitstatus}")
    print(f"{'='*60}")


# ============================================================================
# EXPORTAÇÃO DE FIXTURES DO PACOTE fixtures
# ============================================================================
# As fixtures reais (driver, login_screen, home_screen, artemis_runner, etc.)
# estão definidas em fixtures/conftest.py e são automaticamente descobertas
# pelo pytest porque fixtures/ é um pacote Python (tem __init__.py).
#
# Para usar: basta importar as fixtures nos testes:
#   def test_algo(self, login_screen, artemis_runner):
#       ...
#
# Não é necessário redefinir aqui - pytest encontra automaticamente.
