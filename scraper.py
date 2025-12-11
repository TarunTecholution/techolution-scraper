
import asyncio
import pandas as pd
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError
from bs4 import BeautifulSoup
import logging
import argparse
import time

# Configure logging with timestamp, log level, and message format
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Module-level constants for configuration
TARGET_URL = "http://example.com/jobs"
OUTPUT_FILE = "techolution_jobs.csv"
RETRY_ATTEMPTS = 3
HEADLESS_MODE = True


async def fetch_page_content(url, headless):
    """
    Fetch page content using Playwright with retry logic.
    
    Args:
        url (str): The URL to fetch
        headless (bool): Whether to run browser in headless mode
        
    Returns:
        str: HTML content of the page, or empty string if fetch fails
    """
    logging.info(f"Launching browser in {'headless' if headless else 'headed'} mode")
    
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=headless)
        page = await browser.new_page()
        
        for attempt in range(1, RETRY_ATTEMPTS + 1):
            try:
                logging.info(f"Navigation attempt {attempt} of {RETRY_ATTEMPTS}")
                
                # Navigate to the URL with network idle wait condition
                await page.goto(url, wait_until="networkidle", timeout=60000)
                
                # Wait for job listings to load
                await page.wait_for_selector(".job-listing", timeout=30000)
                
                logging.info("Page loaded successfully")
                
                # Fetch and return the page content
                html_content = await page.content()
                await browser.close()
                return html_content
                
            except PlaywrightTimeoutError:
                logging.warning(f"Timeout on attempt {attempt}. Retrying...")
                continue
            except Exception as exception:
                logging.error(f"Error on attempt {attempt}: {str(exception)}. Retrying...")
                continue
        
        # All retries failed
        await browser.close()
        logging.error(f"Failed to fetch content after {RETRY_ATTEMPTS} attempts")
        return ""


def parse_job_data(html_content):
    """
    Parse job data from HTML content using BeautifulSoup.
    
    Args:
        html_content (str): HTML content to parse
        
    Returns:
        list: List of dictionaries containing job information
    """
    if not html_content:
        logging.error("HTML content is empty")
        return []
    
    soup = BeautifulSoup(html_content, "html.parser")
    jobs_list = []
    
    # Find all job posting elements
    job_postings = soup.find_all("div", class_="job-listing")
    logging.info(f"Found {len(job_postings)} job postings")
    
    for job_posting in job_postings:
        try:
            # Extract job information with fallback to "N/A"
            category_element = job_posting.find("div", class_="job-category")
            category = category_element.get_text(strip=True) if category_element else "N/A"
            
            position_element = job_posting.find("h2", class_="job-title")
            position = position_element.get_text(strip=True) if position_element else "N/A"
            
            job_type_element = job_posting.find("div", class_="job-type")
            job_type = job_type_element.get_text(strip=True) if job_type_element else "N/A"
            
            location_element = job_posting.find("div", class_="job-location")
            location = location_element.get_text(strip=True) if location_element else "N/A"
            
            experience_element = job_posting.find("div", class_="job-experience")
            experience = experience_element.get_text(strip=True) if experience_element else "N/A"
            
            post_date_element = job_posting.find("div", class_="job-date")
            post_date = post_date_element.get_text(strip=True) if post_date_element else "N/A"
            
            # Create job dictionary with standardized keys
            job_data = {
                "category": category,
                "position": position,
                "type": job_type,
                "location": location,
                "experience level": experience,
                "posting date": post_date
            }
            
            jobs_list.append(job_data)
            
        except Exception as exception:
            logging.warning(f"Error extracting job data: {str(exception)}. Continuing...")
            continue
    
    return jobs_list


def save_to_csv(data, filename):
    """
    Save job data to CSV file using pandas.
    
    Args:
        data (list): List of job dictionaries
        filename (str): Output CSV filename
    """
    if not data:
        logging.warning("No data to save. CSV file not created.")
        return
    
    try:
        # Create DataFrame from data list
        dataframe = pd.DataFrame(data)
        
        # Write to CSV file
        dataframe.to_csv(filename, index=False, encoding='utf-8')
        logging.info(f"Successfully saved {len(data)} jobs to {filename}")
        
    except Exception as exception:
        logging.error(f"Error saving to CSV: {str(exception)}")


async def main(url, headless):
    """
    Main async function to orchestrate the scraping process.
    
    Args:
        url (str): The URL to scrape
        headless (bool): Whether to run browser in headless mode
    """
    start_time = time.time()
    logging.info("Starting job scraping process")
    
    # Fetch page content
    html = await fetch_page_content(url, headless)
    
    # Parse and save data if content was fetched successfully
    if html:
        jobs = parse_job_data(html)
        save_to_csv(jobs, OUTPUT_FILE)
    
    # Calculate and log execution time
    end_time = time.time()
    elapsed_time = end_time - start_time
    logging.info(f"Scraping process completed in {elapsed_time:.2f} seconds")


if __name__ == "__main__":
    # Create command-line argument parser
    parser = argparse.ArgumentParser(
        description="Scrape job postings from a dynamic website."
    )
    
    # Add URL argument with default value
    parser.add_argument(
        "--url",
        type=str,
        default=TARGET_URL,
        help="URL of the job listing page to scrape"
    )
    
    # Add headed mode flag for debugging
    parser.add_argument(
        "--headed",
        action="store_true",
        help="Run browser in headed mode for debugging (default is headless)"
    )
    
    # Parse command-line arguments
    args = parser.parse_args()
    
    # Set headless mode (opposite of headed flag)
    is_headless = not args.headed
    
    # Execute the main async function
    asyncio.run(main(url=args.url, headless=is_headless))

import asyncio
import pandas as pd
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError
from bs4 import BeautifulSoup
import logging
import argparse
import time

# Configure logging with timestamp, log level, and message format
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Module-level constants for configuration
TARGET_URL = "http://example.com/jobs"
OUTPUT_FILE = "techolution_jobs.csv"
RETRY_ATTEMPTS = 3
HEADLESS_MODE = True


async def fetch_page_content(url, headless):
    """
    Fetch page content using Playwright with retry logic.
    
    Args:
        url (str): The URL to fetch
        headless (bool): Whether to run browser in headless mode
        
    Returns:
        str: HTML content of the page, or empty string if fetch fails
    """
    logging.info(f"Launching browser in {'headless' if headless else 'headed'} mode")
    
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=headless)
        page = await browser.new_page()
        
        for attempt in range(1, RETRY_ATTEMPTS + 1):
            try:
                logging.info(f"Navigation attempt {attempt} of {RETRY_ATTEMPTS}")
                
                # Navigate to the URL with network idle wait condition
                await page.goto(url, wait_until="networkidle", timeout=60000)
                
                # Wait for job listings to load
                await page.wait_for_selector(".job-listing", timeout=30000)
                
                logging.info("Page loaded successfully")
                
                # Fetch and return the page content
                html_content = await page.content()
                await browser.close()
                return html_content
                
            except PlaywrightTimeoutError:
                logging.warning(f"Timeout on attempt {attempt}. Retrying...")
                continue
            except Exception as exception:
                logging.error(f"Error on attempt {attempt}: {str(exception)}. Retrying...")
                continue
        
        # All retries failed
        await browser.close()
        logging.error(f"Failed to fetch content after {RETRY_ATTEMPTS} attempts")
        return ""


def parse_job_data(html_content):
    """
    Parse job data from HTML content using BeautifulSoup.
    
    Args:
        html_content (str): HTML content to parse
        
    Returns:
        list: List of dictionaries containing job information
    """
    if not html_content:
        logging.error("HTML content is empty")
        return []
    
    soup = BeautifulSoup(html_content, "html.parser")
    jobs_list = []
    
    # Find all job posting elements
    job_postings = soup.find_all("div", class_="job-listing")
    logging.info(f"Found {len(job_postings)} job postings")
    
    for job_posting in job_postings:
        try:
            # Extract job information with fallback to "N/A"
            category_element = job_posting.find("div", class_="job-category")
            category = category_element.get_text(strip=True) if category_element else "N/A"
            
            position_element = job_posting.find("h2", class_="job-title")
            position = position_element.get_text(strip=True) if position_element else "N/A"
            
            job_type_element = job_posting.find("div", class_="job-type")
            job_type = job_type_element.get_text(strip=True) if job_type_element else "N/A"
            
            location_element = job_posting.find("div", class_="job-location")
            location = location_element.get_text(strip=True) if location_element else "N/A"
            
            experience_element = job_posting.find("div", class_="job-experience")
            experience = experience_element.get_text(strip=True) if experience_element else "N/A"
            
            post_date_element = job_posting.find("div", class_="job-date")
            post_date = post_date_element.get_text(strip=True) if post_date_element else "N/A"
            
            # Create job dictionary with standardized keys
            job_data = {
                "category": category,
                "position": position,
                "type": job_type,
                "location": location,
                "experience level": experience,
                "posting date": post_date
            }
            
            jobs_list.append(job_data)
            
        except Exception as exception:
            logging.warning(f"Error extracting job data: {str(exception)}. Continuing...")
            continue
    
    return jobs_list


def save_to_csv(data, filename):
    """
    Save job data to CSV file using pandas.
    
    Args:
        data (list): List of job dictionaries
        filename (str): Output CSV filename
    """
    if not data:
        logging.warning("No data to save. CSV file not created.")
        return
    
    try:
        # Create DataFrame from data list
        dataframe = pd.DataFrame(data)
        
        # Write to CSV file
        dataframe.to_csv(filename, index=False, encoding='utf-8')
        logging.info(f"Successfully saved {len(data)} jobs to {filename}")
        
    except Exception as exception:
        logging.error(f"Error saving to CSV: {str(exception)}")


async def main(url, headless):
    """
    Main async function to orchestrate the scraping process.
    
    Args:
        url (str): The URL to scrape
        headless (bool): Whether to run browser in headless mode
    """
    start_time = time.time()
    logging.info("Starting job scraping process")
    
    # Fetch page content
    html = await fetch_page_content(url, headless)
    
    # Parse and save data if content was fetched successfully
    if html:
        jobs = parse_job_data(html)
        save_to_csv(jobs, OUTPUT_FILE)
    
    # Calculate and log execution time
    end_time = time.time()
    elapsed_time = end_time - start_time
    logging.info(f"Scraping process completed in {elapsed_time:.2f} seconds")


if __name__ == "__main__":
    # Create command-line argument parser
    parser = argparse.ArgumentParser(
        description="Scrape job postings from a dynamic website."
    )
    
    # Add URL argument with default value
    parser.add_argument(
        "--url",
        type=str,
        default=TARGET_URL,
        help="URL of the job listing page to scrape"
    )
    
    # Add headed mode flag for debugging
    parser.add_argument(
        "--headed",
        action="store_true",
        help="Run browser in headed mode for debugging (default is headless)"
    )
    
    # Parse command-line arguments
    args = parser.parse_args()
    
    # Set headless mode (opposite of headed flag)
    is_headless = not args.headed
    
    # Execute the main async function
    asyncio.run(main(url=args.url, headless=is_headless))