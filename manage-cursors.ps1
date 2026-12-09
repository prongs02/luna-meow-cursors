<#
.SYNOPSIS
Install or restore the Luna Meow cursor scheme for the current Windows user.
.DESCRIPTION
Copies bundled CUR files to LOCALAPPDATA, saves the existing scheme, and
refreshes system cursors. No network access, administrator rights or service.
The installed script retains the original Luna.ps1 name for V3 upgrades.
#>
param([ValidateSet('Install','Restore')][string]$Action = 'Install')
$ErrorActionPreference = 'Stop'
$changed = $false
$root = Join-Path $env:LOCALAPPDATA 'LunaCursorPack'
$assets = Join-Path $root 'cursors'
$backup = Join-Path $root 'previous-settings.json'
$installedScript = Join-Path $root 'Luna.ps1'
$scheme = 'Luna Meow - 17 cursors'
$cursorPath = 'Control Panel\Cursors'
$schemePath = 'Control Panel\Cursors\Schemes'
$map = [ordered]@{
    Arrow='normal_select.cur'; Help='help_select.cur'; AppStarting='working_in_background.cur'; Wait='busy.cur';
    Crosshair='precision_select.cur'; IBeam='text_select.cur'; NWPen='handwriting.cur'; No='unavailable.cur';
    SizeNS='vertical_resize.cur'; SizeWE='horizontal_resize.cur'; SizeNWSE='diagonal_resize_nwse.cur';
    SizeNESW='diagonal_resize_nesw.cur'; SizeAll='move.cur'; UpArrow='alternate_select.cur';
    Hand='link_select.cur'; Pin='location_select.cur'; Person='person_select.cur'
}
function Test-Cursor([string]$Path) {
    if (!(Test-Path -LiteralPath $Path -PathType Leaf)) { return $false }
    $file = Get-Item -LiteralPath $Path
    if ($file.Length -lt 22 -or $file.Length -gt 4194304) { return $false }
    $bytes = [IO.File]::ReadAllBytes($Path)
    if ([BitConverter]::ToUInt16($bytes,0) -ne 0 -or [BitConverter]::ToUInt16($bytes,2) -ne 2) { return $false }
    $count = [BitConverter]::ToUInt16($bytes,4)
    if ($count -lt 1 -or $count -gt 128 -or (6+16*$count) -gt $bytes.Length) { return $false }
    for ($i=0; $i -lt $count; $i++) {
        $n = 6+16*$i
        $size = [long][BitConverter]::ToUInt32($bytes,$n+8)
        $offset = [long][BitConverter]::ToUInt32($bytes,$n+12)
        if ($size -lt 1 -or $offset -lt (6+16*$count) -or ($offset+$size) -gt $bytes.Length) { return $false }
    }
    return $true
}
function Save-Value($Key,[string]$Name) {
    if ($null -eq $Key -or $Key.GetValueNames() -notcontains $Name) {
        return @{Name=$Name; Exists=$false}
    }
    return @{Name=$Name; Exists=$true; Kind=$Key.GetValueKind($Name).ToString(); Value=$Key.GetValue($Name,$null,[Microsoft.Win32.RegistryValueOptions]::DoNotExpandEnvironmentNames)}
}
function Restore-Value($Key,$Item) {
    if (!$Item.Exists) { $Key.DeleteValue([string]$Item.Name,$false); return }
    $kind = [Microsoft.Win32.RegistryValueKind]([Enum]::Parse([Microsoft.Win32.RegistryValueKind],[string]$Item.Kind))
    $value = switch ($Item.Kind) {
        'DWord' { [int]$Item.Value }
        'QWord' { [long]$Item.Value }
        'MultiString' { ,([string[]]$Item.Value) }
        'Binary' { ,([byte[]]$Item.Value) }
        default { [string]$Item.Value }
    }
    $Key.SetValue([string]$Item.Name,$value,$kind)
}
function Refresh-Cursors {
    if (-not ('LunaCursorRefresh' -as [type])) {
        Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class LunaCursorRefresh {
    [DllImport("user32.dll", EntryPoint="SystemParametersInfoW", SetLastError=true)]
    [return: MarshalAs(UnmanagedType.Bool)]
    public static extern bool Apply(uint action, uint param, IntPtr data, uint flags);
}
"@
    }
    if (![LunaCursorRefresh]::Apply(0x57,0,[IntPtr]::Zero,2)) { throw 'Windows could not refresh the cursors. Sign out and sign in again.' }
}
function Restore-Settings {
    if (!(Test-Path -LiteralPath $backup -PathType Leaf)) { throw 'No saved previous settings (already restored or not yet installed). Run main.cpl to choose a Windows default scheme.' }
    $data = Get-Content -LiteralPath $backup -Raw -Encoding UTF8 | ConvertFrom-Json
    $key = [Microsoft.Win32.Registry]::CurrentUser.CreateSubKey($cursorPath)
    $schemes = [Microsoft.Win32.Registry]::CurrentUser.CreateSubKey($schemePath)
    try {
        foreach ($item in $data.Cursor) { Restore-Value $key $item }
        Restore-Value $schemes $data.Scheme
    } finally { $key.Dispose(); $schemes.Dispose() }
    Refresh-Cursors
    Remove-Item -LiteralPath $backup -Force
}
function Get-CursorAssets {
    $source = Join-Path $PSScriptRoot 'cursors'
    foreach ($name in $map.Values) {
        if (!(Test-Cursor (Join-Path $source $name))) { throw ('Missing or invalid local cursor: '+$name) }
    }
    New-Item -ItemType Directory -Path $assets -Force | Out-Null
    if ([IO.Path]::GetFullPath($source) -ne [IO.Path]::GetFullPath($assets)) {
        foreach ($name in $map.Values) {
            Copy-Item -LiteralPath (Join-Path $source $name) -Destination (Join-Path $assets $name) -Force
        }
    }
}
function Make-Shortcuts {
    $desktop = [Environment]::GetFolderPath('DesktopDirectory')
    if ([string]::IsNullOrWhiteSpace($desktop) -or !(Test-Path -LiteralPath $desktop)) { throw 'Desktop folder unavailable.' }
    $shell = New-Object -ComObject WScript.Shell
    $names = @{Install='开启露娜喵鼠标'; Restore='恢复露娜安装前鼠标'}
    foreach ($mode in @('Install','Restore')) {
        $link = $shell.CreateShortcut((Join-Path $desktop ($names[$mode]+'.lnk')))
        $link.TargetPath = Join-Path $PSHOME 'powershell.exe'
        $link.Arguments = '-NoProfile -ExecutionPolicy Bypass -File "'+$installedScript+'" -Action '+$mode
        $link.WorkingDirectory = $root
        $link.IconLocation = (Join-Path $env:SystemRoot 'System32\main.cpl')+',0'
        $link.Save()
    }
}
try {
    if ($Action -eq 'Restore') {
        Restore-Settings
        Write-Host 'Restored the cursor settings saved before installation.' -ForegroundColor Green
    } else {
        Get-CursorAssets
        if ([IO.Path]::GetFullPath($PSCommandPath) -ne [IO.Path]::GetFullPath($installedScript)) { Copy-Item -LiteralPath $PSCommandPath -Destination $installedScript -Force }
        $key = [Microsoft.Win32.Registry]::CurrentUser.CreateSubKey($cursorPath)
        $schemes = [Microsoft.Win32.Registry]::CurrentUser.CreateSubKey($schemePath)
        try {
            if (!(Test-Path -LiteralPath $backup -PathType Leaf)) {
                $old = @(
                    foreach ($name in (@('','Scheme Source')+@($map.Keys))) { Save-Value $key $name }
                )
                @{Cursor=$old; Scheme=(Save-Value $schemes $scheme)} | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath ($backup+'.tmp') -Encoding UTF8
                Move-Item -LiteralPath ($backup+'.tmp') -Destination $backup -Force
            }
            $changed = $true
            $paths = @($map.Values | ForEach-Object { Join-Path $assets $_ })
            $schemes.SetValue($scheme,($paths -join ','),[Microsoft.Win32.RegistryValueKind]::String)
            $key.SetValue('',$scheme,[Microsoft.Win32.RegistryValueKind]::String)
            $key.SetValue('Scheme Source',1,[Microsoft.Win32.RegistryValueKind]::DWord)
            foreach ($role in $map.Keys) { $key.SetValue($role,(Join-Path $assets $map[$role]),[Microsoft.Win32.RegistryValueKind]::String) }
        } finally { $key.Dispose(); $schemes.Dispose() }
        Refresh-Cursors
        Write-Host 'Luna Meow cursor theme installed (17 roles).' -ForegroundColor Green
        try { Make-Shortcuts; Write-Host 'Desktop shortcuts created.' } catch { Write-Warning ('Could not create shortcuts: '+$_.Exception.Message) }
    }
} catch {
    Write-Host ('Error: '+$_.Exception.Message) -ForegroundColor Red
    if ($Action -eq 'Install' -and $changed -and (Test-Path -LiteralPath $backup)) {
        try { Restore-Settings; Write-Host 'Rolled back to your previous mouse settings.' } catch { Write-Warning ('Automatic rollback failed: '+$_.Exception.Message) }
    }
    if (Test-Path -LiteralPath $backup) { Write-Host 'Your backup is available. Run Restore.cmd or the restore shortcut to revert.' }
    exit 1
}
