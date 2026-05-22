import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        port=8889
    )

def init_db():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS news_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        cursor.execute("USE news_management;")
        print("[+] Đã khởi tạo database 'news_management' trên phpMyAdmin.")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL UNIQUE
            ) ENGINE=InnoDB;
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sources (
                id INT AUTO_INCREMENT PRIMARY KEY,
                source_name VARCHAR(255) NOT NULL,
                url VARCHAR(255) NOT NULL,
                category_id INT,
                FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
            ) ENGINE=InnoDB;
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                id INT AUTO_INCREMENT PRIMARY KEY,
                source_id INT,
                category_id INT,
                title VARCHAR(500) NOT NULL,
                url VARCHAR(500) NOT NULL UNIQUE,
                summary TEXT,
                content TEXT,
                status INT DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (source_id) REFERENCES sources(id) ON DELETE CASCADE,
                FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
            ) ENGINE=InnoDB;
        """)
        print("[+] Đã tạo cấu trúc 3 bảng thành công.")
        cursor.execute("SELECT COUNT(*) FROM categories")
        if cursor.fetchone()[0] == 0:
            categories = [('Công nghệ',), ('Kinh doanh',), ('Thể thao',), ('Giải trí',), ('Sức khỏe',)]
            cursor.executemany("INSERT INTO categories (name) VALUES (%s)", categories)
            conn.commit()
            print("[+] Đã seed thành công 5 danh mục vào bảng categories.")
        cursor.close()
        conn.close()
    except mysql.connector.Error as err:
        print(f"[-] Lỗi kết nối đến phpMyAdmin: {err}")
        print("[!] Mẹo: Hãy kiểm tra lại User, Password hoặc Port của MySQL xem đã khớp với phần mềm chưa nhé.")

if __name__ == "__main__":
    init_db()