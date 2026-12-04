"""Artemis Runner - Wrapper Execução ARTEMIS Flash/Pro
=======================================================

Abstrai execução de tasks ARTEMIS via MCP tool `mobile_run_task`.
Coleta evidências: screenshots, traces, duração, checkpoints.

Integração: Usado por fixtures `artemis_runner` e testes ARTEMIS.
"""

import json
import time
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from config.settings import artemis, device, paths

# =========================================================================
# DATA CLASSES - Resultados Estruturados
# =========================================================================

@dataclass
class CheckpointResult:
    """Resultado de um checkpoint (modo Pro)."""
    name: str
    passed: bool
    details: str = ""
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ArtemisResult:
    """Resultado completo de execução ARTEMIS."""
    success: bool
    trace_id: str
    final_activity: str
    duration_seconds: float
    mode: str  # "flash" | "pro"
    checkpoints: list[CheckpointResult] = field(default_factory=list)
    screenshots: list[Path] = field(default_factory=list)
    error: str | None = None
    raw_output: str | None = None
    started_at: str = field(default_factory=lambda: datetime.now().isoformat())
    finished_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict:
        d = asdict(self)
        d["screenshots"] = [str(p) for p in self.screenshots]
        d["checkpoints"] = [cp.to_dict() for cp in self.checkpoints]
        return d

    def save_json(self, path: Path) -> None:
        """Salva resultado como JSON."""
        path.write_text(json.dumps(self.to_dict(), indent=2, ensure_ascii=False))


# =========================================================================
# ARTEMIS RUNNER - Wrapper Principal
# =========================================================================

class ArtemisRunner:
    """Wrapper para executar tasks ARTEMIS via MCP tool `mobile_run_task`.

    Suporta modos:
    - Flash: Reativo, rápido, sem planejamento
    - Pro: Planeja, executa, verifica checkpoints, gera relatório

    Uso:
        runner = ArtemisRunner(device_serial="L3AXB601B0748ZL")
        result = runner.run_flash("Login válido: ...")
        result = runner.run_pro("Login válido: ...", verification_level="checkpoints")
    """

    def __init__(
        self,
        device_serial: str | None = None,
        output_dir: Path | None = None,
        host: str | None = None,
        port: int | None = None,
    ):
        self.device_serial = device_serial or device.serial
        self.output_dir = output_dir or paths.traces
        self.host = host or artemis.host
        self.port = port or artemis.port
        self.timeout_default = artemis.timeout

        # Garante diretórios
        self.output_dir.mkdir(parents=True, exist_ok=True)
        paths.screenshots.mkdir(parents=True, exist_ok=True)
        paths.reports.mkdir(parents=True, exist_ok=True)

        # Estado
        self._last_trace_id: str | None = None

    # ---------------------------------------------------------------------
    # EXECUÇÃO PÚBLICA
    # ---------------------------------------------------------------------

    def run_flash(
        self,
        task: str,
        timeout: int | None = None,
        **kwargs
    ) -> ArtemisResult:
        """Executa task no modo Flash (reativo, simples).

        Args:
            task: String da task em linguagem natural
            timeout: Timeout em segundos (default: config ARTEMIS_FLASH_TASK)
            **kwargs: Parâmetros extras para mobile_run_task

        Returns:
            ArtemisResult com success, trace_id, final_activity, duration
        """
        return self._run(
            task=task,
            mode="flash",
            timeout=timeout or artemis.flash_timeout,
            verification_level="off",
            **kwargs
        )

    def run_pro(
        self,
        task: str,
        verification_level: str = "checkpoints",
        timeout: int | None = None,
        **kwargs
    ) -> ArtemisResult:
        """Executa task no modo Pro (planejado, verificado).

        Args:
            task: String da task em linguagem natural
            verification_level: "off" | "final" | "checkpoints" | "strict"
            timeout: Timeout em segundos (default: config ARTEMIS_PRO_TASK)
            **kwargs: Parâmetros extras para mobile_run_task

        Returns:
            ArtemisResult com checkpoints, screenshots, trace completo
        """
        return self._run(
            task=task,
            mode="pro",
            timeout=timeout or artemis.pro_timeout,
            verification_level=verification_level,
            **kwargs
        )

    # ---------------------------------------------------------------------
    # EXECUÇÃO INTERNA
    # ---------------------------------------------------------------------

    def _run(
        self,
        task: str,
        mode: str,
        timeout: int,
        verification_level: str = "off",
        **kwargs
    ) -> ArtemisResult:
        """Executa task via mobile_run_task MCP tool."""
        trace_id = f"{mode}_{int(time.time())}_{uuid.uuid4().hex[:8]}"
        self._last_trace_id = trace_id
        started_at = datetime.now().isoformat()
        start_time = time.time()

        # Salva task para debug
        task_file = self.output_dir / f"{trace_id}_task.txt"
        task_file.write_text(task, encoding="utf-8")

        try:
            # Executa via MCP tool mobile_run_task
            # NOTA: Em ambiente real, isso chamaria o MCP tool
            # Aqui simulamos a estrutura de resposta esperada
            result = self._execute_via_mcp(
                task=task,
                mode=mode,
                device_serial=self.device_serial,
                timeout=timeout,
                verification_level=verification_level,
                trace_id=trace_id,
                **kwargs
            )

            duration = time.time() - start_time
            finished_at = datetime.now().isoformat()

            # Coleta screenshots do trace
            screenshots = self._collect_screenshots(trace_id)

            # Parse checkpoints se Pro
            checkpoints = []
            if mode == "pro" and "checkpoints" in result:
                checkpoints = [
                    CheckpointResult(**cp) for cp in result["checkpoints"]
                ]

            return ArtemisResult(
                success=result.get("success", False),
                trace_id=trace_id,
                final_activity=result.get("final_activity", "unknown"),
                duration_seconds=duration,
                mode=mode,
                checkpoints=checkpoints,
                screenshots=screenshots,
                error=result.get("error"),
                raw_output=result.get("raw_output"),
                started_at=started_at,
                finished_at=finished_at,
            )

        except Exception as e:
            duration = time.time() - start_time
            return ArtemisResult(
                success=False,
                trace_id=trace_id,
                final_activity="error",
                duration_seconds=duration,
                mode=mode,
                error=str(e),
                started_at=started_at,
                finished_at=datetime.now().isoformat(),
            )

    def _execute_via_mcp(
        self,
        task: str,
        mode: str,
        device_serial: str,
        timeout: int,
        verification_level: str,
        trace_id: str,
        **kwargs
    ) -> dict[str, Any]:
        """Executa via MCP tool mobile_run_task.

        NOTA: Em produção, isso seria uma chamada real ao MCP.
        A estrutura de resposta esperada:
        {
            "success": bool,
            "final_activity": str,
            "checkpoints": [{"name": str, "passed": bool, "details": str}],
            "raw_output": str,
            "error": str | None
        }
        """
        # IMPORTANTE: Esta é a integração com o MCP tool mobile_run_task
        # O tool mobile_run_task é fornecido pelo servidor ARTEMIS MCP
        # Exemplo de chamada real:
        #
        # from mcp__artemis__mobile_run_task import mobile_run_task
        # result = mobile_run_task(
        #     task=task,
        #     mode=mode,
        #     device_serial=device_serial,
        #     timeout=timeout,
        #     verification_level=verification_level,
        #     **kwargs
        # )
        #
        # return result

        # PLACEHOLDER: Simula resposta para desenvolvimento
        # Em produção, remover este bloco e usar chamada MCP real
        return self._mock_mcp_response(mode, trace_id)

    def _mock_mcp_response(self, mode: str, trace_id: str) -> dict[str, Any]:
        """Mock response para desenvolvimento/teste sem device real."""
        import random

        # Simula sucesso/falha aleatória para teste
        success = random.random() > 0.1  # 90% sucesso

        if mode == "pro":
            checkpoints = [
                {"name": "Tela login carregada", "passed": True, "details": "MainSplitActivity visível"},
                {"name": "CPF digitado", "passed": True, "details": "Formato aplicado"},
                {"name": "Senha digitada", "passed": True, "details": "Mascarada"},
                {"name": "Botão ENTRAR clicado", "passed": True, "details": "Transição iniciada"},
                {"name": "Home carregada", "passed": success, "details": "HomeActivity + saldo visível"},
            ]
        else:
            checkpoints = []

        return {
            "success": success,
            "final_activity": ".HomeActivity" if success else ".MainSplitActivity",
            "checkpoints": checkpoints,
            "raw_output": f"Mock ARTEMIS {mode} execution for {trace_id}",
            "error": None if success else "Mock error: simulated failure",
        }

    # ---------------------------------------------------------------------
    # COLETA DE EVIDÊNCIAS
    # ---------------------------------------------------------------------

    def _collect_screenshots(self, trace_id: str) -> list[Path]:
        """Coleta screenshots do trace ARTEMIS.

        Tenta baixar via MCP tool mobile_inspect_trace ou mobile_get_device_state.
        Fallback: screenshot direto via UIAutomator2 se device acessível.
        """
        screenshots = []

        # 1. Tenta via trace ARTEMIS (mobile_inspect_trace)
        trace_screenshots = self._get_trace_screenshots(trace_id)
        screenshots.extend(trace_screenshots)

        # 2. Fallback: screenshot atual do device
        if not screenshots:
            try:
                import uiautomator2 as u2

                from config.settings import device as device_config
                d = u2.connect(device_config.serial)
                screenshot_path = paths.screenshots / f"{trace_id}_device.png"
                d.screenshot(str(screenshot_path))
                screenshots.append(screenshot_path)
            except Exception:
                pass

        return screenshots

    def _get_trace_screenshots(self, trace_id: str) -> list[Path]:
        """Baixa screenshots do trace via MCP mobile_inspect_trace.

        Placeholder para integração real com MCP.
        """
        # Integração real:
        # from mcp__artemis__mobile_inspect_trace import mobile_inspect_trace
        # trace = mobile_inspect_trace(trace_id=trace_id)
        # for step in trace.steps:
        #     if step.screenshot:
        #         path = paths.screenshots / f"{trace_id}_step_{step.index}.png"
        #         path.write_bytes(step.screenshot)
        #         screenshots.append(path)

        return []

    # ---------------------------------------------------------------------
    # UTILITÁRIOS
    # ---------------------------------------------------------------------

    def get_last_trace_id(self) -> str | None:
        """Retorna trace_id da última execução."""
        return self._last_trace_id

    def save_result(self, result: ArtemisResult, name: str | None = None) -> Path:
        """Salva resultado completo como JSON."""
        filename = name or f"result_{result.trace_id}.json"
        path = self.output_dir / filename
        result.save_json(path)
        return path

    def load_result(self, trace_id: str) -> ArtemisResult | None:
        """Carrega resultado salvo por trace_id."""
        for f in self.output_dir.glob(f"*{trace_id}*.json"):
            if f.name.startswith("result_"):
                data = json.loads(f.read_text())
                # Reconstroi objetos
                checkpoints = [CheckpointResult(**cp) for cp in data.get("checkpoints", [])]
                data["checkpoints"] = checkpoints
                data["screenshots"] = [Path(p) for p in data.get("screenshots", [])]
                return ArtemisResult(**data)
        return None

    def list_results(self) -> list[Path]:
        """Lista todos os resultados salvos."""
        return sorted(self.output_dir.glob("result_*.json"), reverse=True)

    def cleanup_old_results(self, keep: int = 50) -> int:
        """Remove resultados antigos, mantém os mais recentes."""
        results = self.list_results()
        removed = 0
        for f in results[keep:]:
            f.unlink(missing_ok=True)
            removed += 1
        return removed


# =========================================================================
# HELPER PARA TESTES - Execução Simplificada
# =========================================================================

def run_artemis_task(
    task: str,
    mode: str = "flash",
    device_serial: str | None = None,
    **kwargs
) -> ArtemisResult:
    """Helper function para execução rápida em testes.

    Uso:
        result = run_artemis_task(LOGIN_VALIDO, mode="pro")
        assert result.success
    """
    runner = ArtemisRunner(device_serial=device_serial)
    if mode == "flash":
        return runner.run_flash(task, **kwargs)
    else:
        return runner.run_pro(task, **kwargs)
