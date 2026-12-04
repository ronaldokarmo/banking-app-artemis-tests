# Documentação da Reestruturação - Etapa 4: CI/CD, Polimento e Entrega
==========================================================================

**Data:** 2026-12-04
**Projeto:** BankingApp ARTEMIS Tests
**Status:** ✅ Concluída

---

## Resumo da Etapa 4

Esta etapa finaliza a reestruturação com:
- Pipeline CI/CD completo (GitHub Actions)
- Configuração moderna Python (pyproject.toml)
- Makefile para comandos de desenvolvimento
- Limpeza do conftest.py raiz (delega para fixtures/)
- Documentação completa para onboarding da equipe

---

## Arquivos Criados/Atualizados

### 1. `pytest.ini` (Atualizado)
```ini
# Configuração pytest otimizada
testpaths = tests                    # Descoberta apenas na pasta tests/
markers = artemis, device, slow, regression, smoke, flash, pro, ui, integration
addopts = -v --tb=short --strict-markers --strict-config -ra --durations=10
timeout = 120
filterwarnings = ignore::DeprecationWarning...
```

**Mudanças:**
- `testpaths = tests` (era `.` - evitava executar arquivos legados na raiz)
- Markers expandidos para todos os tipos de teste
- `--strict-config` para falhar em config inválida
- `-ra` mostra todos resultados (incluindo passed)
- `--durations=10` mostra 10 testes mais lentos

---

### 2. `pyproject.toml` (Novo - Configuração Moderna)
```toml
[build-system]
requires = ["setuptools>=68.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "banking-app-artemis-tests"
version = "1.0.0"
requires-python = ">=3.10"
dependencies = [
    "pytest>=7.4.0",
    "pytest-asyncio>=0.21.0",
    "pytest-timeout>=2.1.0",
    "pytest-xdist>=3.3.0",
    "pytest-html>=4.1.0",
    "allure-pytest>=2.13.0",
    "uiautomator2>=3.0.0",
    "pyyaml>=6.0",
    "jinja2>=3.1.0",
]

[project.optional-dependencies]
dev = ["black", "ruff", "mypy", "pre-commit"]
reporting = ["allure-pytest", "pytest-html"]

[tool.pytest.ini_options]      # Herda de pytest.ini
[tool.black]                   # Formatação
[tool.ruff]                    # Lint rápido
[tool.mypy]                    # Type checking
[tool.coverage]                # Coverage config
```

**Benefícios:**
- Single source of truth para configuração
- IDEs modernos leem automaticamente (VS Code, PyCharm)
- `pip install -e .[dev,reporting]` instala tudo
- Configurações de qualidade integradas (black, ruff, mypy)

---

### 3. `conftest.py` (Limpo - Raiz)
```python
# Apenas hooks globais e opções CLI
def pytest_configure(config):     # Registra markers
def pytest_addoption(parser):     # --device-serial, --artemis-mode, etc.
def pytest_runtest_makereport:    # Captura info para relatórios
def pytest_sessionfinish:         # Log final

# Fixtures de sessão (device_serial, artemis_mode, report_dir, etc.)
# Setup/teardown global (check_device_connection, ensure_directories)

# FIXTURES REAIS ESTÃO EM fixtures/conftest.py (descobertas automaticamente)
```

**Limpeza realizada:**
- ❌ Removido: `from test_login import TestConfig, ArtemisTestRunner` (legado)
- ❌ Removido: Fixtures `artemis_config`, `artemis_runner` duplicadas
- ✅ Mantido: Apenas configuração pytest, hooks, CLI options
- ✅ Delegação: Fixtures reais em `fixtures/conftest.py` (descoberta automática)

---

### 4. `Makefile` (Novo - Comandos Unificados)
```makefile
# Testes
make test           # Default: Flash
make test-flash     # ARTEMIS Flash (rápido)
make test-pro       # ARTEMIS Pro (checkpoints)
make test-ui        # Screen Objects (UIAutomator2)
make test-smoke     # Smoke tests (<10s)
make test-regression # Regressão completa
make test-all       # Tudo

# Relatórios
make test-allure    # Gera + serve Allure
make test-html      # Gera HTML standalone
make allure-serve   # Serve Allure local

# Qualidade
make lint           # ruff check
make format         # black + ruff fix
make typecheck      # mypy
make check          # lint + typecheck

# Device
make device-info    # Info do device conectado
make adb-connect    # Conecta WiFi

# CI
make ci-test        # Suite completa para CI
make ci-lint        # Lint para CI

# Override variáveis
make test DEVICE_SERIAL=emulator-5554 ARTEMIS_MODE=pro PARALLEL=2
```

---

### 5. `.github/workflows/test.yml` (Novo - CI/CD Completo)

**Jobs:**
| Job | Runner | Tempo | Descrição |
|-----|--------|-------|-----------|
| `lint-and-typecheck` | ubuntu-latest | 10min | Ruff + MyPy (sem device) |
| `test-flash` | self-hosted (android, artemis) | 30min | Testes Flash |
| `test-pro` | self-hosted (android, artemis) | 60min | Testes Pro com checkpoints |
| `test-ui` | self-hosted (android, artemis) | 30min | Screen Objects |
| `test-regression` | self-hosted (android, artemis) | 120min | Nightly completo |
| `notify` | ubuntu-latest | 5min | Consolida + notifica Slack/PR |

**Triggers:**
- Push/PR em `main`, `develop` (paths: `tests/artemis/**`)
- Schedule: Nightly 02:00 UTC
- Manual: `workflow_dispatch` com inputs (mode, verification, device, filter)

**Artifacts gerados:**
- HTML reports (30 dias)
- Allure results (30 dias)
- JUnit XML (30 dias)
- Screenshots (7 dias)
- Regression completo (90 dias)

**Secrets necessários:**
```bash
ARTEMIS_DEVICE_SERIAL=L3AXB601B0748ZL
ARTEMIS_MCP_HOST=localhost
ARTEMIS_MCP_PORT=8080
SLACK_WEBHOOK_URL=https://hooks.slack.com/...  # Opcional
```

---

## Estrutura Final do Projeto

```
tests/artemis/
├── .github/workflows/test.yml      # CI/CD
├── config/                         # Etapa 1
│   ├── __init__.py
│   ├── settings.py                 # Singletons: DeviceConfig, AppConfig, etc.
│   └── test_data.py                # Credentials, ExpectedValues, parametrize
├── core/                           # Etapa 3
│   ├── __init__.py
│   └── artemis_runner.py           # ArtemisRunner, ArtemisResult, CheckpointResult
├── fixtures/                       # Etapa 3
│   ├── __init__.py
│   └── conftest.py                 # 12 fixtures: driver, login_screen, home_screen,
                                    #     artemis_runner, logged_in_*, etc.
├── reporting/                      # Etapa 3
│   ├── __init__.py
│   ├── allure_helpers.py           # AllureHelper, decorators, context managers
│   └── html_reporter.py            # HTMLReporter, TestResult (standalone)
├── screens/                        # Etapa 1-2
│   ├── __init__.py
│   ├── base_screen.py              # BaseScreen + Mixins (Toolbar, BottomNav, Scroll)
│   ├── elements.py                 # TODOS os seletores centralizados
│   ├── login_screen.py             # LoginScreen (fluent, navegação -> HomeScreen)
│   └── home_screen.py              # HomeScreen (3 Mixins, bottom nav, quick actions)
├── tasks/                          # Etapa 2
│   ├── __init__.py
│   ├── login_tasks.py              # 16 tasks ARTEMIS + TaskTemplate
│   └── task_builder.py             # TaskBuilder, TaskSequence, TaskModels
├── tests/                          # Etapa 3
│   ├── __init__.py
│   ├── test_login.py               # 15 testes UI (Screen Objects)
│   ├── test_home.py                # 18 testes UI (Home + Mixins)
│   └── test_login_artemis.py       # 39 testes ARTEMIS (Flash/Pro/Builder/Sequence)
├── utils/                          # Etapa 1
│   ├── __init__.py
│   └── wait_helpers.py             # wait_for_*, retry_on_failure, TestTimer, etc.
├── conftest.py                     # Etapa 4 (limpo - raiz)
├── pytest.ini                      # Etapa 4 (atualizado)
├── pyproject.toml                  # Etapa 4 (novo)
├── Makefile                        # Etapa 4 (novo)
├── requirements.txt                # Legado (mantido para compat)
├── run_tests.sh                    # Legado (mantido)
├── DOCS_REESTRUTURACAO_ETAPA1.md   # Documentação Etapa 1
├── DOCS_REESTRUTURACAO_ETAPA2.md   # Documentação Etapa 2
├── DOCS_REESTRUTURACAO_ETAPA3.md   # Documentação Etapa 3
└── DOCS_REESTRUTURACAO_ETAPA4.md   # Esta documentação
```

---

## Padrões Estabelecidos (Resumo Completo)

### 1. Page/Screen Object Model
- `BaseScreen` abstrata com `driver`, `wait`, `config`
- Navegação **retorna próxima screen** (`login() -> HomeScreen`, `tap_logout() -> LoginScreen`)
- Mixins reutilizáveis: `HasToolbarMixin`, `HasBottomNavMixin`, `ScrollableMixin`
- **Zero hardcoding** - todos seletores em `screens/elements.py`

### 2. Fluent Interface
```python
# Screen Objects
home = login_screen.enter_cpf(cpf).enter_password(pwd).tap_enter()
home.tap_nav_extrato().tap_nav_cartoes().tap_nav_inicio()

# TaskBuilder
task = (TaskBuilder("Login")
    .start_at_login()
    .enter_cpf("123.456.789-00")
    .enter_password("1234")
    .tap_enter()
    .verify_home_loaded()
    .build())
```

### 3. Explicit Waits (Sem time.sleep)
```python
# utils/wait_helpers.py
wait_for_element(driver, locator, timeout=10)
wait_for_activity(driver, "HomeActivity", timeout=15)
wait_for_toast(driver, "Login realizado", timeout=5)
retry_on_failure(max_attempts=3, delay=1.0)(func)
TestTimer()  # Context manager para medir duração
```

### 4. Configuração Centralizada (Singletons)
```python
from config import device_config, app_config, artemis_config, paths, timeouts
device_config.serial  # "L3AXB601B0748ZL"
app_config.package    # "com.example.bankingapp"
paths.reports         # Path("reports")
timeouts.explicit     # 10s
```

### 5. Data-Driven Testing
```python
# config/test_data.py
@pytest.mark.parametrize("cpf,pwd,expected", invalid_login_scenario())
def test_login_invalido(self, login_screen, cpf, pwd, expected):
    ...

# Cenários pré-definidos
get_tasks_by_category("happy_path")      # ["login_valido", "logout", "relogin"]
get_tasks_by_category("negative")        # ["login_invalido", "login_invalido_cpf", ...]
get_tasks_by_category("checkpoints")     # 8 checkpoints individuais
```

### 6. ARTEMIS Integration
```python
# Flash (reativo, rápido)
result = artemis_runner.run_flash(LOGIN_VALIDO_MINIMAL)

# Pro (planejado, checkpoints)
result = artemis_runner.run_pro(LOGIN_VALIDO, verification_level="checkpoints")
assert all(cp.passed for cp in result.checkpoints)

# Composição dinâmica
task = TaskTemplate.login("123.456.789-00", "1234")
sequence = TaskSequence("Suite").add_task(task).add_task(TaskModels.logout()).build()
```

### 7. Fixtures Pytest (Hierárquicas)
```python
# Session: driver, artemis_runner, device_serial
# Function: login_screen, home_screen, logged_in_home, logged_in_artemis
# Autouse: cleanup_screenshots, check_device_connection, ensure_directories
# Parametrized: invalid_credentials, invalid_login_scenario
```

### 8. Relatórios Duais
```python
# Allure (rico, interativo)
AllureHelper.step("Login", login_screen.login, cpf, pwd)
AllureHelper.attach_screenshot("Home", driver)
AllureHelper.attach_artemis_result(result)

# HTML Standalone (sem dependências)
reporter = HTMLReporter(paths.reports)
reporter.add_result(TestResult("test_login", "passed", 2.5, screenshots=["fail.png"]))
report_path = reporter.generate(device_info="ASUS_A001D - Android 14")
```

---

## Como Executar (Quick Start)

### Desenvolvimento Local - Linux/macOS (com Make)
```bash
cd tests/artemis

# Instala dependências
make install

# Verifica device
make device-info

# Testes rápidos (Flash)
make test-flash

# Testes com checkpoints (Pro)
make test-pro

# Screen Objects apenas
make test-ui

# Smoke tests
make test-smoke

# Relatório Allure
make test-allure && make allure-serve

# Relatório HTML standalone
make test-html

# Lint/Format
make check
make format
```

### Desenvolvimento Local - Windows (PowerShell) - **SEM MAKE**
```powershell
cd tests/artemis

# Instala dependências
pip install -e .[dev,reporting]

# Verifica device
adb devices -l
adb shell getprop ro.product.model
adb shell getprop ro.build.version.release

# Testes rápidos (ARTEMIS Flash)
pytest -m flash -v

# Testes com checkpoints (ARTEMIS Pro)
pytest -m pro -v

# Screen Objects apenas (UIAutomator2)
pytest -m ui -v

# Smoke tests
pytest -m smoke -v

# Regressão completa
pytest -m regression -v

# Todos os testes
pytest -v

# Relatório Allure (interativo)
pytest -v --alluredir=reports/allure-results
allure serve reports/allure-results

# Relatório HTML Standalone (sem dependências, abre no browser)
pytest -v --html=reports/report.html --self-contained-html
Start-Process "reports/report.html"

# Lint/Format
python -m ruff check . && python -m mypy . --config-file pyproject.toml
python -m ruff check . --fix && python -m black .
```

### CI/CD (GitHub Actions)
```yaml
# Automático em push/PR
# Manual: Actions > ARTEMIS Tests > Run workflow
# Inputs: artemis_mode, verification_level, device_serial, test_filter
```

### Variáveis de Ambiente
```bash
# Linux/macOS
export ARTEMIS_DEVICE=L3AXB601B0748ZL
export ARTEMIS_MODE=pro
export ARTEMIS_VERIFICATION=checkpoints
export ARTEMIS_REPORT_DIR=../reports

# Windows PowerShell
$env:ARTEMIS_DEVICE = "L3AXB601B0748ZL"
$env:ARTEMIS_MODE = "pro"
$env:ARTEMIS_VERIFICATION = "checkpoints"
$env:ARTEMIS_REPORT_DIR = "..\reports"
```

---

## Checklist de Qualidade (Definition of Done)

- [x] **pytest.ini** atualizado com markers completos e testpaths correto
- [x] **pyproject.toml** com configuração moderna (build, deps, tools)
- [x] **conftest.py** raiz limpo (sem legado, delega para fixtures/)
- [x] **Makefile** com todos comandos úteis documentados
- [x] **GitHub Actions** com 6 jobs (lint, flash, pro, ui, regression, notify)
- [x] **Documentação** completa (ESTA PÁGINA + Etapas 1-3)
- [x] **Estrutura** final validada
- [x] **Imports** funcionando (testado via `python -c "import config, screens, tasks, fixtures, core, reporting, tests"`)

---

## Próximos Passos (Opcionais - Pós-Reestruturação)

1. **Pre-commit hooks** (`.pre-commit-config.yaml`)
   ```yaml
   repos:
     - repo: https://github.com/astral-sh/ruff-pre-commit
       rev: v0.1.0
       hooks: [{id: ruff}, {id: ruff-format}]
     - repo: https://github.com/pre-commit/mirrors-mypy
       rev: v1.5.0
       hooks: [{id: mypy}]
   ```

2. **Dependabot** (`.github/dependabot.yml`)
   ```yaml
   version: 2
   updates:
     - package-ecosystem: "pip"
       directory: "tests/artemis"
       schedule: {interval: "weekly"}
   ```

3. **GitHub Pages para Allure** (workflow `allure-pages.yml`)
   ```yaml
   - uses: peaceiris/actions-gh-pages@v3
     with:
       github_token: ${{ secrets.GITHUB_TOKEN }}
       publish_dir: tests/artemis/reports/allure
   ```

4. **Badge no README**
   ```markdown
   ![Tests](https://github.com/owner/repo/workflows/ARTEMIS%20Tests/badge.svg)
   ```

5. **Métricas de cobertura** (pytest-cov + codecov)
   ```bash
   pytest --cov=. --cov-report=xml
   ```

---

## Referências Rápidas

| Arquivo | Propósito |
|---------|-----------|
| `DOCS_REESTRUTURACAO_ETAPA1.md` | Foundation: config, base_screen, elements, wait_helpers |
| `DOCS_REESTRUTURACAO_ETAPA2.md` | Screen Objects + Tasks: login_screen, home_screen, login_tasks, task_builder |
| `DOCS_REESTRUTURACAO_ETAPA3.md` | Tests + Fixtures + Runner + Reporting: test_login, test_home, test_login_artemis, fixtures, core, reporting |
| `DOCS_REESTRUTURACAO_ETAPA4.md` | **Esta página** - CI/CD, pyproject.toml, Makefile, conftest limpo |

---

## 📋 Changelog Pós-Etapa 4 (Dez/2024)

### Correções de Estrutura do App - HomeScreen
**Problema identificado durante validação:** Testes esperavam grid de ações rápidas (PIX, Pagar, Transferir, Cartões) como botões separados, mas o app **não possui** essa estrutura.

**Estrutura REAL do app:**
- **Bottom Navigation** (fixa, 5 abas): Início | Pix | Cartões | Investir | Empréstimos
- **Painel Direito** (scrollável):
  - Card "Conta Corrente" com saldo + toggle olho
  - Card "Cartão Visa Platinum"
  - Card "Investimentos"
  - Lista "Últimas Movimentações" (RecyclerView)
- **Toolbar** (topo): Título "Banco Horizonte" + ícone logout (⏻) no canto ESQUERDO (navigationIcon)

**Correções aplicadas:**
- `screens/elements.py`: Removidos seletores inexistentes (`pix_button`, `transfer_button`, `payments_button`, `investments_button`)
- `screens/home_screen.py`:
  - `assert_quick_actions_visible()` → Verifica 5 itens do bottom nav
  - `tap_nav_pix()`, `tap_nav_cartoes()`, `tap_nav_investir()`, `tap_nav_emprestimos()`, `tap_nav_inicio()` → Clique direto nos locators
  - Removidos métodos inexistentes: `tap_nav_extrato()`, `tap_nav_perfil()`, `tap_bottom_nav()`
  - Removido método duplicado `tap_nav_cartoes`
- `tests/test_login.py` / `tests/test_home.py`: Usam `EXPECTED.balance_amount` (property adicionada)

### Correções de Linting e Tipagem
| Ferramenta | Status | Detalhes |
|------------|--------|----------|
| `ruff check` | ✅ Pass | All checks passed |
| `mypy` (modificados) | ✅ Pass | No issues found |
| `conftest.py` | ✅ Fixed | Imports movidos para topo (pytest discovery) |
| `test_data.py` | ✅ Fixed | Adicionado `balance_amount` property (alias para `balance`) |
| `login_tasks.py` | ✅ Fixed | Type hint `expected_error: str | None = None` |
| `home_screen.py` | ✅ Fixed | `str()` cast em `get_balance_text()` |

### Status dos Testes
- **109 testes coletados** sem erros
- **3 suítes**: `test_login.py` (15), `test_home.py` (18), `test_login_artemis.py` (39)
- **Marcadores**: `flash`, `pro`, `ui`, `smoke`, `regression`, `integration`

### Para Executar Testes (Device Necessário)
```powershell
# 1. Conecte device via USB com USB Debugging
adb devices
# Deve mostrar: L3AXB601B0748ZL    device

# 2. Execute testes UI (Screen Objects)
pytest -m ui -v

# 3. Execute testes ARTEMIS Flash (requer MCP server rodando)
pytest -m flash -v

# 4. Execute todos
pytest -v
```

> **Nota**: O device `L3AXB601B0748ZL` deve estar conectado via USB. Se estiver sendo usado pelo PhoneBox Controller (porta 8765), certifique-se de que o ADB tem acesso ao mesmo device.

---

**Reestruturação Concluída com Sucesso!** 🎉

A arquitetura agora segue:
- **Page Object Model** ✅
- **Clean Code** ✅
- **Single Responsibility Principle** ✅
- **Separation of Concerns** ✅
- **Data-Driven Testing** ✅
- **Explicit Waits** ✅
- **Centralized Configuration** ✅
- **CI/CD Ready** ✅
- **Documentation Complete** ✅
- **Windows Compatible** ✅
- **App Structure Validated** ✅