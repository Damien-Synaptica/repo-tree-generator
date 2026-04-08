.PHONY: install dev test lint batch variant update compress check clean

# Installation
install:
	pip install -r requirements.txt

dev:
	pip install -e ".[dev,notebooks]"

# Pipeline commands
batch:
	python3 scripts/run_batch.py $(ARGS)

variant:
	python3 scripts/run_variant.py $(ARGS)

update:
	python3 scripts/update_databases.py $(ARGS)

compress:
	python3 scripts/compress_outputs.py

rebuild-indexes:
	python3 scripts/rebuild_indexes.py

build-gene-list:
	@echo "WARNING: scripts/build_gene_list.py does not exist"

check:
	python3 -m synaptica.cli.main check

# Testing
test:
	pytest tests/ -v

test-unit:
	pytest tests/unit/ -v

test-integration:
	pytest tests/integration/ -v

# Code quality
lint:
	ruff check src/ tests/ scripts/

format:
	ruff format src/ tests/ scripts/

typecheck:
	mypy src/synaptica/

# Docker
docker-build:
	docker build -f docker/Dockerfile -t synaptica-reportgeneration .

docker-up:
	docker compose -f docker/docker-compose.yml up -d

docker-down:
	docker compose -f docker/docker-compose.yml down

# Cleanup
clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/ dist/ .pytest_cache/ .mypy_cache/ htmlcov/ .ruff_cache/
