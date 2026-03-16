import json
import boto3
import email
import urllib3
from datetime import datetime, timezone
import re
import requests

def get_mail_content(event):
    workmail = boto3.client('workmailmessageflow', region_name='us-east-1')
    msg_id = event['messageId']

    raw_msg = workmail.get_raw_message_content(messageId=msg_id)
    msg = email.message_from_bytes(raw_msg['messageContent'].read())

    plaintext_content = ""
    for part in msg.walk():
        if part.get_content_type() == 'text/plain':
            charset = part.get_content_charset()
            if charset is None or len(charset) == 0:
                charsets = ['ascii', 'utf-8','gbk']
            else:
                if charset == 'gb2312':
                    charsets = ['gbk']
                else:
                    charsets = [charset]
    
            part_body = part.get_payload(decode=True)
            for enc in charsets:
                try:
                    part_body = part_body.decode(enc)
                    break
                except UnicodeDecodeError as ex:
                    continue
                except LookupError as ex:
                    continue
            else:
                part_body = part.get_payload(decode=False)
                
            plaintext_content+=part_body
    
    # add content in event
    event["message"] = plaintext_content
    event["from"] = event["envelope"]["mailFrom"]["address"]
    
    http = urllib3.PoolManager()
    emailbody = event

    print(f"Output: {emailbody}")
    return emailbody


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

def insert_incident(login_data, incident_data, subject_data ):
    try:
        if subject_data['company'] == 'Sino':
            company = ""
        else :
            company = ""

        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        namespace_id = ""
        module_id = ""

        url = f""

        # Prepare cookies for authentication
        session = login_data["session"]
        session.cookies.set("sstoken", login_data["token"])
        session.cookies.set("userCode", login_data["UserCode"])
        session.cookies.set("companyId", str(login_data["companyId"]))
        session.cookies.set("X-Company-Id", str(login_data["companyId"]))

        # Build request body according to API spec
        payload = {
            "values": [
                {"name": "shortDescription", "value": incident_data["subject"]},
                {"name": "description", "value": incident_data["message"]},
                {"name": "calltime", "value": now },
                {"name": "serviceCatalog", "value": ""},
                {"name": "serviceItem", "value": ""},
                {"name": "companyName", "value": company },
                {"name": "assignmentGroup", "value": ""},
                {"name": "priority", "value": ""},
                {"name": "channel", "value": "Email"}
            ]
        }

        headers = {
            "Content-Type": "application/json"
        }

        response = session.post(url, headers=headers, data=json.dumps(payload))
    
        return {
            'statusCode': response.status_code,
            'body': response.text
        }
        # else :
        #     return {
        #         'statusCode': 200,
        #         'body': "Not Sino"
        #     }

    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({"error": str(e)})
        }

def parse_alarm_message(text):
    parts = re.findall(r'\[(.*?)\]', text)
    
    if len(parts) < 3:
        return None
    
    ticketSource = parts[0]
    
    # Split catalog and company
    catalog_company = parts[1].split(" - ")
    catalog = catalog_company[0].strip()
    company = catalog_company[1].strip() if len(catalog_company) > 1 else ""
    
    # Message is everything after the second bracket
    message_start = text.find("[" + parts[2] + "]")
    message = text[message_start:]
    
    return {
        "ticketSource": ticketSource,
        "catalog": catalog,
        "company": company,
        "message": message
    }

def lambda_handler(event, context):
    mail_info = get_mail_content(event)

    subject = mail_info["subject"]
    message = mail_info["message"]
    print(subject)
    parsed_alarm = parse_alarm_message(subject)   
    print(parsed_alarm)

    login_info = login()
    if login_info["session"]:
        incident = insert_incident(login_info,mail_info, parsed_alarm)
        return incident

    return {
        'statusCode': 200,
        'body': mail_info
    }
