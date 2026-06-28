"""
Convert SmokeVDB-3DGS camera format to COLMAP format

Usage:
    python convert_to_colmap.py --input ../data/cameras/cameras.json --output ../data/cameras/colmap
"""

import json
import argparse
import numpy as np
from pathlib import Path


def rotation_matrix_to_quaternion(R):
    """
    Convert rotation matrix to quaternion (w, x, y, z)

    Args:
        R: 3x3 rotation matrix

    Returns:
        Quaternion as (w, x, y, z)
    """
    R = np.array(R)

    trace = np.trace(R)

    if trace > 0:
        s = 0.5 / np.sqrt(trace + 1.0)
        w = 0.25 / s
        x = (R[2, 1] - R[1, 2]) * s
        y = (R[0, 2] - R[2, 0]) * s
        z = (R[1, 0] - R[0, 1]) * s
    elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]:
        s = 2.0 * np.sqrt(1.0 + R[0, 0] - R[1, 1] - R[2, 2])
        w = (R[2, 1] - R[1, 2]) / s
        x = 0.25 * s
        y = (R[0, 1] + R[1, 0]) / s
        z = (R[0, 2] + R[2, 0]) / s
    elif R[1, 1] > R[2, 2]:
        s = 2.0 * np.sqrt(1.0 + R[1, 1] - R[0, 0] - R[2, 2])
        w = (R[0, 2] - R[2, 0]) / s
        x = (R[0, 1] + R[1, 0]) / s
        y = 0.25 * s
        z = (R[1, 2] + R[2, 1]) / s
    else:
        s = 2.0 * np.sqrt(1.0 + R[2, 2] - R[0, 0] - R[1, 1])
        w = (R[1, 0] - R[0, 1]) / s
        x = (R[0, 2] + R[2, 0]) / s
        y = (R[1, 2] + R[2, 1]) / s
        z = 0.25 * s

    return np.array([w, x, y, z])


def convert_to_colmap(input_file: str, output_dir: str, frame_id: int = None):
    """
    Convert cameras.json to COLMAP format

    Args:
        input_file: Path to cameras.json
        output_dir: Output directory for COLMAP files
        frame_id: Specific frame to convert (None = all frames)
    """
    # Load camera data
    with open(input_file, 'r') as f:
        data = json.load(f)

    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # Determine which frames to process
    if frame_id is not None:
        frames = [data['frames'][frame_id]]
    else:
        frames = data['frames']

    # Open output files
    cameras_file = output_path / 'cameras.txt'
    images_file = output_path / 'images.txt'
    points_file = output_path / 'points3D.txt'

    # Write cameras.txt
    with open(cameras_file, 'w') as f:
        f.write("# Camera list with one line of data per camera:\n")
        f.write("#   CAMERA_ID, MODEL, WIDTH, HEIGHT, PARAMS[]\n")
        f.write("# Number of cameras: 1\n")

        # Assuming all cameras have same intrinsics (take first camera)
        first_cam = frames[0]['cameras'][0]
        f.write(f"1 PINHOLE {first_cam['width']} {first_cam['height']} "
                f"{first_cam['fx']} {first_cam['fy']} "
                f"{first_cam['cx']} {first_cam['cy']}\n")

    # Write images.txt
    image_id = 1
    with open(images_file, 'w') as f:
        f.write("# Image list with two lines of data per image:\n")
        f.write("#   IMAGE_ID, QW, QX, QY, QZ, TX, TY, TZ, CAMERA_ID, NAME\n")
        f.write("#   POINTS2D[] as (X, Y, POINT3D_ID)\n")
        f.write(f"# Number of images: {len(frames) * len(frames[0]['cameras'])}\n")

        for frame in frames:
            for cam in frame['cameras']:
                # Convert rotation matrix to quaternion
                R = np.array(cam['rotation'])

                # COLMAP uses camera-to-world, need to check convention
                # If your rotation is world-to-camera, invert it
                q = rotation_matrix_to_quaternion(R.T)  # Transpose for world-to-camera

                # Position (camera center in world coordinates)
                t = np.array(cam['position'])

                # COLMAP uses world-to-camera transformation
                # t_colmap = -R^T @ t
                t_colmap = -R.T @ t

                # Write image line
                f.write(f"{image_id} {q[0]} {q[1]} {q[2]} {q[3]} "
                       f"{t_colmap[0]} {t_colmap[1]} {t_colmap[2]} "
                       f"1 {cam['image_path']}\n")

                # Empty line for POINTS2D (no 2D-3D correspondences)
                f.write("\n")

                image_id += 1

    # Write empty points3D.txt
    with open(points_file, 'w') as f:
        f.write("# 3D point list with one line of data per point:\n")
        f.write("#   POINT3D_ID, X, Y, Z, R, G, B, ERROR, "
                "TRACK[] as (IMAGE_ID, POINT2D_IDX)\n")
        f.write("# Number of points: 0\n")

    print(f"COLMAP files written to {output_dir}")
    print(f"  - cameras.txt: 1 camera model")
    print(f"  - images.txt: {image_id-1} images")
    print(f"  - points3D.txt: 0 points (empty)")


def main():
    parser = argparse.ArgumentParser(
        description='Convert SmokeVDB-3DGS camera format to COLMAP'
    )
    parser.add_argument('--input', type=str, required=True,
                       help='Path to cameras.json')
    parser.add_argument('--output', type=str, required=True,
                       help='Output directory for COLMAP files')
    parser.add_argument('--frame', type=int, default=None,
                       help='Convert specific frame only (default: all frames)')

    args = parser.parse_args()

    try:
        convert_to_colmap(args.input, args.output, args.frame)
        print("\nConversion completed successfully!")
        print("\nTo use with 3D Gaussian Splatting:")
        print("  python train.py -s /path/to/data -m ./output")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
