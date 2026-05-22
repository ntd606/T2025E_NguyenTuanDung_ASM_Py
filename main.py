import sys
import threading
import time
import schedule
from database import init_db
import db_helper
import crawler

cronjob_enabled = False

def run_schedule_loop():
    """Vòng lặp chạy ngầm để duy trì tiến trình định kỳ của thư viện schedule"""
    while True:
        if cronjob_enabled:
            schedule.run_pending()
        time.sleep(1)

schedule.every().day.at("09:00").do(crawler.cronjob_1_get_links)
schedule.every(30).minutes.do(crawler.cronjob_2_get_content)

def menu_manage_sources():
    while True:
        print("\n=== QUẢN LÝ NGUỒN TIN (SOURCES) ===")
        print("1. Xem danh sách nguồn")
        print("2. Thêm nguồn mới")
        print("3. Sửa nguồn tin")
        print("4. Xóa nguồn tin")
        print("5. Quay lại menu chính")
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == '1':
            sources = db_helper.get_all_sources()
            print(f"\n{'ID':<5} | {'Tên nguồn':<20} | {'Danh mục':<15} | {'URL'}")
            print("-" * 70)
            for s in sources:
                print(f"{s['id']:<5} | {s['source_name']:<20} | {s['category_name'] or 'Trống':<15} | {s['url']}")
        elif choice == '2':
            name = input("Nhập tên nguồn báo (VD: VnExpress Giáo Dục): ")
            url = input("Nhập URL trang mục (VD: https://vnexpress.net/giao-duc): ")
            print("\nDanh mục hiện có để bạn chọn:")
            cats = db_helper.get_all_categories()
            for c in cats:
                print(f"[{c['id']}] {c['name']}")
            cat_id = input("Nhập ID danh mục phù hợp: ")
            if db_helper.add_source(name, url, cat_id):
                print("[+] Thêm nguồn tin thành công!")
        elif choice == '3':
            source_id = input("Nhập ID nguồn tin cần sửa: ")
            name = input("Nhập tên nguồn mới: ")
            url = input("Nhập URL mới: ")
            cat_id = input("Nhập mã danh mục mới: ")
            db_helper.update_source(source_id, name, url, cat_id)
            print("[+] Cập nhật thành công!")
        elif choice == '4':
            source_id = input("Nhập ID nguồn tin cần xóa: ")
            db_helper.delete_source(source_id)
            print("[+] Đã xóa nguồn tin thành công!")
        elif choice == '5':
            break

def menu_view_articles():
    limit = 10
    current_page = 0
    while True:
        offset = current_page * limit
        articles, total_count = db_helper.get_articles_paged(limit, offset)
        total_pages = (total_count + limit - 1) // limit if total_count > 0 else 1
        print(f"\n=== DANH SÁCH TIN TỨC ĐÃ THU THẬP (Trang {current_page + 1}/{total_pages}) ===")
        print(f"{'STT':<4} | {'Trạng thái':<12} | {'Tiêu đề bài báo'}")
        print("-" * 80)
        for idx, art in enumerate(articles, start=offset + 1):
            status_str = "Đã lấy CT" if art['status'] == 1 else "Mới lấy link"
            print(f"{idx:<4} | {status_str:<12} | {art['title']}")  
        print("-" * 80)
        print("Điều khiển: [N] Trang sau | [P] Trang trước | [M] Về Menu chính")
        cmd = input("Nhập lệnh điều hướng: ").strip().lower()
        if cmd == 'n':
            if current_page < total_pages - 1:
                current_page += 1
            else:
                print("Bạn đang ở trang cuối cùng rồi!")
        elif cmd == 'p':
            if current_page > 0:
                current_page -= 1
            else:
                print("Bạn đang ở trang đầu tiên!")
        elif cmd == 'm':
            break

def menu_control_cronjob():
    global cronjob_enabled
    while True:
        status_str = "ĐANG BẬT" if cronjob_enabled else "ĐANG TẮT"
        print(f"\n=== ĐIỀU KHIỂN CRONJOB (Trạng thái hiện tại: {status_str}) ===")
        print("1. Bật lịch trình tự động (Chạy ngầm)")
        print("2. Tắt lịch trình tự động")
        print("3. Chạy thủ công ngay lập tức (Cả 2 Cronjob)")
        print("4. Quay lại menu chính")
        choice = input("Chọn chức năng (1-4): ").strip()
        if choice == '1':
            cronjob_enabled = True
            print("[+] Đã BẬT tiến trình tự động chạy ngầm.")
        elif choice == '2':
            cronjob_enabled = False
            print("[-] Đã TẮT tiến trình tự động chạy ngầm.")
        elif choice == '3':
            print("\nExecuting manual crawl...")
            crawler.cronjob_1_get_links()
            crawler.cronjob_2_get_content()
            print("[+] Hoàn tất chạy thủ công.")
        elif choice == '4':
            break

def main():
    print("[*] Đang khởi tạo hệ thống và cơ sở dữ liệu...")
    init_db()
    t = threading.Thread(target=run_schedule_loop, daemon=True)
    t.start()
    while True:
        print("\n=========================================")
        print("  HỆ THỐNG NEWS AGGREGATOR (CLI INTERFACE) ")
        print("=========================================")
        print("1. Quản lý nguồn tin (Sources)")
        print("2. Xem tin tức thu thập được (Articles)")
        print("3. Điều khiển Cronjob")
        print("4. Thoát hệ thống")
        print("=========================================")
        choice = input("Nhập lựa chọn của bạn (1-4): ").strip()
        if choice == '1':
            menu_manage_sources()
        elif choice == '2':
            menu_view_articles()
        elif choice == '3':
            menu_control_cronjob()
        elif choice == '4':
            print("Cảm ơn bạn đã sử dụng hệ thống! Tạm biệt.")
            sys.exit()

if __name__ == "__main__":
    main()