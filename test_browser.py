from playwright.sync_api import sync_playwright

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto("https://www.baidu.com")
        page.fill("#kw", "Agent开发")
        page.click("#su")
        page.wait_for_load_state("networkidle")
        title = page.title()
        print("✅ 页面标题:", title)
        browser.close()

if __name__ == "__main__":
    main()