# Data Format Specification

## Overview

This document describes the detailed data format for the SmokeVDB-3DGS dataset.

## Directory Structure

```
data/
├── images/              # Rendered images organized by frame
├── cameras/             # Camera parameter files
└── metadata/            # VDB and simulation metadata
```

## Image Data

### Organization

Images are organized hierarchically by frame and camera:

```
images/
├── frame_0000/
│   ├── cam_000.png
│   ├── cam_001.png
│   ├── ...
│   └── cam_239.png
├── frame_0001/
│   ├── cam_000.png
│   └── ...
└── frame_NNNN/
```

### Image Specifications

- **Format**: PNG (supports transparency for smoke rendering)
- **Resolution**: Configurable (e.g., 1920×1080, 2048×2048)
- **Channels**: RGBA
  - RGB: Color information
  - Alpha: Opacity/transparency (important for volumetric effects)
- **Bit Depth**: 8-bit per channel (or 16-bit for higher quality)

### Naming Convention

- Frame folders: `frame_XXXX` (zero-padded 4 digits)
- Camera images: `cam_XXX.png` (zero-padded 3 digits)
- Camera IDs range from 000 to 239 (240 cameras total)

## Camera Parameters

### cameras.json Format

The main camera parameter file uses JSON format with the following structure:

```json
{
  "camera_model": "PINHOLE",
  "frame_count": 100,
  "cameras_per_frame": 240,
  "image_width": 1920,
  "image_height": 1080,
  "frames": [
    {
      "frame_id": 0,
      "timestamp": 0.0,
      "cameras": [
        {
          "camera_id": 0,
          "width": 1920,
          "height": 1080,
          "fx": 1234.5678,
          "fy": 1234.5678,
          "cx": 960.0,
          "cy": 540.0,
          "k1": 0.0,
          "k2": 0.0,
          "p1": 0.0,
          "p2": 0.0,
          "position": [x, y, z],
          "rotation": [
            [r11, r12, r13],
            [r21, r22, r23],
            [r31, r32, r33]
          ],
          "quaternion": [qw, qx, qy, qz],
          "image_path": "images/frame_0000/cam_000.png"
        }
      ]
    }
  ]
}
```

### Parameter Definitions

#### Intrinsic Parameters

- **fx, fy**: Focal length in pixels (x and y directions)
- **cx, cy**: Principal point coordinates (image center)
- **k1, k2**: Radial distortion coefficients
- **p1, p2**: Tangential distortion coefficients
- **width, height**: Image dimensions in pixels

#### Extrinsic Parameters

- **position**: Camera position in world coordinates [x, y, z]
- **rotation**: 3×3 rotation matrix (camera to world)
- **quaternion**: Alternative rotation representation [w, x, y, z]

### Coordinate System

- **World Space**: Right-handed coordinate system
  - +X: Right
  - +Y: Up
  - +Z: Forward (camera looks at -Z)
- **Camera Space**: Standard computer vision convention
  - +X: Right
  - +Y: Down
  - +Z: Forward (viewing direction)

### Camera Distribution

The 240 cameras are typically distributed as:
- **Spherical arrangement**: Cameras positioned on a sphere around the smoke volume
- **Elevation levels**: Multiple elevation angles (e.g., 8 levels)
- **Azimuth angles**: Evenly distributed around the volume (e.g., 30 per level)
- **Distance**: Consistent distance from the volume center

## Metadata Files

### simulation_params.json

Contains EmberGen simulation parameters:

```json
{
  "simulation_software": "EmberGen",
  "version": "1.1.0",
  "vdb_format": "OpenVDB",
  "grid_resolution": [256, 256, 256],
  "voxel_size": 0.01,
  "simulation_time": 5.0,
  "timestep": 0.04,
  "frame_rate": 24,
  "total_frames": 120,
  "emitter_type": "sphere",
  "temperature_range": [300, 1500],
  "density_range": [0.0, 1.0],
  "velocity_scale": 1.0,
  "buoyancy": 2.0,
  "smoke_properties": {
    "color": [0.8, 0.8, 0.8],
    "opacity": 0.5,
    "scattering": 0.8
  }
}
```

### vdb_info.json

Contains VDB sequence metadata:

```json
{
  "vdb_files": ["smoke_0000.vdb", "smoke_0001.vdb"],
  "grids": ["density", "temperature", "velocity"],
  "bounding_box": {
    "min": [-1.0, -1.0, -1.0],
    "max": [1.0, 1.0, 1.0]
  },
  "transform": {
    "scale": [1.0, 1.0, 1.0],
    "rotation": [0.0, 0.0, 0.0],
    "translation": [0.0, 0.0, 0.0]
  }
}
```

## COLMAP Format (Optional)

For compatibility with COLMAP and standard 3DGS pipelines:

```
cameras/colmap/
├── cameras.txt          # Camera intrinsics
├── images.txt           # Image list with extrinsics
└── points3D.txt         # 3D points (if available)
```

### cameras.txt Format

```
# Camera list with one line per camera:
# CAMERA_ID, MODEL, WIDTH, HEIGHT, PARAMS[]
1 PINHOLE 1920 1080 1234.5678 1234.5678 960.0 540.0
```

### images.txt Format

```
# Image list with two lines per image:
# IMAGE_ID, QW, QX, QY, QZ, TX, TY, TZ, CAMERA_ID, NAME
# POINTS2D[] as (X, Y, POINT3D_ID)
1 0.9999 0.0001 0.0001 0.0001 1.2345 2.3456 3.4567 1 images/frame_0000/cam_000.png
```

## Data Validation

### Checklist

- [ ] All camera IDs are unique per frame
- [ ] Image paths exist and are accessible
- [ ] Rotation matrices are orthonormal
- [ ] Quaternions are normalized
- [ ] Image dimensions match camera parameters
- [ ] Frame IDs are sequential
- [ ] All JSON files are valid
- [ ] Alpha channel is present in images

### Validation Script

Use the provided validation script:

```bash
python scripts/validate_dataset.py --data_dir ./data
```

## File Size Estimates

For a typical dataset:
- **Single image** (1920×1080 PNG): ~2-5 MB
- **Single frame** (240 images): ~480-1200 MB
- **100 frames**: ~48-120 GB
- **Camera parameters**: ~50-100 MB

## Recommended Data Storage

For large datasets:
- Use **Git LFS** for binary files (images)
- Store camera parameters directly in Git
- Provide download links for image data
- Consider dataset splits (train/val/test)

## Extensions

The format can be extended with:
- **Depth maps**: For ground-truth depth
- **Optical flow**: For motion analysis
- **Segmentation masks**: For volume boundaries
- **HDR images**: For high dynamic range
- **Multi-spectral data**: For advanced rendering
