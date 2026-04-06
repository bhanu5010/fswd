-- Health Monitoring Application Schema
-- Run this file in your MySQL client: mysql -u root -p < schema.sql

CREATE DATABASE IF NOT EXISTS healthmonitor CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE healthmonitor;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    phone VARCHAR(20),
    dob DATE,
    blood_group VARCHAR(5),
    height_cm FLOAT,
    weight_kg FLOAT,
    address TEXT,
    avatar VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Emergency contacts
CREATE TABLE IF NOT EXISTS emergency_contacts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    relationship VARCHAR(50),
    phone VARCHAR(20),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Family members
CREATE TABLE IF NOT EXISTS family_members (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    relationship VARCHAR(50),
    dob DATE,
    blood_group VARCHAR(5),
    height_cm FLOAT,
    weight_kg FLOAT,
    heart_rate INT DEFAULT 72,
    blood_pressure VARCHAR(10) DEFAULT '120/80',
    spo2 INT DEFAULT 98,
    temperature FLOAT DEFAULT 98.6,
    health_status ENUM('Excellent','Good','Fair','Critical') DEFAULT 'Good',
    avatar VARCHAR(255),
    last_checkup DATE,
    conditions TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Reports
CREATE TABLE IF NOT EXISTS reports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    patient_name VARCHAR(100) NOT NULL,
    family_member_id INT,
    report_type VARCHAR(100),
    filename VARCHAR(255) NOT NULL,
    original_name VARCHAR(255),
    file_size INT,
    description TEXT,
    ai_summary TEXT,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Camera captures
CREATE TABLE IF NOT EXISTS camera_captures (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    filename VARCHAR(255) NOT NULL,
    capture_type ENUM('image','video') DEFAULT 'image',
    analysis_result TEXT,
    captured_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Health logs
CREATE TABLE IF NOT EXISTS health_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    family_member_id INT NOT NULL,
    heart_rate INT,
    blood_pressure VARCHAR(10),
    spo2 INT,
    temperature FLOAT,
    weight_kg FLOAT,
    notes TEXT,
    logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (family_member_id) REFERENCES family_members(id) ON DELETE CASCADE
);

-- Alerts
CREATE TABLE IF NOT EXISTS health_alerts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    family_member_id INT,
    alert_type ENUM('warning','critical','info') DEFAULT 'info',
    message TEXT NOT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert demo user
INSERT IGNORE INTO users (id, name, email, phone, dob, blood_group, height_cm, weight_kg, address)
VALUES (1, 'Bhanu Chaudhary', 'bhanuChaudhary534@gmail.com', '+91 98765 43210',
        '1985-03-15', 'O+', 175.0, 72.5,
        '42, Green Park Colony, New Delhi - 110016');

-- Insert emergency contacts
INSERT IGNORE INTO emergency_contacts (user_id, name, relationship, phone) VALUES
(1, 'Priya Chaudhary', 'Spouse', '+91 98765 11111'),
(1, 'Dr. Rajesh Kumar', 'Family Doctor', '+91 98765 22222'),
(1, 'City Hospital', 'Hospital', '+91 11 2345 6789');

-- Insert family members
INSERT IGNORE INTO family_members (id, user_id, name, relationship, dob, blood_group, height_cm, weight_kg,
    heart_rate, blood_pressure, spo2, temperature, health_status, last_checkup, conditions) VALUES
(1, 1, 'Bhanu Chaudhary', 'Self', '1985-03-15', 'O+', 175.0, 72.5, 74, '118/78', 98, 98.4, 'Excellent', '2025-03-01', NULL),
(2, 1, 'Priya Chaudhary', 'Spouse', '1988-07-22', 'B+', 162.0, 58.0, 78, '115/75', 99, 98.6, 'Good', '2025-02-15', NULL),
(3, 1, 'Rohan Chaudhary', 'Son', '2012-11-05', 'O+', 152.0, 42.0, 88, '100/65', 99, 98.4, 'Good', '2025-01-20', 'Mild Asthma'),
(4, 1, 'Meena Devi', 'Mother', '1958-04-10', 'A+', 155.0, 65.0, 82, '140/90', 96, 98.8, 'Fair', '2025-03-10', 'Hypertension, Diabetes Type 2'),
(5, 1, 'Ramesh Chaudhary', 'Father', '1955-09-25', 'A+', 168.0, 78.0, 68, '130/85', 97, 98.6, 'Fair', '2025-02-28', 'Arthritis, High Cholesterol');

-- Insert sample reports
INSERT IGNORE INTO reports (user_id, patient_name, family_member_id, report_type, filename, original_name, file_size, description, ai_summary) VALUES
(1, 'Meena Devi', 4, 'Blood Test', 'report_001.pdf', 'blood_test_march.pdf', 245760,
 'Complete Blood Count March 2025',
 'CBC results show slightly elevated glucose (128 mg/dL) consistent with known Type 2 Diabetes. HbA1c at 7.2% - marginally above target. Recommend medication review and dietary adjustments. All other parameters within normal range.'),
(1, 'Ramesh Chaudhary', 5, 'X-Ray', 'report_002.pdf', 'xray_knee_feb.pdf', 512000,
 'Knee X-Ray February 2025',
 'Bilateral knee X-rays show moderate osteoarthritic changes with joint space narrowing. No fractures detected. Grade II arthritis confirmed. Physiotherapy and anti-inflammatory medication recommended.'),
(1, 'Bhanu Chaudhary', 1, 'ECG', 'report_003.pdf', 'ecg_annual.pdf', 189000,
 'Annual ECG Check',
 'ECG shows normal sinus rhythm at 74 bpm. No ST-segment abnormalities. PR interval, QRS duration, and QT interval all within normal limits. Excellent cardiac health.'),
(1, 'Rohan Chaudhary', 3, 'Pulmonary Function', 'report_004.pdf', 'pft_rohan.pdf', 310000,
 'Pulmonary Function Test',
 'PFT shows mild obstructive pattern consistent with mild asthma. FEV1/FVC ratio at 0.76. Good response to bronchodilator. Current inhaler regimen is adequate. Annual monitoring recommended.');

-- Insert health alerts
INSERT IGNORE INTO health_alerts (user_id, family_member_id, alert_type, message) VALUES
(1, 4, 'warning', 'Meena Devi''s blood pressure reading (140/90) is elevated. Please monitor and consult Dr. Kumar.'),
(1, 4, 'critical', 'HbA1c level slightly above target (7.2%). Dietary review recommended within 2 weeks.'),
(1, 3, 'info', 'Rohan''s annual asthma check is due. Schedule appointment this month.'),
(1, 5, 'warning', 'Ramesh''s cholesterol medication refill due in 5 days.'),
(1, 1, 'info', 'Annual health checkup reminder for Arjun - overdue by 2 months.');

-- Insert health logs
INSERT IGNORE INTO health_logs (family_member_id, heart_rate, blood_pressure, spo2, temperature, weight_kg, logged_at) VALUES
(4, 84, '142/92', 96, 98.9, 65.2, '2025-03-28 08:00:00'),
(4, 80, '138/88', 97, 98.7, 65.0, '2025-03-25 08:00:00'),
(4, 82, '140/90', 96, 98.8, 65.3, '2025-03-22 08:00:00'),
(1, 74, '118/78', 98, 98.4, 72.5, '2025-03-28 07:30:00'),
(1, 72, '120/80', 99, 98.3, 72.3, '2025-03-25 07:30:00'),
(1, 76, '119/79', 98, 98.5, 72.6, '2025-03-22 07:30:00');
