import mysql.connector

def db_connect():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        port=8889,
        database="news_management"
    )

def add_source(name, url, category_id):
    conn = db_connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM categories WHERE id = %s", (category_id,))
    if not cursor.fetchone():
        print("[-] Lỗi: Mã danh mục (category_id) không tồn tại!")
        return False
    cursor.execute("INSERT INTO sources (source_name, url, category_id) VALUES (%s, %s, %s)", (name, url, category_id))
    conn.commit()
    cursor.close()
    conn.close()
    return True

def get_all_sources():
    conn = db_connect()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT s.id, s.source_name, s.url, c.name as category_name 
        FROM sources s LEFT JOIN categories c ON s.category_id = c.id
    """)
    res = cursor.fetchall()
    cursor.close()
    conn.close()
    return res

def update_source(source_id, name, url, category_id):
    conn = db_connect()
    cursor = conn.cursor()
    cursor.execute("UPDATE sources SET source_name=%s, url=%s, category_id=%s WHERE id=%s", (name, url, category_id, source_id))
    conn.commit()
    cursor.close()
    conn.close()

def delete_source(source_id):
    conn = db_connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM sources WHERE id = %s", (source_id,))
    conn.commit()
    cursor.close()
    conn.close()

def get_articles_paged(limit, offset):
    conn = db_connect()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, title, url, status FROM articles ORDER BY created_at DESC LIMIT %s OFFSET %s", (limit, offset))
    res = cursor.fetchall()
    cursor.execute("SELECT COUNT(*) AS total_count FROM articles")
    total = cursor.fetchone()['total_count']
    cursor.close()
    conn.close()
    return res, total

def get_all_categories():
    conn = db_connect()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM categories")
    res = cursor.fetchall()
    cursor.close()
    conn.close()
    return res