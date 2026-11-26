PYTHON ?= python3

.PHONY: test test-foundations test-video verify clean

test-foundations:
	$(PYTHON) -W error scripts/verify_all.py

test-video:
	cd math-video-engine && PYTHONPATH=src $(PYTHON) -m pytest -W error -v

test: test-foundations

verify:
	$(PYTHON) -W error scripts/verify_all.py --with-video-engine

clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -prune -exec rm -rf {} +
