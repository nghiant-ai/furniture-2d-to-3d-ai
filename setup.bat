@echo off
echo.
echo ========================================
echo   FURNITURE 2D-TO-3D AI - SETUP
echo ========================================
echo.
echo Chon buoc:
echo.
echo   [1] Kiem tra thu vien da cai
echo   [2] Download model
echo   [3] Download sample data
echo   [4] Chay AI test
echo   [5] Xem ket qua 3D
echo   [6] Chay tat ca (2-5)
echo   [0] Thoat
echo.
set /p choice="Nhap so (0-6): "

if "%choice%"=="1" goto STEP1
if "%choice%"=="2" goto STEP2
if "%choice%"=="3" goto STEP3
if "%choice%"=="4" goto STEP4
if "%choice%"=="5" goto STEP5
if "%choice%"=="6" goto STEP6
if "%choice%"=="0" exit /b 0
goto :eof

:STEP1
echo.
echo [1] Kiem tra thu vien...
python -c "import torch; print('PyTorch:', torch.__version__)"
python -c "import pytorch_lightning; print('PyTorch Lightning:', pytorch_lightning.__version__)"
python -c "import svgwrite; print('svgwrite: OK')"
python -c "import svgpathtools; print('svgpathtools: OK')"
python -c "import html4vision; print('html4vision: OK')"
echo.
echo Kiem tra GPU:
python -c "import torch; print('CUDA available:', torch.cuda.is_available())"
echo.
pause
goto :eof

:STEP2
echo.
echo [2] Download model...
cd /d "E:\furniture-2d-to-3d-ai"
if not exist "checkpoints" mkdir checkpoints
echo Dang download (~300MB)...
curl -L -o checkpoints\complete.ckpt "https://manycore-research-azure.kujiale.com/manycore-research/PlankAssembly/models/line_complete-checkpoint_999-precision=0.944-recall=0.934-f1=0.938.ckpt"
echo XONG!
pause
goto :eof

:STEP3
echo.
echo [3] Download sample data...
cd /d "E:\furniture-2d-to-3d-ai\PlankAssembly"
echo Dang download (~2GB)...
curl -L -o data.zip "https://manycore-research-azure.kujiale.com/manycore-research/PlankAssembly/data.zip"
echo Dang giai nen...
tar -xf data.zip
echo Render SVG...
python dataset/render_complete_svg.py
echo XONG!
pause
goto :eof

:STEP4
echo.
echo [4] Chay AI...
cd /d "E:\furniture-2d-to-3d-ai\PlankAssembly"
python trainer_complete.py test --config configs/train_complete.yaml --ckpt_path ../checkpoints/complete.ckpt --trainer.devices 1
echo XONG!
pause
goto :eof

:STEP5
echo.
echo [5] Xem ket qua 3D...
cd /d "E:\furniture-2d-to-3d-ai\PlankAssembly"
python misc/build_html.py --exp_path lightning_logs/version_0
start lightning_logs\version_0\index.html
echo XONG!
pause
goto :eof

:STEP6
echo.
echo Chay tat ca cac buoc...
echo.

echo [1/4] Download model...
cd /d "E:\furniture-2d-to-3d-ai"
if not exist "checkpoints" mkdir checkpoints
curl -L -o checkpoints\complete.ckpt "https://manycore-research-azure.kujiale.com/manycore-research/PlankAssembly/models/line_complete-checkpoint_999-precision=0.944-recall=0.934-f1=0.938.ckpt"

echo [2/4] Download data...
cd /d "E:\furniture-2d-to-3d-ai\PlankAssembly"
curl -L -o data.zip "https://manycore-research-azure.kujiale.com/manycore-research/PlankAssembly/data.zip"
tar -xf data.zip
python dataset/render_complete_svg.py

echo [3/4] Chay AI...
python trainer_complete.py test --config configs/train_complete.yaml --ckpt_path ../checkpoints/complete.ckpt --trainer.devices 1

echo [4/4] Xem ket qua...
python misc/build_html.py --exp_path lightning_logs/version_0
start lightning_logs\version_0\index.html

echo.
echo ========================================
echo   HOAN TAT!
echo ========================================
pause
goto :eof
