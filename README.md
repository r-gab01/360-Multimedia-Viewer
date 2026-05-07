# 360° Multimedia Viewer

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![OpenCV](https://img.shields.io/badge/opencv-%23white.svg?style=for-the-badge&logo=opencv&logoColor=white)
![NumPy](https://img.shields.io/badge/numpy-%23013243.svg?style=for-the-badge&logo=numpy&logoColor=white)

A Python desktop application to navigate 360-degree equirectangular images and videos using spherical-to-planar inverse mapping.

> **Demo Preview**:
> <img width="887" height="562" alt="Screenshot 2026-05-07 155137" src="https://github.com/user-attachments/assets/b5e4d368-ec84-4f4e-9a28-36bd89e88f9b" />
> https://github.com/user-attachments/assets/0a81996a-f01a-4c78-a47e-9ebcae5f04d5


## 📖 Overview
This project implements a navigation system for panoramic media. It corrects the distortions of an equirectangular image through geometric transformations, generating a distortion-free planar projection. 

It uses **Inverse Mapping** with bilinear interpolation: starting from a planar output image and mapping it back to the corresponding pixels of the 360° input sphere using spherical coordinates and rotation matrices.

## ✨ Features
- **360° Navigation**: Look around using keyboard controls (Up/Down/Left/Right).
- **Dynamic FOV Zoom**: Zoom in and out dynamically by altering the Field of View.
- **Video & Image Support**: Fully compatible with panoramic `.png`, `.jpg` and `.mp4` files.
- **GUI Options**: Change aspect ratio (16:9, 4:3, 1:1) and window resolution directly from the menu.
- **Optimized Video Tool**: Includes a secondary script (`video_tool.py`) purely relying on OpenCV for high-fps video rendering.

## 🛠️ Controls
- `W` `A` `S` `D`: Rotate the camera view.
- `+` / `-`: Zoom in / Zoom out (adjust FOV).
- `Space`: Play/Pause video.
- `R`: Restart video.
- `Esc`: Quit application.

## 🚀 Installation & Usage

### Option 1: Run from Source
1. Clone the repository:
   ```bash
   git clone https://github.com/your-username/360-Multimedia-Viewer.git
   cd 360-Multimedia-Viewer
   ```
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the main application:
   ```bash
   python src/multimedia_tool.py
   ```

### Option 2: Build your own Executable
If you don't want to rely on Python, you can build a standalone executable:
```bash
python src/build_multimedia_tool.py
```
This will generate a `.exe` (or `.app` on macOS) inside the `dist/` folder that can be run on any machine without installing Python.

## 👥 Authors
- **Gabriele Richiusa**
- **Michele Giacomarra**
- **Salvatore Di Gangi**

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
