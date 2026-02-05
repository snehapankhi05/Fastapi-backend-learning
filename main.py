from  fastapi import FastAPI, Path, HTTPException , Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal,Optional
import json

app=FastAPI()

class Patient(BaseModel):

    id : Annotated[str, Field(..., description="Unique identifier for the patient", example="P001")]

    name : Annotated[str, Field(..., description="Full name of the patient", example="John Doe")]

    city : Annotated[str, Field(..., description="City of the patient", example="New York")]

    age : Annotated[int, Field(...,gt=0,lt=90 ,description="Age of the patient", example=30)]

    gender : Annotated[Literal['Male', 'Female', 'Other'], Field(..., description="Gender of the patient", example="Male")]

    height : Annotated[float, Field(..., gt=0, description="Height of the patient in meters", example=1.75)]

    weight : Annotated[float, Field(..., gt=0, description="Weight of the patient in kilograms", example=70.2)]

    @computed_field
    @property
    def bmi(self) -> float:
        return round(self.weight / (self.height ** 2), 2)
    
    @computed_field
    @property
    def verdict(self) -> str:
        
        if self.bmi < 18.5:
            return "Underweight"
        elif 18.5 <= self.bmi < 24.9:
            return "Normal weight"
        elif 25 <= self.bmi < 29.9:
            return "Overweight"
        else:
            return "Obesity"

class PatientUpdate(BaseModel):
    
    name: Annotated[Optional[str], Field(default=None)]

    city: Annotated[Optional[str], Field(default=None)]
    
    age: Annotated[Optional[int], Field(default=None, gt=0, lt=90)]
    
    gender: Annotated[Optional[Literal['Male', 'Female']], Field(default=None)]

    height: Annotated[Optional[float], Field(default=None, gt=0)]
     
    weight: Annotated[Optional[float], Field(default=None, gt=0)]

def load_data():
    with open("patients.json") as f:
        data= json.load(f)
    return data

def save_data(data):
    with open("patients.json", "w") as f:
        json.dump(data, f)

@app.get("/")
def hello():
    return {'Message': 'Patient managment api'}


@app.get("/about")

def about():
    return {'Message': 'A fully functional API that will create  the management system'}

@app.get("/view")
def view():
    data= load_data()

    return data

@app.get('/patient/{patient_id}')
def view_patient(patient_id: str = Path(..., description="Write down the id of the patient",example='P001')):

    data = load_data()

    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail="Patient not found")

@app.get('/sort')
def sort_patients(sort_by: str = Query(..., description='Sort on the basis of height, weight or bmi'), order: str = Query('asc', description='sort in asc or desc order')):

    valid_fields = ['height', 'weight', 'bmi']
 
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f'Invalid field select from {valid_fields}')
    
    if order not in ['asc', 'desc']:
        raise HTTPException(status_code=400, detail='Invalid order select between asc and desc')
    
    data = load_data()

    sort_order = True if order=='desc' else False

    sorted_data = sorted(data.values(), key=lambda x: x.get(sort_by, 0), reverse=sort_order)

    return sorted_data

@app.post('/create')
def create_patient(patient: Patient):

    # load existingdata
    data = load_data()

    # check if patient id already exists
    if patient.id in data:
        raise HTTPException(status_code=400, detail="Patient with this ID already exists")

    # new patient add to the database
    data[patient.id]=patient.model_dump(exclude=['id'])

    # save the updated data back to the json file
    save_data(data)

    return JSONResponse(status_code=201, content={"message": "Patient created successfully", "patient_id": patient.id})

    
@app.put('/edit{patient_id}')
def update_patient(patient_id: str, patient_update: PatientUpdate):

    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")

    existing_patient_data = data[patient_id]

    updated_patient_info = patient_update.model_dump(exclude_unset=True)

    for key,value in updated_patient_info.items():
        existing_patient_data[key]=value
        
    existing_patient_info['id']=patient_id
    patient_pydantic_obj=Patient(**existing_patient_info)

    existing_patient_info = patient_pydantic_obj.model_dump(exclude='id')

    data[patient_id]=existing_patient_data

    save_data(data)

    return JSONResponse(status_code=200, content={"message": "Patient updated successfully", "patient_id": patient_id})

@app.delete('/delete/{patient_id}')
def delete_patient(patient_id: str):

    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")

    del data[patient_id]

    save_data(data)

    return JSONResponse(status_code=200, content={"message": "Patient deleted successfully", "patient_id": patient_id})