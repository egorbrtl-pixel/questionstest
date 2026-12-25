from playwright.sync_api import sync_playwright
import os
from datetime import datetime

SAVE_DIR = "moodle_pages"
os.makedirs(SAVE_DIR, exist_ok=True)

def save_current(page):
    html = page.content()
    title = page.title().strip().replace(" ", "_").replace("/", "_").replace(":", "_")[:60]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{SAVE_DIR}/{timestamp}_{title}.html"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✅ Сохранено: {filename}  ({len(html)} символов)")

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        print("=" * 60)
        print("Браузер открыт.")
        print("1) Войди в Moodle")
        print("2) Открой страницу с решённым тестом")
        print("3) Вернись в терминал и нажми Enter — страница сохранится")
        print("=" * 60)

        page.goto("about:blank")

        while True:
            cmd = input("\n[Enter] — сохранить текущую страницу | [q] — выход: ").strip().lower()
            if cmd == "q":
                break
            try:
                save_current(page)
            except Exception as e:
                print(f"⚠️ Ошибка: {e}")

        browser.close()

if __name__ == "__main__":
    main()