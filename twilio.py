import requests
import json
from datetime import datetime, timedelta
from twilio import twiml
from twilio.rest import Client 

TWILIO_ACCOUNT_SID = ""
TWILIO_AUTH_TOKEN = ""
TWILIO_FROM_NUMBER = "+852"
twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
TWILIO_TO_NUMBER = "+852"

def login():
    url = ""
    headers = {
        "Content-Type": "application/json"
    }
    payload = {
        "account": "",
        "passwd": "",
        "isWx": False
    }
    try:
        session = requests.Session()
        response = requests.post(url, headers=headers, json=payload)

        if response.status_code == 200:
            response_data = response.json()
            if response_data['code'] == 0:
                return {
                    "token": response_data['data']['token'],
                    "RealName": response_data['data']['realName'],
                    "UserCode": response_data['data']['userCode'],
                    "companyId": response_data['data']['companyId'],
                    "session": session
                }
            else:
                return {"Login failed": response_data['msg']}
        else:
            return {"Error": response.status_code}
    
    except Exception as e:
        return {"Error": str(e)}

def get_incident(login_data):
    try:
        namespace_id = ""
        module_id = ""

        url = f""
        params = {
            "query": "recordID=''",
            "deleted": 0,
            "limit": 1,
            "sort": "createdAt DESC"
        }
        
        session = login_data["session"]
        session.cookies.set("sstoken", login_data["token"])
        session.cookies.set("userCode", login_data["UserCode"])
        session.cookies.set("companyId", str(login_data["companyId"]))
        session.cookies.set("X-Company-Id", str(login_data["companyId"]))

        response = session.get(url, params=params)

        return {
            'statusCode': response.status_code,
            'body': response.text
        }

    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({"error": str(e)})
        }

def twilio(incidents):
    message = "Dear Valued Customer, This is I T S M Testing"

    data = incidents["body"]
    data = json.loads(data)
    data_set = data["response"]["set"]
    for incident in data_set:
        created_at =  created_at = datetime.strptime(incident['createdAt'], "%Y-%m-%dT%H:%M:%SZ")
        now = datetime.utcnow()
        print("created_at" , created_at , "now", now)
        if now > created_at + timedelta(minutes=10):
            voice="<Response><Gather timeout='20' action='' method='GET' numDigits='1'><Say voice='Polly.Kendra' language='en-US'>" + message + "</Say></Gather></Response>"
            call = twilio_client.calls.create(
                    twiml=voice,
                    to=TWILIO_TO_NUMBER,
                    from_=TWILIO_FROM_NUMBER,
                )

    return incidents


def lambda_handler(event, context):
    login_info = login()
    if login_info["session"]:
        incidents = get_incident(login_info)
        action = twilio(incidents)

        return action

    else :
        return {
            'statusCode': 200,
            'body': json.dumps(login_info)
        }
