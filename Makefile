.PHONY: test examples all

# Run all tests (installs dev deps including pytest if needed)
test:
	pip install -e ".[dev]" --break-system-packages && python -m pytest -v

# Transpile and run all example Python files
examples:
	@for f in Examples/*.py; do \
		echo "--- $$f ---"; \
		python -m py2js "$$f" -o /tmp/py2js_out.js && node /tmp/py2js_out.js || exit 1; \
	done

# Run tests then examples
all: test examples