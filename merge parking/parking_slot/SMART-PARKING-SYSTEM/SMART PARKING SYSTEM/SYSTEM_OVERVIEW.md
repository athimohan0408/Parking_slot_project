# Smart Parking System - Complete System Overview

## 🎯 What This System Does

This is a **complete smart parking management system** that:

1. **Monitors camera** for cars entering the parking area
2. **Scans QR codes** for car identification/registration
3. **Automatically assigns** the nearest available parking slot
4. **Provides directions** to drivers via web interface
5. **Tracks parking** in real-time with a beautiful web dashboard

## 📁 Files Created

### Core Modules

1. **`parking_manager.py`** 
   - Manages all parking slots
   - Finds nearest available slot
   - Handles slot assignment/release
   - Stores configuration in JSON

2. **`camera_monitor.py`**
   - Monitors camera for car entry
   - Uses background subtraction (MOG2) for detection
   - Triggers QR scanning when car detected

3. **`qr_scanner.py`**
   - Scans QR codes from camera or images
   - Supports both pyzbar and OpenCV QR detectors
   - Handles timeout and error cases

4. **`app.py`**
   - Flask web application
   - REST API endpoints
   - Serves web interface

5. **`main.py`**
   - Standalone application
   - Coordinates camera monitoring + QR scanning
   - Command-line interface

6. **`templates/index.html`**
   - Beautiful web dashboard
   - Real-time parking status
   - QR scanning interface
   - Slot visualization

## 🚀 How to Use

### Option 1: Web Application (Recommended)

```bash
# Install dependencies
pip install -r requirements.txt

# Start web server
python app.py

# Open browser
# Go to: http://localhost:5000
```

**Features:**
- Real-time parking statistics
- QR code scanning button
- Manual slot assignment
- Slot release functionality
- Visual slot grid (vacant/occupied)

### Option 2: Automatic Mode

```bash
# Run with camera monitoring
python main.py
```

**What happens:**
1. Camera monitors for car entry
2. Car detected → QR scanner activates
3. QR code scanned → Slot assigned
4. Directions displayed to driver

### Option 3: Manual Mode (Testing)

```bash
# Run manual entry mode
python main.py --manual
```

**For testing without camera:**
- Enter QR code manually
- System assigns nearest slot
- Shows directions

## 🔧 System Flow

```
1. Car Arrives at Entry
   ↓
2. Camera Detects Car
   ↓
3. QR Code Scanner Activates
   ↓
4. QR Code Scanned
   ↓
5. System Finds Nearest Available Slot
   ↓
6. Slot Assigned & Locked
   ↓
7. Directions Displayed to Driver
   ↓
8. Driver Parks Car
   ↓
9. (Later) Car Exits
   ↓
10. QR Code Scanned Again
   ↓
11. Slot Released
```

## 📊 API Endpoints

All endpoints are available at `http://localhost:5000/api/`

- `GET /api/status` - Get parking statistics
- `GET /api/slots` - Get all slots
- `GET /api/slot/<slot_id>` - Get specific slot
- `POST /api/car_entry` - Assign slot (JSON: `{"qr_code": "QR123"}`)
- `POST /api/release` - Release slot (JSON: `{"qr_code": "QR123"}`)
- `POST /api/scan_qr` - Scan QR from camera

## 🎨 Configuration

The system auto-creates `parking_config.json` with:
- 36 slots (6 lanes × 6 slots)
- Entry point coordinates
- Slot positions (x, y percentages)

You can customize:
- Number of lanes/slots
- Slot positions
- Entry point location

## 💡 Key Features

### Nearest Slot Algorithm
- Calculates distance from entry point to each slot
- Uses Euclidean distance formula
- Selects closest available slot
- Ensures efficient space usage

### Real-time Updates
- Web interface refreshes every 5 seconds
- Statistics update automatically
- Slot status changes immediately

### QR Code Integration
- Multiple QR scanner backends (pyzbar, OpenCV)
- Timeout handling
- Error recovery
- Manual input fallback

### Camera Monitoring
- Background subtraction (MOG2)
- Motion detection
- Car entry detection
- Configurable sensitivity

## 🔌 Integration Example

```python
import requests

# Assign slot via API
response = requests.post('http://localhost:5000/api/car_entry',
                        json={'qr_code': 'QR123456'})

data = response.json()
if data['success']:
    slot = data['data']
    print(f"Assigned: {slot['slot_id']}")
    print(f"Directions: {slot['instructions']}")

# Release slot
response = requests.post('http://localhost:5000/api/release',
                        json={'qr_code': 'QR123456'})
```

## 📝 Default Configuration

- **Total Slots**: 36
- **Layout**: 6 lanes × 6 slots per lane
- **Entry Point**: (0, 50) - Left side, middle
- **Slot Arrangement**: 3 rows, 2 columns

## 🛠️ Customization

1. **Change Layout**: Edit `parking_config.json`
2. **Adjust Detection**: Modify parameters in `camera_monitor.py`
3. **Customize UI**: Edit `templates/index.html`
4. **Add Features**: Extend API in `app.py`

## 📦 Dependencies

- `opencv-python` - Computer vision & camera
- `flask` - Web framework
- `flask-cors` - CORS support
- `numpy` - Numerical operations
- `pyzbar` - QR code scanning (optional)
- `Pillow` - Image processing

## ✅ Testing Checklist

- [x] Parking manager creates slots
- [x] Nearest slot algorithm works
- [x] Slot assignment/release functions
- [x] Configuration saves/loads
- [ ] Camera monitoring (requires camera)
- [ ] QR scanning (requires camera/QR codes)
- [ ] Web interface (test via browser)

## 🎓 Next Steps

1. **Test the system** in manual mode first
2. **Start web app** and explore interface
3. **Connect camera** for full automation
4. **Generate QR codes** for testing
5. **Customize layout** for your parking area
6. **Integrate** with your existing systems

## 🐛 Troubleshooting

**Issue**: Import errors
- **Fix**: Install dependencies: `pip install -r requirements.txt`

**Issue**: Camera not working
- **Fix**: Try different camera IDs, use manual mode for testing

**Issue**: QR scanning fails
- **Fix**: Install pyzbar, ensure good lighting

**Issue**: Web app won't start
- **Fix**: Check port 5000 availability, try different port

**Issue**: No slots showing
- **Fix**: Check `parking_config.json` exists and is valid

---

## 📞 Support

For issues:
1. Check error messages in console
2. Verify dependencies installed
3. Test individual modules
4. Check configuration file

Enjoy your Smart Parking System! 🚗✨







