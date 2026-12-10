# allinea-plugin.ps1 - copia in plugins\<nome>\ i plugin del marketplace skill-dlg
# dai repository d'origine elencati in strumenti\origini.json, poi scrive plugins\SHA256SUMS.txt.
#
# Per ogni plugin prende la cartella indicata (path) alla testa del ramo predefinito del
# repository (url): solo i file tracciati da git, byte per byte, senza conversione dei fine riga.
# La cartella plugins\<nome>\ viene svuotata e riscritta. Non tocca i repository d'origine.
#
# Uso (dalla radice del repository skill-marketplace):
#   pwsh -File strumenti\allinea-plugin.ps1                 # tutti i plugin
#   pwsh -File strumenti\allinea-plugin.ps1 -Solo rea,grilling
# Richiede git con accesso ai repository privati (credenziale salvata o gh auth setup-git).

param(
  [string[]]$Solo = @(),
  [string]$Cache = (Join-Path ([IO.Path]::GetTempPath()) 'skill-dlg-origini')
)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$radice = Split-Path -Parent $PSScriptRoot
$origini = Get-Content -Raw -Encoding UTF8 (Join-Path $PSScriptRoot 'origini.json') | ConvertFrom-Json
$plugins = Join-Path $radice 'plugins'
New-Item -ItemType Directory -Force $plugins | Out-Null
New-Item -ItemType Directory -Force $Cache | Out-Null

function Invoke-Git([string[]]$a) {
  $out = & git -c core.autocrlf=false -c core.quotepath=false @a 2>&1
  if ($LASTEXITCODE) { throw "git $($a -join ' '): $out" }
  $out
}

# Legge i blob con un solo processo "git cat-file --batch" e li scrive su disco.
function Write-Blobs([string]$repo, $voci) {
  $psi = New-Object Diagnostics.ProcessStartInfo 'git'
  $psi.Arguments = "-C `"$repo`" cat-file --batch"
  $psi.UseShellExecute = $false; $psi.RedirectStandardInput = $true; $psi.RedirectStandardOutput = $true
  $p = [Diagnostics.Process]::Start($psi)
  $in = $p.StandardInput; $out = $p.StandardOutput.BaseStream
  foreach ($v in $voci) {
    $in.Write($v.sha + "`n"); $in.Flush()
    $h = New-Object Collections.Generic.List[byte]
    while (($c = $out.ReadByte()) -ne 10) { if ($c -lt 0) { throw 'cat-file interrotto' }; $h.Add([byte]$c) }
    $size = [long](([Text.Encoding]::ASCII.GetString($h.ToArray())) -split ' ')[2]
    $buf = New-Object byte[] $size; $letti = 0
    while ($letti -lt $size) { $n = $out.Read($buf, $letti, $size - $letti); if ($n -le 0) { throw 'cat-file interrotto' }; $letti += $n }
    [void]$out.ReadByte()
    New-Item -ItemType Directory -Force (Split-Path -Parent $v.dest) | Out-Null
    [IO.File]::WriteAllBytes($v.dest, $buf)
  }
  $in.Close(); $p.WaitForExit()
}

$nomi = @($origini.PSObject.Properties.Name)
if ($Solo.Count) { $nomi = @($nomi | Where-Object { $Solo -contains $_ }) }
foreach ($nome in $nomi) {
  $o = $origini.$nome
  $repo = Join-Path $Cache $nome
  if (Test-Path (Join-Path $repo 'HEAD')) {
    Invoke-Git @('-C', $repo, 'fetch', '-q', '--prune', 'origin', '+refs/heads/*:refs/heads/*') | Out-Null
    # ramo predefinito letto dal remoto (in un clone bare non ci sono refs/remotes/origin/*)
    $ramo = (@(Invoke-Git @('-C', $repo, 'ls-remote', '--symref', 'origin', 'HEAD')) |
      Select-String '^ref: refs/heads/(\S+)\s+HEAD').Matches[0].Groups[1].Value
    Invoke-Git @('-C', $repo, 'symbolic-ref', 'HEAD', "refs/heads/$ramo") | Out-Null
  } else {
    Invoke-Git @('clone', '-q', '--bare', $o.url, $repo) | Out-Null
  }
  $commit = (Invoke-Git @('-C', $repo, 'rev-parse', 'HEAD')).Trim()
  $path = $o.path.TrimEnd('/')
  $righe = Invoke-Git @('-C', $repo, 'ls-tree', '-r', '--full-tree', 'HEAD', '--', $path)
  $dest = Join-Path $plugins $nome
  if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
  New-Item -ItemType Directory -Force $dest | Out-Null
  $voci = @()
  foreach ($r in @($righe)) {
    if (-not $r) { continue }
    $meta, $file = $r -split "`t", 2
    $modo, $tipo, $sha = $meta -split ' '
    if ($tipo -ne 'blob') { Write-Warning "${nome}: salto $tipo $file"; continue }
    if ($modo -eq '120000') { Write-Warning "${nome}: $file e' un collegamento simbolico, copiato come file" }
    $rel = $file.Substring($path.Length + 1)
    $voci += [pscustomobject]@{ sha = $sha; dest = (Join-Path $dest ($rel -replace '/', '\')) }
  }
  Write-Blobs $repo $voci
  "{0,-40} {1} file  {2}" -f $nome, $voci.Count, $commit.Substring(0, 7)
}

# SHA256SUMS di tutti i plugin, percorsi relativi a plugins\ con barre normali, ordinati.
$somme = Get-ChildItem -LiteralPath $plugins -Recurse -File -Force |
  Where-Object { $_.FullName -ne (Join-Path $plugins 'SHA256SUMS.txt') -and $_.FullName -ne (Join-Path $plugins '.gitattributes') } |
  ForEach-Object { '{0}  {1}' -f (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLower(), ($_.FullName.Substring($plugins.Length + 1) -replace '\\', '/') } |
  Sort-Object { $_.Substring(66) } -Culture ([Globalization.CultureInfo]::InvariantCulture)
[IO.File]::WriteAllText((Join-Path $plugins 'SHA256SUMS.txt'), (($somme -join "`n") + "`n"), (New-Object Text.UTF8Encoding($false)))
"SHA256SUMS.txt: $(@($somme).Count) file"
