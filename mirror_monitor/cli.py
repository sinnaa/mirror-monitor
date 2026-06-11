"""
Command-line interface - Part A (Sina)

Entry point for the mirror monitoring tool.
"""

import argparse
import sys
from mirror_monitor.discovery import MirrorLoader
from mirror_monitor.benchmark import MirrorProbe
from mirror_monitor.scheduler import MonitorScheduler, ReportGenerator


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Package Mirror Monitoring & Performance Measurement System',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Test pip mirrors once
  %(prog)s --package-manager pip
  
  # Iran-only mode (network shutdown scenario)
  %(prog)s --package-manager pip --iran-only
  
  # Scheduled monitoring every hour
  %(prog)s --package-manager npm --schedule --interval 3600
  
  # Test apt mirrors with custom report directory
  %(prog)s --package-manager apt --report-dir /tmp/reports
        """
    )
    
    parser.add_argument(
        '--package-manager', '-p',
        choices=['pip', 'npm', 'apt'],
        default='pip',
        help='Package manager to monitor (default: pip)'
    )
    
    parser.add_argument(
        '--iran-only',
        action='store_true',
        help='Test only Iranian domestic mirrors (shutdown mode)'
    )
    
    parser.add_argument(
        '--schedule', '-s',
        action='store_true',
        help='Run continuously on a schedule'
    )
    
    parser.add_argument(
        '--interval', '-i',
        type=int,
        default=3600,
        help='Interval between runs in seconds (default: 3600 = 1 hour)'
    )
    
    parser.add_argument(
        '--report-dir', '-r',
        default='reports',
        help='Directory to save reports (default: reports)'
    )
    
    parser.add_argument(
        '--timeout', '-t',
        type=float,
        default=10.0,
        help='Request timeout in seconds (default: 10)'
    )
    
    parser.add_argument(
        '--list-mirrors',
        action='store_true',
        help='List available mirrors and exit'
    )
    
    args = parser.parse_args()
    
    # List mirrors mode
    if args.list_mirrors:
        loader = MirrorLoader()
        mirrors = loader.get_mirrors(args.package_manager, args.iran_only)
        
        print(f"\nAvailable mirrors for {args.package_manager}:")
        print(f"Iran-Only Mode: {'Yes' if args.iran_only else 'No'}")
        print("=" * 70)
        
        for i, mirror in enumerate(mirrors, 1):
            print(f"\n{i}. {mirror.name} ({mirror.country})")
            print(f"   URL: {mirror.url}")
            print(f"   Description: {mirror.description}")
        
        print("\n" + "=" * 70)
        print(f"Total: {len(mirrors)} mirrors")
        return 0
    
    # Create scheduler
    scheduler = MonitorScheduler(
        interval_seconds=args.interval,
        package_manager=args.package_manager,
        iran_only=args.iran_only,
        report_dir=args.report_dir
    )
    
    # Update probe timeout if specified
    scheduler.probe.timeout = args.timeout
    
    try:
        if args.schedule:
            # Scheduled mode
            scheduler.run_scheduled()
        else:
            # Single run mode
            scheduler.run_once()
        
        return 0
    
    except KeyboardInterrupt:
        print("\n\nInterrupted by user.")
        return 130
    
    except Exception as e:
        print(f"\nERROR: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
