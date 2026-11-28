# SPDX-License-Identifier: Apache-2.0
#requires -Version 5.1
param([ValidateSet('04E8','18D1')][string]$VendorId = '04E8')
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)

try {
    $present = @(Get-PnpDevice -PresentOnly | Where-Object { $_.InstanceId -like "USB\VID_${VendorId}&*" })
    $prefix = '^USB\\VID_' + $VendorId + '&PID_([0-9A-F]{4})'
    $devices = @(foreach ($device in $present) {
        $id = $device.InstanceId
        if ($id -match ($prefix + '&[^\\]+\\[^\\]+$')) {
            # Both MI interfaces and vendor-specific functions descend from the physical device.
            $physical = '^USB\\VID_' + $VendorId + '&PID_' + $Matches[1] + '\\[^\\]+$'
            $parent = $id
            $seen = @{}
            do {
                $seen[$parent] = $true
                $parent = (Get-PnpDeviceProperty -InstanceId $parent -KeyName DEVPKEY_Device_Parent).Data
                if (!$parent -or $seen.ContainsKey($parent) -or $parent -notin $present.InstanceId) {
                    throw 'Cannot identify the physical parent of a USB function. Disconnect other devices.'
                }
            } until ($parent -match $physical)
            continue
        }
        if ($id -notmatch ($prefix + '\\([^\\]+)$')) {
            throw 'Unrecognized USB identity. Disconnect other devices.'
        }
        $product = [Convert]::ToInt32($Matches[1], 16)
        $serial = $Matches[2]
        if ($serial -match '^[0-9A-F]+&[0-9A-F]+&[0-9A-F]+&[0-9A-F]+$') {
            # Windows assigned a connection-specific instance ID. The device has no USB serial.
            $serial = ''
        } elseif ($serial -notmatch '^[A-Z0-9._-]+$') {
            throw 'Unrecognized USB identity. Disconnect other devices.'
        }
        $locations = @( (Get-PnpDeviceProperty -InstanceId $id -KeyName DEVPKEY_Device_LocationPaths).Data |
            Where-Object { $_ -match '#USB\([0-9]+\)$' } )
        if ($locations.Count -lt 1) { throw 'Cannot identify the physical USB port.' }
        [PSCustomObject]@{
            product = $product
            serial = $serial
            port = ($locations | Sort-Object -Unique) -join '|'
            driver = $device.Service
        }
    })
    [Console]::WriteLine((ConvertTo-Json -InputObject $devices -Compress))
} catch {
    [Console]::Error.WriteLine($_.Exception.Message)
    exit 1
}
