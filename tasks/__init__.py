"""Tasks Package - ARTEMIS Task Definitions
=========================================

Tasks ARTEMIS em linguagem natural para execução via MCP.
Organizadas por categoria para descoberta dinâmica.

Uso:
    from tasks import get_task, get_tasks_by_category, list_all_tasks
    from tasks.login_tasks import LOGIN_VALIDO, LOGOUT, LOGIN_INVALIDO
    from tasks.task_builder import TaskBuilder, TaskSequence, TaskModels

Categorias:
- happy_path: login_valido, logout, relogin
- negative: login_invalido, login_invalido_cpf, login_invalido_senha
- checkpoints: 8 checkpoints individuais para Pro
"""

from tasks.login_tasks import (
    # Negative
    LOGIN_INVALIDO,
    LOGIN_INVALIDO_CPF,
    LOGIN_INVALIDO_SENHA,
    # Happy Path
    LOGIN_VALIDO,
    LOGIN_VALIDO_MINIMAL,
    LOGOUT,
    LOGOUT_MINIMAL,
    RELOGIN,
    RELOGIN_MINIMAL,
    TASK_CATEGORIES,
    VALIDAR_BOTAO_ENTRAR_ESTADOS,
    VALIDAR_BOTTOM_NAV_NAVEGACAO,
    VALIDAR_CAMPOS_LIMPOS_POS_LOGOUT,
    VALIDAR_ORIENTACAO_LANDSCAPE,
    VALIDAR_TELA_HOME_CARREGADA,
    # Checkpoints individuais (nomes reais do login_tasks.py)
    VALIDAR_TELA_LOGIN_CARREGADA,
    VALIDAR_TOGGLE_SALDO,
    VALIDAR_TOGGLE_SENHA,
    TaskTemplate,
    # Helpers
    get_task,
    get_tasks_by_category,
    list_all_tasks,
)
from tasks.task_builder import (
    Checkpoint,
    TaskBuilder,
    TaskModels,
    TaskSequence,
    TaskStep,
    TaskType,
)

__all__ = [
    # Tasks principais
    "LOGIN_VALIDO",
    "LOGIN_VALIDO_MINIMAL",
    "LOGOUT",
    "LOGOUT_MINIMAL",
    "RELOGIN",
    "RELOGIN_MINIMAL",
    "LOGIN_INVALIDO",
    "LOGIN_INVALIDO_CPF",
    "LOGIN_INVALIDO_SENHA",

    # Checkpoints
    "VALIDAR_TELA_LOGIN_CARREGADA",
    "VALIDAR_TELA_HOME_CARREGADA",
    "VALIDAR_CAMPOS_LIMPOS_POS_LOGOUT",
    "VALIDAR_BOTAO_ENTRAR_ESTADOS",
    "VALIDAR_TOGGLE_SENHA",
    "VALIDAR_TOGGLE_SALDO",
    "VALIDAR_BOTTOM_NAV_NAVEGACAO",
    "VALIDAR_ORIENTACAO_LANDSCAPE",

    # Helpers
    "get_task",
    "get_tasks_by_category",
    "list_all_tasks",
    "TASK_CATEGORIES",
    "TaskTemplate",

    # Builder
    "TaskBuilder",
    "TaskSequence",
    "TaskModels",
    "Checkpoint",
    "TaskStep",
    "TaskType",
]
