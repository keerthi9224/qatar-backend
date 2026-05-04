from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask import request, jsonify
from flask_bcrypt import Bcrypt
from flask import session
from flask_cors import CORS
from flask_bcrypt import Bcrypt


app = Flask(__name__)
CORS(app, supports_credentials=True)

# Database config
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'mysecretkey'
app.config['SESSION_PERMANENT'] = False
app.config['SESSION_TYPE'] = 'filesystem'

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
class Opportunity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    duration = db.Column(db.String(50), nullable=False)
    start_date = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)
    skills = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    future_opportunities = db.Column(db.Text, nullable=False)
    max_applicants = db.Column(db.Integer)

    admin_id = db.Column(db.Integer, db.ForeignKey('admin.id'))
@app.route('/')
def home():
    return "Backend + DB connected!"
#signup 
@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json(force=True)

    full_name = data.get('full_name')
    email = data.get('email')
    password = data.get('password')

    if not full_name or not email or not password:
        return jsonify({"error": "All fields required"}), 400

    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')

    new_user = Admin(
        full_name=full_name,
        email=email,
        password=hashed_password
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({"message": "Signup successful"})
#login api
@app.route('/login', methods=['POST'])
def login():
    data = request.json

    email = data.get('email')
    password = data.get('password')

    user = Admin.query.filter_by(email=email).first()

    if not user or not bcrypt.check_password_hash(user.password, password):
        return jsonify({"error": "Invalid email or password"}), 401

    # Store session
    session['user_id'] = user.id

    return jsonify({"message": "Login successful"})

#add opportunity

@app.route('/opportunities', methods=['POST'])
def add_opportunity():
    print(session) 
    # check login
    if 'user_id' not in session:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.json

    required_fields = [
        'name', 'duration', 'start_date',
        'description', 'skills',
        'category', 'future_opportunities'
    ]

    # validation
    for field in required_fields:
        if not data.get(field):
            return jsonify({"error": f"{field} is required"}), 400

    # create object
    opp = Opportunity(
        name=data['name'],
        duration=data['duration'],
        start_date=data['start_date'],
        description=data['description'],
        skills=data['skills'],
        category=data['category'],
        future_opportunities=data['future_opportunities'],
        max_applicants=data.get('max_applicants'),
        admin_id=session['user_id']
    )

    db.session.add(opp)
    db.session.commit()

    return jsonify({"message": "Opportunity added successfully"})
#get API 
@app.route('/opportunities', methods=['GET'])
def get_opportunities():
    if 'user_id' not in session:
        return jsonify({"error": "Unauthorized"}), 401

    user_id = session['user_id']

    opps = Opportunity.query.filter_by(admin_id=user_id).all()

    result = []

    for o in opps:
        result.append({
            "id": o.id,
            "name": o.name,
            "category": o.category,
            "duration": o.duration,
            "start_date": o.start_date,
            "description": o.description
        })

    return jsonify(result)
#Get opportunity
@app.route('/opportunities/<int:id>', methods=['GET'])
def get_opportunity(id):
    if 'user_id' not in session:
        return jsonify({"error": "Unauthorized"}), 401

    opp = Opportunity.query.get(id)

    if not opp or opp.admin_id != session['user_id']:
        return jsonify({"error": "Not found"}), 404

    return jsonify({
        "id": opp.id,
        "name": opp.name,
        "duration": opp.duration,
        "start_date": opp.start_date,
        "description": opp.description,
        "skills": opp.skills,
        "category": opp.category,
        "future_opportunities": opp.future_opportunities,
        "max_applicants": opp.max_applicants
    })
#Update API
@app.route('/opportunities/<int:id>', methods=['PUT'])
def update_opportunity(id):
    if 'user_id' not in session:
        return jsonify({"error": "Unauthorized"}), 401

    opp = Opportunity.query.get(id)

    if not opp or opp.admin_id != session['user_id']:
        return jsonify({"error": "Not found"}), 404

    data = request.json

    opp.name = data.get('name', opp.name)
    opp.duration = data.get('duration', opp.duration)
    opp.start_date = data.get('start_date', opp.start_date)
    opp.description = data.get('description', opp.description)
    opp.skills = data.get('skills', opp.skills)
    opp.category = data.get('category', opp.category)
    opp.future_opportunities = data.get('future_opportunities', opp.future_opportunities)
    opp.max_applicants = data.get('max_applicants', opp.max_applicants)

    db.session.commit()

    return jsonify({"message": "Updated successfully"})
#delete API
@app.route('/opportunities/<int:id>', methods=['DELETE'])
def delete_opportunity(id):
    if 'user_id' not in session:
        return jsonify({"error": "Unauthorized"}), 401

    opp = Opportunity.query.get(id)

    if not opp or opp.admin_id != session['user_id']:
        return jsonify({"error": "Not found"}), 404

    db.session.delete(opp)
    db.session.commit()

    return jsonify({"message": "Deleted successfully"})
if __name__ == "__main__":
    app.run(debug=True)