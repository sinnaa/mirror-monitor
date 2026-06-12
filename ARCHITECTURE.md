# Architecture Documentation

## System Overview

The Package Mirror Monitoring System is a Python-based tool designed to measure and report the performance of package repository mirrors, with a primary focus on Iranian domestic mirrors for network resilience during bandwidth restrictions or internet shutdown scenarios.

## Core Design Principles

### 1. Iran-First Strategy

**Rationale**: During international bandwidth throttling or complete internet shutdowns (which have occurred in Iran), domestic mirrors hosted by Iranian universities, ISPs, and local providers remain accessible while international sources become unreachable or severely degraded.

**Implementation**:
- Mirror configuration separates `iranian_mirrors` from `global_mirrors`
- Iranian mirrors are always tested and listed first
- `--iran-only` mode restricts testing to domestic mirrors only
- Configuration is easily extensible for adding new Iranian mirrors

**Sources**: 
- Iranian university mirrors: mirror.aut.ac.ir (Amirkabir/AUT), mirror.iust.ac.ir (IUST)
- Iranian CDN/ISP mirrors: ArvanCloud (mirror.arvancloud.ir), Sabz.dev (repo.sabz.dev)
- These mirrors are known to remain operational during international network disruptions

### 2. Performance Metric: Time To First Byte (TTFB)

**Primary Metric Chosen**: TTFB (milliseconds from request start to first byte received)

**Rationale**:
- **Most reliable under throttling**: Download speed tests fail when bandwidth is throttled, but TTFB measures responsiveness regardless of bandwidth
- **Reflects true latency**: Combines network latency + server processing time
- **Consistent across mirror types**: Works for all package managers (pip, npm, apt)
- **Not affected by file size**: Tests mirror responsiveness, not download capacity
- **Quick to measure**: Parallel testing of multiple mirrors completes in seconds

**Alternative metrics considered**:
- *Download throughput*: Unreliable during bandwidth restrictions; mirrors may have low TTFB but throttled download speeds
- *DNS resolution time*: Too variable; doesn't reflect mirror performance
- *Full package download*: Too slow for frequent monitoring; package availability varies

**Implementation**:
- Uses HTTP HEAD requests when supported (minimal data transfer)
- Falls back to GET with stream=True (reads only first byte)
- Measures time with `time.perf_counter()` for high precision
- Retries (default: 2) handle transient network issues

## System Architecture

### Component Structure

```
mirror_monitor/
├── discovery/          # Part A (Sina) - Mirror Discovery
│   ├── __init__.py
│   └── mirror_loader.py
├── benchmark/          # Part B (Mobina) - Performance Measurement
│   ├── __init__.py
│   └── probe.py
├── scheduler/          # Part C (Ali) - Scheduling & Reporting
│   ├── __init__.py
│   ├── scheduler.py
│   └── reporter.py
├── config/
│   └── mirrors.json    # Configuration data
├── tests/              # Part C (Ali) - Test suite
│   ├── __init__.py
│   ├── test_discovery.py
│   └── test_benchmark.py
└── cli.py              # Part A (Sina) - Entry point
```

### Data Flow

```
1. CLI Entry Point (cli.py)
   ↓
2. MirrorLoader.get_mirrors() → List[Mirror]
   ↓
3. MirrorProbe.probe_all() → List[ProbeResult]
   ↓
4. MirrorProbe.find_fastest() → ProbeResult (fastest)
   ↓
5. ReportGenerator.generate_report() → Dict
   ↓
6. ReportGenerator.save_report() → (JSON, TXT files)
```

### Module Responsibilities

#### Part A: Discovery Module (Sina)

**Files**: 
- `mirror_monitor/discovery/mirror_loader.py`
- `mirror_monitor/cli.py`
- `setup.py`
- `Makefile`
- `mirror_monitor/config/mirrors.json`

**Responsibilities**:
- Load and parse mirror configuration from JSON
- Provide filtered mirror lists (all vs. Iran-only)
- Command-line interface and argument parsing
- Build system and package setup
- Entry point coordination

**Key Classes**:
- `Mirror`: Dataclass representing a single mirror with metadata
- `MirrorLoader`: Loads configuration and provides filtered mirror lists

**Design Decisions**:
- JSON configuration for easy editing without code changes
- Separation of Iranian/global mirrors at config level for clear prioritization
- Dataclass for Mirror to ensure type safety and immutability

#### Part B: Benchmark Module (Mobina)

**Files**:
- `mirror_monitor/benchmark/probe.py`

**Responsibilities**:
- HTTP requests to mirror test endpoints
- TTFB measurement with high precision
- Concurrent probing using thread pool
- Error handling and retry logic
- Ranking and fastest-mirror selection

**Key Classes**:
- `ProbeResult`: Dataclass storing probe outcome (success/failure, metrics, errors)
- `MirrorProbe`: Core benchmarking engine

**Design Decisions**:
- ThreadPoolExecutor for parallel probing (CPU-bound operations don't block I/O)
- Configurable timeout (default 10s) balances responsiveness and giving slow mirrors a chance
- Retry mechanism (default 2 retries) handles transient network failures
- HEAD request with GET fallback maximizes compatibility across mirror implementations

**Concurrency**:
- Default: 10 concurrent workers
- Prevents overwhelming the network or mirrors
- Allows quick completion even with many mirrors

**Error Handling**:
- Timeout errors: Clearly identified in results
- Connection errors: Captured with error message
- HTTP errors: Status codes preserved for debugging
- All errors are non-fatal; failed mirrors marked clearly in results

#### Part C: Scheduler & Reporting Module (Ali)

**Files**:
- `mirror_monitor/scheduler/scheduler.py`
- `mirror_monitor/scheduler/reporter.py`
- `mirror_monitor/tests/test_discovery.py`
- `mirror_monitor/tests/test_benchmark.py`
- `README.md`
- `ARCHITECTURE.md` (this file)

**Responsibilities**:
- Single-run and scheduled monitoring execution
- Report generation in JSON and TXT formats
- File I/O and report persistence
- Test suite for discovery and benchmark modules
- User-facing documentation

**Key Classes**:
- `MonitorScheduler`: Orchestrates monitoring runs (single or periodic)
- `ReportGenerator`: Formats and persists results to disk

**Design Decisions**:
- Dual report format: JSON for automation/analysis, TXT for human readability
- Timestamped filenames prevent overwriting historical data
- Scheduler sleeps in 1-second chunks for responsive shutdown on SIGINT/SIGTERM
- Signal handlers enable graceful shutdown without data loss

**Reporting Format**:
- Summary statistics at top for quick overview
- Fastest mirror highlighted prominently
- All results included for comprehensive analysis
- Timestamps in ISO format for easy parsing

## Configuration Management

### Mirror Configuration Schema

```json
{
  "metadata": {
    "version": "1.0",
    "last_updated": "YYYY-MM-DD",
    "description": "..."
  },
  "pip": {
    "iranian_mirrors": [...],
    "global_mirrors": [...]
  },
  "npm": { ... },
  "apt": { ... }
}
```

**Per-Mirror Fields**:
- `name`: Human-readable identifier
- `url`: Base URL for package manager configuration
- `country`: ISO country code (IR for Iran)
- `description`: Human-readable description
- `test_endpoint`: Specific URL to probe for performance testing

**Extensibility**: New mirrors added by editing JSON; no code changes required

## Error Handling & Resilience

### Network Failures
- Timeouts: Configurable (default 10s); mirrors marked as failed
- Connection errors: Retry logic (2 attempts); failure logged with error message
- HTTP errors: Non-2xx/3xx status codes logged but don't crash the system

### Graceful Degradation
- If all mirrors fail: Report generated showing all failures
- Iran-only mode with no Iranian mirrors: Clear error message
- Invalid configuration: Detailed error message with guidance

### Signal Handling
- SIGINT (Ctrl+C): Scheduler stops gracefully after current run
- SIGTERM: Same graceful shutdown behavior
- Prevents data corruption during shutdown

## Performance Considerations

### Speed
- Concurrent probing: 10 mirrors tested in ~10 seconds (not 100 seconds)
- HEAD requests minimize data transfer
- Timeout prevents slow mirrors from blocking others

### Resource Usage
- Thread pool limits concurrent connections
- Stream responses prevent loading large files into memory
- Reports written incrementally (not all buffered)

### Reproducibility
- Pinned dependency versions (requests==2.31.0)
- Consistent TTFB measurement methodology
- Deterministic ranking algorithm

## Security Considerations

### No Credential Exposure
- All mirrors are public; no authentication required
- Configuration file contains only public URLs

### Safe Defaults
- Reasonable timeouts prevent resource exhaustion
- No arbitrary code execution from configuration
- User-Agent header identifies the tool

## Testing Strategy

### Unit Tests
- `test_discovery.py`: Mirror loading, filtering, Iran-only mode
- `test_benchmark.py`: Result formatting, ranking logic, fastest selection

### Integration Testing
- `make test`: End-to-end validation with real configuration
- List-mirrors command verifies configuration integrity

### Manual Testing Guidance
- Test each package manager (pip, npm, apt)
- Test Iran-only mode
- Test scheduled mode (interrupt with Ctrl+C)
- Verify report generation

## Deployment & Usage Patterns

### Single-Shot Usage
```bash
make run PACKAGE_MANAGER=pip IRAN_ONLY=1
```
Use case: Quick check before configuring package manager

### Continuous Monitoring
```bash
make schedule INTERVAL=3600
```
Use case: Track mirror performance over time; detect degradation

### Historical Analysis
- JSON reports in `reports/` directory
- Parse with scripts for trending, alerting, etc.

### Cron Integration
```bash
0 * * * * cd /path/to/mirror && make run >> /var/log/mirror.log 2>&1
```

## Future Enhancement Opportunities

### Potential Improvements (Not Implemented)
1. **Database storage**: Replace file-based reports with SQLite for easier querying
2. **Alerting**: Send notifications when fastest mirror changes or all mirrors fail
3. **Web dashboard**: Visualize historical trends and current status
4. **Geolocation-aware**: Detect user location and prioritize nearby mirrors
5. **Package-specific testing**: Test with actual package downloads, not just metadata
6. **Mirror health scores**: Combine TTFB with uptime percentage and success rate

### Why Not Implemented
- Project scope: Lab assignment focuses on core functionality
- Complexity: Keep the tool simple and maintainable
- Dependencies: Avoid additional external dependencies

## Known Limitations

1. **TTFB vs. Download Speed**: Fast TTFB doesn't guarantee fast downloads, but it's the best proxy under bandwidth restrictions
2. **Test Endpoint Availability**: If a mirror's test endpoint changes, config must be updated
3. **No Authentication**: Assumes all mirrors are public (true for package managers)
4. **IPv4 Only**: No explicit IPv6 support (relies on system/requests defaults)
5. **Single Metric**: TTFB is primary; doesn't measure mirror completeness or freshness

## Design Trade-offs

### Concurrency Model: Threads vs. Async
**Chosen**: ThreadPoolExecutor (threads)
**Rationale**: 
- Simpler code; easier to understand and debug
- Requests library is blocking; async would require aiohttp (extra dependency)
- I/O-bound workload fits threads well
- 10 concurrent probes is sufficient; async overhead not justified

### Configuration: JSON vs. YAML vs. Code
**Chosen**: JSON
**Rationale**:
- Standard library support (no dependencies)
- Widely understood format
- Easy to validate and parse
- Human-editable for adding mirrors

### Reporting: Files vs. Database
**Chosen**: Files (JSON + TXT)
**Rationale**:
- Zero-setup (no database installation)
- Human-readable option (TXT) for quick inspection
- Machine-parseable option (JSON) for automation
- Simple backup and version control

### Metric: TTFB vs. Download Speed
**Chosen**: TTFB
**Rationale**: See "Performance Metric" section above

## Conclusion

This architecture prioritizes **resilience** (Iran-first strategy), **reliability** (TTFB metric), and **simplicity** (clear module boundaries, minimal dependencies). The three-part split enables parallel development while maintaining clean integration points.
