from flask import Flask, render_template, request, redirect, url_for
from flask_mysqldb import MySQL
import numpy as np
import joblib
import pandas as pd
import os
from datetime import datetime

app = Flask(__name__)

# --- MySQL Configuration ---
# NOTE: Ensure your password is correct here!
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'prachi'
app.config['MYSQL_DB'] = 'fraud_detection_db'
mysql = MySQL(app)

# --- ML Model Loading ---
try:
    MODEL_PATH = os.path.join(os.path.dirname(__file__), 'model', 'model.pkl')
    SCALER_PATH = os.path.join(os.path.dirname(__file__), 'model', 'scaler.pkl')
    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
    print("ML Model and Scaler loaded successfully!")
except Exception as e:
    print(f"Error loading model/scaler: {e}")
    model = None
    scaler = None

# --- Flask Routes ---

@app.route('/', methods=['GET', 'POST'])
def index():
    prediction_result = None
    if request.method == 'POST':
        try:
            time_str = request.form.get('Time')
            amount_str = request.form.get('Amount')

            if not time_str or not amount_str:
                prediction_result = "Error: Please enter values for both Time and Amount."
                return render_template('index.html', prediction_result=prediction_result)

            time = float(time_str)
            amount = float(amount_str)

            # 1. Create the 2-feature array: [Time, Amount]
            # The Isolation Forest model was only trained on these two features.
            input_data = np.array([[time, amount]])
            
            # 2. Apply Scaler 
            scaled_data = scaler.transform(input_data)
            
            # 3. Make Prediction
            # Isolation Forest outputs -1 for anomaly (Fraud) and 1 for normal (Legitimate).
            prediction = model.predict(scaled_data)
            fraud_class = int(prediction[0])
            
            # 4. Map Prediction: -1 (Fraud), 1 (Legit)
            is_fraud = 'Yes' if fraud_class == -1 else 'No'
            
            # 5. Store Transaction in MySQL
            transaction_time = datetime.now()
            
            cursor = mysql.connection.cursor()
            sql = "INSERT INTO transactions (trans_time, amount, model_prediction) VALUES (%s, %s, %s)"
            cursor.execute(sql, (transaction_time, amount, is_fraud))
            mysql.connection.commit()
            cursor.close()

            prediction_result = f"Prediction: {'FRAUDULENT' if is_fraud == 'Yes' else 'LEGITIMATE'} ({is_fraud})"
            
        except Exception as e:
            # Catching potential MySQL connection errors or model prediction errors
            print(f"Prediction Error Traceback: {e}")
            prediction_result = f"An internal error occurred during prediction: {e}"
            
    return render_template('index.html', prediction_result=prediction_result)

@app.route('/dashboard')
def dashboard():
    """Route to display all transactions from the database."""
    try:
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT trans_id, trans_time, amount, model_prediction FROM transactions ORDER BY trans_time DESC")
        transactions = cursor.fetchall()
        cursor.close()
        return render_template('dashboard.html', transactions=transactions)
    except Exception as e:
        # If the database connection fails, show the error on the page
        return f"Error connecting to database: {e}"

if __name__ == '__main__':
    app.run(debug=True)
