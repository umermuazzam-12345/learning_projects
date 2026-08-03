from flask import Flask, request, jsonify

app = Flask(__name__)

 
# POST
@app.route("/users", methods=["POST"])
def create_user():
    data = request.get_json()  # Like req.body in Express
    return jsonify(data), 201

# PUT
@app.route("/users/<int:id>", methods=["PUT"])
def update_user(id):
    data = request.get_json()
    return jsonify({"updated": data})

# DELETE
@app.route("/users/<int:id>", methods=["DELETE"])
def delete_user(id):
    return jsonify({"deleted": id})


# /search?q=python&page=1
@app.route("/search")
def search():
    query = request.args.get("q", "asfasdfasdf")        # Like req.query.q
    page = request.args.get("page", 1, type=int)
    return jsonify({"query": query, "page": page})

if __name__ == "__main__":
    app.run(port=5000)