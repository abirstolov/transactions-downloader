import time
try:
    from playwright.sync_api import sync_playwright
except ImportError as e:
    raise ImportError(
        "The 'playwright' package is not installed. Install it with:\n"
        "  python -m pip install playwright\n"
        "and then run:\n"
        "  python -m playwright install\n"
    ) from e

LOGIN_URL = "https://www.max.co.il/login"
DOWNLOAD_URL = "https://www.max.co.il/api/registered/transactionDetails/getTransactionsAndGraphs"
USERNAME = "fadeviaje@hotmail.com"
PASSWORD = "dSPtp5FU5q"
DEBUG = False

def main():
    print("Getting transactions from max.co.il")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not DEBUG)
        page = browser.new_page()
        
        # Login
        page.goto(LOGIN_URL)
        print("Loaded login page")
        
        page.locator("#login-password-link").click()
        print("Clicked on password login link")
        
        page.wait_for_selector('#user-name', timeout=10000)
        print("#user-name is visible")
        
        page.fill('#user-name', USERNAME)
        page.fill('#password', PASSWORD)
        print("Filled username and password")
        
        login_button = page.locator('#login-password > app-user-login-form > form > div.button-wrapper > button')
        print("Login button text:", login_button.inner_text())
        # page.click('#login-password > app-user-login-form > form > div.button-wrapper > button')
        # page.wait_for_load_state("networkidle")
        if DEBUG:
            input("Press Enter to click the login button and continue...")
        login_button.click()
        # wait for network to be idle after the click (adjust timeout as needed)
        try:
            page.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            # fallback small sleep if networkidle didn't occur
            time.sleep(3)

        # optionally check for a post-login indicator (adjust selector/text to the real app)
        try:
            page.wait_for_selector("#personalAuthenticated", timeout=5000)
            print("Login appears successful (found 'Logout').")
        except Exception:
            print("Could not confirm login. Current URL:", page.url)
        
        # input("Press Enter to click on פירוט חיובים button and continue...")
        # charges_details_button = page.locator("//a[normalize-space(.)='פירוט חיובים']")
        # charges_details_button.click()
        if DEBUG:
            input("Press Enter to attempt to download the json transactions...")
        # Use the already-logged-in page to request the API so cookies/credentials are included.
        try:
            json_data = page.evaluate("(url) => fetch(url, {credentials: 'include'}).then(r => r.json())", DOWNLOAD_URL)
            import json as _json
            with open("transactions.json", "w", encoding="utf-8") as f:
                _json.dump(json_data, f, ensure_ascii=False, indent=2)
            print("Saved transactions.json")
        except Exception as e:
            print("Failed to fetch transactions via page.evaluate():", e)
            # Fallback: try to use the BrowserContext request API (may not be available on older Playwright versions)
            try:
                response = page.context.request.get(DOWNLOAD_URL)
                if response.ok:
                    with open("transactions.json", "wb") as f:
                        f.write(response.body())
                    print("Saved transactions.json via context.request")
                else:
                    print("context.request failed with status", response.status)
            except Exception as e2:
                print("Fallback context.request also failed:", e2)
        
        # download_page.wait_for_load_state("networkidle", timeout=10000)
        # print("Page content (JSON response):")
        # print(download_page.content())
        if DEBUG:
            input("Press Enter to close the browser...")
        browser.close()
    
if __name__ == "__main__":
    main()