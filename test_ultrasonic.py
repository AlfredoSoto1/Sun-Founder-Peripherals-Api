
import requests

URL = "http://127.0.0.1:8000"


def test(method, endpoint, expected):
    response = requests.request(
        method, URL + endpoint, timeout=10
    )

    passed = response.status_code == expected
    result = "PASS" if passed else "FAIL"

    print(f"[{result}] {method} {endpoint}")
    print(f"Expected: {expected} | Actual: {response.status_code}")
    print(response.json())
    print()

    return passed


# Release any previous session owned by this computer
requests.delete(URL + "/sessions/drop", timeout=10)

results = []

results.append(test("GET", "/sensors/ultrasonic/1", 401))

acquired = test("POST", "/sessions/acquire", 200)
results.append(acquired)

if acquired:
    try:
        results.append(test("GET", "/sensors/ultrasonic/1", 503))
        results.append(test("GET", "/sensors/ultrasonic/2", 503))
        results.append(test("GET", "/sensors/ultrasonic/3", 404))
    finally:
        results.append(test("DELETE", "/sessions/drop", 200))

results.append(test("GET", "/sensors/ultrasonic/1", 401))

print(f"RESULT: {sum(results)}/7 tests passed")
