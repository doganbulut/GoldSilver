#!/bin/bash

# GoldSilver Monitor Deployment Script for Raspberry Pi

echo "Starting deployment..."

# 1. Update system (Optional but recommended)
# sudo apt-get update

# 2. Check Python 3
if ! command -v python3 &> /dev/null
then
    echo "Python3 could not be found. Installing..."
    sudo apt-get install python3 python3-pip python3-venv -y
fi

# 3. Create Virtual Environment
echo "Creating virtual environment 'venv'..."
rm -rf venv
python3 -m venv venv

# 4. Activate Venv
source venv/bin/activate

# 5. Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# 6. Install Dependencies
echo "Installing dependencies (This may take a while heavily on Pi 1)..."
# Using --prefer-binary to avoid compiling pandas if possible
pip install -r requirements.txt --prefer-binary

# 7. Setup Systemd Service
echo "Setting up Systemd Service..."
sudo cp goldsilver.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable goldsilver.service
sudo systemctl restart goldsilver.service

echo "Deployment complete!"
echo "Service is running. Application available at port 5000"
echo "Check status with: sudo systemctl status goldsilver.service"
