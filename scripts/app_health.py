import sys
import urllib.request
import urllib.error

url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8081"

try:
    with urllib.request.urlopen(url, timeout=5) as response:
        status = response.status

    if status == 200:
        print(f"UP: {url} returned HTTP {status}")
        sys.exit(0)

    print(f"DOWN: {url} returned HTTP {status}")
    sys.exit(1)

except urllib.error.HTTPError as error:
    print(f"DOWN: {url} returned HTTP {error.code}")
    sys.exit(1)

except (urllib.error.URLError, TimeoutError, OSError) as error:
    print(f"DOWN: {url} could not be reached: {error}")
    sys.exit(1)
