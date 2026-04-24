@echo off
"%~dp0..\mcp-server\.venv\Scripts\python.exe" "%~dp0post_edit.py"
exit /b %ERRORLEVEL%
