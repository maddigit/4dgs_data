# SmokeVDB-3DGS Dataset

**A Multi-View Volumetric Smoke Dataset for 3D Gaussian Splatting**

<p align="center">
  <img src="assets/camera_setup_visualization.png" alt="Camera Setup Visualization" width="800"/>
</p>

<p align="center">
  <em>240 cameras distributed around the volumetric smoke for comprehensive multi-view capture</em>
</p>

[English](#english) | [中文](#中文)

---

## English

### Overview

This dataset provides multi-view rendered images of volumetric smoke effects generated from EmberGen VDB sequences. The dataset is specifically designed for training and evaluating 3D Gaussian Splatting (3DGS) models on dynamic volumetric phenomena.

### Dataset Characteristics

- **Source**: EmberGen-simulated smoke VDB sequences
- **Views**: 240 camera angles per frame
- **Purpose**: 3D Gaussian Splatting reconstruction and training
- **Type**: Volumetric smoke rendering with full camera parameters

### Dataset Structure

```
SmokeVDB-3DGS/
├── data/
│   ├── images/           # Rendered images from 240 camera views
│   │   ├── frame_0000/
│   │   │   ├── cam_000.png
│   │   │   ├── cam_001.png
│   │   │   └── ...
│   │   ├── frame_0001/
│   │   └── ...
│   ├── cameras/          # Camera parameters (intrinsics & extrinsics)
│   │   ├── cameras.json  # All camera parameters
│   │   └── colmap/       # COLMAP-format camera data (optional)
│   └── metadata/         # VDB sequence metadata
│       ├── simulation_params.json
│       └── vdb_info.json
├── scripts/              # Data processing utilities
│   ├── visualize_cameras.py
│   ├── convert_to_colmap.py
│   └── validate_dataset.py
├── docs/                 # Documentation
│   ├── DATA_FORMAT.md
│   └── TRAINING_GUIDE.md
└── examples/             # Usage examples
    └── load_dataset.py
```

### Camera Parameters Format

Camera parameters are stored in `cameras.json` with the following structure:

```json
{
  "camera_model": "PINHOLE",
  "frame_count": 100,
  "cameras_per_frame": 240,
  "frames": [
    {
      "frame_id": 0,
      "cameras": [
        {
          "camera_id": 0,
          "width": 1920,
          "height": 1080,
          "fx": 1234.56,
          "fy": 1234.56,
          "cx": 960.0,
          "cy": 540.0,
          "position": [x, y, z],
          "rotation": [[r11, r12, r13], [r21, r22, r23], [r31, r32, r33]],
          "image_path": "images/frame_0000/cam_000.png"
        }
      ]
    }
  ]
}
```

### Dataset Download

📦 **Training Data Available!**

Download the rendered multi-view images from Baidu Netdisk:

- **Link**: https://pan.baidu.com/s/1SlERxhmB0kwYMOcSJpzaWQ
- **Extraction Code**: `484n`
- **File**: `training_data`

### Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/SmokeVDB-3DGS.git
   cd SmokeVDB-3DGS
   ```

2. **Download the dataset**
   
   Download from Baidu Netdisk (link above) and extract to the project directory:
   ```bash
   # After downloading training_data from Baidu Netdisk
   unzip training_data.zip -d data/
   # Or manually extract to data/images/
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Validate the dataset**
   ```bash
   python scripts/validate_dataset.py
   ```

5. **Visualize camera setup**
   ```bash
   python scripts/visualize_cameras.py --frame 0
   ```

### Training with 3D Gaussian Splatting

This dataset is compatible with the standard [3D Gaussian Splatting](https://github.com/graphdeco-inria/gaussian-splatting) implementation:

```bash
# Convert to COLMAP format (if needed)
python scripts/convert_to_colmap.py

# Train with 3DGS
python train.py -s ./data -m ./output --eval
```

### Data Format Details

See [docs/DATA_FORMAT.md](docs/DATA_FORMAT.md) for detailed specifications.

### Citation

If you use this dataset in your research, please cite:

```bibtex
@dataset{smokevdb3dgs2026,
  title={SmokeVDB-3DGS: A Multi-View Volumetric Smoke Dataset},
  author={Your Name},
  year={2026},
  url={https://github.com/YOUR_USERNAME/SmokeVDB-3DGS}
}
```

### License

This dataset is released under [CC BY 4.0](LICENSE) license.

### Acknowledgments

- EmberGen for volumetric simulation
- 3D Gaussian Splatting team for the reconstruction method

---

## 中文

### 概述

本数据集提供了从 EmberGen VDB 序列生成的体积烟雾效果的多视角渲染图像。该数据集专门为训练和评估动态体积现象的 3D Gaussian Splatting (3DGS) 模型而设计。

<p align="center">
  <img src="assets/camera_setup_visualization.png" alt="相机设置可视化" width="800"/>
</p>

<p align="center">
  <em>240 个相机环绕体积烟雾分布，实现全方位多视角采集</em>
</p>

### 数据集特点

- **数据源**：EmberGen 模拟的烟雾 VDB 序列
- **视角数量**：每帧 240 个相机角度
- **用途**：3D Gaussian Splatting 重建和训练
- **类型**：带完整相机参数的体积烟雾渲染

### 数据集结构

```
SmokeVDB-3DGS/
├── data/
│   ├── images/           # 240 个相机视角的渲染图像
│   │   ├── frame_0000/
│   │   │   ├── cam_000.png
│   │   │   ├── cam_001.png
│   │   │   └── ...
│   │   ├── frame_0001/
│   │   └── ...
│   ├── cameras/          # 相机参数（内参和外参）
│   │   ├── cameras.json  # 所有相机参数
│   │   └── colmap/       # COLMAP 格式的相机数据（可选）
│   └── metadata/         # VDB 序列元数据
│       ├── simulation_params.json
│       └── vdb_info.json
├── scripts/              # 数据处理工具
│   ├── visualize_cameras.py
│   ├── convert_to_colmap.py
│   └── validate_dataset.py
├── docs/                 # 文档
│   ├── DATA_FORMAT.md
│   └── TRAINING_GUIDE.md
└── examples/             # 使用示例
    └── load_dataset.py
```

### 相机参数格式

相机参数存储在 `cameras.json` 中，结构如下：

```json
{
  "camera_model": "PINHOLE",
  "frame_count": 100,
  "cameras_per_frame": 240,
  "frames": [
    {
      "frame_id": 0,
      "cameras": [
        {
          "camera_id": 0,
          "width": 1920,
          "height": 1080,
          "fx": 1234.56,
          "fy": 1234.56,
          "cx": 960.0,
          "cy": 540.0,
          "position": [x, y, z],
          "rotation": [[r11, r12, r13], [r21, r22, r23], [r31, r32, r33]],
          "image_path": "images/frame_0000/cam_000.png"
        }
      ]
    }
  ]
}
```

### 数据集下载

📦 **训练数据已发布！**

从百度网盘下载渲染的多视角图像：

- **下载链接**: https://pan.baidu.com/s/1SlERxhmB0kwYMOcSJpzaWQ
- **提取码**: `484n`
- **文件名**: `training_data`

### 快速开始

1. **克隆仓库**
   ```bash
   git clone https://github.com/YOUR_USERNAME/SmokeVDB-3DGS.git
   cd SmokeVDB-3DGS
   ```

2. **下载数据集**
   
   从百度网盘下载（上方链接）并解压到项目目录：
   ```bash
   # 从百度网盘下载 training_data 后
   unzip training_data.zip -d data/
   # 或手动解压到 data/images/ 目录
   ```

3. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

4. **验证数据集**
   ```bash
   python scripts/validate_dataset.py
   ```

5. **可视化相机设置**
   ```bash
   python scripts/visualize_cameras.py --frame 0
   ```

### 使用 3D Gaussian Splatting 训练

本数据集与标准的 [3D Gaussian Splatting](https://github.com/graphdeco-inria/gaussian-splatting) 实现兼容：

```bash
# 转换为 COLMAP 格式（如需要）
python scripts/convert_to_colmap.py

# 使用 3DGS 训练
python train.py -s ./data -m ./output --eval
```

### 数据格式详情

详细规范请参阅 [docs/DATA_FORMAT.md](docs/DATA_FORMAT.md)。

### 引用

如果您在研究中使用本数据集，请引用：

```bibtex
@dataset{smokevdb3dgs2026,
  title={SmokeVDB-3DGS: A Multi-View Volumetric Smoke Dataset},
  author={Your Name},
  year={2026},
  url={https://github.com/YOUR_USERNAME/SmokeVDB-3DGS}
}
```

### 许可证

本数据集基于 [CC BY 4.0](LICENSE) 许可证发布。

### 致谢

- EmberGen 提供体积模拟
- 3D Gaussian Splatting 团队提供重建方法

---

## Contact

For questions or issues, please open an issue on GitHub or contact [your.email@example.com]
