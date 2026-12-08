@echo off
uv run --project "%~dp0." obsidian-plugins-sync %*
exit /b %ERRORLEVEL%
