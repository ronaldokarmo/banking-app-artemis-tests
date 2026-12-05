"""Artemis Runner - Wrapper Execução ARTEMIS Flash/Pro
=======================================================

Abstrai execução de tasks ARTEMIS via REST API (http://host:port/api/run).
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

import requests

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
    """Wrapper para executar tasks ARTEMIS via REST API.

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
        self.base_url = f"http://{self.host}:{self.port}"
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
        """Executa task via REST API do ARTEMIS."""
        trace_id = f"{mode}_{int(time.time())}_{uuid.uuid4().hex[:8]}"
        self._last_trace_id = trace_id
        started_at = datetime.now().isoformat()
        start_time = time.time()

        # Salva task para debug
        task_file = self.output_dir / f"{trace_id}_task.txt"
        task_file.write_text(task, encoding="utf-8")

        try:
            # Executa via REST API
            result = self._execute_via_rest_api(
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
            if mode == "pro":
                raw_checkpoints = result.get("checkpoints")
                if raw_checkpoints:
                    checkpoints = [
                        CheckpointResult(**cp) for cp in raw_checkpoints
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

    def _execute_via_rest_api(
        self,
        task: str,
        mode: str,
        device_serial: str,
        timeout: int,
        verification_level: str,
        trace_id: str,
        **kwargs
    ) -> dict[str, Any]:
        """Executa task via REST API do ARTEMIS (/api/run).

        Fluxo:
        1. POST /api/run com RunRequest
        2. Poll GET /api/sessions/{session_id} até completar
        3. Retorna resultado parseado
        """
        # 1. Inicia task via POST /api/run
        # API espera 'goal' ou 'goals' list
        run_request = {
            "goal": task,
            "mode": mode,
            "device_serial": device_serial,
            "timeout": timeout,
            "verification_level": verification_level,
            **kwargs
        }

        response = requests.post(
            f"{self.base_url}/api/run",
            json=run_request,
            timeout=30  # Timeout para criar a sessão
        )
        response.raise_for_status()
        run_response = response.json()

        # API retorna session_id dentro de tasks[0]
        tasks = run_response.get("tasks", [])
        if not tasks:
            raise RuntimeError(f"API não retornou tasks: {run_response}")

        session_id = tasks[0].get("session_id")
        queue_ticket = tasks[0].get("queue_ticket")

        if not session_id:
            raise RuntimeError(f"API não retornou session_id: {run_response}")

        print(f"ARTEMIS task iniciada: session_id={session_id}, queue_ticket={queue_ticket}")

        # 2. Poll para resultado
        return self._poll_session_result(session_id, timeout)

    def _poll_session_result(self, session_id: str, timeout: int) -> dict[str, Any]:
        """Faz polling do resultado da sessão até completar."""
        start_time = time.time()
        poll_interval = 2  # segundos

        while time.time() - start_time < timeout:
            try:
                response = requests.get(
                    f"{self.base_url}/api/sessions/{session_id}",
                    timeout=10
                )
                response.raise_for_status()
                session_data = response.json()

                status = session_data.get("status", "unknown")
                print(f"  Sessao {session_id}: status={status}")

                if status in ("completed", "failed"):
                    # Task terminou - buscar steps para extrair resultado
                    return self._fetch_and_parse_result(session_id, status)
                elif status in ("running", "pending", "queued"):
                    # Ainda executando - continua polling
                    time.sleep(poll_interval)
                    continue
                else:
                    # Status desconhecido - continua polling
                    time.sleep(poll_interval)
                    continue

            except requests.RequestException as e:
                print(f"  Erro ao consultar sessao: {e}")
                time.sleep(poll_interval)

        # Timeout
        return {
            "success": False,
            "final_activity": "timeout",
            "checkpoints": [],
            "raw_output": "",
            "error": f"Timeout após {timeout}s aguardando sessão {session_id}"
        }

    def _fetch_and_parse_result(self, session_id: str, status: str) -> dict[str, Any]:
        """Busca steps da sessão e extrai resultado final."""
        try:
            response = requests.get(
                f"{self.base_url}/api/sessions/{session_id}/steps",
                timeout=10
            )
            response.raise_for_status()
            steps = response.json()
        except Exception as e:
            return {
                "success": False,
                "final_activity": "error",
                "checkpoints": [],
                "raw_output": "",
                "error": f"Erro ao buscar steps: {e}"
            }

        # Procura o último step com report_task_status
        for step in reversed(steps):
            action = step.get("action_taken") or {}
            if action.get("action") == "report_task_status":
                args = action.get("args", {})
                task_status = args.get("status", "failed")
                explanation = args.get("explanation", "")

                # Extrai checkpoints dos steps anteriores (se houver)
                checkpoints = self._extract_checkpoints(steps)

                return {
                    "success": task_status == "completed",
                    "final_activity": self._extract_final_activity(steps),
                    "checkpoints": checkpoints,
                    "raw_output": explanation,
                    "error": None if task_status == "completed" else explanation
                }

        # Fallback: se não achou report_task_status
        checkpoints = self._extract_checkpoints(steps)
        return {
            "success": status == "completed",
            "final_activity": self._extract_final_activity(steps),
            "checkpoints": checkpoints,
            "raw_output": str(steps[-1]) if steps else "",
            "error": None if status == "completed" else "Task falhou sem report_task_status"
        }

    def _extract_checkpoints(self, steps: list) -> list[dict]:
        """Extrai checkpoints dos steps (para modo Pro)."""
        checkpoints = []
        for step in steps:
            # Verifica se step tem checkpoint info
            action = step.get("action_taken") or {}
            args = action.get("args", {})
            if "checkpoint" in str(action).lower() or "verify" in str(action).lower():
                checkpoints.append({
                    "name": args.get("target_description", "Checkpoint"),
                    "passed": step.get("generic_tools", [{}])[0].get("status") == "success",
                    "details": args.get("explanation", "")
                })
        return checkpoints

    def _extract_final_activity(self, steps: list) -> str:
        """Extrai activity final dos steps."""
        for step in reversed(steps):
            action = step.get("action_taken") or {}
            args = action.get("args", {})
            # Procura por activity nos bounds ou target_description
            target_desc = args.get("target_description", "")
            if "home" in target_desc.lower() or "main" in target_desc.lower():
                return "HomeActivity"
            if "login" in target_desc.lower() or "split" in target_desc.lower():
                return "MainSplitActivity"
        return "unknown"

    # ---------------------------------------------------------------------
    # COLETA DE EVIDÊNCIAS
    # ---------------------------------------------------------------------

    def _collect_screenshots(self, trace_id: str) -> list[Path]:
        """Coleta screenshots do trace ARTEMIS.

        Tenta baixar via API de sessões. Fallback: screenshot direto via UIAutomator2.
        """
        screenshots = []

        # 1. Tenta via trace ARTEMIS (endpoint de steps/screenshots)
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
        """Baixa screenshots do trace via API de sessões.

        Placeholder para integração real com endpoints de screenshots.
        """
        # Integração real quando endpoints estiverem disponíveis:
        # response = requests.get(f"{self.base_url}/api/sessions/{trace_id}/steps")
        # for step in response.json().get("steps", []):
        #     if step.get("screenshot"):
        #         path = paths.screenshots / f"{trace_id}_step_{step['index']}.png"
        #         path.write_bytes(step["screenshot"])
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
                # Reconstrói objetos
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