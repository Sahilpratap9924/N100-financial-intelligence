import threading
import time

import requests

URL = "http://127.0.0.1:8000/api/v1/screener"

times = []


def call_api():
    start = time.time()
    response = requests.get(URL)
    end = time.time()

    print(f"Status: {response.status_code} | Time: {end-start:.3f}s")

    times.append(end - start)


threads = []

overall_start = time.time()

for _ in range(10):
    t = threading.Thread(target=call_api)
    threads.append(t)
    t.start()

for t in threads:
    t.join()

overall_end = time.time()

print("\nTotal Time:", overall_end - overall_start)
print("Average:", sum(times) / len(times))
