from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# ตารางที่ 1: สมาชิก (User)
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

# ตารางที่ 2: เมนูคาเฟ่ (Menu)
class Menu(db.Model):
    __tablename__ = 'menus'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)        # ชื่อเมนู
    category = db.Column(db.String(50), nullable=False)     # หมวดหมู่ (เช่น เครื่องดื่ม, ของหวาน)
    price = db.Column(db.Numeric(10, 2), nullable=False)    # ราคา
    status = db.Column(db.String(50), default='พร้อมขาย')   # สถานะ (เช่น พร้อมขาย, สินค้าหมด)