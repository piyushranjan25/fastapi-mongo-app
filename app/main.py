from fastapi import FastAPI, Depends, HTTPException, status
from app.database import init_indexes
from app import crud
from app.schemas import EmployeeCreate, EmployeeUpdate
from app.auth import create_access_token, decode_token
from fastapi.security import OAuth2PasswordBearer

app = FastAPI(title="Employee API", version="1.0.0")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Dependency
def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = decode_token(token)
    if payload is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return payload

@app.on_event("startup")
async def startup_event():
    await init_indexes()

# Auth route (dummy login)
@app.post("/token")
def login(username: str, password: str):
    # Just for demo; replace with real user validation
    token = create_access_token({"sub": username})
    return {"access_token": token, "token_type": "bearer"}

# CRUD APIs
@app.post("/employees", dependencies=[Depends(get_current_user)])
async def create_employee(emp: EmployeeCreate):
    return await crud.create_employee(emp)

@app.get("/employees/{emp_id}", dependencies=[Depends(get_current_user)])
async def get_employee(emp_id: str):
    emp = await crud.get_employee(emp_id)
    if not emp:
        raise HTTPException(404, "Employee not found")
    return emp

@app.put("/employees/{emp_id}", dependencies=[Depends(get_current_user)])
async def update_employee(emp_id: str, emp: EmployeeUpdate):
    updated = await crud.update_employee(emp_id, emp)
    if not updated:
        raise HTTPException(404, "Employee not found")
    return updated

@app.delete("/employees/{emp_id}", dependencies=[Depends(get_current_user)])
async def delete_employee(emp_id: str):
    deleted = await crud.delete_employee(emp_id)
    if not deleted:
        raise HTTPException(404, "Employee not found")
    return {"message": "Employee deleted successfully"}

# Queries & Aggregations
@app.get("/employees")
async def list_by_department(department: str, skip: int = 0, limit: int = 10):
    return await crud.list_employees_by_department(department, skip, limit)

@app.get("/employees/avg-salary")
async def avg_salary():
    return await crud.avg_salary_by_department()

@app.get("/employees/search")
async def search_employee(skill: str, skip: int = 0, limit: int = 10):
    return await crud.search_by_skill(skill, skip, limit)
