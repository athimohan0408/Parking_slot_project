-- Creates BOTH databases used by this project:
-- 1) parking_space_detection (parking slot occupancy + history)
-- 2) anpr_db (vehicles + detected license plates)

-- Recommended encoding
SET NAMES utf8mb4;
SET time_zone = '+00:00';

-- --------------------------
-- PARKING SPACE DETECTION DB
-- --------------------------
CREATE DATABASE IF NOT EXISTS parking_space_detection
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE parking_space_detection;

-- Stores geometry/metadata for each parking slot
CREATE TABLE IF NOT EXISTS parking_slots (
  slot_id INT NOT NULL AUTO_INCREMENT,
  slot_name VARCHAR(32) NOT NULL,
  x_position INT NOT NULL,
  y_position INT NOT NULL,
  width INT NOT NULL,
  height INT NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (slot_id),
  UNIQUE KEY uq_parking_slots_slot_name (slot_name)
);

-- Stores latest occupancy status per slot (one row per slot)
CREATE TABLE IF NOT EXISTS slot_status (
  slot_id INT NOT NULL,
  is_occupied TINYINT(1) NOT NULL DEFAULT 0,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (slot_id),
  CONSTRAINT fk_slot_status_slot
    FOREIGN KEY (slot_id) REFERENCES parking_slots(slot_id)
    ON DELETE CASCADE
);

-- Stores historical detections
CREATE TABLE IF NOT EXISTS detection_history (
  id INT NOT NULL AUTO_INCREMENT,
  slot_id INT NOT NULL,
  detected_status VARCHAR(16) NOT NULL,
  detected_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_detection_history_slot_time (slot_id, detected_at),
  CONSTRAINT fk_detection_history_slot
    FOREIGN KEY (slot_id) REFERENCES parking_slots(slot_id)
    ON DELETE CASCADE
);


-- --------------------------
-- ANPR DB
-- --------------------------
CREATE DATABASE IF NOT EXISTS anpr_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE anpr_db;

CREATE TABLE IF NOT EXISTS vehicles (
  id INT NOT NULL AUTO_INCREMENT,
  car_id INT NOT NULL,
  vehicle_type VARCHAR(32) NULL,
  license_number VARCHAR(32) NULL,
  confidence FLOAT NULL,
  first_seen INT NULL,
  last_seen INT NULL,
  source VARCHAR(255) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_vehicles_license_number (license_number),
  KEY idx_vehicles_car_id (car_id)
);


