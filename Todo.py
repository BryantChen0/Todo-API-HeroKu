import os
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy


app = Flask(__name__)


basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'todos.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(400), default='')
    completed = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return{
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'completed': self.completed
        }


with app.app_context():
    db.create_all()


def make_error_response(message, status_code, error_code=None):
    response = {
        'error': {
            'message': message,
            'code': error_code or f'http_{status_code}'
        }
    }
    return jsonify(response), status_code



@app.route("/todos", methods=["GET"])
def show_all_todo():
    todos = Todo.query.all()
    todos_dict = []

    for todo in todos:
        todos_dict.append(todo.to_dict())

    return jsonify(todos_dict)



@app.route("/todos/<int:todo_id>", methods=["GET"])
def show_todo(todo_id):
    todo = Todo.query.get(todo_id)
    if not todo:
        return make_error_response("Todo not found", 404, "todo_not_found")
    return jsonify(todo.to_dict())



@app.route("/todos", methods=["POST"])
def add_todo():
    data = request.get_json()

    if not data or not data.get('title'):
        return make_error_response("Data and Title are required", 400, "missing_data")

    new_todo = Todo(
        title = data['title'],
        description = data.get('description', ''),
        completed = data.get('completed', False)
    )

    db.session.add(new_todo)
    db.session.commit()
    return jsonify(new_todo.to_dict()), 201



@app.route("/todos/<int:todo_id>", methods=["PUT"])
def update_todo(todo_id):
    todo = Todo.query.get(todo_id)
    if not todo:
        return make_error_response("Todo not found", 404, "todo_not_found")

    data = request.get_json()
    if not data or not data.get('title'):
        return make_error_response("Data and Title are required", 400, "missing_data")

    if "title" in data:
        todo.title = data["title"]
    if "description" in data:
        todo.description = data["description"]
    if "completed" in data:
        todo.completed = data["completed"]

    db.session.commit()
    return jsonify(todo.to_dict())



@app.route("/todos/<int:todo_id>", methods=["DELETE"])
def remove_todo(todo_id):
    todo = Todo.query.get(todo_id)

    if not todo:
        return make_error_response("Todo not found", 404, "todo_not_found")

    db.session.delete(todo)
    db.session.commit()
    return jsonify({'message': 'todohave been delete'}), 200



@app.route("/todos/bulk", methods=["GET"])
def get_todo_bulk():
    page = request.args.get('page', 1, type=int)
    item_per_page = request.args.get('per_page', 10, type=int)

    pagination = Todo.query.paginate(page,item_per_page,error_out=False)
    todos = pagination.items

    return jsonify({
        "todo": [todo.to_dict() for todo in todos],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)