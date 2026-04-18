# Quick Start Guide

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Choose Your Mode

### Mode A: Web Application (Best for Full System)

1. Start the web server:
```bash
python app.py
```

2. Open browser:
```
http://localhost:5000
```

3. Features:
   - Real-time parking status
   - QR code scanning button
   - Assign/release slots
   - Visual slot overview

### Mode B: Automatic Camera Monitoring

1. Connect your camera (for car entry detection)

2. Run the system:
```bash
python main.py
```

3. What happens:
   - Camera monitors for cars
   - When car detected → scans QR code
   - Assigns nearest slot automatically
   - Shows directions to driver

### Mode C: Manual Testing (No Camera Needed)

1. Run manual mode:
```bash
python main.py --manual
```

2. Enter QR code when prompted

3. System assigns nearest slot

## Step 3: Test the System

### Quick Test (Manual Mode):

```bash
python main.py --manual
```

When prompted:
- Enter QR code: `TEST123`
- Vehicle type: `car` (or press Enter)
- See assigned slot!

### Web Interface Test:

1. Start: `python app.py`
2. Open: `http://localhost:5000`
3. Click "Scan QR Code" or enter QR manually
4. Click "Assign Slot"
5. See assigned slot with directions!

## Example Workflow

1. **Car Arrives** → Camera detects entry
2. **Driver Scans QR** → QR code scanned (or entered manually)
3. **System Assigns** → Nearest available slot assigned
4. **Directions Given** → "Go to Lane X, Slot Y"
5. **Driver Parks** → Car parks in assigned slot
6. **Car Exits** → QR code scanned again to release slot

## Configuration

The system creates `parking_config.json` automatically with:
- 36 slots (6 lanes × 6 slots)
- Default entry point
- Slot positions

You can edit this file to customize your parking layout.

## Troubleshooting

**Problem**: Camera not working
- **Solution**: Try different camera IDs or use manual mode

**Problem**: QR scanning not working
- **Solution**: Install pyzbar: `pip install pyzbar`

**Problem**: Web app won't start
- **Solution**: Check if port 5000 is available, try another port

**Problem**: No slots available
- **Solution**: Release slots manually via web interface or check parking_config.json

## Next Steps

1. Customize parking layout in `parking_config.json`
2. Adjust camera settings in `camera_monitor.py`
3. Customize web interface in `templates/index.html`
4. Integrate with your existing systems via API

Enjoy your Smart Parking System! 🚗







