from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.chrome.options import Options
import time

def scrape_court_data(case_type, case_number, filing_year):
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    # Automatically download and use correct ChromeDriver
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    
    # [rest of code remains the same...]


    try:
        # Select State and District
        Select(driver.find_element(By.ID, "sess_state_code")).select_by_visible_text("Haryana")
        time.sleep(1)
        Select(driver.find_element(By.ID, "sess_dist_code")).select_by_visible_text("Faridabad")
        time.sleep(1)

        # Click on "Case Number" tab
        driver.find_element(By.ID, "cino_radio2").click()
        time.sleep(1)

        # Fill in case details
        Select(driver.find_element(By.ID, "case_type")).select_by_value(case_type)
        driver.find_element(By.ID, "case_number").send_keys(case_number)
        driver.find_element(By.ID, "case_year").send_keys(filing_year)

        # Click Submit
        driver.find_element(By.ID, "search_button").click()
        time.sleep(5)

        # Extract details
        result = {
            "parties": "Not found",
            "filing_date": "Not available",
            "next_hearing": "Not available",
            "latest_order_link": "N/A"
        }

        # Try to fetch case details
        try:
            result["parties"] = driver.find_element(By.XPATH, "//td[contains(text(),'Petitioner')]/following-sibling::td").text
            result["filing_date"] = driver.find_element(By.XPATH, "//td[contains(text(),'Filing')]/following-sibling::td").text
            result["next_hearing"] = driver.find_element(By.XPATH, "//td[contains(text(),'Next Hearing')]/following-sibling::td").text
        except Exception as e:
            print("Could not parse some fields:", e)

        # Look for latest PDF order
        try:
            pdf_link = driver.find_element(By.XPATH, "//a[contains(text(),'View')]").get_attribute("href")
            result["latest_order_link"] = pdf_link
        except:
            result["latest_order_link"] = "No order available."

        raw_html = driver.page_source
        driver.quit()
        return result, raw_html

    except Exception as e:
        driver.quit()
        print("Scraping error:", e)
        return {
            "parties": "Error fetching data",
            "filing_date": "-",
            "next_hearing": "-",
            "latest_order_link": "-"
        }, "<html>Error</html>"
