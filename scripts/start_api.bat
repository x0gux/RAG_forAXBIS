@echo off
setlocal

rem JSON에 지정한 가상환경으로 통합 서버를 실행한다.
pushd "%~dp0.." || exit /b 1
powershell -NoProfile -Command "$ErrorActionPreference = 'Stop'; $configuration = Get-Content -Raw -Encoding UTF8 -LiteralPath 'config/settings.json' | ConvertFrom-Json; & $configuration.python_executable -m scripts.run_server; exit $LASTEXITCODE"
set "SERVER_EXIT_CODE=%ERRORLEVEL%"
popd
exit /b %SERVER_EXIT_CODE%
