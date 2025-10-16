from flask import Flask,jsonify,request
from pymongo.mongo_client import MongoClient
from bson.objectid import ObjectId
from dotenv import load_dotenv
from os import getenv

load_dotenv()

uri=(
    "mongodb+srv://"
    + getenv("DB_USER")
    + ":"
    + getenv("DB_PASS")
    + "@todo.7r1cudn.mongodb.net/?retryWrites=true&w=majority&appName=todo"
)
client=MongoClient(uri)

app= Flask(__name__)

def collection():
    try:
        client.admin.command("ping")
        print("Ping successful in connecting MongoDB!")
    except Exception as e:
        print(e)

    database=client.get_database("todo")
    tasks=database.get_collection("tasks")
    return tasks

@app.route("/read",methods=["GET"])
def read():
    try:
        tasks_collection = collection()
        task_cursor = tasks_collection.find()

        task_list = []
        for task in task_cursor:
            task['_id']=str(task['_id'])
            task_list.append(task)

        return jsonify(task_list)
    
    except Exception as e:
        print(f"Error in /read: {e}")
        return (
            jsonify({
                "error":"Unable to retrieve documents.",
                "details":str(e)
            })
        )

@app.route("/create",methods=['POST'])
def create():
    try:
        tasks_collection=collection()
        data=request.get_json()
        if not data or "task" not in data:
            return jsonify({
                "error": "Missing 'task' in request body."
                })
        
        task_data={
            "task":data["task"],
            "task1":data["task1"]
        }
        result=tasks_collection.insert_one(task_data)

        return(
            jsonify({
                "message":"Document created successfully.",
                "inserted_id": str(result.inserted_id),
            })
        )
    except Exception as e:
        print(f'Error in /create: {e}')
        return jsonify({
            "error": "Unable to create document.",
            "details": str(e)
        })
    
@app.route("/update",methods=["PUT"])
def update():
    try:
        tasks_collection=collection()
        data=request.get_json()
        if not data or "id" not in data or "task" not in data:
            return jsonify({
                "error": "Missing 'id' or 'task' in request body."
                })
        
        task_id=data["id"]
        new_task = data['task']

        try:
            object_id=ObjectId(task_id)
        except Exception:
            return jsonify({
                "error": "Invalid MongoDB ID format."
                })
        op = {"$set":{"task": new_task}}
        result = tasks_collection.update_one({"_id": object_id}, op)

        if result.matched_count == 0:
            return (jsonify({
                "message": f"No document found with _id: {task_id}"
                }))
        
        return jsonify({
                "message": "Document updated successfully.",
                "modified_count": result.modified_count,
            })
    
    except Exception as e:
        print(f'Error in /update: {e}')
        return jsonify({
            "error": "Unable to update document.",
            "details": str(e)
        })
    
@app.route("/delete",methods=["DELETE"])
def delete():
    try:
        tasks_collection=collection()
        data=request.get_json()
        if not data or "id" not in data:
            return jsonify({
                "error": "Missing 'id' in request body."
                })
        
        task_id=data["id"]
        
        try:
            object_id=ObjectId(task_id)
        except Exception:
            return jsonify({
                "error": "Invalid MongoDB ID format."
                })
        
        result = tasks_collection.delete_one({"id":object_id})

        if result.deleted_count == 0:
            return jsonify({
                "message": f"No document found with _id: {task_id}"
                })
        
        return jsonify({
                "message": "Document deleted successfully.",
                "deleted_count": result.deleted_count,
            })
    except Exception as e:
        print(f"Error in /delete: {e}")
        return jsonify({
            "error": "Unable to delete document.",
            "details": str(e)})
    
if __name__=="__main__":
    app.run(debug=True)