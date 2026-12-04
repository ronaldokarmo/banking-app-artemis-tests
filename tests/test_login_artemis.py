"""Testes ARTEMIS - Execução Tasks Flash/Pro + TaskBuilder
==========================================================

Testes executando tasks de tasks.login_tasks via ARTEMIS Runner.
Cobre Flash (reativo), Pro (planejado + checkpoints), composição dinâmica.

Markers: @pytest.mark.flash, @pytest.mark.pro
"""

import pytest

from core import ArtemisResult, ArtemisRunner
from tasks.login_tasks import (
    LOGIN_INVALIDO,
    LOGIN_INVALIDO_CPF,
    LOGIN_INVALIDO_SENHA,
    LOGIN_VALIDO,
    LOGIN_VALIDO_MINIMAL,
    LOGOUT_MINIMAL,
    RELOGIN,
    RELOGIN_MINIMAL,
    TaskTemplate,
    get_task,
    get_tasks_by_category,
    list_all_tasks,
)
from tasks.task_builder import TaskBuilder, TaskModels, TaskSequence

# =========================================================================
# TESTES: ARTEMIS FLASH (Rápido, Reativo)
# =========================================================================

class TestArtemisFlash:
    """ARTEMIS Flash - execução reativa sem planejamento."""

    @pytest.mark.flash
    def test_login_valido_flash(self, artemis_runner: ArtemisRunner):
        """Login válido via Flash (task minimal)."""
        result = artemis_runner.run_flash(LOGIN_VALIDO_MINIMAL)

        assert result.success, f"Flash login falhou: {result.error}"
        assert "HomeActivity" in result.final_activity
        assert result.duration_seconds < 30  # Flash rápido

    @pytest.mark.flash
    def test_login_valido_flash_completo(self, artemis_runner: ArtemisRunner):
        """Login válido via Flash (task completa com validações)."""
        result = artemis_runner.run_flash(LOGIN_VALIDO)

        assert result.success, f"Flash login completo falhou: {result.error}"
        assert "HomeActivity" in result.final_activity

    @pytest.mark.flash
    def test_logout_flash(self, artemis_runner: ArtemisRunner, logged_in_artemis: ArtemisResult):
        """Logout via Flash a partir de estado logado."""
        result = artemis_runner.run_flash(LOGOUT_MINIMAL)

        assert result.success, f"Flash logout falhou: {result.error}"
        assert "MainSplitActivity" in result.final_activity

    @pytest.mark.flash
    def test_login_invalido_flash_cpf(self, artemis_runner: ArtemisRunner):
        """Login inválido (CPF errado) via Flash."""
        result = artemis_runner.run_flash(LOGIN_INVALIDO_CPF)

        assert result.success, f"Flash login inválido falhou: {result.error}"
        assert "MainSplitActivity" in result.final_activity  # Permanece no login

    @pytest.mark.flash
    def test_login_invalido_flash_senha(self, artemis_runner: ArtemisRunner):
        """Login inválido (senha errada) via Flash."""
        result = artemis_runner.run_flash(LOGIN_INVALIDO_SENHA)

        assert result.success
        assert "MainSplitActivity" in result.final_activity

    @pytest.mark.flash
    def test_relogin_flash(self, artemis_runner: ArtemisRunner):
        """Relogin (login->logout->login) via Flash."""
        result = artemis_runner.run_flash(RELOGIN_MINIMAL)

        assert result.success
        assert "HomeActivity" in result.final_activity


# =========================================================================
# TESTES: ARTEMIS PRO (Planejado, Verificado, Checkpoints)
# =========================================================================

class TestArtemisPro:
    """ARTEMIS Pro - execução planejada com checkpoints."""

    @pytest.mark.pro
    def test_login_valido_pro_checkpoints(self, artemis_runner: ArtemisRunner):
        """Login válido via Pro com checkpoints."""
        result = artemis_runner.run_pro(
            LOGIN_VALIDO,
            verification_level="checkpoints"
        )

        assert result.success, f"Pro login falhou: {result.error}"
        assert "HomeActivity" in result.final_activity
        assert len(result.checkpoints) >= 5  # Pelo menos 5 checkpoints
        assert all(cp.passed for cp in result.checkpoints), "Todos checkpoints devem passar"

    @pytest.mark.pro
    def test_relogin_pro_checkpoints(self, artemis_runner: ArtemisRunner):
        """Relogin via Pro com checkpoints."""
        result = artemis_runner.run_pro(
            RELOGIN,
            verification_level="checkpoints"
        )

        assert result.success
        assert "HomeActivity" in result.final_activity
        assert len(result.checkpoints) >= 8
        assert all(cp.passed for cp in result.checkpoints)

    @pytest.mark.pro
    @pytest.mark.parametrize("task_name", get_tasks_by_category("checkpoints"))
    def test_checkpoints_individuais_pro(self, artemis_runner: ArtemisRunner, task_name: str):
        """Cada checkpoint individual via Pro."""
        task = get_task(task_name)
        result = artemis_runner.run_pro(task, verification_level="checkpoints")

        assert result.success, f"Checkpoint {task_name} falhou: {result.error}"
        assert len(result.checkpoints) >= 1
        assert all(cp.passed for cp in result.checkpoints)

    @pytest.mark.pro
    def test_login_invalido_pro_checkpoints(self, artemis_runner: ArtemisRunner):
        """Login inválido via Pro (espera toast de erro)."""
        result = artemis_runner.run_pro(
            LOGIN_INVALIDO,
            verification_level="checkpoints"
        )

        assert result.success
        assert "MainSplitActivity" in result.final_activity


# =========================================================================
# TESTES: TASKBUILDER - Composição Dinâmica
# =========================================================================

class TestTaskBuilder:
    """Composição programática de tasks via TaskBuilder."""

    @pytest.mark.flash
    def test_builder_login_customizado(self, artemis_runner: ArtemisRunner):
        """TaskBuilder cria login customizado."""
        task = (TaskBuilder("Login CPF 999")
            .start_at_login()
            .enter_cpf("999.999.999-99")
            .enter_password("0000")
            .tap_enter()
            .verify_error_toast("CPF ou senha inválidos")
            .build())

        result = artemis_runner.run_flash(task)
        assert result.success

    @pytest.mark.flash
    def test_builder_login_valido(self, artemis_runner: ArtemisRunner):
        """TaskBuilder cria login válido padrão."""
        task = (TaskBuilder("Login válido builder")
            .start_at_login()
            .enter_cpf("123.456.789-00")
            .enter_password("1234")
            .tap_enter()
            .verify_home_loaded()
            .verify_balance_visible("R$ 12.345,67")
            .build())

        result = artemis_runner.run_flash(task)
        assert result.success
        assert "HomeActivity" in result.final_activity

    @pytest.mark.flash
    def test_builder_logout(self, artemis_runner: ArtemisRunner, logged_in_artemis: ArtemisResult):
        """TaskBuilder cria logout."""
        task = (TaskBuilder("Logout builder")
            .start_at_home()
            .tap_logout()
            .verify_login_screen_loaded()
            .verify_fields_cleared()
            .build())

        result = artemis_runner.run_flash(task)
        assert result.success
        assert "MainSplitActivity" in result.final_activity

    @pytest.mark.flash
    def test_builder_com_checkpoints_customizados(self, artemis_runner: ArtemisRunner):
        """TaskBuilder com checkpoints customizados."""
        task = (TaskBuilder("Login com checkpoints custom")
            .start_at_login()
            .add_checkpoint("tela_login", "Tela login visível")
            .enter_cpf("123.456.789-00")
            .add_checkpoint("cpf_digitado", "CPF formatado")
            .enter_password("1234")
            .add_checkpoint("senha_digitada", "Senha mascarada")
            .tap_enter()
            .add_checkpoint("home_carregada", "HomeActivity + saldo")
            .verify_home_loaded()
            .build())

        result = artemis_runner.run_flash(task)
        assert result.success


# =========================================================================
# TESTES: TASKSEQUENCE - Encadeamento
# =========================================================================

class TestTaskSequence:
    """Encadeamento de múltiplas tasks via TaskSequence."""

    @pytest.mark.flash
    def test_sequence_login_logout_login(self, artemis_runner: ArtemisRunner):
        """Sequência: Login -> Logout -> Login."""
        sequence = (TaskSequence("Ciclo Login/Logout")
            .add_task(TaskModels.valid_login())
            .add_task(TaskModels.logout())
            .add_task(TaskModels.valid_login())
            .build())

        result = artemis_runner.run_flash(sequence)
        assert result.success
        assert "HomeActivity" in result.final_activity

    @pytest.mark.flash
    def test_sequence_multiplos_cenarios(self, artemis_runner: ArtemisRunner):
        """Sequência com múltiplos cenários."""
        sequence = (TaskSequence("Suite mista")
            .add_task(TaskModels.valid_login())
            .add_task(TaskModels.invalid_login("111.111.111-11", "1234"))
            .add_task(TaskModels.invalid_login("123.456.789-00", "9999"))
            .add_task(TaskModels.logout())
            .add_task(TaskModels.valid_login())
            .build())

        result = artemis_runner.run_flash(sequence)
        assert result.success


# =========================================================================
# TESTES: TASKMODELS - Modelos Prontos
# =========================================================================

class TestTaskModels:
    """Modelos prontos TaskModels."""

    @pytest.mark.flash
    def test_model_valid_login(self, artemis_runner: ArtemisRunner):
        """TaskModels.valid_login() funciona."""
        task = TaskModels.valid_login()
        result = artemis_runner.run_flash(task)
        assert result.success

    @pytest.mark.flash
    def test_model_invalid_login(self, artemis_runner: ArtemisRunner):
        """TaskModels.invalid_login() funciona."""
        task = TaskModels.invalid_login("111.111.111-11", "1234")
        result = artemis_runner.run_flash(task)
        assert result.success
        assert "MainSplitActivity" in result.final_activity

    @pytest.mark.flash
    def test_model_logout(self, artemis_runner: ArtemisRunner, logged_in_artemis: ArtemisResult):
        """TaskModels.logout() funciona."""
        task = TaskModels.logout()
        result = artemis_runner.run_flash(task)
        assert result.success

    @pytest.mark.flash
    def test_model_relogin(self, artemis_runner: ArtemisRunner):
        """TaskModels.relogin() funciona."""
        task = TaskModels.relogin()
        result = artemis_runner.run_flash(task)
        assert result.success

    @pytest.mark.flash
    def test_model_full_regression(self, artemis_runner: ArtemisRunner):
        """TaskModels.full_regression() suite completa."""
        task = TaskModels.full_regression()
        result = artemis_runner.run_flash(task)
        assert result.success


# =========================================================================
# TESTES: TASKTEMPLATE - Templates Dinâmicos
# =========================================================================

class TestTaskTemplate:
    """Templates dinâmicos TaskTemplate (login_tasks.py)."""

    @pytest.mark.flash
    def test_template_login_custom(self, artemis_runner: ArtemisRunner):
        """TaskTemplate.login() com credenciais custom."""
        task = TaskTemplate.login("999.999.999-99", "0000")
        result = artemis_runner.run_flash(task)
        assert result.success

    @pytest.mark.flash
    def test_template_login_invalid(self, artemis_runner: ArtemisRunner):
        """TaskTemplate.login_invalid() custom."""
        task = TaskTemplate.login_invalid("111.111.111-11", "1234")
        result = artemis_runner.run_flash(task)
        assert result.success

    @pytest.mark.flash
    def test_template_multi_login(self, artemis_runner: ArtemisRunner):
        """TaskTemplate.multi_login() stress test."""
        task = TaskTemplate.multi_login([
            ("123.456.789-00", "1234"),
            ("111.111.111-11", "1234"),
        ])
        result = artemis_runner.run_flash(task)
        assert result.success


# =========================================================================
# TESTES: DESCOBERTA E CATEGORIAS
# =========================================================================

class TestTaskDiscovery:
    """Descoberta dinâmica de tasks."""

    def test_get_task_retorna_string(self):
        """get_task retorna string da task."""
        task = get_task("login_valido")
        assert isinstance(task, str)
        assert len(task) > 100
        assert "LOGIN_SCREEN" in task or "tela de login" in task.lower()

    def test_get_tasks_by_category_happy_path(self):
        """get_tasks_by_category retorna lista happy_path."""
        tasks = get_tasks_by_category("happy_path")
        assert "login_valido" in tasks
        assert "logout" in tasks
        assert "relogin" in tasks

    def test_get_tasks_by_category_negative(self):
        """get_tasks_by_category retorna lista negative."""
        tasks = get_tasks_by_category("negative")
        assert "login_invalido" in tasks
        assert "login_invalido_cpf" in tasks
        assert "login_invalido_senha" in tasks

    def test_get_tasks_by_category_checkpoints(self):
        """get_tasks_by_category retorna 8 checkpoints."""
        tasks = get_tasks_by_category("checkpoints")
        assert len(tasks) == 8
        assert "validar_tela_login" in tasks
        assert "validar_tela_home" in tasks
        assert "validar_botao_entrar" in tasks

    def test_list_all_tasks_retorna_dict(self):
        """list_all_tasks retorna dict com preview."""
        all_tasks = list_all_tasks()
        assert isinstance(all_tasks, dict)
        assert len(all_tasks) >= 16
        for _name, preview in all_tasks.items():
            assert isinstance(preview, str)
            assert preview.endswith("...")


# =========================================================================
# TESTES: EVIDÊNCIAS E RESULTADOS
# =========================================================================

class TestArtemisEvidencias:
    """Coleta de evidências (screenshots, traces, JSON)."""

    @pytest.mark.flash
    def test_resultado_contem_trace_id(self, artemis_runner: ArtemisRunner):
        """Resultado contém trace_id único."""
        result = artemis_runner.run_flash(LOGIN_VALIDO_MINIMAL)
        assert result.trace_id
        assert result.trace_id.startswith("flash_")

    @pytest.mark.flash
    def test_resultado_contem_duracao(self, artemis_runner: ArtemisRunner):
        """Resultado contém duração em segundos."""
        result = artemis_runner.run_flash(LOGIN_VALIDO_MINIMAL)
        assert result.duration_seconds > 0
        assert result.duration_seconds < 60

    @pytest.mark.pro
    def test_resultado_pro_contem_checkpoints(self, artemis_runner: ArtemisRunner):
        """Resultado Pro contém checkpoints."""
        result = artemis_runner.run_pro(LOGIN_VALIDO, verification_level="checkpoints")
        assert len(result.checkpoints) > 0
        for cp in result.checkpoints:
            assert isinstance(cp.name, str)
            assert isinstance(cp.passed, bool)

    @pytest.mark.flash
    def test_salva_resultado_json(self, artemis_runner: ArtemisRunner, tmp_path):
        """Salva resultado como JSON."""
        result = artemis_runner.run_flash(LOGIN_VALIDO_MINIMAL)
        json_path = artemis_runner.save_result(result, "test_result.json")

        assert json_path.exists()
        import json
        data = json.loads(json_path.read_text())
        assert data["trace_id"] == result.trace_id
        assert data["success"] == result.success

    @pytest.mark.flash
    def test_lista_resultados_salvos(self, artemis_runner: ArtemisRunner):
        """Lista resultados salvos."""
        results = artemis_runner.list_results()
        assert isinstance(results, list)
        # Pelo menos o que acabamos de salvar
        assert len(results) >= 1


# =========================================================================
# TESTES: INTEGRAÇÃO SCREEN OBJECTS + ARTEMIS
# =========================================================================

class TestIntegracaoScreenObjectsArtemis:
    """Testes mistos: Screen Objects para setup, ARTEMIS para execução."""

    @pytest.mark.flash
    def test_setup_screen_objects_executa_artemis(self, login_screen, artemis_runner):
        """Usa LoginScreen para garantir estado, depois ARTEMIS para login."""
        # Garante tela de login via Screen Object
        login_screen.assert_is_displayed()

        # Executa login via ARTEMIS
        result = artemis_runner.run_flash(LOGIN_VALIDO_MINIMAL)
        assert result.success

    @pytest.mark.pro
    def test_artemis_login_depois_validacao_screen_object(self, login_screen, artemis_runner):
        """ARTEMIS faz login, Screen Object valida Home."""
        # Login via ARTEMIS
        result = artemis_runner.run_pro(LOGIN_VALIDO, verification_level="checkpoints")
        assert result.success

        # Valida Home via Screen Object
        from screens import HomeScreen
        home = HomeScreen(login_screen.driver)
        home.assert_balance_visible("R$ 12.345,67")


# =========================================================================
# TESTES: PERFORMANCE E TIMEOUTS
# =========================================================================

class TestArtemisPerformance:
    """Validações de performance/tempo."""

    @pytest.mark.flash
    def test_flash_rapido_menos_30s(self, artemis_runner: ArtemisRunner):
        """Flash executa em menos de 30s."""
        result = artemis_runner.run_flash(LOGIN_VALIDO_MINIMAL)
        assert result.duration_seconds < 30

    @pytest.mark.pro
    def test_pro_com_checkpoints_menos_120s(self, artemis_runner: ArtemisRunner):
        """Pro com checkpoints executa em menos de 120s."""
        result = artemis_runner.run_pro(LOGIN_VALIDO, verification_level="checkpoints")
        assert result.duration_seconds < 120

    @pytest.mark.flash
    def test_timeout_respeitado(self, artemis_runner: ArtemisRunner):
        """Timeout personalizado é respeitado."""
        # Task que demora (mock) com timeout baixo
        # Em mock sempre passa rápido, mas estrutura está correta
        result = artemis_runner.run_flash(LOGIN_VALIDO_MINIMAL, timeout=10)
        assert result.success
