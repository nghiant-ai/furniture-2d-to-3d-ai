# 🛠️ HƯỚNG DẪN CÀI ĐẶT CHI TIẾT

Hướng dẫn setup PlankAssembly từ đầu trên Windows/Linux.

---

## 📋 YÊU CẦU TRƯỚC KHI BẮT ĐẦU

### 1. Kiểm tra GPU

```bash
# Windows: Mở PowerShell/CMD
nvidia-smi

# Output phải hiện:
# - GPU name (GTX 1660 Ti hoặc tốt hơn)
# - CUDA Version (11.3+)
# - Driver Version (470+)
```

**Nếu không có `nvidia-smi`:**
- Download NVIDIA Driver: https://www.nvidia.com/Download/index.aspx
- Chọn GPU model và OS, download + install

### 2. Cài đặt Conda/Miniconda

**Nếu chưa có Conda:**

Windows:
```bash
# Download Miniconda
https://docs.conda.io/en/latest/miniconda.html

# Chọn: Miniconda3 Windows 64-bit
# Install và chọn "Add to PATH"
```

Linux/WSL:
```bash
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh
# Làm theo hướng dẫn, chọn yes để init conda
```

**Verify Conda:**
```bash
conda --version
# Output: conda 23.x.x hoặc mới hơn
```

### 3. Cài đặt Git (nếu chưa có)

Windows:
- Download: https://git-scm.com/download/win
- Install với default settings

Linux:
```bash
sudo apt update
sudo apt install git
```

---

## 🚀 CÀI ĐẶT PLANKASSEMBLY

### Bước 1: Clone Repository (ĐÃ XONG)

```bash
# Repository đã được clone vào:
E:\furniture-2d-to-3d-ai\PlankAssembly\
```

### Bước 2: Tạo Conda Environment

**Cách 1: Sử dụng environment.yml (Recommended)**

```bash
cd E:\furniture-2d-to-3d-ai\PlankAssembly

# Tạo environment từ file
conda env create --file environment.yml

# Activate environment
conda activate plankassembly
```

**Nếu gặp lỗi với environment.yml, dùng Cách 2:**

**Cách 2: Cài đặt thủ công**

```bash
# Tạo environment mới
conda create -n plankassembly python=3.8
conda activate plankassembly

# Cài PyTorch với CUDA 11.3
conda install pytorch==1.10.0 torchvision==0.11.0 torchaudio==0.10.0 cudatoolkit=11.3 -c pytorch -c conda-forge

# Cài PyTorch Lightning
pip install pytorch-lightning==1.7.7

# Cài torchmetrics
pip install torchmetrics==0.11.4

# Cài rich (for progress bars)
pip install rich==12.5.1

# Cài jsonargparse
pip install 'jsonargparse[signatures]'

# Cài Detectron2 (for vision)
python -m pip install 'git+https://github.com/facebookresearch/detectron2.git'
# Hoặc nếu lỗi, dùng pre-built:
# pip install detectron2 -f https://dl.fbaipublicfiles.com/detectron2/wheels/cu113/torch1.10/index.html

# Cài PythonOCC (for CAD rendering)
conda install -c conda-forge pythonocc-core=7.6.2

# Cài các thư viện khác
pip install numpy shapely svgwrite svgpathtools trimesh setuptools==59.5.0 html4vision
```

### Bước 3: Verify Installation

```bash
# Check PyTorch và CUDA
python -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA available: {torch.cuda.is_available()}'); print(f'CUDA version: {torch.version.cuda}')"

# Output mong đợi:
# PyTorch: 1.10.0
# CUDA available: True
# CUDA version: 11.3

# Check PyTorch Lightning
python -c "import pytorch_lightning; print(f'PyTorch Lightning: {pytorch_lightning.__version__}')"

# Output: PyTorch Lightning: 1.7.7
```

**Nếu CUDA available = False:**
- Kiểm tra lại NVIDIA Driver
- Kiểm tra CUDA Toolkit version
- Reinstall PyTorch với đúng CUDA version

---

## 📥 DOWNLOAD PRETRAINED MODELS

### Cách 1: Sử dụng Script tự động (Recommended)

```bash
cd E:\furniture-2d-to-3d-ai\scripts

# Linux/WSL
bash download_models.sh

# Windows (Git Bash hoặc WSL)
bash download_models.sh

# Windows (PowerShell) - nếu không có bash
# Download thủ công theo Cách 2
```

### Cách 2: Download thủ công

**Model 1: Complete (BEST) - 94.4% accuracy**

```bash
# URL:
https://manycore-research-azure.kujiale.com/manycore-research/PlankAssembly/models/line_complete-checkpoint_999-precision=0.944-recall=0.934-f1=0.938.ckpt

# Save as:
E:\furniture-2d-to-3d-ai\checkpoints\complete.ckpt

# File size: ~200-400 MB
```

**Model 2: Visible Only - 86.0% accuracy**

```bash
# URL:
https://manycore-research-azure.kujiale.com/manycore-research/PlankAssembly/models/line_visible-checkpoint_999-precision=0.860-recall=0.843-f1=0.847.ckpt

# Save as:
E:\furniture-2d-to-3d-ai\checkpoints\visible.ckpt
```

**Model 3: Sideface - 94.4% accuracy**

```bash
# URL:
https://manycore-research-azure.kujiale.com/manycore-research/PlankAssembly/models/sideface-checkpoint_999-precision=0.944-recall=0.938-f1=0.939.ckpt

# Save as:
E:\furniture-2d-to-3d-ai\checkpoints\sideface.ckpt
```

### Verify Downloads

```bash
cd E:\furniture-2d-to-3d-ai\checkpoints
ls -lh

# Output:
# complete.ckpt   (200-400 MB)
# visible.ckpt    (200-400 MB)
# sideface.ckpt   (200-400 MB)
```

---

## 🧪 TEST INSTALLATION

### Test 1: Download Sample Data

```bash
cd E:\furniture-2d-to-3d-ai\PlankAssembly

# Download dataset (2GB)
wget https://manycore-research-azure.kujiale.com/manycore-research/PlankAssembly/data.zip

# Hoặc download bằng browser, save vào thư mục PlankAssembly

# Unzip
unzip data.zip
```

### Test 2: Render SVG từ Sample Data

```bash
conda activate plankassembly
cd E:\furniture-2d-to-3d-ai\PlankAssembly

# Render complete SVG (visible + hidden lines)
python dataset/render_complete_svg.py

# Render visible SVG (visible only)
python dataset/render_visible_svg.py

# Check output
ls rendered_svg_complete/
# Should see folders: 000000/, 000001/, etc.
```

### Test 3: Run Inference on Sample

```bash
conda activate plankassembly
cd E:\furniture-2d-to-3d-ai\PlankAssembly

# Run inference với model Complete
python trainer_complete.py test \
    --config configs/train_complete.yaml \
    --ckpt_path ../checkpoints/complete.ckpt \
    --trainer.devices 1 \
    --data.test_path rendered_svg_complete

# Output sẽ xuất hiện trong: lightning_logs/version_0/
```

### Test 4: Generate 3D Visualization

```bash
# Generate mesh files
python misc/build_pred_mesh.py --exp_path lightning_logs/version_0

# Generate HTML visualization
python misc/build_html.py --exp_path lightning_logs/version_0

# Mở file HTML
# Windows: start lightning_logs/version_0/index.html
# Linux: xdg-open lightning_logs/version_0/index.html
```

**Nếu tất cả các test đều pass → Installation thành công! ✅**

---

## 🔧 CÀI ĐẶT THÊM (OPTIONAL)

### 1. ezdxf (để convert sang DXF)

```bash
conda activate plankassembly
pip install ezdxf

# Test
python -c "import ezdxf; print(f'ezdxf: {ezdxf.version}')"
```

### 2. FreeCAD (để convert sang STEP/IGES)

**Windows:**
```bash
# Download FreeCAD
https://www.freecad.org/downloads.php

# Install FreeCAD 0.20+
# Add to PATH (optional)
```

**Linux:**
```bash
sudo apt update
sudo apt install freecad
```

### 3. Inkscape (để convert DWG→SVG)

**Windows:**
```bash
# Download Inkscape
https://inkscape.org/release/

# Install version 1.2+
```

**Linux:**
```bash
sudo apt install inkscape
```

---

## ⚠️ TROUBLESHOOTING

### Lỗi: CUDA Out of Memory

```bash
# Giảm batch size
python trainer_complete.py test \
    --config configs/train_complete.yaml \
    --ckpt_path ../checkpoints/complete.ckpt \
    --trainer.devices 1 \
    --data.batch_size 1  # <-- Add this
```

### Lỗi: Conda environment create failed

```bash
# Clear conda cache
conda clean --all

# Retry
conda env create --file environment.yml

# Nếu vẫn lỗi, dùng Cách 2 (cài thủ công)
```

### Lỗi: Detectron2 install failed

```bash
# Option 1: Build from source
python -m pip install 'git+https://github.com/facebookresearch/detectron2.git'

# Option 2: Use pre-built (Linux)
pip install detectron2 -f https://dl.fbaipublicfiles.com/detectron2/wheels/cu113/torch1.10/index.html

# Option 3: Skip Detectron2 (if not needed for your workflow)
# Comment out detectron2 in environment.yml
```

### Lỗi: PythonOCC install failed

```bash
# PythonOCC chỉ cần cho rendering visualization
# Có thể skip nếu chỉ cần JSON output

# Hoặc thử cài version khác
conda install -c conda-forge pythonocc-core=7.5.1
```

### Lỗi: Import Error

```bash
# Verify conda environment active
conda activate plankassembly
which python  # Should point to conda env

# Reinstall package
pip uninstall <package>
pip install <package>
```

---

## ✅ CHECKLIST SAU KHI CÀI ĐẶT

- [ ] Conda environment created và active
- [ ] PyTorch installed với CUDA support (torch.cuda.is_available() = True)
- [ ] PyTorch Lightning và dependencies installed
- [ ] Pretrained models downloaded (complete.ckpt)
- [ ] Sample data downloaded và unzipped
- [ ] Test inference runs successfully
- [ ] HTML visualization generated
- [ ] (Optional) ezdxf installed

**Nếu tất cả check ✓ → Ready to use! 🎉**

---

## 📞 SUPPORT

Nếu gặp vấn đề:

1. Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
2. Search GitHub Issues: https://github.com/manycore-research/PlankAssembly/issues
3. Create new issue với thông tin:
   - OS và version
   - GPU model
   - CUDA version
   - Error message đầy đủ
   - Steps to reproduce

---

**Next:** [USAGE.md](USAGE.md) - Hướng dẫn sử dụng với data thật
