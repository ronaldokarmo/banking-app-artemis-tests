"""Task Builder - Composição Programática de Tasks ARTEMIS
============================================================

Fluent API para criar tasks ARTEMIS dinamicamente em código Python,
em vez de strings hardcoded. Permite:
- Type-safe task composition
- Checkpoints customizados
- Reutilização de padrões
- Templates para cenários comuns
"""

from dataclasses import dataclass
from enum import Enum


class TaskType(Enum):
    """Tipos de task ARTEMIS"""
    FLASH = "flash"
    PRO = "pro"


@dataclass
class Checkpoint:
    """Checkpoint individual para ARTEMIS Pro"""
    name: str
    description: str
    verify: str = ""  # Lógica de verificação opcional


@dataclass
class TaskStep:
    """Passo individual de uma task"""
    action: str  # Descrição da ação em linguagem natural
    checkpoint: Checkpoint | None = None


class TaskBuilder:
    """Builder fluente para tasks ARTEMIS

    Uso:
        task = (TaskBuilder("Login válido")
            .start_at_login()
            .enter_cpf("123.456.789-00")
            .enter_password("1234")
            .tap_enter()
            .verify_home_loaded()
            .build())
    """

    def __init__(self, name: str):
        self.name = name
        self.steps: list[TaskStep] = []
        self.task_type = TaskType.FLASH
        self.start_screen = "login"
        self.checkpoints: list[Checkpoint] = []

    # ---------------------------------------------------------------------
    # NAVEGAÇÃO INICIAL
    # ---------------------------------------------------------------------

    def start_at_login(self) -> "TaskBuilder":
        """Inicia task na tela de login"""
        self.start_screen = "login"
        self.steps.append(TaskStep("Aguardar tela de login carregada (.MainSplitActivity landscape)"))
        return self

    def start_at_home(self) -> "TaskBuilder":
        """Inicia task na tela home (requer estado logado)"""
        self.start_screen = "home"
        self.steps.append(TaskStep("Aguardar HomeActivity carregada com saldo visível"))
        return self

    # ---------------------------------------------------------------------
    # AÇÕES DE LOGIN
    # ---------------------------------------------------------------------

    def enter_cpf(self, cpf: str) -> "TaskBuilder":
        """Digita CPF no campo apropriado"""
        self.steps.append(TaskStep(
            f"Digitar CPF '{cpf}' no primeiro campo do painel esquerdo (hint: 'CPF / Nome de Usuário')"
        ))
        return self

    def enter_password(self, password: str) -> "TaskBuilder":
        """Digita senha no campo apropriado"""
        self.steps.append(TaskStep(
            "Digitar senha no segundo campo do painel esquerdo (hint: 'Senha')"
        ))
        return self

    def tap_password_toggle(self) -> "TaskBuilder":
        """Clica no ícone de olho para mostrar/ocultar senha"""
        self.steps.append(TaskStep(
            "Clicar no ícone de olho no campo senha para alternar visibilidade"
        ))
        return self

    def tap_enter(self) -> "TaskBuilder":
        """Clica no botão ENTRAR"""
        self.steps.append(TaskStep(
            "Clicar no botão ENTRAR grande vertical no painel direito (cor azul marinho)"
        ))
        return self

    # ---------------------------------------------------------------------
    # AÇÕES DE HOME
    # ---------------------------------------------------------------------

    def tap_logout(self) -> "TaskBuilder":
        """Clica no ícone logout no toolbar (canto superior esquerdo)"""
        self.steps.append(TaskStep(
            "Clicar no ícone power off (⏻) no CANTO SUPERIOR ESQUERDO do toolbar (navigationIcon)"
        ))
        return self

    def tap_nav_tab(self, tab: str) -> "TaskBuilder":
        """Navega para aba do bottom navigation

        Args:
            tab: 'inicio' | 'pix' | 'cartoes' | 'investir' | 'menu'
        """
        tab_map = {
            "inicio": "Início (ícone casa)",
            "pix": "Pix (ícone QR/code)",
            "cartoes": "Cartões (ícone cartão)",
            "investir": "Investir (ícone gráfico)",
            "menu": "Menu (ícone hamburger/mais)",
        }
        tab_name = tab_map.get(tab, tab)
        self.steps.append(TaskStep(f"Navegar para aba '{tab_name}' no bottom navigation"))
        return self

    def tap_quick_action(self, action: str) -> "TaskBuilder":
        """Clica em ação rápida do grid 2x2

        Args:
            action: 'pix' | 'pagar' | 'transferir' | 'cartoes'
        """
        action_map = {
            "pix": "PIX",
            "pagar": "Pagar",
            "transferir": "Transferir",
            "cartoes": "Cartões",
        }
        action_name = action_map.get(action, action)
        self.steps.append(TaskStep(f"Clicar no botão '{action_name}' no grid de ações rápidas"))
        return self

    # ---------------------------------------------------------------------
    # VERIFICAÇÕES (CHECKPOINTS)
    # ---------------------------------------------------------------------

    def verify_login_screen_loaded(self) -> "TaskBuilder":
        """Verifica se tela de login carregou"""
        self.add_checkpoint("tela_login", "Tela de login visível com campos CPF, Senha e botão ENTRAR")
        return self

    def verify_home_loaded(self) -> "TaskBuilder":
        """Verifica se Home carregou"""
        self.add_checkpoint("tela_home", "HomeActivity visível com saldo e bottom nav")
        return self

    def verify_balance_visible(self, expected_amount: str = "R$ 12.345,67") -> "TaskBuilder":
        """Verifica se saldo está visível com valor esperado"""
        self.add_checkpoint("saldo_visivel", f"Saldo visível contendo '{expected_amount}'")
        return self

    def verify_error_toast(self, expected_text: str = "CPF ou senha inválidos") -> "TaskBuilder":
        """Verifica se toast de erro aparece"""
        self.add_checkpoint("toast_erro", f"Toast com texto '{expected_text}' exibido")
        return self

    def verify_fields_cleared(self) -> "TaskBuilder":
        """Verifica se campos foram limpos após logout"""
        self.add_checkpoint("campos_limpos", "Campos CPF e Senha vazios/limpos")
        return self

    def verify_bottom_nav_visible(self) -> "TaskBuilder":
        """Verifica se bottom navigation está visível"""
        self.add_checkpoint("bottom_nav", "Bottom navigation com 5 abas visíveis")
        return self

    def verify_enter_button_enabled(self) -> "TaskBuilder":
        """Verifica se botão ENTRAR está habilitado"""
        self.add_checkpoint("botao_entrar_habilitado", "Botão ENTRAR clicável/enabled")
        return self

    def verify_enter_button_disabled(self) -> "TaskBuilder":
        """Verifica se botão ENTRAR está desabilitado"""
        self.add_checkpoint("botao_entrar_desabilitado", "Botão ENTRAR desabilitado")
        return self

    def add_checkpoint(self, name: str, description: str) -> "TaskBuilder":
        """Adiciona checkpoint customizado"""
        self.checkpoints.append(Checkpoint(name=name, description=description))
        return self

    # ---------------------------------------------------------------------
    # CONFIGURAÇÃO
    # ---------------------------------------------------------------------

    def as_pro(self) -> "TaskBuilder":
        """Marca task para execução no modo Pro (com checkpoints)"""
        self.task_type = TaskType.PRO
        return self

    def as_flash(self) -> "TaskBuilder":
        """Marca task para execução no modo Flash (padrão)"""
        self.task_type = TaskType.FLASH
        return self

    # ---------------------------------------------------------------------
    # BUILD
    # ---------------------------------------------------------------------

    def build(self) -> str:
        """Constrói a task ARTEMIS como string de linguagem natural"""
        lines = [
            f"Task: {self.name}",
            f"Type: {self.task_type.value}",
            f"Start: {self.start_screen}",
            "",
            "Passos:",
        ]

        for i, step in enumerate(self.steps, 1):
            lines.append(f"  {i}. {step.action}")
            if step.checkpoint:
                lines.append(f"     ✓ Checkpoint: {step.checkpoint.description}")

        if self.checkpoints:
            lines.append("")
            lines.append("Checkpoints declarados:")
            for cp in self.checkpoints:
                lines.append(f"  - {cp.name}: {cp.description}")

        return "\n".join(lines)

    def build_flash(self) -> str:
        """Constrói task otimizada para Flash (sem checkpoints explícitos)"""
        original_type = self.task_type
        self.task_type = TaskType.FLASH
        result = self.build()
        self.task_type = original_type
        return result

    def build_pro(self) -> str:
        """Constrói task otimizada para Pro (com checkpoints)"""
        original_type = self.task_type
        self.task_type = TaskType.PRO
        result = self.build()
        self.task_type = original_type
        return result


class TaskSequence:
    """Encadeia múltiplas tasks em sequência

    Uso:
        sequence = (TaskSequence("Suite completa")
            .add_task(TaskModels.valid_login())
            .add_task(TaskModels.logout())
            .add_task(TaskModels.valid_login())
            .build())
    """

    def __init__(self, name: str):
        self.name = name
        self.tasks: list[str] = []

    def add_task(self, task_string: str) -> "TaskSequence":
        """Adiciona task à sequência"""
        self.tasks.append(task_string)
        return self

    def add_builder(self, builder: TaskBuilder) -> "TaskSequence":
        """Adiciona task via builder"""
        self.tasks.append(builder.build())
        return self

    def build(self) -> str:
        """Constrói sequência como task ARTEMIS composta"""
        lines = [
            f"Task Sequence: {self.name}",
            "Type: pro",
            "Start: login",
            "",
            "Sub-tasks em sequência:",
        ]

        for i, task in enumerate(self.tasks, 1):
            # Extrai apenas o nome da sub-task
            task_name = task.split("\n")[0].replace("Task: ", "")
            lines.append(f"  {i}. {task_name}")

        lines.append("")
        lines.append("--- Detalhes completos de cada sub-task ---")
        for i, task in enumerate(self.tasks, 1):
            lines.append(f"\n=== Sub-task {i} ===")
            lines.append(task)

        return "\n".join(lines)


class TaskModels:
    """Modelos prontos de tasks comuns (Factory)"""

    @staticmethod
    def valid_login() -> str:
        """Login válido padrão"""
        return (TaskBuilder("Login válido")
            .start_at_login()
            .enter_cpf("123.456.789-00")
            .enter_password("1234")
            .tap_enter()
            .verify_home_loaded()
            .verify_balance_visible("R$ 12.345,67")
            .build())

    @staticmethod
    def invalid_login(cpf: str = "111.111.111-11", password: str = "1234") -> str:
        """Login inválido com credenciais customizadas"""
        return (TaskBuilder(f"Login inválido (CPF: {cpf})")
            .start_at_login()
            .enter_cpf(cpf)
            .enter_password(password)
            .tap_enter()
            .verify_error_toast("CPF ou senha inválidos")
            .verify_fields_cleared()
            .build())

    @staticmethod
    def logout() -> str:
        """Logout a partir de Home"""
        return (TaskBuilder("Logout")
            .start_at_home()
            .tap_logout()
            .verify_login_screen_loaded()
            .verify_fields_cleared()
            .build())

    @staticmethod
    def relogin() -> str:
        """Relogin completo (login -> logout -> login)"""
        return (TaskSequence("Relogin completo")
            .add_task(TaskModels.valid_login())
            .add_task(TaskModels.logout())
            .add_task(TaskModels.valid_login())
            .build())

    @staticmethod
    def full_regression() -> str:
        """Suite completa de regressão"""
        return (TaskSequence("Regressão completa")
            .add_task(TaskModels.valid_login())
            .add_task(TaskModels.invalid_login("111.111.111-11", "1234"))
            .add_task(TaskModels.invalid_login("123.456.789-00", "9999"))
            .add_task(TaskModels.logout())
            .add_task(TaskModels.valid_login())
            .add_builder(
                TaskBuilder("Navegação bottom nav")
                .start_at_home()
                .tap_nav_tab("pix")
                .tap_nav_tab("cartoes")
                .tap_nav_tab("investir")
                .tap_nav_tab("inicio")
                .verify_home_loaded()
            )
            .build())


# =========================================================================
# EXPORTS
# =========================================================================

__all__ = [
    "TaskBuilder",
    "TaskSequence",
    "TaskModels",
    "Checkpoint",
    "TaskStep",
    "TaskType",
]
