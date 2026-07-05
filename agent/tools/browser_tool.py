from pydoc import text

from playwright.sync_api import sync_playwright
import os



class BrowserTool:
    """浏览器工具类，维护单个浏览器实例，支持多步操作"""
    
    def __init__(self):
        self._playwright = None
        self._browser = None
        self._page = None
        self._initialized = False
    
    def _ensure_browser(self):
        """确保浏览器已启动"""
        if not self._initialized:
            self._playwright = sync_playwright().start()
            self._browser = self._playwright.chromium.launch(headless=False)
            self._page = self._browser.new_page()
            self._initialized = True
        return self._page
    
    def goto(self, url: str) -> str:
        """跳转到指定 URL"""
        page = self._ensure_browser()
        page.goto(url, timeout=10000)
        return f"✅ 已跳转到 {url}"
    
    def click(self, selector: str) -> str:
        """点击页面元素"""
        page = self._ensure_browser()
        page.click(selector, timeout=5000)
        return f"✅ 已点击 {selector}"
    
    def fill(self, selector: str, text: str) -> str:
        try:
            page = self._ensure_browser()
            page.wait_for_selector(selector, state="visible", timeout=5000)
            page.click(selector)
            page.fill(selector, text)
            page.keyboard.press("Enter")
            page.wait_for_load_state("networkidle", timeout=10000)
            return f"✅ 已填入 '{text}' 并提交"
        except Exception as e:
            return f"❌ 填表失败: {str(e)}"
    def screenshot(self, path: str = "browser_screenshot.png") -> str:
        """截图当前页面"""
        page = self._ensure_browser()
        page.screenshot(path=path)
        return f"✅ 截图已保存至 {path}"
    
    def extract_text(self, selector: str = None) -> str:
        """提取页面文本"""
        page = self._ensure_browser()
        if selector:
            text = page.text_content(selector)
            return f"✅ 提取文本: {text[:200] if text else '无内容'}"
        else:
            text = page.content()
            return f"✅ 页面内容已提取，长度: {len(text)} 字符"
    
    def close(self) -> str:
        """关闭浏览器"""
        if self._initialized:
            self._browser.close()
            self._playwright.stop()
            self._initialized = False
        return "✅ 浏览器已关闭"
    
    def execute(self, action: str, **kwargs) -> str:
        """统一执行入口：根据 action 名称调用对应方法"""
        method = getattr(self, action, None)
        if method is None:
            return f"❌ 未知操作: {action}"
        return method(**kwargs)


# 全局单例
_browser_tool = None

def browser(action: str, **kwargs) -> str:
    """统一入口：调用浏览器动作"""
    global _browser_tool
    if _browser_tool is None:
        _browser_tool = BrowserTool()
    return _browser_tool.execute(action, **kwargs)