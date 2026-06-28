"""
Validate SmokeVDB-3DGS dataset integrity

Usage:
    python validate_dataset.py --data_dir ../data
"""

import json
import argparse
import numpy as np
from pathlib import Path
from typing import List, Tuple


class DatasetValidator:
    """Validator for SmokeVDB-3DGS dataset"""

    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self.errors = []
        self.warnings = []

    def validate(self) -> bool:
        """
        Run all validation checks

        Returns:
            True if dataset is valid, False otherwise
        """
        print("Validating SmokeVDB-3DGS dataset...")
        print(f"Data directory: {self.data_dir}\n")

        # Check directory structure
        self._check_directory_structure()

        # Load and validate camera data
        cameras_file = self.data_dir / "cameras" / "cameras.json"
        if cameras_file.exists():
            self._validate_camera_file(cameras_file)
        else:
            self.errors.append(f"Camera file not found: {cameras_file}")

        # Validate metadata
        self._validate_metadata()

        # Print results
        self._print_results()

        return len(self.errors) == 0

    def _check_directory_structure(self):
        """Check that all required directories exist"""
        print("[1/4] Checking directory structure...")

        required_dirs = [
            "images",
            "cameras",
            "metadata"
        ]

        for dir_name in required_dirs:
            dir_path = self.data_dir / dir_name
            if not dir_path.exists():
                self.errors.append(f"Missing directory: {dir_name}")
            else:
                print(f"  ✓ {dir_name}/ exists")

    def _validate_camera_file(self, camera_file: Path):
        """Validate cameras.json file"""
        print("\n[2/4] Validating camera parameters...")

        try:
            with open(camera_file, 'r') as f:
                data = json.load(f)

            # Check required fields
            required_fields = ['camera_model', 'frame_count', 'cameras_per_frame', 'frames']
            for field in required_fields:
                if field not in data:
                    self.errors.append(f"Missing field in cameras.json: {field}")

            if 'frames' not in data:
                return

            # Validate each frame
            frame_count = len(data['frames'])
            print(f"  Found {frame_count} frames")

            for frame in data['frames']:
                frame_id = frame['frame_id']

                if 'cameras' not in frame:
                    self.errors.append(f"Frame {frame_id}: missing 'cameras' field")
                    continue

                cameras = frame['cameras']
                cam_count = len(cameras)

                # Check camera count
                expected_count = data.get('cameras_per_frame', 240)
                if cam_count != expected_count:
                    self.warnings.append(
                        f"Frame {frame_id}: expected {expected_count} cameras, found {cam_count}"
                    )

                # Validate each camera
                for cam in cameras:
                    self._validate_camera(cam, frame_id)

            print(f"  ✓ Validated {frame_count} frames")

        except json.JSONDecodeError as e:
            self.errors.append(f"Invalid JSON in cameras.json: {e}")
        except Exception as e:
            self.errors.append(f"Error validating cameras.json: {e}")

    def _validate_camera(self, cam: dict, frame_id: int):
        """Validate individual camera parameters"""
        cam_id = cam.get('camera_id', 'unknown')

        # Check required fields
        required_fields = [
            'camera_id', 'width', 'height',
            'fx', 'fy', 'cx', 'cy',
            'position', 'rotation', 'image_path'
        ]

        for field in required_fields:
            if field not in cam:
                self.errors.append(
                    f"Frame {frame_id}, Camera {cam_id}: missing field '{field}'"
                )

        # Validate rotation matrix
        if 'rotation' in cam:
            R = np.array(cam['rotation'])
            if R.shape != (3, 3):
                self.errors.append(
                    f"Frame {frame_id}, Camera {cam_id}: "
                    f"rotation matrix must be 3x3, got {R.shape}"
                )
            else:
                # Check if orthonormal
                if not self._is_orthonormal(R):
                    self.warnings.append(
                        f"Frame {frame_id}, Camera {cam_id}: "
                        f"rotation matrix is not orthonormal"
                    )

        # Validate quaternion (if present)
        if 'quaternion' in cam:
            q = np.array(cam['quaternion'])
            if len(q) != 4:
                self.errors.append(
                    f"Frame {frame_id}, Camera {cam_id}: "
                    f"quaternion must have 4 elements, got {len(q)}"
                )
            else:
                norm = np.linalg.norm(q)
                if abs(norm - 1.0) > 0.01:
                    self.warnings.append(
                        f"Frame {frame_id}, Camera {cam_id}: "
                        f"quaternion not normalized (norm={norm:.4f})"
                    )

        # Validate position
        if 'position' in cam:
            pos = np.array(cam['position'])
            if len(pos) != 3:
                self.errors.append(
                    f"Frame {frame_id}, Camera {cam_id}: "
                    f"position must have 3 elements, got {len(pos)}"
                )

        # Check image path (don't require file to exist)
        if 'image_path' in cam:
            image_path = self.data_dir / cam['image_path']
            if image_path.exists():
                # Optional: could check image dimensions
                pass

    def _is_orthonormal(self, R: np.ndarray, tol: float = 1e-3) -> bool:
        """Check if rotation matrix is orthonormal"""
        # Check R @ R^T = I
        should_be_identity = R @ R.T
        identity = np.eye(3)
        if not np.allclose(should_be_identity, identity, atol=tol):
            return False

        # Check det(R) = 1
        det = np.linalg.det(R)
        if abs(det - 1.0) > tol:
            return False

        return True

    def _validate_metadata(self):
        """Validate metadata files"""
        print("\n[3/4] Validating metadata...")

        metadata_dir = self.data_dir / "metadata"

        # Check simulation_params.json
        sim_params_file = metadata_dir / "simulation_params.json"
        if sim_params_file.exists():
            try:
                with open(sim_params_file, 'r') as f:
                    json.load(f)
                print("  ✓ simulation_params.json is valid JSON")
            except json.JSONDecodeError:
                self.errors.append("simulation_params.json is not valid JSON")
        else:
            self.warnings.append("simulation_params.json not found")

        # Check vdb_info.json
        vdb_info_file = metadata_dir / "vdb_info.json"
        if vdb_info_file.exists():
            try:
                with open(vdb_info_file, 'r') as f:
                    json.load(f)
                print("  ✓ vdb_info.json is valid JSON")
            except json.JSONDecodeError:
                self.errors.append("vdb_info.json is not valid JSON")
        else:
            self.warnings.append("vdb_info.json not found")

    def _print_results(self):
        """Print validation results"""
        print("\n" + "="*60)
        print("VALIDATION RESULTS")
        print("="*60)

        if len(self.errors) == 0 and len(self.warnings) == 0:
            print("✓ Dataset is valid!")
        else:
            if len(self.errors) > 0:
                print(f"\n❌ ERRORS ({len(self.errors)}):")
                for i, error in enumerate(self.errors, 1):
                    print(f"  {i}. {error}")

            if len(self.warnings) > 0:
                print(f"\n⚠ WARNINGS ({len(self.warnings)}):")
                for i, warning in enumerate(self.warnings, 1):
                    print(f"  {i}. {warning}")

        print("="*60)


def main():
    parser = argparse.ArgumentParser(description='Validate SmokeVDB-3DGS dataset')
    parser.add_argument('--data_dir', type=str, default='../data',
                       help='Path to data directory')

    args = parser.parse_args()

    validator = DatasetValidator(args.data_dir)
    is_valid = validator.validate()

    if is_valid:
        print("\n✓ Dataset validation passed!")
        return 0
    else:
        print("\n❌ Dataset validation failed!")
        return 1


if __name__ == "__main__":
    exit(main())
