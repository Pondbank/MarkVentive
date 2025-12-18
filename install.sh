# Update system
sudo apt update && sudo apt upgrade -y

# Install system dependencies
sudo apt install -y python3-pip python3-dev build-essential \
libgl1-mesa-dev libgles2-mesa-dev \
libgstreamer1.0-0 gstreamer1.0-plugins-base gstreamer1.0-plugins-good \
gstreamer1.0-plugins-bad gstreamer1.0-plugins-ugly \
git xclip xsel ffmpeg pkg-config nano

# Upgrade pip
python3 -m pip install --upgrade pip setuptools wheel

# Install Kivy, examples, Matplotlib, and Kivy Garden
python3 -m pip install "kivy[base]" kivy_examples matplotlib kivy-garden

# Install matplotlib for Kivy Garden
garden install matplotlib

# Create project folder
mkdir -p ~/technam_mb
cd ~/technam_mb

# Download the ready-to-run Tecnam M&B Kivy app
wget https://raw.githubusercontent.com/Pondbank/MarkVentive/main/Main.py -O main.py

# Run the app
python3 main.py
