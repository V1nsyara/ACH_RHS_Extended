# Собрать PSD атласа M1129 в Photoshop из слоёв m1129_textures.py.
# pwsh make_psd.ps1 <папка PNG слоёв> <выход.psd> <папка проверочных PNG>
param([Parameter(Mandatory)][string]$Layers, [Parameter(Mandatory)][string]$Psd, [Parameter(Mandatory)][string]$Check)
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force (Split-Path -Parent $Psd), $Check | Out-Null
$fwd = { param($p) [IO.Path]::GetFullPath($p).Replace('\', '/') }
$lib = Get-Content (Join-Path $PSScriptRoot 'm1129_psd.jsx') -Raw -Encoding utf8
$call = "`nbuildPsd('$(& $fwd $Layers)', '$(& $fwd $Psd)', '$(& $fwd $Check)');`n"
$jsx = Join-Path ([IO.Path]::GetTempPath()) 'ach_m1129_psd.jsx'
Set-Content -LiteralPath $jsx -Value ($lib + $call) -Encoding utf8BOM
$ps = New-Object -ComObject Photoshop.Application
$ps.DoJavaScriptFile($jsx)
Remove-Item -LiteralPath $jsx
