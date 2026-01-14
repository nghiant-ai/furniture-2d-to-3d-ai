# ⚡ QUICK START - BẮT ĐẦU NHANH

Hướng dẫn siêu nhanh để chạy PlankAssembly ngay lập tức!

---

## 🎯 MỤC TIÊU

Trong 30 phút, bạn sẽ:
1. ✅ Setup môi trường
2. ✅ Download model
3. ✅ Chạy AI trên sample data
4. ✅ Xem kết quả 3D

---

## 📝 CÁC BƯỚC

### Bước 1: Setup Environment (10 phút)

```bash
# Mở Terminal/PowerShell
cd E:\furniture-2d-to-3d-ai\PlankAssembly

# Tạo conda environment
conda env create --file environment.yml

# Activate
conda activate plankassembly

# Verify
python -c "import torch; print('CUDA:', torch.cuda.is_available())"
# Phải thấy: CUDA: True
```

**Nếu lỗi:** Xem [SETUP.md](docs/SETUP.md) để cài thủ công

---

### Bước 2: Download Model (5 phút)

```bash
# Tạo folder
cd E:\furniture-2d-to-3d-ai
mkdir checkpoints

# Download model Complete (best - 94.4% accuracy)
# URL: https://manycore-research-azure.kujiale.com/manycore-research/PlankAssembly/models/line_complete-checkpoint_999-precision=0.944-recall=0.934-f1=0.938.ckpt

# Lưu vào: checkpoints\complete.ckpt
# File size: ~300 MB
```

**Tip:** Dùng browser download hoặc wget/curl

---

### Bước 3: Download Sample Data (10 phút)

```bash
cd E:\furniture-2d-to-3d-ai\PlankAssembly

# Download dataset
wget https://manycore-research-azure.kujiale.com/manycore-research/PlankAssembly/data.zip
# Hoặc download bằng browser

# Unzip (2GB data)
unzip data.zip

# Render SVG
python dataset/render_complete_svg.py
```

---

### Bước 4: Run AI! (2 phút)

```bash
conda activate plankassembly
cd E:\furniture-2d-to-3d-ai\PlankAssembly

# Run inference
python trainer_complete.py test \
    --config configs/train_complete.yaml \
    --ckpt_path ../checkpoints/complete.ckpt \
    --trainer.devices 1 \
    --data.test_path rendered_svg_complete

# Đợi ~1-2 phút...
# Output: lightning_logs/version_0/
```

---

### Bước 5: Xem kết quả 3D! (2 phút)

```bash
# Generate HTML visualization
python misc/build_html.py --exp_path lightning_logs/version_0

# Mở file HTML trong browser
start lightning_logs/version_0/index.html
```

**Bạn sẽ thấy:** Interactive 3D model trong browser! 🎉

---

## 🎊 HOÀN TẤT!

Bạn vừa chạy thành công AI 2D→3D cho furniture!

### Next Steps:

1. **Thử với data thật của bạn:**
   - Convert AutoCAD drawings → SVG
   - Run inference
   - Convert output → DXF

2. **Đọc thêm:**
   - [USAGE.md](docs/USAGE.md) - Sử dụng với data thật
   - [README.md](README.md) - Full documentation

3. **Optimize workflow:**
   - Batch processing
   - Automation scripts
   - Quality control

---

## ❓ GẶP VẤN ĐỀ?

**CUDA not available:**
```bash
# Check GPU
nvidia-smi

# Reinstall PyTorch với CUDA
conda install pytorch==1.10.0 cudatoolkit=11.3 -c pytorch
```

**Out of Memory:**
```bash
# Giảm batch size
--data.batch_size 1
```

**Lỗi khác:**
- Xem [TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)
- Hoặc [SETUP.md](docs/SETUP.md)

---

## 🎯 PERFORMANCE EXPECTATIONS

Với setup chuẩn:

| GPU | Speed | VRAM |
|-----|-------|------|
| RTX 3090 | 0.5s/model | 2-3GB |
| RTX 3060 | 1s/model | 2-4GB |
| GTX 1660 Ti | 2s/model | 3-4GB |

**Độ chính xác:** 94.4% (tested trên 26K mẫu)

---

**Happy Building! 🏗️**

Nếu thành công, star repo này và báo kết quả! ⭐
