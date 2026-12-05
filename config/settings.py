"""Configurações centralizadas - Single Source of Truth
=======================================================

Este módulo centraliza TODAS as configurações do projeto de testes.
Qualquer alteração em device, app, paths, etc. deve ser feita APENAS aqui.

Princípios:
- Immutable dataclasses (frozen=True) para evitar mutação acidental
- Variáveis de ambiente com fallback para valores padrão
- Pathlib para caminhos cross-platform
- Type hints completos para IDE support
"""

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DeviceConfig:
    """Configuração do device Android alvo"""
    serial: str = os.getenv("ARTEMIS_DEVICE", "L3AXB601B0748ZL")
    # Para múltiplos devices, adicione lista: devices: list[str] = [...]


@dataclass(frozen=True)
class AppConfig:
    """Configuração do app sob teste

    Nota: App usa SINGLE ACTIVITY:
    - MainSplitActivity: tela de login (split horizontal) E home/dashboard
      A distinção login vs home é feita pelos elementos UI visíveis, não pela activity.
    """
    package: str = "com.example.bankingapp"
    login_activity: str = ".MainSplitActivity"
    home_activity: str = ".MainSplitActivity"  # MESMA activity - single activity app
    # Para deep linking ou activities específicas
    # splash_activity: str = ".SplashActivity"


@dataclass(frozen=True)
class ArtemisConfig:
    """Configuração do ARTEMIS MCP"""
    mode: str = os.getenv("ARTEMIS_MODE", "flash")  # "flash" | "pro"
    verification_level: str = os.getenv("ARTEMIS_VERIFICATION", "off")  # "off" | "final" | "checkpoints" | "strict"
    host: str = os.getenv("ARTEMIS_HOST", "localhost")
    port: int = int(os.getenv("ARTEMIS_PORT", "8000"))
    timeout_seconds: int = int(os.getenv("ARTEMIS_TIMEOUT", "120"))
    flash_timeout: int = int(os.getenv("ARTEMIS_FLASH_TIMEOUT", "60"))
    pro_timeout: int = int(os.getenv("ARTEMIS_PRO_TIMEOUT", "180"))

    # Propriedade de compatibilidade
    @property
    def timeout(self) -> int:
        """Alias para timeout_seconds (compatibilidade)."""
        return self.timeout_seconds


@dataclass(frozen=True)
class UIAutomatorConfig:
    """Configuração do UIAutomator2 (para testes reais)"""
    default_timeout: int = 10
    long_timeout: int = 20
    healthcheck_timeout: int = 5


@dataclass(frozen=True)
class Paths:
    """Caminhos do projeto - usa pathlib para cross-platform"""
    # Base do projeto (tests/artemis)
    base: Path = Path(__file__).parent.parent

    # Diretórios de saída
    screenshots: Path = base / "screenshots"
    reports: Path = base / "reports"
    traces: Path = base / "traces"
    logs: Path = base / "logs"

    # Diretórios de entrada
    test_data: Path = base / "test_data"
    fixtures: Path = base / "fixtures"

    def ensure_dirs(self) -> None:
        """Cria todos os diretórios necessários"""
        for path in [self.screenshots, self.reports, self.traces, self.logs]:
            path.mkdir(parents=True, exist_ok=True)


@dataclass(frozen=True)
class PytestConfig:
    """Configuração do pytest"""
    asyncio_mode: str = "auto"
    timeout: int = 60
    html_report: bool = True
    junit_xml: bool = True
    allure_report: bool = False


# =============================================================================
# INSTÂNCIAS GLOBAIS (Singleton Pattern) - Importar diretamente:
# from config.settings import device, app, artemis, paths, uiautomator, pytest_cfg
# =============================================================================

device = DeviceConfig()
app = AppConfig()
artemis = ArtemisConfig()
uiautomator = UIAutomatorConfig()
paths = Paths()
pytest_cfg = PytestConfig()

# Garantir diretórios na importação
paths.ensure_dirs()


# =============================================================================
# HELPERS DE VALIDAÇÃO
# =============================================================================

def validate_environment() -> dict:
    """Valida se o ambiente está configurado corretamente

    Returns:
        dict: {'valid': bool, 'issues': list[str], 'warnings': list[str]}
    """
    import subprocess

    issues = []
    warnings = []

    # Verificar ADB
    try:
        result = subprocess.run(["adb", "version"], capture_output=True, text=True, timeout=5)
        if result.returncode != 0:
            issues.append("ADB não encontrado no PATH")
    except FileNotFoundError:
        issues.append("ADB não instalado ou não está no PATH")

    # Verificar device conectado
    try:
        result = subprocess.run(["adb", "devices"], capture_output=True, text=True, timeout=10)
        if device.serial not in result.stdout:
            issues.append(f"Device {device.serial} não conectado ou não autorizado")
        elif "unauthorized" in result.stdout:
            issues.append(f"Device {device.serial} está 'unauthorized' - autorize USB debugging")
    except Exception as e:
        warnings.append(f"Não foi possível verificar device: {e}")

    # Verificar app instalado
    try:
        result = subprocess.run(
            ["adb", "-s", device.serial, "shell", "pm", "list", "packages", app.package],
            capture_output=True, text=True, timeout=10
        )
        if app.package not in result.stdout:
            warnings.append(f"App {app.package} não instalado no device")
    except Exception:
        warnings.append("Não foi possível verificar se app está instalado")

    return {
        "valid": len(issues) == 0,
        "issues": issues,
        "warnings": warnings
    }


def get_device_info() -> dict:
    """Retorna informações do device conectado"""
    import subprocess

    try:
        result = subprocess.run(
            ["adb", "-s", device.serial, "shell", "getprop"],
            capture_output=True, text=True, timeout=10
        )
        props = {}
        for line in result.stdout.strip().split('\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                props[key.strip('[] ')] = value.strip('[] ')

        return {
            "serial": device.serial,
            "model": props.get("ro.product.model", "Unknown"),
            "manufacturer": props.get("ro.product.manufacturer", "Unknown"),
            "android_version": props.get("ro.build.version.release", "Unknown"),
            "api_level": props.get("ro.build.version.sdk", "Unknown"),
            "abi": props.get("ro.product.cpu.abi", "Unknown"),
        }
    except Exception as e:
        return {"serial": device.serial, "error": str(e)}
