# =============================================================================
# Titolo:          cli-anything-bootstrap.ps1 - risoluzione automatica delle
#                  dipendenze della skill cli-anything (Windows)
# Versione:        2.1
# Data:            2026-12-07
# Autori:          Adattamento Cowork redatto con Claude per Gaetano Giarrusso
# Hash:            SHA-256 registrato in MANIFEST.md
# Classificazione: USO INTERNO
# =============================================================================
#
# Nota di codifica: il file contiene soltanto caratteri ASCII (per questo i
# messaggi sono privi di lettere accentate), cosi' da essere letto correttamente
# anche da Windows PowerShell 5.1, che interpreta i file UTF-8 senza BOM con la
# code page di sistema.
#
# Che cosa fa
#   1. Garantisce Python >= 3.10: di sistema, oppure installato con winget,
#      oppure scaricato in una cartella privata tramite "uv" con verifica
#      della somma di controllo SHA-256.
#   2. Crea o riusa un ambiente virtuale privato e vi installa o aggiorna i
#      pacchetti Python richiesti.
#   3. Garantisce la presenza di git (con winget).
#   4. Su richiesta (-Software), installa con winget il software reale che
#      l'harness deve pilotare.
#   5. Stampa un riepilogo in righe CHIAVE=valore.
#
# Proprieta'
#   - Idempotente; non richiede privilegi di amministratore per la parte Python.
#   - winget installa Python, git e software reale senza chiedere conferma
#     (scelta dell'utente del 2026-12-04, confermata il 2026-12-07); con
#     -SenzaSistema le installazioni di sistema si saltano (REASON=needs-consent).
#   - Pacchetti Python installati entro intervalli di versione fissati.
#   - Cancella soltanto dentro la cartella privata (Safe-Remove).
#   - winget puo' mostrare una richiesta di elevazione di Windows (UAC) per gli
#     installatori che la prevedono: lo script non la aggira.
#
# Codici di uscita: 0 tutto soddisfatto; 2 errore d'uso; 3 base soddisfatta ma
# almeno un software richiesto manca; 4 dipendenze di base non soddisfatte.
#
# Uso
#   powershell -NoProfile -ExecutionPolicy Bypass -File cli-anything-bootstrap.ps1 `
#       [-Check] [-Upgrade] [-NoHub] [-SenzaSistema] [-Software nome1,nome2] [-Pip pacchetto1,pacchetto2] `
#       [-WingetId Id.Del.Pacchetto] [-Exe nome.exe] [-HomeDir cartella]
#
#   -Software   nomi noti: libreoffice blender gimp inkscape shotcut kdenlive
#               audacity obs-studio ffmpeg sox imagemagick freecad qgis krita
#               musescore godot drawio
#   -WingetId   identificativo winget per un software non compreso tra i nomi
#               noti (si applica al primo nome di -Software)
#   -Exe        nome dell'eseguibile da cercare per quel software
# =============================================================================

[CmdletBinding()]
param(
    [switch]$Check,
    [switch]$Upgrade,
    [switch]$NoHub,
    [switch]$ConsentiSistema,
    [switch]$SenzaSistema,
    [string[]]$Software = @(),
    [string[]]$Pip = @(),
    [string]$WingetId = "",
    [string]$Exe = "",
    [string]$HomeDir = ""
)

$ErrorActionPreference = "Continue"
# Predefinito: installazioni di sistema consentite; -SenzaSistema le esclude.
$ConsentiSistema = -not $SenzaSistema
# Con "powershell -File" un elenco separato da virgole arriva come unica stringa.
$Software = @($Software | ForEach-Object { $_ -split "," } | ForEach-Object { $_.Trim() } | Where-Object { $_ })
$Pip = @($Pip | ForEach-Object { $_ -split "," } | ForEach-Object { $_.Trim() } | Where-Object { $_ })
$ProgressPreference = "SilentlyContinue"
try { [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12 } catch {}

$MinMajor = 3
$MinMinor = 10
$UvPythonVersion = "3.12"
$BasePip = @("pip", "setuptools", "wheel", "click", "prompt_toolkit", "jinja2", "pytest", "defusedxml")
# Intervalli di versione (verificati su PyPI il 2026-12-07)
$PipSpec = @{
    "pip" = "pip>=24"; "setuptools" = "setuptools>=70,<90"; "wheel" = "wheel>=0.43,<1";
    "click" = "click>=8.1,<9"; "prompt_toolkit" = "prompt_toolkit>=3.0.40,<4";
    "jinja2" = "jinja2>=3.1.6,<4"; "pytest" = "pytest>=8,<10";
    "defusedxml" = "defusedxml>=0.7.1,<0.8"; "cli-anything-hub" = "cli-anything-hub>=0.4.1,<0.5"
}
function SpecOf([string]$n) { if ($PipSpec.ContainsKey($n)) { return $PipSpec[$n] } else { return $n } }
$HubPackage = "cli-anything-hub"

if (-not $HomeDir) {
    if ($env:CLI_ANYTHING_HOME) { $HomeDir = $env:CLI_ANYTHING_HOME }
    else { $HomeDir = Join-Path $env:LOCALAPPDATA "cli-anything" }
}
$VenvDir = Join-Path $HomeDir "venv"
$BinDir = Join-Path $HomeDir "bin"
$VenvPy = Join-Path $VenvDir "Scripts\python.exe"

$Summary = New-Object System.Collections.Generic.List[string]
$script:BaseFail = $false
$script:SoftFail = $false
$script:PipMode = "pip"
$script:UvBin = ""
$script:PythonSource = "none"

function Log([string]$m) { [Console]::Error.WriteLine("[bootstrap] " + $m) }
function Warn([string]$m) { [Console]::Error.WriteLine("[bootstrap] AVVISO: " + $m) }
function Add([string]$l) { $Summary.Add($l) }
function KeyOf([string]$n) { return ($n.ToUpper() -replace "[-. ]", "_") }

function Refresh-Path {
    $m = [Environment]::GetEnvironmentVariable("Path", "Machine")
    $u = [Environment]::GetEnvironmentVariable("Path", "User")
    $env:Path = (@($m, $u, $BinDir) | Where-Object { $_ }) -join ";"
}

function Test-Py([string]$exe, [string[]]$pre = @()) {
    try {
        $code = "import sys; sys.exit(0 if sys.version_info >= ($MinMajor, $MinMinor) else 1)"
        & $exe @pre -c $code 2>$null | Out-Null
        return ($LASTEXITCODE -eq 0)
    } catch { return $false }
}

function Find-SystemPython {
    # Restituisce il percorso di un interprete adeguato, oppure $null.
    $py = Get-Command py -ErrorAction SilentlyContinue
    if ($py) {
        try {
            $p = & py -3 -c "import sys; print(sys.executable)" 2>$null
            if ($LASTEXITCODE -eq 0 -and $p -and (Test-Py $p)) { return $p.Trim() }
        } catch {}
    }
    foreach ($n in @("python", "python3")) {
        $c = Get-Command $n -ErrorAction SilentlyContinue
        # Esclude l'alias dello Store di Windows, che non e' un interprete.
        if ($c -and $c.Source -and ($c.Source -notmatch "WindowsApps") -and (Test-Py $c.Source)) { return $c.Source }
    }
    $roots = @("$env:LOCALAPPDATA\Programs\Python", "$env:ProgramFiles", "${env:ProgramFiles(x86)}")
    foreach ($r in $roots) {
        if ($r -and (Test-Path $r)) {
            $found = Get-ChildItem -Path $r -Filter "Python3*" -Directory -ErrorAction SilentlyContinue |
                Sort-Object Name -Descending
            foreach ($d in $found) {
                $e = Join-Path $d.FullName "python.exe"
                if ((Test-Path $e) -and (Test-Py $e)) { return $e }
            }
        }
    }
    return $null
}

$Winget = Get-Command winget -ErrorAction SilentlyContinue

function Winget-Install([string]$id) {
    if (-not $Winget -or $Check) { return $false }
    if (-not $ConsentiSistema) { Log "installazione di sistema saltata (-SenzaSistema): $id"; return $false }
    Log "installo con winget: $id"
    & winget install --id $id --exact --silent --accept-package-agreements --accept-source-agreements --disable-interactivity 2>&1 |
        ForEach-Object { [Console]::Error.WriteLine($_) }
    $rc = $LASTEXITCODE
    Refresh-Path
    # 0 = installato; -1978335189 = gia' installato e nessun aggiornamento disponibile
    return ($rc -eq 0 -or $rc -eq -1978335189)
}

function Ensure-Uv {
    $c = Get-Command uv -ErrorAction SilentlyContinue
    if ($c) { $script:UvBin = $c.Source; return $true }
    $local = Join-Path $BinDir "uv.exe"
    if (Test-Path $local) { $script:UvBin = $local; return $true }
    if ($Check) { return $false }
    $arch = $env:PROCESSOR_ARCHITECTURE
    if ($arch -eq "ARM64") { $triple = "aarch64-pc-windows-msvc" }
    elseif ($arch -eq "AMD64") { $triple = "x86_64-pc-windows-msvc" }
    else { Warn "architettura non prevista per uv: $arch"; return $false }
    $base = "https://github.com/astral-sh/uv/releases/latest/download"
    $tmp = Join-Path ([IO.Path]::GetTempPath()) ("cli-anything-uv-" + [Guid]::NewGuid().ToString("N"))
    New-Item -ItemType Directory -Force -Path $tmp | Out-Null
    try {
        Log "scarico uv ($triple) nella cartella privata"
        $zip = Join-Path $tmp "uv.zip"
        $sum = Join-Path $tmp "uv.sha256"
        Invoke-WebRequest -UseBasicParsing -Uri "$base/uv-$triple.zip" -OutFile $zip
        Invoke-WebRequest -UseBasicParsing -Uri "$base/uv-$triple.zip.sha256" -OutFile $sum
        $want = ((Get-Content $sum -Raw).Trim() -split "\s+")[0].ToLower()
        $got = (Get-FileHash -Algorithm SHA256 -Path $zip).Hash.ToLower()
        if (-not $want -or $want -ne $got) {
            Warn "somma di controllo di uv non corrispondente: atteso $want, ottenuto $got"
            return $false
        }
        Expand-Archive -Path $zip -DestinationPath $tmp -Force
        $exe = Get-ChildItem -Path $tmp -Recurse -Filter "uv.exe" | Select-Object -First 1
        if (-not $exe) { Warn "uv.exe non trovato nell'archivio"; return $false }
        New-Item -ItemType Directory -Force -Path $BinDir | Out-Null
        Copy-Item $exe.FullName $local -Force
        $script:UvBin = $local
        Log "uv installato e verificato (SHA-256 $got)"
        return $true
    } catch {
        Warn ("scaricamento di uv non riuscito: " + $_.Exception.Message)
        return $false
    } finally {
        Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
    }
}

function Safe-Remove([string]$target) {
    $root = [IO.Path]::GetFullPath($HomeDir).TrimEnd('\') + '\'
    $full = [IO.Path]::GetFullPath($target)
    if ($HomeDir -and $full.StartsWith($root, [StringComparison]::OrdinalIgnoreCase)) {
        Remove-Item -Recurse -Force $full -ErrorAction SilentlyContinue
    } else { Warn "cancellazione rifiutata fuori dalla cartella privata: $full" }
}

function Venv-Healthy { return ((Test-Path $VenvPy) -and (Test-Py $VenvPy)) }

function Create-Venv {
    $sys = Find-SystemPython
    if ($sys) {
        if (Test-Path $VenvDir) { Safe-Remove $VenvDir }
        & $sys -m venv $VenvDir 2>$null | Out-Null
        if (Venv-Healthy) { $script:PythonSource = "system"; return $true }
    } else {
        Log "nessun Python >= $MinMajor.$MinMinor nel sistema"
    }
    if ($Winget -and -not $sys) {
        if (Winget-Install "Python.Python.3.12") {
            $sys = Find-SystemPython
            if ($sys) {
                & $sys -m venv $VenvDir 2>$null | Out-Null
                if (Venv-Healthy) { $script:PythonSource = "winget"; return $true }
            }
        }
    }
    if (Ensure-Uv) {
        if (Test-Path $VenvDir) { Safe-Remove $VenvDir }
        $env:UV_PYTHON_INSTALL_DIR = Join-Path $HomeDir "python"
        & $script:UvBin venv --quiet --python $UvPythonVersion $VenvDir 2>&1 | ForEach-Object { [Console]::Error.WriteLine($_) }
        if (Venv-Healthy) { $script:PythonSource = "uv-managed"; $script:PipMode = "uv"; return $true }
    }
    return $false
}

function Pip-Install([string[]]$pipArgs) {
    $hasPip = Test-Path (Join-Path $VenvDir "Scripts\pip.exe")
    if ($script:PipMode -eq "uv" -or -not $hasPip) {
        if (-not (Ensure-Uv)) { return $false }
        & $script:UvBin pip install --quiet --python $VenvPy @pipArgs 2>&1 | ForEach-Object { [Console]::Error.WriteLine($_) }
    } else {
        & $VenvPy -m pip install --quiet --disable-pip-version-check @pipArgs 2>&1 | ForEach-Object { [Console]::Error.WriteLine($_) }
    }
    return ($LASTEXITCODE -eq 0)
}

function Pkg-Version([string]$name) {
    $code = "import sys`nfrom importlib.metadata import version, PackageNotFoundError`ntry:`n    print(version(sys.argv[1]))`nexcept PackageNotFoundError:`n    sys.exit(1)"
    $v = & $VenvPy -c $code $name 2>$null
    if ($LASTEXITCODE -eq 0 -and $v) { return $v.Trim() }
    return $null
}

# Nomi noti: eseguibili candidati e identificativo winget.
# Gli identificativi winget possono cambiare nel tempo: se l'installazione non
# riesce, lo script lo segnala e si puo' indicare l'identificativo con -WingetId.
$Known = @{
    "libreoffice" = @{ Exes = @("soffice.com", "soffice.exe"); Id = "TheDocumentFoundation.LibreOffice" }
    "blender"     = @{ Exes = @("blender.exe"); Id = "BlenderFoundation.Blender" }
    "gimp"        = @{ Exes = @("gimp-console.exe", "gimp-console-3.0.exe", "gimp-console-2.10.exe", "gimp.exe"); Id = "GIMP.GIMP" }
    "inkscape"    = @{ Exes = @("inkscape.com", "inkscape.exe"); Id = "Inkscape.Inkscape" }
    "shotcut"     = @{ Exes = @("melt.exe", "shotcut.exe"); Id = "Meltytech.Shotcut" }
    "kdenlive"    = @{ Exes = @("melt.exe", "kdenlive.exe"); Id = "KDE.Kdenlive" }
    "audacity"    = @{ Exes = @("sox.exe", "audacity.exe"); Id = "Audacity.Audacity" }
    "sox"         = @{ Exes = @("sox.exe"); Id = "ChrisBagwell.SoX" }
    "obs-studio"  = @{ Exes = @("obs64.exe", "obs.exe"); Id = "OBSProject.OBSStudio" }
    "ffmpeg"      = @{ Exes = @("ffmpeg.exe"); Id = "Gyan.FFmpeg" }
    "imagemagick" = @{ Exes = @("magick.exe"); Id = "ImageMagick.ImageMagick" }
    "freecad"     = @{ Exes = @("FreeCADCmd.exe", "freecadcmd.exe", "FreeCAD.exe"); Id = "FreeCAD.FreeCAD" }
    "qgis"        = @{ Exes = @("qgis_process-qgis.bat", "qgis_process.exe", "qgis-bin.exe"); Id = "OSGeo.QGIS" }
    "krita"       = @{ Exes = @("krita.com", "krita.exe"); Id = "KDE.Krita" }
    "musescore"   = @{ Exes = @("MuseScore4.exe", "MuseScore3.exe"); Id = "Musescore.Musescore" }
    "godot"       = @{ Exes = @("godot.exe"); Id = "GodotEngine.GodotEngine" }
    "drawio"      = @{ Exes = @("draw.io.exe"); Id = "JGraph.Draw" }
}

function Find-Exe([string[]]$names) {
    foreach ($n in $names) {
        $c = Get-Command $n -ErrorAction SilentlyContinue
        if ($c -and $c.Source) { return $c.Source }
    }
    $roots = @($env:ProgramFiles, ${env:ProgramFiles(x86)}, (Join-Path $env:LOCALAPPDATA "Programs")) | Where-Object { $_ -and (Test-Path $_) }
    foreach ($n in $names) {
        foreach ($r in $roots) {
            # Profondita' limitata: <radice>\<prodotto>\[bin|program|...]\<exe>
            foreach ($pattern in @("*\$n", "*\*\$n", "*\*\*\$n")) {
                $hit = Get-ChildItem -Path (Join-Path $r $pattern) -File -ErrorAction SilentlyContinue | Select-Object -First 1
                if ($hit) { return $hit.FullName }
            }
        }
    }
    return $null
}

# ----------------------------------------------------------------------------
# Esecuzione
# ----------------------------------------------------------------------------
Add "BOOTSTRAP_VERSION=2.1"
Add ("SYSTEM_INSTALL_ALLOWED=" + $(if ($ConsentiSistema) { "yes" } else { "no" }))
if ($Check) { Add "MODE=check" } else { Add "MODE=install" }
Add "OS=Windows"
Add ("ARCH=" + $env:PROCESSOR_ARCHITECTURE)
Add "HOME_DIR=$HomeDir"
if ($Winget) { Add "PACKAGE_MANAGER=winget" } else { Add "PACKAGE_MANAGER=none" }

if (Venv-Healthy) {
    $script:PythonSource = "existing-venv"
    if (-not (Test-Path (Join-Path $VenvDir "Scripts\pip.exe"))) { $script:PipMode = "uv" }
} elseif ($Check) {
    $script:BaseFail = $true
} else {
    New-Item -ItemType Directory -Force -Path $HomeDir | Out-Null
    if (-not (Create-Venv)) {
        Warn "impossibile ottenere un ambiente Python: nessun Python adeguato, winget assente o non riuscito, scaricamento di uv non riuscito"
        $script:BaseFail = $true
    }
}

if (Venv-Healthy) {
    Add "PYTHON_STATUS=ok"
    Add ("PYTHON_SOURCE=" + $script:PythonSource)
    Add ("PYTHON_VERSION=" + (& $VenvPy -c "import platform; print(platform.python_version())"))
    Add "VENV_DIR=$VenvDir"
    Add "VENV_PYTHON=$VenvPy"
    Add ("VENV_ACTIVATE=" + (Join-Path $VenvDir "Scripts\Activate.ps1"))
} else {
    Add "PYTHON_STATUS=missing"
    $sp = Find-SystemPython
    if ($sp) { Add "SYSTEM_PYTHON=$sp" } else { Add "SYSTEM_PYTHON=none" }
}

$Wanted = @() + $BasePip
if (-not $NoHub) { $Wanted += $HubPackage }
$Wanted += $Pip

if (Venv-Healthy) {
    $missing = @($Wanted | Where-Object { -not (Pkg-Version $_) })
    if (-not $Check) {
        if ($Upgrade) {
            Log ("aggiorno i pacchetti Python: " + ($Wanted -join " "))
            if (-not (Pip-Install (@("--upgrade") + @($Wanted | ForEach-Object { SpecOf $_ })))) { Warn "aggiornamento dei pacchetti Python non riuscito" }
        } elseif ($missing.Count -gt 0) {
            Log ("installo i pacchetti Python mancanti: " + ($missing -join " "))
            foreach ($p in $missing) {
                if (-not (Pip-Install @((SpecOf $p)))) { Warn "installazione di $p non riuscita" }
            }
        }
    }
    foreach ($p in $Wanted) {
        $k = "PIP_" + (KeyOf $p)
        $v = Pkg-Version $p
        if ($v) { Add "$k=$v" }
        else {
            Add "$k=missing"
            if ($BasePip -contains $p) { $script:BaseFail = $true } else { $script:SoftFail = $true }
        }
    }
    $hub = Join-Path $VenvDir "Scripts\cli-hub.exe"
    if (Test-Path $hub) { Add "CLI_HUB=$hub" } else { Add "CLI_HUB=missing" }
}

$git = Get-Command git -ErrorAction SilentlyContinue
if (-not $git -and $Winget -and -not $Check) {
    Winget-Install "Git.Git" | Out-Null
    $git = Get-Command git -ErrorAction SilentlyContinue
    if (-not $git) {
        $g = Join-Path $env:ProgramFiles "Git\cmd\git.exe"
        if (Test-Path $g) { $git = @{ Source = $g } }
    }
}
if ($git) { Add ("GIT=" + $git.Source) } else { Add "GIT=missing"; if (-not $ConsentiSistema) { Add "GIT_REASON=needs-consent" }; $script:SoftFail = $true }

$first = $true
foreach ($name in $Software) {
    $k = "SOFTWARE_" + (KeyOf $name)
    $entry = $Known[$name.ToLower()]
    $exes = @()
    $id = ""
    if ($entry) { $exes = $entry.Exes; $id = $entry.Id }
    if ($first -and $Exe) { $exes = @($Exe) }
    if ($first -and $WingetId) { $id = $WingetId }
    if ($exes.Count -eq 0) { $exes = @("$name.exe") }
    $first = $false

    $path = Find-Exe $exes
    if ($path) {
        Add "${k}_STATUS=present"; Add "${k}_EXECUTABLE=$path"
    } elseif ($Check) {
        Add "${k}_STATUS=missing"; Add "${k}_REASON=check-only"; $script:SoftFail = $true
    } elseif (-not $Winget) {
        Add "${k}_STATUS=missing"; Add "${k}_REASON=no-package-manager"; $script:SoftFail = $true
    } elseif (-not $id) {
        Add "${k}_STATUS=missing"; Add "${k}_REASON=unknown-package-use--WingetId"; $script:SoftFail = $true
    } elseif (-not $ConsentiSistema) {
        Add "${k}_STATUS=missing"; Add "${k}_REASON=needs-consent"; Add "${k}_PACKAGES=$id"; $script:SoftFail = $true
    } else {
        Winget-Install $id | Out-Null
        $path = Find-Exe $exes
        if ($path) {
            Add "${k}_STATUS=installed"; Add "${k}_EXECUTABLE=$path"; Add "${k}_PACKAGES=$id"
        } else {
            Add "${k}_STATUS=missing"; Add "${k}_REASON=install-failed"; Add "${k}_PACKAGES=$id"; $script:SoftFail = $true
        }
    }
}

if ($script:BaseFail) { $result = "base-dependencies-missing"; $rc = 4 }
elseif ($script:SoftFail) { $result = "partial"; $rc = 3 }
else { $result = "ok"; $rc = 0 }
Add "RESULT=$result"
Add "EXIT_CODE=$rc"
$Summary | ForEach-Object { Write-Output $_ }
exit $rc
