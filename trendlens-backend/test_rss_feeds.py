import feedparser
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import time

def test_rss_feeds():
    feeds_to_test = [
        ('Hospitality Net', 'https://www.hospitalitynet.org/rss.xml'),
        ('Hotel News Now', 'https://www.hotelnewsnow.com/rss/AllArticles'),
        ('Skift', 'https://skift.com/feed/'),
        ('Healthcare Finance', 'https://www.healthcarefinancenews.com/rss.xml'),
        ('Modern Healthcare', 'https://www.modernhealthcare.com/rss'),
        ('Healthcare IT News', 'https://www.healthcareitnews.com/rss.xml'),
        ('RecruitingDaily', 'https://recruitingdaily.com/feed/'),
        ('HR Dive', 'https://www.hrdive.com/feeds/news/'),
        ('Workology', 'https://workology.com/feed/')
    ]

    session = requests.Session()
    retry = Retry(total=2, backoff_factor=0.3)
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)

    working_feeds = []
    broken_feeds = []

    for name, feed_url in feeds_to_test:
        try:
            print(f'Testing: {name} - {feed_url}')
            start_time = time.time()
            
            response = session.get(feed_url, timeout=10)
            elapsed = time.time() - start_time
            
            if response.status_code == 200:
                feed = feedparser.parse(response.content)
                entries_count = len(feed.entries)
                print(f'  ✓ Success: {entries_count} entries (took {elapsed:.2f}s)')
                working_feeds.append((name, feed_url, entries_count))
            else:
                print(f'  ✗ HTTP {response.status_code} (took {elapsed:.2f}s)')
                broken_feeds.append((name, feed_url, f'HTTP {response.status_code}'))
                
        except Exception as e:
            elapsed = time.time() - start_time
            error_msg = str(e)[:100]
            print(f'  ✗ Error: {error_msg} (took {elapsed:.2f}s)')
            broken_feeds.append((name, feed_url, error_msg))
        
        print()

    print("\n=== SUMMARY ===")
    print(f"Working feeds: {len(working_feeds)}")
    for name, url, count in working_feeds:
        print(f"  ✓ {name}: {count} articles")
    
    print(f"\nBroken feeds: {len(broken_feeds)}")
    for name, url, error in broken_feeds:
        print(f"  ✗ {name}: {error}")

if __name__ == "__main__":
    test_rss_feeds()
