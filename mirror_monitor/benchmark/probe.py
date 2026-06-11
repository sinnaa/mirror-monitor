"""
Mirror probing and performance measurement - Part B (Mobina)

Implements the core benchmarking logic to measure mirror performance
using Time To First Byte (TTFB) as the primary metric.
"""

import time
import requests
from typing import List, Optional
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor, as_completed

from mirror_monitor.discovery import Mirror


@dataclass
class ProbeResult:
    """Results from probing a single mirror."""
    mirror: Mirror
    success: bool
    ttfb_ms: Optional[float] = None
    error_message: Optional[str] = None
    http_status: Optional[int] = None
    total_time_ms: Optional[float] = None
    
    def __str__(self) -> str:
        """Human-readable result string."""
        if self.success:
            return (
                f"{self.mirror.name} ({self.mirror.country}): "
                f"TTFB={self.ttfb_ms:.2f}ms, Status={self.http_status}"
            )
        else:
            return f"{self.mirror.name} ({self.mirror.country}): FAILED - {self.error_message}"


class MirrorProbe:
    """
    Probes package mirrors and measures their performance.
    
    Primary metric: Time To First Byte (TTFB)
    - Most reliable indicator of mirror responsiveness
    - Not affected by download speed throttling
    - Reflects both network latency and server response time
    """
    
    def __init__(
        self,
        timeout: float = 10.0,
        max_workers: int = 10,
        retries: int = 2
    ):
        """
        Initialize the probe.
        
        Args:
            timeout: Request timeout in seconds
            max_workers: Maximum concurrent probe threads
            retries: Number of retry attempts for failed probes
        """
        self.timeout = timeout
        self.max_workers = max_workers
        self.retries = retries
    
    def probe_mirror(self, mirror: Mirror) -> ProbeResult:
        """
        Probe a single mirror and measure its TTFB.
        
        Args:
            mirror: Mirror object to probe
        
        Returns:
            ProbeResult with performance metrics or error information
        """
        for attempt in range(self.retries + 1):
            try:
                # Use a custom requests session to measure TTFB accurately
                start_time = time.perf_counter()
                
                # Make HEAD request to minimize data transfer
                # Disable redirects to get accurate timing
                response = requests.head(
                    mirror.test_endpoint,
                    timeout=self.timeout,
                    allow_redirects=True,
                    headers={'User-Agent': 'MirrorMonitor/1.0'}
                )
                
                # Calculate TTFB (time from request start to first byte received)
                ttfb = (time.perf_counter() - start_time) * 1000  # Convert to ms
                
                # If HEAD is not supported, try GET with minimal data
                if response.status_code == 405:  # Method Not Allowed
                    start_time = time.perf_counter()
                    response = requests.get(
                        mirror.test_endpoint,
                        timeout=self.timeout,
                        stream=True,  # Don't download full content
                        headers={'User-Agent': 'MirrorMonitor/1.0'}
                    )
                    # Read just the first byte
                    next(response.iter_content(1), None)
                    response.close()
                    ttfb = (time.perf_counter() - start_time) * 1000
                
                total_time = (time.perf_counter() - start_time) * 1000
                
                # Success if we got any 2xx or 3xx status
                if 200 <= response.status_code < 400:
                    return ProbeResult(
                        mirror=mirror,
                        success=True,
                        ttfb_ms=ttfb,
                        http_status=response.status_code,
                        total_time_ms=total_time
                    )
                else:
                    # Non-success status code
                    if attempt < self.retries:
                        time.sleep(0.5)  # Brief pause before retry
                        continue
                    
                    return ProbeResult(
                        mirror=mirror,
                        success=False,
                        error_message=f"HTTP {response.status_code}",
                        http_status=response.status_code
                    )
            
            except requests.Timeout:
                if attempt < self.retries:
                    continue
                return ProbeResult(
                    mirror=mirror,
                    success=False,
                    error_message=f"Timeout after {self.timeout}s"
                )
            
            except requests.ConnectionError as e:
                if attempt < self.retries:
                    time.sleep(0.5)
                    continue
                return ProbeResult(
                    mirror=mirror,
                    success=False,
                    error_message=f"Connection error: {str(e)[:50]}"
                )
            
            except Exception as e:
                if attempt < self.retries:
                    continue
                return ProbeResult(
                    mirror=mirror,
                    success=False,
                    error_message=f"Error: {type(e).__name__}: {str(e)[:50]}"
                )
        
        # Should not reach here, but just in case
        return ProbeResult(
            mirror=mirror,
            success=False,
            error_message="All retries exhausted"
        )
    
    def probe_all(self, mirrors: List[Mirror]) -> List[ProbeResult]:
        """
        Probe multiple mirrors concurrently.
        
        Args:
            mirrors: List of Mirror objects to probe
        
        Returns:
            List of ProbeResult objects
        """
        results = []
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all probe tasks
            future_to_mirror = {
                executor.submit(self.probe_mirror, mirror): mirror
                for mirror in mirrors
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_mirror):
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    mirror = future_to_mirror[future]
                    results.append(ProbeResult(
                        mirror=mirror,
                        success=False,
                        error_message=f"Probe error: {str(e)[:50]}"
                    ))
        
        return results
    
    def find_fastest(self, results: List[ProbeResult]) -> Optional[ProbeResult]:
        """
        Find the fastest mirror from probe results.
        
        Args:
            results: List of ProbeResult objects
        
        Returns:
            ProbeResult of the fastest mirror, or None if all failed
        """
        # Filter successful results
        successful = [r for r in results if r.success and r.ttfb_ms is not None]
        
        if not successful:
            return None
        
        # Sort by TTFB (lower is better)
        successful.sort(key=lambda r: r.ttfb_ms)
        
        return successful[0]
    
    def rank_mirrors(self, results: List[ProbeResult]) -> List[ProbeResult]:
        """
        Rank all mirrors by performance.
        
        Args:
            results: List of ProbeResult objects
        
        Returns:
            Sorted list with successful probes first (by TTFB), then failures
        """
        successful = [r for r in results if r.success and r.ttfb_ms is not None]
        failed = [r for r in results if not r.success]
        
        # Sort successful by TTFB
        successful.sort(key=lambda r: r.ttfb_ms)
        
        return successful + failed
