param([string]$Raiz = (Join-Path $env:APPDATA 'CT-MKWII'), [switch]$SinClips, [switch]$Aceptar)
. (Join-Path $PSScriptRoot 'comun.ps1')
try {
    Write-Host "== Track Previews - Retro Rewind $Version ==" -ForegroundColor Cyan
    Test-Paquete
    $i = Get-Instalacion $Raiz
    Assert-Cerrado
    Assert-Version $i

    # El código oficial no se distribuye con el mod: se guarda el de cada instalación para poder volver atrás.
    $hash = Get-Sha $i.CodePul
    if ($hash -eq $HashOficial) {
        $null = New-Item -ItemType Directory -Force -Path (Split-Path $i.Oficial)
        Copy-Item -LiteralPath $i.CodePul -Destination $i.Oficial -Force
        if ((Get-Sha $i.Oficial) -ne $HashOficial) { throw (T 'No he podido guardar la copia del Code.pul oficial.' 'Could not back up the official Code.pul.') }
    } elseif ($hash -ne $HashPropio) {
        throw (T "Tu Code.pul no es el oficial de la $Version (quizá otro mod lo ha cambiado). Reinstala Retro Rewind desde WheelWizard y vuelve a intentarlo. No he cambiado nada." `
                 "Your Code.pul is not the official one for $Version (another mod may have changed it). Reinstall Retro Rewind from WheelWizard and try again. Nothing was changed.")
    }

    if (-not $Aceptar) {
        Write-Host (T "`nEste mod es SOLO PARA JUGAR OFFLINE. No incluye el anti-trampas de Retro Rewind:`nsi juegas online con él instalado podrías acabar baneado.`nPara volver a jugar online, ejecuta antes Desinstalar.bat.`n" `
                      "`nThis mod is for OFFLINE PLAY ONLY. It does not include Retro Rewind's anti-cheat:`nplaying online with it installed could get you banned.`nTo play online again, run Desinstalar.bat (uninstall) first.`n") -ForegroundColor Yellow
        if ((Read-Host (T 'Escribe OFFLINE para continuar' 'Type OFFLINE to continue')).Trim() -ne 'OFFLINE') { Write-Host (T 'Cancelado. No he cambiado nada.' 'Cancelled. Nothing was changed.'); exit 0 }
    }

    Write-Host (T 'Preparando el mod...' 'Preparing the mod...')
    $null = New-Item -ItemType Directory -Force -Path $i.Mod
    Add-Type -Path (Join-Path $PSScriptRoot 'Fondo.cs')
    foreach ($menu in 'MenuSingle', 'MenuMulti') { [Fondo]::Crear((Join-Path $i.RR "UI\$menu.szs"), (Join-Path $i.Mod "bg.brlyt.$menu")) }
    $ini = Join-Path $i.Mod "$NombreMod.ini"
    if (-not (Test-Path -LiteralPath $ini)) {
        $max = 0
        Get-ChildItem -Path (Join-Path $i.Raiz 'Mods\*\*.ini') | ForEach-Object {
            foreach ($l in Get-Content -LiteralPath $_.FullName) { if ($l -match '^\s*Priority\s*=\s*(\d+)') { $max = [Math]::Max($max, [int]$Matches[1]) } }
        }
        [IO.File]::WriteAllText($ini, "[Mod]`r`nName = $NombreMod`r`nAuthor = CyberSG`r`nModID = -1`r`nIsEnabled = True`r`nPriority = $($max + 1)`r`n")
    }

    $thp = Join-Path $i.Juego 'files\thp\course\cup_select.thp'
    if ($SinClips) { }
    elseif (Test-Path -LiteralPath $thp) {
        Write-Host (T 'Extrayendo los clips de las 32 pistas originales de tu copia del juego...' 'Extracting the clips of the 32 original tracks from your copy of the game...')
        try {
            Add-Type -Path (Join-Path $PSScriptRoot 'Clips.cs') -ReferencedAssemblies System.Drawing
            $n = [Clips]::Extract($thp, $i.Mod); Write-Host (T "  $n clips nuevos." "  $n new clips.")
        } catch { Write-Host "  $($_.Exception.InnerException.Message) $($_.Exception.Message)`n  $(T 'El mod funciona igual, sin esos videos.' 'The mod still works, without those videos.')" -ForegroundColor Yellow }
    } else { Write-Host (T 'No encuentro cup_select.thp: se instala sin los clips originales.' 'cup_select.thp was not found: installing without the original clips.') -ForegroundColor Yellow }

    if ($hash -eq $HashPropio -and (Get-Compilado $i.Install) -eq $HashPropio) { Write-Host (T 'El código ya estaba instalado y compilado.' 'The code was already installed and compiled.') }
    else { Set-CodePul $i $Propio }

    Write-Host (T "`nInstalado. Abre el juego desde WheelWizard, con el mod `"$NombreMod`" activado." "`nInstalled. Start the game from WheelWizard with the `"$NombreMod`" mod enabled.") -ForegroundColor Green
    Write-Host (T 'NO JUEGUES ONLINE con este mod: ejecuta antes Desinstalar.bat.' 'DO NOT PLAY ONLINE with this mod: run Desinstalar.bat first.') -ForegroundColor Yellow
    exit 0
} catch { Write-Host "`nERROR: $($_.Exception.Message)" -ForegroundColor Red; exit 1 }
