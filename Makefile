.PHONY: install run debug clean lint

UV = uv
PKG = org.dawid.mazehunter

install:
	$(UV) sync

run:
	$(UV) run python -m src.pacman

build:
	buildozer android debug

r:
	buildozer android debug deploy run

ins:
	adb install -r bin/*.apk

log:
	adb logcat -c
	@PID=$$(adb shell pidof -s $(PKG) | tr -d '\r'); \
	while [ -z "$$PID" ]; do \
		sleep 0.2; \
		PID=$$(adb shell pidof -s $(PKG) | tr -d '\r'); \
	done; \
	adb logcat --pid="$$PID" python:V '*:E'

debug:
	$(UV) run python -m pdb -m src.pacman

clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	find . -type d \( -name ".mypy_cache" -o -name ".pytest_cache" -o -name ".ruff_cache" \) -prune -exec rm -rf {} +
	rm -rf build dist src/*.egg-info

lint:
	$(UV) run flake8 src
	$(UV) run mypy src --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs