import sys
import time
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from dotenv import load_dotenv
import os

print("LinkedIn Job Application Bot starting...")

load_dotenv()

class LinkedinJobApplyBot:
    def __init__(self, email, password):
        print("Initializing LinkedIn Job Apply Bot...")
        self.email = email
        self.password = password
        print("Setting up Chrome WebDriver...")
        
        options = webdriver.ChromeOptions()
        options.add_argument("--disable-popup-blocking")
        options.add_argument("--disable-notifications")
        
        try:
            # Specify the direct path to chromedriver
            chromedriver_path = "/Users/santiagoterrado/Dev/linkedin/linkedin_bot/chromedriver"
            service = Service(executable_path=chromedriver_path)
            self.driver = webdriver.Chrome(service=service, options=options)
            print("Chrome WebDriver initialized successfully.")
        except Exception as e:
            print(f"Failed to initialize Chrome WebDriver. Error: {str(e)}")
            print("Please make sure you have Google Chrome installed on your system.")
            print("If the problem persists, try updating your browser to the latest version.")
            sys.exit(1)
        
        print("Opening LinkedIn login page...")
        self.driver.get("https://www.linkedin.com/login")
        self.driver.maximize_window()
        time.sleep(5)
        print("LinkedIn login page loaded.")

    def login(self):
        try:
            login_email = self.driver.find_element(By.NAME, 'session_key')
            login_email.clear()
            login_email.send_keys(self.email)
            login_pass = self.driver.find_element(By.NAME, 'session_password')
            login_pass.clear()
            login_pass.send_keys(self.password)
            login_pass.send_keys(Keys.RETURN)
            time.sleep(5)
            print("Logged in successfully.")
        except Exception as e:
            print(f"Failed to log in. Error: {str(e)}")
            sys.exit(1)

    def get_job_search_url(self, keyword, location, start):
        return f'https://www.linkedin.com/jobs/search/?f_AL=true&keywords={keyword}&location={location}&start={start}'

    def get_job_ids(self):
        links = self.driver.find_elements(
            by=By.XPATH, value='//div[@data-job-id]')
        return set([int(link.get_attribute("data-job-id").split(":")[-1]) for link in links])

    def apply_to_job(self, job_id):
        job_page = f'https://www.linkedin.com/jobs/view/{job_id}'
        self.driver.get(job_page)
        time.sleep(5)

        try:
            easy_apply_button = self.find_easy_apply_button()
            if easy_apply_button:
                easy_apply_button.click()
                time.sleep(2)
                if self.fill_application_form():
                    print(f"Successfully applied to job: {job_id}")
                    return True
                else:
                    print(f"Could not apply to job: {job_id}")
            else:
                print(f"Easy Apply button not found for job: {job_id}")
        except Exception as e:
            print(
                f"Error while applying to job: {job_id}. Exception: {str(e)}")
        return False

    def fill_application_form(self):
        max_pages = 5
        page_count = 0

        while page_count < max_pages:
            try:
                next_button = self.driver.find_element_by_css_selector(
                    "button[aria-label='Continue to next step']")
                next_button.click()
                time.sleep(2)
                page_count += 1
            except:
                break

        try:
            review_button = self.driver.find_element_by_css_selector(
                "button[aria-label='Review your application']")
            review_button.click()
            time.sleep(2)
        except:
            print("Review button not found. Submitting application.")
        return self.submit_application()

    def find_easy_apply_button(self):
        buttons = self.driver.find_elements(
            by=By.XPATH, value='//button[contains(@class, "jobs-apply-button")]')
        for button in buttons:
            if "Easy Apply" in button.text:
                return button
        return None

    def submit_application(self):
        try:
            self.driver.find_element_by_css_selector(
                "button[aria-label='Submit application']").click()
            time.sleep(3)
            print("Application submitted successfully!")
            return True
        except:
            print("Could not submit the application.")
            return False

    def apply_to_jobs(self, keywords, location):
        count_application = 0
        count_job = 0
        jobs_per_page = 25

        for keyword in keywords:
            start = 0
            while True:
                url = self.get_job_search_url(keyword, location, start)
                self.driver.get(url)
                time.sleep(10)

                job_ids = self.get_job_ids()
                if not job_ids:
                    break

                for job_id in job_ids:
                    count_job += 1
                    if self.apply_to_job(job_id):
                        count_application += 1
                    print(
                        f"Attempted: {count_job}, Successful: {count_application}")

                start += jobs_per_page
            print(
                f"Category: {keyword}, applied to {count_application} jobs out of {count_job} jobs.")

        print(f"Total jobs tried: {count_job}")
        print(f"Total successful applications: {count_application}")


def run_bot(email, password, keywords, location):
    print("Starting LinkedIn Job Apply Bot...")
    start_time = time.time()

    try:
        bot = LinkedinJobApplyBot(email, password)
        bot.login()
        bot.apply_to_jobs(keywords, location)
    except Exception as e:
        print(f"An error occurred: {str(e)}")
        print("If the problem persists, please check your internet connection and try again.")
    finally:
        if hasattr(bot, 'driver'):
            bot.driver.quit()

    print(f"Bot finished. Total time: {round((time.time() - start_time)/60)} minute(s).")

if __name__ == "__main__":
    email = os.getenv('email')
    password = os.getenv('password')
    print("LinkedIn Job Application Bot")
    # email = input("Enter your LinkedIn email: ")
    # password = input("Enter your LinkedIn password: ")
    keywords = input("Enter job keywords (comma-separated): ")
    location = input("Enter location: ")

    if email and password and keywords and location:
        keywords_list = [k.strip() for k in keywords.split(',')]
        run_bot(email, password, keywords_list, location)
    else:
        print("All fields are required. Exiting.")

    input("Press Enter to exit...")