"""
Report generation module - Part C (Ali)

Generates and persists mirror monitoring reports in JSON and human-readable formats.
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path

from mirror_monitor.benchmark import ProbeResult


class ReportGenerator:
    """
    Generates monitoring reports and saves them to disk.
    
    Creates both JSON (machine-readable) and TXT (human-readable) formats
    with timestamps for historical tracking.
    """
    
    def __init__(self, report_dir: str = 'reports'):
        """
        Initialize the report generator.
        
        Args:
            report_dir: Directory to save reports (created if doesn't exist)
        """
        self.report_dir = report_dir
        Path(report_dir).mkdir(parents=True, exist_ok=True)
    
    def generate_report(
        self,
        package_manager: str,
        results: List[ProbeResult],
        fastest: ProbeResult = None,
        iran_only: bool = False
    ) -> Dict[str, Any]:
        """
        Generate a report from probe results.
        
        Args:
            package_manager: Package manager name
            results: List of all probe results
            fastest: The fastest mirror result
            iran_only: Whether Iran-only mode was active
        
        Returns:
            Report dictionary
        """
        timestamp = datetime.now().isoformat()
        
        successful = [r for r in results if r.success]
        failed = [r for r in results if not r.success]
        
        report = {
            'timestamp': timestamp,
            'package_manager': package_manager,
            'iran_only_mode': iran_only,
            'summary': {
                'total_mirrors': len(results),
                'successful': len(successful),
                'failed': len(failed)
            },
            'fastest_mirror': None,
            'all_results': []
        }
        
        # Add fastest mirror info
        if fastest:
            report['fastest_mirror'] = {
                'name': fastest.mirror.name,
                'url': fastest.mirror.url,
                'country': fastest.mirror.country,
                'ttfb_ms': fastest.ttfb_ms,
                'http_status': fastest.http_status
            }
        
        # Add all results
        for result in results:
            result_data = {
                'mirror_name': result.mirror.name,
                'url': result.mirror.url,
                'country': result.mirror.country,
                'success': result.success
            }
            
            if result.success:
                result_data['ttfb_ms'] = result.ttfb_ms
                result_data['http_status'] = result.http_status
            else:
                result_data['error'] = result.error_message
            
            report['all_results'].append(result_data)
        
        return report
    
    def save_report(
        self,
        report: Dict[str, Any],
        filename_prefix: str = 'monitor'
    ) -> tuple[str, str]:
        """
        Save report to disk in both JSON and TXT formats.
        
        Args:
            report: Report dictionary to save
            filename_prefix: Prefix for the filename
        
        Returns:
            Tuple of (json_path, txt_path)
        """
        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        json_filename = f"{filename_prefix}_{report['package_manager']}_{timestamp}.json"
        txt_filename = f"{filename_prefix}_{report['package_manager']}_{timestamp}.txt"
        
        json_path = os.path.join(self.report_dir, json_filename)
        txt_path = os.path.join(self.report_dir, txt_filename)
        
        # Save JSON report
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        # Save human-readable TXT report
        with open(txt_path, 'w', encoding='utf-8') as f:
            self._write_txt_report(f, report)
        
        return json_path, txt_path
    
    def _write_txt_report(self, f, report: Dict[str, Any]):
        """Write human-readable report to file."""
        f.write("=" * 70 + "\n")
        f.write("PACKAGE MIRROR MONITORING REPORT\n")
        f.write("=" * 70 + "\n\n")
        
        f.write(f"Timestamp: {report['timestamp']}\n")
        f.write(f"Package Manager: {report['package_manager']}\n")
        f.write(f"Iran-Only Mode: {'Yes' if report['iran_only_mode'] else 'No'}\n\n")
        
        # Summary
        f.write("-" * 70 + "\n")
        f.write("SUMMARY\n")
        f.write("-" * 70 + "\n")
        summary = report['summary']
        f.write(f"Total Mirrors Tested: {summary['total_mirrors']}\n")
        f.write(f"Successful: {summary['successful']}\n")
        f.write(f"Failed: {summary['failed']}\n\n")
        
        # Fastest mirror
        if report['fastest_mirror']:
            f.write("-" * 70 + "\n")
            f.write("FASTEST MIRROR\n")
            f.write("-" * 70 + "\n")
            fastest = report['fastest_mirror']
            f.write(f"Name: {fastest['name']}\n")
            f.write(f"URL: {fastest['url']}\n")
            f.write(f"Country: {fastest['country']}\n")
            f.write(f"TTFB: {fastest['ttfb_ms']:.2f} ms\n")
            f.write(f"HTTP Status: {fastest['http_status']}\n\n")
        else:
            f.write("-" * 70 + "\n")
            f.write("FASTEST MIRROR: None (all mirrors failed)\n\n")
        
        # All results
        f.write("-" * 70 + "\n")
        f.write("ALL RESULTS (sorted by performance)\n")
        f.write("-" * 70 + "\n\n")
        
        for i, result in enumerate(report['all_results'], 1):
            f.write(f"{i}. {result['mirror_name']} ({result['country']})\n")
            f.write(f"   URL: {result['url']}\n")
            
            if result['success']:
                f.write(f"   Status: SUCCESS\n")
                f.write(f"   TTFB: {result['ttfb_ms']:.2f} ms\n")
                f.write(f"   HTTP Status: {result['http_status']}\n")
            else:
                f.write(f"   Status: FAILED\n")
                f.write(f"   Error: {result['error']}\n")
            
            f.write("\n")
        
        f.write("=" * 70 + "\n")
