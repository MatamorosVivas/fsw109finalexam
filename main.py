from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///lib.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Usr(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nm = db.Column(db.String(100))
    em = db.Column(db.String(100), unique=True)
    brs = db.relationship('Brw', backref='usr', lazy=True)

class Auth(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nm = db.Column(db.String(100))
    bks = db.relationship('Bk', backref='auth', lazy=True)

class Bk(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ti = db.Column(db.String(200))
    aid = db.Column(db.Integer, db.ForeignKey('auth.id'))
    brs = db.relationship('Brw', backref='bk', lazy=True)

class Brw(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    uid = db.Column(db.Integer, db.ForeignKey('usr.id'))
    bid = db.Column(db.Integer, db.ForeignKey('bk.id'))
    dt = db.Column(db.DateTime, default=datetime.utcnow)

@app.route('/u/add', methods=['POST'])
def add_u():
    d = request.json
    n = d.get('name')
    e = d.get('email')
    
    new_u = Usr(nm=n, em=e)
    db.session.add(new_u)
    db.session.commit()
    return jsonify("Added user " + n)

@app.route('/u/all', methods=['GET'])
def all_u():
    lst = Usr.query.all()
    res = []
    for x in lst:
        res.append({
            "id": x.id,
            "name": x.nm,
            "email": x.em
        })
    return jsonify(res)

@app.route('/u/<id>', methods=['GET'])
def get_u(id):
    u = Usr.query.get(id)
    if not u:
        return "Not found"
    return jsonify({"id": u.id, "name": u.nm, "email": u.em})

@app.route('/u/<id>', methods=['PUT'])
def up_u(id):
    u = Usr.query.get(id)
    d = request.json
    if not u:
        return "No user"
    
    if 'name' in d:
        u.nm = d['name']
    if 'email' in d:
        u.em = d['email']
        
    db.session.commit()
    return "Updated"

@app.route('/u/<id>', methods=['DELETE'])
def del_u(id):
    u = Usr.query.get(id)
    if u:
        db.session.delete(u)
        db.session.commit()
        return "Deleted"
    return "Not found"

@app.route('/a/add', methods=['POST'])
def add_a():
    d = request.json
    n = d.get('name')
    new_a = Auth(nm=n)
    db.session.add(new_a)
    db.session.commit()
    return "Author added"

@app.route('/a/all', methods=['GET'])
def all_a():
    lst = Auth.query.all()
    out = []
    for a in lst:
        out.append({"id": a.id, "name": a.nm})
    return jsonify(out)

@app.route('/a/<id>/books', methods=['GET'])
def a_bks(id):
    a = Auth.query.get(id)
    if not a:
        return "Who?"
    
    b_list = []
    for b in a.bks:
        b_list.append({"id": b.id, "title": b.ti})
    return jsonify(b_list)


@app.route('/b/add', methods=['POST'])
def add_b():
    d = request.json
    t = d.get('title')
    aid = d.get('author_id')
    
    nw = Bk(ti=t, aid=aid)
    db.session.add(nw)
    db.session.commit()
    return "Book added"

@app.route('/b/all', methods=['GET'])
def all_b():
    lst = Bk.query.all()
    res = []
    for x in lst:
        aname = "Unknown"
        if x.auth:
            aname = x.auth.nm
            
        res.append({
            "id": x.id, 
            "title": x.ti, 
            "author": aname
        })
    return jsonify(res)

@app.route('/b/<id>', methods=['DELETE'])
def del_b(id):
    b = Bk.query.get(id)
    if b:
        db.session.delete(b)
        db.session.commit()
        return "Book deleted"
    return "Error"

@app.route('/brw/add', methods=['POST'])
def do_brw():
    d = request.json
    uid = d.get('user_id')
    bid = d.get('book_id')
    
    u = Usr.query.get(uid)
    b = Bk.query.get(bid)
    
    if u and b:
        nw = Brw(uid=uid, bid=bid, dt=datetime.now())
        db.session.add(nw)
        db.session.commit()
        return "Borrowed"
    return "User or Book missing"

@app.route('/u/<id>/borrowed', methods=['GET'])
def u_brws(id):
    u = Usr.query.get(id)
    if not u:
        return "No user"
    
    res = []
    for br in u.brs:
        res.append({
            "book": br.bk.ti,
            "date": br.dt,
            "id": br.id
        })
    return jsonify(res)

@app.route('/b/<id>/users', methods=['GET'])
def b_usrs(id):
    b = Bk.query.get(id)
    if not b:
        return "No book"
        
    res = []
    for br in b.brs:
        res.append({
            "user": br.usr.nm,
            "date": br.dt
        })
    return jsonify(res)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)