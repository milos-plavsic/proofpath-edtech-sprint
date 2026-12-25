.PHONY: install install-dev install-browser run test coverage smoke live-smoke browser-smoke clean

install:
	python -m pip install -r requirements.txt

install-dev:
	python -m pip install -r requirements-dev.txt

install-browser:
	python -m pip install -r requirements-browser.txt
	python -m playwright install chromium

run:
	python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

test:
	python -m pytest -q

coverage:
	python -m pytest -q --cov=app --cov-report=term-missing

smoke:
	python scripts/smoke_test.py
	python scripts/live_smoke_test.py

live-smoke:
	python scripts/live_smoke_test.py

browser-smoke:
	python scripts/browser_smoke_test.py

clean:
	rm -f data/proofpath.sqlite3 data/proofpath.sqlite3-shm data/proofpath.sqlite3-wal
