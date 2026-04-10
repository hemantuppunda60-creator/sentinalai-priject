import re

CONTENT_RULES = [
    {
        "name": "Password-like data",
        "patterns": [
            r"\bpassword\b",
            r"\bpasswd\b",
            r"\bpwd\b"
        ],
        "score": 20,
        "severity": "MEDIUM"
    },
    {
        "name": "Secret or token detected",
        "patterns": [
            r"\bsecret\b",
            r"\bapi[_\- ]?key\b",
            r"\btoken\b",
            r"\bauth[_\- ]?key\b"
        ],
        "score": 25,
        "severity": "HIGH"
    },
    {
        "name": "Private key material",
        "patterns": [
            r"-----BEGIN PRIVATE KEY-----",
            r"-----BEGIN RSA PRIVATE KEY-----",
            r"ssh-rsa"
        ],
        "score": 35,
        "severity": "HIGH"
    },
    {
        "name": "Financial data indicators",
        "patterns": [
            r"\baccount number\b",
            r"\bbalance\b",
            r"\bbank\b",
            r"\bifsc\b",
            r"\bcredit card\b",
            r"\bdebit card\b"
        ],
        "score": 20,
        "severity": "MEDIUM"
    },
    {
        "name": "Employee sensitive data",
        "patterns": [
            r"\bsalary\b",
            r"\bdepartment\b",
            r"\bemployee\b",
            r"\bdesignation\b",
            r"\bpayroll\b"
        ],
        "score": 15,
        "severity": "MEDIUM"
    },
    {
        "name": "Email addresses found",
        "patterns": [
            r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b"
        ],
        "score": 5,
        "severity": "LOW"
    }
]

FILENAME_RULES = [
    {
        "name": "Environment file",
        "extensions": [".env"],
        "score": 20,
        "severity": "MEDIUM"
    },
    {
        "name": "Database or SQL file",
        "extensions": [".sql", ".db", ".sqlite", ".sqlite3"],
        "score": 20,
        "severity": "MEDIUM"
    },
    {
        "name": "Sensitive key file",
        "extensions": [".pem", ".key", ".p12"],
        "score": 30,
        "severity": "HIGH"
    },
    {
        "name": "Executable file",
        "extensions": [".exe", ".bat", ".msi", ".cmd", ".sh"],
        "score": 35,
        "severity": "HIGH"
    },
    {
        "name": "Compressed archive",
        "extensions": [".zip", ".rar", ".7z", ".tar", ".gz"],
        "score": 10,
        "severity": "LOW"
    }
]

URL_RULES = [
    {
        "name": "Sensitive-looking source URL",
        "patterns": [
            r"login",
            r"bank",
            r"verify",
            r"secure",
            r"account"
        ],
        "score": 15,
        "severity": "MEDIUM"
    }
]

MIME_RULES = [
    {
        "name": "Executable MIME type",
        "patterns": [
            r"application/x-msdownload",
            r"application/x-executable",
            r"application/x-dosexec"
        ],
        "score": 35,
        "severity": "HIGH"
    }
]

SEVERITY_ORDER = {
    "LOW": 1,
    "MEDIUM": 2,
    "HIGH": 3
}