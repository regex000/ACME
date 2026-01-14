.PHONY: help build up down down-volume logs shell validate summary clean restart status

# Variables
CONTAINER_NAME := acme-jersey-recognition
IMAGE_NAME := acme-jersey-recognition:latest
COMPOSE_FILE := docker-compose.yml
PROJECT_DIR := $(shell pwd)

# Colors
RED := \033[0;31m
GREEN := \033[0;32m
YELLOW := \033[1;33m
BLUE := \033[0;34m
NC := \033[0m

# Default target
.DEFAULT_GOAL := help

##@ Help
help: ## Display this help message
	@echo "$(BLUE)================================$(NC)"
	@echo "$(BLUE)ACME Jersey Number Recognition$(NC)"
	@echo "$(BLUE)================================$(NC)"
	@echo ""
	@echo "$(YELLOW)Usage:$(NC)"
	@echo "  make [target]"
	@echo ""
	@echo "$(YELLOW)Targets:$(NC)"
	@awk 'BEGIN {FS = ":.*##"; printf "\n"} /^[a-zA-Z_-]+:.*?##/ { printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2 } /^##@/ { printf "\n$(YELLOW)%s$(NC)\n", substr($$0, 5) }' $(MAKEFILE_LIST)
	@echo ""
	@echo "$(YELLOW)Examples:$(NC)"
	@echo "  make build          # Build Docker image"
	@echo "  make up             # Start containers"
	@echo "  make down           # Stop containers"
	@echo "  make down-volume    # Stop and remove everything"
	@echo "  make logs           # View container logs"
	@echo "  make shell          # Open interactive shell"
	@echo ""

##@ Docker Build
build: ## Build Docker image
	@echo "$(BLUE)Building Docker image...$(NC)"
	@docker build -t $(IMAGE_NAME) -f Dockerfile .
	@echo "$(GREEN)✓ Docker image built successfully$(NC)"

rebuild: clean build ## Clean and rebuild Docker image
	@echo "$(GREEN)✓ Rebuild completed$(NC)"

##@ Docker Compose
up: ## Start containers with docker-compose
	@echo "$(BLUE)Starting containers...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) up -d
	@echo "$(GREEN)✓ Containers started$(NC)"
	@make status

up-build: ## Build and start containers
	@echo "$(BLUE)Building and starting containers...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) up -d --build
	@echo "$(GREEN)✓ Containers built and started$(NC)"
	@make status

down: ## Stop containers (keep volumes)
	@echo "$(BLUE)Stopping containers...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) down
	@echo "$(GREEN)✓ Containers stopped$(NC)"

down-volume: ## Stop containers and remove all volumes, images, and data
	@echo "$(RED)WARNING: This will remove all containers, volumes, images, and data!$(NC)"
	@echo "$(YELLOW)Press Ctrl+C to cancel, or wait 5 seconds to continue...$(NC)"
	@sleep 5
	@echo "$(BLUE)Stopping containers...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) down -v
	@echo "$(BLUE)Removing Docker image...$(NC)"
	@docker rmi $(IMAGE_NAME) 2>/dev/null || true
	@echo "$(BLUE)Removing dangling images...$(NC)"
	@docker image prune -f
	@echo "$(BLUE)Removing unused volumes...$(NC)"
	@docker volume prune -f
	@echo "$(BLUE)Removing stopped containers...$(NC)"
	@docker container prune -f
	@echo "$(GREEN)✓ Full cleanup completed$(NC)"

##@ Container Management
logs: ## View container logs in real-time
	@docker-compose -f $(COMPOSE_FILE) logs -f

logs-tail: ## View last 100 lines of logs
	@docker-compose -f $(COMPOSE_FILE) logs --tail=100

shell: ## Open interactive shell in container
	@echo "$(BLUE)Opening interactive shell...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) exec $(CONTAINER_NAME) /bin/bash

ps: ## List running containers
	@docker-compose -f $(COMPOSE_FILE) ps

status: ## Show container status and resource usage
	@echo "$(BLUE)Container Status:$(NC)"
	@docker-compose -f $(COMPOSE_FILE) ps
	@echo ""
	@echo "$(BLUE)Resource Usage:$(NC)"
	@docker stats --no-stream $(CONTAINER_NAME) 2>/dev/null || echo "$(YELLOW)Container not running$(NC)"

restart: ## Restart containers
	@echo "$(BLUE)Restarting containers...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) restart
	@echo "$(GREEN)✓ Containers restarted$(NC)"
	@make status

##@ Validation & Analysis
validate: ## Validate architecture inside container
	@echo "$(BLUE)Validating architecture...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) exec $(CONTAINER_NAME) python scripts/validate.py

summary: ## Generate model summary inside container
	@echo "$(BLUE)Generating model summary...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) exec $(CONTAINER_NAME) python scripts/generate_weights_summary.py

##@ Cleanup
clean: ## Remove stopped containers and dangling images
	@echo "$(BLUE)Cleaning up Docker resources...$(NC)"
	@docker container prune -f
	@docker image prune -f
	@echo "$(GREEN)✓ Cleanup completed$(NC)"

clean-all: ## Remove all containers, images, and volumes (except data)
	@echo "$(RED)WARNING: This will remove all Docker resources!$(NC)"
	@echo "$(YELLOW)Press Ctrl+C to cancel, or wait 5 seconds to continue...$(NC)"
	@sleep 5
	@echo "$(BLUE)Stopping all containers...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) down
	@echo "$(BLUE)Removing Docker image...$(NC)"
	@docker rmi $(IMAGE_NAME) 2>/dev/null || true
	@echo "$(BLUE)Removing all stopped containers...$(NC)"
	@docker container prune -af
	@echo "$(BLUE)Removing all dangling images...$(NC)"
	@docker image prune -af
	@echo "$(BLUE)Removing all unused volumes...$(NC)"
	@docker volume prune -af
	@echo "$(GREEN)✓ Full cleanup completed$(NC)"

prune: ## Prune all unused Docker resources
	@echo "$(BLUE)Pruning Docker system...$(NC)"
	@docker system prune -af
	@echo "$(GREEN)✓ System pruned$(NC)"

##@ Development
dev: up logs ## Start containers and view logs

test-build: ## Test Docker build without caching
	@echo "$(BLUE)Testing Docker build (no cache)...$(NC)"
	@docker build --no-cache -t $(IMAGE_NAME) -f Dockerfile .
	@echo "$(GREEN)✓ Build test completed$(NC)"

inspect: ## Inspect Docker image
	@echo "$(BLUE)Inspecting Docker image...$(NC)"
	@docker inspect $(IMAGE_NAME)

inspect-container: ## Inspect running container
	@echo "$(BLUE)Inspecting container...$(NC)"
	@docker inspect $$(docker-compose -f $(COMPOSE_FILE) ps -q $(CONTAINER_NAME))

##@ Information
info: ## Display system information
	@echo "$(BLUE)================================$(NC)"
	@echo "$(BLUE)System Information$(NC)"
	@echo "$(BLUE)================================$(NC)"
	@echo ""
	@echo "$(YELLOW)Docker:$(NC)"
	@docker --version
	@echo ""
	@echo "$(YELLOW)Docker Compose:$(NC)"
	@docker-compose --version
	@echo ""
	@echo "$(YELLOW)Image:$(NC)"
	@docker images $(IMAGE_NAME) --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}" || echo "$(YELLOW)Image not found$(NC)"
	@echo ""
	@echo "$(YELLOW)Containers:$(NC)"
	@docker ps -a --filter "name=$(CONTAINER_NAME)" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" || echo "$(YELLOW)No containers found$(NC)"
	@echo ""

version: ## Show version information
	@echo "$(BLUE)ACME Jersey Number Recognition - Docker Setup$(NC)"
	@echo "$(YELLOW)Docker Version:$(NC) $$(docker --version)"
	@echo "$(YELLOW)Docker Compose Version:$(NC) $$(docker-compose --version)"
	@echo "$(YELLOW)Image Name:$(NC) $(IMAGE_NAME)"
	@echo "$(YELLOW)Container Name:$(NC) $(CONTAINER_NAME)"

##@ Documentation
docs: ## Open Docker guide
	@echo "$(BLUE)Opening Docker guide...$(NC)"
	@cat DOCKER_GUIDE.md | less

readme: ## Open README
	@echo "$(BLUE)Opening README...$(NC)"
	@cat README.md | less

##@ Advanced
shell-root: ## Open shell as root user
	@echo "$(BLUE)Opening shell as root...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) exec -u root $(CONTAINER_NAME) /bin/bash

exec: ## Execute custom command (usage: make exec CMD="python app.py")
	@docker-compose -f $(COMPOSE_FILE) exec $(CONTAINER_NAME) $(CMD)

run-script: ## Run custom script (usage: make run-script SCRIPT="scripts/validate.py")
	@docker-compose -f $(COMPOSE_FILE) exec $(CONTAINER_NAME) python $(SCRIPT)

##@ Monitoring
watch: ## Watch container stats in real-time
	@watch -n 1 'docker stats --no-stream $(CONTAINER_NAME)'

cpu-usage: ## Show CPU usage
	@docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}" $(CONTAINER_NAME)

memory-usage: ## Show memory usage
	@docker stats --no-stream --format "table {{.Container}}\t{{.MemUsage}}" $(CONTAINER_NAME)

##@ Troubleshooting
check-docker: ## Check if Docker is running
	@echo "$(BLUE)Checking Docker...$(NC)"
	@docker info > /dev/null 2>&1 && echo "$(GREEN)✓ Docker is running$(NC)" || echo "$(RED)✗ Docker is not running$(NC)"

check-compose: ## Check if Docker Compose is installed
	@echo "$(BLUE)Checking Docker Compose...$(NC)"
	@docker-compose --version > /dev/null 2>&1 && echo "$(GREEN)✓ Docker Compose is installed$(NC)" || echo "$(RED)✗ Docker Compose is not installed$(NC)"

check-image: ## Check if Docker image exists
	@echo "$(BLUE)Checking Docker image...$(NC)"
	@docker images $(IMAGE_NAME) --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}" | grep -q $(IMAGE_NAME) && echo "$(GREEN)✓ Image exists$(NC)" || echo "$(RED)✗ Image not found$(NC)"

check-container: ## Check if container is running
	@echo "$(BLUE)Checking container...$(NC)"
	@docker ps --filter "name=$(CONTAINER_NAME)" --format "table {{.Names}}\t{{.Status}}" | grep -q $(CONTAINER_NAME) && echo "$(GREEN)✓ Container is running$(NC)" || echo "$(RED)✗ Container is not running$(NC)"

check-all: check-docker check-compose check-image check-container ## Check all prerequisites

diagnose: ## Run full diagnostic
	@echo "$(BLUE)================================$(NC)"
	@echo "$(BLUE)Running Diagnostics$(NC)"
	@echo "$(BLUE)================================$(NC)"
	@echo ""
	@make check-all
	@echo ""
	@echo "$(BLUE)Docker Images:$(NC)"
	@docker images | head -5
	@echo ""
	@echo "$(BLUE)Docker Containers:$(NC)"
	@docker ps -a | head -5
	@echo ""
	@echo "$(BLUE)Docker Volumes:$(NC)"
	@docker volume ls | head -5
	@echo ""
	@echo "$(BLUE)Docker Networks:$(NC)"
	@docker network ls | head -5
	@echo ""

##@ Quick Commands
start: up ## Alias for 'up'
stop: down ## Alias for 'down'
remove: down-volume ## Alias for 'down-volume'
