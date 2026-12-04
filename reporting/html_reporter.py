"""HTML Reporter - Relatório HTML Standalone
============================================

Gera relatório HTML independente (sem Allure) com:
- Resumo: total, passed, failed, skipped
- Tabela detalhada por teste
- Screenshots embutidos (clicáveis para ampliar)
- Informações do device e timestamp
- Estilo responsivo, tema claro/escuro via CSS

Uso:
    reporter = HTMLReporter(paths.reports)
    reporter.add_result(TestResult("test_login", "passed", 2.5, screenshots=["fail_1.png"]))
    report_path = reporter.generate(device_info="ASUS_A001D - Android 14")
"""

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path

from jinja2 import Template


@dataclass
class TestResult:
    """Resultado individual de teste para report HTML."""
    name: str
    status: str  # "passed" | "failed" | "skipped" | "error"
    duration: float
    error: str = ""
    screenshots: list[str] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict:
        return asdict(self)

    @property
    def status_class(self) -> str:
        return self.status.lower()

    @property
    def status_icon(self) -> str:
        icons = {
            "passed": "✅",
            "failed": "❌",
            "skipped": "⏭️",
            "error": "💥",
        }
        return icons.get(self.status.lower(), "❓")


# Template HTML com CSS embutido (standalone)
HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        :root {
            --bg-primary: #f8fafc;
            --bg-secondary: #ffffff;
            --bg-tertiary: #f1f5f9;
            --text-primary: #1e293b;
            --text-secondary: #64748b;
            --border-color: #e2e8f0;
            --passed-bg: #dcfce7;
            --passed-text: #166534;
            --failed-bg: #fee2e2;
            --failed-text: #991b1b;
            --skipped-bg: #fef3c7;
            --skipped-text: #92400e;
            --error-bg: #fecaca;
            --error-text: #7f1d1d;
            --accent: #3b82f6;
            --accent-hover: #2563eb;
            --shadow: 0 1px 3px rgba(0,0,0,0.1);
            --shadow-hover: 0 4px 6px rgba(0,0,0,0.1);
            --radius: 8px;
        }

        @media (prefers-color-scheme: dark) {
            :root {
                --bg-primary: #0f172a;
                --bg-secondary: #1e293b;
                --bg-tertiary: #334155;
                --text-primary: #f1f5f9;
                --text-secondary: #94a3b8;
                --border-color: #475569;
                --passed-bg: #064e3b;
                --passed-text: #86efac;
                --failed-bg: #7f1d1d;
                --failed-text: #fca5a5;
                --skipped-bg: #78350f;
                --skipped-text: #fde047;
                --error-bg: #7f1d1d;
                --error-text: #fca5a5;
            }
        }

        * { box-sizing: border-box; margin: 0; padding: 0; }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: var(--bg-primary);
            color: var(--text-primary);
            line-height: 1.6;
            min-height: 100vh;
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 2rem 1.5rem;
        }

        /* Header */
        header {
            text-align: center;
            margin-bottom: 2rem;
            padding-bottom: 1.5rem;
            border-bottom: 1px solid var(--border-color);
        }

        h1 {
            font-size: 2rem;
            font-weight: 700;
            color: var(--text-primary);
            margin-bottom: 0.5rem;
        }

        .subtitle {
            color: var(--text-secondary);
            font-size: 1.1rem;
        }

        .meta-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem;
            margin-top: 1.5rem;
        }

        .meta-card {
            background: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: var(--radius);
            padding: 1rem;
            text-align: center;
        }

        .meta-label {
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: var(--text-secondary);
            margin-bottom: 0.25rem;
        }

        .meta-value {
            font-size: 1.25rem;
            font-weight: 600;
            color: var(--text-primary);
        }

        /* Summary Cards */
        .summary {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 1rem;
            margin-bottom: 2rem;
        }

        .summary-card {
            background: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: var(--radius);
            padding: 1.25rem;
            text-align: center;
            transition: transform 0.2s, box-shadow 0.2s;
        }

        .summary-card:hover {
            transform: translateY(-2px);
            box-shadow: var(--shadow-hover);
        }

        .summary-card.passed { border-left: 4px solid #22c55e; }
        .summary-card.failed { border-left: 4px solid #ef4444; }
        .summary-card.skipped { border-left: 4px solid #f59e0b; }
        .summary-card.total { border-left: 4px solid var(--accent); }

        .summary-count {
            font-size: 2.5rem;
            font-weight: 700;
            line-height: 1;
        }

        .summary-card.passed .summary-count { color: #22c55e; }
        .summary-card.failed .summary-count { color: #ef4444; }
        .summary-card.skipped .summary-count { color: #f59e0b; }
        .summary-card.total .summary-count { color: var(--accent); }

        .summary-label {
            font-size: 0.875rem;
            color: var(--text-secondary);
            margin-top: 0.5rem;
            text-transform: uppercase;
            letter-spacing: 0.02em;
        }

        /* Table */
        .table-container {
            background: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: var(--radius);
            overflow: hidden;
            margin-bottom: 2rem;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.875rem;
        }

        thead {
            background: var(--bg-tertiary);
            border-bottom: 1px solid var(--border-color);
        }

        th {
            padding: 1rem;
            text-align: left;
            font-weight: 600;
            color: var(--text-secondary);
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }

        td {
            padding: 1rem;
            border-bottom: 1px solid var(--border-color);
            vertical-align: middle;
        }

        tbody tr:last-child td {
            border-bottom: none;
        }

        tbody tr:hover {
            background: var(--bg-tertiary);
        }

        .test-name {
            font-weight: 500;
            color: var(--text-primary);
            max-width: 300px;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .status-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.375rem;
            padding: 0.375rem 0.75rem;
            border-radius: 9999px;
            font-size: 0.75rem;
            font-weight: 600;
            text-transform: uppercase;
        }

        .status-badge.passed {
            background: var(--passed-bg);
            color: var(--passed-text);
        }

        .status-badge.failed {
            background: var(--failed-bg);
            color: var(--failed-text);
        }

        .status-badge.skipped {
            background: var(--skipped-bg);
            color: var(--skipped-text);
        }

        .status-badge.error {
            background: var(--error-bg);
            color: var(--error-text);
        }

        .duration {
            font-family: 'SF Mono', Monaco, 'Courier New', monospace;
            color: var(--text-secondary);
        }

        .error-text {
            color: var(--failed-text);
            font-size: 0.8125rem;
            max-width: 400px;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .error-text.full {
            white-space: normal;
            word-break: break-word;
            max-width: none;
        }

        /* Screenshots */
        .screenshots-cell {
            min-width: 120px;
        }

        .screenshot-gallery {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
        }

        .screenshot-thumb {
            width: 80px;
            height: 60px;
            object-fit: cover;
            border-radius: 4px;
            border: 1px solid var(--border-color);
            cursor: zoom-in;
            transition: transform 0.2s;
        }

        .screenshot-thumb:hover {
            transform: scale(1.05);
        }

        .no-screenshots {
            color: var(--text-secondary);
            font-size: 0.75rem;
            font-style: italic;
        }

        /* Modal para screenshot ampliado */
        .modal {
            display: none;
            position: fixed;
            top: 0; left: 0; right: 0; bottom: 0;
            background: rgba(0,0,0,0.9);
            z-index: 1000;
            align-items: center;
            justify-content: center;
            padding: 2rem;
        }

        .modal.open { display: flex; }

        .modal-img {
            max-width: 90%;
            max-height: 90%;
            object-fit: contain;
        }

        .modal-close {
            position: absolute;
            top: 1rem; right: 1.5rem;
            background: none;
            border: none;
            color: white;
            font-size: 2rem;
            cursor: pointer;
            line-height: 1;
        }

        /* Footer */
        footer {
            text-align: center;
            padding-top: 1.5rem;
            border-top: 1px solid var(--border-color);
            color: var(--text-secondary);
            font-size: 0.875rem;
        }

        /* Responsive */
        @media (max-width: 768px) {
            .container { padding: 1rem; }
            h1 { font-size: 1.5rem; }
            th, td { padding: 0.75rem 0.5rem; }
            .test-name { max-width: 150px; }
            .screenshot-thumb { width: 60px; height: 45px; }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>📊 {{ title }}</h1>
            <p class="subtitle">{{ app_name }} - Execução de Testes Automatizados</p>

            <div class="meta-grid">
                <div class="meta-card">
                    <div class="meta-label">Device</div>
                    <div class="meta-value">{{ device_info }}</div>
                </div>
                <div class="meta-card">
                    <div class="meta-label">Iniciado em</div>
                    <div class="meta-value">{{ started_at }}</div>
                </div>
                <div class="meta-card">
                    <div class="meta-label">Finalizado em</div>
                    <div class="meta-value">{{ finished_at }}</div>
                </div>
                <div class="meta-card">
                    <div class="meta-label">Duração Total</div>
                    <div class="meta-value">{{ total_duration }}s</div>
                </div>
            </div>
        </header>

        <!-- Summary Cards -->
        <section class="summary">
            <div class="summary-card total">
                <div class="summary-count">{{ total }}</div>
                <div class="summary-label">Total</div>
            </div>
            <div class="summary-card passed">
                <div class="summary-count">{{ passed }}</div>
                <div class="summary-label">Passed</div>
            </div>
            <div class="summary-card failed">
                <div class="summary-count">{{ failed }}</div>
                <div class="summary-label">Failed</div>
            </div>
            <div class="summary-card skipped">
                <div class="summary-count">{{ skipped }}</div>
                <div class="summary-label">Skipped</div>
            </div>
            <div class="summary-card total">
                <div class="summary-count">{{ pass_rate }}%</div>
                <div class="summary-label">Taxa Sucesso</div>
            </div>
        </section>

        <!-- Results Table -->
        <section class="table-container">
            <table>
                <thead>
                    <tr>
                        <th style="width: 30%;">Teste</th>
                        <th style="width: 12%;">Status</th>
                        <th style="width: 10%;">Duração</th>
                        <th style="width: 28%;">Erro / Detalhes</th>
                        <th class="screenshots-cell">Screenshots</th>
                    </tr>
                </thead>
                <tbody>
                    {% for test in tests %}
                    <tr>
                        <td>
                            <span class="test-name" title="{{ test.name }}">{{ test.name }}</span>
                            {% if test.metadata %}
                            <br><small style="color: var(--text-secondary);">
                                {% for k, v in test.metadata.items() %}
                                {{ k }}: {{ v }}{% if not loop.last %} | {% endif %}
                                {% endfor %}
                            </small>
                            {% endif %}
                        </td>
                        <td>
                            <span class="status-badge {{ test.status_class }}">
                                {{ test.status_icon }} {{ test.status|upper }}
                            </span>
                        </td>
                        <td class="duration">{{ "%.2f"|format(test.duration) }}s</td>
                        <td>
                            {% if test.error %}
                            <span class="error-text full" title="{{ test.error }}">{{ test.error }}</span>
                            {% else %}
                            <span style="color: var(--text-secondary);">—</span>
                            {% endif %}
                        </td>
                        <td class="screenshots-cell">
                            {% if test.screenshots %}
                            <div class="screenshot-gallery">
                                {% for screenshot in test.screenshots %}
                                <img src="{{ screenshot }}"
                                     class="screenshot-thumb"
                                     alt="Screenshot {{ loop.index }}"
                                     data-full="{{ screenshot }}"
                                     onclick="openModal(this)">
                                {% endfor %}
                            </div>
                            {% else %}
                            <span class="no-screenshots">—</span>
                            {% endif %}
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </section>

        <footer>
            <p>Gerado por <strong>HTMLReporter</strong> • BankingApp Test Suite</p>
            <p style="margin-top: 0.5rem; font-size: 0.75rem;">
                {{ generated_at }} • {{ tests|length }} testes executados
            </p>
        </footer>
    </div>

    <!-- Modal para ampliar screenshots -->
    <div class="modal" id="screenshotModal" onclick="closeModal(event)">
        <button class="modal-close" onclick="closeModal(event)">&times;</button>
        <img class="modal-img" id="modalImage" src="" alt="Screenshot ampliado">
    </div>

    <script>
        function openModal(img) {
            const modal = document.getElementById('screenshotModal');
            const modalImg = document.getElementById('modalImage');
            modalImg.src = img.dataset.full;
            modal.classList.add('open');
            document.body.style.overflow = 'hidden';
        }

        function closeModal(event) {
            if (event.target.id === 'screenshotModal' || event.target.classList.contains('modal-close')) {
                const modal = document.getElementById('screenshotModal');
                modal.classList.remove('open');
                document.body.style.overflow = '';
            }
        }

        // Fechar com ESC
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') closeModal({target: document.getElementById('screenshotModal')});
        });
    </script>
</body>
</html>"""


class HTMLReporter:
    """Gera relatório HTML standalone (sem dependência Allure).

    Uso:
        reporter = HTMLReporter(Path("reports"))

        # Adiciona resultados
        reporter.add_result(TestResult(
            name="test_login_valido",
            status="passed",
            duration=2.5,
            screenshots=["screenshots/fail_1.png"]
        ))

        # Gera report
        report_path = reporter.generate(
            device_info="ASUS_A001D - Android 14",
            app_name="BankingApp"
        )
        print(f"Report: {report_path}")
    """

    def __init__(self, output_dir: Path):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.results: list[TestResult] = []
        self._start_time = datetime.now()

    def add_result(self, result: TestResult) -> None:
        """Adiciona resultado de teste."""
        self.results.append(result)

    def add_results(self, results: list[TestResult]) -> None:
        """Adiciona múltiplos resultados."""
        self.results.extend(results)

    def clear(self) -> None:
        """Limpa resultados acumulados."""
        self.results.clear()
        self._start_time = datetime.now()

    def generate(
        self,
        device_info: str = "",
        app_name: str = "BankingApp",
        title: str = None,
        filename: str = None
    ) -> Path:
        """Gera arquivo HTML do relatório.

        Args:
            device_info: Info do device (modelo, Android version)
            app_name: Nome da aplicação
            title: Título customizado (default: app_name + " Test Report")
            filename: Nome do arquivo (default: auto com timestamp)

        Returns:
            Path do arquivo HTML gerado
        """
        # Calcula estatísticas
        total = len(self.results)
        passed = sum(1 for r in self.results if r.status == "passed")
        failed = sum(1 for r in self.results if r.status == "failed")
        skipped = sum(1 for r in self.results if r.status == "skipped")
        errors = sum(1 for r in self.results if r.status == "error")
        failed += errors

        pass_rate = round((passed / total * 100), 1) if total > 0 else 0
        total_duration = sum(r.duration for r in self.results)

        # Timestamps
        finished_at = datetime.now()
        started_at_str = self._start_time.strftime("%Y-%m-%d %H:%M:%S")
        finished_at_str = finished_at.strftime("%Y-%m-%d %H:%M:%S")
        generated_at = finished_at.strftime("%Y-%m-%d %H:%M:%S")

        # Título
        if title is None:
            title = f"{app_name} Test Report"

        # Nome do arquivo
        if filename is None:
            timestamp = finished_at.strftime("%Y%m%d_%H%M%S")
            filename = f"report_{timestamp}.html"
        elif not filename.endswith(".html"):
            filename += ".html"

        # Prepara screenshots - copia para pasta do report se necessário
        report_screenshots_dir = self.output_dir / "screenshots"
        report_screenshots_dir.mkdir(exist_ok=True)

        processed_results = []
        for result in self.results:
            processed_screenshots = []
            for screenshot in result.screenshots:
                src = Path(screenshot)
                if src.exists():
                    # Copia para pasta do report com nome único
                    dst_name = f"{result.name}_{src.name}".replace("/", "_").replace("[", "_").replace("]", "_")
                    dst = report_screenshots_dir / dst_name
                    try:
                        import shutil
                        shutil.copy2(src, dst)
                        processed_screenshots.append(f"screenshots/{dst_name}")
                    except Exception:
                        processed_screenshots.append(str(src))
                else:
                    processed_screenshots.append(str(screenshot))

            # Cria dict para template
            r_dict = result.to_dict()
            r_dict["screenshots"] = processed_screenshots
            processed_results.append(r_dict)

        # Renderiza template
        template = Template(HTML_TEMPLATE)
        html = template.render(
            title=title,
            app_name=app_name,
            device_info=device_info or "Não informado",
            started_at=started_at_str,
            finished_at=finished_at_str,
            total_duration=round(total_duration, 2),
            total=total,
            passed=passed,
            failed=failed,
            skipped=skipped,
            pass_rate=pass_rate,
            tests=processed_results,
            generated_at=generated_at,
        )

        # Salva
        report_path = self.output_dir / filename
        report_path.write_text(html, encoding="utf-8")

        print(f"\n📄 Relatório HTML gerado: {report_path}")
        print(f"   Total: {total} | ✅ {passed} | ❌ {failed} | ⏭️ {skipped} | Taxa: {pass_rate}%")

        return report_path

    def generate_json(self, filename: str = None) -> Path:
        """Gera também JSON com dados brutos."""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"report_{timestamp}.json"

        data = {
            "generated_at": datetime.now().isoformat(),
            "summary": {
                "total": len(self.results),
                "passed": sum(1 for r in self.results if r.status == "passed"),
                "failed": sum(1 for r in self.results if r.status == "failed"),
                "skipped": sum(1 for r in self.results if r.status == "skipped"),
            },
            "results": [r.to_dict() for r in self.results]
        }

        path = self.output_dir / filename
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False))
        return path


# =========================================================================
# HELPER PARA INTEGRAÇÃO PYTEST
# =========================================================================

def pytest_html_report(hook_name: str = "pytest_runtest_logreport"):
    """Helper para integrar com pytest hooks (uso avançado).

    Para uso simples, use fixture `html_reporter` no conftest.py:

    @pytest.fixture(scope="session")
    def html_reporter():
        reporter = HTMLReporter(paths.reports)
        yield reporter
        reporter.generate(device_info=get_device_info())
    """
    pass


# =========================================================================
# EXEMPLO DE USO
# =========================================================================

"""
# Uso standalone
reporter = HTMLReporter(Path("tests/artemis/reports"))

# Simula resultados
reporter.add_result(TestResult("test_login_valido", "passed", 2.3))
reporter.add_result(TestResult("test_login_invalido", "passed", 1.8))
reporter.add_result(TestResult("test_logout", "passed", 1.2))
reporter.add_result(TestResult("test_saldo", "failed", 3.1, error="Saldo incorreto: esperado R$ 12.345,67, got R$ 0,00"))

# Gera
report_path = reporter.generate(device_info="ASUS_A001D - Android 14")

# Abre no navegador
import webbrowser
webbrowser.open(report_path.as_uri())
"""
