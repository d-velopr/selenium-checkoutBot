from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import Select
from selenium.webdriver.common.keys import Keys
import time
import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

CONFIG = {
    'email': os.getenv('EMAIL'),
    'full_name': os.getenv('FULL_NAME'),
    'address': os.getenv('ADDRESS'),
    'city': os.getenv('CITY'),
    'state': os.getenv('STATE'),
    'zip_code': os.getenv('ZIP_CODE'),
    'country': os.getenv('COUNTRY'),
    'phone': os.getenv('PHONE'),
    'card_number': os.getenv('CARD_NUMBER'),
    'card_expiry': os.getenv('CARD_EXPIRY'), 
    'card_cvc': os.getenv('CARD_CVC')
}

required_vars = ['EMAIL', 'FULL_NAME', 'ADDRESS', 'CITY', 'STATE', 'ZIP_CODE', 'CARD_NUMBER', 'CARD_EXPIRY', 'CARD_CVC']
missing_vars = [var for var in required_vars if not os.getenv(var)]

if missing_vars:
    raise Exception(f"Missing required environment variables: {missing_vars}")

browser = webdriver.Firefox()
browser.get("https://d-velopr.github.io/Slattson/")
time.sleep(3)

# Begin Automation Flow
try:
    wait = WebDriverWait(browser, 10)
    
    # Find the product card by the title
    product_title = wait.until(
        EC.presence_of_element_located((By.XPATH, "//h6[contains(text(), 'Packs Full Hoodie | Grey')]"))
    )
    print("✅ Product found after waiting!")
    print(f"Product text: {product_title.text}")
    
    # Find the product card container
    product_card = product_title.find_element(By.XPATH, "./ancestor::div[contains(@class, 'product')]")
    print("✅ Product card found")
    
    # Scroll into view first
    browser.execute_script("arguments[0].scrollIntoView(true);", product_card)
    time.sleep(1)
    
    # Hover over product to reveal overlay
    actions = ActionChains(browser)
    actions.move_to_element(product_card).perform()
    print("✅ Hover performed")
    time.sleep(2)

    try:
        product_link = product_card.find_element(By.XPATH, ".//a[contains(@href, 'inStock-pages/stock3.html')]")
        print("✅ Found product detail link, clicking...")
        product_link.click()
        print("✅ Navigated to product detail page")
        
        # Wait for page to load and look for add to cart button
        time.sleep(3)
        
        try:
            stripe_link = wait.until(EC.element_to_be_clickable((By.ID, "purchaseBtn")))
            print("✅ Found checkout link via stripe, clicking...")
            stripe_link.click()
            print("✅ Navigated to stripe checkout page")
            time.sleep(3)
            
            # === STRIPE CHECKOUT FORM FILLING ===
            try:
                print("🔄 Filling out checkout form...")
                
                # Wait for Stripe form to load completely
                wait.until(EC.presence_of_element_located((By.ID, "email")))
                time.sleep(3)
                
                # 1. Fill Email
                email_field = wait.until(EC.element_to_be_clickable((By.ID, "email")))
                email_field.clear()
                email_field.send_keys(CONFIG['email'])
                print("✅ Email filled")
                
                # 2. Fill Full Name (Contact Details)
                name_field = wait.until(EC.element_to_be_clickable((By.ID, "individualName")))
                name_field.clear()
                name_field.send_keys(CONFIG['full_name'])
                print("✅ Full name filled")
                
                # 3. Fill Shipping Name
                shipping_name_field = wait.until(EC.element_to_be_clickable((By.ID, "shippingName")))
                shipping_name_field.clear()
                shipping_name_field.send_keys(CONFIG['full_name'])
                print("✅ Shipping name filled")
                
                # 4. Select Country as US (to ensure US fields and currency)
                try:
                    country_dropdown = wait.until(EC.element_to_be_clickable((By.ID, "shippingCountry")))
                    select_country = Select(country_dropdown)
                    select_country.select_by_value("US")
                    print("✅ Country selected as US")
                    time.sleep(2)  # Wait for fields to update
                except:
                    print("ℹ️ Country field not found or already US")
                
                # 5. Fill Address
                address_field = wait.until(EC.element_to_be_clickable((By.ID, "shippingAddressLine1")))
                address_field.clear()
                address_field.send_keys(CONFIG['address'])
                print("✅ Address filled")
                time.sleep(3)
                address_field.send_keys(Keys.ENTER)
                
                # 6. Fill City
                try:
                    city_field = wait.until(EC.element_to_be_clickable((By.ID, "shippingLocality")))
                    city_field.clear()
                    city_field.send_keys(CONFIG['city'])
                    print("✅ City filled")
                except:
                    print("ℹ️ City field not visible or not required")
                
                # 7. Select State
                try:
                    state_dropdown = wait.until(EC.element_to_be_clickable((By.ID, "shippingAdministrativeArea")))
                    select_state = Select(state_dropdown)
                    select_state.select_by_visible_text(CONFIG['state'])
                    print("✅ State selected")
                except:
                    print("ℹ️ State field not visible or not required")
                
                # 8. Fill ZIP Code
                try:
                    zip_field = wait.until(EC.element_to_be_clickable((By.ID, "shippingPostalCode")))
                    zip_field.clear()
                    zip_field.send_keys(CONFIG['zip_code'])
                    print("✅ ZIP code filled")
                except:
                    print("ℹ️ ZIP field not visible or not required")
                # 9. Fill Phone Number
                try:
                    phone_field = wait.until(EC.element_to_be_clickable((By.ID, "phoneNumber")))
                    phone_field.clear()
                    phone_field.send_keys(CONFIG['phone'])
                    print("✅ Phone number filled")
                except:
                    print("ℹ️ Phone field not visible or not required")
                
                # 10. Dynamic Payment Method Selection
                try:
                    print("🔄 Checking payment method selection...")
                    
                    # Look for the card payment section using more reliable selectors
                    card_selectors = [
                        "div[data-testid='card-accordion-item']",
                        ".card-accordion-item",
                        "//div[contains(@class, 'card-accordion-item')]"
                    ]
                    
                    card_section = None
                    for selector in card_selectors:
                        try:
                            if selector.startswith("//"):
                                card_section = browser.find_element(By.XPATH, selector)
                            else:
                                card_section = browser.find_element(By.CSS_SELECTOR, selector)
                            break
                        except:
                            continue
                        
                    if card_section:
                        # Check if it's already selected (look for selected class)
                        if "selected" in card_section.get_attribute("class"):
                            print("✅ Card payment is already selected by default")
                        else:
                            print("🔄 Selecting card payment method...")
                            
                            # Try clicking the actual clickable button/header
                            try:
                                # First try the button with data-testid
                                accordion_button = card_section.find_element(By.CSS_SELECTOR, "[data-testid='card-accordion-item-button']")
                                browser.execute_script("arguments[0].click();", accordion_button)
                                print("✅ Clicked card accordion button")
                            except Exception as button_error:
                                print(f"❌ Button click failed: {button_error}")
                                
                                # Fallback: click the header or title area
                                try:
                                    header = card_section.find_element(By.CSS_SELECTOR, ".AccordionItemHeader")
                                    browser.execute_script("arguments[0].click();", header)
                                    print("✅ Clicked card header as fallback")
                                except Exception as header_error:
                                    print(f"❌ Header click failed: {header_error}")
                                    
                                    # Ultimate fallback: click anywhere in the card section
                                    browser.execute_script("arguments[0].click();", card_section)
                                    print("✅ Clicked entire card section as last resort")
                        
                        # Wait for card form to expand/animate
                        time.sleep(2)
                        
                        # === FILLING CARD INFORMATION ===
                        print("🔄 Filling card information...")
                        
                        # 1. Fill Card Number
                        card_number_field = wait.until(EC.element_to_be_clickable((By.ID, "cardNumber")))
                        card_number_field.clear()
                        # Type slowly like a human
                        for char in CONFIG['card_number']:
                            card_number_field.send_keys(char)
                            time.sleep(0.05)
                        print("✅ Card number filled")
                        time.sleep(1)
                        
                        # 2. Fill Expiration Date (MM / YY)
                        expiry_field = wait.until(EC.element_to_be_clickable((By.ID, "cardExpiry")))
                        expiry_field.clear()
                        for char in CONFIG['card_expiry']:
                            expiry_field.send_keys(char)
                            time.sleep(0.05)
                        print("✅ Expiry date filled")
                        time.sleep(1)
                        
                        # 3. Fill CVC
                        cvc_field = wait.until(EC.element_to_be_clickable((By.ID, "cardCvc")))
                        cvc_field.clear()
                        for char in CONFIG['card_cvc']:
                            cvc_field.send_keys(char)
                            time.sleep(0.05)
                        print("✅ CVC filled")
                        time.sleep(2)
                        
                        # Optional: Verify the billing info checkbox is checked (it should be by default)
                        try:
                            billing_checkbox = browser.find_element(By.ID, "cardUseShippingAsBilling")
                            if billing_checkbox.is_selected():
                                print("✅ Billing info same as shipping is checked")
                            else:
                                billing_checkbox.click()
                                print("✅ Billing info checkbox checked")
                        except:
                            print("ℹ️ Billing checkbox not found or not checked")
                    
                    else:
                        print("❌ Could not find card payment section")
                        # Try direct approach if section not found
                        print("🔄 Trying direct card field access...")
                        
                        # Directly fill card fields if section detection failed
                        card_number_field = wait.until(EC.element_to_be_clickable((By.ID, "cardNumber")))
                        card_number_field.clear()
                        for char in CONFIG['card_number']:
                            card_number_field.send_keys(char)
                            time.sleep(0.05)
                        print("✅ Card number filled")
                        
                        expiry_field = wait.until(EC.element_to_be_clickable((By.ID, "cardExpiry")))
                        expiry_field.clear()
                        for char in CONFIG['card_expiry']:
                            expiry_field.send_keys(char)
                            time.sleep(0.05)
                        print("✅ Expiry date filled")
                        
                        cvc_field = wait.until(EC.element_to_be_clickable((By.ID, "cardCvc")))
                        cvc_field.clear()
                        for char in CONFIG['card_cvc']:
                            cvc_field.send_keys(char)
                            time.sleep(0.05)
                        print("✅ CVC filled")
                
                except Exception as e:
                    print(f"❌ Card selection/filling failed: {e}")
                    import traceback
                    traceback.print_exc()
                
                time.sleep(3)
                # 11. Click Pay Button
                pay_button_selectors = [
                    "button[type='submit']",
                    "button[type='submit']:not([disabled])",
                    "//button[contains(text(), 'Pay')]",
                    "//button[contains(text(), 'Submit')]",
                    "//button[contains(text(), 'Purchase')]"
                ]
                
                pay_button = None
                for selector in pay_button_selectors:
                    try:
                        if selector.startswith("//"):
                            pay_button = browser.find_element(By.XPATH, selector)
                        else:
                            pay_button = browser.find_element(By.CSS_SELECTOR, selector)
                        
                        if pay_button.is_enabled() and pay_button.is_displayed():
                            break
                    except:
                        continue
                
                if pay_button:
                    # Scroll to button first
                    browser.execute_script("arguments[0].scrollIntoView(true);", pay_button)
                    time.sleep(1)
                    pay_button.click()
                    print("✅ Pay button clicked!")
                    print("🎉 Checkout process completed!")
                else:
                    print("❌ Could not find enabled pay button")
                
            except Exception as form_error:
                print(f"❌ Error filling form: {form_error}")
                import traceback
                traceback.print_exc()
                
        except Exception as e:
            print(f"❌ Stripe link 404: {e}")
    except Exception as link_error:
        print(f"❌ Could not click product link: {link_error}")
except Exception as e:
    print(f"❌ Main error: {e}")
    import traceback
    traceback.print_exc()

# 12. Keep browser open for a bit to see result
print("Waiting 10 seconds before closing...")
time.sleep(10)
browser.quit()