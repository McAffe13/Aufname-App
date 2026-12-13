# Fragt beim Start der Aufname-App, ob ein neues Release installiert werden soll.
param([int]$AppPid = 0, [string]$Repo = "McAffe13/Aufname-App")

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$root = $PSScriptRoot

# Einmalige Sicherung der OBS-Szenen und -Profile, weil beide Programme sie gemeinsam nutzen
$basic = Join-Path $env:APPDATA "obs-studio\basic"
$backup = Join-Path $env:APPDATA "obs-studio\basic-sicherung-vor-aufname-app"
if ((Test-Path $basic) -and -not (Test-Path $backup)) {
    Copy-Item $basic $backup -Recurse -ErrorAction SilentlyContinue
}

try {
    $current = [int](Get-Content (Join-Path $root "aufname-version.txt") -Raw)
    $release = Invoke-RestMethod "https://api.github.com/repos/$Repo/releases/latest" -Headers @{ "User-Agent" = "Aufname-App" } -TimeoutSec 15
    $latest = [int]($release.tag_name -replace "^v", "")
    $asset = $release.assets | Where-Object name -eq "Aufname-App-Setup.exe" | Select-Object -First 1
} catch {
    exit 0  # offline, Repo noch privat oder kein Release: still bleiben
}
if ($latest -le $current -or -not $asset -or $asset.digest -notlike "sha256:*") { exit 0 }

Add-Type -AssemblyName System.Windows.Forms
$owner = New-Object System.Windows.Forms.Form -Property @{ TopMost = $true }
function Show-Box($text, $buttons = "OK") {
    [System.Windows.Forms.MessageBox]::Show($owner, $text, "Aufnahmeprogramm Update", $buttons, "Question")
}

$answer = Show-Box "Version $latest ist da (du hast $current).`n`nMöchtest du das installieren? Die App wird dafür neu gestartet." "YesNo"
if ($answer -ne "Yes") { exit 0 }

$temp = Join-Path $env:TEMP ("aufname-update-" + [guid]::NewGuid())
try {
    New-Item -ItemType Directory $temp | Out-Null
    $setup = Join-Path $temp "Aufname-App-Setup.exe"

    $wait = New-Object System.Windows.Forms.Form -Property @{
        Text = "Update wird geladen, bitte warten ..."; Width = 420; Height = 80; TopMost = $true; StartPosition = "CenterScreen"
    }
    $wait.Show(); $wait.Refresh()
    Invoke-WebRequest $asset.browser_download_url -OutFile $setup -UseBasicParsing
    if ((Get-FileHash $setup -Algorithm SHA256).Hash -ne $asset.digest.Substring(7)) { throw "Prüfsumme stimmt nicht." }
    $wait.Close()

    $app = Get-Process -Id $AppPid -ErrorAction SilentlyContinue
    if ($app) {
        $app.CloseMainWindow() | Out-Null
        if (-not $app.WaitForExit(120000)) { throw "Die App wurde nicht beendet. Update abgebrochen, nichts verändert." }
    }
    Start-Sleep -Seconds 3

    $install = Start-Process $setup -ArgumentList "/SILENT", "/NORESTART", "/DIR=`"$root`"" -Wait -PassThru
    if ($install.ExitCode -ne 0) { throw "Installation abgebrochen (Code $($install.ExitCode))." }
    Start-Process (Join-Path $root "bin\64bit\obs64.exe") -WorkingDirectory (Join-Path $root "bin\64bit")
} catch {
    Show-Box "Update fehlgeschlagen: $($_.Exception.Message)`n`nFalls die App nicht mehr startet, lade sie neu von github.com/$Repo/releases" | Out-Null
} finally {
    Remove-Item $temp -Recurse -Force -ErrorAction SilentlyContinue
}
