# Documentação da Reestruturação - Etapa 3
## Testes Pytest + Fixtures + Runner ARTEMIS + Reporting

---

## 📋 Resumo da Etapa 3

Esta etapa **migra os testes legados** para a nova arquitetura, criando:
- Fixtures pytest reutilizáveis (driver, screens, cleanup)
- Testes usando Screen Objects (substituem test_login.py, test_login_real.py)
- Testes usando ARTEMIS Tasks (Flash/Pro)
- Runner ARTEMIS wrapper com relatórios
- Infraestrutura de reporting (Allure, HTML, screenshots)

| Camada | Arquivos a Criar | Responsabilidade |
|--------|------------------|------------------|
| **Fixtures** | `fixtures/conftest.py` | Fixtures centrais: driver, login_screen, home_screen, cleanup |
| **Testes Screen Objects** | `tests/test_login.py`, `tests/test_home.py` | Pytest nativo com Page Objects (sem ARTEMIS) |
| **Testes ARTEMIS** | `tests/test_login_artemis.py` | Testes executando tasks ARTEMIS Flash/Pro |
| **Core Runner** | `core/artemis_runner.py` | Wrapper execução ARTEMIS + coleta evidências |
| **Reporting** | `reporting/allure_helpers.py`, `reporting/html_reporter.py` | Anexos, steps, relatórios HTML customizados |

---

## 🗂️ Estrutura Alvo (Pós-Etapa 3)

```
tests/artemis/
├── config/
│   ├── __init__.py
│   ├── settings.py
│   └── test_data.py
├── screens/
│   ├── __init__.py
│   ├── base_screen.py
│   ├── elements.py
│   ├── login_screen.py
│   └── home_screen.py
├── tasks/
│   ├── __init__.py
│   ├── login_tasks.py
│   └── task_builder.py
├── utils/
│   ├── __init__.py
│   └── wait_helpers.py
├── fixtures/           # ✅ NOVA PASTA
│   ├── __init__.py
│   └── conftest.py     # Fixtures pytest centrais
├── tests/              # ✅ NOVA PASTA
│   ├── __init__.py
│   ├── test_login.py       # Testes Login (Screen Objects)
│   ├── test_home.py        # Testes Home (Screen Objects)
│   └── test_login_artemis.py # Testes ARTEMIS Tasks
├── core/               # ✅ NOVA PASTA
│   ├── __init__.py
│   └── artemis_runner.py   # Wrapper ARTEMIS + evidências
├── reporting/          # ✅ NOVA PASTA
│   ├── __init__.py
│   ├── allure_helpers.py   # Allure steps, screenshots, anexos
│   └── html_reporter.py    # Report HTML standalone
└── DOCS_REESTRUTURACAO_ETAPA3.md  ✅ ESTE ARQUIVO
```

---

## 🔧 Detalhamento dos Arquivos a Criar

### 1. `fixtures/conftest.py` - Fixtures Centrais

**Objetivo:** Fixtures reutilizáveis, isoladas, com cleanup automático.

```python
# Fixtures principais
@pytest.fixture(scope="session")
def driver() -> u2.Device:           # Device UIAutomator2 (session)
    ...

@pytest.fixture(scope="function")
def login_screen(driver) -> LoginScreen:  # LoginScreen fresh por teste
    ...

@pytest.fixture(scope="function")
def home_screen(driver) -> HomeScreen:    # HomeScreen fresh (requer login)
    ...

@pytest.fixture(scope="function")
def logged_in_home(login_screen) -> HomeScreen:  # Já logado
    return login_screen.login_with_credentials(VALID_USER)

# Fixtures ARTEMIS
@pytest.fixture(scope="session")
def artemis_runner() -> ArtemisRunner:  # Wrapper execução
    ...

# Cleanup automático
@pytest.fixture(autouse=True)
def cleanup_screenshots(request, driver):  # Screenshot em falha
    ...
```

**Princípios:**
- `scope="session"` para driver (caro de criar)
- `scope="function"` para screens (estado limpo por teste)
- `autouse=True` para screenshot em falha
- Parametrização via `config.test_data` (INVALID_CREDENTIALS)

---

### 2. `tests/test_login.py` - Testes Login (Screen Objects)

**Objetivo:** Substituir `test_login.py` legacy (460 linhas) + `test_login_real.py` (500 linhas).

```python
class TestLoginValido:
    """Happy path login"""
    
    def test_login_valido_retorna_home(self, login_screen):
        home = login_screen.login_with_credentials(VALID_USER)
        home.assert_balance_visible(EXPECTED.balance_amount)
    
    def test_login_fluente_encadeado(self, login_screen):
        home = (login_screen
            .enter_cpf(VALID_USER.cpf)
            .enter_password(VALID_USER.password)
            .tap_enter())
        assert isinstance(home, HomeScreen)

class TestLoginInvalido:
    """Data-driven com pytest.parametrize"""
    
    @pytest.mark.parametrize("creds", credentials_to_parametrize(get_invalid_credentials()))
    def test_login_invalido_mostra_toast(self, login_screen, creds):
        login_screen.enter_cpf(creds["cpf"]).enter_password(creds["password"]).tap_enter()
        login_screen.assert_error_toast(EXPECTED.error_toast)
        login_screen.assert_is_displayed()  # Permanece no login

class TestLoginEstados:
    """Estados de UI"""
    
    def test_botao_entrar_desabilitado_inicialmente(self, login_screen):
        login_screen.assert_enter_button_disabled()
    
    def test_botao_entrar_habilitado_apos_preencher(self, login_screen):
        login_screen.enter_cpf("123.456.789-00").enter_password("1234")
        login_screen.assert_enter_button_enabled()
    
    def test_toggle_senha_mostra_oculta(self, login_screen):
        login_screen.enter_password("1234")
        login_screen.tap_password_toggle()
        assert "1234" in login_screen.get_password_text()
        login_screen.tap_password_toggle()
        assert "●" in login_screen.get_password_text()

class TestLogout:
    """Logout fluxo"""
    
    def test_logout_limpa_campos(self, logged_in_home):
        login = logged_in_home.tap_logout()
        login.assert_fields_cleared()
        login.assert_is_displayed()
```

---

### 3. `tests/test_home.py` - Testes Home (Screen Objects)

```python
class TestHomeDashboard:
    """Validações tela Home"""
    
    def test_home_carregada_com_elementos(self, logged_in_home):
        logged_in_home.assert_is_displayed()
    
    def test_saldo_visivel_valor_correto(self, logged_in_home):
        logged_in_home.assert_balance_visible(EXPECTED.balance_amount)
    
    def test_toggle_saldo_funciona(self, logged_in_home):
        logged_in_home.assert_balance_toggle_works()
    
    def test_acoes_rapidas_visiveis(self, logged_in_home):
        logged_in_home.assert_quick_actions_visible()
    
    def test_bottom_nav_4_abas(self, logged_in_home):
        logged_in_home.assert_bottom_nav_visible()
    
    def test_logout_icone_no_toolbar_esquerdo(self, logged_in_home):
        logged_in_home.assert_toolbar_logout_visible()

class TestHomeNavegacao:
    """Navegação bottom nav"""
    
    @pytest.mark.parametrize("tab", ["inicio", "extrato", "cartoes", "perfil"])
    def test_navega_aba_bottom_nav(self, logged_in_home, tab):
        getattr(logged_in_home, f"tap_nav_{tab}")()
        logged_in_home.assert_bottom_nav_item_selected(tab)
```

---

### 4. `tests/test_login_artemis.py` - Testes ARTEMIS Tasks

**Objetivo:** Executar tasks de `tasks.login_tasks` via ARTEMIS Flash/Pro.

```python
from tasks.login_tasks import (
    LOGIN_VALIDO, LOGOUT, LOGIN_INVALIDO, RELOGIN,
    get_tasks_by_category, TaskTemplate
)

class TestArtemisFlash:
    """ARTEMIS Flash - Rápido, reativo"""
    
    @pytest.mark.flash
    def test_login_valido_flash(self, artemis_runner):
        result = artemis_runner.run_flash(LOGIN_VALIDO_MINIMAL)
        assert result.success
        assert "HomeActivity" in result.final_activity
    
    @pytest.mark.flash
    def test_logout_flash(self, artemis_runner, logged_in_artemis):
        result = artemis_runner.run_flash(LOGOUT_MINIMAL)
        assert result.success
        assert "MainSplitActivity" in result.final_activity

class TestArtemisPro:
    """ARTEMIS Pro - Planejado, verificado, checkpoints"""
    
    @pytest.mark.pro
    def test_login_valido_pro_checkpoints(self, artemis_runner):
        result = artemis_runner.run_pro(
            LOGIN_VALIDO,
            verification_level="checkpoints"
        )
        assert result.success
        assert all(cp.passed for cp in result.checkpoints)
    
    @pytest.mark.pro
    def test_relogin_pro(self, artemis_runner):
        result = artemis_runner.run_pro(
            RELOGIN,
            verification_level="checkpoints"
        )
        assert result.success
    
    @pytest.mark.pro
    @pytest.mark.parametrize("task_name", get_tasks_by_category("checkpoints"))
    def test_checkpoints_individuais(self, artemis_runner, task_name):
        task = get_task(task_name)
        result = artemis_runner.run_pro(task, verification_level="checkpoints")
        assert result.success

class TestArtemisDynamic:
    """Tasks dinâmicas via TaskBuilder"""
    
    def test_login_customizado_builder(self, artemis_runner):
        from tasks.task_builder import TaskBuilder
        task = (TaskBuilder("Login CPF inválido")
            .start_at_login()
            .enter_cpf("999.999.999-99")
            .enter_password("0000")
            .tap_enter()
            .verify_error_toast(EXPECTED.error_toast)
            .build())
        result = artemis_runner.run_flash(task)
        assert result.success
```

---

### 5. `core/artemis_runner.py` - Wrapper ARTEMIS

**Objetivo:** Abstrair execução ARTEMIS, coletar evidências, integrar com pytest.

```python
from dataclasses import dataclass
from typing import Optional
import json
import subprocess
from pathlib import Path

@dataclass
class ArtemisResult:
    success: bool
    trace_id: str
    final_activity: str
    duration_seconds: float
    checkpoints: list[CheckpointResult]  # Para Pro
    screenshots: list[Path]
    error: Optional[str] = None

@dataclass
class CheckpointResult:
    name: str
    passed: bool
    details: str

class ArtemisRunner:
    """Wrapper para executar tasks ARTEMIS via MCP/tools"""
    
    def __init__(self, device_serial: str = None, output_dir: Path = None):
        self.device_serial = device_serial or device.serial
        self.output_dir = output_dir or paths.traces
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def run_flash(self, task: str, timeout: int = 60) -> ArtemisResult:
        """Executa task no modo Flash (reativo)"""
        return self._run(task, mode="flash", timeout=timeout)
    
    def run_pro(self, task: str, verification_level: str = "checkpoints", 
                timeout: int = 180) -> ArtemisResult:
        """Executa task no modo Pro (planejado + checkpoints)"""
        return self._run(task, mode="pro", timeout=timeout, 
                        verification_level=verification_level)
    
    def _run(self, task: str, mode: str, timeout: int, 
             verification_level: str = "off") -> ArtemisResult:
        # 1. Salva task em arquivo temporário
        task_file = self.output_dir / f"task_{int(time.time())}.txt"
        task_file.write_text(task, encoding="utf-8")
        
        # 2. Executa via mobile_run_task (MCP) ou CLI
        # Integração com mobile_run_task tool
        ...
        
        # 3. Coleta evidências: screenshots, trace, vídeo
        screenshots = self._collect_screenshots(trace_id)
        
        # 4. Parse resultado
        return ArtemisResult(...)
    
    def _collect_screenshots(self, trace_id: str) -> list[Path]:
        # Baixa screenshots do trace ARTEMIS
        ...
```

---

### 6. `reporting/allure_helpers.py` - Integração Allure

```python
import allure
from allure_commons.types import AttachmentType
from pathlib import Path

class AllureHelper:
    """Helpers para enriquecer relatórios Allure"""
    
    @staticmethod
    def step(name: str, func: callable, *args, **kwargs):
        """Wrapper para step Allure com screenshot automático em falha"""
        with allure.step(name):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                AllureHelper.attach_screenshot(f"Falha em {name}")
                raise
    
    @staticmethod
    def attach_screenshot(name: str, driver=None, path: Path = None):
        """Anexa screenshot ao relatório Allure"""
        if path and path.exists():
            allure.attach.file(str(path), name, AttachmentType.PNG)
        elif driver:
            png = driver.screenshot(format="raw")
            allure.attach.body(png, name, AttachmentType.PNG)
    
    @staticmethod
    def attach_json(name: str, data: dict):
        """Anexa JSON (ex: task ARTEMIS, resultado)"""
        allure.attach(
            json.dumps(data, indent=2, ensure_ascii=False),
            name,
            AttachmentType.JSON
        )
    
    @staticmethod
    def attach_text(name: str, text: str):
        """Anexa texto (ex: task string, log)"""
        allure.attach(text, name, AttachmentType.TEXT)

# Decorador para testes
def allure_test(title: str = None, severity: str = "normal"):
    """Decorador para configurar teste Allure"""
    def decorator(func):
        if title:
            func = allure.title(title)(func)
        func = allure.severity(severity)(func)
        return func
    return decorator
```

---

### 7. `reporting/html_reporter.py` - Report HTML Standalone

```python
from jinja2 import Template
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List
import json
from datetime import datetime

@dataclass
class TestResult:
    name: str
    status: str  # passed, failed, skipped
    duration: float
    error: str = ""
    screenshots: List[str] = None

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>BankingApp - Test Report</title>
    <style>
        body { font-family: system-ui; margin: 2rem; }
        .passed { color: #22c55e; }
        .failed { color: #ef4444; }
        .skipped { color: #f59e0b; }
        table { border-collapse: collapse; width: 100%; }
        th, td { border: 1px solid #e5e7eb; padding: 0.5rem; text-align: left; }
        th { background: #f3f4f6; }
        img { max-width: 300px; cursor: pointer; }
    </style>
</head>
<body>
    <h1>📊 BankingApp Test Report</h1>
    <p>Gerado em: {{ generated_at }}</p>
    <p>Device: {{ device_info }}</p>
    
    <h2>Resumo</h2>
    <p>Total: {{ total }} | ✅ Passed: {{ passed }} | ❌ Failed: {{ failed }} | ⏭️ Skipped: {{ skipped }}</p>
    
    <h2>Detalhes</h2>
    <table>
        <tr><th>Teste</th><th>Status</th><th>Duração</th><th>Erro</th><th>Screenshots</th></tr>
        {% for test in tests %}
        <tr>
            <td>{{ test.name }}</td>
            <td class="{{ test.status }}">{{ test.status.upper() }}</td>
            <td>{{ test.duration }}s</td>
            <td>{{ test.error }}</td>
            <td>
                {% if test.screenshots %}
                    {% for img in test.screenshots %}
                    <img src="{{ img }}" onclick="window.open(this.src)">
                    {% endfor %}
                {% endif %}
            </td>
        </tr>
        {% endfor %}
    </table>
</body>
</html>
"""

class HTMLReporter:
    """Gera report HTML standalone (sem Allure)"""
    
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.results: List[TestResult] = []
    
    def add_result(self, result: TestResult):
        self.results.append(result)
    
    def generate(self, device_info: str = "") -> Path:
        passed = sum(1 for r in self.results if r.status == "passed")
        failed = sum(1 for r in self.results if r.status == "failed")
        skipped = sum(1 for r in self.results if r.status == "skipped")
        
        html = Template(HTML_TEMPLATE).render(
            generated_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            device_info=device_info,
            total=len(self.results),
            passed=passed,
            failed=failed,
            skipped=skipped,
            tests=self.results
        )
        
        report_path = self.output_dir / f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        report_path.write_text(html, encoding="utf-8")
        return report_path
```

---

## 🔄 Migração dos Testes Legados

### `test_login.py` (Legado - 460 linhas) → Mapeamento

| Código Legado | Nova Estrutura |
|--------------|----------------|
| `test_login_valid()` | `TestLoginValido.test_login_valido_retorna_home` |
| `test_login_invalid_*` | `TestLoginInvalido` (parametrizado) |
| `test_enter_button_state_*` | `TestLoginEstados` |
| `test_logout()` | `TestLogout.test_logout_limpa_campos` |
| `run_artemis_task()` | `ArtemisRunner.run_flash/pro()` |
| Fixtures acopladas | `fixtures/conftest.py` isolado |

### `test_login_real.py` (Legado - 500 linhas) → Mapeamento

| Código Legado | Nova Estrutura |
|--------------|----------------|
| UIAutomator2 direto | Screen Objects (LoginScreen/HomeScreen) |
| `time.sleep()` hardcoded | `wait_helpers` + BaseScreen waits |
| Seletores hardcoded | `screens.elements` centralizados |
| Assertions manuais | `assert_*` fluentes nos Screen Objects |

### `conftest.py` (Legado) → Mapeamento

| Legado | Novo |
|--------|------|
| `driver` fixture acoplada | `fixtures/conftest.py` limpa |
| Setup manual app | `BaseScreen.verify_on_load=True` |
| Cleanup manual | `autouse` fixtures + `yield` |

---

## ✅ Checklist da Etapa 3

- [ ] `fixtures/__init__.py` - Exports
- [ ] `fixtures/conftest.py` - Fixtures: driver, login_screen, home_screen, logged_in_home, artemis_runner, cleanup
- [ ] `tests/__init__.py` - Exports
- [ ] `tests/test_login.py` - Testes Login (Screen Objects + parametrize)
- [ ] `tests/test_home.py` - Testes Home (Screen Objects)
- [ ] `tests/test_login_artemis.py` - Testes ARTEMIS (Flash/Pro + TaskBuilder)
- [ ] `core/__init__.py` - Exports
- [ ] `core/artemis_runner.py` - Wrapper ARTEMIS + evidências
- [ ] `reporting/__init__.py` - Exports
- [ ] `reporting/allure_helpers.py` - Steps, screenshots, anexos Allure
- [ ] `reporting/html_reporter.py` - Report HTML standalone
- [ ] Documentação completa (este arquivo)

---

## 🚀 Como Rodar (Pós-Etapa 3)

```bash
# Todos os testes (Screen Objects)
pytest tests/artemis/tests/test_login.py tests/artemis/tests/test_home.py -v

# Apenas ARTEMIS Flash
pytest tests/artemis/tests/test_login_artemis.py -v -m flash

# Apenas ARTEMIS Pro (checkpoints)
pytest tests/artemis/tests/test_login_artemis.py -v -m pro

# Com Allure
pytest tests/artemis/tests/ --alluredir=tests/artemis/reports/allure
allure serve tests/artemis/reports/allure

# Com HTML standalone
pytest tests/artemis/tests/ --html=tests/artemis/reports/report.html

# Data-driven (inválidos)
pytest tests/artemis/tests/test_login.py::TestLoginInvalido -v
```

---

## 🔗 Próximos Passos (Etapa 4)

| Arquivo | Descrição |
|---------|-----------|
| `conftest.py` raiz limpo | Remover acoplamento com test_login legacy |
| `pytest.ini` / `pyproject.toml` | Configuração pytest, markers, paths |
| `Makefile` / `scripts/` | Comandos úteis: `make test`, `make test-flash`, `make report` |
| CI/CD (GitHub Actions) | Pipeline: lint → test → artemis → report |
| `DOCS_REESTRUTURACAO_ETAPA4.md` | Documentação final |

---

**Pronto para implementar a Etapa 3?** Começo pelo `fixtures/conftest.py` 🚀