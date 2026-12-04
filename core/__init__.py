"""Core Package - Núcleo de Execução
===================================

Componentes centrais de execução:
- artemis_runner.py: Wrapper para execução ARTEMIS Flash/Pro + evidências

Uso:
    from core import ArtemisRunner, ArtemisResult

    runner = ArtemisRunner(device_serial="L3AXB601B0748ZL")
    result = runner.run_flash(task_string)
"""

from core.artemis_runner import ArtemisResult, ArtemisRunner, CheckpointResult

__all__ = [
    "ArtemisRunner",
    "ArtemisResult",
    "CheckpointResult",
]
