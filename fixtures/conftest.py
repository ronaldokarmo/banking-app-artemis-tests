"""Fixtures Pytest Centrais - Nova Arquitetura
=============================================

Substitui conftest.py legacy acoplado. Fixtures isoladas, reutilizáveis,
com scopes apropriados e cleanup automático.

Fixtures Disponíveis:
- driver (session): UIAutomator2 device conectado
- login_screen (function): LoginScreen fresh
- home_screen (function): HomeScreen fresh (requer navegação manual)
- logged_in_home (function): HomeScreen já logado com VALID_USER
- artemis_runner (session): Wrapper execução ARTEMIS Flash/Pro
- cleanup_screenshots (function, autouse): Screenshot em falha
"""

import time
from collections.abc import Generator
from contextlib import suppress
from datetime import datetime

import pytest
import uiautomator2 as u2

# Imports da nova arquitetura
from config.settings import app, device, get_device_info, paths, validate_environment
from config.test_data import (
    EXPECTED,
    VALID_USER,
    credentials_to_parametrize,
    get_invalid_credentials,
)
from core.artemis_runner import ArtemisResult, ArtemisRunner
from screens import HomeScreen, LoginScreen
from screens.base_screen import ScreenConfig
from utils.wait_helpers import DefaultTimeouts

# =========================================================================
# FIXTURE: DRIVER (Session Scope - Caro de Criar)
# =========================================================================

@pytest.fixture(scope="session")
def driver(device_serial: str) -> Generator[u2.Device, None, None]:
    """Device UIAutomator2 conectado (session scope).

    Conecta uma vez por sessão de teste. Usa device_serial do pytest fixture.
    Valida ambiente antes de conectar.
    """
    # Valida ambiente (ADB, device, app instalado) - usa serial do pytest
    import subprocess
    try:
        result = subprocess.run(
            ["adb", "-s", device_serial, "shell", "pm", "list", "packages", app.package],
            capture_output=True, text=True, timeout=10
        )
        if app.package not in result.stdout:
            pytest.skip(f"App {app.package} não instalado no device {device_serial}")
    except Exception as e:
        pytest.skip(f"Não foi possível verificar app no device: {e}")

    # Conecta ao device
    d = u2.connect(device_serial)

    # Verifica conexão
    info = d.info
    assert info, f"Não conectou no device {device_serial}"

    # Info do device no log
    print(f"\n📱 Device conectado: {get_device_info()}")

    yield d

    # Cleanup opcional: não desconectar (pode ser usado por outros testes)
    # d.disconnect()  # Comentado intencionalmente


# =========================================================================
# FIXTURE: ENSURE_APP_FOREGROUND (Function Scope, Auto-use)
# =========================================================================

@pytest.fixture(scope="function", autouse=True)
def ensure_app_foreground(driver: u2.Device) -> Generator[None, None, None]:
    """Garante que o app está em foreground antes de cada teste.

    Auto-use: executa automaticamente antes de cada teste.
    Traz o app para foreground usando uiautomator2 driver.app_start().
    """
    pkg = app.package
    current = driver.app_current()

    if current.get("package") != pkg:
        # App não está em foreground - traz para frente
        driver.app_start(pkg, activity=app.login_activity)
        time.sleep(2)  # Aguarda app iniciar
    elif app.login_activity not in current.get("activity", "") and app.home_activity not in current.get("activity", ""):
        # App está em foreground mas em activity desconhecida - reinicia
        driver.app_stop(pkg)
        time.sleep(1)
        driver.app_start(pkg, activity=app.login_activity)
        time.sleep(2)

    yield

    # Cleanup pós-teste: não faz nada aqui (cada fixture cuida do seu estado)
    pass


# =========================================================================
# FIXTURE: LOGIN_SCREEN (Function Scope - Estado Limpo)
# =========================================================================

@pytest.fixture(scope="function")
def login_screen(driver: u2.Device) -> Generator[LoginScreen, None, None]:
    """LoginScreen fresh para cada teste.

    Garante que app está na tela de login (MainSplitActivity).
    Usa verify_on_load=False no construtor e delega wait para ensure_login_screen().
    """
    # Cria LoginScreen com verify_on_load=False para evitar wait no __init__
    screen_config = ScreenConfig(
        activity_name=app.login_activity,
        expected_orientation="landscape",
        load_timeout=DefaultTimeouts.APP_LAUNCH,
        verify_on_load=False  # Importante: delegamos para o fixture
    )
    screen = LoginScreen(driver, config=screen_config)

    # Garante tela de login usando método robusto da BaseScreen (espera activity + elementos)
    screen.ensure_login_screen(app.login_activity)
    screen.assert_is_displayed()

    yield screen

    # Cleanup: garante campos limpos para próximo teste
    with suppress(Exception):
        screen.clear_fields()


# =========================================================================
# FIXTURE: HOME_SCREEN (Function Scope - Estado Conhecido)
# =========================================================================

@pytest.fixture(scope="function")
def home_screen(driver: u2.Device) -> HomeScreen:
    """HomeScreen fresh - garante app em foreground na home activity.

    Se não estiver na home, retorna HomeScreen mesmo assim (teste deve navegar).
    Use logged_in_home se precisa já logado.
    """
    screen = HomeScreen(driver)
    # Garante app em foreground (pode estar na login ou home)
    screen.ensure_app_foreground(app.home_activity)
    return screen


# =========================================================================
# FIXTURE: LOGGED_IN_HOME (Function Scope - Já Logado)
# =========================================================================

@pytest.fixture(scope="function")
def logged_in_home(login_screen: LoginScreen) -> Generator[HomeScreen, None, None]:
    """HomeScreen já logada com usuário válido.

    Faz login via Screen Object e retorna HomeScreen pronta para uso.
    Cleanup: faz logout ao final.

    Inclui retry logic para lidar com instabilidade de device/conexão.
    """
    max_retries = 3
    last_error = None

    for attempt in range(max_retries):
        try:
            home = login_screen.login_with_credentials(VALID_USER)

            # Aguarda elementos-chave da home com timeout maior e retry
            # O balance_amount pode demorar para aparecer após login
            from screens.elements import home as home_elements
            from utils.wait_helpers import DefaultTimeouts, wait_for_element

            # Aguarda balance_amount explicitamente (pode demorar após transição)
            wait_for_element(
                login_screen.driver,
                login_screen.driver(resourceId=home_elements.balance_amount),
                DefaultTimeouts.ACTIVITY_TRANSITION * 2  # 10s ao invés de 5s
            )

            home.assert_is_displayed()
            home.assert_balance_visible(EXPECTED.balance_amount)

            yield home
            return  # Sucesso - sai da função

        except Exception as e:
            last_error = e
            print(f"\n⚠️ Tentativa {attempt + 1}/{max_retries} falhou no logged_in_home: {e}")
            if attempt < max_retries - 1:
                # Tenta recuperar: reinicia app
                try:
                    login_screen.driver.app_stop(app.package)
                    time.sleep(2)
                    login_screen.driver.app_start(app.package, activity=app.login_activity)
                    time.sleep(3)
                    # Re-verifica tela de login
                    login_screen.ensure_login_screen(app.login_activity)
                    login_screen.assert_is_displayed()
                except Exception as recovery_error:
                    print(f"  Recuperação falhou: {recovery_error}")
            time.sleep(2)

    # Se chegou aqui, todas tentativas falharam
    pytest.fail(f"logged_in_home falhou após {max_retries} tentativas: {last_error}")

    # Cleanup: logout para deixar estado limpo
    try:
        login = home.tap_logout()
        login.assert_is_displayed()
        login.assert_fields_cleared()
    except Exception:
        # Se falhar logout, reinicia app para próximo teste
        login_screen.driver.app_stop(app.package)
        time.sleep(1)
        login_screen.driver.app_start(app.package, activity=app.login_activity)
        time.sleep(2)


# =========================================================================
# FIXTURE: ARTEMIS_RUNNER (Session Scope)
# =========================================================================

@pytest.fixture(scope="session")
def artemis_runner() -> Generator[ArtemisRunner, None, None]:
    """Wrapper para execução de tasks ARTEMIS (Flash/Pro).

    Gerencia output_dir, device_serial, coleta de evidências.
    """
    runner = ArtemisRunner(
        device_serial=device.serial,
        output_dir=paths.traces
    )

    yield runner

    # Cleanup opcional
    # runner.cleanup()


# =========================================================================
# FIXTURE: LOGGED_IN_ARTEMIS (Function Scope - Para Testes ARTEMIS)
# =========================================================================

@pytest.fixture(scope="function")
def logged_in_artemis(artemis_runner: ArtemisRunner) -> Generator[ArtemisResult, None, None]:
    """Executa login via ARTEMIS e retorna resultado para testes subsequentes.

    Útil para testes que precisam estado logado via ARTEMIS (não Screen Objects).
    """
    from tasks.login_tasks import LOGIN_VALIDO_MINIMAL

    result = artemis_runner.run_flash(LOGIN_VALIDO_MINIMAL)
    assert result.success, f"Login ARTEMIS falhou: {result.error}"

    yield result

    # Cleanup: logout via ARTEMIS
    from tasks.login_tasks import LOGOUT_MINIMAL
    artemis_runner.run_flash(LOGOUT_MINIMAL)


# =========================================================================
# FIXTURE: CLEANUP SCREENSHOTS (Auto-use, Function Scope)
# =========================================================================

@pytest.fixture(scope="function", autouse=True)
def cleanup_screenshots(request: pytest.FixtureRequest, driver: u2.Device) -> Generator[None, None, None]:
    """Screenshot automático em falha de teste.

    Salva em paths.screenshots com nome baseado no teste.
    """
    yield  # Executa o teste

    # Só captura se teste falhou - usa getattr para acesso seguro
    rep_call = getattr(request.node, "rep_call", None)
    if rep_call and rep_call.failed:
        test_name = request.node.name.replace("[", "_").replace("]", "_").replace("/", "_")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"FAIL_{test_name}_{timestamp}.png"
        filepath = paths.screenshots / filename

        try:
            driver.screenshot(str(filepath))
            print(f"\n📸 Screenshot de falha salvo: {filepath}")

            # Anexa ao Allure se disponível
            try:
                import allure
                from allure_commons.types import AttachmentType
                allure.attach.file(str(filepath), name=f"Falha: {test_name}", attachment_type=AttachmentType.PNG)
            except ImportError:
                pass
        except Exception as e:
            print(f"\n⚠️ Falha ao capturar screenshot: {e}")


# Hook para acessar rep_call no fixture autouse
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    """Captura resultado do teste para uso em fixtures autouse."""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)


# =========================================================================
# FIXTURES PARAMETRIZADAS (Data-Driven)
# =========================================================================

@pytest.fixture(params=credentials_to_parametrize(get_invalid_credentials()))
def invalid_credentials(request) -> dict:
    """Fixture parametrizada com credenciais inválidas.

    Retorna dict: {"cpf": "...", "password": "...", "description": "..."}
    """
    return request.param


@pytest.fixture(params=[
    ("cpf_invalido", "111.111.111-11", "1234"),
    ("senha_invalida", "123.456.789-00", "9999"),
    ("ambos_invalidos", "999.999.999-99", "0000"),
    ("cpf_vazio", "", "1234"),
    ("senha_vazia", "123.456.789-00", ""),
])
def invalid_login_scenario(request) -> tuple:
    """Cenários de login inválido parametrizados.

    Retorna tupla: (nome_cenario, cpf, senha)
    """
    return request.param


# =========================================================================
# FIXTURES DE CONFIGURAÇÃO (Para testes que precisam valores)
# =========================================================================

@pytest.fixture(scope="session")
def test_config() -> dict:
    """Configuração de teste consolidada para acesso fácil."""
    return {
        "device_serial": device.serial,
        "app_package": app.package,
        "login_activity": app.login_activity,
        "home_activity": app.home_activity,
        "valid_user": {"cpf": VALID_USER.cpf, "password": VALID_USER.password},
        "expected_balance": EXPECTED.balance_amount,
        "expected_welcome": EXPECTED.welcome_title,
        "error_toast": EXPECTED.error_toast,
        "error_password": EXPECTED.error_password_field,
        "screenshots_dir": str(paths.screenshots),
        "reports_dir": str(paths.reports),
        "traces_dir": str(paths.traces),
    }


# =========================================================================
# MARKERS PYTEST (Definição para --markers)
# =========================================================================

def pytest_configure(config: pytest.Config):
    """Registra markers customizados."""
    config.addinivalue_line("markers", "flash: Testes ARTEMIS modo Flash (rápido)")
    config.addinivalue_line("markers", "pro: Testes ARTEMIS modo Pro (checkpoints)")
    config.addinivalue_line("markers", "slow: Testes lentos (>30s)")
    config.addinivalue_line("markers", "ui: Testes UIAutomator2 direto (Screen Objects)")
    config.addinivalue_line("markers", "integration: Testes de integração completos")


# =========================================================================
# HELPERS PARA TESTES
# =========================================================================

def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]):
    """Adiciona markers automaticamente baseados em localização/nome."""
    for item in items:
        # Testes em test_login_artemis.py -> markers flash/pro
        if "test_login_artemis" in str(item.fspath):
            if "flash" in item.name.lower() or "Flash" in item.name:
                item.add_marker(pytest.mark.flash)
            elif "pro" in item.name.lower() or "Pro" in item.name:
                item.add_marker(pytest.mark.pro)

        # Testes em test_login.py, test_home.py -> marker ui
        if "test_login" in str(item.fspath) or "test_home" in str(item.fspath):
            item.add_marker(pytest.mark.ui)

        # Testes parametrizados com muitos casos -> slow
        if "parametrize" in str(item.fspath) and len(list(item.iter_markers("parametrize"))) > 0:
            # Heurística simples
            pass


# =========================================================================
# EXPORTS PARA USO DIRETO EM TESTES
# =========================================================================

__all__ = [
    # Fixtures principais
    "driver",
    "login_screen",
    "home_screen",
    "logged_in_home",
    "artemis_runner",
    "logged_in_artemis",

    # Fixtures parametrizadas
    "invalid_credentials",
    "invalid_login_scenario",

    # Config
    "test_config",
]
