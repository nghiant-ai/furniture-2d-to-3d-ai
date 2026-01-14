FROM python:3.8-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    wget \
    git \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Install conda
RUN wget -q https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh -O /tmp/miniconda.sh && \
    bash /tmp/miniconda.sh -b -p /opt/conda && \
    rm /tmp/miniconda.sh

ENV PATH="/opt/conda/bin:$PATH"

# Accept conda Terms of Service
RUN conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/main && \
    conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/r

# Set working directory
WORKDIR /app

# Copy PlankAssembly
COPY PlankAssembly /app/PlankAssembly

# Install conda environment
RUN cd /app/PlankAssembly && \
    conda env create --file environment.yml && \
    conda clean -afy

# Copy checkpoints
COPY checkpoints /app/checkpoints

WORKDIR /app/PlankAssembly

# Default command
CMD ["conda", "run", "-n", "plankassembly", "python", "--version"]
