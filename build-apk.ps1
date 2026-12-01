$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (-not (Get-Command gradle -ErrorAction SilentlyContinue)) { throw 'Installeer Gradle 8.11.1 of gebruik GitHub Actions.' }
gradle --no-daemon :app:assembleDebug
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Host 'APK: app/build/outputs/apk/debug/app-debug.apk'
