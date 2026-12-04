# Documentação da Reestruturação - Etapa 2
## Screen Objects Concretos + Tasks ARTEMIS

---

## 📋 Resumo da Etapa 2

Esta etapa cria os **Screen Objects das telas reais** e **Tasks em linguagem natural** para execução via ARTEMIS Flash/Pro.

| Camada | Arquivos Criados | Responsabilidade |
|--------|------------------|------------------|
| **Screens (Concretos)** | `screens/login_screen.py`, `screens/home_screen.py` | Page Objects das 2 telas do app com actions + assertions |
| **Tasks ARTEMIS** | `tasks/login_tasks.py`, `tasks/task_builder.py` | Tasks em linguagem natural + Builder fluente para composição dinâmica |

---

## 🗂️ Estrutura Atualizada

```
tests/artemis/
├── config/
│   ├── __init__.py
│   ├── settings.py
│   └── test_data.py
├── screens/
│   ├── __init__.py          # Atualizado: exporta LoginScreen, HomeScreen
│   ├── base_screen.py
│   ├── elements.py
│   ├── login_screen.py      # ✅ NOVO
│   └── home_screen.py       # ✅ NOVO
├── tasks/
│   ├── __init__.py          # ✅ NOVO (exports)
│   ├── login_tasks.py       # ✅ NOVO (16 tasks + templates)
│   └── task_builder.py      # ✅ NOVO (TaskBuilder + TaskSequence)
├── utils/
│   ├── __init__.py
│   └── wait_helpers.py
├── core/          (próxima etapa)
├── tests/         (próxima etapa)
├── fixtures/      (próxima etapa)
├── reporting/     (próxima etapa)
└── DOCS_REESTRUTURACAO_ETAPA2.md  ✅ ESTE ARQUIVO
```

---

## 🔧 Detalhamento dos Arquivos

### 1. `screens/login_screen.py` - LoginScreen

**Responsabilidade:** Encapsula tela de login (`.MainSplitActivity`, landscape, split horizontal)

#### Padrão de Navegação (CRÍTICO)
```python
# CORRETO - retorna PRÓXIMA tela
def tap_enter(self) -> "HomeScreen":
    self.click(self.locators.enter_button)
    from screens.home_screen import HomeScreen
    return HomeScreen(self.driver)

# Uso:
login = LoginScreen(driver)
home = login.enter_cpf("123.456.789-00").enter_password("1234").tap_enter()
# home É HomeScreen!
```

#### Actions (Fluent - retornam `self`)
| Método | Descrição |
|--------|-----------|
| `enter_cpf(cpf)` | Digita CPF no campo superior (painel esquerdo) |
| `enter_password(pwd)` | Digita senha no campo inferior (painel esquerdo) |
| `tap_password_toggle()` | Clica olho mostrar/ocultar senha |
| `clear_fields()` | Limpa ambos campos |
| `hide_keyboard_if_visible()` | Esconde teclado se aberto |

#### Actions de Navegação (Retornam próxima tela)
| Método | Retorna | Descrição |
|--------|---------|-----------|
| `tap_enter()` | `HomeScreen` | Clica ENTRAR → navega para Home |
| `login(cpf, pwd)` | `HomeScreen` | Flow completo |
| `login_with_credentials(creds)` | `HomeScreen` | Usa objeto `Credentials` |

#### Assertions (Fluent - retornam `self`)
| Método | Validação |
|--------|-----------|
| `assert_is_displayed()` | Tela carregada: CPF, Senha, ENTRAR, Welcome |
| `assert_cpf_field_displayed()` | Campo CPF visível |
| `assert_password_field_displayed()` | Campo senha visível |
| `assert_enter_button_displayed()` | Botão ENTRAR visível |
| `assert_welcome_text_visible()` | Texto "Bem-vindo" |
| `assert_cpf_formatted(cpf)` | CPF com máscara (123.456.789-00) |
| `assert_error_toast(msg?)` | Toast "CPF ou senha inválidos" |
| `assert_password_error(msg?)` | Erro inline no TextInputLayout senha |
| `assert_password_layout_error_state()` | Layout em estado erro |
| `assert_fields_cleared()` | Campos limpos (pós-logout) |
| `assert_enter_button_disabled()` | Botão desabilitado (alpha) |
| `assert_enter_button_enabled()` | Botão habilitado |

#### Helpers
| Método | Retorno |
|--------|---------|
| `get_cpf_text()` | `str` - texto atual campo CPF |
| `get_password_text()` | `str` - texto atual campo senha |
| `is_keyboard_visible()` | `bool` |

---

### 2. `screens/home_screen.py` - HomeScreen

**Responsabilidade:** Encapsula tela Home/Dashboard (`.HomeActivity`, landscape)

**Herança:** `BaseScreen + HasToolbarMixin + HasBottomNavMixin + ScrollableMixin`

#### Actions (Fluent - retornam `self`)
| Método | Descrição |
|--------|-----------|
| `tap_balance_toggle()` | Clica olho mostrar/ocultar saldo |
| `tap_pix()` | Clica ação rápida PIX |
| `tap_transfer()` | Clica Transferência |
| `tap_payments()` | Clica Pagamentos |
| `tap_investments()` | Clica Investimentos |
| `tap_quick_action(name)` | Clica ação por nome ("pix", "transfer", etc.) |
| `tap_nav_inicio/extrato/cartoes/perfil()` | Navega abas bottom nav |
| `scroll_to_bottom/top()` | Scroll via `ScrollableMixin` |

#### Actions de Navegação (Retornam próxima tela)
| Método | Retorna | Descrição |
|--------|---------|-----------|
| `tap_logout()` | `LoginScreen` | Clica ⏻ no toolbar ESQUERDO → Login |

#### Assertions (Fluent - retornam `self`)
| Método | Validação |
|--------|-----------|
| `assert_is_displayed()` | Home carregada: saldo, toggle, logout, bottom nav |
| `assert_balance_visible(valor?)` | Saldo visível (opcional confere valor "R$ 12.345,67") |
| `assert_balance_hidden()` | Saldo mascarado (••••) |
| `assert_balance_toggle_works()` | Toggle alterna visível↔oculto |
| `assert_quick_actions_visible()` | 4 ações rápidas visíveis |
| `assert_quick_action_visible(name)` | Ação específica visível |
| `assert_bottom_nav_visible()` | Bottom nav + 4 abas visíveis |
| `assert_bottom_nav_item_selected(tab)` | Aba específica selecionada |
| `assert_toolbar_logout_visible()` | ⏻ no CANTO ESQUERDO do toolbar |
| `assert_welcome_user(nome?)` | Saudação personalizada (se houver) |

#### Helpers
| Método | Retorno |
|--------|---------|
| `get_balance_text()` | `str` - saldo atual |
| `is_balance_visible()` | `bool` - não mascarado |
| `get_selected_bottom_nav_tab()` | `str\|None` - aba ativa |

---

### 3. `tasks/login_tasks.py` - Tasks ARTEMIS (Linguagem Natural)

**Conceito:** Tasks são **strings puras** descrevendo comportamento em termos de UI visível. Executáveis no ARTEMIS Flash/Pro.

#### Tasks Principais
| Task | Descrição | Uso |
|------|-----------|-----|
| `LOGIN_VALIDO` | Happy path completo com validações | Flash/Pro |
| `LOGIN_VALIDO_MINIMAL` | Versão resumida | Flash rápido |
| `LOGOUT` | Logout da Home → Login limpo | Flash/Pro |
| `LOGOUT_MINIMAL` | Versão resumida | Flash rápido |
| `LOGIN_INVALIDO` | 5 cenários negativos parametrizados | Pro (checkpoints) |
| `LOGIN_INVALIDO_CPF` | CPF errado específico | Flash |
| `LOGIN_INVALIDO_SENHA` | Senha errada + erro inline | Flash/Pro |
| `RELOGIN` | Login → Logout → Login (2 ciclos) | Pro (regressão) |
| `RELOGIN_MINIMAL` | Versão resumida | Flash |

#### Checkpoints (Para ARTEMIS Pro `verification_level="checkpoints"`)
| Checkpoint | Valida |
|------------|--------|
| `VALIDAR_TELA_LOGIN_CARREGADA` | Elementos login + orientação |
| `VALIDAR_TELA_HOME_CARREGADA` | Elementos home + saldo + nav |
| `VALIDAR_CAMPOS_LIMPOS_POS_LOGOUT` | Campos vazios pós-logout |
| `VALIDAR_BOTAO_ENTRAR_ESTADOS` | 4 estados do botão ENTRAR |
| `VALIDAR_TOGGLE_SENHA` | Mostrar/ocultar senha |
| `VALIDAR_TOGGLE_SALDO` | Mostrar/ocultar saldo |
| `VALIDAR_BOTTOM_NAV_NAVEGACAO` | 4 abas funcionais |
| `VALIDAR_ORIENTACAO_LANDSCAPE` | Landscape em todas telas |

#### Referências Dinâmicas (Não hardcoded!)
```python
# Usa artemis_desc (legível) + EXPECTED (valores)
f'Verificar: "{artemis_desc.LOGIN_SCREEN}" visível'
f'Toast contém "{EXPECTED.error_toast}"'
f'Saldo "{EXPECTED.balance_amount}"'
f'Ícone {artemis_desc.LOGOUT_ICON} no CANTO SUPERIOR ESQUERDO'
```

#### Helpers de Descoberta
```python
from tasks.login_tasks import get_task, get_tasks_by_category, list_all_tasks, TaskTemplate

get_task("login_valido")                    # Retorna string da task
get_tasks_by_category("happy_path")         # ["login_valido", "logout", "relogin"]
list_all_tasks()                            # Dict {nome: preview...}

# Templates dinâmicos
TaskTemplate.login("999.999.999-99", "0000")
TaskTemplate.login_invalid("111.111.111-11", "1234")
TaskTemplate.multi_login([("cpf1", "pwd1"), ("cpf2", "pwd2")])
```

#### Categorias
```python
TASK_CATEGORIES = {
    "happy_path": ["login_valido", "logout", "relogin"],
    "negative": ["login_invalido", "login_invalido_cpf", "login_invalido_senha"],
    "checkpoints": [...8 checkpoints...],
    "minimal": ["login_valido_minimal", "logout_minimal", "relogin_minimal"],
}
```

---

### 4. `tasks/task_builder.py` - Composição Programática

**Conceito:** Builder fluente para criar tasks **programaticamente** (não strings manuais).

#### TaskBuilder - API Fluent
```python
from tasks.task_builder import TaskBuilder

# Básico
task = (TaskBuilder("Login customizado")
    .start_at_login()
    .enter_cpf("123.456.789-00")
    .enter_password("1234")
    .tap_enter()
    .verify_home_loaded()
    .build())

# Com validações customizadas
task = (TaskBuilder("Login + valida saldo")
    .start_at_login()
    .enter_cpf("123.456.789-00")
    .enter_password("1234")
    .tap_enter()
    .verify_balance_visible("R$ 99.999,99")
    .verify_logout_icon_left()
    .build())
```

#### Métodos Disponíveis
| Categoria | Métodos |
|-----------|---------|
| **Início** | `start_at_login()`, `start_at_home()` |
| **Login Actions** | `enter_cpf(cpf)`, `enter_password(pwd)`, `tap_password_toggle()`, `tap_enter()`, `clear_fields()` |
| **Home Actions** | `tap_logout()`, `tap_balance_toggle()`, `tap_quick_action(name)`, `tap_nav_tab(tab)` |
| **Validações Login** | `verify_login_screen_loaded()`, `verify_cpf_formatted(cpf)`, `verify_error_toast(msg)`, `verify_password_error(msg)`, `verify_fields_cleared()`, `verify_enter_button_enabled(disabled=False)` |
| **Validações Home** | `verify_home_loaded()`, `verify_balance_visible(valor?)`, `verify_balance_hidden()`, `verify_balance_toggle_works()`, `verify_quick_actions_visible()`, `verify_bottom_nav_visible()`, `verify_logout_icon_left()`, `verify_selected_tab(tab)` |
| **Checkpoints** | `add_checkpoint(name, description)` |
| **Finalização** | `build()` → `str` (task ARTEMIS pronta) |

#### TaskSequence - Encadear Múltiplas Tasks
```python
from tasks.task_builder import TaskSequence

sequence = (TaskSequence("Regressão Login/Logout")
    .add_task(TaskBuilder("Login 1").start_at_login().enter_cpf(...).tap_enter().verify_home_loaded())
    .add_task(TaskBuilder("Logout").start_at_home().tap_logout().verify_login_screen_loaded())
    .add_task(TaskBuilder("Login 2").start_at_login().enter_cpf(...).tap_enter().verify_home_loaded())
    .build())

# Executa sequencialmente no ARTEMIS Pro
```

#### Modelos Prontos (TaskModels)
```python
from tasks.task_builder import TaskModels

TaskModels.valid_login()           # Login válido padrão
TaskModels.invalid_login(cpf, pwd) # Login inválido
TaskModels.logout()                # Logout
TaskModels.relogin()               # Login → Logout → Login
TaskModels.full_regression()       # Suite completa
TaskModels.stress_login(iterations=10) # Stress test
```

---

## 🚀 Como Usar (Quick Start)

### Screen Objects (Testes Pytest/UIAutomator2)
```python
from screens import LoginScreen, HomeScreen
from config.test_data import VALID_USER, EXPECTED

# Setup
login = LoginScreen(driver)
login.assert_is_displayed()

# Login fluente
home = login.login_with_credentials(VALID_USER)
# home É HomeScreen!

# Validações home
home.assert_balance_visible(EXPECTED.balance_amount)
home.assert_quick_actions_visible()
home.assert_bottom_nav_visible()

# Logout → volta para LoginScreen
login_again = home.tap_logout()
login_again.assert_fields_cleared()
```

### ARTEMIS Flash (Reativo, Simples)
```python
from tasks.login_tasks import LOGIN_VALIDO_MINIMAL, LOGOUT_MINIMAL
from artemis import mobile_run_task

# Login rápido
result = mobile_run_task(task=LOGIN_VALIDO_MINIMAL, mode="flash")

# Logout rápido
result = mobile_run_task(task=LOGOUT_MINIMAL, mode="flash")
```

### ARTEMIS Pro (Planejado, Verificado)
```python
from tasks.login_tasks import LOGIN_VALIDO, get_tasks_by_category

# Login com checkpoints
result = mobile_run_task(
    task=LOGIN_VALIDO,
    mode="pro",
    verification_level="checkpoints"  # Verifica cada checkpoint
)

# Rodar todos checkpoints
for name in get_tasks_by_category("checkpoints"):
    task = get_task(name)
    mobile_run_task(task=task, mode="pro", verification_level="checkpoints")
```

### TaskBuilder (Composição Dinâmica)
```python
from tasks.task_builder import TaskBuilder, TaskModels

# Task customizada
task = TaskBuilder("Meu teste")
    .start_at_login()
    .enter_cpf("999.999.999-99")
    .enter_password("0000")
    .tap_enter()
    .verify_error_toast("CPF ou senha inválidos")
    .build()

# Modelo pronto
task = TaskModels.invalid_login("111.111.111-11", "1234")

# Sequência
from tasks.task_builder import TaskSequence
suite = TaskSequence("Minha suite")
    .add_task(TaskModels.valid_login())
    .add_task(TaskModels.logout())
    .add_task(TaskModels.valid_login())
    .build()
```

---

## ✅ Checklist da Etapa 2

- [x] `screens/login_screen.py` - LoginScreen completo (actions, nav, assertions, helpers)
- [x] `screens/home_screen.py` - HomeScreen completo (3 mixins, actions, nav, assertions)
- [x] `screens/__init__.py` - Atualizado com exports LoginScreen, HomeScreen
- [x] `tasks/__init__.py` - Criado com exports organizados
- [x] `tasks/login_tasks.py` - 16 tasks + checkpoints + TaskTemplate
- [x] `tasks/task_builder.py` - TaskBuilder + TaskSequence + TaskModels
- [x] Documentação completa (este arquivo)

---

## 🔄 Próximos Passos (Etapa 3)

A **Etapa 3** migrará testes legados para nova estrutura:

| Arquivo | Descrição |
|---------|-----------|
| `fixtures/conftest.py` | Fixtures pytest: driver, login_screen, home_screen, cleanup |
| `tests/test_login.py` | Testes pytest usando Screen Objects (substitui test_login.py legacy) |
| `tests/test_home.py` | Testes da tela Home |
| `tests/test_login_artemis.py` | Testes usando ARTEMIS tasks |
| `core/artemis_runner.py` | Wrapper execução ARTEMIS + relatórios |
| `reporting/` | Screenshots, Allure, traces, HTML reports |

**Pronto para iniciar a Etapa 3?** 🚀