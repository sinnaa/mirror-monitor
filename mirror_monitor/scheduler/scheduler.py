"""
Periodic monitoring scheduler - Part C (Ali)

Implements scheduling logic for periodic mirror monitoring and reporting.
"""

import time
import signal
import sys
from typing import Optional
from datetime import datetime

from mirror_monitor.discovery import MirrorLoader
from mirror_monitor.benchmark import MirrorProbe
from .reporter import ReportGenerator


class MonitorScheduler:
    """
    Schedules periodic mirror monitoring runs.
    
    Supports both single-run and continuous monitoring with configurable intervals.
    """
    
    def __init__(
        self,
        interval_seconds: int = 3600,
        package_manager: str = 'pip',
        iran_only: bool = False,
        report_dir: str = 'reports'
    ):
        """
        Initialize the scheduler.
        
        Args:
            interval_seconds: Time between monitoring runs (default: 1 hour)
            package_manager: Package manager to monitor
            iran_only: Whether to use Iran-only mode
            report_dir: Directory for reports
        """
        self.interval_seconds = interval_seconds
        self.package_manager = package_manager
        self.iran_only = iran_only
        self.running = False
        
        self.loader = MirrorLoader()
        self.probe = MirrorProbe()
        self.reporter = ReportGenerator(report_dir)
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully."""
        print("\n\nReceived shutdown signal. Stopping scheduler...")
        self.running = False
    
    def run_once(self) -> tuple[dict, str, str]:
        """
        Run a single monitoring cycle.
        
        Returns:
            Tuple of (report_dict, json_path, txt_path)
        """
        print(f"\n{'='*70}")
        print(f"Starting monitoring run at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Package Manager: {self.package_manager}")
        print(f"Iran-Only Mode: {'Yes' if self.iran_only else 'No'}")
        print(f"{'='*70}\n")
        
        # Load mirrors
        print("Loading mirror configuration...")
        mirrors = self.loader.get_mirrors(self.package_manager, self.iran_only)
        print(f"Found {len(mirrors)} mirrors to test\n")
        
        # Probe all mirrors
        print("Probing mirrors...")
        results = self.probe.probe_all(mirrors)
        
        # Rank results
        ranked = self.probe.rank_mirrors(results)
        
        # Display results
        print("\nResults:")
        print("-" * 70)
        for i, result in enumerate(ranked, 1):
            print(f"{i}. {result}")
        
        # Find fastest
        fastest = self.probe.find_fastest(results)
        
        print("\n" + "=" * 70)
        if fastest:
            print(f"FASTEST MIRROR: {fastest.mirror.name}")
            print(f"URL: {fastest.mirror.url}")
            print(f"TTFB: {fastest.ttfb_ms:.2f} ms")
            print(f"Country: {fastest.mirror.country}")
        else:
            print("WARNING: All mirrors failed!")
        print("=" * 70 + "\n")
        
        # Generate and save report
        report = self.reporter.generate_report(
            self.package_manager,
            ranked,
            fastest,
            self.iran_only
        )
        
        json_path, txt_path = self.reporter.save_report(report)
        
        print(f"Report saved:")
        print(f"  JSON: {json_path}")
        print(f"  TXT:  {txt_path}")
        
        return report, json_path, txt_path
    
    def run_scheduled(self):
        """
        Run monitoring continuously at scheduled intervals.
        
        Runs indefinitely until interrupted (Ctrl+C or kill signal).
        """
        self.running = True
        run_count = 0
        
        print(f"\n{'='*70}")
        print("SCHEDULED MONITORING MODE")
        print(f"{'='*70}")
        print(f"Package Manager: {self.package_manager}")
        print(f"Interval: {self.interval_seconds} seconds ({self.interval_seconds/3600:.1f} hours)")
        print(f"Iran-Only Mode: {'Yes' if self.iran_only else 'No'}")
        print("\nPress Ctrl+C to stop")
        print(f"{'='*70}\n")
        
        while self.running:
            run_count += 1
            print(f"\n>>> Run #{run_count}")
            
            try:
                self.run_once()
            except Exception as e:
                print(f"\nERROR during monitoring run: {e}")
                print("Continuing to next scheduled run...\n")
            
            if self.running:
                next_run = datetime.now().timestamp() + self.interval_seconds
                next_run_time = datetime.fromtimestamp(next_run).strftime('%Y-%m-%d %H:%M:%S')
                
                print(f"\nNext run scheduled at: {next_run_time}")
                print(f"Waiting {self.interval_seconds} seconds...")
                
                # Sleep in chunks to allow for responsive shutdown
                elapsed = 0
                while elapsed < self.interval_seconds and self.running:
                    sleep_time = min(1, self.interval_seconds - elapsed)
                    time.sleep(sleep_time)
                    elapsed += sleep_time
        
        print("\nScheduler stopped gracefully.")
        print(f"Total runs completed: {run_count}")
