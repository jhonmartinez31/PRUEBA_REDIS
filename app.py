from flask import Flask, jsonify
from pymongo import MongoClient
import redis
app = Flask(__name__)

mongo_client = MongoClient("mongodb://localhost:27017/")
db_mongo = mongo_client["municipio"]
pueblo_col = db_mongo["pueblos"]

cache = redis.Redis(host="localhost",port=6379,db=3, decode_responses=True)

@app.route("/pueblo/<nombre>")
def obtener_pueblos(nombre):
          if (pueblo_cache := cache.get(nombre)):
                    return jsonify({"origen": "redis", "datos": eval(pueblo_cache)})
          else:
                    pueblo = pueblo_col.find_one({"nombre": nombre}, {"_id": 0})
          if pueblo:
                    cache.set(nombre, str(pueblo), ex=60) 
                    return jsonify({"origen": "mongo", "datos": pueblo})
          else:
                    return jsonify({"error": "Usuario no encontrado"}), 404
          
          
if __name__ == "__main__":
          app.run(debug=True)