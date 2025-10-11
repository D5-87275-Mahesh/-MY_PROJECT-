import requests

apiKey = "CE73YA-F2X6CK-B2W93W-5KSX"
url = f"https://api.n2yo.com/rest/v1/satellite/visualpasses/{25544}/{13.08}/{80.27}/{6}/{10}/{200}&apiKey={apiKey}"
res = requests.get(url, timeout=20)

print(res.json())
