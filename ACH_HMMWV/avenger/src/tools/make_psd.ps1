# Собрать PSD атласа Avenger в Photoshop из слоёв textures.py.
# pwsh make_psd.ps1 <папка PNG слоёв> <выход.psd> <папка проверочных PNG> [настройки buildPsd в JSON]
param([Parameter(Mandatory)][string]$Layers, [Parameter(Mandatory)][string]$Psd, [Parameter(Mandatory)][string]$Check, [string]$Options = '{}')
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force (Split-Path -Parent $Psd), $Check | Out-Null
$fwd = { param($p) [IO.Path]::GetFullPath($p).Replace('\', '/') }
$lib = Get-Content (Join-Path $PSScriptRoot 'psd.jsx') -Raw -Encoding utf8
$call = "`nbuildPsd('$(& $fwd $Layers)', '$(& $fwd $Psd)', '$(& $fwd $Check)', $Options);`n"
$jsx = Join-Path ([IO.Path]::GetTempPath()) 'ach_hmmwv_av_psd.jsx'
Set-Content -LiteralPath $jsx -Value ($lib + $call) -Encoding utf8BOM
$ps = New-Object -ComObject Photoshop.Application
$ps.DoJavaScriptFile($jsx)
Remove-Item -LiteralPath $jsx
