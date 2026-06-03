from flask import Flask, render_template, jsonify, request, send_file
from database import get_connection
from datetime import datetime
import pandas as pd
import io
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter

app = Flask(__name__)


# -------------------------------------------------
# HOME PAGE
# -------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")


# -------------------------------------------------
# FETCH PART NUMBERS (TR ITEMS)
# -------------------------------------------------
@app.route("/api/get_tr_item_codes/")
def get_tr_item_codes():
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT ItemCode 
            FROM tblFinishedGoodsMaster  
            WHERE ItemCategory = 'TR'
        """)

        data = [row.ItemCode for row in cursor.fetchall()]
        conn.close()

        return jsonify(data)

    except Exception as e:
        return jsonify([])


# -------------------------------------------------
# FETCH LINE NAMES
# -------------------------------------------------
@app.route("/api/get_line_name/")
def get_line_name():
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT LineName 
            FROM tblLineMaster
            WHERE Product = 'TR'
            ORDER BY LineName
        """)

        data = [row.LineName for row in cursor.fetchall()]
        conn.close()

        return jsonify(data)

    except Exception as e:
        return jsonify([])


# -------------------------------------------------
# FETCH OPERATION NAMES
# -------------------------------------------------
@app.route("/api/get_operation_name/")
def get_operation_name():
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT OperationName 
            FROM tblProductionOperationMaster
            ORDER BY OperationName
        """)

        data = [row.OperationName for row in cursor.fetchall()]
        conn.close()

        return jsonify(data)

    except Exception as e:
        return jsonify([])


# -------------------------------------------------
# FETCH OPERATORS
# -------------------------------------------------
@app.route("/api/get_operator_name/")
def get_operator_name():
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT Empcode, OperatorName 
            FROM tblOperatorDetails
            WHERE Deleteflag IS NULL
            ORDER BY OperatorName
        """)

        data = [
            {
                "Empcode": row.Empcode,
                "OperatorName": row.OperatorName
            }
            for row in cursor.fetchall()
        ]

        conn.close()
        return jsonify(data)

    except Exception as e:
        return jsonify([])


#saves workorderno with all the details added in table tblWorkOrder and tblWorkOrderTransaction
@app.route("/api/save_work_order/", methods=["POST"])
def save_work_order():
    conn = None
    try:
        data = request.get_json()
        conn = get_connection()
        cursor = conn.cursor()
 
        # 1️⃣ Insert WorkOrder master
        cursor.execute("""
            INSERT INTO tblWorkOrder
            (WorkOrderDate, FgCode, LineName, BatchQty, WorkOrderNo)
            OUTPUT INSERTED.id
            VALUES (?, ?, ?, ?, ?)
        """, (
            data["date"],
            data["partNo"],
            data["line"],
            data["batchQty"],
            data["workOrderNo"]
        ))

        workorder_id = cursor.fetchone()[0]

        # 2️⃣ Insert transactions
        # 🔹 Insert operations
        for op in data["operations"]:

            operator_id = op.get("operatorId")
            operation_name = op.get("operationName")
            individual_qty = op.get("individualQty")

            if not operator_id or not operation_name: 
                continue

#workorderdate will be saved in tblWorkOrderTransaction
            cursor.execute("""
                INSERT INTO tblWorkOrderTransaction
                (WorkOrderDate, workordertableid, operatorid, operationName, IndividualQty)
                VALUES (?, ?, ?, ?, ?)
            """, (
                data["date"],
                workorder_id,
                op["operatorId"],
                op["operationName"],
                op["individualQty"]
            ))

        conn.commit()

        return jsonify({
            "success": True,
            "workOrderNo": data["workOrderNo"]
        })

    except Exception as e:
        if conn:
            conn.rollback()

        error_msg = str(e)

        # 🔥 HANDLE DUPLICATE WORK ORDER NO
        if "UQ_tblWorkOrder_WorkOrderNo" in error_msg or "duplicate key" in error_msg.lower():
            return jsonify({
                "success": False,
                "errorType": "DUPLICATE_WORKORDER",
                "message": f"Work Order No {data.get('workOrderNo')} already exists. Please generate a new Work Order No."
            })

        # ❌ OTHER ERRORS
        return jsonify({
            "success": False,
            "errorType": "GENERAL_ERROR",
            "message": error_msg
        })


    finally:
        if conn:
            conn.close()



#after saving workorderno, a new workorderno will be generated by refering the last workorderno added in the tblWorkOrder
@app.route("/api/get_next_workorderno/")
def get_next_workorderno():
    try:
        conn = get_connection()
        cursor = conn.cursor()

        now = datetime.now()
        yy = now.strftime("%y")
        mm = now.strftime("%m")
        prefix = f"{yy}/{mm}/"

        cursor.execute("""
            SELECT ISNULL(
                MAX(CAST(RIGHT(WorkOrderNo, 5) AS INT)), -1
            ) + 1
            FROM tblWorkOrder
            WHERE WorkOrderNo LIKE ?
        """, prefix + "%")

        next_seq = cursor.fetchone()[0]
        next_no = f"{prefix}{str(next_seq).zfill(5)}"

        conn.close()

        return jsonify(success=True, nextWorkOrderNo=next_no)

    except Exception as e:
        return jsonify(success=False, error=str(e))

#fetch the workorderno's between the selected start date and end date in the report tab
@app.route("/api/workorders_by_date/")
def get_workorders_by_date():
    try:
        start = request.args.get("start")
        end = request.args.get("end")

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT DISTINCT WorkOrderNo
            FROM tblWorkOrder
            WHERE WorkOrderDate BETWEEN ? AND ?
            ORDER BY WorkOrderNo
        """, (start, end))

        rows = cursor.fetchall()
        conn.close()

        return jsonify({
            "success": True,
            "data": [r[0] for r in rows]
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)})




#fetch the details of the workorderno selected in the report tab and show the details in the table
@app.route("/api/workorder_report_by_no/")
def workorder_report_by_no():
    try:
        workorder_no = request.args.get("workOrderNo")
        if not workorder_no:
            return jsonify({"success": False, "error": "WorkOrderNo required"})

        conn = get_connection()
        cursor = conn.cursor()

        # wt.WorkOrderDate will show workorderdate from tblWorkOrderTransaction
        cursor.execute("""
            SELECT
                ROW_NUMBER() OVER (ORDER BY wt.WorkOrderDate) AS slno,
                CONVERT(varchar, wt.WorkOrderDate, 106) AS date, 
                wo.WorkOrderNo,
                wo.LineName,
                wo.FgCode,
                wo.BatchQty,
                wt.operationName,
                wt.individualQty,
                od.OperatorName + ' (' + wt.operatorid + ')' AS operator
            FROM tblWorkOrder wo
            JOIN tblWorkOrderTransaction wt
                ON wo.id = wt.workordertableid
            LEFT JOIN tblOperatorDetails od
                ON od.Empcode = wt.operatorid
            WHERE wo.WorkOrderNo = ?
            ORDER BY wt.WorkOrderDate, wt.id
        """, (workorder_no,))

        rows = cursor.fetchall()
        conn.close()

        data = []
        for r in rows:
            data.append({
                "slno": r.slno,
                "date": r.date,
                "workOrderNo": r.WorkOrderNo,
                "line": r.LineName,
                "fgCode": r.FgCode,
                "batchQty": r.BatchQty,
                "operationName": r.operationName,
                "operator": r.operator,
                "individualQty": r.individualQty
            })

        return jsonify({"success": True, "data": data})

    except Exception as e:
        return jsonify({"success": False, "error": str(e)})




#EDIT TAB CONTENT

#all worderno's added till now will be fetched and shown in the dropdown of the edit tab to select and edit the details of the workorderno
@app.route("/api/get_all_workorders/")
def get_all_workorders():
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT WorkOrderNo
            FROM tblWorkOrder
            ORDER BY id
        """)

        data = [row.WorkOrderNo for row in cursor.fetchall()]

        conn.close()

        return jsonify({
            "success": True,
            "data": data
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        })



#once the workorderno is selected in the edit tab, the details of the workorderno will be fetched and shown in the respective fields to edit and update the details of the workorderno
@app.route("/api/get_workorder_details/")
def get_workorder_details():
    try:
        workorder_no = request.args.get("workOrderNo")
        if not workorder_no:
            return jsonify({"success": False, "error": "WorkOrderNo required"})

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                FgCode,
                LineName,
                BatchQty
            FROM tblWorkOrder
            WHERE WorkOrderNo = ?
        """, (workorder_no,))

        row = cursor.fetchone()
        conn.close()

        if not row:
            return jsonify({"success": False, "error": "Work order not found"})

        return jsonify({
            "success": True,
            "data": {
                "partNo": row.FgCode,
                "line": row.LineName,
                "batchQty": row.BatchQty
            }
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)})



# @app.route("/api/update_work_order/", methods=["POST"])
# def update_work_order():
#     data = request.get_json()
#     wo = data["workOrderNo"]
#     ops = data["operations"]

#     conn = get_connection()
#     cur = conn.cursor()

#     cur.execute("SELECT id FROM tblWorkOrder WHERE WorkOrderNo = ?", wo)
#     row = cur.fetchone()
#     if not row:
#         return jsonify(success=False, error="Work order not found")

#     for op in ops:
#         cur.execute("""
#             INSERT INTO tblWorkOrderTransaction
#             (WorkOrderDate, workordertableid, operatorid, operationName, IndividualQty)
#             VALUES (?, ?, ?, ?, ?)
#         """, (row.id, op["operatorId"], op["operationName"], op["individualQty"]))

#     conn.commit()
#     conn.close()

#     return jsonify(success=True)



#editing the workorderno details and adding new operations to the existing workorderno in the edit tab and saving the details in the tblWorkOrderTransaction table
@app.route("/api/save_edit_operations/", methods=["POST"])
def save_edit_operations():
    conn = None
    try:
        data = request.get_json()
        date = data.get("editDate")
        workorder_no = data.get("workOrderNo")
        operations = data.get("operations", [])
        

        if not workorder_no or not operations:
            return jsonify(
                success=False,
                message="Work Order No and operations are required"
            )

        conn = get_connection()
        cursor = conn.cursor()

        # 1️⃣ Get workordertableid
        cursor.execute("""
            SELECT id
            FROM tblWorkOrder
            WHERE WorkOrderNo = ?
        """, (workorder_no,))

        row = cursor.fetchone()
        if not row:
            return jsonify(
                success=False,
                message="Invalid Work Order No"
            )

        workorder_id = row.id

        # 2️⃣ CHECK FOR DUPLICATES FIRST
        for op in operations:
            cursor.execute("""
                SELECT 1
                FROM tblWorkOrderTransaction
                WHERE workordertableid = ?
                  AND operationName = ?
                  AND operatorid = ?
            """, (
                workorder_id,
                op["operationName"],
                op["Operatorid"]
            ))

            if cursor.fetchone():
                return jsonify(
                    success=False,
                    errorType="DUPLICATE",
                    message=f"Operation '{op['operationName']}' with this operator is already added"
                )

        # 3️⃣ INSERT ONLY IF NO DUPLICATES
        for op in operations:
            cursor.execute("""
                INSERT INTO tblWorkOrderTransaction
                (WorkOrderDate, workordertableid, operationName, operatorid, IndividualQty)
                VALUES (?, ?, ?, ?, ?)
            """, (
                date,
                workorder_id,
                op["operationName"],
                op["Operatorid"],
                op["individualQty"]
                
            ))

        conn.commit()

        return jsonify(
            success=True,
            message="Operations added successfully"
        )

    except Exception as e:
        if conn:
            conn.rollback()
        return jsonify(
            success=False,
            message=str(e)
        )

    finally:
        if conn:
            conn.close()


#excel report
@app.route("/export-workorder-excel")
def export_workorder_excel():
    try:
        workorder_no = request.args.get("workOrderNo")

        print("Received WorkOrderNo:", workorder_no)

        if not workorder_no:
            return "WorkOrderNo required", 400

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                ROW_NUMBER() OVER (ORDER BY wo.WorkOrderDate) AS SlNo,
                CONVERT(varchar, wo.WorkOrderDate, 106) AS Date,
                wo.WorkOrderNo,
                wo.LineName AS Line,
                wo.FgCode,
                wo.BatchQty,
                wt.operationName AS Operation,
                od.OperatorName + ' (' + wt.operatorid + ')' AS Operator
            FROM tblWorkOrder wo
            JOIN tblWorkOrderTransaction wt
                ON wo.id = wt.workordertableid
            LEFT JOIN tblOperatorDetails od
                ON od.Empcode = wt.operatorid
            WHERE wo.WorkOrderNo = ?
            ORDER BY wo.WorkOrderDate, wt.id
        """, (workorder_no,))

        rows = cursor.fetchall()

        columns = [column[0] for column in cursor.description]

        conn.close()

        df = pd.DataFrame.from_records(rows, columns=columns)

        # Create Excel file in memory
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:

            df.to_excel(writer, index=False, startrow=2, sheet_name="Report")

            workbook = writer.book
            worksheet = writer.sheets["Report"]

            # 🔹 Report Title
            title = f"Work Order Report - {workorder_no}"
            worksheet.merge_cells(start_row=1, start_column=1,
                                end_row=1, end_column=len(columns))

            cell = worksheet.cell(row=1, column=1)
            cell.value = title
            cell.font = Font(size=14, bold=True)
            cell.alignment = Alignment(horizontal="center")

            # 🔹 Border style
            thin_border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )

            # 🔹 Apply borders
            for row in worksheet.iter_rows(
                    min_row=3,
                    max_row=worksheet.max_row,
                    min_col=1,
                    max_col=len(columns)):

                for cell in row:
                    cell.border = thin_border
                    cell.alignment = Alignment(horizontal="center")

            # 🔹 Header formatting
            for col in range(1, len(columns) + 1):
                header = worksheet.cell(row=3, column=col)
                header.font = Font(bold=True)
                header.border = thin_border
                header.alignment = Alignment(horizontal="center")

            # 🔹 Auto column width
            for column_cells in worksheet.columns:
                length = max(len(str(cell.value)) if cell.value else 0
                            for cell in column_cells)
                col_letter = get_column_letter(column_cells[0].column)
                worksheet.column_dimensions[col_letter].width = length + 5
            # 🔹 Compact SlNo column
            worksheet.column_dimensions['A'].width = 6
            worksheet.freeze_panes = "A4"

        output.seek(0)

        return send_file(
            output,
            download_name=f"{workorder_no}_WorkOrder_Report.xlsx",
            as_attachment=True,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    except Exception as e:
        return str(e)

# -------------------------------------------------
if __name__ == "__main__":
    # app.run(debug=True)
    app.run(debug=True, host='0.0.0.0', port=5000)


