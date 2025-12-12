# DDoS Firewall - Real-time Monitoring System

A production-ready DDoS protection firewall with real-time monitoring capabilities.

## Features

- 🛡️ **Real-time DDoS Protection**: Rate limiting and automatic IP blocking
- 📊 **Live Monitoring Dashboard**: WebSocket-based real-time updates
- 🔍 **Attack Pattern Detection**: Identifies and logs suspicious patterns
- 📈 **Comprehensive Statistics**: 24-hour analytics and reporting
- 🚫 **IP Blocking**: Automatic blocking of malicious IPs
- 💾 **MySQL Database**: Persistent storage for logs and statistics

## Tech Stack

- **Backend**: Python 3.8+, FastAPI
- **Database**: MySQL
- **Frontend**: HTML, CSS, JavaScript (Vanilla)
- **Real-time**: WebSockets

## Installation

1. **Clone the repository**
   ```bash
   cd ddos_firewall
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up MySQL database**
   ```sql
   CREATE DATABASE ddos_firewall;
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials
   ```

5. **Run the application**
   ```bash
   uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
   ```

6. **Access the dashboard**
   Open your browser and navigate to `http://localhost:8000`

## Configuration

Edit the `.env` file to configure:

- Database connection settings
- Rate limiting thresholds
- Block duration
- Monitoring intervals

## API Endpoints

### Monitoring
- `GET /api/monitoring/stats` - Get current statistics
- `WebSocket /api/monitoring/ws` - Real-time updates

### Statistics
- `GET /api/stats/requests?hours=24` - Request statistics
- `GET /api/stats/attacks?hours=24` - Attack statistics
- `GET /api/stats/blocked-ips?active_only=true` - Blocked IPs list

## Project Structure

```
ddos_firewall/
├── backend/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration settings
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py    # Database connection
│   │   └── models.py        # SQLAlchemy models
│   ├── middleware/
│   │   ├── __init__.py
│   │   └── ddos_protection.py  # DDoS protection middleware
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── monitoring.py    # Monitoring endpoints
│   │   └── stats.py         # Statistics endpoints
│   └── utils/
│       ├── __init__.py
│       └── rate_limiter.py  # Rate limiting logic
├── frontend/
│   ├── index.html           # Main dashboard
│   ├── styles.css           # Styling
│   └── app.js               # Frontend logic
├── requirements.txt
├── .env.example
└── README.md
```

## Production Deployment

1. Set `DEBUG=False` in `.env`
2. Use a production ASGI server like Gunicorn with Uvicorn workers
3. Set up proper MySQL connection pooling
4. Configure reverse proxy (Nginx) for static files
5. Enable SSL/TLS certificates
6. Set up proper firewall rules

## License

MIT License



