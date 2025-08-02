@echo off
REM LinkedIn MCP Server - Windows Run Script
REM This script provides an easy way to run the LinkedIn MCP server on Windows

echo.
echo ========================================
echo    LinkedIn MCP Server - Windows
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✓ Python is installed
echo.

REM Check if pip is available
pip --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: pip is not available
    echo Please ensure pip is installed with Python
    pause
    exit /b 1
)

echo ✓ pip is available
echo.

REM Check if requirements.txt exists
if not exist "requirements.txt" (
    echo ERROR: requirements.txt not found
    echo Please ensure you're in the correct directory
    pause
    exit /b 1
)

echo ✓ requirements.txt found
echo.

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo ✓ Dependencies installed
echo.

REM Check if main server file exists
if not exist "linkedin_mcp_server.py" (
    echo ERROR: linkedin_mcp_server.py not found
    pause
    exit /b 1
)

echo ✓ Server files found
echo.

REM Menu system
:menu
echo.
echo ========================================
echo              MENU
echo ========================================
echo 1. Run Server
echo 2. Run Demo
echo 3. Run Tests
echo 4. Check System
echo 5. Exit
echo ========================================
echo.

set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" goto run_server
if "%choice%"=="2" goto run_demo
if "%choice%"=="3" goto run_tests
if "%choice%"=="4" goto check_system
if "%choice%"=="5" goto exit
echo Invalid choice. Please enter 1-5.
goto menu

:run_server
echo.
echo Starting LinkedIn MCP Server...
echo Press Ctrl+C to stop the server
echo.
python linkedin_mcp_server.py
if errorlevel 1 (
    echo ERROR: Server failed to start
    pause
)
goto menu

:run_demo
echo.
echo Running demo...
python quick_start.py
if errorlevel 1 (
    echo ERROR: Demo failed
    pause
)
goto menu

:run_tests
echo.
echo Running tests...
python test_linkedin_mcp.py
if errorlevel 1 (
    echo ERROR: Tests failed
    pause
)
goto menu

:check_system
echo.
echo Checking system...
echo.
echo Python version:
python --version
echo.
echo Installed packages:
pip list | findstr "selenium mcp requests webdriver"
echo.
echo Chrome check:
python -c "from webdriver_manager.chrome import ChromeDriverManager; print('Chrome WebDriver ready')" 2>nul
if errorlevel 1 (
    echo Chrome WebDriver not ready - install Chrome browser
)
echo.
pause
goto menu

:exit
echo.
echo Goodbye!
pause 