# try:
#     from geopy.distance import geodesic
# except Exception:
#     # Fallback geodesic using haversine if geopy is not available
#     import math
#     class _Distance:
#         def __init__(self, km):
#             self.km = km

#     def geodesic(a, b):
#         # a and b are (lat, lon)
#         lat1, lon1 = a
#         lat2, lon2 = b
#         R = 6371.0  # Earth radius in kilometers
#         phi1 = math.radians(lat1)
#         phi2 = math.radians(lat2)
#         dphi = math.radians(lat2 - lat1)
#         dlambda = math.radians(lon2 - lon1)
#         hav = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
#         d = 2 * R * math.asin(math.sqrt(hav))
#         return _Distance(d)

# # def calculate_distance_and_fare(start_coords, stop_coords):
# #     # Calculate distance
# #     distance_km = geodesic(start_coords, stop_coords).km
# #     base_fare = 10  # e.g., $10 per km
# #     total_fare = base_fare * distance_km
# #     return distance_km, total_fare

# import requests

# # Google Maps Geocoding API endpoint and your API key
# API_KEY = 'YOUR_API_KEY'
# GEOCODE_URL = 'https://maps.googleapis.com/maps/api/geocode/json'

# def get_coordinates(address):
#     """
#     Get the latitude and longitude for a given address using the Google Maps Geocoding API.
#     """
#     params = {
#         'address': address,
#         'key': API_KEY
#     }
    
#     response = requests.get(GEOCODE_URL, params=params)
#     result = response.json()

#     if result['status'] == 'OK':
#         location = result['results'][0]['geometry']['location']
#         lat = location['lat']
#         lng = location['lng']
#         return lat, lng
#     else:
#         raise ValueError(f"Unable to get coordinates for {address}. Error: {result['status']}")

# def calculate_distance(start_address, stop_address):
#     """
#     Calculate the distance between the start and stop addresses.
#     """
#     start_lat, start_lng = get_coordinates(start_address)
#     stop_lat, stop_lng = get_coordinates(stop_address)
    
#     start_coords = (start_lat, start_lng)
#     stop_coords = (stop_lat, stop_lng)

#     # Calculate the distance between start and stop location
#     distance = geodesic(start_coords, stop_coords).km  # Distance in kilometers
#     return distance

# # Example usage
# start_address = "New York, NY"
# stop_address = "Los Angeles, CA"

# try:
#     distance = calculate_distance(start_address, stop_address)
#     print(f"Distance between {start_address} and {stop_address}: {distance:.2f} km")
# except Exception as e:
#     print(e)