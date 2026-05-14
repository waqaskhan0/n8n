import requests
# User Prompt send as an Input
user_message = "Can you tell me about black holes in three to four lines"
request_message = {"message":user_message}
url = "http://localhost:5678/webhook-test/2d0cbcfa-11ec-4416-9509-ec86d4985155"
response = requests.post(url, json=request_message)
print(response.status_code) #if properly serve status.code = 200 .
#Agent response
#print(response.json())
print(response.json()[0]["output"])