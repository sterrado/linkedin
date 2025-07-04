import sys
import time
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from dotenv import load_dotenv
import os
import json
import csv
from datetime import datetime

print("LinkedIn CIO Search Bot starting...")

load_dotenv()


class LinkedinCIOSearchBot:
    def __init__(self, email, password):
        print("Initializing LinkedIn CIO Search Bot...")
        self.email = email
        self.password = password
        self.cio_data = []
        print("Setting up Chrome WebDriver...")

        options = webdriver.ChromeOptions()
        options.add_argument("--disable-popup-blocking")
        options.add_argument("--disable-notifications")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)

        try:
            # Specify the direct path to chromedriver
            chromedriver_path = (
                "/Users/santiagoterrado/Dev/linkedin/linkedin_bot/chromedriver"
            )
            service = Service(executable_path=chromedriver_path)
            self.driver = webdriver.Chrome(service=service, options=options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            print("Chrome WebDriver initialized successfully.")
        except Exception as e:
            print(f"Failed to initialize Chrome WebDriver. Error: {str(e)}")
            print("Please make sure you have Google Chrome installed on your system.")
            sys.exit(1)

        print("Opening LinkedIn login page...")
        self.driver.get("https://www.linkedin.com/login")
        self.driver.maximize_window()
        time.sleep(5)
        print("LinkedIn login page loaded.")

    def login(self):
        try:
            login_email = self.driver.find_element(By.NAME, "session_key")
            login_email.clear()
            login_email.send_keys(self.email)
            login_pass = self.driver.find_element(By.NAME, "session_password")
            login_pass.clear()
            login_pass.send_keys(self.password)
            login_pass.send_keys(Keys.RETURN)
            time.sleep(5)
            print("Logged in successfully.")
        except Exception as e:
            print(f"Failed to log in. Error: {str(e)}")
            sys.exit(1)

    def get_search_url(self, search_terms, time_filter="past-week"):
        """
        Generate LinkedIn search URL for posts
        time_filter options: past-24h, past-week, past-month
        """
        base_url = "https://www.linkedin.com/search/results/content/"
        search_query = "%20".join(search_terms.split())
        return f"{base_url}?datePosted={time_filter}&keywords={search_query}&origin=FACETED_SEARCH"

    def get_people_search_url(self, title_keywords, location=None):
        """
        Generate LinkedIn people search URL for CIO profiles
        """
        base_url = "https://www.linkedin.com/search/results/people/"
        title_query = "%20".join(title_keywords.split())
        url = f"{base_url}?keywords={title_query}&origin=FACETED_SEARCH"
        if location:
            url += f"&geoUrn={location}"
        return url

    def search_cio_posts(self, search_terms, max_pages=5):
        """
        Search for posts mentioning CIO job changes
        """
        print(f"Searching for posts with terms: {search_terms}")
        
        url = self.get_search_url(search_terms)
        self.driver.get(url)
        time.sleep(5)
        
        posts_found = 0
        
        for page in range(max_pages):
            print(f"Scanning page {page + 1}...")
            
            # Wait for posts to load
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "[data-id]"))
                )
            except:
                print("No posts found on this page")
                break
            
            # Extract posts from current page
            posts = self.extract_posts_from_page()
            posts_found += len(posts)
            
            # Try to scroll to load more or go to next page
            if not self.go_to_next_page():
                break
        
        print(f"Found {posts_found} relevant posts")
        return self.cio_data

    def extract_posts_from_page(self):
        """
        Extract relevant post data from the current page
        """
        posts = []
        
        # TODO: Need to inspect LinkedIn's HTML structure for posts
        # Common selectors to try:
        post_selectors = [
            "[data-id]",  # General post container
            ".feed-shared-update-v2",  # Feed post container
            ".occludable-update"  # Alternative post container
        ]
        
        for selector in post_selectors:
            try:
                post_elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if post_elements:
                    print(f"Found {len(post_elements)} posts using selector: {selector}")
                    break
            except:
                continue
        
        for post_element in post_elements:
            try:
                post_data = self.extract_post_data(post_element)
                if post_data and self.is_cio_related_post(post_data):
                    posts.append(post_data)
                    self.cio_data.append(post_data)
            except Exception as e:
                print(f"Error extracting post data: {str(e)}")
                continue
        
        return posts

    def extract_post_data(self, post_element):
        """
        Extract data from a single post element
        """
        try:
            post_data = {}
            
            # Extract author information
            # TODO: Need actual selectors from LinkedIn HTML
            author_selectors = [
                ".feed-shared-actor__name",
                ".update-components-actor__name",
                "[data-control-name='actor_name']"
            ]
            
            author_name = self.get_text_by_selectors(post_element, author_selectors)
            post_data['author_name'] = author_name
            
            # Extract author profile link
            profile_link_selectors = [
                ".feed-shared-actor__name a",
                ".update-components-actor__name a"
            ]
            
            profile_link = self.get_attribute_by_selectors(post_element, profile_link_selectors, "href")
            post_data['profile_link'] = profile_link
            
            # Extract post content
            content_selectors = [
                ".feed-shared-text",
                ".update-components-text",
                "[data-test-id='main-feed-activity-card'] .break-words"
            ]
            
            content = self.get_text_by_selectors(post_element, content_selectors)
            post_data['content'] = content
            
            # Extract post date
            date_selectors = [
                ".feed-shared-actor__sub-description time",
                ".update-components-actor__sub-description time"
            ]
            
            post_date = self.get_attribute_by_selectors(post_element, date_selectors, "datetime")
            post_data['post_date'] = post_date
            
            # Extract company information if available
            company_selectors = [
                ".feed-shared-actor__sub-description",
                ".update-components-actor__sub-description"
            ]
            
            company_info = self.get_text_by_selectors(post_element, company_selectors)
            post_data['company_info'] = company_info
            
            return post_data
            
        except Exception as e:
            print(f"Error extracting post data: {str(e)}")
            return None

    def get_text_by_selectors(self, parent_element, selectors):
        """Helper method to try multiple selectors and return first match"""
        for selector in selectors:
            try:
                element = parent_element.find_element(By.CSS_SELECTOR, selector)
                return element.text.strip()
            except:
                continue
        return None

    def get_attribute_by_selectors(self, parent_element, selectors, attribute):
        """Helper method to try multiple selectors and return first match attribute"""
        for selector in selectors:
            try:
                element = parent_element.find_element(By.CSS_SELECTOR, selector)
                return element.get_attribute(attribute)
            except:
                continue
        return None

    def is_cio_related_post(self, post_data):
        """
        Check if a post is related to CIO job changes
        """
        if not post_data or not post_data.get('content'):
            return False
        
        content = post_data['content'].lower()
        author_name = post_data.get('author_name', '').lower()
        company_info = post_data.get('company_info', '').lower()
        
        # Keywords that indicate CIO job changes
        cio_keywords = ['cio', 'chief information officer', 'chief technology officer', 'cto']
        job_change_keywords = ['new role', 'joined', 'starting', 'pleased to announce', 'excited to share', 'new position', 'new job', 'thrilled to join']
        
        has_cio_keyword = any(keyword in content or keyword in author_name or keyword in company_info for keyword in cio_keywords)
        has_job_change_keyword = any(keyword in content for keyword in job_change_keywords)
        
        return has_cio_keyword and has_job_change_keyword

    def search_cio_profiles(self, max_pages=3):
        """
        Search for CIO profiles directly
        """
        print("Searching for CIO profiles...")
        
        cio_titles = ["Chief Information Officer", "CIO", "Chief Technology Officer", "CTO"]
        
        for title in cio_titles:
            url = self.get_people_search_url(title)
            self.driver.get(url)
            time.sleep(5)
            
            for page in range(max_pages):
                print(f"Scanning {title} profiles - page {page + 1}...")
                
                # Extract profiles from current page
                profiles = self.extract_profiles_from_page()
                
                # Try to go to next page
                if not self.go_to_next_page():
                    break

    def extract_profiles_from_page(self):
        """
        Extract CIO profile data from search results
        """
        profiles = []
        
        # TODO: Need actual selectors for profile search results
        profile_selectors = [
            ".search-result__wrapper",
            ".entity-result__item"
        ]
        
        for selector in profile_selectors:
            try:
                profile_elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if profile_elements:
                    break
            except:
                continue
        
        for profile_element in profile_elements:
            try:
                profile_data = self.extract_profile_data(profile_element)
                if profile_data:
                    profiles.append(profile_data)
                    # You might want to visit the profile to get more details
                    # self.visit_profile_for_details(profile_data['profile_link'])
            except Exception as e:
                print(f"Error extracting profile data: {str(e)}")
                continue
        
        return profiles

    def extract_profile_data(self, profile_element):
        """
        Extract data from a single profile element
        """
        try:
            profile_data = {}
            
            # Extract name
            name_selectors = [
                ".entity-result__title-text a",
                ".search-result__title-text a"
            ]
            
            name = self.get_text_by_selectors(profile_element, name_selectors)
            profile_data['name'] = name
            
            # Extract profile link
            link = self.get_attribute_by_selectors(profile_element, name_selectors, "href")
            profile_data['profile_link'] = link
            
            # Extract current position
            position_selectors = [
                ".entity-result__primary-subtitle",
                ".search-result__primary-subtitle"
            ]
            
            position = self.get_text_by_selectors(profile_element, position_selectors)
            profile_data['position'] = position
            
            # Extract company
            company_selectors = [
                ".entity-result__secondary-subtitle",
                ".search-result__secondary-subtitle"
            ]
            
            company = self.get_text_by_selectors(profile_element, company_selectors)
            profile_data['company'] = company
            
            return profile_data
            
        except Exception as e:
            print(f"Error extracting profile data: {str(e)}")
            return None

    def go_to_next_page(self):
        """
        Try to navigate to the next page of results
        """
        try:
            # Try to find and click next button
            next_button_selectors = [
                "button[aria-label='Next']",
                ".artdeco-pagination__button--next",
                "button:contains('Next')"
            ]
            
            for selector in next_button_selectors:
                try:
                    next_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if next_button.is_enabled():
                        next_button.click()
                        time.sleep(3)
                        return True
                except:
                    continue
            
            # If no next button, try scrolling to load more
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(3)
            return False
            
        except Exception as e:
            print(f"Error navigating to next page: {str(e)}")
            return False

    def save_data_to_csv(self, filename=None):
        """
        Save collected CIO data to CSV file
        """
        if not filename:
            filename = f"cio_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        if not self.cio_data:
            print("No data to save")
            return
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['author_name', 'profile_link', 'content', 'post_date', 'company_info']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for data in self.cio_data:
                    writer.writerow(data)
            
            print(f"Data saved to {filename}")
            
        except Exception as e:
            print(f"Error saving data to CSV: {str(e)}")

    def save_data_to_json(self, filename=None):
        """
        Save collected CIO data to JSON file
        """
        if not filename:
            filename = f"cio_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as jsonfile:
                json.dump(self.cio_data, jsonfile, indent=2, ensure_ascii=False)
            
            print(f"Data saved to {filename}")
            
        except Exception as e:
            print(f"Error saving data to JSON: {str(e)}")


def run_cio_search_bot(email, password, search_terms, max_pages=5):
    print("Starting LinkedIn CIO Search Bot...")
    start_time = time.time()
    bot = None

    try:
        bot = LinkedinCIOSearchBot(email, password)
        bot.login()
        
        # Search for CIO-related posts
        bot.search_cio_posts(search_terms, max_pages)
        
        # Optionally search for CIO profiles
        # bot.search_cio_profiles(max_pages=3)
        
        # Save the collected data
        bot.save_data_to_csv()
        bot.save_data_to_json()
        
        print(f"Search completed. Found {len(bot.cio_data)} relevant posts/profiles.")
        
    except Exception as e:
        print(f"An error occurred: {str(e)}")
    finally:
        if bot is not None and hasattr(bot, "driver"):
            bot.driver.quit()

    print(f"Bot finished. Total time: {round((time.time() - start_time)/60)} minute(s).")


if __name__ == "__main__":
    email = os.getenv("email")
    password = os.getenv("password")
    
    print("LinkedIn CIO Search Bot")
    
    # Default search terms for CIO job changes
    default_search_terms = "CIO new role joined Chief Information Officer new position"
    
    search_terms = input(f"Enter search terms (or press Enter for default: '{default_search_terms}'): ").strip()
    if not search_terms:
        search_terms = default_search_terms
    
    max_pages = input("Enter maximum pages to search (default: 5): ").strip()
    max_pages = int(max_pages) if max_pages.isdigit() else 5

    if email and password:
        run_cio_search_bot(email, password, search_terms, max_pages)
    else:
        print("Email and password are required. Please set them in your .env file.")
        print("Exiting.")

    input("Press Enter to exit...")