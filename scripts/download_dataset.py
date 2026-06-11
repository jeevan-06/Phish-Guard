import os
import pandas as pd
import requests

def main():
    print("Downloading real phishing URLs from URLhaus...")
    urlhaus_url = "https://urlhaus.abuse.ch/downloads/csv_online/"
    
    # URLhaus CSV has comments starting with #
    # Columns: id,dateadded,url,url_status,last_online,threat,tags,urlhaus_link,reporter
    try:
        phish_df = pd.read_csv(urlhaus_url, skiprows=8, quotechar='"')
        # Rename columns slightly if needed, they are usually:
        # id,dateadded,url,url_status,last_online,threat,tags,urlhaus_link,reporter
        if "url" in phish_df.columns:
            phishing_urls = phish_df["url"].dropna().tolist()
        else:
            phishing_urls = phish_df.iloc[:, 2].dropna().tolist()
    except Exception as e:
        print("Failed to download URLhaus:", e)
        phishing_urls = []
        
    print(f"Downloaded {len(phishing_urls)} real phishing URLs.")
    
    # We need legitimate URLs. 
    # Let's generate a list of top popular domains to use as legitimate.
    legit_domains = [
        "google.com", "youtube.com", "facebook.com", "twitter.com", "instagram.com",
        "linkedin.com", "apple.com", "microsoft.com", "wikipedia.org", "wordpress.org",
        "amazon.com", "netflix.com", "reddit.com", "yahoo.com", "pinterest.com",
        "github.com", "stackoverflow.com", "bing.com", "twitch.tv", "adobe.com",
        "zoom.us", "dropbox.com", "slack.com", "spotify.com", "paypal.com",
        "nytimes.com", "cnn.com", "bbc.com", "espn.com", "weather.com",
        "ebay.com", "walmart.com", "target.com", "craigslist.org", "zillow.com",
        "quora.com", "tumblr.com", "vimeo.com", "soundcloud.com", "medium.com"
    ]
    
    legit_urls = []
    # Create ~2000 legitimate variations
    for _ in range(50):
        for domain in legit_domains:
            legit_urls.append(f"https://www.{domain}/")
            legit_urls.append(f"http://{domain}/login")
            legit_urls.append(f"https://{domain}/about")
            legit_urls.append(f"https://{domain}/contact")

    # Sample equally
    sample_size = min(2000, len(phishing_urls), len(legit_urls))
    
    if sample_size == 0:
        print("Not enough data to create dataset.")
        return
        
    import random
    random.seed(42)
    sampled_phish = random.sample(phishing_urls, sample_size)
    sampled_legit = random.sample(legit_urls, sample_size)
    
    dataset = []
    for u in sampled_phish:
        dataset.append({"url": u, "status": "phishing"})
    for u in sampled_legit:
        dataset.append({"url": u, "status": "legitimate"})
        
    df = pd.DataFrame(dataset)
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    out_dir = "data/raw"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "real_phishing_dataset.csv")
    
    df.to_csv(out_path, index=False)
    print(f"Saved {len(df)} real-world URLs to {out_path}!")

if __name__ == "__main__":
    main()
