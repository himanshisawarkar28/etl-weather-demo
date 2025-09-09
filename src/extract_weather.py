import argparse, os, time, json
import requests

# NOTE: You must supply your own OpenWeatherMap API key via env var or CLI
# This script stores raw JSON responses under out_dir/<city>.json

def fetch_city(city, api_key, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    params = {'q': city, 'appid': api_key, 'units': 'metric'}
    url = 'https://api.openweathermap.org/data/2.5/weather'
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    path = os.path.join(out_dir, f"{city.replace(' ','_')}.json")
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    print(f'Wrote {path}')

def main(cities, api_key, out_dir):
    for c in cities:
        try:
            fetch_city(c, api_key, out_dir)
            time.sleep(1)
        except Exception as e:
            print('error fetching', c, e)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--cities', nargs='+', required=True)
    parser.add_argument('--api_key', default=None)
    parser.add_argument('--out_dir', default='data/raw')
    args = parser.parse_args()
    api_key = args.api_key or os.getenv('OPENWEATHER_API_KEY')
    if not api_key:
        raise SystemExit('Provide API key via --api_key or OPENWEATHER_API_KEY env var')
    main(args.cities, api_key, args.out_dir)
