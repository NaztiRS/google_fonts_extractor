import json
import re
import requests
from playwright.sync_api import sync_playwright

# List of fonts to search
FONTS_TO_SEARCH = [
    "Open Sans",
    "Roboto",
    "Lato",
    "Montserrat",
    "Poppins",
    "Source Sans Pro",
    "Work Sans",
    "Oswald",
    "PT Sans",
    "Raleway",
    "Rubik",
    "Nunito",
    "Merriweather",
    "Lora",
    "Playfair Display",
    "PT Serif",
    "Libre Baskerville",
    "Crimson Text",
    "Roboto Mono",
    "Inconsolata"
]

def get_font_data(font_names):
    results = []
    
    with sync_playwright() as p:
        # Launch options
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        # Grant clipboard permissions
        context.grant_permissions(['clipboard-read', 'clipboard-write'])
        page = context.new_page()
        
        for font_name in font_names:
            try:
                print(f"Processing: {font_name}")
                page.goto("https://fonts.google.com/", wait_until="domcontentloaded")
                
                # 1. Search for the font
                search_input = page.locator('input[aria-label="Search fonts"]')
                search_input.wait_for(state="visible")
                search_input.fill(font_name)
                search_input.press("Enter")
                
                # 2. Click on the result
                font_url_part = font_name.replace(" ", "+")
                result_selector = f'a[href*="/specimen/{font_url_part}"]'
                
                try:
                    page.wait_for_selector(result_selector, timeout=5000)
                    page.click(result_selector)
                except:
                    print(f"Specific selector not found, trying first result...")
                    page.locator('gf-content-card a').first.click()

                # 3. Click on "Get font"
                get_font_btn = page.locator('button[aria-label="Get font"]')
                get_font_btn.wait_for(state="visible")
                get_font_btn.click()
                
                # 4. Go to "Get embed code"
                embed_link = page.locator('a[href="/selection/embed"]')
                if not embed_link.is_visible():
                    view_selected = page.locator('button[aria-label*="View selected families"]')
                    if view_selected.is_visible():
                        view_selected.click()
                
                embed_link.wait_for(state="visible")
                embed_link.click()
                
                # 5. Wait for embed page and use copy button
                page.wait_for_url("**/selection/embed")
                
                # Copy button
                copy_button = page.locator('button[aria-label="Copy embed code to clipboard"]')
                copy_button.wait_for(state="visible")
                copy_button.click()
                
                # Read from clipboard
                clipboard_content = page.evaluate("navigator.clipboard.readText()")
                
                # Find CSS URL in clipboard content
                css_url = ""
                match = re.search(r'href=[\'"](https://fonts\.googleapis\.com/css2[^"\']+)[\'"]', clipboard_content)
                if match:
                    css_url = match.group(1)
                else:
                    match = re.search(r'https://fonts\.googleapis\.com/css2[^"\']+', clipboard_content)
                    if match:
                        css_url = match.group(0)

                if css_url:
                    css_url = css_url.replace('&amp;', '&')
                    print(f"CSS URL found (clipboard): {css_url}")
                    
                    # Fetch CSS content
                    headers = {
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                    }
                    response = requests.get(css_url, headers=headers)
                    css_content = response.text
                    
                    # Parse
                    font_family_match = re.search(r"font-family:\s*['\"]([^'\"]+)['\"]", css_content)
                    font_family = font_family_match.group(1) if font_family_match else font_name
                    
                    src_match = re.search(r"src:\s*url\((https://[^)]+)\)", css_content)
                    src_url = src_match.group(1) if src_match else ""
                    
                    results.append({
                        "font_family": font_family,
                        "url": src_url
                    })
                else:
                    results.append({"font_family": font_name, "url": "Could not extract URL from clipboard"})

                # Clear selection for the next one
                remove_all = page.locator('button[aria-label="Remove all fonts"]')
                if not remove_all.is_visible():
                    # Try to go back to selection if not visible
                    page.go_back()
                    remove_all = page.locator('button[aria-label="Remove all fonts"]')
                
                if remove_all.is_visible():
                    remove_all.click()
                else:
                    # If still not found, trying to clear cookies/storage or restarting context would be ideal,
                    print("Warning: Could not clear selection.")
                        
            except Exception as e:
                print(f"Error processing {font_name}: {e}")
                results.append({"font_family": font_name, "url": f"Error: {str(e)}"})

        browser.close()
        
    return results

if __name__ == "__main__":
    print(f"Searching fonts: {FONTS_TO_SEARCH}")
    data = get_font_data(FONTS_TO_SEARCH)
    
    output_file = "extracted_fonts.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    
    print(f"Results saved in {output_file}")
    print(json.dumps(data, indent=2))
