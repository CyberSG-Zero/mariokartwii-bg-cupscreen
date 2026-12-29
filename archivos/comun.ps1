$ErrorActionPreference = 'Stop'
$Version = '6.14.3'
$HashOficial = '3a0549ddd042f7004c188d6a1c9919f2ed02a89832bf146d13910f544a0924ba'
$HashPropio  = '0bd540847b53699dfe5f53390da7af1a928860edb5b1eb7bcdcf4b8e80c2ed43'
$Propio = Join-Path $PSScriptRoot 'Code.pul.6.14.3-trackpreviews'
$NombreMod = 'Track Previews'
$ArchivosMod = '^(tv_[0-9a-f]{3}\.bin|tp_[0-9a-f]{3}\.tpl|bg\.brlyt\.(MenuSingle|MenuMulti))$'
$Espanol = (Get-UICulture).TwoLetterISOLanguageName -eq 'es'

# Mensajes en español o en inglés, según el idioma de Windows.
function T([string]$Es, [string]$En) { if ($Espanol) { $Es } else { $En } }

function Get-Sha([string]$Ruta) { (Get-FileHash -LiteralPath $Ruta -Algorithm SHA256).Hash.ToLowerInvariant() }

function Test-Paquete {
    if (-not (Test-Path -LiteralPath $Propio) -or (Get-Sha $Propio) -ne $HashPropio) {
        throw (T 'La descarga está incompleta o dañada. Descomprime el .zip entero en una carpeta y vuelve a intentarlo.' `
                 'The download is incomplete or damaged. Extract the whole .zip into a folder and try again.')
    }
}

# Localiza WheelWizard, WiiCompiled y Retro Rewind.
function Get-Instalacion([string]$Raiz) {
    $estado = Join-Path $Raiz 'Recomp\Install\install-state.json'
    if (-not (Test-Path -LiteralPath $estado)) {
        throw (T "No encuentro WiiCompiled en $Raiz.`nInstala WheelWizard, activa WiiCompiled, instala Retro Rewind y abre el juego una vez." `
                 "WiiCompiled was not found in $Raiz.`nInstall WheelWizard, enable WiiCompiled, install Retro Rewind and start the game once.")
    }
    $json = Get-Content -LiteralPath $estado -Raw -Encoding UTF8 | ConvertFrom-Json
    $rr = $json.RetroRewindRoot
    if (-not $rr) { $rr = Join-Path $Raiz 'RetroRewind\RetroRewind6' }
    $dir = Join-Path $Raiz 'Recomp\Install'
    $r = [pscustomobject]@{
        Raiz = $Raiz; Install = $dir; RR = $rr; WiiCompiled = $json.ProductVersion
        CodePul = Join-Path $rr 'Binaries\Code.pul'
        Patches = Join-Path $rr 'Patches'
        Setup = Join-Path $dir 'WiiCompiled-Setup.exe'
        Juego = Join-Path $dir 'GameAssets\DATA'
        Mod = Join-Path $Raiz "Mods\$NombreMod"
        Oficial = Join-Path $Raiz "backups\Code.pul.$Version-oficial"
        Version = ''
    }
    foreach ($f in $r.CodePul, $r.Setup) {
        if (-not (Test-Path -LiteralPath $f)) { throw (T "Falta $f. Repara la instalación desde WheelWizard." "$f is missing. Repair the installation from WheelWizard.") }
    }
    $v = Join-Path $rr 'version.txt'
    if (Test-Path -LiteralPath $v) { $r.Version = (Get-Content -LiteralPath $v -Raw).Trim() }
    $r
}

function Assert-Version($I) {
    if ($I.Version -ne $Version) {
        throw (T "Tienes Retro Rewind $($I.Version) y este mod es solo para la $Version. No he cambiado nada." `
                 "You have Retro Rewind $($I.Version) and this mod only supports $Version. Nothing was changed.")
    }
    $boot = Join-Path $I.Juego 'sys\boot.bin'
    if (Test-Path -LiteralPath $boot) {
        $b = New-Object byte[] 6; $f = [IO.File]::OpenRead($boot); try { $null = $f.Read($b, 0, 6) } finally { $f.Close() }
        $id = [Text.Encoding]::ASCII.GetString($b)
        if ($id -ne 'RMCE01') {
            throw (T "Tu juego es $id y este mod solo está probado con la versión USA (RMCE01). No he cambiado nada." `
                     "Your game is $id and this mod is only tested with the USA version (RMCE01). Nothing was changed.")
        }
    }
}

function Assert-Cerrado {
    $p = Get-Process | Where-Object { $_.Name -match '^(RetroRewind|WiiCompiled|WiiCompiled-Setup|WheelWizard.*)$' }
    if ($p) { $n = ($p.Name | Sort-Object -Unique) -join ', '; throw (T "Cierra antes: $n." "Close this first: $n.") }
}

function Invoke-Recompilar([string]$Install, [string]$RR) {
    Write-Host (T 'Recompilando el juego. Tarda alrededor de un minuto; en equipos lentos, más...' 'Recompiling the game. This takes about a minute, longer on slow PCs...')
    $log = Join-Path $env:TEMP 'TrackPreviews-recompilar.log'
    $ErrorActionPreference = 'Continue'   # el instalador de WiiCompiled escribe su progreso por stderr
    & (Join-Path $Install 'WiiCompiled-Setup.exe') --repair-products --install-dir $Install --retro-dir $RR --download-retro-wfc-payload --progress-json *> $log
    $codigo = $LASTEXITCODE
    $ErrorActionPreference = 'Stop'
    $compilado = Get-Compilado $Install
    if ($codigo -ne 0 -or $compilado -ne (Get-Sha (Join-Path $RR 'Binaries\Code.pul'))) {
        throw (T "La recompilación ha fallado (código $codigo). Detalles en $log" "Recompiling failed (code $codigo). Details in $log")
    }
}

function Get-Compilado([string]$Install) {
    $huella = Join-Path $Install 'RetroRewind\build-fingerprint.json'
    if (Test-Path -LiteralPath $huella) { (Get-Content -LiteralPath $huella -Raw | ConvertFrom-Json).CodePulSha256 } else { '' }
}

# Cambia Code.pul y recompila. Si algo falla, deja el anterior.
function Set-CodePul($I, [string]$Origen) {
    $anterior = "$($I.CodePul).anterior"
    Copy-Item -LiteralPath $I.CodePul -Destination $anterior -Force
    try {
        Copy-Item -LiteralPath $Origen -Destination $I.CodePul -Force
        Invoke-Recompilar $I.Install $I.RR
        Remove-Item -LiteralPath $anterior
    } catch {
        Copy-Item -LiteralPath $anterior -Destination $I.CodePul -Force
        Remove-Item -LiteralPath $anterior
        Write-Host (T 'Se ha recuperado el Code.pul anterior. Abre el juego desde WheelWizard para que lo repare.' `
                      'The previous Code.pul was put back. Start the game from WheelWizard so it repairs itself.') -ForegroundColor Yellow
        throw
    }
}
