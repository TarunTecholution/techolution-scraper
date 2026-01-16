import sys
import logging
import csv
import os
from PyQt4.QtGui import QApplication
from PyQt4.QtCore import QUrl
from PyQt4.QtWebKit import QWebPage
from bs4 import BeautifulSoup

# Configure logging with timestamp, log level, and message format
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Module-level logger instance
logger = logging.getLogger(__name__)

# Module-level constants for configuration
TARGET_URL = "https://techolution.app.param.ai/jobs/"
OUTPUT_FILE = "techolution_jobs_pyqt.csv"


def parse_html(html_content):
    """
    Parse job data from HTML content using BeautifulSoup.
    
    Args:
        html_content (str): HTML content to parse
        
    Returns:
        list: List of dictionaries containing job information with keys:
              category, position, type, location, experience level, posting date
    """
    if not html_content:
        logger.error("HTML content is empty")
        return []
    
    try:
        soup = BeautifulSoup(html_content, 'lxml')
        jobs_list = []
        
        # Find all job posting elements
        job_postings = soup.find_all('div', class_='ui segments')
        logger.info(f"Found {len(job_postings)} job postings")
        
        for job_posting in job_postings:
            try:
                # Extract category
                category_element = job_posting.find('h2')
                category = category_element.get_text(strip=True) if category_element else "N/A"
                
                # Extract position
                position_elements = job_posting.find_all('h3')
                position = position_elements[0].get_text(strip=True) if position_elements else "N/A"
                
                # Extract job type, location, and experience from paragraph
                opening_types_element = job_posting.find('p')
                job_type = "N/A"
                location = "N/A"
                experience = "N/A"
                
                if opening_types_element:
                    opening_types = opening_types_element.get_text().split('·')
                    if len(opening_types) > 0:
                        job_type = opening_types[0].replace('\n', '').strip()
                    if len(opening_types) > 1:
                        location = opening_types[1].replace('\n', '').strip()
                    if len(opening_types) > 2:
                        experience = opening_types[2].replace('\n', '').strip()
                
                # Extract posting date
                date_element = job_posting.find('div', class_='four wide right aligned computer tablet only column')
                posting_date = date_element.get_text(strip=True) if date_element else "N/A"
                
                # Create job dictionary with standardized keys
                job_data = {
                    "category": category,
                    "position": position,
                    "type": job_type,
                    "location": location,
                    "experience level": experience,
                    "posting date": posting_date
                }
                
                jobs_list.append(job_data)
                
            except Exception as exception:
                logger.warning(f"Error extracting job data: {str(exception)}. Continuing...")
                continue
        
        return jobs_list
        
    except Exception as exception:
        logger.error(f"Error parsing HTML: {str(exception)}")
        return []


def save_to_csv(data, filename):
    """
    Save job data to CSV file using csv.DictWriter.
    
    Args:
        data (list): List of job dictionaries
        filename (str): Output CSV filename
    """
    if not data:
        logger.warning("No data to save. CSV file not created.")
        return
    
    try:
        # Define CSV column order
        fieldnames = ['category', 'position', 'type', 'location', 'experience level', 'posting date']
        
        # Write to CSV file using DictWriter
        with open(filename, 'w', newline='', encoding='utf-8') as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
        
        logger.info(f"Successfully saved {len(data)} jobs to {filename}")
        
    except IOError as io_error:
        logger.error(f"File I/O error while saving to CSV: {str(io_error)}")
    except Exception as exception:
        logger.error(f"Error saving to CSV: {str(exception)}")


class Client(QWebPage):
    """
    PyQt4 QWebPage client for loading and rendering web pages.
    Implements resource blocking to improve performance.
    """
    
    def __init__(self, url):
        """
        Initialize the Client with a URL to load.
        
        Args:
            url (str): The URL to load
        """
        self.app = QApplication(sys.argv)
        QWebPage.__init__(self)
        
        # Set network access manager to enable resource blocking
        self.loadFinished.connect(self.on_page_load)
        
        logger.info(f"Loading URL: {url}")
        self.mainFrame().load(QUrl(url))
        self.app.exec_()
    
    def acceptNavigationRequest(self, frame, request, navigation_type):
        """
        Override acceptNavigationRequest to block unnecessary resources.
        
        Args:
            frame: The frame making the request
            request: The network request
            navigation_type: The type of navigation
            
        Returns:
            bool: True to allow the request, False to block it
        """
        url = request.url().toString()
        
        # Get the MIME type of the resource
        mime_type = request.attribute(request.ContentTypeAttribute)
        
        # Block images, stylesheets, and fonts
        if mime_type:
            if mime_type.startswith('image/'):
                logger.debug(f"Blocked image resource: {url}")
                return False
            elif mime_type == 'text/css':
                logger.debug(f"Blocked stylesheet resource: {url}")
                return False
            elif mime_type.startswith('font/'):
                logger.debug(f"Blocked font resource: {url}")
                return False
        
        # Allow HTML and JavaScript resources
        return True
    
    def on_page_load(self):
        """
        Callback function when page finishes loading.
        Quits the application after page load is complete.
        """
        logger.info("Page loaded successfully")
        self.app.quit()


def main():
    """
    Main function to orchestrate the scraping process.
    """
    try:
        logger.info("Starting job scraping process with PyQt4")
        
        # Load page using PyQt4 Client
        client_response = Client(TARGET_URL)
        
        # Get HTML source from loaded page
        source = client_response.mainFrame().toHtml()
        logger.info("HTML source retrieved from page")
        
        # Parse HTML to extract job data
        jobs = parse_html(source)
        
        # Save data to CSV file
        if jobs:
            save_to_csv(jobs, OUTPUT_FILE)
            logger.info("Scraping process completed successfully")
        else:
            logger.warning("No job data extracted from page")
        
    except Exception as exception:
        logger.error(f"Critical error during scraping process: {str(exception)}")
        raise


if __name__ == "__main__":
    main()