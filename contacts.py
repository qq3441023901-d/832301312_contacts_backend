# 文件名：contacts.py（后端接口文件）
from flask import Flask, request, jsonify, g
from flask_cors import CORS  # 解决跨域问题
import sqlite3

app = Flask(__name__)
CORS(app)  # 允许前端跨域请求限制
DATABASE = 'contacts.db'  # 数据库文件

# 连接数据库
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row  # 允许按字段名获取数据
    return db

# 初始化数据库表（首次运行时创建联系人表）
def init_db():
    with app.app_context():
        db = get_db()
        cursor = db.cursor()
        # 创建contacts表，存储联系人信息
        cursor.execute('''CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,  # 唯一ID（自增）
            name TEXT NOT NULL,  # 姓名（必填）
            phone TEXT,  # 电话
            email TEXT,  # 邮箱
            address TEXT  # 地址
        )''')
        db.commit()

# 1. 获取所有联系人（前端展示列表用）
@app.route('/api/contacts', methods=['GET'])
def get_contacts():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT * FROM contacts')  # 查询所有联系人
    # 把数据库结果转为字典列表，方便前端解析
    contacts = [dict(row) for row in cursor.fetchall()]
    return jsonify(contacts)  # 返回JSON格式数据

# 2. 添加新联系人（前端表单提交用）
@app.route('/api/contacts', methods=['POST'])
def add_contact():
    data = request.get_json()  # 获取前端提交的表单数据
    if not data or not data.get('name'):  # 校验姓名必填
        return jsonify({'error': '姓名不能为空'}), 400
    
    db = get_db()
    cursor = db.cursor()
    # 插入数据到数据库
    cursor.execute('''INSERT INTO contacts (name, phone, email, address)
                      VALUES (?, ?, ?, ?)''',
                   (data['name'], data['phone'], data['email'], data['address']))
    db.commit()
    return jsonify({'message': '添加成功'}), 201  # 告诉前端添加成功

# 3. 修改联系人（前端编辑功能用）
@app.route('/api/contacts/<int:id>', methods=['PUT'])
def update_contact(id):
    data = request.get_json()
    if not data or not data.get('name'):
        return jsonify({'error': '姓名不能为空'}), 400
    
    db = get_db()
    cursor = db.cursor()
    # 更新数据库中对应ID的联系人信息
    cursor.execute('''UPDATE contacts SET name=?, phone=?, email=?, address=?
                      WHERE id=?''',
                   (data['name'], data['phone'], data['email'], data['address'], id))
    db.commit()
    return jsonify({'message': '修改成功'})

# 4. 删除联系人（前端删除按钮用）
@app.route('/api/contacts/<int:id>', methods=['DELETE'])
def delete_contact(id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute('DELETE FROM contacts WHERE id=?', (id,))  # 删除对应ID的联系人
    db.commit()
    return jsonify({'message': '删除成功'})

# 启动服务器（允许公网访问）
if __name__ == '__main__':
    init_db()  # 启动时初始化数据库
    app.run(host='0.0.0.0', port=5000, debug=False)  # 端口5000，公网可访问