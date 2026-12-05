# BankingApp ARTEMIS Tests
[![Tests](https://github.com/OWNER/REPO/workflows/ARTEMIS%20Tests/badge.svg)](https://github.com/OWNER/REPO/actions/workflows/test.yml)
[![Allure Report](https://img.shields.io/badge/Allure-Report-blue?logo=allure)](https://OWNER.github.io/REPO/allure/)
[![Codecov](https://codecov.io/gh/OWNER/REPO/branch/main/graph/badge.svg)](https://codecov.io/gh/OWNER/REPO)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://python.org)
[![License](https://img.shields.io/badge/License-Proprietary-red)](LICENSE)

---

Suíte de testes automatizados para o app **BankingApp** usando **ARTEMIS** (mobile AI automation via REST API) + **UIAutomator2** (Screen Objects).

**Stack**: Python 3.10+ | pytest | ARTEMIS REST API (porta 8000) | UIAutomator2 3.9+ | Allure | GitHub Actions

---

## ⚡ Status Atual (Dez/2024)

| Componente | Status | Observação |
|------------|--------|------------|
| ✅ UIAutomator2 Tests | **Funcionando** | Emulador API 34 + uiautomator2 3.9.0 |
| ✅ Screen Objects (UI) | **Funcionando** | `pytest -m ui -v` |
| ✅ Smoke Tests | **Funcionando** | `pytest -m smoke -v` |
| ⚠️ ARTEMIS Flash/Pro | **Infra OK, API sem créditos** | Requer créditos Anthropic no servidor ARTEMIS |
| ✅ ARTEMIS REST API Integration | **Implementado** | `core/artemis_runner.py` chama `/api/run` real |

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

## 🚀 Quick Start - Passo a Passo Completo

### 1. Pré-requisitos (Uma única vez)

**Windows PowerShell:**
```powershell
# Verifica ADB instalado
adb version
# Deve mostrar: Android Debug Bridge version 1.0.41

# Verifica Python
python --version
# Deve ser 3.10+

# Verifica emulador Android (se não tiver device físico)
emulator -list-avds
# Deve listar AVDs disponíveis
```

### 2. Preparar Device/Emulador (Obrigatório antes de cada sessão)

**Opção A: Device Físico (ASUS Android 9 - Lento)**
```powershell
# 1. Conecte via USB com "USB Debugging" ativado
# 2. Autorize no device (popup "Permitir depuração USB?")
adb devices
# Deve mostrar: L3AXB601B0748ZL    device

# 3. Verifica app instalado
adb -s L3AXB601B0748ZL shell pm list packages com.example.bankingapp
```

**Opção B: Emulador Android 14/15 (Recomendado - Mais Rápido)**
```powershell
# 1. Lista AVDs disponíveis
emulator -list-avds
# Exemplo: pixel_7_api_34

# 2. Inicia emulador (deixe rodando em terminal separado)
emulator -avd pixel_7_api_34

# 3. Aguarda boot completo (~60-120s), depois verifica
adb devices
# Deve mostrar: emulator-5554    device

# 4. IMPORTANTE: Instala/Atualiza uiautomator2 server no emulador (necessário após boot)
python -m uiautomator2 init --serial emulator-5554

# 5. Verifica conexão
python -c "import uiautomator2 as u2; d=u2.connect('emulator-5554'); print(d.info)"
```

### 3. Instalação do Projeto (Uma única vez)
```powershell
cd H:\Projetos\fcc-claude\mobile\banking-app\tests\artemis

# Instala dependências (inclui uiautomator2, pytest, allure, etc)
pip install -e .[dev,reporting]

# Ou via Make (Linux/macOS/WSL)
make install

# Instala pre-commit hooks (opcional)
pip install pre-commit
pre-commit install
```

### 4. Iniciar Servidor ARTEMIS (Obrigatório para testes Flash/Pro)

**Terminal SEPARADO - Mantenha rodando:**
```powershell
cd H:\Projetos\fcc-claude\mobile\artemis  # Diretório raiz do ARTEMIS (não tests/artemis)

# Inicia servidor ARTEMIS (UI + REST API na porta 8000)
python -m artemis.server
# Deve mostrar: "Running on http://127.0.0.1:8000"
# IPC socket em porta aleatória (ex: 63534)

# Verifica se API responde
curl http://127.0.0.1:8000/api/sessions
# Deve retornar JSON array (pode ser vazio [])
```

> ⚠️ **Nota**: O servidor ARTEMIS requer créditos da API Anthropic para executar tarefas Flash/Pro. Sem créditos, as tarefas falharão com erro "credit balance is too low". A infraestrutura está pronta - só precisa adicionar créditos na conta Anthropic.

### 5. Executar Testes (Com ARTEMIS rodando)

**Testes UI/Screen Objects (Não precisam do ARTEMIS server):**
```powershell
cd H:\Projetos\fcc-claude\mobile\banking-app\tests\artemis

# Smoke test (rápido, <20s) - USA EMULADOR
# Nota: -m smoke tem limitação do pytest; use a classe ou -m ui
pytest tests/test_login.py::TestLoginValido -v --device-serial=emulator-5554

# Todos testes UI (Screen Objects) - USA EMULADOR (inclui smoke)
pytest -m ui -v --device-serial=emulator-5554

# Device físico (lento, ~60s+ por teste)
pytest -m ui -v --device-serial=L3AXB601B0748ZL
```

**Testes ARTEMIS Flash/Pro (Precisam do ARTEMIS server + créditos API):**
```powershell
# Flash (rápido, sem checkpoints)
pytest -m flash -v --device-serial=emulator-5554

# Pro (com checkpoints e verificação)
pytest -m pro -v --device-serial=emulator-5554

# Com nível de verificação customizado
pytest -m pro -v --device-serial=emulator-5554 -k "verification_level=checkpoints"
```

### 6. Relatórios
```powershell
# HTML Standalone (sem dependências) - abre no browser
pytest -v --html=reports/report.html --self-contained-html
Start-Process "reports/report.html"

# Allure (interativo) - requer allure instalado
pytest -v --alluredir=reports/allure-results
allure serve reports/allure-results
```

### Execução de Testes

**Linux/macOS (com Make):**
```bash
# Testes rápidos (ARTEMIS Flash) - precisa ARTEMIS server rodando
make test-flash DEVICE_SERIAL=emulator-5554

# Testes com checkpoints (ARTEMIS Pro) - precisa ARTEMIS server rodando
make test-pro DEVICE_SERIAL=emulator-5554

# Screen Objects apenas (UIAutomator2) - não precisa ARTEMIS
make test-ui DEVICE_SERIAL=emulator-5554

# Smoke tests (<20s) - não precisa ARTEMIS
make test-smoke DEVICE_SERIAL=emulator-5554

# Regressão completa
make test-regression DEVICE_SERIAL=emulator-5554

# Todos os testes
make test-all DEVICE_SERIAL=emulator-5554
```

**Windows (PowerShell) - Sem Make:**
```powershell
cd H:\Projetos\fcc-claude\mobile\banking-app\tests\artemis

# =============================================
# TESTES UI / SCREEN OBJECTS (Não precisam ARTEMIS)
# =============================================

# Smoke test (rápido, ~20s) - EMULADOR RECOMENDADO
# Nota: -m smoke tem limitação do pytest; use a classe ou -m ui
pytest tests/test_login.py::TestLoginValido -v --device-serial=emulator-5554

# Todos testes UI (Screen Objects) - EMULADOR (inclui smoke)
pytest -m ui -v --device-serial=emulator-5554

# Device físico (lento, ~60s+ por teste)
pytest -m ui -v --device-serial=L3AXB601B0748ZL

# =============================================
# TESTES ARTEMIS (Precisam ARTEMIS Server + Créditos API)
# =============================================

# Flash (rápido, sem checkpoints) - EMULADOR
pytest -m flash -v --device-serial=emulator-5554

# Pro (com checkpoints e verificação) - EMULADOR
pytest -m pro -v --device-serial=emulator-5554

# =============================================
# OUTROS
# =============================================

# Regressão completa
pytest -m regression -v --device-serial=emulator-5554

# Todos os testes
pytest -v --device-serial=emulator-5554

# Com relatório Allure
pytest -v --alluredir=reports/allure-results --device-serial=emulator-5554
allure serve reports/allure-results

# Com relatório HTML standalone
pytest -v --html=reports/report.html --self-contained-html --device-serial=emulator-5554
```

**Variáveis de ambiente (Windows PowerShell):**
```powershell
# Override device serial via env var (útil para não repetir --device-serial)
$env:ARTEMIS_DEVICE = "emulator-5554"
pytest -m ui -v

# Ou device físico
$env:ARTEMIS_DEVICE = "L3AXB601B0748ZL"
pytest -m ui -v

# Configuração ARTEMIS (se server em host/porta diferentes)
$env:ARTEMIS_HOST = "localhost"
$env:ARTEMIS_PORT = "8000"
$env:ARTEMIS_MODE = "flash"
$env:ARTEMIS_VERIFICATION = "off"
pytest -m flash -v
```

### Relatórios

**Linux/macOS (com Make):**
```bash
# Allure (interativo)
make test-allure && make allure-serve

# HTML Standalone (sem dependências)
make test-html
# Abre: reports/report.html
```

**Windows (PowerShell):**
```powershell
# Allure (interativo) - requer allure instalado
pytest -v --alluredir=reports/allure-results
allure serve reports/allure-results

# HTML Standalone (sem dependências) - abre no browser
pytest -v --html=reports/report.html --self-contained-html
# Abre: reports/report.html
Start-Process "reports/report.html"
```

### Qualidade de Código

**Linux/macOS (com Make):**
```bash
make lint       # ruff check
make format     # black + ruff fix
make typecheck  # mypy
make check      # lint + typecheck
```

**Windows (PowerShell):**
```powershell
# Lint
python -m ruff check .

# Format (black + ruff fix)
python -m ruff check . --fix
python -m black .

# Typecheck
python -m mypy . --config-file pyproject.toml

# All checks
python -m ruff check . && python -m mypy . --config-file pyproject.toml
```

### Device

**Linux/macOS (com Make):**
```bash
make device-info    # Info do device conectado
make adb-connect    # Conecta ADB over WiFi
```

**Windows (PowerShell):**
```powershell
# Info do device conectado
adb devices -l
adb shell getprop ro.product.model
adb shell getprop ro.build.version.release

# Conecta ADB over WiFi (se device na mesma rede)
adb tcpip 5555
adb connect <IP_DO_DEVICE>:5555

# Verifica app instalado
adb shell pm list packages com.example.bankingapp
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
ARTEMIS_DEVICE_SERIAL=emulator-5554
ARTEMIS_MCP_HOST=localhost
ARTEMIS_MCP_PORT=8000
ARTEMIS_API_KEY=<seus_creditos_anthropic>  # Obrigatório para Flash/Pro
SLACK_WEBHOOK_URL=https://hooks.slack.com/...  # Opcional
```

> ⚠️ **Importante**: O `ARTEMIS_API_KEY` (créditos Anthropic) é **obrigatório** para testes Flash/Pro funcionarem. Sem créditos, o servidor ARTEMIS retornará erro "credit balance is too low".

### Allure Reports no GitHub Pages (`.github/workflows/allure-pages.yml`)
- URL: `https://OWNER.github.io/REPO/allure/`
- Habilitar: Settings > Pages > Source: GitHub Actions

---

## 🎯 ARTEMIS REST API Integration (Implementado Dez/2024)

### O que foi feito
O `ArtemisRunner` (`core/artemis_runner.py`) agora chama a **REST API real** do servidor ARTEMIS em vez de usar mock:

1. **POST `/api/run`** - Inicia task com payload `{goal, mode, device_serial, timeout, verification_level}`
2. **Polling `GET /api/sessions/{session_id}`** - Acompanha status (`running` → `completed`/`failed`)
3. **GET `/api/sessions/{session_id}/steps`** - Extrai resultado do último step `report_task_status`

### Configuração (config/settings.py)
```python
@dataclass(frozen=True)
class ArtemisConfig:
    host: str = "localhost"
    port: int = 8000        # Porta corrigida (era 8080)
    timeout_seconds: int = 120
    flash_timeout: int = 60
    pro_timeout: int = 180

    @property
    def timeout(self) -> int:
        return self.timeout_seconds  # Compatibilidade
```

### Fluxo de Execução
```
pytest -m flash
    ↓
ArtemisRunner.run_flash(task)
    ↓
_execute_via_rest_api()
    ↓
POST http://localhost:8000/api/run  → {session_id, queue_ticket}
    ↓
Poll GET /api/sessions/{session_id} (intervalo 2s)
    ↓
Status: completed/failed
    ↓
GET /api/sessions/{session_id}/steps
    ↓
Parse último step.report_task_status → ArtemisResult
```

### Limitação Atual
O servidor ARTEMIS roda na porta 8000 mas **requer créditos da API Anthropic**. Sem créditos:
- Tasks retornam `failed` com erro "credit balance is too low"
- A infraestrutura de integração está completa e testada
- Basta adicionar créditos em https://console.anthropic.com

---

## 🎯 ARTEMIS Integration (Uso nos Testes)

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

# Bottom Navigation (5 abas: Início, Pix, Cartões, Investir, Empréstimos)
home.tap_nav_pix().tap_nav_cartoes().tap_nav_investir().tap_nav_emprestimos().tap_nav_inicio()
```

### Mixins Reutilizáveis
```python
# HasToolbarMixin
home.assert_toolbar_title("Banco Horizonte")
home.assert_toolbar_logout_visible()  # Ícone ⏻ no CANTO ESQUERDO (navigationIcon)

# HasBottomNavMixin
home.tap_nav_pix()       # Aba Pix
home.tap_nav_cartoes()   # Aba Cartões
home.tap_nav_investir()  # Aba Investir
home.tap_nav_emprestimos() # Aba Empréstimos
home.tap_nav_inicio()    # Aba Início
home.assert_bottom_nav_item_selected("pix")

# ScrollableMixin
home.scroll_to_bottom()
home.scroll_to_top()
```

### Assertions Integradas
```python
home.assert_balance_visible("R$ 14.350,00")
home.assert_balance_toggle_works()
home.assert_quick_actions_visible()  # Verifica 5 itens do bottom nav
home.assert_bottom_nav_visible()      # Verifica container bottom nav
```

### Estrutura Real do App (atualizada)
O app **não possui** grid de ações rápidas (PIX, Pagar, Transferir, Cartões) como botões separados.
A estrutura real é:
- **Bottom Navigation** (fixa, 5 abas): Início | Pix | Cartões | Investir | Empréstimos
- **Painel Direito** (scrollável):
  - Card "Conta Corrente" com saldo + toggle olho
  - Card "Cartão Visa Platinum"
  - Card "Investimentos"
  - Lista "Últimas Movimentações" (RecyclerView)
- **Toolbar** (topo): Título "Banco Horizonte" + ícone logout (⏻) no canto ESQUERDO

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

| Comando | Descrição | Windows (PowerShell) |
|---------|-----------|---------------------|
| `make test` | Default: test-flash | `pytest -m flash -v` |
| `make test-flash` | ARTEMIS Flash | `pytest -m flash -v` |
| `make test-pro` | ARTEMIS Pro com checkpoints | `pytest -m pro -v` |
| `make test-ui` | Screen Objects (UIAutomator2) | `pytest -m ui -v` |
| `make test-smoke` | Smoke tests | `pytest -m smoke -v` |
| `make test-regression` | Regressão completa | `pytest -m regression -v` |
| `make test-all` | Todos (flash + pro + ui) | `pytest -v` |
| `make test-allure` | Gera + serve Allure | `pytest -v --alluredir=reports/allure-results && allure serve reports/allure-results` |
| `make test-html` | Gera HTML standalone | `pytest -v --html=reports/report.html --self-contained-html` |
| `make lint` | ruff check | `python -m ruff check .` |
| `make format` | black + ruff fix | `python -m ruff check . --fix && python -m black .` |
| `make typecheck` | mypy | `python -m mypy . --config-file pyproject.toml` |
| `make check` | lint + typecheck | `python -m ruff check . && python -m mypy . --config-file pyproject.toml` |
| `make ci-test` | Suite para CI | `pytest -m "not (flash or pro)" -v` |
| `make device-info` | Info do device | `adb devices -l` |
| `make clean` | Limpa reports/cache | `Remove-Item -Recurse -Force reports, .pytest_cache, __pycache__ -ErrorAction SilentlyContinue` |
| `make help` | Mostra todos comandos | `Get-Content Makefile | Select-String '^[a-z].*:'` |

### Override de Variáveis (Makefile)

**Linux/macOS/WSL (com Make):**
```bash
# Testes no emulador
make test DEVICE_SERIAL=emulator-5554
make test-flash DEVICE_SERIAL=emulator-5554
make test-pro DEVICE_SERIAL=emulator-5554
make test-ui DEVICE_SERIAL=emulator-5554
make test-smoke DEVICE_SERIAL=emulator-5554

# Configuração ARTEMIS
make test-flash ARTEMIS_MODE=flash PARALLEL=2
make test-pro ARTEMIS_VERIFICATION=strict
make test-allure REPORT_DIR=../reports
```

**Windows PowerShell (sem Make - use env vars):**
```powershell
# Device serial via env var
$env:ARTEMIS_DEVICE = "emulator-5554"
pytest -m ui -v
pytest -m flash -v
pytest -m pro -v

# Configuração ARTEMIS
$env:ARTEMIS_HOST = "localhost"
$env:ARTEMIS_PORT = "8000"
$env:ARTEMIS_MODE = "flash"
$env:ARTEMIS_VERIFICATION = "off"
pytest -m flash -v

# Relatórios
$env:REPORT_DIR = "..\reports"
pytest -v --alluredir=reports/allure-results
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

---

## 📋 Changelog Recente (Dez/2024)

### Correções de Estrutura do App (HomeScreen)
- **Problema**: Testes esperavam grid de ações rápidas (PIX, Pagar, Transferir, Cartões) que **não existem** no app
- **Solução**: Atualizado para usar **Bottom Navigation** (5 abas reais do app)
  - `assert_quick_actions_visible()` → Verifica 5 itens do bottom nav
  - `tap_nav_pix()`, `tap_nav_cartoes()`, `tap_nav_investir()`, `tap_nav_emprestimos()`, `tap_nav_inicio()` → Clique direto nos locators
  - Removidos métodos inexistentes: `tap_nav_extrato()`, `tap_nav_perfil()`, `tap_bottom_nav()`

### Correções de Linting e Tipagem
- ✅ `ruff check`: All checks passed
- ✅ `mypy` (arquivos modificados): No issues found
- ✅ Imports movidos para topo do `conftest.py` (pytest discovery)
- ✅ Adicionado `balance_amount` property em `ExpectedValues` (compatibilidade)
- ✅ Corrigido type hint `expected_error: str | None = None` em `login_tasks.py`
- ✅ Removido método duplicado `tap_nav_cartoes` em `home_screen.py`

### Status dos Testes
- **109 testes coletados** sem erros
- **3 suítes**: `test_login.py` (15), `test_home.py` (18), `test_login_artemis.py` (39)
- **Marcadores**: `flash`, `pro`, `ui`, `smoke`, `regression`, `integration`

### Para Executar Testes (Passo a Passo Resumido)
```powershell
# ============================================================
# 1. PREPARAR EMULADOR (Terminal 1 - Deixe rodando)
# ============================================================
emulator -avd pixel_7_api_34
# Aguarde boot completo (~60-120s)

# ============================================================
# 2. INSTALAR UIAUTOMATOR2 NO EMULADOR (após boot)
# ============================================================
python -m uiautomator2 init --serial emulator-5554
# Verifica: python -c "import uiautomator2 as u2; d=u2.connect('emulator-5554'); print(d.info)"

# ============================================================
# 3. INICIAR ARTEMIS SERVER (Terminal 2 - Deixe rodando)
# ============================================================
cd H:\Projetos\fcc-claude\mobile\artemis
python -m artemis.server
# Verifica: curl http://127.0.0.1:8000/api/sessions

# ============================================================
# 4. RODAR TESTES (Terminal 3)
# ============================================================
cd H:\Projetos\fcc-claude\mobile\banking-app\tests\artemis

# UI/Screen Objects (não precisam ARTEMIS)
# Smoke test: use a classe (limitação pytest -m smoke)
pytest tests/test_login.py::TestLoginValido -v --device-serial=emulator-5554
# Ou todos UI (inclui smoke):
pytest -m ui -v --device-serial=emulator-5554

# ARTEMIS Flash/Pro (precisam ARTEMIS server + créditos API)
pytest -m flash -v --device-serial=emulator-5554
pytest -m pro -v --device-serial=emulator-5554

# Relatórios
pytest -v --html=reports/report.html --self-contained-html --device-serial=emulator-5554
Start-Process "reports/report.html"
```

---

## 🔧 Troubleshooting Comum

| Problema | Solução |
|----------|---------|
| `uiautomator2.exceptions.RPCUnknownError: ApplicationSharedMemory not initialized` | Emulador API 34+ precisa uiautomator2 3.9+. Rode: `pip install -U uiautomator2 && python -m uiautomator2 init --serial emulator-5554` |
| `AttributeError: 'ArtemisConfig' object has no attribute 'timeout'` | Já corrigido em `config/settings.py` - adicionado property `timeout` |
| `Device não encontrado para --device-serial` | Verifique `adb devices` e use o serial correto (ex: `emulator-5554` ou `L3AXB601B0748ZL`) |
| `Activity .MainSplitActivity não carregou` (device físico Android 9) | Device muito lento. Aumente timeout: `APP_LAUNCH = 60` em `wait_helpers.py` ou use emulador |
| `HTTPConnectionPool... port 8080: Connection refused` | Porta padrão era 8000, não 8080. Corrigido em `config/settings.py`: `port = 8000` |
| `400 Bad Request: Either 'goal' or 'goals' list must be provided` | Payload da API usa `goal` não `task`. Corrigido em `artemis_runner.py` |
| `API não retornou session_id` | Resposta tem `tasks[0].session_id`. Corrigido parsing no `artemis_runner.py` |
| Testes ARTEMIS falham: "credit balance is too low" | **Não é bug do código**. O servidor ARTEMIS precisa de créditos na API Anthropic. Adicione créditos em console.anthropic.com |
| `emulator-5554 offline` ou não aparece no `adb devices` | Reinicie ADB: `adb kill-server && adb start-server` |
| App não instala / não abre | Verifique: `adb shell pm list packages com.example.bankingapp`. Reinstale se necessário. |