# SPDX-License-Identifier: Apache-2.0
#requires -Version 5.1
# Keep the native console attached for the separate owner command.
$ErrorActionPreference = 'Stop'
if ($env:OS -eq 'Windows_NT') {
    $launcher = Get-Command py.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($launcher) {
        $selectVersion = @('-3')
    } else {
        $launcher = Get-Command python.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        $selectVersion = @()
    }
} else {
    # The build server runs the hardware-free PowerShell rehearsal on Linux.
    $launcher = Get-Command python3 -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    $selectVersion = @()
}
if ($launcher) {
    & $launcher.Source @selectVersion -I -c 'import sys; sys.exit(sys.version_info < (3, 8))'
    if ($LASTEXITCODE -eq 0) {
        & $launcher.Source @selectVersion -I (Join-Path $PSScriptRoot 'agent_installer.py') --powershell @args
        exit $LASTEXITCODE
    }
}
Write-Output 'STOP: Install Python 3.8 or later and its Windows launcher, then reopen your terminal.'
exit 1
