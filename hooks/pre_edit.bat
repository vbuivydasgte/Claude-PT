@echo off
"%~dp0..\mcp-server\.venv\Scripts\python.exe" "%~dp0pre_edit.py"
exit /b %ERRORLEVEL%
