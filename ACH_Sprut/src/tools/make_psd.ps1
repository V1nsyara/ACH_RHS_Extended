# Собрать PSD атласа и краски башни в Photoshop из слоёв sprut_textures.py и turret_clean.py.
# pwsh make_psd.ps1 <PNG донора> <папка слоёв> <папка выхода PSD> <папка проверочных PNG>
param([Parameter(Mandatory)][string]$Rhs, [Parameter(Mandatory)][string]$Layers, [Parameter(Mandatory)][string]$Out, [Parameter(Mandatory)][string]$Check)
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force $Out, $Check | Out-Null
$fwd = { param($p) [IO.Path]::GetFullPath($p).Replace('\', '/') }
$r = & $fwd $Rhs; $l = & $fwd $Layers; $o = & $fwd $Out; $c = & $fwd $Check
$lib = Get-Content (Join-Path $PSScriptRoot 'sprut_psd.jsx') -Raw -Encoding utf8
$ps = New-Object -ComObject Photoshop.Application
foreach ($call in @("buildAtlas('$l', '$o/ach_sprut.psd', '$c');",
        "buildTurret('$r/sprut_turret_co.png', '$l/sprut_turret_patch.png', '$o/ach_sprut_turret.psd', '$c');")) {
    $jsx = Join-Path ([IO.Path]::GetTempPath()) 'ach_sprut_psd.jsx'
    Set-Content -LiteralPath $jsx -Value ($lib + "`n" + $call + "`n") -Encoding utf8BOM
    $ps.DoJavaScriptFile($jsx)
    Remove-Item -LiteralPath $jsx
}
Get-ChildItem $Out -Filter *.psd | ForEach-Object { '{0}  {1:N0} МБ' -f $_.Name, ($_.Length / 1MB) }
