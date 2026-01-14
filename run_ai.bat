@echo off
echo ========================================
echo   PLANKASSEMBLY - 2D to 3D AI
echo ========================================
echo.

REM Check if Docker is running
docker info >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [LOI] Docker chua chay! Mo Docker Desktop truoc.
    pause
    exit /b 1
)

REM Check if container exists
docker ps -a --filter "name=plank_test2" --format "{{.Names}}" | findstr /r "plank_test2" >nul
if %ERRORLEVEL% NEQ 0 (
    echo [LOI] Container chua ton tai. Chay setup.bat truoc.
    pause
    exit /b 1
)

REM Start container if not running
docker start plank_test2 >nul 2>&1

echo Chon chuc nang:
echo.
echo   [1] Xem huong dan su dung
echo   [2] Chay AI voi file mau (demo)
echo   [3] Xem ket qua 3D
echo   [0] Thoat
echo.
set /p choice="Nhap so (0-3): "

if "%choice%"=="1" goto HELP
if "%choice%"=="2" goto DEMO
if "%choice%"=="3" goto VIEW
if "%choice%"=="0" exit /b 0
goto :eof

:HELP
echo.
echo ========================================
echo   HUONG DAN SU DUNG
echo ========================================
echo.
echo 1. Chuan bi 3 file SVG tu ban ve AutoCAD:
echo    - ten_f.svg (mat dung - front)
echo    - ten_t.svg (mat bang - top)
echo    - ten_s.svg (mat canh - side)
echo.
echo 2. Dat file vao: PlankAssembly\input\
echo.
echo 3. Chay script nay va chon [2] de test
echo.
echo 4. Ket qua 3D se xuat ra: PlankAssembly\output\
echo.
pause
goto :eof

:DEMO
echo.
echo [DEMO] Chay AI voi file mau...
docker exec plank_test2 conda run -n plankassembly python trainer_complete.py test --config configs/test_demo.yaml --ckpt_path /app/checkpoints/complete.ckpt
echo.
echo Ket qua:
docker exec plank_test2 ls -la lightning_logs/
echo.
pause
goto :eof

:VIEW
echo.
echo [3D] Tao file HTML de xem ket qua...
docker exec plank_test2 conda run -n plankassembly python misc/build_html.py --exp_path lightning_logs/version_0 2>nul
echo.
echo Mo file HTML trong browser...
echo (Neu khong thay, kiem tra thu muc lightning_logs)
pause
goto :eof
