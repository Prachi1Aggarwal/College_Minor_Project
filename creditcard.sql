-- Create the Database
CREATE DATABASE IF NOT EXISTS fraud_detection_db;
USE fraud_detection_db;

-- Create the Transactions Table
CREATE TABLE IF NOT EXISTS transactions (
    trans_id INT AUTO_INCREMENT PRIMARY KEY,
    trans_time DATETIME NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    model_prediction VARCHAR(20) NOT NULL  -- 'LEGITIMATE' or 'FRAUDULENT'
);

-- OPTIONAL: Insert a dummy row for testing
INSERT INTO transactions (trans_time, amount, model_prediction) 
VALUES (NOW(), 10.50, 'LEGITIMATE');