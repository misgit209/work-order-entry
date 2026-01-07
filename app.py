from flask import Flask, render_template, request, jsonify
import sqlite3
import os
from datetime import datetime
from database import get_connection
import pyodbc

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/get_tr_item_codes')
def get_tr_item_codes():
    """
    Select ItemCode from tblFinishedgoodsmaster where ItemCategory='TR'
    Returns list of item codes or empty list if error
    """
    conn = None
    try:
        conn = get_connection()
        if not conn:
            print("[ERROR] No database connection")
            return jsonify([])  # Return empty JSON array
            
        cursor = conn.cursor()
        
        # Execute the query
        query = "SELECT ItemCode FROM tblFinishedGoodsMaster WHERE ItemCategory = 'TR'"
        print(f"[DEBUG] Executing query: {query}")
        cursor.execute(query)
        
        # Fetch all results
        results = cursor.fetchall()
        
        # Extract item codes from results
        item_codes = [row.ItemCode for row in results]
        
        print(f"[INFO] Found {len(item_codes)} TR items")

        # Return as JSON response
        return jsonify(item_codes)
        
    except pyodbc.Error as e:
        print(f"[ERROR] Database query failed: {e}")
        return jsonify([])  # Return empty JSON array
    except Exception as e:
        print(f"[ERROR] Unexpected error: {e}")
        return jsonify([])  # Return empty JSON array
    finally:
        if conn:
            conn.close()
            print("[INFO] Database connection closed")

@app.route('/api/get_line_name')
def get_line_name():
    #get line name
    conn = None
    try:
        conn = get_connection()
        if not conn:
            print("[ERROR] No database connection")
            return jsonify([])  # Return empty JSON array
            
        cursor = conn.cursor()
        
        # Execute the query
        query = "SELECT LineName FROM tblLineMaster WHERE Product = 'TR'"
        print(f"[DEBUG] Executing query: {query}")
        cursor.execute(query)
        
        # Fetch all results
        results = cursor.fetchall()
        
        # Extract item codes from results
        line_name = [row.LineName for row in results]
        
        print(f"[INFO] Found {len(line_name)} TR items")

        # Return as JSON response
        return jsonify(line_name)
        
    except pyodbc.Error as e:
        print(f"[ERROR] Database query failed: {e}")
        return jsonify([])  # Return empty JSON array
    except Exception as e:
        print(f"[ERROR] Unexpected error: {e}")
        return jsonify([])  # Return empty JSON array
    finally:
        if conn:
            conn.close()
            print("[INFO] Database connection closed")

@app.route('/api/get_operation_name')
def get_operation_name():
    #get line name
    conn = None
    try:
        conn = get_connection()
        if not conn:
            print("[ERROR] No database connection")
            return jsonify([])  # Return empty JSON array
            
        cursor = conn.cursor()
        
        # Execute the query
        query = "SELECT OperationName FROM tblProductionOperationMaster"
        print(f"[DEBUG] Executing query: {query}")
        cursor.execute(query)
        
        # Fetch all results
        results = cursor.fetchall()
        
        # Extract item codes from results
        operation_name = [row.OperationName for row in results]
        
        print(f"[INFO] Found {len(operation_name)} TR items")

        # Return as JSON response
        return jsonify(operation_name)
        
    except pyodbc.Error as e:
        print(f"[ERROR] Database query failed: {e}")
        return jsonify([])  # Return empty JSON array
    except Exception as e:
        print(f"[ERROR] Unexpected error: {e}")
        return jsonify([])  # Return empty JSON array
    finally:
        if conn:
            conn.close()
            print("[INFO] Database connection closed")

@app.route('/api/get_employee_name')
def get_employee_name():
    #get employee name
    conn = None
    try:
        conn = get_connection(database="sel2_personnel1516")
        if not conn:
            print("[ERROR] No database connection")
            return jsonify([])  # Return empty JSON array
            
        cursor = conn.cursor()
        
        # Execute the query
        query = "SELECT EmpName, EmpCode FROM tblEmployeeMaster"
        print(f"[DEBUG] Executing query: {query}")
        cursor.execute(query)
        
        # Fetch all results
        results = cursor.fetchall()
        
        # Extract item codes from results
        employees = [{"EmpName": row.EmpName, "EmpCode": row.EmpCode} for row in results]
        
        print(f"[INFO] Found {len(employees)} employees")

        # Return as JSON response
        return jsonify(employees)
        
    except pyodbc.Error as e:
        print(f"[ERROR] Database query failed: {e}")
        return jsonify([])  # Return empty JSON array
    except Exception as e:
        print(f"[ERROR] Unexpected error: {e}")
        return jsonify([])  # Return empty JSON array
    finally:
        if conn:
            conn.close()
            print("[INFO] Database connection closed")


if __name__ == '__main__':
    
    # Run the app on all interfaces
    # app.run(debug=True)
    app.run(host='0.0.0.0', port=5000, ssl_context=('cert.pem', 'key.pem'))
