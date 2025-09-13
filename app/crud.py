from bson import ObjectId
from app.database import employees_collection
from app.schemas import EmployeeCreate, EmployeeUpdate
from datetime import datetime, date

# --- Utility function to make MongoDB docs JSON-serializable ---
def serialize_employee(emp: dict) -> dict:
    if not emp:
        return None
    emp["_id"] = str(emp["_id"])   # Convert ObjectId to str
    if isinstance(emp.get("joining_date"), datetime):
        emp["joining_date"] = emp["joining_date"].date().isoformat()
    return emp


# --- CRUD functions ---
async def create_employee(emp: EmployeeCreate):
    emp_dict = emp.model_dump()

    # Convert date → datetime for MongoDB
    if isinstance(emp_dict.get("joining_date"), date):
        emp_dict["joining_date"] = datetime.combine(emp_dict["joining_date"], datetime.min.time())

    result = await employees_collection.insert_one(emp_dict)
    emp_dict["_id"] = result.inserted_id
    return serialize_employee(emp_dict)


async def get_employee(emp_id: str):
    emp = await employees_collection.find_one({"employee_id": emp_id})
    return serialize_employee(emp)


async def update_employee(emp_id: str, emp: EmployeeUpdate):
    update_dict = {k: v for k, v in emp.model_dump().items() if v is not None}

    # Convert date → datetime
    if "joining_date" in update_dict and isinstance(update_dict["joining_date"], date):
        update_dict["joining_date"] = datetime.combine(update_dict["joining_date"], datetime.min.time())

    if update_dict:
        await employees_collection.update_one({"employee_id": emp_id}, {"$set": update_dict})

    emp = await employees_collection.find_one({"employee_id": emp_id})
    return serialize_employee(emp)


async def delete_employee(emp_id: str):
    result = await employees_collection.delete_one({"employee_id": emp_id})
    return result.deleted_count > 0


async def list_employees_by_department(department: str, skip: int = 0, limit: int = 10):
    cursor = (
        employees_collection.find({"department": department})
        .sort("joining_date", -1)
        .skip(skip)
        .limit(limit)
    )
    employees = await cursor.to_list(length=limit)
    return [serialize_employee(emp) for emp in employees]


async def avg_salary_by_department():
    pipeline = [
        {"$group": {"_id": "$department", "avg_salary": {"$avg": "$salary"}}},
        {"$project": {"department": "$_id", "avg_salary": 1, "_id": 0}},
    ]
    return await employees_collection.aggregate(pipeline).to_list(length=5)


async def search_by_skill(skill: str, skip: int = 0, limit: int = 10):
    cursor = employees_collection.find({"skills": skill}).skip(skip).limit(limit)
    employees = await cursor.to_list(length=limit)
    return [serialize_employee(emp) for emp in employees]
