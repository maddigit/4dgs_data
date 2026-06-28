"""
Load and visualize SmokeVDB-3DGS dataset

This example demonstrates how to load the camera parameters and images
from the SmokeVDB-3DGS dataset format.
"""

import json
import os
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple
import matplotlib.pyplot as plt
from PIL import Image


class SmokeVDBDataset:
    """Dataset loader for SmokeVDB-3DGS format"""

    def __init__(self, data_root: str):
        """
        Initialize dataset loader

        Args:
            data_root: Path to the data directory
        """
        self.data_root = Path(data_root)
        self.cameras_file = self.data_root / "cameras" / "cameras.json"
        self.images_dir = self.data_root / "images"

        # Load camera data
        with open(self.cameras_file, 'r') as f:
            self.camera_data = json.load(f)

        self.frame_count = self.camera_data['frame_count']
        self.cameras_per_frame = self.camera_data['cameras_per_frame']

    def get_frame_count(self) -> int:
        """Get total number of frames"""
        return self.frame_count

    def get_cameras_per_frame(self) -> int:
        """Get number of cameras per frame"""
        return self.cameras_per_frame

    def get_frame(self, frame_id: int) -> Dict:
        """
        Get all cameras for a specific frame

        Args:
            frame_id: Frame index

        Returns:
            Dictionary containing frame data and cameras
        """
        if frame_id >= self.frame_count:
            raise ValueError(f"Frame {frame_id} out of range [0, {self.frame_count-1}]")

        return self.camera_data['frames'][frame_id]

    def get_camera(self, frame_id: int, camera_id: int) -> Dict:
        """
        Get specific camera parameters

        Args:
            frame_id: Frame index
            camera_id: Camera index

        Returns:
            Dictionary containing camera parameters
        """
        frame = self.get_frame(frame_id)
        cameras = {cam['camera_id']: cam for cam in frame['cameras']}

        if camera_id not in cameras:
            raise ValueError(f"Camera {camera_id} not found in frame {frame_id}")

        return cameras[camera_id]

    def load_image(self, frame_id: int, camera_id: int) -> np.ndarray:
        """
        Load image for specific frame and camera

        Args:
            frame_id: Frame index
            camera_id: Camera index

        Returns:
            Image as numpy array (H, W, 4) RGBA
        """
        camera = self.get_camera(frame_id, camera_id)
        image_path = self.data_root / camera['image_path']

        if not image_path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")

        image = Image.open(image_path)
        return np.array(image)

    def get_camera_positions(self, frame_id: int) -> np.ndarray:
        """
        Get all camera positions for a frame

        Args:
            frame_id: Frame index

        Returns:
            Array of shape (N, 3) containing camera positions
        """
        frame = self.get_frame(frame_id)
        positions = [cam['position'] for cam in frame['cameras']]
        return np.array(positions)

    def get_intrinsics(self, frame_id: int, camera_id: int) -> Dict[str, float]:
        """
        Get camera intrinsic parameters

        Args:
            frame_id: Frame index
            camera_id: Camera index

        Returns:
            Dictionary with fx, fy, cx, cy, width, height
        """
        camera = self.get_camera(frame_id, camera_id)
        return {
            'fx': camera['fx'],
            'fy': camera['fy'],
            'cx': camera['cx'],
            'cy': camera['cy'],
            'width': camera['width'],
            'height': camera['height']
        }

    def get_extrinsics(self, frame_id: int, camera_id: int) -> Tuple[np.ndarray, np.ndarray]:
        """
        Get camera extrinsic parameters

        Args:
            frame_id: Frame index
            camera_id: Camera index

        Returns:
            Tuple of (rotation_matrix, position) as numpy arrays
        """
        camera = self.get_camera(frame_id, camera_id)
        rotation = np.array(camera['rotation'])
        position = np.array(camera['position'])
        return rotation, position

    def get_projection_matrix(self, frame_id: int, camera_id: int) -> np.ndarray:
        """
        Compute projection matrix K

        Args:
            frame_id: Frame index
            camera_id: Camera index

        Returns:
            3x3 intrinsic matrix K
        """
        intrinsics = self.get_intrinsics(frame_id, camera_id)
        K = np.array([
            [intrinsics['fx'], 0, intrinsics['cx']],
            [0, intrinsics['fy'], intrinsics['cy']],
            [0, 0, 1]
        ])
        return K


def visualize_cameras_3d(dataset: SmokeVDBDataset, frame_id: int = 0):
    """
    Visualize camera positions in 3D space

    Args:
        dataset: SmokeVDBDataset instance
        frame_id: Frame to visualize
    """
    try:
        from mpl_toolkits.mplot3d import Axes3D
    except ImportError:
        print("Please install matplotlib with 3D support")
        return

    # Get camera positions
    positions = dataset.get_camera_positions(frame_id)

    # Create 3D plot
    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection='3d')

    # Plot camera positions
    ax.scatter(positions[:, 0], positions[:, 1], positions[:, 2],
               c='blue', marker='o', s=20, alpha=0.6, label='Cameras')

    # Plot volume center (origin)
    ax.scatter([0], [0], [0], c='red', marker='*', s=200, label='Volume Center')

    # Set labels
    ax.set_xlabel('X (m)')
    ax.set_ylabel('Y (m)')
    ax.set_zlabel('Z (m)')
    ax.set_title(f'Camera Distribution - Frame {frame_id}')
    ax.legend()

    # Set equal aspect ratio
    max_range = np.max(np.abs(positions))
    ax.set_xlim([-max_range, max_range])
    ax.set_ylim([-max_range, max_range])
    ax.set_zlim([-max_range, max_range])

    plt.show()


def visualize_sample_views(dataset: SmokeVDBDataset, frame_id: int = 0,
                          camera_ids: List[int] = [0, 30, 60, 90]):
    """
    Visualize sample camera views

    Args:
        dataset: SmokeVDBDataset instance
        frame_id: Frame to visualize
        camera_ids: List of camera IDs to show
    """
    n_views = len(camera_ids)
    fig, axes = plt.subplots(2, 2, figsize=(12, 12))
    axes = axes.flatten()

    for idx, cam_id in enumerate(camera_ids):
        try:
            # Load image
            image = dataset.load_image(frame_id, cam_id)

            # Display
            axes[idx].imshow(image)
            axes[idx].set_title(f'Camera {cam_id}')
            axes[idx].axis('off')
        except FileNotFoundError:
            axes[idx].text(0.5, 0.5, f'Image not found\nCamera {cam_id}',
                          ha='center', va='center', transform=axes[idx].transAxes)
            axes[idx].axis('off')

    plt.tight_layout()
    plt.savefig('sample_views.png', dpi=150, bbox_inches='tight')
    print("Sample views saved to 'sample_views.png'")
    plt.show()


def main():
    """Example usage"""
    # Initialize dataset
    data_root = "../data"  # Adjust path as needed

    try:
        dataset = SmokeVDBDataset(data_root)

        print(f"Dataset loaded successfully!")
        print(f"Total frames: {dataset.get_frame_count()}")
        print(f"Cameras per frame: {dataset.get_cameras_per_frame()}")

        # Get sample camera info
        frame_id = 0
        camera_id = 0

        print(f"\nCamera {camera_id} (Frame {frame_id}):")
        intrinsics = dataset.get_intrinsics(frame_id, camera_id)
        print(f"  Intrinsics: fx={intrinsics['fx']:.2f}, fy={intrinsics['fy']:.2f}")
        print(f"  Resolution: {intrinsics['width']}x{intrinsics['height']}")

        rotation, position = dataset.get_extrinsics(frame_id, camera_id)
        print(f"  Position: {position}")

        # Visualize cameras in 3D
        print("\nVisualizing camera distribution...")
        visualize_cameras_3d(dataset, frame_id=0)

        # Visualize sample views (will only work if images exist)
        print("\nVisualizing sample views...")
        visualize_sample_views(dataset, frame_id=0, camera_ids=[0, 1, 2])

    except Exception as e:
        print(f"Error: {e}")
        print("\nNote: This example requires the full dataset with images.")
        print("The camera parameters can be loaded without images.")


if __name__ == "__main__":
    main()
