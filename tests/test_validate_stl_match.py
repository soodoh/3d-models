import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "validate_stl_match.py"
spec = importlib.util.spec_from_file_location("validate_stl_match", SCRIPT)
validator = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = validator
spec.loader.exec_module(validator)


def plate(size: float, z: float) -> np.ndarray:
    a, b, c, d = (0, 0, z), (size, 0, z), (size, size, z), (0, size, z)
    return np.array([[a, b, c], [a, c, d]], dtype=np.float64)


class PointsToMeshDistancesTests(unittest.TestCase):
    def test_points_far_from_every_vertex_are_on_a_large_flat_mesh(self) -> None:
        mesh = plate(200.0, 0.0)
        points = validator.sample_surface(mesh, 2_000, seed=1)
        distances = validator.points_to_mesh_distances(points, mesh)
        self.assertLess(distances.max(), 1e-6)

    def test_reports_the_offset_between_parallel_plates(self) -> None:
        points = validator.sample_surface(plate(50.0, 0.3), 2_000, seed=1)
        distances = validator.points_to_mesh_distances(points, plate(50.0, 0.0))
        np.testing.assert_allclose(distances, 0.3, atol=1e-9)

    def test_matches_checking_every_triangle(self) -> None:
        rng = np.random.default_rng(3)
        mesh = rng.uniform(-20, 20, (60, 3, 3))
        points = rng.uniform(-40, 40, (300, 3))
        everything = np.broadcast_to(mesh, (len(points), *mesh.shape))
        expected = validator.point_triangle_distances(points, everything).min(axis=1)
        np.testing.assert_allclose(
            validator.points_to_mesh_distances(points, mesh), expected, atol=1e-6
        )

    def test_ignores_zero_area_triangles(self) -> None:
        line = np.array([[[0, 0, 0], [5, 0, 0], [10, 0, 0]], [[3, 3, 0]] * 3], dtype=np.float64)
        mesh = np.concatenate([plate(50.0, 0.0), line])
        points = validator.sample_surface(mesh, 2_000, seed=1)
        self.assertLess(validator.points_to_mesh_distances(points, mesh).max(), 1e-6)


if __name__ == "__main__":
    unittest.main()
