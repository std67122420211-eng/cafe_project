from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Menu
import os

app = Flask(__name__)
app.secret_key = 'cafe_super_secret_key'

# ตั้งค่าการเชื่อมต่อฐานข้อมูล (รองรับ Render.com PostgreSQL และ Local SQLite)
db_url = os.environ.get('DATABASE_URL', 'sqlite:///cafe_db.sqlite')
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)

app.config['SQLALCHEMY_DATABASE_URI'] = db_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

# ==========================================
# ระบบสมาชิก (Authentication)
# ==========================================
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if User.query.filter_by(username=username).first():
            flash('ชื่อผู้ใช้นี้มีในระบบแล้ว')
            return redirect(url_for('register'))
            
        hashed_password = generate_password_hash(password)
        new_user = User(username=username, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['username'] = user.username
            return redirect(url_for('menus'))
        else:
            flash('ชื่อผู้ใช้หรือรหัสผ่านไม่ถูกต้อง')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    return redirect(url_for('login'))

# ==========================================
# ระบบจัดการเมนูคาเฟ่ (CRUD Operations)
# ==========================================

# READ & SEARCH
@app.route('/', methods=['GET'])
@app.route('/menus', methods=['GET'])
def menus():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    search_query = request.args.get('search', '')
    if search_query:
        menus_list = Menu.query.filter(Menu.name.ilike(f'%{search_query}%')).order_by(Menu.id.desc()).all()
    else:
        menus_list = Menu.query.order_by(Menu.id.desc()).all()
        
    return render_template('menus.html', menus=menus_list, search=search_query)

# CREATE
@app.route('/menus/add', methods=['POST'])
def add_menu():
    if 'user_id' not in session: return redirect(url_for('login'))
        
    name = request.form.get('name')
    category = request.form.get('category')
    price = request.form.get('price')
    status = request.form.get('status')
    
    new_menu = Menu(name=name, category=category, price=price, status=status)
    db.session.add(new_menu)
    db.session.commit()
    
    return redirect(url_for('menus'))

# UPDATE
@app.route('/menus/edit/<int:id>', methods=['POST'])
def edit_menu(id):
    if 'user_id' not in session: return redirect(url_for('login'))
        
    menu = Menu.query.get_or_404(id)
    menu.name = request.form.get('name')
    menu.category = request.form.get('category')
    menu.price = request.form.get('price')
    menu.status = request.form.get('status')
    
    db.session.commit()
    return redirect(url_for('menus'))

# DELETE
@app.route('/menus/delete/<int:id>', methods=['POST'])
def delete_menu(id):
    if 'user_id' not in session: return redirect(url_for('login'))
        
    menu = Menu.query.get_or_404(id)
    db.session.delete(menu)
    db.session.commit()
    return redirect(url_for('menus'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))