#!/bin/bash
# Script tự động download pretrained models cho PlankAssembly

echo "======================================"
echo "PlankAssembly Model Downloader"
echo "======================================"
echo ""

# Create checkpoints directory
mkdir -p ../checkpoints
cd ../checkpoints

echo "Downloading models..."
echo ""

# Model 1: Complete (visible + hidden lines) - BEST
echo "[1/3] Downloading Complete model (94.4% accuracy)..."
wget -O complete.ckpt \
    "https://manycore-research-azure.kujiale.com/manycore-research/PlankAssembly/models/line_complete-checkpoint_999-precision=0.944-recall=0.934-f1=0.938.ckpt" \
    2>&1 | grep --line-buffered "%" | sed -u -e "s,\.,,g" | awk '{printf("\b\b\b\b%4s", $2)}'

echo ""
echo "✓ Complete model downloaded!"
echo ""

# Model 2: Visible only
echo "[2/3] Downloading Visible-only model (86.0% accuracy)..."
wget -O visible.ckpt \
    "https://manycore-research-azure.kujiale.com/manycore-research/PlankAssembly/models/line_visible-checkpoint_999-precision=0.860-recall=0.843-f1=0.847.ckpt" \
    2>&1 | grep --line-buffered "%" | sed -u -e "s,\.,,g" | awk '{printf("\b\b\b\b%4s", $2)}'

echo ""
echo "✓ Visible-only model downloaded!"
echo ""

# Model 3: Sideface
echo "[3/3] Downloading Sideface model (94.4% accuracy)..."
wget -O sideface.ckpt \
    "https://manycore-research-azure.kujiale.com/manycore-research/PlankAssembly/models/sideface-checkpoint_999-precision=0.944-recall=0.938-f1=0.939.ckpt" \
    2>&1 | grep --line-buffered "%" | sed -u -e "s,\.,,g" | awk '{printf("\b\b\b\b%4s", $2)}'

echo ""
echo "✓ Sideface model downloaded!"
echo ""

# Show summary
echo "======================================"
echo "Download Complete!"
echo "======================================"
echo ""
ls -lh
echo ""
echo "Models saved to: $(pwd)"
echo ""
echo "Next steps:"
echo "  1. cd ../PlankAssembly"
echo "  2. conda activate plankassembly"
echo "  3. python trainer_complete.py test --ckpt_path ../checkpoints/complete.ckpt ..."
echo ""
