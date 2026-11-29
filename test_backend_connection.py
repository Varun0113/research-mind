import urllib.request
import urllib.error
import json

base_urls = ["http://localhost:8000", "http://127.0.0.1:8000"]

print("=== 1. TESTING HEALTH ENDPOINT ===")
for base in base_urls:
    url = f"{base}/api/health"
    try:
        req = urllib.request.Request(url, headers={"Origin": "http://localhost:5173"})
        with urllib.request.urlopen(req, timeout=5) as res:
            data = json.loads(res.read().decode())
            print(f"[{res.status}] {url} -> {data}")
            print(f"     Access-Control-Allow-Origin: {res.headers.get('Access-Control-Allow-Origin')}")
    except Exception as e:
        print(f"[FAIL] {url} -> {e}")

print("\n=== 2. TESTING PAPERS ENDPOINT ===")
try:
    url = "http://localhost:8000/api/papers"
    req = urllib.request.Request(url, headers={"Origin": "http://localhost:5173"})
    with urllib.request.urlopen(req, timeout=5) as res:
        papers = json.loads(res.read().decode())
        print(f"[{res.status}] {url} -> Found {len(papers)} paper(s):")
        for p in papers:
            print(f"     ID: {p.get('paper_id')} | Title: {p.get('title')} | Pages: {p.get('page_count')} | Status: {p.get('status')}")
except Exception as e:
    print(f"[FAIL] /api/papers -> {e}")

print("\n=== 3. TESTING PAPER ANALYSIS ENDPOINT (EXISTING PAPER) ===")
paper_id = "ac19344c-6863-489c-b088-2a8187460981"
try:
    url = f"http://localhost:8000/api/analysis/{paper_id}"
    req = urllib.request.Request(url, headers={"Origin": "http://localhost:5173"})
    with urllib.request.urlopen(req, timeout=10) as res:
        analysis = json.loads(res.read().decode())
        print(f"[{res.status}] {url}")
        print(f"     Title: {analysis.get('title')}")
        print(f"     Summary Length: {len(analysis.get('summary', ''))} chars")
        print(f"     Keywords Count: {len(analysis.get('keywords', []))}")
        print(f"     Topics Count: {len(analysis.get('topics', []))}")
        print(f"     Entities Count: {len(analysis.get('entities', []))}")
except Exception as e:
    print(f"[FAIL] /api/analysis/{paper_id} -> {e}")

print("\n=== 4. TESTING PAPER ANALYSIS ENDPOINT (NON-EXISTENT PAPER 404) ===")
invalid_id = "00000000-0000-0000-0000-000000000000"
try:
    url = f"http://localhost:8000/api/analysis/{invalid_id}"
    req = urllib.request.Request(url, headers={"Origin": "http://localhost:5173"})
    with urllib.request.urlopen(req, timeout=5) as res:
        print(f"Unexpected success: {res.status}")
except urllib.error.HTTPError as e:
    print(f"[{e.code}] {url} -> Successfully handled missing paper: {e.read().decode()}")
except Exception as e:
    print(f"[FAIL] {url} -> {e}")

print("\n=== 5. TESTING CORS WITH 127.0.0.1:5173 ORIGIN ===")
try:
    url = "http://localhost:8000/api/health"
    req = urllib.request.Request(url, headers={"Origin": "http://127.0.0.1:5173"})
    with urllib.request.urlopen(req, timeout=5) as res:
        print(f"[{res.status}] Origin: http://127.0.0.1:5173")
        print(f"     Access-Control-Allow-Origin: {res.headers.get('Access-Control-Allow-Origin')}")
except Exception as e:
    print(f"[FAIL] CORS 127.0.0.1:5173 -> {e}")

