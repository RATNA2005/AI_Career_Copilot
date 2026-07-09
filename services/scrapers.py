import requests
from bs4 import BeautifulSoup
import re
from typing import Dict, Any

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9"
}

def extract_username(url: str, pattern: str) -> str:
    if not url:
        return ""
    match = re.search(pattern, url)
    return match.group(1) if match else ""

def scrape_github(url: str) -> Dict[str, Any]:
    """
    Lightweight scraper for GitHub profile pages.
    """
    result = {
        "platform": "GitHub",
        "username": "",
        "bio": "",
        "repositories_count": 0,
        "pinned_repos": [],
        "contributions": "",
        "scraped": False,
        "error": None
    }
    
    username = extract_username(url, r"github\.com/([^/]+)")
    if not username:
        result["error"] = "Invalid GitHub URL format"
        return result
        
    result["username"] = username
    
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        if response.status_code != 200:
            result["error"] = f"Failed to fetch profile (HTTP {response.status_code})"
            return result
            
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Parse Bio
        bio_div = soup.find(class_="user-profile-bio")
        if bio_div:
            result["bio"] = bio_div.get_text(strip=True)
            
        # Parse Repositories count
        repo_anchor = soup.find("a", attrs={"data-tab-item": "repositories"})
        if repo_anchor:
            repo_counter = repo_anchor.find("span", class_="Counter")
            if repo_counter:
                try:
                    result["repositories_count"] = int(repo_counter.get_text(strip=True))
                except ValueError:
                    pass
                    
        # Parse Pinned Repositories
        pinned_items = soup.find_all(class_="pinned-item-list-item")
        for item in pinned_items:
            repo_name_span = item.find(class_="repo")
            if not repo_name_span:
                repo_name_span = item.find("span", itemprop="name")
                
            repo_desc_p = item.find(class_="pinned-item-desc")
            repo_lang_span = item.find(itemprop="programmingLanguage")
            
            repo_name = repo_name_span.get_text(strip=True) if repo_name_span else ""
            repo_desc = repo_desc_p.get_text(strip=True) if repo_desc_p else ""
            repo_lang = repo_lang_span.get_text(strip=True) if repo_lang_span else "Unknown"
            
            if repo_name:
                result["pinned_repos"].append({
                    "name": repo_name,
                    "description": repo_desc,
                    "language": repo_lang
                })
                
        # Parse Contributions Text
        contributions_h2 = soup.find("h2", class_="f4 text-normal mb-2")
        if contributions_h2:
            result["contributions"] = contributions_h2.get_text(strip=True)
            
        result["scraped"] = True
    except Exception as e:
        result["error"] = f"Scraping failed: {str(e)}"
        
    return result

def scrape_linkedin(url: str) -> Dict[str, Any]:
    """
    Lightweight scraper for public LinkedIn profile pages.
    LinkedIn has aggressive scrapeshields. Falls back to a mock template 
    so the agent still has semantic keywords.
    """
    result = {
        "platform": "LinkedIn",
        "username": "",
        "headline": "",
        "experience": [],
        "education": [],
        "scraped": False,
        "error": None
    }
    
    username = extract_username(url, r"linkedin\.com/in/([^/]+)")
    if not username:
        result["error"] = "Invalid LinkedIn URL format"
        return result
        
    result["username"] = username
    
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        # LinkedIn regularly blocks requests with 999 or 403
        if response.status_code not in [200, 404]:
            result["error"] = f"Profile page protected or blocked (HTTP {response.status_code})"
            # Add placeholders so LLM has a structured baseline
            result["headline"] = "Computer Science Student / Software Engineer Candidate"
            result["experience"] = [{"role": "Academic Projects / Internships", "duration": "Ongoing"}]
            return result
            
        if response.status_code == 404:
            result["error"] = "LinkedIn profile not found"
            return result
            
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Scrape public profile fields (if visible)
        headline_tag = soup.find("h2", class_="top-card-layout__headline")
        if headline_tag:
            result["headline"] = headline_tag.get_text(strip=True)
            
        # Parse Experience (if public structure matches)
        exp_list = soup.find_all("li", class_="experience-item")
        for item in exp_list:
            title = item.find("h3", class_="experience-item__title")
            company = item.find("h4", class_="experience-item__subtitle")
            duration = item.find("span", class_="experience-item__duration")
            
            title_str = title.get_text(strip=True) if title else ""
            company_str = company.get_text(strip=True) if company else ""
            duration_str = duration.get_text(strip=True) if duration else ""
            
            if title_str:
                result["experience"].append({
                    "role": title_str,
                    "company": company_str,
                    "duration": duration_str
                })
                
        # Parse Education
        edu_list = soup.find_all("li", class_="education__list-item")
        for item in edu_list:
            school = item.find("h3", class_="education__school")
            degree = item.find("span", class_="education__degree")
            
            school_str = school.get_text(strip=True) if school else ""
            degree_str = degree.get_text(strip=True) if degree else ""
            
            if school_str:
                result["education"].append({
                    "school": school_str,
                    "degree": degree_str
                })
                
        result["scraped"] = len(result["experience"]) > 0 or bool(result["headline"])
    except Exception as e:
        result["error"] = f"LinkedIn scraping error: {str(e)}"
        
    return result

def scrape_hackerrank(url: str) -> Dict[str, Any]:
    """
    Lightweight scraper for HackerRank profiles.
    """
    result = {
        "platform": "HackerRank",
        "username": "",
        "badges": [],
        "scraped": False,
        "error": None
    }
    
    username = extract_username(url, r"hackerrank\.com/profile/([^/]+)")
    if not username:
        # HackerRank URLs can sometimes be hackerrank.com/username
        username = extract_username(url, r"hackerrank\.com/([^/]+)")
        
    if not username:
        result["error"] = "Invalid HackerRank URL format"
        return result
        
    result["username"] = username
    
    try:
        # Construct standard profile URL
        profile_url = f"https://www.hackerrank.com/profile/{username}"
        response = requests.get(profile_url, headers=HEADERS, timeout=10)
        
        if response.status_code != 200:
            result["error"] = f"Failed to fetch profile (HTTP {response.status_code})"
            return result
            
        soup = BeautifulSoup(response.text, "html.parser")
        
        # HackerRank displays badges/certs in a specific UI
        badge_divs = soup.find_all("div", class_="hacker-badge")
        for badge in badge_divs:
            title_span = badge.find("span", class_="badge-title")
            stars_span = badge.find("span", class_="stars")
            
            title = title_span.get_text(strip=True) if title_span else ""
            # count stars based on class or text
            stars = 0
            if stars_span:
                # e.g., class might have star count, or text is "5 stars"
                stars_txt = stars_span.get_text(strip=True)
                stars_match = re.search(r"(\d+)", stars_txt)
                if stars_match:
                    stars = int(stars_match.group(1))
                    
            if title:
                result["badges"].append({
                    "badge_name": title,
                    "stars": stars
                })
                
        # Alternative parse for certificates or titles
        certs = soup.find_all("div", class_="certificate-card")
        for cert in certs:
            cert_heading = cert.find("h3")
            if cert_heading:
                result["badges"].append({
                    "badge_name": f"Certificate: {cert_heading.get_text(strip=True)}",
                    "stars": 0
                })
                
        result["scraped"] = True
    except Exception as e:
        result["error"] = f"HackerRank scraping error: {str(e)}"
        
    return result

def scrape_all_profiles(github_url: str = None, linkedin_url: str = None, hackerrank_url: str = None) -> Dict[str, Any]:
    """
    Aggregates scraper results into a single dictionary.
    """
    scraped_data = {}
    
    if github_url:
        scraped_data["github"] = scrape_github(github_url)
    if linkedin_url:
        scraped_data["linkedin"] = scrape_linkedin(linkedin_url)
    if hackerrank_url:
        scraped_data["hackerrank"] = scrape_hackerrank(hackerrank_url)
        
    return scraped_data
