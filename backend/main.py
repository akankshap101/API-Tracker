from fastapi import FastAPI, HTTPException
from database import connection
from psycopg.rows import dict_row #convert sql rows into python redable rows
from pydantic import BaseModel, Field, HttpUrl #pydantic validates input info basemodel used so validation func can inherit pydantic properties, field used for non data type checking and httpurl used to check url validation

app = FastAPI(title="API_Tracker")

class Monitor(BaseModel):
    name: str = Field(min_length=1, max_length=100) #checks name length of url label
    url: HttpUrl #checks url validity
    check_int: int = Field(default=60, ge=1) #ge is greater than or equal to 1. checks how ofter app checks if API is working

class MonitorUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    url: HttpUrl | None = None #none is used when there might not be changes to all three fields.
    check_int: int | None = Field(default=None, ge=1)

@app.get("/")
def root():
    return {"message": "API Tracker is running"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/monitoring") #creates a route/tab for monitor in https server
def get_monitors():
    with connection() as conn: #labeling conn as the connection function in database
        with conn.cursor(row_factory=dict_row) as cursor: #creates cursor that takes connection to sql db gets data and returns it in dict format
            cursor.execute("SELECT * FROM monitoring") #gets all data from sql table monitors
            return cursor.fetchall() #returns all the rows from table in dict format converts to JSON bc of FastAPI

@app.post("/monitoring", status_code=201)
def add_monitor(monitor: Monitor): #creating monitor variable from Monitor class
    with connection() as conn: #labeling conn as the connection function in database
        with conn.cursor(row_factory=dict_row) as cursor: #creates cursor that takes conn from connection and returns values as dictionary
            cursor.execute("INSERT INTO monitoring(name,url,check_interval) VALUES (%s,%s,%s) RETURNING *",(monitor.name, str(monitor.url), monitor.check_int)) #adds new name/url/check_interval values into table the %s are placeholders for val. return just returns newly added values.
            return cursor.fetchone() #returns new row in dictionary format in JSON from fastAPI

@app.delete("/monitoring/{monitor_id}") #points to a specific id when looking in monitors
def delete_monitor(monitor_id:int): #specifies data type of monitor_id
    with connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute("DELETE FROM monitoring WHERE id = %s RETURNING *", (monitor_id,)) #delete monitoring row from wherenever id number was input and return deleted val. monitor_id, is used to show its a tuple w only one val.
            deleted = cursor.fetchone() #stores deleted row in the deleted variable

            if deleted is None: #if there is nothing in deleted variable then nothing got deleted bc cursor.fetchone() returned None
                raise HTTPException(status_code=404, detail="Monitor not found")
            
            return deleted #returns deleted row if there was one that was deleted

@app.patch("/monitoring/{monitor_id}")
def update_monitor(monitor_id: int, monitor: MonitorUpdate):
    with connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute("UPDATE monitoring SET name = COALESCE(%s, name), url = COALESCE(%s, url), check_interval = COALESCE(%s, check_interval) WHERE id = %s RETURNING *",
                           (monitor.name, str(monitor.url) if monitor.url is not None else None, monitor.check_int, monitor_id)) #checks each variable in the monitor id row and if there is none then nothing is changed.
            updated = cursor.fetchone()#checks what what changed in that specific row

            if updated is None:
                raise HTTPException(status_code=404, detail="Monitor not found")

            return updated

