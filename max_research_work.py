import os.path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import csv

# If modifying these scopes, delete the file token.json.
SCOPES = ["https://www.googleapis.com/auth/contacts.readonly"]
csv_results = []

def main():
  """Shows basic usage of the People API.
  Prints the name of the first 10 connections.
  """
  creds = None
  # The file token.json stores the user's access and refresh tokens, and is
  # created automatically when the authorization flow completes for the first
  # time.
  if os.path.exists("token.json"):
    creds = Credentials.from_authorized_user_file("token.json", SCOPES)
  # If there are no (valid) credentials available, let the user log in.
  if not creds or not creds.valid:
    if creds and creds.expired and creds.refresh_token:
      creds.refresh(Request())
    else:
      flow = InstalledAppFlow.from_client_secrets_file(
          "credentials.json", SCOPES
      )
      creds = flow.run_local_server(port=0)
    # Save the credentials for the next run
    with open("token.json", "w") as token:
      token.write(creds.to_json())

  try:
    service = build("people", "v1", credentials=creds)

    # Call the People API
    #print("List 1000 connection names")
    results = (
        service.people()
        .connections()
        .list(
            resourceName="people/me",
            pageSize=1000,
            personFields="names,emailAddresses,phoneNumbers,organizations,metadata,addresses",
        )
        .execute()
    )
    connections = results.get("connections", [])
    #print (connections)
        
    for person in connections:
      names = person.get("names", [])
      if names:
        display_name = names[0].get("displayName")
        familyname = names[0].get("familyName")
        givenname = names[0].get("givenName")
        phone = person.get("phoneNumbers", [])
        phone_value = phone[0].get("value") if phone else "No phone"
        address = person.get("addresses", [])
        address_formattedValue = address[0].get("formattedValue") if address else "No address"
        if address_formattedValue != "":
            address_formattedValue = address_formattedValue.replace("\n", ", ")
        emailAdress = person.get("emailAddresses", [])
        email_value = emailAdress[0].get("value") if emailAdress else "No email"
        organizations = person.get("organizations", [])
        organizations_value = organizations[0].get("name") if organizations else "No organization"
        updated_time = person.get("metadata", []).get("sources", [])[0].get("updateTime") if person.get("metadata", []) and person.get("metadata", []).get("sources", []) else "No update time"
        creation_time = person.get("metadata", []).get("sources", [])[0].get("createTime") if person.get("metadata", []) and person.get("metadata", []).get("sources", []) else "No creation time"
        csv_results.append({
            "Display Name": display_name,
            "Family Name": familyname,
            "Given Name": givenname,
            "Phone": phone_value,
            "Address": address_formattedValue,
            "Email": email_value,
            "Organization": organizations_value,
            "Updated Time": updated_time,
            "Creation Time": creation_time
        })

  # ---- save the results to a CSV file ----
    keys = csv_results[0].keys()
    with open("max_contacts.csv", "w", newline="", encoding="utf-8") as output_file:
        dict_writer = csv.DictWriter(output_file, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(csv_results)
     
     

  except HttpError as err:
    print(err)


if __name__ == "__main__":
  main()
