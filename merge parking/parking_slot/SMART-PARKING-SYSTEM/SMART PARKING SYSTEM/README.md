# Smart Parking System - Complete Solution

A comprehensive smart parking management system with camera monitoring, QR code scanning, and web interface for automated parking slot assignment.

## Features

- 🎥 **Camera Monitoring**: Detects cars entering the parking area
- 📱 **QR Code Scanning**: Scans QR codes for car identification
- 🎯 **Intelligent Assignment**: Automatically assigns nearest available parking slot
- 🌐 **Web Interface**: Beautiful web app for monitoring and management
- 📊 **Real-time Status**: Live parking availability updates
- 💾 **Persistent Storage**: JSON-based configuration and slot tracking

## System Architecture

```
Smart Parking System
├── parking_manager.py    # Core parking slot management
├── camera_monitor.py     # Camera monitoring for car entry
├── qr_scanner.py         # QR code scanning functionality
├── app.py                # Flask web application
├── main.py               # Main entry point (standalone mode)
└── templates/
    └── index.html        # Web interface
```

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. For QR code scanning, you may also need:
```bash
# Windows (if pyzbar fails)
pip install pyzbar
# If issues, install zbar library separately

# Linux
sudo apt-get install libzbar0
pip install pyzbar
```

## Usage

### Option 1: Web Application (Recommended)

Start the web server:
```bash
python app.py
```

Open your browser and go to:
```
http://localhost:5000
```

The web interface allows you to:
- View parking statistics in real-time
- Scan QR codes
- Assign parking slots
- Release slots
- View all parking slots

### Option 2: Standalone Mode (Camera Monitoring)

Run the main system with automatic camera monitoring:
```bash
python main.py
```

The system will:
1. Monitor camera for car entry
2. When car is detected, scan QR code
3. Assign nearest available slot
4. Display directions to driver

### Option 3: Manual Entry Mode (Testing)

For testing without camera:
```bash
python main.py --manual
```

## API Endpoints

The web application provides REST API endpoints:

- `GET /api/status` - Get parking statistics
- `GET /api/slots` - Get all parking slots
- `GET /api/slot/<slot_id>` - Get specific slot information
- `POST /api/assign` - Assign slot manually
- `POST /api/release` - Release a slot
- `POST /api/scan_qr` - Scan QR code from camera
- `POST /api/car_entry` - Handle car entry with QR code

### Example API Usage

```python
import requests

# Get status
response = requests.get('http://localhost:5000/api/status')
print(response.json())

# Assign slot
response = requests.post('http://localhost:5000/api/car_entry', 
                        json={'qr_code': 'QR123456'})
print(response.json())

# Release slot
response = requests.post('http://localhost:5000/api/release',
                        json={'qr_code': 'QR123456'})
print(response.json())
```

## Configuration

The system automatically creates a `parking_config.json` file with default settings:
- 36 parking slots (6 lanes × 6 slots per lane)
- Entry point coordinates
- Slot positions

You can modify `parking_config.json` to customize:
- Number of lanes and slots
- Slot positions
- Entry point location

## How It Works

1. **Car Entry Detection**: Camera monitors entry point for vehicles
2. **QR Code Scanning**: When car is detected, system prompts for QR scan
3. **Slot Assignment**: System finds nearest available slot from entry point
4. **Direction Display**: Driver receives instructions with lane and slot number
5. **Slot Release**: When car exits, slot is released using QR code

## Nearest Slot Algorithm

The system uses Euclidean distance from entry point to find the nearest available slot:
- Calculates distance: `√((x₁-x₂)² + (y₁-y₂)²)`
- Selects slot with minimum distance
- Ensures efficient parking space utilization

## Testing

1. **Without Camera**: Use manual entry mode
   ```bash
   python main.py --manual
   ```

2. **With Camera**: Ensure camera is connected and run:
   ```bash
   python main.py
   ```

3. **Web Interface**: Start Flask app and test via browser:
   ```bash
   python app.py
   ```

## File Structure

```
SMART-PARKING-SYSTEM/
├── SMART PARKING SYSTEM/
│   ├── parking_manager.py      # Parking slot management
│   ├── camera_monitor.py       # Camera monitoring
│   ├── qr_scanner.py           # QR code scanning
│   ├── app.py                  # Flask web app
│   ├── main.py                 # Standalone main
│   ├── requirements.txt        # Dependencies
│   ├── parking_config.json     # Configuration (auto-generated)
│   ├── templates/
│   │   └── index.html          # Web UI
│   └── README.md               # This file
```

## Troubleshooting

### Camera Issues
- Ensure camera is connected and not in use by another application
- Try different camera IDs (0, 1, 2, etc.)
- Check camera permissions

### QR Scanning Issues
- Install `pyzbar` and zbar library
- Ensure good lighting for QR code scanning
- Hold QR code steady in front of camera

### Web App Issues
- Ensure port 5000 is available
- Check firewall settings
- Try accessing via `127.0.0.1:5000` instead of `localhost:5000`

## Future Enhancements

- Database integration (SQLite/PostgreSQL)
- Multi-camera support
- Parking history and analytics
- Mobile app integration
- SMS/Email notifications
- Payment integration
- Machine learning for better car detection

## License

This project is open source and available for modification and distribution.

## Support

For issues or questions, please check the code comments or create an issue in the repository.







