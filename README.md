# PulseWatch – Automated Website Monitoring (Intern 2 modules)

This project contains the **Intern 2** part only:
- SQLite historical monitoring storage
- Alert generation and read/unread handling
- Dashboard analytics
- CSV and PDF report downloads
- Responsive, mobile-app-style frontend

The website checker, content comparison engine and scheduler belong to Intern 1. This project accepts their results through `POST /api/monitoring-result`.

## Run on Windows / VS Code

Open a terminal in this folder:

```powershell
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m backend.app
```

Open `http://127.0.0.1:5000` in your browser.

Click **Load demo data** to test the dashboard before Intern 1's module is ready.

## Integration contract for Intern 1

Send a POST request to `http://127.0.0.1:5000/api/monitoring-result` with JSON:

```json
{
  "website_url": "https://example.com",
  "status": "UP",
  "response_time": 340,
  "content_changed": false
}
```

`status` must be `UP`, `DOWN`, `ERROR`, or `TIMEOUT`. `response_time` is milliseconds and can be null. `content_changed` is true or false.

Example Python call from Intern 1:

```python
import requests

requests.post(
    "http://127.0.0.1:5000/api/monitoring-result",
    json={
        "website_url": "https://example.com",
        "status": "UP",
        "response_time": 340,
        "content_changed": False
    },
    timeout=5
)
```

## API endpoints

- `GET /api/dashboard`
- `GET /api/history`
- `GET /api/alerts`
- `POST /api/alerts/<id>/read`
- `GET /api/analytics/response-times`
- `POST /api/monitoring-result`
- `GET /api/reports/history.csv`
- `GET /api/reports/summary.pdf`
- `POST /api/demo-data`

## Notes

- The dashboard uses Chart.js from a CDN, so the chart requires an internet connection.
- Demo records are clearly sample data; they are not live checks.
- The current uptime card is based on the latest saved status per website, not a time-weighted SLA calculation.
- Alerts are de-duplicated for consecutive DOWN checks and repeated slow checks. Content-change alerts are created for each reported change.
- For production deployment, add authentication, HTTPS, access controls, retention policies and email/SMS notification providers.
