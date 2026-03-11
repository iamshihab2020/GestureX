@echo off
echo Building GestureX...
call venv\Scripts\activate
pyinstaller gesturex.spec --clean -y
echo.
echo Build complete! Output in dist\GestureX\
pause
