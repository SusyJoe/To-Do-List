from flask import Flask, request, render_template, redirect, session, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import logging
from werkzeug.security import check_password_hash, generate_password_hash


logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.secret_key = "secret_key"

db = SQLAlchemy(app)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_content = db.Column(db.String(200), nullable = False) 
    completion = db.Column(db.Integer, default = 0)
    date_created = db.Column(db.DateTime, default = datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    def __repr__(self):
        return f"ID:{id}, task_content:{self.task_content}"


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable = False, unique = True)
    password_hash = db.Column(db.String(100), nullable = False)

    def set_password_hash(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password_hash(self, password_hash):
        return check_password_hash(self.password_hash, password_hash)


@app.route("/", methods = ["GET","POST"])
def home():
    if "username" in session:
        return redirect(url_for("dashboard"))
    else:
        return render_template("index.html")

@app.route("/login", methods = ["POST"])
def login():
    username = request.form['username']
    password = request.form['password']

    user = User.query.filter_by(username = username).first()
    if user and user.check_password_hash(password):
        session["username"] = username
        print("Login Success!")


        return redirect(url_for('dashboard'))
    else:
        return redirect(url_for('home'))

@app.route("/register", methods=["POST"])
def register():
    username = request.form['username']
    password = request.form['password']

    user = User.query.filter_by(username = username).first()
    if user:
        return redirect(url_for('home'))
    else:
        new_user = User(username=username)
        new_user.set_password_hash(password)
        db.session.add(new_user)
        db.session.commit()
        session["username"] = username
        print("Registration Success!")
        return redirect(url_for('dashboard'))


@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "username" not in session:
        print("User not logged in")
        return redirect(url_for("home"))
    if request.method == "POST":
        try:
            task_content = request.form['description']
            task = Task(task_content=task_content, user_id=user.id)
            db.session.add(task)
            db.session.commit()
            return redirect("/dashboard")
        except Exception as e:
            print("ERROR:",e)

    else:
        print("Dashboard Working")
        tasks = Task.query.filter_by(user_id=user.id).order_by(Task.date_created).all()
        print("Found Tasks")
        return render_template("dashboard.html", tasks = tasks, username = session["username"])


@app.route("/delete/<int:id>", methods=["GET", "POST"])
def delete_task(id:int):
    if "username" in session:
        user = User.query.filter_by(username=session["username"]).first()

        task_to_delete = Task.query.filter_by(id=id, user_id = user.id).first()
    # logging.info(task_to_delete)
    try:
        db.session.delete(task_to_delete)
        db.session.commit()
        
        return redirect("/")
    except Exception as e:
        print("ERROR:",e)



        

@app.route("/update/<int:id>", methods=["GET","POST"])
def update_task(id:int):
    if "username" in session:
        user = User.query.filter_by(username=session["username"]).first()
        task = Task.query.filter_by(id=id, user_id = user.id).first()
    if request.method == "POST":
        task.task_content = request.form['description']
        try:
            db.session.commit()
            return redirect("/")
        except Exception as e:
            print("Error:", e)
    else:
        return render_template("update.html", task = task)

@app.route("/logout")
def logout():
    if "username" in session:
        session.pop("username", None)
        return redirect(url_for('home'))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)