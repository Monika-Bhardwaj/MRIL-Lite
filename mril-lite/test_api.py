import requests
import json
import time

url = "http://127.0.0.1:8000/evaluate"
manuscript = """
We present a novel approach to graph neural networks (GNNs) using dynamic message passing based on attention mechanisms.
Our model, DynAGNN, outperforms state-of-the-art methods on standard benchmark datasets like Cora and Citeseer by 2.4% on average.
However, we assume the graph is static during training, which might not hold for real-world dynamic graphs.
Our theoretical analysis shows an O(N log N) convergence time under standard smoothness assumptions.
"""

print("Sending request to MRIL-Lite...")
start = time.time()
response = requests.post(url, json={"manuscript": manuscript})
end = time.time()

print(f"Request took {end - start:.2f} seconds.")
print(f"Status Code: {response.status_code}")

try:
    data = response.json()
    print("Response parsed successfully.")
    with open("test_output.json", "w") as f:
        json.dump(data, f, indent=2)
    print("Saved output to test_output.json")
except Exception as e:
    print(f"Error parsing response: {e}")
    print(response.text)
