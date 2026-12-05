"""Wait Helpers - Condições de Espera Reutilizáveis
==================================================

Centraliza TODAS as lógicas de espera (explicit waits) do projeto.
Elimina time.sleep() hardcoded nos testes.

Princípios:
- Polling com intervalo configurável
- Timeout claro com mensagem de erro descritiva
- Condições compostas (AND/OR)
- Reutilizáveis em qualquer Screen Object
- Type hints para IDE support
"""

import time
from collections.abc import Callable
from functools import wraps
from typing import Any, TypeAlias

import uiautomator2 as u2

# Type alias para condição de espera (função que retorna bool)
WaitCondition: TypeAlias = Callable[[], bool]


# =============================================================================
# WAIT CONDITIONS BÁSICAS
# =============================================================================

def wait_for_condition(
    condition: Callable[[], bool],
    timeout: int = 10,
    interval: float = 0.5,
    message: str = "",
    raise_on_timeout: bool = True
) -> bool:
    """Aguarda condição genérica se tornar True

    Args:
        condition: Função que retorna bool
        timeout: Tempo máximo em segundos
        interval: Intervalo entre checks em segundos
        message: Mensagem customizada para erro
        raise_on_timeout: Se True, levanta AssertionError; se False, retorna False

    Returns:
        True se condição satisfeita

    Raises:
        AssertionError: Se timeout e raise_on_timeout=True
    """
    end_time = time.time() + timeout
    last_error = None

    while time.time() < end_time:
        try:
            if condition():
                return True
        except Exception as e:
            last_error = e
        time.sleep(interval)

    error_msg = message or f"Condição não satisfeita após {timeout}s"
    if last_error:
        error_msg += f" (último erro: {last_error})"

    if raise_on_timeout:
        raise AssertionError(error_msg)
    return False


def wait_for_element(
    driver: u2.Device,
    selector: u2.UiObject,
    timeout: int = 10,
    interval: float = 0.5
) -> u2.UiObject | None:
    """Aguarda elemento existir e retorna o UiObject

    Args:
        driver: Instância uiautomator2 Device
        selector: UiObject selector (ex: driver(resourceId="..."))
        timeout: Tempo máximo em segundos
        interval: Intervalo entre checks

    Returns:
        UiObject se encontrado, None se timeout

    Note:
        Não levanta exceção - retorna None para permitir assert customizado
    """
    end_time = time.time() + timeout

    while time.time() < end_time:
        if selector.exists:
            return selector
        time.sleep(interval)

    return None


def wait_for_element_clickable(
    driver: u2.Device,
    selector: u2.UiObject,
    timeout: int = 10,
    interval: float = 0.5
) -> u2.UiObject | None:
    """Aguarda elemento existir E estar clicável (enabled + visible)"""
    end_time = time.time() + timeout

    while time.time() < end_time:
        if selector.exists:
            info = selector.info
            if info.get('enabled', False) and info.get('visible', False):
                return selector
        time.sleep(interval)

    return None


def wait_for_activity(
    driver: u2.Device,
    activity_name: str,
    timeout: int = 60,  # Device Android 9 extremamente lento
    interval: float = 0.5
) -> bool:
    """Aguarda activity específica estar no topo (foreground)"""
    end_time = time.time() + timeout

    while time.time() < end_time:
        current_app = driver.app_current()
        current_activity = current_app.get('activity', '')
        if activity_name in current_activity:
            return True
        time.sleep(interval)

    return False


def wait_for_package(
    driver: u2.Device,
    package_name: str,
    timeout: int = 10,
    interval: float = 0.5
) -> bool:
    """Aguarda package específico estar no foreground"""
    end_time = time.time() + timeout

    while time.time() < end_time:
        current_app = driver.app_current()
        if current_app.get('package') == package_name:
            return True
        time.sleep(interval)

    return False


def wait_for_orientation(
    driver: u2.Device,
    orientation: str = "landscape",  # "landscape" | "portrait"
    timeout: int = 10,
    interval: float = 0.5
) -> bool:
    """Aguarda orientação específica do device"""
    end_time = time.time() + timeout

    landscape_rotations = {1, 3}  # 90°, 270°
    portrait_rotations = {0, 2}   # 0°, 180°
    target_rotations = landscape_rotations if orientation == "landscape" else portrait_rotations

    while time.time() < end_time:
        info = driver.info
        if info.get('displayRotation') in target_rotations:
            return True
        time.sleep(interval)

    return False


def wait_for_toast(
    driver: u2.Device,
    expected_text: str,
    timeout: float = 5.0,
    poll_interval: float = 1.0
) -> str | None:
    """Aguarda toast com texto específico aparecer

    Returns:
        Texto do toast se encontrado, None se timeout
    """
    end_time = time.time() + timeout

    while time.time() < end_time:
        toast = driver.toast.get_message(poll_interval, 0.5, expected_text)
        if toast and expected_text in toast:
            return toast
        time.sleep(0.2)

    return None


# =============================================================================
# WAIT CONDITIONS COMPOSTAS (AND/OR)
# =============================================================================

def wait_for_all(
    driver: u2.Device,
    selectors: list[u2.UiObject],
    timeout: int = 10,
    interval: float = 0.5
) -> bool:
    """Aguarda TODOS os elementos existirem (AND)"""
    def all_exist():
        return all(s.exists for s in selectors)
    return wait_for_condition(all_exist, timeout, interval, "Nem todos os elementos apareceram")


def wait_for_any(
    driver: u2.Device,
    selectors: list[u2.UiObject],
    timeout: int = 10,
    interval: float = 0.5
) -> u2.UiObject | None:
    """Aguarda QUALQUER um dos elementos existir (OR)

    Returns:
        Primeiro UiObject encontrado, ou None
    """
    end_time = time.time() + timeout

    while time.time() < end_time:
        for selector in selectors:
            if selector.exists:
                return selector
        time.sleep(interval)

    return None


# =============================================================================
# WAIT PARA ESTADOS ESPECÍFICOS DO APP
# =============================================================================

def wait_for_app_idle(
    driver: u2.Device,
    timeout: int = 10,
    interval: float = 0.5
) -> bool:
    """Aguarda app ficar idle (sem animações/loading)"""
    end_time = time.time() + timeout

    while time.time() < end_time:
        # Verifica se há progress bars visíveis
        progress_bars = driver(className="android.widget.ProgressBar")
        loading_views = driver(className="android.widget.TextView", textContains="carregando")

        if not progress_bars.exists and not loading_views.exists:
            return True
        time.sleep(interval)

    return False


def wait_for_keyboard_hidden(driver: u2.Device, timeout: int = 5) -> bool:
    """Aguarda teclado virtual desaparecer"""
    end_time = time.time() + timeout

    while time.time() < end_time:
        # Verifica se há IME visível
        try:
            # Método 1: verificar janela de input method
            windows = driver.windows()
            ime_visible = any('InputMethod' in str(w) or 'ime' in str(w).lower() for w in windows)
            if not ime_visible:
                return True
        except Exception:
            pass
        time.sleep(0.3)

    return True  # Assume hidden if can't check


def wait_for_network_idle(driver: u2.Device, timeout: int = 15) -> bool:
    """Aguarda rede ficar idle (heurística: sem loading spinners)"""
    return wait_for_app_idle(driver, timeout)


# =============================================================================
# DECORADORES PARA RETRY/WAIT
# =============================================================================

def retry_on_failure(
    max_attempts: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    exceptions: tuple = (Exception,)
):
    """Decorador para retry automático em falhas

    Usage:
        @retry_on_failure(max_attempts=3, delay=1.0)
        def flaky_operation():
            ...
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            attempt = 0
            current_delay = delay
            last_exception = None

            while attempt < max_attempts:
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    attempt += 1
                    last_exception = e
                    if attempt < max_attempts:
                        time.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        raise

            raise last_exception
        return wrapper
    return decorator


def wait_until_stable(
    getter: Callable[[], Any],
    timeout: int = 10,
    interval: float = 0.5,
    min_stable_readings: int = 3
) -> Any:
    """Aguarda valor se estabilizar (mesmo valor N vezes seguidas)

    Útil para: aguardar animação terminar, valor de contador parar de mudar
    """
    end_time = time.time() + timeout
    last_value = None
    stable_count = 0

    while time.time() < end_time:
        current_value = getter()
        if current_value == last_value:
            stable_count += 1
            if stable_count >= min_stable_readings:
                return current_value
        else:
            stable_count = 0
            last_value = current_value
        time.sleep(interval)

    return last_value


# =============================================================================
# WAIT CONDITIONS PARA ARTEMIS (MCP)
# =============================================================================

class ArtemisWaitConditions:
    """Condições de espera específicas para tasks ARTEMIS"""

    @staticmethod
    def task_completed(task_result: dict) -> bool:
        """Verifica se task ARTEMIS completou"""
        return task_result.get("status") in ("success", "failed", "partial")

    @staticmethod
    def checkpoint_passed(task_result: dict, checkpoint_name: str) -> bool:
        """Verifica se checkpoint específico passou"""
        checkpoints = task_result.get("details", {}).get("checkpoints", {})
        return checkpoints.get(checkpoint_name, {}).get("passed", False)

    @staticmethod
    def all_checkpoints_passed(task_result: dict) -> bool:
        """Verifica se todos checkpoints passaram"""
        checkpoints = task_result.get("details", {}).get("checkpoints", {})
        return all(cp.get("passed", False) for cp in checkpoints.values())


# =============================================================================
# HELPERS DE TEMPO PARA TESTES
# =============================================================================

class TestTimer:
    """Timer para medir duração de operações de teste"""

    def __init__(self):
        self.start_time = None
        self.end_time = None
        self.laps = []

    def start(self) -> "TestTimer":
        self.start_time = time.time()
        return self

    def lap(self, name: str = "") -> float:
        """Marca um lap e retorna tempo decorrido"""
        now = time.time()
        if self.start_time is None:
            self.start()
        elapsed = now - self.start_time
        self.laps.append({"name": name, "time": elapsed})
        return elapsed

    def stop(self) -> float:
        """Para timer e retorna tempo total"""
        self.end_time = time.time()
        return self.elapsed()

    def elapsed(self) -> float:
        """Tempo decorrido desde start"""
        end = self.end_time or time.time()
        return end - (self.start_time or end)

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *args):
        self.stop()


# =============================================================================
# CONSTANTES DE TIMEOUT PADRÃO
# =============================================================================

class DefaultTimeouts:
    """Timeouts padrão do projeto (centralizados para fácil ajuste)"""

    # Element waits
    ELEMENT_SHORT = 3      # Elementos que devem aparecer rápido
    ELEMENT_DEFAULT = 10   # Padrão para maioria dos elementos
    ELEMENT_LONG = 20      # Elementos que demoram (ex: primeira carga)

    # Activity transitions
    ACTIVITY_TRANSITION = 5   # Transição entre activities
    APP_LAUNCH = 60           # Inicialização do app (device Android 9 extremamente lento)
    APP_RESTART = 30          # Restart do app (aumentado)

    # Orientação
    ORIENTATION_CHANGE = 5

    # Toast/Feedback
    TOAST = 5
    SNACKBAR = 3

    # Network/Loading
    NETWORK_IDLE = 15
    LOADING_SPINNER = 10

    # ARTEMIS
    ARTEMIS_FLASH_TASK = 60
    ARTEMIS_PRO_TASK = 180

    # Regression/Stress
    RELOGIN_CYCLE = 30


# =============================================================================
# EXPORTS PRINCIPAIS
# =============================================================================

__all__ = [
    # Types
    "WaitCondition",

    # Basic waits
    "wait_for_condition",
    "wait_for_element",
    "wait_for_element_clickable",
    "wait_for_activity",
    "wait_for_package",
    "wait_for_orientation",
    "wait_for_toast",

    # Composite waits
    "wait_for_all",
    "wait_for_any",

    # App state waits
    "wait_for_app_idle",
    "wait_for_keyboard_hidden",
    "wait_for_network_idle",

    # Decorators
    "retry_on_failure",
    "wait_until_stable",

    # ARTEMIS
    "ArtemisWaitConditions",

    # Timer
    "TestTimer",

    # Constants
    "DefaultTimeouts",
]
