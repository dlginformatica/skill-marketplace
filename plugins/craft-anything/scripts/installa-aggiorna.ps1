# installa-aggiorna.ps1 - skill craft-anything per Cowork, versione 2.1 (2026-12-04)
# Classificazione: USO INTERNO
#
# Installa craft-anything-cli.exe su Windows se manca e lo aggiorna se e' superato, senza domande.
# Idempotente: se la versione installata coincide con l'ultimo rilascio stabile non fa nulla.
# Usa l'archivio portatile del rilascio, verificato con SHA256SUMS.txt. Non richiede privilegi
# di amministratore, non esegue installatori MSI, non modifica PATH ne' il registro di sistema.
#
# Uso (Windows PowerShell 5.1 o PowerShell 7):
#   powershell -ExecutionPolicy Bypass -File scripts\installa-aggiorna.ps1
#   powershell -ExecutionPolicy Bypass -File scripts\installa-aggiorna.ps1 -Controlla
#   powershell -ExecutionPolicy Bypass -File scripts\installa-aggiorna.ps1 -Versione 0.6.1
#   powershell -ExecutionPolicy Bypass -File scripts\installa-aggiorna.ps1 -Forza
#   powershell -ExecutionPolicy Bypass -File scripts\installa-aggiorna.ps1 -Prefisso D:\Strumenti\craft-anything
#
# Cartella predefinita: %LOCALAPPDATA%\Programs\craft-anything
#   versioni\<versione>\      contenuto dell'archivio portatile
#   craft-anything-cli.cmd    avviatore stabile che punta alla versione attiva
#   installazione.txt         registro dell'ultima installazione
#
# Il file portable.txt dell'archivio viene rimosso dalla copia installata: in sua presenza il
# programma terrebbe impostazioni e motori nella cartella della singola versione, e ogni
# aggiornamento li farebbe perdere. Senza quel file usa %APPDATA%\craft-anything.
#
# Codici di uscita: 0 presente e aggiornato; 10 (solo -Controlla) aggiornamento disponibile;
# 11 (solo -Controlla) non installato; 12 (solo -Controlla) ultima versione non determinabile,
# programma presente; 20 ultima versione non determinabile e programma assente;
# 21 installazione fallita; 2 errore d'uso.

[CmdletBinding()]
param(
    [switch]$Controlla,
    [switch]$Forza,
    [string]$Versione = '',
    [string]$Prefisso = ''
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
try { [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12 } catch { }

$BaseRilasci = if ($env:CRAFT_ANYTHING_RELEASE_BASE) { $env:CRAFT_ANYTHING_RELEASE_BASE } else { 'https://github.com/storytold/craft-anything/releases/download' }
$UrlUltimo = 'https://github.com/storytold/craft-anything/releases/latest'
$UrlRepo = if ($env:CRAFT_ANYTHING_REPO_URL) { $env:CRAFT_ANYTHING_REPO_URL } else { 'https://github.com/storytold/craft-anything.git' }
if (-not $Prefisso) {
    $Prefisso = if ($env:CRAFT_ANYTHING_PREFIX) { $env:CRAFT_ANYTHING_PREFIX } else { Join-Path $env:LOCALAPPDATA 'Programs\craft-anything' }
}
$Versione = $Versione.TrimStart('v')
if ($Versione -and ($Versione -notmatch '^\d+\.\d+\.\d+$')) {
    Write-Output 'errore: -Versione richiede un numero nella forma N.N.N'
    exit 2
}
$Avviatore = Join-Path $Prefisso 'craft-anything-cli.cmd'

function Leggi-Versione([string]$Programma) {
    try {
        $riga = & $Programma --version 2>$null | Select-Object -First 1
        if ("$riga" -match '(\d+\.\d+\.\d+)') { return $Matches[1] }
    } catch { }
    return ''
}

function Trova-Programma {
    if (Test-Path $Avviatore) { return $Avviatore }
    $c = Get-Command craft-anything-cli -ErrorAction SilentlyContinue
    if ($c) { return $c.Source }
    foreach ($p in @(
            (Join-Path $env:ProgramFiles 'Craft Anything\craft-anything-cli.exe'),
            (Join-Path $env:LOCALAPPDATA 'Programs\Craft Anything\craft-anything-cli.exe'))) {
        if ($p -and (Test-Path $p)) { return $p }
    }
    return ''
}

function Ultima-Versione {
    try {
        $r = Invoke-WebRequest -Uri $UrlUltimo -UseBasicParsing -MaximumRedirection 5 -TimeoutSec 30
        $finale = $r.BaseResponse.ResponseUri
        if (-not $finale) { $finale = $r.BaseResponse.RequestMessage.RequestUri }
        if ("$finale" -match '/tag/v(\d+\.\d+\.\d+)$') { return $Matches[1] }
    } catch { }
    if (Get-Command git -ErrorAction SilentlyContinue) {
        try {
            $tutte = & git ls-remote --tags --refs $UrlRepo 'v*' 2>$null |
                ForEach-Object { if ($_ -match 'refs/tags/v(\d+\.\d+\.\d+)$') { [version]$Matches[1] } }
            if ($tutte) { return ($tutte | Sort-Object | Select-Object -Last 1).ToString() }
        } catch { }
    }
    return ''
}

Write-Output '== craft-anything: installazione e aggiornamento (Windows) =='
$arch = if ($env:PROCESSOR_ARCHITECTURE -eq 'ARM64') { 'arm64' } elseif ([Environment]::Is64BitOperatingSystem) { 'x64' } else { 'x86' }
Write-Output "sistema: Windows $arch"

$programma = Trova-Programma
$installata = ''
if ($programma) {
    $installata = Leggi-Versione $programma
    Write-Output "installato: $programma (versione $(if ($installata) { $installata } else { 'non leggibile' }))"
} else {
    Write-Output 'installato: no'
}

if ($Versione) {
    $bersaglio = $Versione
    Write-Output "versione richiesta: $bersaglio"
} else {
    $bersaglio = Ultima-Versione
    if ($bersaglio) { Write-Output "ultimo rilascio stabile: $bersaglio" }
    else { Write-Output 'ultimo rilascio stabile: non determinabile (rete o strumenti assenti)' }
}

if (-not $bersaglio) {
    if ($installata) {
        Write-Output "esito: PRESENTE, aggiornamento non verificabile. Si prosegue con la versione $installata."
        if ($Controlla) { exit 12 } else { exit 0 }
    }
    Write-Output "esito: ASSENTE e ultima versione non determinabile. Verificare l'accesso di rete a github.com."
    if ($Controlla) { exit 11 } else { exit 20 }
}

if ($installata -and -not $Forza) {
    if ($Versione -and ($installata -eq $bersaglio)) {
        Write-Output 'esito: PRESENTE alla versione richiesta. Nessuna azione.'
        exit 0
    }
    if (-not $Versione -and ([version]$installata -ge [version]$bersaglio)) {
        Write-Output 'esito: AGGIORNATO. Nessuna azione.'
        exit 0
    }
}

if ($Controlla) {
    if (-not $installata) {
        Write-Output "esito: ASSENTE. Eseguire senza -Controlla per installare la versione $bersaglio."
        exit 11
    }
    Write-Output "esito: AGGIORNAMENTO DISPONIBILE da $installata a $bersaglio."
    exit 10
}

$file = "craft-anything-$bersaglio-windows-$arch-portable.zip"
$lavoro = Join-Path ([IO.Path]::GetTempPath()) ("craft-anything-inst-" + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path $lavoro | Out-Null
try {
    $zip = Join-Path $lavoro $file
    $somme = Join-Path $lavoro 'SHA256SUMS.txt'
    Write-Output "precompilato: scarico $file"
    Invoke-WebRequest -Uri "$BaseRilasci/v$bersaglio/$file" -OutFile $zip -UseBasicParsing -TimeoutSec 600
    Invoke-WebRequest -Uri "$BaseRilasci/v$bersaglio/SHA256SUMS.txt" -OutFile $somme -UseBasicParsing -TimeoutSec 120

    $atteso = ''
    foreach ($riga in Get-Content $somme) {
        $parti = $riga.Trim() -split '\s+', 2
        if ($parti.Count -eq 2 -and $parti[1].TrimStart('*') -eq $file) { $atteso = $parti[0].ToLower(); break }
    }
    $ottenuto = (Get-FileHash -Algorithm SHA256 -Path $zip).Hash.ToLower()
    if (-not $atteso) { throw "somma di controllo di $file assente in SHA256SUMS.txt; il pacchetto viene scartato" }
    if ($atteso -ne $ottenuto) { throw "SOMMA DI CONTROLLO DIVERSA (attesa $atteso, ottenuta $ottenuto); il pacchetto viene scartato" }
    Write-Output "precompilato: somma di controllo verificata ($ottenuto)"

    $estratto = Join-Path $lavoro 'estratto'
    Expand-Archive -Path $zip -DestinationPath $estratto -Force
    $exe = Get-ChildItem -Path $estratto -Recurse -Filter 'craft-anything-cli.exe' | Select-Object -First 1
    if (-not $exe) { throw 'craft-anything-cli.exe non presente nel pacchetto' }
    if (-not (Leggi-Versione $exe.FullName)) { throw 'il programma scaricato non si avvia su questo sistema' }

    $dest = Join-Path $Prefisso "versioni\$bersaglio"
    New-Item -ItemType Directory -Force -Path (Join-Path $Prefisso 'versioni') | Out-Null
    if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
    Copy-Item -Recurse -Path $exe.Directory.FullName -Destination $dest
    $portatile = Join-Path $dest 'portable.txt'
    if (Test-Path $portatile) { Remove-Item -Force $portatile }

    $nuovo = Join-Path $dest 'craft-anything-cli.exe'
    Set-Content -Path $Avviatore -Encoding ASCII -Value "@echo off`r`n`"$nuovo`" %*"

    @(
        "versione=$bersaglio",
        'metodo=archivio portatile',
        "programma=$nuovo",
        "avviatore=$Avviatore",
        "sha256_pacchetto=$ottenuto",
        "data_utc=$((Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ'))",
        "versione_precedente=$(if ($installata) { $installata } else { 'nessuna' })"
    ) | Set-Content -Path (Join-Path $Prefisso 'installazione.txt') -Encoding UTF8

    Write-Output "esito: INSTALLATO craft-anything-cli $(Leggi-Versione $nuovo) con archivio portatile"
    Write-Output "programma: $Avviatore"
    Write-Output "registro: $(Join-Path $Prefisso 'installazione.txt')"
    Write-Output "nota: la cartella non e' nel PATH. Richiamare il programma con il percorso completo dell'avviatore."
    exit 0
} catch {
    Write-Output "esito: INSTALLAZIONE FALLITA: $($_.Exception.Message)"
    if ($installata) { Write-Output "Resta utilizzabile la versione $installata gia' presente in $programma." }
    exit 21
} finally {
    Remove-Item -Recurse -Force $lavoro -ErrorAction SilentlyContinue
}
