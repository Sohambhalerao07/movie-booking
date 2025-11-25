import requests
import json

BASE_URL = 'http://127.0.0.1:8000'

def test_screen_api():
    # 1. Create Screen
    print("1. Creating Screen...")
    screen_data = {
        "name": "inox",
        "seat_info": {
            "A": {"numberOfSeats": 10, "aisleSeats": [0, 5, 6, 9]},
            "B": {"numberOfSeats": 15, "aisleSeats": [0, 5, 6, 9]},
            "D": {"numberOfSeats": 20, "aisleSeats": [0, 5, 6, 9]}
        }
    }
    # Delete if exists (for re-runnability) - requires shell access or just ignore error
    
    res = requests.post(f'{BASE_URL}/screens', json=screen_data)
    print(f"Create Screen Status: {res.status_code}")
    print(res.text)

    # 2. Reserve Seats
    print("\n2. Reserving Seats...")
    reserve_data = {
        "seats": {
            "B": [1, 2],
            "A": [6, 7]
        }
    }
    res = requests.post(f'{BASE_URL}/screens/inox/reserve', json=reserve_data)
    print(f"Reserve Seats Status: {res.status_code}")
    print(res.text)

    # 3. Get Unreserved Seats
    print("\n3. Getting Unreserved Seats...")
    res = requests.get(f'{BASE_URL}/screens/inox/seats?status=unreserved')
    print(f"Get Unreserved Status: {res.status_code}")
    data = res.json()
    # Check if reserved seats are missing
    if 'seats' in data:
        print("B seats available:", data['seats'].get('B'))
        print("A seats available:", data['seats'].get('A'))
    else:
        print("Error:", data)

    # 4. Get Available Seats at Position
    print("\n4. Getting Available Seats at Position...")
    # Check availability for 2 seats starting at A3
    res = requests.get(f'{BASE_URL}/screens/inox/seats?numSeats=2&choice=A3')
    print(f"Get Available Status: {res.status_code}")
    print(res.text)

if __name__ == '__main__':
    test_screen_api()
