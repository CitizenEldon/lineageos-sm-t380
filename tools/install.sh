#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
case "$(uname -s)" in
    Linux|Darwin) ;;
    *) echo 'STOP: This installer requires Linux or macOS. On Windows use tools/install.ps1.'; exit 1 ;;
esac
if ! python3 -I -c 'import sys; sys.exit(sys.version_info < (3, 8))' </dev/null >/dev/null 2>&1; then
    echo 'STOP: A working Python 3.8 or later is required. Ask the owner to install it and try again.'
    exit 1
fi
exec python3 -I "$(dirname "$0")/agent_installer.py" "$@"
