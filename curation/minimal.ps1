$ErrorActionPreference = 'Stop'
$archive = (Resolve-Path svod_0.1.1.tar.gz).Path
$work = Join-Path ([IO.Path]::GetTempPath()) ("svod " + [guid]::NewGuid().ToString("N"))
$lib = Join-Path $work "lib"
New-Item -ItemType Directory -Path $lib | Out-Null
$sourceLib = & Rscript.exe --vanilla -e 'cat(.libPaths()[1])'
foreach ($pkg in "askpass","sys","jsonlite","openssl") {
  Copy-Item -LiteralPath (Join-Path $sourceLib $pkg) -Destination $lib -Recurse
}
Copy-Item -LiteralPath release-staging/verified_a -Destination (Join-Path $work "Юг release") -Recurse
Copy-Item -LiteralPath pkg/svod/tests/smoke.R,curation/minimal.R -Destination $work
$env:R_LIBS_USER = $lib
$env:R_LIBS_SITE = $lib
$env:R_LIBS = $lib
$env:SVOD_PIN=(Get-FileHash release-staging/verified_a/checksums.sha256).Hash.ToLowerInvariant()
Push-Location $work
try {
  & R.exe CMD INSTALL --no-multiarch "--library=$lib" $archive
  if($LASTEXITCODE) {throw "Installation failed"}
  Rscript.exe --vanilla minimal.R
  if($LASTEXITCODE) {throw "Smoke test failed"}
} finally {Pop-Location}
