"""Utils Package - Helpers e Utilitários Reutilizáveis
======================================================

Contém helpers genéricos usados em todo o projeto:
- wait_helpers.py: Explicit waits, condições de espera, timeouts
- adb_helpers.py: Comandos ADB wrapper (próxima etapa)
- debug_helpers.py: Debug dump, screenshots, logs (próxima etapa)

Uso:
    from utils.wait_helpers import (
        wait_for_element, wait_for_activity, wait_for_toast,
        DefaultTimeouts, TestTimer, retry_on_failure
    )
"""

from utils.wait_helpers import (
    # ARTEMIS
    ArtemisWaitConditions,
    # Constants
    DefaultTimeouts,
    # Timer
    TestTimer,
    # Decorators
    retry_on_failure,
    wait_for_activity,
    # Composite waits
    wait_for_all,
    wait_for_any,
    # App state waits
    wait_for_app_idle,
    # Basic waits
    wait_for_condition,
    wait_for_element,
    wait_for_element_clickable,
    wait_for_keyboard_hidden,
    wait_for_network_idle,
    wait_for_orientation,
    wait_for_package,
    wait_for_toast,
    wait_until_stable,
)

__all__ = [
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
