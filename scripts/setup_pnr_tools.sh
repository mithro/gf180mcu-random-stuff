#!/bin/bash
# Script to set up Yosys and OpenROAD tools for place and route

# Exit on error
set -e

VENV_PATH=${1:-../.venv}
VENV_ACTIVATE="$VENV_PATH/bin/activate"

# Ensure virtual environment is active
if [ ! -f "$VENV_ACTIVATE" ]; then
    echo "Error: Virtual environment not found at $VENV_PATH"
    echo "Please run 'make setup' in the root directory first"
    exit 1
fi

# Activate virtual environment
source "$VENV_ACTIVATE"

echo "Setting up place and route tools within the virtual environment..."

# Create a directory for tool installations if it doesn't exist
TOOLS_DIR="$VENV_PATH/share/pnr_tools"
mkdir -p "$TOOLS_DIR"
cd "$TOOLS_DIR"

# Install system dependencies (user will need to enter sudo password)
echo "Checking for system dependencies..."
sudo apt-get update
sudo apt-get install -y build-essential clang bison flex \
    libreadline-dev gawk tcl-dev libffi-dev git \
    graphviz xdot pkg-config python3 libboost-system-dev \
    libboost-python-dev libboost-filesystem-dev zlib1g-dev

# Install Python dependencies
echo "Installing Python package dependencies..."
pip install --upgrade cmake ninja meson swig lark

# Clone and build Yosys if not already installed
if ! which yosys > /dev/null; then
    echo "Building Yosys..."
    if [ ! -d "yosys" ]; then
        git clone https://github.com/YosysHQ/yosys.git
    fi
    cd yosys
    git pull
    make config-gcc
    make -j$(nproc)
    make install PREFIX="$VENV_PATH"
    cd ..
else
    echo "Yosys is already installed."
fi

# Clone and build OpenROAD if not already installed
if ! which openroad > /dev/null; then
    echo "Building OpenROAD..."
    if [ ! -d "OpenROAD" ]; then
        git clone --recursive https://github.com/The-OpenROAD-Project/OpenROAD.git
    fi
    cd OpenROAD
    git pull
    git submodule update --init --recursive
    mkdir -p build
    cd build
    cmake .. -DCMAKE_INSTALL_PREFIX="$VENV_PATH"
    make -j$(nproc)
    make install
    cd ../..
else
    echo "OpenROAD is already installed."
fi

echo "Place and route tools setup complete!"
echo "You can now use 'make lutu-pr' to run the place and route flow for lutu.v"
