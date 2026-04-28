from fastapi import FastAPI
from fastapi.responses import StreamingResponse
import pickle
import numpy as np
import mysql.connector
import csv
import io

app = FastAPI()

# ✅ LOAD ML MODEL
model = pickle.load(open("model/model.pkl", "rb"))

# ✅ DATABASE CONNECTION
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Aks@4",   # 🔥 your MySQL password
    database="carbon_project"
)

# ✅ HOME ROUTE
@app.get("/")
def home():
    return {"message": "Carbon Emission API Running 🚀"}


# ✅ HISTORY API
@app.get("/history")
def get_history():
    cursor = db.cursor()
    cursor.execute("SELECT * FROM emissions ORDER BY id ASC")
    data = cursor.fetchall()

    result = []
    for row in data:
        result.append({
            "id": row[0],
            "electricity": row[1],
            "gas": row[2],
            "travel": row[3],
            "family_members": row[4],
            "industry_fuel": row[5],
            "machine_hours": row[6],
            "carbon_emission": row[7]
        })

    return {"history": result}


# ✅ PREDICT API (WITH SMART SUGGESTIONS)
@app.post("/predict")
def predict(
    electricity: float,
    gas: float,
    travel: float,
    family_members: int,
    industry_fuel: float,
    machine_hours: float
):
    try:
        cursor = db.cursor()

        # 🎯 Prepare input
        input_data = np.array([[
            electricity,
            gas,
            travel,
            family_members,
            industry_fuel,
            machine_hours
        ]])

        # 🎯 Prediction
        prediction = model.predict(input_data)[0]

        # ✅ STORE IN DATABASE
        cursor.execute("""
            INSERT INTO emissions 
            (electricity, gas, travel, family_members, industry_fuel, machine_hours, carbon_emission)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            electricity,
            gas,
            travel,
            family_members,
            industry_fuel,
            machine_hours,
            float(prediction)
        ))

        db.commit()

        # 🔥 SMART AI SUGGESTIONS
        suggestions = []

        if electricity > 100:
            suggestions.append(
                f"Reduce electricity by 15% to save ~{round(electricity * 0.15, 2)} units"
            )

        if travel > 10:
            suggestions.append(
                f"Reduce travel by 10% to save ~{round(travel * 0.10, 2)} units"
            )

        if industry_fuel > 150:
            suggestions.append(
                f"Optimize fuel usage by 20% to save ~{round(industry_fuel * 0.20, 2)} units"
            )

        if machine_hours > 8:
            suggestions.append(
                "Reduce machine usage by 10% to improve efficiency"
            )

        if not suggestions:
            suggestions.append(
                "Excellent! Your emissions are already optimized 🌱"
            )

        # ✅ FINAL RESPONSE
        return {
            "carbon_emission": float(prediction),
            "suggestions": suggestions,
            "status": "saved to database"
        }

    except Exception as e:
        return {"error": str(e)}


# ✅ DOWNLOAD CSV
@app.get("/download")
def download_csv():
    cursor = db.cursor()
    cursor.execute("SELECT * FROM emissions ORDER BY id ASC")
    data = cursor.fetchall()

    # 📄 Create CSV
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "ID",
        "Electricity",
        "Gas",
        "Travel",
        "Family Members",
        "Industry Fuel",
        "Machine Hours",
        "Carbon Emission"
    ])

    for row in data:
        writer.writerow(row)

    output.seek(0)

    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=carbon_report.csv"
        }
    )