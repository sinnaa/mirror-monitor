"""
Tests for benchmarking module - Part C (Ali)
"""

import unittest
from unittest.mock import Mock, patch
from mirror_monitor.benchmark import MirrorProbe, ProbeResult
from mirror_monitor.discovery import Mirror


class TestMirrorProbe(unittest.TestCase):
    """Test cases for MirrorProbe class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.probe = MirrorProbe(timeout=5.0, max_workers=2)
        self.test_mirror = Mirror(
            name="Test Mirror",
            url="https://test.com/",
            country="US",
            description="Test",
            test_endpoint="https://test.com/test"
        )
    
    def test_probe_result_str_success(self):
        """Test ProbeResult string representation for success."""
        result = ProbeResult(
            mirror=self.test_mirror,
            success=True,
            ttfb_ms=100.5,
            http_status=200
        )
        result_str = str(result)
        self.assertIn("Test Mirror", result_str)
        self.assertIn("100.5", result_str)
    
    def test_probe_result_str_failure(self):
        """Test ProbeResult string representation for failure."""
        result = ProbeResult(
            mirror=self.test_mirror,
            success=False,
            error_message="Connection timeout"
        )
        result_str = str(result)
        self.assertIn("FAILED", result_str)
        self.assertIn("timeout", result_str.lower())
    
    def test_find_fastest_empty(self):
        """Test finding fastest with no successful results."""
        results = [
            ProbeResult(self.test_mirror, success=False, error_message="Error")
        ]
        fastest = self.probe.find_fastest(results)
        self.assertIsNone(fastest)
    
    def test_find_fastest_multiple(self):
        """Test finding fastest among multiple successful results."""
        mirror1 = Mirror("M1", "url1", "US", "desc", "test1")
        mirror2 = Mirror("M2", "url2", "US", "desc", "test2")
        
        results = [
            ProbeResult(mirror1, success=True, ttfb_ms=200.0),
            ProbeResult(mirror2, success=True, ttfb_ms=100.0)
        ]
        
        fastest = self.probe.find_fastest(results)
        self.assertEqual(fastest.mirror.name, "M2")
        self.assertEqual(fastest.ttfb_ms, 100.0)


if __name__ == '__main__':
    unittest.main()
