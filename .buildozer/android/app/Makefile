.PHONY: install run debug clean lint

UV = uv

install:
	$(UV) sync

run:
	$(UV) run python -m src.pacman

debug:
	$(UV) run python -m pdb -m src.pacman

clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	find . -type d \( -name ".mypy_cache" -o -name ".pytest_cache" -o -name ".ruff_cache" \) -prune -exec rm -rf {} +
	rm -rf build dist src/*.egg-info

lint:
	$(UV) run flake8 .
	$(UV) run mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs