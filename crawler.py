import requests
from bs4 import BeautifulSoup
import mysql.connector
from db_helper import db_connect

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

def cronjob_1_get_links():
    print("\n[Cronjob 1] Đang bắt đầu quét nguồn và lấy danh sách link...")
    conn = db_connect()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM sources")
    sources = cursor.fetchall()
    for src in sources:
        try:
            print(f"-> Đang quét nguồn: {src['source_name']} ({src['url']})")
            response = requests.get(src['url'], headers=HEADERS, timeout=10)
            if response.status_code != 200:
                continue
            soup = BeautifulSoup(response.content, 'html.parser')
            extracted_articles = []
            if "vnexpress.net" in src['url']:
                for item in soup.find_all('h3', class_='title-news'):
                    a_tag = item.find('a')
                    if a_tag and a_tag.get('href') and a_tag.get('title'):
                        extracted_articles.append((a_tag.get('title'), a_tag.get('href')))
            elif "tuoitre.vn" in src['url']:
                for item in soup.find_all('h3', class_='box-title-text'):
                    a_tag = item.find('a')
                    if a_tag and a_tag.get('href'):
                        title = a_tag.get_text().strip()
                        url = a_tag.get('href')
                        if not url.startswith('http'):
                            url = "https://tuoitre.vn" + url
                        extracted_articles.append((title, url))
            else:
                for a_tag in soup.find_all('a', href=True):
                    title = a_tag.get_text().strip()
                    if len(title) > 20 and a_tag['href'].startswith('http'):
                        extracted_articles.append((title, a_tag['href']))
            for title, url in extracted_articles:
                try:
                    cursor.execute("""
                        INSERT INTO articles (source_id, category_id, title, url, status) 
                        VALUES (%s, %s, %s, %s, 0)
                    """, (src['id'], src['category_id'], title, url))
                except mysql.connector.Error as err:
                    if err.errno == 1062:
                        continue
                    else:
                        print(f"Lỗi DB: {err}")
            conn.commit()
        except Exception as e:
            print(f"[-] Lỗi ngoại lệ xảy ra khi crawl nguồn {src['source_name']}: {e}")
    cursor.close()
    conn.close()
    print("[Cronjob 1] Đã hoàn thành lấy danh sách link.")

def cronjob_2_get_content():
    print("\n[Cronjob 2] Đang tiến hành lấy nội dung chi tiết bài viết...")
    conn = db_connect()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, url FROM articles WHERE status = 0")
    articles = cursor.fetchall()
    for art in articles:
        try:
            response = requests.get(art['url'], headers=HEADERS, timeout=10)
            if response.status_code != 200:
                continue
            soup = BeautifulSoup(response.content, 'html.parser')
            summary = ""
            content_paragraphs = []
            if "vnexpress.net" in art['url']:
                desc_tag = soup.find('p', class_='description')
                if desc_tag: summary = desc_tag.get_text().strip()
                for p in soup.find_all('p', class_='Normal'):
                    content_paragraphs.append(p.get_text().strip())
            elif "tuoitre.vn" in art['url']:
                desc_tag = soup.find('h2', class_='sapo')
                if desc_tag: summary = desc_tag.get_text().strip()
                body_tag = soup.find('div', class_='main-content-body')
                if body_tag:
                    for p in body_tag.find_all('p'):
                        content_paragraphs.append(p.get_text().strip())
            else:
                for p in soup.find_all('p'):
                    text = p.get_text().strip()
                    if len(text) > 40:
                        content_paragraphs.append(text)
                if content_paragraphs:
                    summary = content_paragraphs[0]
            full_content = "\n".join(content_paragraphs)
            cursor.execute("""
                UPDATE articles 
                SET summary = %s, content = %s, status = 1 
                WHERE id = %s
            """, (summary, full_content, art['id']))
            conn.commit()
            print(f" -> Đã tải xong nội dung: {art['url'][:50]}...")
        except Exception as e:
            print(f"[-] Lỗi bóc tách chi tiết tại {art['url']}: {e}")
            
    cursor.close()
    conn.close()
    print("[Cronjob 2] Đã hoàn thành cập nhật chi tiết.")