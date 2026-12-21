@echo off
cd /d "%~dp0"
echo Dang dong goi AutoWebTool.exe ...
"%~dp0.venv\Scripts\pyinstaller.exe" --noconfirm --onefile --windowed --name AutoWebTool --paths "%~dp0." "%~dp0auto_tool_gui.py"
echo.
echo Hoan tat! File .exe nam tai: %~dp0dist\AutoWebTool.exe
pause
