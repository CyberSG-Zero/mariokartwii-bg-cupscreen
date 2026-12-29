param([string]$Raiz = (Join-Path $env:APPDATA 'CT-MKWII'))
. (Join-Path $PSScriptRoot 'comun.ps1')
try {
    Write-Host "== $(T 'Quitar Track Previews' 'Uninstall Track Previews') ==" -ForegroundColor Cyan
    $i = Get-Instalacion $Raiz
    Assert-Cerrado

    # Primero el código: es lo que importa para poder jugar online.
    if ((Get-Sha $i.CodePul) -eq $HashPropio) {
        $sirve = $i.Version -eq $Version -and (Test-Path -LiteralPath $i.Oficial) -and (Get-Sha $i.Oficial) -eq $HashOficial
        if (-not $sirve) { throw (T 'No encuentro la copia del Code.pul oficial. Reinstala Retro Rewind desde WheelWizard antes de jugar online. No he cambiado nada.' `
                                    'The backup of the official Code.pul was not found. Reinstall Retro Rewind from WheelWizard before playing online. Nothing was changed.') }
        Set-CodePul $i $i.Oficial
        Write-Host (T 'Code.pul oficial restaurado.' 'Official Code.pul restored.')
    } else { Write-Host (T 'El Code.pul instalado no es el de este mod: no lo toco.' 'The installed Code.pul is not from this mod: leaving it alone.') }

    # Los videos y fotos se guardan aparte por si alguno es tuyo.
    if (Test-Path -LiteralPath $i.Mod) {
        $guardado = Join-Path $i.Raiz ('backups\Track Previews ' + (Get-Date -Format 'yyyy-MM-dd HHmmss'))
        $null = New-Item -ItemType Directory -Force -Path (Split-Path $guardado)
        Move-Item -LiteralPath $i.Mod -Destination $guardado
        Write-Host (T "Mod retirado de WheelWizard. Sus videos y fotos están en:`n  $guardado`n  Puedes borrar esa carpeta si no los quieres." `
                      "Mod removed from WheelWizard. Its videos and pictures are in:`n  $guardado`n  You can delete that folder if you do not want them.")
    }
    if (Test-Path -LiteralPath $i.Patches) {
        Get-ChildItem -LiteralPath $i.Patches -File | Where-Object { $_.Name -match $ArchivosMod } | Remove-Item
    }
    Write-Host (T "`nDesinstalado." "`nUninstalled.") -ForegroundColor Green
    exit 0
} catch { Write-Host "`nERROR: $($_.Exception.Message)" -ForegroundColor Red; exit 1 }
