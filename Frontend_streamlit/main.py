from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
import  json
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal, Optional

app = FastAPI()

class Patient(BaseModel):
    id : Annotated[str, Field(..., min_length=4, max_length=4, description="Patient ID", examples=['P001'])]
    name : Annotated[str, Field(..., min_length=1, max_length=50, description="Patient name", examples=['Ramakant shinde'])]
    city : Annotated[str, Field(..., description="Patient city", examples=['Delhi', 'pune', 'etc'])]
    age : Annotated[int, Field(..., gt=0, lt=120, description="Age of patient")]
    gender : Annotated[Literal['male', 'female', 'others'], Field(..., description="Patient gender")]
    height : Annotated[float, Field(...,gt=0, description="Patient height in mtrs")]
    weight : Annotated[float, Field(...,gt=0, description="Patient weight kgs")]

    @computed_field
    @property
    def bmi(self)->float:
        bmi = round(self.weight / (self.height**2), 2)
        return bmi

    @computed_field
    @property
    def verdict(self)->str:
        if self.bmi <18.5:
            return 'Underweight'
        elif self.bmi <25:
            return 'normal'
        elif self.bmi <30:
            return 'overweight'
        else:
            return 'Obese'

class PatientUpdate(BaseModel):
    name : Annotated[Optional[str], Field(default=None, description="name of the patient")]
    city : Annotated[Optional[str], Field(default=None, description="city of the patient")]
    age : Annotated[Optional[int], Field(default=None, description="age of the patient", gt=0)]
    gender: Annotated[Optional[Literal['male', 'female', 'others']], Field(default=None, description="gender of the patient")]
    height : Annotated[Optional[float], Field(default=None, description="height of the patient", gt=0)]
    weight: Annotated[Optional[float], Field(default=None, description="weight of the patient", gt=0)]

#helper function to load data
def load_data():
    with open('patients.json', 'r') as f:
        data = json.load(f)
        return data

# Helper function to save data
def save_data(data):
    with open('patients.json', 'w') as f:
        json.dump(data, f, indent=4)
@app.get("/")
def hello():
    return {'message': 'Patient management System API'}

@app.get("/about")
def about():
    return {'message': 'A fully fucntional api to manage your patients records '}

@app.get("/view")
def view():
    data = load_data()
    return data

@app.get("/patient/{patient_id}")
def view_patient(patient_id: str = Path(..., description="ID of the patient ", example="P001")):
    data = load_data()
    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail= "Patient does not exist")

@app.get('/sort')
def sort_patients(sort_by: str = Query(..., description= "Sort by patient's weight, height or age"),
                  order: str = Query('asc', description="Sort in ascending or descending order")):
    valid_fields = ['weight', 'height', 'age']

    if sort_by not in valid_fields:
        raise HTTPException(status_code= 400, detail= f"invalid sort field: {sort_by} select form {valid_fields}")

    if order  not in ['asc', 'desc']:
        raise HTTPException(status_code= 400, detail= f"invalid sort order: {order} select form {valid_fields}")

    data = load_data()

    sort_order = True if order == 'desc' else False
    sorted_data = sorted(data.values(), key = lambda x: x.get(sort_by, 0), reverse= sort_order)
    return sorted_data

@app.post("/create")
def create_patient(patient: Patient):
    # load old data
    data = load_data()
    # check if patient already exist
    if patient.id in data:
        raise HTTPException(status_code= 400, detail= "Patient already exists")

    # add new patient
    data[patient.id] = patient.model_dump(exclude= {'id'})

    #save data back to JSON file
    save_data(data)

    return JSONResponse(status_code= 201, content= {'message': 'Patient created successfully', 'patient_id': patient.id})

@app.put('/edit/{patient_id}')
def update_patient(patient_id: str, patientUpdate: PatientUpdate):
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code= 404, detail= "Patient does not exist")

    updated_patient = patientUpdate.model_dump(exclude_unset= True)
    current_patient = data[patient_id]
    current_patient['id'] = patient_id
    current_patient.update(updated_patient)
    validated_patient = Patient(**current_patient)
    data[patient_id] = validated_patient.model_dump(exclude= {'id'})
    save_data(data)
    return JSONResponse(status_code= 200, content= {'message': 'Patient details updated successfully ','patient_id': patient_id})

@app.delete('/delete/{patient_id}')
def delete_patient(patient_id: str):
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code= 404, detail= "Patient does not exist")
    del data[patient_id]
    save_data(data)
    return JSONResponse(status_code=200, content= {'message': 'Patient deleted successfully', 'patient_id': patient_id})