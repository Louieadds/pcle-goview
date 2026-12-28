# PCLE GoView test server: turns this PC into the GoView server for PCs on the same network,
# and makes copies of the two apps that already know its address.
param([switch]$NoWait)
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$data = Join-Path $root 'data'
$ready = Join-Path $root 'GoView-READY'
New-Item -ItemType Directory -Force $data | Out-Null
Get-ChildItem $root -Recurse -Filter *.exe | Unblock-File

$ip = (Get-NetIPConfiguration | Where-Object { $_.IPv4DefaultGateway -and $_.NetAdapter.Status -eq 'Up' } |
    Select-Object -First 1).IPv4Address.IPAddress | Select-Object -First 1
if (-not $ip) { Write-Host 'Walang network. Ikonekta muna ang PC sa WiFi o LAN.' -ForegroundColor Red; exit 1 }

function Start-Part($name, $arguments) {
    Start-Process (Join-Path $root "$name.exe") -ArgumentList $arguments -WorkingDirectory $data -PassThru -WindowStyle Hidden `
        -RedirectStandardOutput (Join-Path $data "$name.log") -RedirectStandardError (Join-Path $data "$name.err.log")
}

$pub = Join-Path $data 'id_ed25519.pub'
$hbbs = $null
# The key goes into file names, and a file name cannot hold "/": make another key until it fits.
for ($i = 0; $i -lt 40; $i++) {
    $hbbs = Start-Part 'hbbs' "-r $ip -k _"
    for ($j = 0; $j -lt 50 -and -not ((Test-Path $pub) -and (Get-Item $pub).Length -gt 0); $j++) { Start-Sleep -Milliseconds 200 }
    if (-not (Test-Path $pub)) { Write-Host 'Hindi umandar ang server. Baka hinarang ng antivirus.' -ForegroundColor Red; exit 1 }
    $key = (Get-Content $pub -Raw).Trim()
    if ($key -notmatch '/') { break }
    Stop-Process -Id $hbbs.Id -Force; $hbbs.WaitForExit()
    Remove-Item $pub, (Join-Path $data 'id_ed25519')
}
$hbbr = Start-Part 'hbbr' '-k _'
Start-Sleep 2
if ($hbbs.HasExited -or $hbbr.HasExited) {
    Write-Host 'Hindi umandar ang server. Baka may isa pang server na nakabukas.' -ForegroundColor Red
    $hbbs, $hbbr | Where-Object { -not $_.HasExited } | Stop-Process -Force
    exit 1
}

if (Test-Path $ready) { Remove-Item $ready -Recurse -Force }
New-Item -ItemType Directory $ready | Out-Null
Copy-Item (Join-Path $root 'apps\PCLE-GoView-Technician.exe') (Join-Path $ready "PCLE-GoView-Technician-host=$ip,key=$key,.exe")
Copy-Item (Join-Path $root 'apps\PCLE-GoView-Support-qs.exe') (Join-Path $ready "PCLE-GoView-Support-qs-host=$ip,key=$key,.exe")

Write-Host ''
Write-Host "UMAANDAR NA ANG GOVIEW SERVER  ($ip)" -ForegroundColor Green
Write-Host ''
Write-Host '1. Kopyahin ang SUPPORT app sa pangalawang PC at buksan doon. Dapat pareho sila ng WiFi.'
Write-Host '2. Buksan ang TECHNICIAN app sa PC na ito.'
Write-Host '3. I-type sa Technician ang ID ng Support, pindutin ang Connect, tapos Accept sa kabila.'
Write-Host ''
Write-Host 'Huwag palitan ang pangalan ng dalawang app.'
if ($NoWait) { return }
Start-Process explorer.exe "`"$ready`""
try { Read-Host 'Pindutin ang ENTER para patayin ang server' | Out-Null }
finally { $hbbs, $hbbr | Where-Object { -not $_.HasExited } | Stop-Process -Force }
