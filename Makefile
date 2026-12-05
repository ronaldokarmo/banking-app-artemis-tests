# Makefile - BankingApp ARTEMIS Tests
# ================================================================
# Comandos comuns para desenvolvimento e CI/CD
# Uso: make <target>
#
# Variáveis de ambiente:
#   DEVICE_SERIAL    - Serial do device (default: L3AXB601B0748ZL)
#   ARTEMIS_MODE     - flash | pro (default: flash)
#   ARTEMIS_VERIFICATION - off | final | checkpoints | strict (default: checkpoints)
#   REPORT_DIR       - Diretório de relatórios (default: reports)
#   PARALLEL         - Workers para pytest-xdist (default: 1)

# Configurações padrão
DEVICE_SERIAL ?= L3AXB601B0748ZL
ARTEMIS_MODE ?= flash
ARTEMIS_VERIFICATION ?= checkpoints
REPORT_DIR ?= reports
PARALLEL ?= 1
PYTEST := python -m pytest
PYTEST_OPTS := -v --tb=short --strict-markers

# Cores para output
GREEN  := \033[0;32m
YELLOW := \033[1;33m
RED    := \033[0;31m
NC     := \033[0m # No Color

.PHONY: help install test test-flash test-pro test-ui test-smoke test-regression \
        test-allure test-html lint format typecheck check clean device-info \
        adb-connect adb-disconnect screenshots-report

# =========================================================================
# AJUDA
# =========================================================================
help: ## Mostra esta ajuda
	@echo "$(GREEN)BankingApp ARTEMIS Tests - Comandos disponíveis:$(NC)"
	@echo ""
	@awk 'BEGIN {FS = ":.*##"; printf "\n"} /^[a-zA-Z_-]+:.*?##/ { printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2 }' $(MAKEFILE_LIST)
	@echo ""

# =========================================================================
# INSTALAÇÃO E SETUP
# =========================================================================
install: ## Instala dependências (prod + dev)
	pip install -e .[dev,reporting]

install-prod: ## Instala apenas dependências de produção
	pip install -e .

setup-hooks: ## Instala pre-commit hooks
	pre-commit install
	pre-commit install --hook-type commit-msg

# =========================================================================
# TESTES - EXECUÇÃO
# =========================================================================
test: test-flash ## Executa testes padrão (Flash mode)

test-flash: ## Executa testes ARTEMIS Flash (rápidos, reativos)
	@echo "$(GREEN)🚀 Executando testes ARTEMIS Flash...$(NC)"
	$(PYTEST) $(PYTEST_OPTS) \
		-m "flash or (artemis and not pro)" \
		--device-serial=$(DEVICE_SERIAL) \
		--artemis-mode=flash \
		--report-dir=$(REPORT_DIR) \
		-n $(PARALLEL)

test-pro: ## Executa testes ARTEMIS Pro (planejados, com checkpoints)
	@echo "$(GREEN)🧠 Executando testes ARTEMIS Pro...$(NC)"
	$(PYTEST) $(PYTEST_OPTS) \
		-m "pro" \
		--device-serial=$(DEVICE_SERIAL) \
		--artemis-mode=pro \
		--verification-level=$(ARTEMIS_VERIFICATION) \
		--report-dir=$(REPORT_DIR) \
		-n $(PARALLEL)

test-ui: ## Executa testes UIAutomator2 diretos (Screen Objects)
	@echo "$(GREEN)📱 Executando testes UI (Screen Objects)...$(NC)"
	$(PYTEST) $(PYTEST_OPTS) \
		-m "ui" \
		--device-serial=$(DEVICE_SERIAL) \
		--report-dir=$(REPORT_DIR) \
		-n $(PARALLEL)

test-smoke: ## Executa testes smoke (rápidos, <10s) - usa classe (limitação pytest -m smoke)
	@echo "$(GREEN)💨 Executando smoke tests...$(NC)"
	$(PYTEST) $(PYTEST_OPTS) \
		tests/test_login.py::TestLoginValido \
		--device-serial=$(DEVICE_SERIAL) \
		--report-dir=$(REPORT_DIR) \
		-n $(PARALLEL)

test-regression: ## Executa suíte completa de regressão
	@echo "$(GREEN)🔄 Executando regressão completa...$(NC)"
	$(PYTEST) $(PYTEST_OPTS) \
		-m "regression" \
		--device-serial=$(DEVICE_SERIAL) \
		--artemis-mode=pro \
		--verification-level=checkpoints \
		--report-dir=$(REPORT_DIR)

test-integration: ## Executa testes de integração (Screen Objects + ARTEMIS)
	@echo "$(GREEN)🔗 Executando testes integração...$(NC)"
	$(PYTEST) $(PYTEST_OPTS) \
		-m "integration" \
		--device-serial=$(DEVICE_SERIAL) \
		--report-dir=$(REPORT_DIR)

# Executa todos os testes (Flash + Pro + UI)
test-all: test-flash test-pro test-ui ## Executa TODOS os testes

# =========================================================================
# TESTES - RELATÓRIOS
# =========================================================================
test-allure: ## Executa testes e gera relatório Allure
	@echo "$(GREEN)📊 Gerando relatório Allure...$(NC)"
	$(PYTEST) $(PYTEST_OPTS) \
		--device-serial=$(DEVICE_SERIAL) \
		--artemis-mode=$(ARTEMIS_MODE) \
		--alluredir=$(REPORT_DIR)/allure \
		--clean-alluredir
	@echo "$(GREEN)✅ Allure results em $(REPORT_DIR)/allure$(NC)"
	@echo "Execute: make allure-serve"

allure-serve: ## Serve relatório Allure localmente
	allure serve $(REPORT_DIR)/allure

allure-open: ## Abre último relatório Allure gerado
	allure open $(REPORT_DIR)/allure

test-html: ## Executa testes e gera relatório HTML standalone
	@echo "$(GREEN)📄 Gerando relatório HTML standalone...$(NC)"
	$(PYTEST) $(PYTEST_OPTS) \
		--device-serial=$(DEVICE_SERIAL) \
		--artemis-mode=$(ARTEMIS_MODE) \
		--html=$(REPORT_DIR)/report.html \
		--self-contained-html
	@echo "$(GREEN)✅ HTML report em $(REPORT_DIR)/report.html$(NC)"

screenshots-report: ## Gera relatório apenas com screenshots de falhas
	@echo "$(GREEN)📸 Coletando screenshots...$(NC)"
	@find $(REPORT_DIR) -name "*.png" -o -name "*.jpg" | head -20
	@echo "Screenshots em $(REPORT_DIR)/screenshots/"

# =========================================================================
# QUALIDADE DE CÓDIGO
# =========================================================================
lint: ## Executa linter (ruff)
	@echo "$(GREEN)🔍 Executando ruff...$(NC)"
	ruff check .
	ruff format --check .

format: ## Formata código (black + ruff)
	@echo "$(GREEN)✨ Formatando código...$(NC)"
	ruff format .
	ruff check --fix .

typecheck: ## Verifica tipos (mypy)
	@echo "$(GREEN)🔬 Verificando tipos...$(NC)"
	mypy .

check: lint typecheck ## Executa todas as verificações (lint + typecheck)

# =========================================================================
# DEVICE E ADB
# =========================================================================
device-info: ## Mostra informações do device conectado
	@echo "$(GREEN)📱 Informações do Device$(NC)"
	@adb devices -l
	@echo ""
	@adb -s $(DEVICE_SERIAL) shell getprop ro.product.model 2>/dev/null || echo "Modelo: não disponível"
	@adb -s $(DEVICE_SERIAL) shell getprop ro.build.version.release 2>/dev/null || echo "Android: não disponível"
	@adb -s $(DEVICE_SERIAL) shell getprop ro.build.version.sdk 2>/dev/null || echo "API Level: não disponível"

adb-connect: ## Conecta via ADB over WiFi (requer IP configurado)
	@echo "$(GREEN)🔌 Conectando ADB over WiFi...$(NC)"
	@read -p "IP do device: " IP; \
	adb connect $$IP:5555

adb-disconnect: ## Desconecta ADB over WiFi
	@echo "$(GREEN)🔌 Desconectando ADB...$(NC)"
	@adb disconnect

# =========================================================================
# LIMPEZA
# =========================================================================
clean: ## Limpa arquivos gerados (reports, cache, screenshots)
	@echo "$(YELLOW)🧹 Limpando arquivos gerados...$(NC)"
	rm -rf $(REPORT_DIR)
	rm -rf .pytest_cache
	rm -rf __pycache__
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	@echo "$(GREEN)✅ Limpeza concluída$(NC)"

clean-all: clean ## Limpeza completa incluindo venv
	rm -rf .venv venv env
	rm -rf .mypy_cache .ruff_cache
	@echo "$(GREEN)✅ Limpeza completa$(NC)"

# =========================================================================
# DESENVOLVIMENTO
# =========================================================================
run-single: ## Executa um único teste (uso: make run-single TEST=test_login_valido)
	@echo "$(GREEN)▶️ Executando teste único: $(TEST)$(NC)"
	$(PYTEST) $(PYTEST_OPTS) \
		-k "$(TEST)" \
		--device-serial=$(DEVICE_SERIAL) \
		--artemis-mode=$(ARTEMIS_MODE) \
		--report-dir=$(REPORT_DIR)

debug: ## Executa testes em modo debug (sem -x, com -s)
	@echo "$(GREEN)🐛 Modo debug...$(NC)"
	$(PYTEST) -v -s --tb=long \
		--device-serial=$(DEVICE_SERIAL) \
		--artemis-mode=$(ARTEMIS_MODE) \
		--report-dir=$(REPORT_DIR)

# =========================================================================
# CI/CD HELPERS
# =========================================================================
ci-test: ## Executa suite para CI (sem interação, com relatórios)
	@echo "$(GREEN)🤖 Modo CI...$(NC)"
	$(PYTEST) $(PYTEST_OPTS) \
		--device-serial=$(DEVICE_SERIAL) \
		--artemis-mode=pro \
		--verification-level=checkpoints \
		--report-dir=$(REPORT_DIR) \
		--alluredir=$(REPORT_DIR)/allure \
		--html=$(REPORT_DIR)/report.html \
		--self-contained-html \
		--junitxml=$(REPORT_DIR)/junit.xml \
		-n $(PARALLEL)

ci-lint: ## Executa lint para CI
	ruff check . --output-format=github

ci-format-check: ## Verifica formatação para CI
	ruff format --check .

# =========================================================================
# EXPLORAÇÃO ARTEMIS
# =========================================================================
explore-login: ## Explora tela de login com ARTEMIS
	@echo "$(GREEN)🔍 Explorando tela de login...$(NC)"
	@python -m artemis explore --device $(DEVICE_SERIAL) --app com.example.bankingapp --screen login

explore-home: ## Explora tela home com ARTEMIS
	@echo "$(GREEN)🔍 Explorando tela home...$(NC)"
	@python -m artemis explore --device $(DEVICE_SERIAL) --app com.example.bankingapp --screen home

# =========================================================================
# VARIÁVEIS ÚTEIS PARA OVERRIDE
# =========================================================================
# make test DEVICE_SERIAL=emulator-5554
# make test-flash ARTEMIS_MODE=flash PARALLEL=2
# make test-pro ARTEMIS_VERIFICATION=strict
# make test-allure REPORT_DIR=../reports