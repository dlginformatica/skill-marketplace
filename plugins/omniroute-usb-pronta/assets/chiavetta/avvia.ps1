# Avvio di Claude Code dalla chiavetta (Windows). Si usa con AVVIA.bat. Solo caratteri ASCII: PowerShell 5.1 legge il file come ANSI.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
function Errore($t) { Write-Host "ERRORE: $t" -ForegroundColor Red; exit 1 }
$qui = $PSScriptRoot
$conf = Join-Path $qui 'dati/avvio.conf'
if (-not (Test-Path -LiteralPath $conf)) { Errore 'manca dati\avvio.conf: ripeti la preparazione della chiavetta.' }
$v = @{ USO = ''; INDIRIZZO = ''; MODELLO = ''; CONTESTO = '128000' }
foreach ($r in Get-Content -LiteralPath $conf) { if ($r -match '^(USO|INDIRIZZO|MODELLO|CONTESTO)=(.*)$') { $v[$Matches[1]] = $Matches[2].Trim() } }

$arch = 'x64'
if ($env:PROCESSOR_ARCHITECTURE -eq 'ARM64' -or $env:PROCESSOR_ARCHITEW6432 -eq 'ARM64') { $arch = 'arm64' }
$claude = Join-Path $qui "programmi/win32-$arch/claude.exe"
if (-not (Test-Path -LiteralPath $claude)) { Errore "la chiavetta non contiene Claude Code per Windows $arch." }

$env:CLAUDE_CONFIG_DIR = Join-Path $qui 'dati/claude'
$env:DISABLE_AUTOUPDATER = '1'
$env:CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC = '1'
New-Item -ItemType Directory -Force -Path $env:CLAUDE_CONFIG_DIR | Out-Null
# le credenziali del computer ospite non devono essere usate
foreach ($n in 'ANTHROPIC_API_KEY','ANTHROPIC_AUTH_TOKEN','ANTHROPIC_BASE_URL','ANTHROPIC_MODEL','CLAUDE_CODE_OAUTH_TOKEN') { Remove-Item "Env:$n" -ErrorAction SilentlyContinue }

$cartella = Join-Path $qui 'lavoro'
$resto = @($args)
if ($resto.Count -gt 0 -and (Test-Path -LiteralPath $resto[0] -PathType Container)) {
    $cartella = (Resolve-Path -LiteralPath $resto[0]).ProviderPath
    $resto = @($resto | Select-Object -Skip 1)
}

$chiave = ''
if ($v.USO -ne 'account') {
    $f = Join-Path $qui 'dati/chiave.txt'
    if (Test-Path -LiteralPath $f) { $chiave = [string](Get-Content -LiteralPath $f -TotalCount 1) }
    else {
        $s = Read-Host 'Chiave (non viene mostrata ne salvata)' -AsSecureString
        $chiave = (New-Object System.Net.NetworkCredential('', $s)).Password
    }
    $chiave = $chiave -replace '\s', ''
    if (-not $chiave) { Errore 'chiave mancante.' }
}
switch ($v.USO) {
    'account' { }
    'anthropic' { $env:ANTHROPIC_API_KEY = $chiave }
    { $_ -in 'omniroute', 'altro' } {
        $env:ANTHROPIC_BASE_URL = $v.INDIRIZZO
        $env:ANTHROPIC_AUTH_TOKEN = $chiave
        $env:CLAUDE_CODE_MAX_CONTEXT_TOKENS = $v.CONTESTO
        foreach ($m in 'OPUS', 'SONNET', 'HAIKU') { Set-Item "Env:ANTHROPIC_DEFAULT_${m}_MODEL" $v.MODELLO }
        try { Invoke-WebRequest -UseBasicParsing -TimeoutSec 10 -Uri ($v.INDIRIZZO + '/v1/models') -Headers @{ Authorization = "Bearer $chiave" } | Out-Null }
        catch {
            $codice = 0
            if ($_.Exception.Response) { $codice = [int]$_.Exception.Response.StatusCode }
            if ($codice -in 401, 403) { Errore "chiave rifiutata da $($v.INDIRIZZO)." }
            if ($codice -eq 0) { Errore "nessuna risposta da $($v.INDIRIZZO). Se usi OmniRoute, avvialo su questo computer." }
        }
    }
    default { Errore "USO non previsto in dati\avvio.conf: $($v.USO)" }
}
if ($v.MODELLO) { $env:ANTHROPIC_MODEL = $v.MODELLO }
Write-Host ((@("Claude Code dalla chiavetta", "uso: $($v.USO)", $v.INDIRIZZO, $v.MODELLO, "cartella: $cartella") | Where-Object { $_ }) -join ' | ')
Set-Location -LiteralPath $cartella
& $claude @resto
exit $LASTEXITCODE
