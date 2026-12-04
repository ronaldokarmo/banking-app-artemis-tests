# BankingApp ARTEMIS Tests
[![Tests](https://github.com/OWNER/REPO/workflows/ARTEMIS%20Tests/badge.svg)](https://github.com/OWNER/REPO/actions/workflows/test.yml)
[![Allure Report](https://img.shields.io/badge/Allure-Report-blue?logo=allure)](https://OWNER.github.io/REPO/allure/)
[![Codecov](https://codecov.io/gh/OWNER/REPO/branch/main/graph/badge.svg)](https://codecov.io/gh/OWNER/REPO)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://python.org)
[![License](https://img.shields.io/badge/License-Proprietary-red)](LICENSE)

---

Suíte de testes automatizados para o app **BankingApp** usando **ARTEMIS** (mobile AI automation) + **UIAutomator2** (Screen Objects).

**Stack**: Python 3.10+ | pytest | ARTEMIS MCP | UIAutomator2 | Allure | GitHub Actions

---

## 📋 Visão Geral da Arquitetura

### Padrões Aplicados
- ✅ **Page/Screen Object Model** - Encapsulamento por tela
- ✅ **Clean Code** - Nomes expressivos, funções pequenas, sem duplicação
- ✅ **Single Responsibility** - Cada módulo tem uma responsabilidade
- ✅ **Fluent Interface** - Method chaining (`login.enter_cpf().enter_pwd().tap_enter()`)
- ✅ **Data-Driven Testing** - Parametrização centralizada
- ✅ **Explicit Waits** - Zero `time.sleep()`, waits condicionais reutilizáveis
- ✅ **Centralized Config** - Singletons para device, app, timeouts, paths

### Estrutura do Projeto
```
tests/artemis/
├── config/              # Configuração centralizada (singletons)
│   ├── settings.py      # DeviceConfig, AppConfig, ArtemisConfig, Paths, Timeouts
│   └── test_data.py     # Credentials, ExpectedValues, parametrize helpers
├── core/                # Core runners
│   └── artemis_runner.py # ArtemisRunner, ArtemisResult, CheckpointResult
├── fixtures/            # Pytest fixtures (12 fixtures)
│   └── conftest.py      # driver, login_screen, home_screen, artemis_runner, etc.
├── reporting/           # Relatórios duais
│   ├── allure_helpers.py # AllureHelper, decorators, context managers
│   └── html_reporter.py  # HTMLReporter standalone (sem Allure)
├── screens/             # Screen Objects
│   ├── base_screen.py   # BaseScreen + Mixins (Toolbar, BottomNav, Scroll)
│   ├── elements.py      # TODOS os seletores centralizados
│   ├── login_screen.py  # LoginScreen (fluent, navegação → HomeScreen)
│   └── home_screen.py   # HomeScreen (3 Mixins, bottom nav, quick actions)
├── tasks/               # ARTEMIS Tasks + Builder
│   ├── login_tasks.py   # 16 tasks descritivas + 8 checkpoints
│   └── task_builder.py  # TaskBuilder, TaskSequence, TaskModels (fluent API)
├── tests/               # Testes organizados por tipo
│   ├── test_login.py    # 15 testes UI (Screen Objects)
│   ├── test_home.py     # 18 testes UI (Home + Mixins)
│   └── test_login_artemis.py # 39 testes ARTEMIS (Flash/Pro/Builder/Sequence/Template/Discovery/Evidências/Integração/Performance)
├── utils/               # Helpers reutilizáveis
│   └── wait_helpers.py  # wait_for_*, retry_on_failure, TestTimer, DefaultTimeouts
├── .github/workflows/   # CI/CD
│   ├── test.yml         # Pipeline principal (6 jobs)
│   └── allure-pages.yml # Deploy Allure para GitHub Pages
├── pytest.ini           # Config pytest
├── pyproject.toml       # Config moderna (build, deps, tools)
├── Makefile             # Comandos unificados (25+)
├── .pre-commit-config.yaml # Pre-commit hooks
├── .commitlintrc.json   # Conventional commits
├── dependabot.yml       # Dependabot auto-updates
├── codecov.yml          # Codecov config
└── DOCS_REESTRUTURACAO_ETAPA*.md # Documentação 4 etapas
```

---

## 🚀 Quick Start

### Pré-requisitos
```bash
# Device Android com USB Debugging
adb devices
# Deve mostrar: L3AXB601B0748ZL    device

# App instalado
adb shell pm list packages com.example.bankingapp
```

### Instalação
```bash
cd tests/artemis

# Instala dependências (prod + dev + reporting)
make install
# ou: pip install -e .[dev,reporting]

# Instala pre-commit hooks
make setup-hooks
```

### Execução de Testes
```bash
# Testes rápidos (ARTEMIS Flash)
make test-flash

# Testes com checkpoints (ARTEMIS Pro)
make test-pro

# Screen Objects apenas (UIAutomator2)
make test-ui

# Smoke tests (<10s)
make test-smoke

# Regressão completa
make test-regression

# Todos os testes
make test-all
```

### Relatórios
```bash
# Allure (interativo)
make test-allure && make allure-serve

# HTML Standalone (sem dependências)
make test-html
# Abre: reports/report.html
```

### Qualidade de Código
```bash
make lint       # ruff check
make format     # black + ruff fix
make typecheck  # mypy
make check      # lint + typecheck
```

### Device
```bash
make device-info    # Info do device conectado
make adb-connect    # Conecta ADB over WiFi
```

---

## 📊 Testes Coletados: **109**

| Módulo | Testes | Tipo |
|--------|--------|------|
| `test_login.py` | 15 | UI (Screen Objects) |
| `test_home.py` | 18 | UI (Home + Mixins) |
| `test_login_artemis.py` | 39 | ARTEMIS (Flash/Pro/Builder/Sequence/Template/Discovery/Evidências/Integração/Performance) |
| Checkpoints parametrizados | 8 | Pro individuais |
| Descoberta dinâmica | 5 | Categorias/task listing |

### Marcadores (Markers)
```bash
pytest -m flash      # ARTEMIS Flash (rápido)
pytest -m pro        # ARTEMIS Pro (checkpoints)
pytest -m ui         # UIAutomator2 direto
pytest -m smoke      # Testes rápidos (<10s)
pytest -m regression # Suite completa
pytest -m integration # Screen Objects + ARTEMIS
```

---

## 🔧 CI/CD - GitHub Actions

### Pipeline Principal (`.github/workflows/test.yml`)
| Job | Runner | Tempo | Descrição |
|-----|--------|-------|-----------|
| `lint-and-typecheck` | ubuntu-latest | 10min | Ruff + MyPy |
| `test-flash` | self-hosted (android, artemis) | 30min | Testes Flash |
| `test-pro` | self-hosted (android, artemis) | 60min | Testes Pro com checkpoints |
| `test-ui` | self-hosted (android, artemis) | 30min | Screen Objects |
| `test-regression` | self-hosted (android, artemis) | 120min | Nightly completo |
| `notify` | ubuntu-latest | 5min | Consolida + Slack/PR comment |

### Triggers
- Push/PR em `main`, `develop` (paths: `tests/artemis/**`)
- Schedule: Nightly 02:00 UTC
- Manual: `workflow_dispatch` com inputs (mode, verification, device, filter)

### Secrets Necessários
```bash
ARTEMIS_DEVICE_SERIAL=L3AXB601B0748ZL
ARTEMIS_MCP_HOST=localhost
ARTEMIS_MCP_PORT=8080
SLACK_WEBHOOK_URL=https://hooks.slack.com/...  # Opcional
```

### Allure Reports no GitHub Pages (`.github/workflows/allure-pages.yml`)
- URL: `https://OWNER.github.io/REPO/allure/`
- Habilitar: Settings > Pages > Source: GitHub Actions

---

## 🎯 ARTEMIS Integration

### Flash (Reativo, Rápido)
```python
result = artemis_runner.run_flash(LOGIN_VALIDO_MINIMAL)
assert result.success
assert "HomeActivity" in result.final_activity
assert result.duration_seconds < 30
```

### Pro (Planejado, Checkpoints)
```python
result = artemis_runner.run_pro(
    LOGIN_VALIDO,
    verification_level="checkpoints"
)
assert result.success
assert all(cp.passed for cp in result.checkpoints)
assert len(result.checkpoints) >= 5
```

### Composição Dinâmica (TaskBuilder)
```python
# Builder fluente
task = (TaskBuilder("Login customizado")
    .start_at_login()
    .enter_cpf("999.999.999-99")
    .enter_password("0000")
    .tap_enter()
    .verify_error_toast("CPF ou senha inválidos")
    .build())

# Sequence
sequence = (TaskSequence("Suite")
    .add_task(TaskModels.valid_login())
    .add_task(TaskModels.logout())
    .add_task(TaskModels.valid_login())
    .build())

# Models prontos
task = TaskModels.valid_login()
task = TaskModels.invalid_login("111.111.111-11", "1234")
task = TaskModels.full_regression()
```

### Descoberta Dinâmica
```python
from tasks import get_task, get_tasks_by_category, list_all_tasks

get_task("login_valido")                    # Retorna task string
get_tasks_by_category("happy_path")         # ["login_valido", "logout", "relogin"]
get_tasks_by_category("negative")           # 3 tasks
get_tasks_by_category("checkpoints")        # 8 checkpoints
list_all_tasks()                            # Dict com preview
```

---

## 📱 Screen Objects (UIAutomator2 Direto)

### Fluent Navigation
```python
# Login → Home (retorna HomeScreen)
home = login_screen.enter_cpf(cpf).enter_password(pwd).tap_enter()

# Home → Login (retorna LoginScreen)
login = home.tap_logout()

# Bottom Nav
home.tap_nav_extrato().tap_nav_cartoes().tap_nav_inicio()
```

### Mixins Reutilizáveis
```python
# HasToolbarMixin
home.assert_toolbar_title("Início")
home.assert_toolbar_logout_visible()  # Ícone ⏻ no CANTO ESQUERDO

# HasBottomNavMixin
home.tap_nav_tab("pix")
home.assert_bottom_nav_item_selected("pix")

# ScrollableMixin
home.scroll_to_bottom()
home.scroll_to_top()
```

### Assertions Integradas
```python
home.assert_balance_visible("R$ 12.345,67")
home.assert_balance_toggle_works()
home.assert_quick_actions_visible()
home.assert_bottom_nav_visible()
```

---

## 📝 Data-Driven Testing

```python
from config.test_data import EXPECTED, VALID_USER, invalid_login_scenario

# Credenciais centralizadas
login_screen.login_with_credentials(VALID_USER)

# Valores esperados
home.assert_balance_visible(EXPECTED.balance_amount)

# Parametrização
@pytest.mark.parametrize("cpf,pwd,expected", invalid_login_scenario())
def test_login_invalido(self, login_screen, cpf, pwd, expected):
    ...
```

---

## 🔄 Fixtures Pytest (Hierárquicas)

```python
# Session
driver                    # UIAutomator2 device (session)
artemis_runner           # ArtemisRunner (session)
device_serial            # Serial do device (session)

# Function
login_screen             # LoginScreen fresh (function)
home_screen              # HomeScreen fresh (function)
logged_in_home           # HomeScreen logado (function)
logged_in_artemis        # ArtemisResult logado (function)

# Autouse
cleanup_screenshots      # Limpa screenshots (function, autouse)
check_device_connection  # Verifica device (session, autouse)
ensure_directories       # Cria dirs reports/screenshots (session, autouse)

# Parametrized
invalid_credentials      # 5 cenários inválidos
invalid_login_scenario   # 5 cenários com expected toast
```

---

## 📄 Relatórios Duais

### Allure (Rico, Interativo)
```python
AllureHelper.step("Login", login_screen.login, cpf, pwd)
AllureHelper.attach_screenshot("Home", driver)
AllureHelper.attach_artemis_result(result)
```
```bash
make test-allure && make allure-serve
```

### HTML Standalone (Sem Dependências)
```python
reporter = HTMLReporter(paths.reports)
reporter.add_result(TestResult("test_login", "passed", 2.5, screenshots=["fail.png"]))
report_path = reporter.generate(device_info="ASUS_A001D - Android 14")
```
```bash
make test-html
# Abre: reports/report.html
```

---

## 🛠️ Makefile - Comandos Principais

| Comando | Descrição |
|---------|-----------|
| `make test` | Default: test-flash |
| `make test-flash` | ARTEMIS Flash |
| `make test-pro` | ARTEMIS Pro com checkpoints |
| `make test-ui` | Screen Objects (UIAutomator2) |
| `make test-smoke` | Smoke tests |
| `make test-regression` | Regressão completa |
| `make test-all` | Todos (flash + pro + ui) |
| `make test-allure` | Gera + serve Allure |
| `make test-html` | Gera HTML standalone |
| `make lint` | ruff check |
| `make format` | black + ruff fix |
| `make typecheck` | mypy |
| `make check` | lint + typecheck |
| `make ci-test` | Suite para CI |
| `make device-info` | Info do device |
| `make clean` | Limpa reports/cache |
| `make help` | Mostra todos comandos |

### Override de Variáveis
```bash
make test DEVICE_SERIAL=emulator-5554
make test-flash ARTEMIS_MODE=flash PARALLEL=2
make test-pro ARTEMIS_VERIFICATION=strict
make test-allure REPORT_DIR=../reports
```

---

## 🔗 Links Úteis

- [ARTEMIS Documentation](https://github.com/google/artemis)
- [UIAutomator2](https://github.com/openatx/uiautomator2)
- [pytest-asyncio](https://github.com/pytest-dev/pytest-asyncio)
- [Allure Framework](https://allurereport.org/)
- [Conventional Commits](https://www.conventionalcommits.org/)

---

## 📚 Documentação das Etapas

| Etapa | Documentação | Foco |
|-------|--------------|------|
| 1 | `DOCS_REESTRUTURACAO_ETAPA1.md` | Foundation: config, base_screen, elements, wait_helpers |
| 2 | `DOCS_REESTRUTURACAO_ETAPA2.md` | Screen Objects + Tasks: login_screen, home_screen, login_tasks, task_builder |
| 3 | `DOCS_REESTRUTURACAO_ETAPA3.md` | Tests + Fixtures + Runner + Reporting |
| 4 | `DOCS_REESTRUTURACAO_ETAPA4.md` | **CI/CD, pyproject.toml, Makefile, conftest limpo** |

---

**Reestruturação Completa!** 🎉

Arquitetura limpa, testável, documentada e pronta para CI/CD.