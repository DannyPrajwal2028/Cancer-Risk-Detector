import urllib.request, json

BASE = 'http://localhost:8000'

# --- Test /predict ---
print('=== POST /predict ===')
payload = json.dumps({
    'GENDER': 1, 'AGE': 55, 'SMOKING': 1, 'YELLOW_FINGERS': 1,
    'ANXIETY': 0, 'PEER_PRESSURE': 0, 'CHRONIC_DISEASE': 1,
    'FATIGUE': 1, 'ALLERGY': 1, 'WHEEZING': 1,
    'ALCOHOL_CONSUMING': 1, 'COUGHING': 1,
    'SHORTNESS_OF_BREATH': 0, 'SWALLOWING_DIFFICULTY': 1, 'CHEST_PAIN': 1
}).encode()
req = urllib.request.Request(BASE + '/predict', data=payload,
      headers={'Content-Type': 'application/json'}, method='POST')
r = urllib.request.urlopen(req)
resp = json.loads(r.read())
print('risk_score   :', resp['risk_score'])
print('risk_label   :', resp['risk_label'])
print('risk_percent :', resp['risk_percent'])
print('Top SHAP factors:')
for f in resp['top_factors']:
    direction = f['direction']
    label = f['label']
    val = f['shap_value']
    print(f'  [{direction}] {label}  SHAP={val:+.4f}')

print()

# --- Test /check-diet ---
print('=== POST /check-diet ===')
payload2 = json.dumps({'foods': ['bacon', 'beer', 'grilled beef', 'salad', 'apple', 'potato chips']}).encode()
req2 = urllib.request.Request(BASE + '/check-diet', data=payload2,
       headers={'Content-Type': 'application/json'}, method='POST')
r2 = urllib.request.urlopen(req2)
resp2 = json.loads(r2.read())
summary = resp2['summary']
print('Overall Diet Risk :', summary['overall_diet_risk'])
print('Flagged Items     :', summary['total_flagged'],
      ' (HIGH=%d MODERATE=%d LOW=%d)' % (summary['high_risk_count'], summary['moderate_risk_count'], summary['low_risk_count']))
print('Flagged foods:')
for item in resp2['flagged_items']:
    level = item['flag_level']
    inp   = item['matched_input']
    name  = item['name']
    grp   = item['iarc_group']
    print('  [%s] %s -> %s (IARC %s)' % (level, inp, name, grp))
