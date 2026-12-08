$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path $PSScriptRoot -Parent
$version = '0.171.2' # Keep aligned with .github/workflows/pages.yaml.
$toolsDir = Join-Path $repoRoot '.tools'
$hugoDir = Join-Path $toolsDir 'hugo'
$archive = "hugo_${version}_windows-amd64.zip"
New-Item -ItemType Directory -Force $toolsDir, $hugoDir | Out-Null
$release = "https://github.com/gohugoio/hugo/releases/download/v$version"
Invoke-WebRequest "$release/$archive" -OutFile (Join-Path $toolsDir $archive)
Invoke-WebRequest "$release/hugo_${version}_checksums.txt" -OutFile (Join-Path $toolsDir 'checksums.txt')
$checksumLine = Get-Content (Join-Path $toolsDir 'checksums.txt') | Where-Object { $_ -match " $([regex]::Escape($archive))$" }
if (-not $checksumLine) { throw 'Release checksum not found.' }
$expected = ($checksumLine -split '\s+')[0]
if ((Get-FileHash (Join-Path $toolsDir $archive) -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expected) {
    throw 'Hugo checksum mismatch; installation stopped.'
}
Expand-Archive (Join-Path $toolsDir $archive) -DestinationPath $hugoDir -Force
Push-Location $repoRoot
try {
    git submodule update --init --recursive
    if ($LASTEXITCODE -ne 0) { throw 'Theme initialization failed.' }
    & (Join-Path $hugoDir 'hugo.exe') version
    if ($LASTEXITCODE -ne 0) { throw 'Hugo could not start.' }
} finally { Pop-Location }
