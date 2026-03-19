import requests
import time
import pandas as pd

# Step 1: Improved Headers (Closer to a real Chrome browser)
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Accept": "application/json",
    "Content-Type": "application/json",
    "Referer": "https://www.vivino.com/explore"
}

url = "https://www.vivino.com/api/explore/explore"
all_wines_data = []

for page_number in range(1, 6):
    print(f"Fetching data from page: {page_number}")
    
    # Step 2: Added 'language' and 'per_page' which help avoid Error 400
    params = {
        "country_codes[]": ["it", "fr", "es", "us"], # Adding major countries helps stability
        "currency_code": "EUR",
        "order_by": "ratings_average",
        "order": "desc",
        "page": page_number,
        "language": "en" 
    }

    try:
        # We use 'params=params' for a GET request
        response = requests.get(url, params=params, headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            # Navigate the JSON structure carefully
            explore_data = data.get('explore_vintage', {})
            matches = explore_data.get('matches', [])
            
            if not matches:
                print("No more wines found.")
                break

            for item in matches:
                wine_info = {
                    "Name": item['vintage']['wine']['name'],
                    "Year": item['vintage']['year'],
                    "Rating": item['vintage']['statistics']['ratings_average'],
                    "Reviews": item['vintage']['statistics']['ratings_count'],
                    "Price": item['price']['amount'] if item.get('price') else "N/A",
                    "Country": item['vintage']['wine']['region']['country']['name']
                }
                all_wines_data.append(wine_info)
            
            print(f"Added {len(matches)} wines from this page.")
            time.sleep(3) # Increased delay to be safer
            
        else:
            print(f"Error: Received status code {response.status_code}")
            # Printing the response text helps diagnose Error 400
            print("Response details:", response.text[:100]) 
            break
            
    except Exception as e:
        print(f"An error occurred: {e}")
        break

# Step 3: Save to CSV
if all_wines_data:
    df = pd.DataFrame(all_wines_data)
    df.to_csv("vivino_all_wines.csv", index=False)
    print(f"Success! Saved {len(all_wines_data)} wines to 'vivino_all_wines.csv'.")