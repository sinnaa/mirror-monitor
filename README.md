# Package Mirror Monitoring & Performance Measurement System

A resilience-focused tool designed for Iranian users to identify the fastest available package mirrors during network throttling or internet shutdown conditions. The system prioritizes Iranian domestic mirrors while maintaining global mirrors as fallbacks.

## Purpose

During international bandwidth restrictions or complete internet shutdowns, Iranian domestic mirrors (hosted by universities, ISPs, and local providers) remain accessible while international sources become unreachable. This tool helps you:

- **Identify the fastest available mirror** for your package manager
- **Prioritize Iranian domestic mirrors** that stay reachable during network disruptions
- **Monitor mirror performance over time** with automated scheduled checks
- **Generate detailed reports** for historical tracking and analysis

## Supported Package Managers

- **pip** (Python/PyPI)
- **npm** (Node.js)
- **apt** (Ubuntu/Debian)

## Features

- **Iran-first mirror strategy**: Domestic mirrors tested first, global mirrors as fallbacks
- **Iran-only mode**: Restrict testing to domestic mirrors only (shutdown scenario)
- **Time To First Byte (TTFB) metric**: Most reliable indicator of mirror responsiveness
- **Concurrent testing**: Fast parallel probing of multiple mirrors
- **Periodic monitoring**: Automated scheduled execution with configurable intervals
- **Comprehensive reporting**: JSON (machine-readable) and TXT (human-readable) formats
- **Graceful error handling**: Network failures and unreachable mirrors handled cleanly

## Installation & Setup

### Prerequisites

- Python 3.8 or higher
- pip package manager
- Internet connection (for initial setup)

### Quick Setup

```bash
# Clone or download the repository
cd mirror

# Build and install (one command)
make setup

# Or manually:
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

## Usage

### Basic Usage

```bash
# Test pip mirrors once
make run

# Or directly:
source venv/bin/activate
mirror-monitor --package-manager pip
```

### Iran-Only Mode (Shutdown Scenario)

When international bandwidth is blocked, use Iran-only mode to test only domestic mirrors:

```bash
# Using make
make run IRAN_ONLY=1

# Or directly
mirror-monitor --package-manager pip --iran-only
```

### Test Different Package Managers

```bash
# Test npm mirrors
make run PACKAGE_MANAGER=npm

# Test apt mirrors
make run PACKAGE_MANAGER=apt

# Direct command
mirror-monitor --package-manager npm
```

### Scheduled Monitoring

Run continuous monitoring at regular intervals:

```bash
# Monitor every hour (default)
make schedule

# Custom interval (every 30 minutes)
make schedule INTERVAL=1800

# Schedule with Iran-only mode
make schedule IRAN_ONLY=1 INTERVAL=3600

# Direct command
mirror-monitor --package-manager pip --schedule --interval 3600
```

### List Available Mirrors

```bash
# List all pip mirrors
make list-mirrors

# List only Iranian mirrors
make list-mirrors IRAN_ONLY=1

# List npm mirrors
make list-mirrors PACKAGE_MANAGER=npm

# Direct command
mirror-monitor --list-mirrors --package-manager pip
```

### All Available Commands

```bash
make help              # Show all available commands
make setup             # Create virtual environment and install dependencies
make build             # Build the package
make install           # Install in development mode
make run               # Run a single monitoring cycle
make schedule          # Run scheduled monitoring
make test              # Run test suite
make list-mirrors      # List available mirrors
make clean             # Remove generated files
```

## Example Output

### Single Run Output

```
======================================================================
Starting monitoring run at 2026-06-10 14:30:45
Package Manager: pip
Iran-Only Mode: No
======================================================================

Loading mirror configuration...
Found 7 mirrors to test

Probing mirrors...

Results:
----------------------------------------------------------------------
1. Balad Mirror (ArvanCloud) (IR): TTFB=45.23ms, Status=200
2. Sabz Mirror (IR): TTFB=67.89ms, Status=200
3. Tsinghua Mirror (CN): TTFB=120.45ms, Status=200
4. PyPI Official (US): TTFB=456.78ms, Status=200
5. Aliyun Mirror (CN): TTFB=890.12ms, Status=200

======================================================================
FASTEST MIRROR: Balad Mirror (ArvanCloud)
URL: https://mirror.arvancloud.ir/pypi/simple/
TTFB: 45.23 ms
Country: IR
======================================================================

Report saved:
  JSON: reports/monitor_pip_20260610_143045.json
  TXT:  reports/monitor_pip_20260610_143045.txt
```

### Using the Fastest Mirror

Once you've identified the fastest mirror, configure your package manager:

**For pip:**
```bash
# Temporary (one command)
pip install --index-url https://mirror.arvancloud.ir/pypi/simple/ package-name

# Permanent (edit ~/.pip/pip.conf or pip.ini)
[global]
index-url = https://mirror.arvancloud.ir/pypi/simple/
```

**For npm:**
```bash
# Temporary
npm install --registry https://registry.npmjs.arvancloud.ir/ package-name

# Permanent
npm config set registry https://registry.npmjs.arvancloud.ir/
```

**For apt:**
```bash
# Edit /etc/apt/sources.list
# Replace archive.ubuntu.com with mirror.aut.ac.ir
sudo sed -i 's|archive.ubuntu.com|mirror.aut.ac.ir|g' /etc/apt/sources.list
sudo apt update
```

## Configuration

Mirror configurations are stored in `mirror_monitor/config/mirrors.json`. You can add custom mirrors:

```json
{
  "pip": {
    "iranian_mirrors": [
      {
        "name": "Your Custom Mirror",
        "url": "https://your-mirror.ir/pypi/simple/",
        "country": "IR",
        "description": "Custom PyPI mirror",
        "test_endpoint": "https://your-mirror.ir/pypi/simple/requests/"
      }
    ]
  }
}
```

## Reports

Reports are saved in the `reports/` directory with timestamps:

- **JSON format**: `monitor_pip_20260610_143045.json` (machine-readable)
- **TXT format**: `monitor_pip_20260610_143045.txt` (human-readable)

Reports include:
- Timestamp and configuration
- Summary statistics (total tested, successful, failed)
- Fastest mirror details
- Complete results for all mirrors tested

## Advanced Usage

### Custom Timeout

```bash
mirror-monitor --package-manager pip --timeout 15
```

### Custom Report Directory

```bash
mirror-monitor --package-manager pip --report-dir /tmp/mirror-reports
```

### Scheduling with Cron

For system-level scheduling, add to crontab:

```bash
# Run every hour
0 * * * * cd /path/to/mirror && make run >> /var/log/mirror-monitor.log 2>&1

# Or use the built-in scheduler
@reboot cd /path/to/mirror && make schedule >> /var/log/mirror-monitor.log 2>&1
```

## Troubleshooting

### All Mirrors Failed

If all mirrors fail in Iran-only mode during a shutdown:
- Wait and retry (mirrors may be temporarily down)
- Check if specific university/ISP networks have restrictions
- Try the list-mirrors command to verify configuration

### Virtual Environment Issues

```bash
# Clean and rebuild
make clean
make setup
```

### Permission Errors

```bash
# Ensure write permissions for reports directory
mkdir -p reports
chmod 755 reports
```

## Testing

Run the test suite:

```bash
make test

# Or directly
source venv/bin/activate
python -m pytest tests/ -v
```

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed technical documentation including:
- System architecture and data flow
- Performance metric rationale (TTFB)
- Iran-first mirror strategy
- Design decisions and trade-offs

## License

This project is created for educational purposes as part of the Software Engineering Lab course.

## Contributing

This is a lab project with specific team assignments. See internal documentation for contribution guidelines.

## Team

- **Sina**: Discovery module, project foundation, build system
- **Mobina**: Performance measurement engine, benchmarking logic
- **Ali**: Scheduling, reporting, and documentation
