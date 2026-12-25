# Downloads the official Stockfish (GitHub releases) into the given folder.
# Usage: powershell -ExecutionPolicy Bypass -File build\get_stockfish.ps1 -Dest engines [-Tag sf_17.1]
# Accepts old and new file names (with or without the version in the name; .zip, .tar or .exe).
# If the chosen release lacks the expected files, a known fallback version is used.
param(
    [Parameter(Mandatory = $true)][string]$Dest,
    [string]$Tag = "latest",
    [string]$FallbackTag = "sf_17.1"
)
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$api = "https://api.github.com/repos/official-stockfish/Stockfish/releases"
$headers = @{ "User-Agent" = "aqua-chess-study" }

function Get-Release($t) {
    if ($t -eq "latest") { return Invoke-RestMethod "$api/latest" -Headers $headers }
    return Invoke-RestMethod "$api/tags/$t" -Headers $headers
}

function Pick-Assets($release) {
    $win = @($release.assets | Where-Object { $_.name -match "windows" -and $_.name -match "x86-64" -and
                                              $_.name -match "\.(zip|tar|exe)$" })
    # generic: ends in "x86-64.<ext>" (runs on any 64-bit CPU)
    $generic = $win | Where-Object { $_.name -match "x86-64\.(zip|tar|exe)$" } | Select-Object -First 1
    # AVX2: faster, for CPUs from ~2013 on
    $avx2 = $win | Where-Object { $_.name -match "x86-64-avx2\.(zip|tar|exe)$" } | Select-Object -First 1
    return @{ generic = $generic; avx2 = $avx2; all = $win }
}

function Get-Engine($asset, $target, $tmp) {
    $file = Join-Path $tmp $asset.name
    Write-Host "    Downloading $($asset.browser_download_url)"
    Invoke-WebRequest -Uri $asset.browser_download_url -OutFile $file -Headers $headers
    if ($asset.name -match "\.exe$") {
        Copy-Item $file $target -Force
        return
    }
    $out = Join-Path $tmp ([IO.Path]::GetFileNameWithoutExtension($asset.name))
    New-Item -ItemType Directory -Force -Path $out | Out-Null
    if ($asset.name -match "\.zip$") {
        Expand-Archive -Path $file -DestinationPath $out -Force
    } else {
        & tar -xf $file -C $out
        if ($LASTEXITCODE -ne 0) { throw "Failed to extract $($asset.name)" }
    }
    $exe = Get-ChildItem -Path $out -Recurse -Filter "*.exe" | Sort-Object Length -Descending | Select-Object -First 1
    if (-not $exe) { throw "No executable inside $($asset.name)" }
    Copy-Item $exe.FullName $target -Force
    Get-ChildItem -Path $out -Recurse -Include "Copying.txt", "COPYING*", "AUTHORS", "README.md" |
        ForEach-Object { Copy-Item $_.FullName (Join-Path $Dest $_.Name) -Force }
}

New-Item -ItemType Directory -Force -Path $Dest | Out-Null
$tmp = Join-Path $env:TEMP ("sf_" + [guid]::NewGuid())
New-Item -ItemType Directory -Force -Path $tmp | Out-Null

$release = $null
$picked = $null
foreach ($t in @($Tag, $FallbackTag)) {
    try {
        $r = Get-Release $t
    } catch {
        Write-Host "    Could not query release '$t': $($_.Exception.Message)"
        continue
    }
    $p = Pick-Assets $r
    if ($p.generic) { $release = $r; $picked = $p; break }
    Write-Host "    Release $($r.tag_name) lacks the expected Windows file. Available files:"
    $r.assets | ForEach-Object { Write-Host "      - $($_.name)" }
    Write-Host "    Trying the fallback version $FallbackTag..."
}
if (-not $release) { throw "Could not find Stockfish for Windows on GitHub." }
Write-Host "    Stockfish $($release.tag_name)"

$sums = @()
$targets = @(@{ asset = $picked.generic; name = "stockfish-windows-x86-64.exe" })
if ($picked.avx2) { $targets += @{ asset = $picked.avx2; name = "stockfish-windows-x86-64-avx2.exe" } }
foreach ($t in $targets) {
    $target = Join-Path $Dest $t.name
    Get-Engine $t.asset $target $tmp
    $hash = (Get-FileHash $target -Algorithm SHA256).Hash
    $sums += "$hash  $($t.name)  (source: $($t.asset.name))"
}
$sums | Set-Content -Encoding ASCII (Join-Path $Dest "SHA256SUMS.txt")
"$($release.tag_name)`nhttps://github.com/official-stockfish/Stockfish/releases/tag/$($release.tag_name)" |
    Set-Content -Encoding ASCII (Join-Path $Dest "VERSION.txt")
Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
Write-Host "    Stockfish ready in $Dest"
