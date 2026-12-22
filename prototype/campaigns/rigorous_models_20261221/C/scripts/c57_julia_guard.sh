#!/bin/sh
# JULIA_BIN launcher. Forward the unmodified kernel, project and arguments.
exec "$AUTOTQFT_PYTHON" -B "$C57_SCRIPT_DIR/c57_julia_guard.py" "$@"
