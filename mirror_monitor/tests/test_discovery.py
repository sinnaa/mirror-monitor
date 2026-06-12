"""
Tests for mirror discovery module - Part C (Ali)
"""

import unittest
import os
import json
import tempfile
from mirror_monitor.discovery import MirrorLoader, Mirror


class TestMirrorLoader(unittest.TestCase):
    """Test cases for MirrorLoader class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a temporary config file for testing
        self.temp_config = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        test_config = {
            "pip": {
                "iranian_mirrors": [
                    {
                        "name": "Test Iranian Mirror",
                        "url": "https://test.ir/pypi/",
                        "country": "IR",
                        "description": "Test mirror",
                        "test_endpoint": "https://test.ir/pypi/simple/"
                    }
                ],
                "global_mirrors": [
                    {
                        "name": "Test Global Mirror",
                        "url": "https://test.com/pypi/",
                        "country": "US",
                        "description": "Test global",
                        "test_endpoint": "https://test.com/pypi/simple/"
                    }
                ]
            }
        }
        json.dump(test_config, self.temp_config)
        self.temp_config.close()
        
        self.loader = MirrorLoader(self.temp_config.name)
    
    def tearDown(self):
        """Clean up test fixtures."""
        os.unlink(self.temp_config.name)
    
    def test_load_config(self):
        """Test configuration loading."""
        self.assertIsNotNone(self.loader.config)
        self.assertIn('pip', self.loader.config)
    
    def test_get_mirrors_all(self):
        """Test getting all mirrors (Iranian + global)."""
        mirrors = self.loader.get_mirrors('pip', iran_only=False)
        self.assertEqual(len(mirrors), 2)
        self.assertTrue(any(m.is_iranian() for m in mirrors))
    
    def test_get_mirrors_iran_only(self):
        """Test Iran-only mode."""
        mirrors = self.loader.get_mirrors('pip', iran_only=True)
        self.assertEqual(len(mirrors), 1)
        self.assertTrue(all(m.is_iranian() for m in mirrors))
    
    def test_unsupported_package_manager(self):
        """Test handling of unsupported package manager."""
        with self.assertRaises(ValueError):
            self.loader.get_mirrors('unsupported')


if __name__ == '__main__':
    unittest.main()
