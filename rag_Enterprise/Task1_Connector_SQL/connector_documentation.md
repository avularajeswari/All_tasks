# Connector Documentation

## 1. Salesforce Connector

**Libraries:** simple_salesforce and SOQL

Salesforce is a cloud-based CRM platform used to manage customer information, sales and business records.

- simple_salesforce is a Python library used to connect Python applications with Salesforce.
- SOQL (Salesforce Object Query Language) is used to retrieve records from Salesforce objects.
- Authentication can be done using username, password and security token or OAuth.

**Example:**

```python
from simple_salesforce import Salesforce

sf = Salesforce(
    username="your_username",
    password="your_password",
    security_token="your_token"
)

result = sf.query("SELECT Id, Name FROM Account LIMIT 10")

for record in result["records"]:
    print(record["Name"])
```

**Purpose:** Retrieve customer and account information.

---

## 2. SharePoint Connector

**Libraries:** Microsoft Graph API and MSAL

SharePoint is a Microsoft platform used to store, organize and share documents.

- Microsoft Graph API allows Python applications to access SharePoint sites and files.
- MSAL (Microsoft Authentication Library) is used to authenticate applications and obtain access tokens.
- The access token is sent with API requests.

**Example:**

```python
import requests

access_token = "YOUR_ACCESS_TOKEN"

headers = {
    "Authorization": f"Bearer {access_token}"
}

url = "https://graph.microsoft.com/v1.0/sites?search=*"

response = requests.get(url, headers=headers)

print(response.json())
```

**Purpose:** Retrieve SharePoint sites and documents.

---

## 3. Google Drive Connector

**Libraries:** Google API Python Client and Google OAuth 2.0

Google Drive is a cloud storage service used to store files and folders.

- Google Drive API allows Python applications to access Drive.
- OAuth 2.0 is used for authentication.
- `files().list()` retrieves a list of files and their metadata.

**Example:**

```python
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

creds = Credentials.from_authorized_user_file(
    "token.json",
    ["https://www.googleapis.com/auth/drive.metadata.readonly"]
)

service = build("drive", "v3", credentials=creds)

result = service.files().list(
    pageSize=10,
    fields="files(id, name, mimeType)"
).execute()

for file in result.get("files", []):
    print(file["name"])
```

**Purpose:** Retrieve Google Drive file names, IDs and types.

---

## 4. Jira Connector

**Libraries:** Python requests, Jira REST API and JQL

Jira is a project management platform used to track tasks, bugs and issues.

- Jira REST API allows Python applications to communicate with Jira.
- JQL (Jira Query Language) is used to search and filter issues.
- Authentication can use an API token or OAuth.

**Example:**

```python
import requests
from requests.auth import HTTPBasicAuth

url = "https://your-domain.atlassian.net/rest/api/3/search/jql"

auth = HTTPBasicAuth(
    "your_email",
    "your_api_token"
)

headers = {
    "Accept": "application/json"
}

params = {
    "jql": "project = DEMO ORDER BY created DESC",
    "maxResults": 10
}

response = requests.get(
    url,
    headers=headers,
    auth=auth,
    params=params
)

print(response.json())
```

**Purpose:** Retrieve Jira tasks, bugs and project issues.

---

## 5. Connector Comparison

| Connector | Library/API | Query Method |
|---|---|---|
| Salesforce | simple_salesforce | SOQL |
| SharePoint | Microsoft Graph + MSAL | Graph API |
| Google Drive | Google API Client | files().list() |
| Jira | REST API | JQL |

## Conclusion

Connectors allow applications to retrieve information from external platforms. Each connector uses its own authentication method and API. In this project, Google Drive is selected as the implemented connector, while the other three connectors are documented for understanding.