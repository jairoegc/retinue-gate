.PHONY: test test-python test-plugin

test: test-python test-plugin

test-python:
	python3 -m pytest -q -p no:cacheprovider tests

# Fails loudly without bun: a silent skip once hid the plugin's tests.
test-plugin:
	@command -v bun >/dev/null || { echo "bun is not on the PATH"; exit 1; }
	cd gate/opencode && bun test .
