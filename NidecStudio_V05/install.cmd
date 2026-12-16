@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "PSHOST=powershell.exe"
where pwsh.exe >nul 2>nul
if not errorlevel 1 (
  set "PSHOST=pwsh.exe"
) else (
  for /f "usebackq delims=" %%A in (`powershell.exe -NoProfile -Command "Get-AppxPackage 'OpenAI.CodexPrimaryRuntime*' | Sort-Object Version -Descending | ForEach-Object {Join-Path $_.InstallLocation 'dependencies\native\powershell\pwsh.exe'} | Where-Object {Test-Path -LiteralPath $_} | Select-Object -First 1"`) do set "PSHOST=%%A"
)
"%PSHOST%" -NoProfile -STA -File "%CD%\Studio.ps1" -Mode Install
set "RC=%ERRORLEVEL%"
popd
if not "%RC%"=="0" pause
exit /b %RC%
