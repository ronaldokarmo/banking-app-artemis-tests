# Documentação da Reestruturação - Etapa 1
## Fundação: Config + Screen Objects Base + Wait Helpers

---

## 📋 Resumo da Etapa 1

Esta etapa cria a **base arquitetural** do projeto, separando responsabilidades:

| Camada | Arquivos Criados | Responsabilidade |
|--------|------------------|------------------|
| **Config** | `config/settings.py`, `config/test_data.py` | Single Source of Truth para configurações e dados de teste |
| **Screens (Base)** | `screens/base_screen.py`, `screens/elements.py` | Page Object pattern base + seletores centralizados |
| **Utils** | `utils/wait_helpers.py` | Explicit waits reutilizáveis (elimina `time.sleep()`) |
| **Package Exports** | `__init__.py` em cada pasta | Imports limpos e organizados |

---

## 🗂️ Estrutura de Pastas Criada

```
tests/artemis/
├── config/
│   ├── __init__.py           # Exports centralizados
│   ├── settings.py           # Device, App, ARTEMIS, Paths, Pytest configs
│   └── test_data.py          # Credenciais, valores esperados, dados data-driven
├── screens/
│   ├── __init__.py           # Exports: BaseScreen, elements, mixins
│   ├── base_screen.py        # Classe base abstrata + mixins (Toolbar, BottomNav, Scroll)
│   └── elements.py           # TODOS os seletores (resource-id, content-desc, coordenadas)
├── utils/
│   ├── __init__.py           # Exports: wait helpers, timeouts, decorators
│   └── wait_helpers.py       # wait_for_*, retry, TestTimer, DefaultTimeouts
├── core/          (próxima etapa)
├── tasks/         (próxima etapa)
├── tests/         (próxima etapa)
├── fixtures/      (próxima etapa)
├── reporting/     (próxima etapa)
```

---

## 🔧 Detalhamento dos Arquivos

### 1. `config/settings.py` - Configurações do Ambiente

**O que resolve:** Elimina hardcoding de device serial, package name, paths, timeouts espalhados.

**Classes principais:**
```python
# Instâncias globais (singleton) - importe diretamente:
from config.settings import device, app, artemis, paths, uiautomator, pytest_cfg

device.serial           # "L3AXB601B0748ZL" (via env ARTEMIS_DEVICE)
app.package             # "com.example.bankingapp"
app.login_activity      # ".MainSplitActivity"
artemis.mode            # "flash" | "pro"
artemis.verification_level  # "off" | "checkpoints" | "strict"
paths.screenshots       # Path("tests/artemis/screenshots")
paths.reports           # Path("tests/artemis/reports")
uiautomator.default_timeout  # 10s
```

**Helpers incluídos:**
- `validate_environment()` - Verifica ADB, device conectado, app instalado
- `get_device_info()` - Retorna model, Android version, API level

**Variáveis de ambiente suportadas:**
```bash
export ARTEMIS_DEVICE="L3AXB601B0748ZL"
export ARTEMIS_MODE="flash"
export ARTEMIS_VERIFICATION="off"
export ARTEMIS_HOST="localhost"
export ARTEMIS_PORT="8080"
export ARTEMIS_TIMEOUT="120"
```

---

### 2. `config/test_data.py` - Dados de Teste Centralizados

**O que resolve:** Credenciais e valores esperados hardcoded nos testes → manutenção em 1 lugar.

**Estrutura:**
```python
from config.test_data import (
    VALID_USER,           # Credentials(cpf="123.456.789-00", password="1234")
    INVALID_CREDENTIALS,  # List[Credentials] - 5 cenários negativos
    EXPECTED,             # ExpectedValues - saldo, mensagens, textos UI
    REGRESSION,           # RegressionTestData - timeouts, iterações, coords fallback
    TestScenario,         # Enum: VALID_LOGIN, INVALID_CREDENTIALS, LOGOUT, etc.
    get_invalid_credentials(),  # Para @pytest.mark.parametrize
    credentials_to_parametrize(),  # Converte para formato pytest
)
```

**Exemplo de uso em testes:**
```python
@pytest.mark.parametrize("creds", credentials_to_parametrize(get_invalid_credentials()))
def test_login_invalido(self, login_screen, creds):
    login_screen.enter_cpf(creds["cpf"]).enter_password(creds["password"]).tap_enter()
    login_screen.assert_error_toast(EXPECTED.error_toast)
```

---

### 3. `screens/elements.py` - Seletores Centralizados (Single Source of Truth)

**O que resolve:** Mudança no app = mudar APENAS aqui, não caçar em dezenas de testes.

**Organização por tela:**
```python
from screens.elements import login, home, common, artemis_desc

# Login Screen (MainSplitActivity)
login.cpf_field           # "com.example.bankingapp:id/etCpf"
login.password_field      # "com.example.bankingapp:id/etPassword"
login.enter_button        # "com.example.bankingapp:id/btnLogin"
login.welcome_title       # "com.example.bankingapp:id/tvWelcomeTitle"
login.cpf_field_rel       # (0.15, 0.35) - coordenadas relativas fallback

# Home Screen (HomeActivity)
home.logout_button        # "Botão sair" (content-desc do ícone ⏻ no toolbar ESQUERDO)
home.balance_amount       # "com.example.bankingapp:id/tvBalanceAmount"
home.balance_toggle       # "com.example.bankingapp:id/ivBalanceToggle"
home.pix_button           # "com.example.bankingapp:id/btnPix"
home.nav_inicio           # "com.example.bankingapp:id/navInicio"
home.bottom_navigation    # "com.example.bankingapp:id/bottomNavigation"

# ARTEMIS Descriptors (linguagem natural para tasks)
artemis_desc.LOGIN_SCREEN
artemis_desc.CPF_FIELD
artemis_desc.LOGOUT_ICON  # "ícone power off (⏻) no CANTO SUPERIOR ESQUERDO do toolbar"
```

**Helpers:**
- `get_selector("login", "cpf_field")` - busca dinâmica por string
- `get_all_selectors("home")` - debug: retorna dict com todos
- `validate_selectors()` - valida padrões de naming

---

### 4. `screens/base_screen.py` - Page Object Base + Mixins

**O que resolve:** Base comum para todos Screen Objects com:
- Fluent interface (method chaining)
- Navegação retorna próxima tela (não self)
- Waits explícitos integrados
- Screenshots automáticos
- Mixins reutilizáveis

**Classes principais:**

```python
from screens import BaseScreen, ScreenConfig, HasToolbarMixin, HasBottomNavMixin, ScrollableMixin

# ScreenConfig - configuração por tela
config = ScreenConfig(
    activity_name=".MainSplitActivity",
    expected_orientation="landscape",
    load_timeout=15,
    verify_on_load=True
)

# BaseScreen - classe abstrata
class LoginScreen(BaseScreen):
    @property
    def locators(self): return login_elements  # from screens.elements
    
    @property
    def screen_name(self): return "LoginScreen"
    
    def enter_cpf(self, cpf: str) -> "LoginScreen":
        self.type_text(self.locators.cpf_field, cpf)
        return self  # Fluent!
    
    def tap_enter(self) -> "HomeScreen":  # Retorna PRÓXIMA tela!
        self.click(self.locators.enter_button)
        return HomeScreen(self.driver)

# Mixins - funcionalidades compostas
class HomeScreen(BaseScreen, HasToolbarMixin, HasBottomNavMixin, ScrollableMixin):
    # Herda: tap_logout(), tap_nav_pix(), scroll_down(), etc.
    pass
```

**Padrão de navegação (CRÍTICO):**
```python
# CORRETO - retorna próxima tela
login = LoginScreen(driver)
home = login.enter_cpf("123").enter_password("1234").tap_enter()
# home é HomeScreen!

# ERRADO - retorna self (quebra navegação)
def tap_enter(self) -> "LoginScreen":  # ❌
    self.click(...)
    return self
```

---

### 5. `utils/wait_helpers.py` - Explicit Waits Reutilizáveis

**O que resolve:** Elimina `time.sleep(2)` hardcoded → waits inteligentes com timeout e mensagem clara.

**Funções principais:**
```python
from utils.wait_helpers import (
    wait_for_element,           # Aguarda elemento existir
    wait_for_element_clickable, # Aguarda enabled + visible
    wait_for_activity,          # Aguarda activity no foreground
    wait_for_toast,             # Aguarda toast message
    wait_for_all,               # AND: todos elementos
    wait_for_any,               # OR: qualquer elemento
    wait_for_app_idle,          # Aguarda loading acabar
    DefaultTimeouts,            # Constantes centralizadas
    TestTimer,                  # Medir duração de operações
    retry_on_failure,           # Decorador @retry
)

# Uso direto:
wait_for_element(driver, driver(resourceId="id"), timeout=10)
wait_for_activity(driver, ".HomeActivity", timeout=5)
wait_for_toast(driver, "CPF ou senha inválidos", timeout=5)

# Decorador retry:
@retry_on_failure(max_attempts=3, delay=1.0, backoff=2.0)
def operacao_instavel():
    ...

# Timer:
with TestTimer() as timer:
    login_screen.login(cpf, pwd)
print(f"Login levou: {timer.elapsed():.2f}s")
```

**Timeouts padrão (ajustáveis em 1 lugar):**
```python
DefaultTimeouts.ELEMENT_DEFAULT      # 10s
DefaultTimeouts.ACTIVITY_TRANSITION  # 5s
DefaultTimeouts.APP_LAUNCH           # 15s
DefaultTimeouts.TOAST                # 5s
DefaultTimeouts.ARTEMIS_FLASH_TASK   # 60s
```

---

## 🚀 Como Usar (Quick Start)

### Import Básico
```python
# Config
from config.settings import device, app, artemis, paths
from config.test_data import VALID_USER, EXPECTED, INVALID_CREDENTIALS

# Screens
from screens import BaseScreen, ScreenConfig
from screens.elements import login, home, artemis_desc

# Utils
from utils.wait_helpers import wait_for_element, DefaultTimeouts, TestTimer
```

### Validação de Ambiente (antes de rodar testes)
```python
from config.settings import validate_environment

result = validate_environment()
if not result["valid"]:
    print("❌ Issues:", result["issues"])
    print("⚠️ Warnings:", result["warnings"])
else:
    print("✅ Ambiente OK")
    print(get_device_info())
```

---

## ✅ Checklist da Etapa 1

- [x] `config/settings.py` - Device, App, ARTEMIS, Paths, Pytest configs
- [x] `config/test_data.py` - Credenciais, valores esperados, data-driven helpers
- [x] `screens/elements.py` - TODOS os seletores centralizados (resource-id, content-desc, coords)
- [x] `screens/base_screen.py` - BaseScreen abstrata + Mixins (Toolbar, BottomNav, Scroll)
- [x] `utils/wait_helpers.py` - Wait conditions, retry, timer, timeouts centralizados
- [x] `__init__.py` em config/, screens/, utils/ - exports organizados
- [x] Diretórios de saída criados automaticamente (screenshots/, reports/, traces/, logs/)

---

## 🔄 Próximos Passos (Etapa 2)

A **Etapa 2** criará os **Screen Objects concretos** e **Tasks ARTEMIS**:

| Arquivo | Descrição |
|---------|-----------|
| `screens/login_screen.py` | LoginScreen com actions: enter_cpf, enter_password, tap_enter, assertions |
| `screens/home_screen.py` | HomeScreen com actions: tap_logout, assert_balance, assert_quick_actions |
| `tasks/login_tasks.py` | Tasks em linguagem natural (strings puras) para ARTEMIS Flash/Pro |
| `tasks/task_builder.py` | Builder para compor tasks dinamicamente |

**Pronto para continuar com a Etapa 2?** 🚀