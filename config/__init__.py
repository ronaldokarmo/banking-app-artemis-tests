"""Config Package - Configurações Centralizadas
===============================================

Centraliza TODAS as configurações do projeto:
- settings.py: Device, App, ARTEMIS, Paths, Pytest
- test_data.py: Credenciais, valores esperados, dados de teste

Uso:
    from config.settings import device, app, artemis, paths, uiautomator, pytest_cfg
    from config.test_data import VALID_USER, INVALID_CREDENTIALS, EXPECTED, REGRESSION
    from config import validate_environment, get_device_info
"""

from config.settings import (
    AppConfig,
    ArtemisConfig,
    DeviceConfig,
    Paths,
    PytestConfig,
    UIAutomatorConfig,
    app,
    artemis,
    device,
    get_device_info,
    paths,
    pytest_cfg,
    uiautomator,
    validate_environment,
)
from config.test_data import (
    EXPECTED,
    INVALID_CREDENTIALS,
    REGRESSION,
    VALID_USER,
    Credentials,
    DeviceOrientation,
    ExpectedValues,
    RegressionTestData,
    TestScenario,
    credentials_to_parametrize,
    get_all_credentials,
    get_invalid_credentials,
    get_valid_credentials,
    validate_test_data,
)

__all__ = [
    # Settings classes
    "DeviceConfig",
    "AppConfig",
    "ArtemisConfig",
    "UIAutomatorConfig",
    "Paths",
    "PytestConfig",

    # Settings instances (globals)
    "device",
    "app",
    "artemis",
    "uiautomator",
    "paths",
    "pytest_cfg",

    # Settings helpers
    "validate_environment",
    "get_device_info",

    # Test Data enums
    "TestScenario",
    "DeviceOrientation",

    # Test Data classes
    "Credentials",
    "ExpectedValues",
    "RegressionTestData",

    # Test Data instances
    "VALID_USER",
    "INVALID_CREDENTIALS",
    "EXPECTED",
    "REGRESSION",

    # Test Data helpers
    "get_valid_credentials",
    "get_invalid_credentials",
    "get_all_credentials",
    "credentials_to_parametrize",
    "validate_test_data",
]
