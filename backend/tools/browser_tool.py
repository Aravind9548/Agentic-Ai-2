from playwright.sync_api import sync_playwright, TimeoutError
from playwright_stealth import stealth_sync
import time

def google_search(query, headless=True):
    """
    Performs a Google search using Playwright in headless mode.
    This function is used for the 'search' action.
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page()
        try:
            page.goto("https://www.google.com")
            page.fill("input[name=q]", query)
            page.keyboard.press("Enter")
            page.wait_for_timeout(2000) # Wait for results to load
            results = page.query_selector_all("div.yuRUbf > a")
            out = []
            for r in results[:5]:
                href = r.get_attribute("href")
                title_el = r.query_selector("h3")
                title = title_el.inner_text() if title_el else href
                out.append({"title": title, "url": href})
            browser.close()
            return {"query": query, "results": out}
        except Exception as e:
            browser.close()
            return {"status": "live_error", "message": f"An error occurred during Google search: {e}"}


def add_book_to_cart_amazon(isbn_or_title, user_info, headless=False):
    """
    Connects to the visible browser container and intelligently automates
    adding a book to the cart on Amazon, designed to behave like a human.
    """
    with sync_playwright() as p:
        browser = None
        context = None
        page = None
        try:
            # Connect to the shared, visible browser from our debug setup
            browser = p.chromium.connect_over_cdp("ws://browser:3000")
            
            # Create a new, clean browsing context for this specific task
            context = browser.new_context()
            page = context.new_page()

            # Apply "stealth" settings to the page to avoid bot detection
            stealth_sync(page)

            print(f"Navigating to Amazon to search for: {isbn_or_title}")
            page.goto("https://www.amazon.com", timeout=60000)

            # --- Begin Human-like Interaction Sequence ---

            # 1. Handle potential cookie pop-up
            try:
                cookie_button = page.locator("#sp-cc-accept")
                cookie_button.wait_for(state="visible", timeout=5000)
                cookie_button.click()
                print("Accepted cookie consent.")
            except TimeoutError:
                print("Cookie consent pop-up not found, continuing.")

            # 2. Search for the book using the prompt
            search_box = page.locator("#twotabsearchtextbox")
            search_box.fill(isbn_or_title)
            search_box.press("Enter")
            print(f"Searched for '{isbn_or_title}'.")

            # 3. Click the first search result link
            # This selector is more robust and less likely to change
            first_result_link = page.locator("div[data-component-type='s-search-result'] a.a-link-normal.s-underline-text").first
            first_result_link.wait_for(state="visible", timeout=15000)
            print("Found first search result. Clicking...")
            first_result_link.click()

            # 4. Find and click the 'Add to Cart' button
            page.wait_for_load_state("networkidle", timeout=15000)
            add_to_cart_button = page.locator("#add-to-cart-button")
            add_to_cart_button.wait_for(state="visible", timeout=10000)
            print("Found 'Add to Cart' button. Clicking...")
            add_to_cart_button.click()

            # 5. Confirm the book was added to the cart
            # Amazon may show different confirmations, so we check for multiple possibilities
            confirmation_selector = "#nav-cart-count-container, #attach-added-to-cart-alert-and-image-area"
            page.wait_for_selector(confirmation_selector, timeout=10000)
            print("Successfully added book to cart.")

            # Close the page and context, but leave the main browser running for the next task
            page.close()
            context.close()

            return {"status": "live_success", "action": "add_book_to_cart", "book": isbn_or_title}

        except TimeoutError as e:
            if page: page.screenshot(path="amazon_error.png") # Save a screenshot for debugging
            if context: context.close()
            print(f"A timeout error occurred: {e}")
            return {"status": "live_error", "message": f"A timeout occurred. The page structure of Amazon may have changed."}
        except Exception as e:
            if page: page.screenshot(path="amazon_error.png")
            if context: context.close()
            print(f"An unexpected error occurred: {e}")
            return {"status": "live_error", "message": f"An unexpected error occurred: {e}"}

