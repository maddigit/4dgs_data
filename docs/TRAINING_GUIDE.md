# Training Guide

## Training with 3D Gaussian Splatting

This guide explains how to use the SmokeVDB-3DGS dataset with the original 3D Gaussian Splatting implementation.

## Prerequisites

### Software Requirements

- Python 3.8+
- CUDA 11.8+ (for GPU training)
- Git

### Install 3D Gaussian Splatting

```bash
# Clone the official 3DGS repository
git clone https://github.com/graphdeco-inria/gaussian-splatting.git --recursive
cd gaussian-splatting

# Create conda environment
conda env create --file environment.yml
conda activate gaussian_splatting

# Install additional dependencies
pip install plyfile tqdm
```

## Dataset Preparation

### Option 1: Use Native Format

Convert the dataset to COLMAP format for compatibility:

```bash
cd SmokeVDB-3DGS
python scripts/convert_to_colmap.py --input data/cameras/cameras.json --output data/cameras/colmap
```

This will create:
- `cameras.txt`: Camera intrinsics
- `images.txt`: Camera extrinsics and image paths
- `points3D.txt`: Empty file (can be populated with SfM)

### Option 2: Direct Loading

Modify the 3DGS data loader to directly read `cameras.json` format (see `examples/load_dataset.py`).

## Training Process

### Basic Training

```bash
cd gaussian-splatting

# Train on the dataset
python train.py \
  -s /path/to/SmokeVDB-3DGS/data \
  -m /path/to/output/model \
  --iterations 30000 \
  --test_iterations 7000 15000 30000 \
  --save_iterations 7000 15000 30000 \
  --eval
```

### Recommended Parameters for Smoke

Since smoke is semi-transparent and volumetric, adjust parameters:

```bash
python train.py \
  -s /path/to/SmokeVDB-3DGS/data \
  -m /path/to/output/smoke_model \
  --iterations 30000 \
  --densify_grad_threshold 0.0001 \
  --densification_interval 100 \
  --opacity_reset_interval 3000 \
  --densify_from_iter 500 \
  --densify_until_iter 15000 \
  --sh_degree 3 \
  --lambda_dssim 0.2 \
  --eval
```

### Parameter Explanations

- `--densify_grad_threshold 0.0001`: Lower threshold for finer details
- `--densification_interval 100`: More frequent densification
- `--opacity_reset_interval 3000`: Reset opacity to handle semi-transparency
- `--sh_degree 3`: Higher spherical harmonics for view-dependent effects
- `--lambda_dssim 0.2`: Balance between L1 and SSIM loss

## Training on Frame Sequences

For training on individual frames (static smoke snapshots):

```bash
# Train on a specific frame
python train.py \
  -s /path/to/SmokeVDB-3DGS/data \
  --source_path images/frame_0050 \
  -m /path/to/output/frame_0050 \
  --iterations 30000
```

For temporal sequences, consider:
- Training separate models per frame
- Using 4D Gaussian Splatting variants
- Implementing temporal consistency losses

## Evaluation

### Render Test Views

```bash
python render.py \
  -m /path/to/output/smoke_model \
  --skip_train \
  --skip_video
```

### Compute Metrics

```bash
python metrics.py \
  -m /path/to/output/smoke_model
```

This will output:
- **PSNR**: Peak Signal-to-Noise Ratio
- **SSIM**: Structural Similarity Index
- **LPIPS**: Learned Perceptual Image Patch Similarity

## Troubleshooting

### Issue: Smoke appears solid

**Solution**: Lower `densify_grad_threshold` and increase `opacity_reset_interval`

### Issue: Missing fine details

**Solution**: 
- Increase `--densify_until_iter`
- Decrease `--densify_grad_threshold`
- Increase `--sh_degree`

### Issue: Training is slow

**Solution**:
- Reduce `--iterations`
- Use fewer cameras (sample every Nth camera)
- Reduce image resolution

### Issue: Out of memory

**Solution**:
- Reduce image resolution
- Use fewer cameras per frame
- Decrease `--densify_until_iter`

## Advanced: Custom Data Loader

For better integration, create a custom data loader:

```python
# scene/dataset_readers.py

def readSmokeVDBCameras(path):
    """Read cameras from SmokeVDB-3DGS format"""
    import json
    
    with open(os.path.join(path, "cameras/cameras.json"), 'r') as f:
        cam_data = json.load(f)
    
    cam_infos = []
    for frame in cam_data['frames']:
        for cam in frame['cameras']:
            # Convert to 3DGS camera format
            R = np.array(cam['rotation'])
            T = np.array(cam['position'])
            
            cam_info = CameraInfo(
                uid=cam['camera_id'],
                R=R,
                T=T,
                FovY=focal2fov(cam['fy'], cam['height']),
                FovX=focal2fov(cam['fx'], cam['width']),
                image=Image.open(os.path.join(path, cam['image_path'])),
                image_path=cam['image_path'],
                image_name=f"cam_{cam['camera_id']:03d}",
                width=cam['width'],
                height=cam['height']
            )
            cam_infos.append(cam_info)
    
    return cam_infos
```

## Performance Optimization

### Multi-GPU Training

For faster training on multiple GPUs:

```bash
# Not officially supported, but can implement custom distributed training
# Or train multiple frames in parallel on different GPUs
```

### Resolution Scheduling

Start with lower resolution, increase gradually:

```python
# Modify train.py to support resolution scheduling
# Start: 512x512 (0-10k iterations)
# Mid: 1024x1024 (10k-20k iterations)  
# Final: 1920x1080 (20k-30k iterations)
```

## Expected Results

### Training Time

- **Single frame (240 views)**: ~2-3 hours (RTX 4090)
- **100 frames**: ~200-300 hours (or parallel training)

### Quality Metrics (Target)

- **PSNR**: 28-35 dB (depending on smoke complexity)
- **SSIM**: 0.90-0.96
- **LPIPS**: 0.05-0.15

### Model Size

- **Gaussian count**: 500k-2M (depending on smoke detail)
- **Model file**: 50-200 MB per frame

## Visualization

### Real-time Viewer

Use the official viewer:

```bash
# Install viewer
pip install gaussian-splatting-viewer

# Launch viewer
python viewer.py -m /path/to/output/smoke_model
```

### Export to Video

```bash
python render.py \
  -m /path/to/output/smoke_model \
  --skip_train
```

Then use FFmpeg to create video:

```bash
ffmpeg -framerate 30 -i renders/frame_%04d.png -c:v libx264 -pix_fmt yuv420p output.mp4
```

## Citation

If you use this training guide or achieve good results, please cite both the dataset and the original 3DGS paper:

```bibtex
@article{kerbl3Dgaussians,
  title={3D Gaussian Splatting for Real-Time Radiance Field Rendering},
  author={Kerbl, Bernhard and Kopanas, Georgios and Leimk{\"u}hler, Thomas and Drettakis, George},
  journal={ACM Transactions on Graphics},
  volume={42},
  number={4},
  year={2023}
}

@dataset{smokevdb3dgs2026,
  title={SmokeVDB-3DGS: A Multi-View Volumetric Smoke Dataset},
  author={Your Name},
  year={2026}
}
```

## Support

For training issues:
- Check [3DGS GitHub Issues](https://github.com/graphdeco-inria/gaussian-splatting/issues)
- Open an issue in this repository for dataset-specific problems
