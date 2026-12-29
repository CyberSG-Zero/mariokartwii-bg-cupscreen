# Crea el entorno de Python (.venv) y, con -Grabadora, la copia aislada del juego que graba las pistas.
param([string]$Raiz = (Join-Path $env:APPDATA 'CT-MKWII'), [switch]$Grabadora)
. (Join-Path $PSScriptRoot '..\archivos\comun.ps1')
$Repo = Split-Path $PSScriptRoot
$HashGrabadora = '3ed469a3167a9f921b96d6c8e06c301021b44b982036da6c8a8f99d619bc5e87'

function Initialize-Python {
    $py = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
    $listo = Join-Path $PSScriptRoot '.venv\listo'
    if (Test-Path -LiteralPath $listo) { return }
    $base = $null
    foreach ($c in @('py', '-3'), @('python')) {
        if (-not (Get-Command $c[0] -ErrorAction SilentlyContinue)) { continue }
        $a = @($c | Select-Object -Skip 1) + @('-c', "import sys; print(sys.executable if sys.version_info >= (3, 10) and sys.maxsize > 2**32 else '')")
        $ErrorActionPreference = 'SilentlyContinue'; $r = & $c[0] @a 2>$null; $ErrorActionPreference = 'Stop'
        if ($r) { $base = "$r".Trim(); break }
    }
    if (-not $base) { throw (T 'Falta Python 3.10 o posterior de 64 bits. Instálalo desde https://www.python.org/downloads/ y vuelve a intentarlo.' 'Python 3.10 or later (64-bit) is required. Install it from https://www.python.org/downloads/ and try again.') }
    Write-Host (T 'Preparando Python (solo la primera vez)...' 'Setting up Python (first time only)...')
    & $base -m venv (Join-Path $PSScriptRoot '.venv'); if ($LASTEXITCODE) { throw 'venv' }
    & $py -m pip install --quiet --disable-pip-version-check -r (Join-Path $PSScriptRoot 'requirements.txt'); if ($LASTEXITCODE) { throw (T 'No se han podido descargar los componentes de Python. Comprueba la conexión.' 'The Python components could not be downloaded. Check your connection.') }
    $null = New-Item -ItemType File -Path $listo
}

function Copy-Carpeta([string]$De, [string]$A) {
    $null = robocopy $De $A /E /MT:16 /XJ /R:1 /W:1 /NFL /NDL /NJH /NJS /NP
    if ($LASTEXITCODE -ge 8) { throw "robocopy $De ($LASTEXITCODE)" }
}

# Copia portátil: tiene su propio código, ajustes y partida. Los archivos grandes del juego se comparten con enlaces,
# así que la instalación normal no se modifica nunca.
function Initialize-Grabadora {
    $pul = Join-Path $PSScriptRoot 'Code.pul.6.14.3-grabadora'
    if ((Get-Sha $pul) -ne $HashGrabadora) { throw (T 'La descarga está dañada.' 'The download is damaged.') }
    $i = Get-Instalacion $Raiz
    Assert-Version $i
    $g = Join-Path $Repo 'grabadora'; $gi = Join-Path $g 'Recomp\Install'; $gr = Join-Path $g 'RetroRewind\RetroRewind6'
    $marca = Join-Path $g 'listo.txt'
    if ((Test-Path -LiteralPath $marca) -and (Get-Content -LiteralPath $marca -Raw).Trim() -eq $i.WiiCompiled -and (Get-Compilado $gi) -eq $HashGrabadora) { return }

    Assert-Cerrado
    $libre = (New-Object IO.DriveInfo ([IO.Path]::GetPathRoot($Repo))).AvailableFreeSpace / 1GB
    if ($libre -lt 10) { throw (T 'Hacen falta al menos 10 GB libres para preparar la grabadora.' 'At least 10 GB of free space are needed to set up the recorder.') }
    Write-Host (T 'Preparando la grabadora: una copia aparte del juego (unos 2,5 GB)...' 'Setting up the recorder: a separate copy of the game (about 2.5 GB)...')
    if (Test-Path -LiteralPath $marca) { Remove-Item -LiteralPath $marca }
    $null = New-Item -ItemType Directory -Force -Path $gi, "$g\Recomp\UserData", "$gr\Binaries", "$gr\Patches", "$g\RetroRewind\riivolution\save"
    foreach ($d in 'BuildWorkspace', 'Toolkit', 'RetroRewind', 'Base', 'licenses') { if (Test-Path -LiteralPath "$($i.Install)\$d") { Copy-Carpeta "$($i.Install)\$d" "$gi\$d" } }
    Copy-Item -Path "$($i.Install)\*.json", $i.Setup -Destination $gi -Force
    [IO.File]::WriteAllText("$g\Recomp\portable.txt", 'WiiCompiled portable installation.')
    if (Test-Path -LiteralPath "$($i.Raiz)\Recomp\UserData\NAND") { Copy-Carpeta "$($i.Raiz)\Recomp\UserData\NAND" "$g\Recomp\UserData\NAND" }
    if (-not (Test-Path -LiteralPath "$gi\GameAssets")) { $null = New-Item -ItemType Junction -Path "$gi\GameAssets" -Target "$($i.Install)\GameAssets" }
    foreach ($d in Get-ChildItem -LiteralPath $i.RR -Directory | Where-Object { $_.Name -notin 'Binaries', 'Patches' }) {
        if (-not (Test-Path -LiteralPath "$gr\$($d.Name)")) { $null = New-Item -ItemType Junction -Path "$gr\$($d.Name)" -Target $d.FullName }
    }
    Copy-Item -Path "$($i.RR)\Binaries\*" -Destination "$gr\Binaries" -Force
    Copy-Item -LiteralPath (Join-Path $i.RR 'version.txt') -Destination $gr -Force
    Copy-Item -LiteralPath $pul -Destination "$gr\Binaries\Code.pul" -Force
    $rutaRR = $gr.Replace('\', '\\')
    [IO.File]::WriteAllText("$g\Recomp\UserData\Config.toml", @"
[paths]
dvd_root = "../Install/GameAssets/DATA"
retro_rewind_root = "$rutaRR"

[video]
window_width = 1280
window_height = 720
resolution_multiplier = 3
display_mode = "windowed"
frame_interpolation_fps = 0
show_fps = false
skip_unready_pipelines = false

[audio]
muted = true
"@)
    Invoke-Recompilar $gi $gr
    [IO.File]::WriteAllText($marca, "$($i.WiiCompiled)")
}

try {
    Initialize-Python
    if ($Grabadora) { Initialize-Grabadora }
    exit 0
} catch { Write-Host "`nERROR: $($_.Exception.Message)" -ForegroundColor Red; exit 1 }
