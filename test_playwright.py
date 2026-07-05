from playwright.sync_api import sync_playwright
import time

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        
        # 1. 打开百度
        page.goto("https://www.baidu.com")
        time.sleep(2)  # 等待页面加载
        
        # 2. 点击页面空白处关闭弹窗
        try:
            page.click("body", timeout=2000)
        except:
            pass
        
        # 3. 直接输入关键词并按回车
        page.keyboard.type("Agent开发")
        page.keyboard.press("Enter")
        
        # 4. 等待搜索结果加载
        page.wait_for_load_state("networkidle", timeout=10000)
        time.sleep(2)
        
        # 5. 获取标题
        title = page.title()
        print("✅ 页面标题:", title)
        
        # 6. 截图保存（可选）
        page.screenshot(path="baidu_result.png")
        print("✅ 截图已保存: baidu_result.png")
        
        browser.close()

if __name__ == "__main__":
    main()