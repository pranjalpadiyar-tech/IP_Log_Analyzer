import requests
import ipaddress

class GeoLocator:
    def __init__(self):
        # Cache to store already resolved IPs to minimize API calls
        self.cache = {}

    def is_private_ip(self, ip_str):
        try:
            ip = ipaddress.ip_address(ip_str)
            return ip.is_private
        except ValueError:
            return False

    def get_location(self, ip):
        """
        Fetches the geographical location of an IP address using ip-api.com.
        """
        if ip in self.cache:
            return self.cache[ip]

        if self.is_private_ip(ip):
            location_data = {
                'country': 'Local Network',
                'city': 'Local',
                'lat': None,
                'lon': None,
                'isp': 'Internal'
            }
            self.cache[ip] = location_data
            return location_data

        try:
            # ip-api.com allows 45 requests per minute for free without an API key
            response = requests.get(f"http://ip-api.com/json/{ip}", timeout=5)
            if response.status_code == 200:
                data = response.json()
                if data['status'] == 'success':
                    location_data = {
                        'country': data.get('country', 'Unknown'),
                        'city': data.get('city', 'Unknown'),
                        'lat': data.get('lat'),
                        'lon': data.get('lon'),
                        'isp': data.get('isp', 'Unknown')
                    }
                else:
                    location_data = {'country': 'Unknown', 'city': 'Unknown', 'lat': None, 'lon': None, 'isp': 'Unknown'}
            else:
                location_data = {'country': 'Unknown', 'city': 'Unknown', 'lat': None, 'lon': None, 'isp': 'Unknown'}
        except requests.RequestException:
            location_data = {'country': 'Error', 'city': 'Error', 'lat': None, 'lon': None, 'isp': 'Error'}
            
        self.cache[ip] = location_data
        return location_data

    def batch_get_locations(self, ip_list):
        """
        Resolves a list of unique IPs.
        """
        results = {}
        for ip in set(ip_list):
            results[ip] = self.get_location(ip)
        return results
