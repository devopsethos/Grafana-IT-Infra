# Grafana PowerPoint Report Generator

Script otomatis untuk generate laporan monitoring dari Grafana dalam format PowerPoint.

## Prerequisites

```bash
# Install Python dependencies
pip3 install -r requirements.txt
```

## Usage

### Basic Usage
```bash
python3 generate_grafana_report.py
```

### Konfigurasi

Edit `generate_grafana_report.py` untuk customize:

```python
# URL Grafana (default: localhost)
GRAFANA_URL = "http://localhost:3000"

# Dashboard yang akan di-report
DASHBOARD_UID = "rYdddlPWk"
DASHBOARD_SLUG = "Monver-Devops-IT"

# Panel yang akan diambil
PANELS = [
    {"id": 2, "title": "CPU Usage"},
    {"id": 4, "title": "Memory Usage"},
    {"id": 6, "title": "Network Latency"},
    {"id": 8, "title": "Error Rate"},
]

# Time range (dalam jam)
TIME_RANGE_HOURS = 24
```

## Output

Script akan generate:
- `Grafana_Report_YYYYMMDD_HHMM.pptx` - PowerPoint file
- `report_images/` - Folder berisi panel images

## Struktur Report

1. **Title Slide**
   - Judul report
   - Tanggal & waktu
   
2. **Executive Summary**
   - Status overall (HEALTHY/WARNING/CRITICAL)
   - Key issues
   - Highlights

3. **Panel Slides**
   - Satu slide per panel
   - Full-size screenshot
   - Panel title

## Troubleshooting

### Error: No panels could be downloaded

**Cek Grafana running:**
```bash
docker ps | grep grafana
```

**Cek renderer running:**
```bash
docker ps | grep renderer
```

**Test Grafana endpoint:**
```bash
curl -I http://localhost:3000/
```

**Test rendering endpoint:**
```bash
curl -I "http://localhost:3000/render/d-solo/rYdddlPWk/Monver-Devops-IT?panelId=2&width=800&height=400"
```

### Error: Panel data not available

- Pastikan panel ID benar (cek di Grafana UI)
- Cek dashboard UID dan slug
- Verify anonymous access enabled di Grafana

### Error: File too small

- Renderer mungkin return error page
- Cek Grafana logs: `docker logs mk_grafana`
- Cek renderer logs: `docker logs mk_grafana_renderer`

## Cara Mendapatkan Panel ID

1. Buka dashboard di Grafana
2. Klik panel yang ingin di-report
3. Pilih "View" atau "Edit"
4. Lihat URL: `...&viewPanel=123` → Panel ID = 123

## Automation dengan Cron

Generate report otomatis setiap hari jam 8 pagi:

```bash
# Edit crontab
crontab -e

# Tambahkan line ini
0 8 * * * cd /home/ubuntu/GrafanaMonserver && /usr/bin/python3 generate_grafana_report.py
```

## Advanced Configuration

### Custom Time Range

```python
# Last 6 hours
TIME_RANGE_HOURS = 6

# Last 7 days
TIME_RANGE_HOURS = 168
```

### Image Size

```python
IMG_WIDTH = 1200   # pixels
IMG_HEIGHT = 600   # pixels
```

### Report Title

```python
REPORT_TITLE = "Weekly Infrastructure Report"
```

## Examples

### Generate Daily Report
```bash
python3 generate_grafana_report.py
```

### Generate with Custom Name
```python
PPT_FILE = "Weekly_Report.pptx"
```

## Support

Untuk issues atau pertanyaan:
- Check logs: `docker logs mk_grafana`
- Review [UPGRADE_REPORT.md](UPGRADE_REPORT.md)
- Contact: devops@ethos.co.id
