from flask import Flask, request, jsonify, render_template
import pymysql
import os
import time
import sys
import subprocess

# 自動檢測並安裝 cryptography，確保 pymysql 能夠連線至採用 caching_sha2_password 驗證的 MySQL 8.4+ 容器
try:
    import cryptography
except ImportError:
    print("正在自動為您安裝 cryptography 套件以支援 MySQL 8.4+ 的連線認證...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "cryptography"])
        print("cryptography 安裝成功！")
    except Exception as e:
        print(f"自動安裝 cryptography 失敗: {e}。這可能會導致您與 MySQL 8.4+ 的連線失敗。請手動執行: pip install cryptography")

app = Flask(__name__)

# 資料庫連線配置
DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
DB_PORT = int(os.environ.get("DB_PORT", 8625))
DB_USER = os.environ.get("DB_USER", "root")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "your_secret_password")
DB_NAME = os.environ.get("DB_NAME", "my_database")

def init_db():
    """初始化資料庫與 users 資料表，具備重試機制以防容器啟動時 MySQL 尚未準備好"""
    retries = 30
    while retries > 0:
        try:
            # 先不指定資料庫進行連線，以確保若資料庫不存在時可自動建立
            connection = pymysql.connect(
                host=DB_HOST,
                port=DB_PORT,
                user=DB_USER,
                password=DB_PASSWORD,
                charset='utf8mb4'
            )
            try:
                with connection.cursor() as cursor:
                    # 建立資料庫
                    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
                    # 選擇資料庫
                    cursor.execute(f"USE {DB_NAME}")
                    # 建立 users 資料表
                    cursor.execute("""
                        CREATE TABLE IF NOT EXISTS users (
                            id INT AUTO_INCREMENT PRIMARY KEY,
                            name VARCHAR(255) NOT NULL,
                            age INT NOT NULL
                        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
                    """)
                connection.commit()
                print("Database and users table initialized successfully.")
                return
            finally:
                connection.close()
        except Exception as e:
            print(f"Database connection failed: {e}. Retrying in 2 seconds... ({retries} left)")
            retries -= 1
            time.sleep(2)
    print("Could not connect to database. Starting application without database initialization...")

# 初始化資料庫
init_db()

def get_db_connection():
    """取得資料庫連線"""
    return pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )

@app.route('/')
def index():
    return "我是功能一"

@app.route('/user/list', methods=['GET'])
def get_user_list():
    """獲取用戶列表的 JSON 資料"""
    name_query = request.args.get('name')
    try:
        connection = get_db_connection()
        try:
            with connection.cursor() as cursor:
                if name_query:
                    sql = "SELECT id, name, age FROM users WHERE name = %s"
                    cursor.execute(sql, (name_query,))
                else:
                    sql = "SELECT id, name, age FROM users"
                    cursor.execute(sql)
                users = cursor.fetchall()
            return jsonify(users), 200
        finally:
            connection.close()
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/user', methods=['GET', 'POST', 'DELETE'])
def handle_user():
    """
    /user 路由：支援用戶的新增、查詢、刪除
    """
    if request.method == 'POST':
        # 新增用戶
        data = request.get_json(silent=True) or {}
        name = data.get('name')
        age = data.get('age')
        
        # 參數驗證
        if not name or age is None:
            return jsonify({"error": "Missing name or age"}), 400
        
        try:
            age = int(age)
        except ValueError:
            return jsonify({"error": "Age must be an integer"}), 400
            
        try:
            connection = get_db_connection()
            try:
                with connection.cursor() as cursor:
                    sql = "INSERT INTO users (name, age) VALUES (%s, %s)"
                    cursor.execute(sql, (name, age))
                    user_id = cursor.lastrowid
                connection.commit()
                return jsonify({"message": "User created successfully", "id": user_id}), 201
            finally:
                connection.close()
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    elif request.method == 'GET':
        # 用 render_template 回傳網頁
        return render_template('user.html')

    elif request.method == 'DELETE':
        # 刪除用戶
        data = request.get_json(silent=True) or {}
        user_id = request.args.get('id') or data.get('id')
        
        if not user_id:
            return jsonify({"error": "Missing user id"}), 400
            
        try:
            user_id = int(user_id)
        except ValueError:
            return jsonify({"error": "ID must be an integer"}), 400
            
        try:
            connection = get_db_connection()
            try:
                with connection.cursor() as cursor:
                    # 先確認用戶是否存在
                    cursor.execute("SELECT id FROM users WHERE id = %s", (user_id,))
                    if not cursor.fetchone():
                        return jsonify({"error": "User not found"}), 404
                        
                    # 執行刪除
                    sql = "DELETE FROM users WHERE id = %s"
                    cursor.execute(sql, (user_id,))
                connection.commit()
                return jsonify({"message": f"User with id {user_id} deleted successfully"}), 200
            finally:
                connection.close()
        except Exception as e:
            return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000)

