from fastapi import FastAPI
from pydantic import BaseModel
app=FastAPI()
user_db={
    1:{"name":"debasish","age":35,"sub":"python"},
    2:{"name":"choudhury","age":36,"sub":"Gen AI"},
    3:{"name":"papy","age":37,"sub":"DSA"}
}
class User(BaseModel):
    name:str
    age:int
    sub:str
@app.put("/api/put/{user_id}")
def user_update(user_id:int , user_data:User):
    if user_id in user_db:
        user_db[user_id]=user_data.dict()
        return {"message":"user data updated sucessfully","user":user_id}
    else:
        return {"message":"user data is not updated!!!"}

@app.delete("api/delete/{user_id}")
def user_delete(user_id:int):
    if user_id in user_db:
        del user_db[user_id]
        return {"message":"user deleted "}
    else :
        return {"message":"user not delted "}