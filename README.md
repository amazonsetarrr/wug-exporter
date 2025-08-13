# WhatsUp Gold Prometheus Exporter

A FastAPI-based Prometheus exporter that collects metrics from WhatsUp Gold's REST API and exposes them for Prometheus scraping.

## Overview

This exporter creates a bridge between WhatsUp Gold and Prometheus/Grafana by:
- Fetching device status and alerts from WUG's REST API
- Exposing metrics in Prometheus format at `/metrics` endpoint
- Providing real-time monitoring data for Grafana dashboards

## Prerequisites

- Python 3.10+
- WhatsUp Gold server with REST API access
- Prometheus server
- Grafana (optional, for visualization)

## Installation

1. Clone this repository:
```bash
git clone <your-repo-url>
cd wug_exporter
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment variables:
   - Edit `.env` file with your WhatsUp Gold credentials:
```env
WUG_URL=https://your-wug-server/api/v1
WUG_USER=your_api_username
WUG_PASS=your_api_password
```

## Usage

### Running the Exporter

**Windows:**
```bash
start.bat
```

**Linux/Mac:**
```bash
export WUG_URL="https://your-wug-server/api/v1"
export WUG_USER="your_api_username"
export WUG_PASS="your_api_password"
uvicorn app:app --host 0.0.0.0 --port 8000
```

### Testing

Verify the exporter is working:
```bash
curl http://localhost:8000/metrics
```

## Prometheus Configuration

Add this job to your `prometheus.yml`:

```yaml
scrape_configs:
  - job_name: "wug_fastapi"
    metrics_path: /metrics
    static_configs:
      - targets: ["your-exporter-host:8000"]
    scrape_interval: 30s
    scrape_timeout: 20s
```

Reload Prometheus and verify the target is UP at `/targets`.

## Grafana Setup

1. Add Prometheus data source:
   - Go to Connections → Add data source → Prometheus
   - URL: `http://your-prometheus-host:9090`
   - Save & test

2. Use these PromQL queries for dashboards:

**Devices Up (count):**
```promql
sum(wug_device_status)
```

**Devices Down (count):**
```promql
sum(1 - wug_device_status)
```

**Down devices by name (table):**
```promql
wug_device_status == 0
```

**Active alerts:**
```promql
wug_active_alerts
```

**Scrape duration:**
```promql
wug_scrape_seconds
```

## Metrics Exported

- `wug_device_status{device, ip}` - Device status (1=Up, 0=Down)
- `wug_active_alerts` - Total number of active alerts
- `wug_scrape_seconds` - Time spent scraping WUG API

## Security Notes

- For production, use proper SSL certificates instead of `verify=False`
- Run behind a reverse proxy with TLS
- Restrict access to internal networks only
- Keep API credentials secure

## Troubleshooting

- If using self-signed certificates, set `REQUESTS_CA_BUNDLE=/path/to/ca.pem`
- Align scrape intervals with WUG API rate limits
- Monitor label cardinality to avoid performance issues

## License

MIT License