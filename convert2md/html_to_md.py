import requests
from bs4 import BeautifulSoup
import html2text
import re
import os
from urllib.parse import urlparse
import argparse

class HTMLToMarkdownConverter:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
    def download_html(self, url):
        """Download HTML content from URL"""
        print(f">>> Downloading from: {url}")
        try:
            response = self.session.get(url)
            response.raise_for_status()
            print(">>> Download successful")
            return response.text
        except Exception as e:
            print(f">>> Download failed: {e}")
            return None
    
    def clean_html(self, html_content, guidelines=None):
        """Clean HTML based on guidelines"""
        print(">>> Cleaning HTML...")
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Remove obviously unwanted elements
        unwanted_tags = ['script', 'style', 'nav', 'footer', 'header', 'aside', 'meta']
        for tag in unwanted_tags:
            for element in soup.find_all(tag):
                element.decompose()
        
        # Remove elements with common unwanted classes/ids
        unwanted_selectors = [
            '.advertisement', '.ad', '.sidebar', '.menu', '.navigation',
            '.social', '.share', '.comments', '.popup', '.modal',
            '#ad', '#sidebar', '#menu', '#navigation'
        ]
        
        for selector in unwanted_selectors:
            for element in soup.select(selector):
                element.decompose()
        
        # Apply user guidelines if provided
        if guidelines:
            soup = self._apply_guidelines(soup, guidelines)
        
        print(">>> HTML cleaned")
        return str(soup)
    
    def _apply_guidelines(self, soup, guidelines):
        """Apply user-specific cleaning guidelines"""
        # Extract specific section by title
        if 'section_title' in guidelines:
            section_title = guidelines['section_title']
            # Find the section by heading text
            headings = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
            for heading in headings:
                if section_title.lower() in heading.get_text().lower():
                    print(f">>> Found section: {section_title}")
                    # Extract content from this section until next same-level heading
                    section_content = self._extract_section(heading)
                    return BeautifulSoup(str(section_content), 'html.parser')
        
        # Remove specific elements by class/id
        if 'remove_elements' in guidelines:
            for selector in guidelines['remove_elements']:
                for element in soup.select(selector):
                    element.decompose()
        
        # Keep only specific elements
        if 'keep_elements' in guidelines:
            all_elements = soup.find_all()
            elements_to_keep = []
            for selector in guidelines['keep_elements']:
                elements_to_keep.extend(soup.select(selector))
            
            for element in all_elements:
                if element not in elements_to_keep and element.name not in ['html', 'body']:
                    element.decompose()
        
        return soup
    
    def _extract_section(self, heading):
        """Extract content from a heading until next same-level heading"""
        section_content = []
        current_element = heading
        
        while True:
            current_element = current_element.find_next_sibling()
            if not current_element or (current_element.name and current_element.name.startswith('h')):
                break
            section_content.append(current_element)
        
        # Create a new div containing the section
        section_div = BeautifulSoup().new_tag('div')
        section_div.append(heading)
        for content in section_content:
            section_div.append(content)
        
        return section_div
    
    def convert_to_markdown(self, html_content):
        """Convert cleaned HTML to markdown"""
        print(">>> Converting to Markdown...")
        
        # Configure html2text
        h = html2text.HTML2Text()
        h.ignore_links = False
        h.ignore_images = False
        h.ignore_emphasis = False
        h.body_width = 0  # No wrapping
        h.mark_code = True
        
        markdown = h.handle(html_content)
        
        # Clean up markdown
        markdown = self._clean_markdown(markdown)
        
        print(">>> Conversion complete")
        return markdown
    
    def _clean_markdown(self, markdown):
        """Clean up markdown formatting"""
        # Remove excessive blank lines
        markdown = re.sub(r'\n\s*\n\s*\n', '\n\n', markdown)
        
        # Fix common conversion artifacts
        markdown = re.sub(r'\\_', '_', markdown)  # Remove escaping from underscores
        markdown = re.sub(r'\\-', '-', markdown)  # Remove escaping from dashes
        
        return markdown.strip()
    
    def save_markdown(self, markdown, url, output_dir="output"):
        """Save markdown to file"""
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # Create filename from URL
        parsed_url = urlparse(url)
        domain = parsed_url.netloc.replace('www.', '')
        path = parsed_url.path.strip('/').replace('/', '_')
        filename = f"{domain}_{path}.md" if path else f"{domain}.md"
        filename = re.sub(r'[^\w\.\-]', '_', filename)  # Safe filename
        
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(markdown)
        
        print(f">>> Saved to: {filepath}")
        return filepath
    
    def process_url(self, url, guidelines=None, output_dir="output"):
        """Main method to process URL"""
        print(f"\n>>> Processing: {url}")
        
        # Download
        html = self.download_html(url)
        if not html:
            return None
        
        # Clean
        cleaned_html = self.clean_html(html, guidelines)
        
        # Convert
        markdown = self.convert_to_markdown(cleaned_html)
        
        # Save
        filepath = self.save_markdown(markdown, url, output_dir)
        
        return filepath

def interactive_guidelines():
    """Get cleaning guidelines interactively from user"""
    guidelines = {}
    
    print("\n>>> Cleaning Guidelines (press Enter to skip)")
    
    # Section title to extract
    section = input("Enter section title to extract (or leave empty for full page): ").strip()
    if section:
        guidelines['section_title'] = section
    
    # Elements to remove
    remove_elements = input("Enter CSS selectors to remove (comma-separated, e.g., '.ads, #sidebar'): ").strip()
    if remove_elements:
        guidelines['remove_elements'] = [sel.strip() for sel in remove_elements.split(',')]
    
    return guidelines if guidelines else None

def main():
    """Main function with command line interface"""
    parser = argparse.ArgumentParser(description='Convert HTML from URL to clean Markdown')
    parser.add_argument('url', nargs='?', help='URL to convert')
    parser.add_argument('--section', help='Specific section title to extract')
    parser.add_argument('--remove', help='CSS selectors to remove (comma-separated)')
    parser.add_argument('--output', default='output', help='Output directory')
    
    args = parser.parse_args()
    
    converter = HTMLToMarkdownConverter()
    
    # Get URL
    url = args.url
    if not url:
        url = input("Enter URL to convert: ").strip()
    
    if not url:
        print(">>> No URL provided")
        return
    
    # Build guidelines
    guidelines = {}
    if args.section:
        guidelines['section_title'] = args.section
    
    if args.remove:
        guidelines['remove_elements'] = [sel.strip() for sel in args.remove.split(',')]
    
    # If no command line guidelines, ask interactively
    if not guidelines and not args.section and not args.remove:
        guidelines = interactive_guidelines()
    
    # Process
    result = converter.process_url(url, guidelines, args.output)
    
    if result:
        print(f"\n>>> Success! Markdown saved to: {result}")
    else:
        print("\n>>> Conversion failed")

if __name__ == "__main__":
    main()