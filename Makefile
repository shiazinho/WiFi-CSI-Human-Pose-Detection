.PHONY: install test lint verify rust-test help

install:
	python -m pip install -e ".[dev]"

test:
	python -m pytest v2/tests -q

lint:
	ruff check v2/src v2/tests

verify: test
	python -m wifi_csi_v2 --version

rust-test:
	cargo test --workspace --manifest-path rust-port/wifi-densepose-rs/Cargo.toml

help:
	@echo "v2 targets: install, test, lint, verify"
	@echo "legacy/experimental target: rust-test"
