"""
Visualize camera setup for SmokeVDB-3DGS dataset

Usage:
    python visualize_cameras.py --frame 0
    python visualize_cameras.py --frame 0 --save camera_setup.png
"""

import json
import argparse
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from pathlib import Path


def load_cameras(camera_file: str, frame_id: int):
    """Load camera parameters from JSON file"""
    with open(camera_file, 'r') as f:
        data = json.load(f)

    if frame_id >= len(data['frames']):
        raise ValueError(f"Frame {frame_id} not found. Available: 0-{len(data['frames'])-1}")

    return data['frames'][frame_id]


def plot_camera_frustum(ax, position, rotation, scale=0.2, color='blue'):
    """Plot a camera frustum"""
    # Camera frustum corners in camera space
    corners = np.array([
        [0, 0, 0],
        [-1, -1, 1],
        [1, -1, 1],
        [1, 1, 1],
        [-1, 1, 1]
    ]) * scale

    # Transform to world space
    R = np.array(rotation)
    t = np.array(position)

    corners_world = (R @ corners.T).T + t

    # Draw frustum edges
    edges = [
        (0, 1), (0, 2), (0, 3), (0, 4),  # From apex to corners
        (1, 2), (2, 3), (3, 4), (4, 1)   # Rectangle at far plane
    ]

    for start, end in edges:
        ax.plot3D(*zip(corners_world[start], corners_world[end]),
                  color=color, alpha=0.3, linewidth=0.5)


def visualize_cameras(camera_file: str, frame_id: int = 0,
                     save_path: str = None, show_frustums: bool = False):
    """
    Visualize camera distribution in 3D space

    Args:
        camera_file: Path to cameras.json
        frame_id: Frame to visualize
        save_path: Path to save figure (optional)
        show_frustums: Whether to draw camera frustums
    """
    # Load data
    frame_data = load_cameras(camera_file, frame_id)
    cameras = frame_data['cameras']

    # Extract positions
    positions = np.array([cam['position'] for cam in cameras])

    # Create figure with multiple views
    fig = plt.figure(figsize=(16, 12))

    # 3D view
    ax1 = fig.add_subplot(221, projection='3d')
    ax1.scatter(positions[:, 0], positions[:, 1], positions[:, 2],
                c=np.arange(len(positions)), cmap='viridis',
                marker='o', s=30, alpha=0.7)

    # Plot volume center
    ax1.scatter([0], [0], [0], c='red', marker='*', s=300,
                label='Volume Center', edgecolors='black', linewidths=2)

    # Draw sample frustums
    if show_frustums:
        step = max(1, len(cameras) // 24)  # Show ~24 frustums
        for i in range(0, len(cameras), step):
            plot_camera_frustum(ax1, cameras[i]['position'],
                              cameras[i]['rotation'], scale=0.3)

    ax1.set_xlabel('X (m)', fontsize=10)
    ax1.set_ylabel('Y (m)', fontsize=10)
    ax1.set_zlabel('Z (m)', fontsize=10)
    ax1.set_title(f'3D Camera Distribution - Frame {frame_id}', fontsize=12)
    ax1.legend()

    # Set equal aspect ratio
    max_range = np.max(np.abs(positions)) * 1.1
    ax1.set_xlim([-max_range, max_range])
    ax1.set_ylim([-max_range, max_range])
    ax1.set_zlim([-max_range, max_range])

    # Top view (XZ plane)
    ax2 = fig.add_subplot(222)
    ax2.scatter(positions[:, 0], positions[:, 2],
                c=np.arange(len(positions)), cmap='viridis',
                marker='o', s=30, alpha=0.7)
    ax2.scatter([0], [0], c='red', marker='*', s=300,
                edgecolors='black', linewidths=2)
    ax2.set_xlabel('X (m)')
    ax2.set_ylabel('Z (m)')
    ax2.set_title('Top View (XZ plane)')
    ax2.grid(True, alpha=0.3)
    ax2.axis('equal')

    # Side view (XY plane)
    ax3 = fig.add_subplot(223)
    ax3.scatter(positions[:, 0], positions[:, 1],
                c=np.arange(len(positions)), cmap='viridis',
                marker='o', s=30, alpha=0.7)
    ax3.scatter([0], [0], c='red', marker='*', s=300,
                edgecolors='black', linewidths=2)
    ax3.set_xlabel('X (m)')
    ax3.set_ylabel('Y (m)')
    ax3.set_title('Side View (XY plane)')
    ax3.grid(True, alpha=0.3)
    ax3.axis('equal')

    # Front view (YZ plane)
    ax4 = fig.add_subplot(224)
    ax4.scatter(positions[:, 2], positions[:, 1],
                c=np.arange(len(positions)), cmap='viridis',
                marker='o', s=30, alpha=0.7)
    ax4.scatter([0], [0], c='red', marker='*', s=300,
                edgecolors='black', linewidths=2)
    ax4.set_xlabel('Z (m)')
    ax4.set_ylabel('Y (m)')
    ax4.set_title('Front View (YZ plane)')
    ax4.grid(True, alpha=0.3)
    ax4.axis('equal')

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Figure saved to {save_path}")

    plt.show()

    # Print statistics
    print(f"\nCamera Statistics:")
    print(f"  Total cameras: {len(positions)}")
    print(f"  Position range:")
    print(f"    X: [{positions[:, 0].min():.3f}, {positions[:, 0].max():.3f}]")
    print(f"    Y: [{positions[:, 1].min():.3f}, {positions[:, 1].max():.3f}]")
    print(f"    Z: [{positions[:, 2].min():.3f}, {positions[:, 2].max():.3f}]")

    # Camera distances from origin
    distances = np.linalg.norm(positions, axis=1)
    print(f"  Distance from origin:")
    print(f"    Mean: {distances.mean():.3f} m")
    print(f"    Std: {distances.std():.3f} m")
    print(f"    Range: [{distances.min():.3f}, {distances.max():.3f}]")


def main():
    parser = argparse.ArgumentParser(description='Visualize camera distribution')
    parser.add_argument('--camera_file', type=str,
                       default='../data/cameras/cameras.json',
                       help='Path to cameras.json file')
    parser.add_argument('--frame', type=int, default=0,
                       help='Frame ID to visualize')
    parser.add_argument('--save', type=str, default=None,
                       help='Path to save the figure')
    parser.add_argument('--frustums', action='store_true',
                       help='Draw camera frustums (may be slow)')

    args = parser.parse_args()

    try:
        visualize_cameras(args.camera_file, args.frame,
                         args.save, args.frustums)
    except FileNotFoundError:
        print(f"Error: Camera file not found at {args.camera_file}")
        print("Please adjust the --camera_file path")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
