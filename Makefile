.PHONY: setup run test check clean

setup:
	python -m venv .venv
	.venv/bin/python -m pip install -r requirements-dev.txt
	cp -n .env.example .env || true

run:
	SMARTTEMP_DEMO=1 .venv/bin/python app.py

test:
	.venv/bin/python -m pytest -q

check:
	.venv/bin/python -m compileall -q app.py wsgi.py smarttemp tests tools
	.venv/bin/python -m pytest -q

clean:
	rm -rf .pytest_cache __pycache__ smarttemp/__pycache__ tests/__pycache__
