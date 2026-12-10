# rea-bootstrap.ps1 - Preparazione automatica di REA sul computer Windows dell'utente.
#
# Titolo:          Script di preparazione automatica dell'ambiente REA (Windows)
# Versione:        1.2
# Data:            2026-12-07
# Autori:          Adattamento Cowork redatto con Claude per Gaetano Giarrusso
# Hash:            SHA-256 registrato in MANIFEST.md
# Classificazione: USO INTERNO
#
# Il file contiene soltanto caratteri ASCII, per essere letto correttamente anche da
# Windows PowerShell 5.1; per questo i messaggi usano l'apostrofo al posto dell'accento.
#
# Che cosa fa:
#   1. Node.js    - verifica la versione; se manca o non e' adeguata la installa con winget.
#   2. rea-agents - installa il pacchetto npm globale alla versione fissata $ReaPin
#                   (collaudata con la skill); con -Ultima segue l'ultima su npm.
#                   Gli script di installazione npm sono disattivati salvo -AllowScripts.
#   3. Diagnosi   - esegue "rea doctor --client claude_desktop --json" (sola lettura).
#   4. Con -RegisterClaudeDesktop avvia "rea setup --client claude_desktop", che mostra
#      il proprio piano e chiede l'approvazione prima di modificare la configurazione.
#
# Uso, da un terminale PowerShell ordinario NON avviato da Claude Desktop:
#   powershell -ExecutionPolicy Bypass -File rea-bootstrap.ps1 [-Check] [-RegisterClaudeDesktop] [-Ultima] [-AllowScripts]

param(
    [switch]$Check,
    [switch]$RegisterClaudeDesktop,
    [switch]$Ultima,
    [switch]$AllowScripts
)

# Versione di rea-agents collaudata con questa skill (npm latest al 2026-12-07).
$ReaPin = '7.0.0'

$ErrorActionPreference = 'Stop'

function Write-Step([string]$Text) { Write-Host "[rea-bootstrap] $Text" }

function Test-NodeVersion([string]$Version) {
    # Requisito di rea-agents 7.0.0: ^22.23.4 || ^24.22.1 || >=26.12.1, senza prerelease.
    if ($Version -notmatch '^v?(\d+)\.(\d+)\.(\d+)$') { return $false }
    $maj = [int]$Matches[1]; $min = [int]$Matches[2]; $pat = [int]$Matches[3]
    if ($maj -eq 22) { return ($min -gt 23) -or ($min -eq 23 -and $pat -ge 4) }
    if ($maj -eq 24) { return ($min -gt 22) -or ($min -eq 22 -and $pat -ge 1) }
    if ($maj -eq 26) { return ($min -gt 12) -or ($min -eq 12 -and $pat -ge 1) }
    return ($maj -gt 26)
}

function Update-SessionPath {
    $machine = [Environment]::GetEnvironmentVariable('Path', 'Machine')
    $user = [Environment]::GetEnvironmentVariable('Path', 'User')
    $env:Path = "$machine;$user"
}

function Get-NodeVersion {
    $cmd = Get-Command node -ErrorAction SilentlyContinue
    if (-not $cmd) { return '' }
    return (& node --version 2>$null | Select-Object -First 1)
}

function Get-ReaInstalledVersion {
    try {
        $json = & npm ls --global --depth=0 --json rea-agents 2>$null | Out-String
        $obj = $json | ConvertFrom-Json
        if ($obj.dependencies -and $obj.dependencies.'rea-agents') { return $obj.dependencies.'rea-agents'.version }
    } catch { }
    return ''
}

$ready = $true

# ---- 1. Node.js
$nodeVersion = Get-NodeVersion
$nodeOk = Test-NodeVersion $nodeVersion
if (-not $nodeOk) {
    if ($Check) {
        Write-Step "Node.js assente o non adeguato (trovato: '$nodeVersion')."
    } elseif (Get-Command winget -ErrorAction SilentlyContinue) {
        Write-Step "Node.js assente o non adeguato (trovato: '$nodeVersion'): installo la versione LTS con winget."
        & winget install --id OpenJS.NodeJS.LTS --exact --accept-source-agreements --accept-package-agreements
        Update-SessionPath
        $nodeVersion = Get-NodeVersion
        $nodeOk = Test-NodeVersion $nodeVersion
        if (-not $nodeOk) { Write-Step "Dopo l'installazione la versione di Node.js e' '$nodeVersion' e non soddisfa il requisito di REA." }
    } else {
        Write-Step "winget non e' disponibile: installare Node.js 24 LTS da https://nodejs.org/ e rilanciare lo script."
    }
}
if (-not $nodeOk) { $ready = $false }

# ---- 2. rea-agents
$reaVersion = ''
$reaLatest = ''
$reaTarget = ''
$reaAction = 'none'
if ($nodeOk) {
    $reaVersion = Get-ReaInstalledVersion
    try { $reaLatest = (& npm view rea-agents version 2>$null | Select-Object -Last 1) } catch { $reaLatest = '' }
    if (-not $reaLatest) { Write-Step "Registro npm non raggiungibile: impossibile conoscere l'ultima versione di rea-agents." }
    if ($Ultima) { $reaTarget = $reaLatest } else { $reaTarget = $ReaPin }
    if ((-not $Ultima) -and $reaLatest -and ($reaLatest -ne $ReaPin)) { Write-Step "Su npm c'e' la $reaLatest; la skill usa la $ReaPin collaudata (-Ultima per seguirla)." }

    if (-not $reaVersion) { $reaAction = 'install' }
    elseif ($reaTarget -and ($reaVersion -ne $reaTarget)) { $reaAction = 'update' }

    if (($reaAction -ne 'none') -and (-not $Check) -and $reaTarget) {
        Write-Step "rea-agents: $reaAction verso $reaTarget (installazione globale npm)."
        # Cartella di lavoro neutra: npm non deve leggere la configurazione di un progetto.
        Push-Location $env:TEMP
        $npmArgs = @('install', '--global', '--no-audit', '--no-fund')
        if (-not $AllowScripts) { $npmArgs += '--ignore-scripts' }
        $npmArgs += "rea-agents@$reaTarget"
        try { & npm @npmArgs } finally { Pop-Location }
        $reaVersion = Get-ReaInstalledVersion
    }
    if (-not $reaVersion) { $ready = $false }
}

# ---- 3. Diagnosi di sola lettura
$doctor = ''
if ($reaVersion -and (Get-Command rea -ErrorAction SilentlyContinue)) {
    try { $doctor = (& rea doctor --client claude_desktop --json 2>&1 | Out-String) } catch { $doctor = $_.ToString() }
}

# ---- 4. Registrazione in Claude Desktop (facoltativa, con approvazione nel piano di REA)
if ($RegisterClaudeDesktop -and (-not $Check) -and $reaVersion) {
    $running = Get-Process -Name 'claude' -ErrorAction SilentlyContinue
    if ($running) {
        Write-Step "Claude Desktop e' in esecuzione. Chiuderlo completamente (anche dall'area di notifica) e rilanciare lo script: la registrazione non viene tentata."
        $ready = $false
    } else {
        Write-Step "Avvio 'rea setup --client claude_desktop': esaminare il piano proposto e approvarlo."
        & rea setup --client claude_desktop
        Write-Step "Riavviare Claude Desktop per caricare il server MCP di REA."
    }
}

Write-Host "NODE_VERSION=$nodeVersion"
Write-Host "NODE_OK=$nodeOk"
Write-Host "REA_VERSION=$reaVersion"
Write-Host "REA_LATEST=$reaLatest"
Write-Host "REA_TARGET=$reaTarget"
Write-Host "REA_PIN=$ReaPin"
Write-Host "REA_ACTION=$reaAction"
Write-Host "READY=$ready"
if ($doctor) {
    Write-Host "--- rea doctor --client claude_desktop --json ---"
    Write-Host $doctor
}
if ($ready) { exit 0 } else { exit 2 }
