from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # This will enable CORS for all routes

POSTS = [
    {"id": 1, "title": "First post", "content": "This is the first post."},
    {"id": 2, "title": "Second post", "content": "This is the second post."},
]


@app.route('/api/posts', methods=['GET'])
def get_posts():
    sort_field = request.args.get("sort")         # "title" | "content" | None
    direction = request.args.get("direction")     # "asc" | "desc" | None

    # Wenn keine Sortier-Parameter gesetzt sind: Original-Reihenfolge zurückgeben
    if not sort_field and not direction:
        return jsonify(POSTS), 200

    allowed_sort_fields = {"title", "content"}
    allowed_directions = {"asc", "desc"}

    # Wenn sort gesetzt ist, muss es gültig sein
    if sort_field and sort_field not in allowed_sort_fields:
        return jsonify({
            "error": "Invalid sort field",
            "message": "Parameter 'sort' must be one of: title, content."
        }), 400

    # direction darf nicht irgendwas sein (wenn gesetzt)
    if direction and direction not in allowed_directions:
        return jsonify({
            "error": "Invalid direction",
            "message": "Parameter 'direction' must be one of: asc, desc."
        }), 400

    # Defaults, falls nur eins von beiden kommt
    if not sort_field:
        sort_field = "title"
    if not direction:
        direction = "asc"

    reverse = (direction == "desc")

    sorted_posts = sorted(
        POSTS,
        key=lambda p: (p.get(sort_field) or "").lower(),
        reverse=reverse
    )

    return jsonify(sorted_posts), 200

@app.route('/api/posts', methods=['POST'])
def add_post():
    data = request.get_json(silent=True) or {}

    missing = []
    title = data.get("title")
    content = data.get("content")

    if not title:
        missing.append("title")
    if not content:
        missing.append("content")

    if missing:
        return jsonify({
            "error": "Missing required field(s)",
            "missing": missing
        }), 400

    # Generate new integer ID (max existing id + 1)
    new_id = (max((p["id"] for p in POSTS), default=0) + 1)

    new_post = {
        "id": int(new_id),
        "title": title,
        "content": content
    }

    POSTS.append(new_post)
    return jsonify(new_post), 201

@app.route('/api/posts/<int:id>', methods=['DELETE'])
def delete_post(id):
    # Post finden
    post = next((p for p in POSTS if p["id"] == id), None)

    if not post:
        return jsonify({
            "error": "Post not found",
            "message": f"Post with id {id} was not found."
        }), 404

    # Post löschen
    POSTS.remove(post)

    return jsonify({
        "message": f"Post with id {id} has been deleted successfully."
    }), 200

@app.route('/api/posts/<int:id>', methods=['PUT'])
def update_post(id):
    post = next((p for p in POSTS if p["id"] == id), None)

    if not post:
        return jsonify({
            "error": "Post not found",
            "message": f"Post with id {id} was not found."
        }), 404

    data = request.get_json(silent=True) or {}

    # Optional: nur updaten, wenn Schlüssel vorhanden ist
    if "title" in data:
        post["title"] = data["title"]
    if "content" in data:
        post["content"] = data["content"]

    return jsonify(post), 200

@app.route('/api/posts/search', methods=['GET'])
def search_posts():
    title_query = request.args.get("title", "").lower()
    content_query = request.args.get("content", "").lower()

    results = []

    for post in POSTS:
        title_match = title_query in post["title"].lower() if title_query else True
        content_match = content_query in post["content"].lower() if content_query else True

        if title_match and content_match:
            results.append(post)

    return jsonify(results), 200

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5002, debug=True)
