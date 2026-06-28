.PHONY: install run test clean lint

install:
	pip install -r requirements.txt

run:
	python app.py

test:
	pytest tests/ -v

clean:
	rm -f database/memory.db
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache
	rm -rf logs/app.log

lint:
	python -m py_compile app.py
	python -m py_compile utils/config.py
	python -m py_compile utils/helpers.py
	python -m py_compile graph/workflow.py
	@echo "All files compile successfully."
