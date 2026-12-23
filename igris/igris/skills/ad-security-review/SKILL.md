---
name: ad-security-review
description: Offline Active Directory configuration evidence review and report generation.
---
Use `python -m igris.ad_review INPUT --out REPORT_DIRECTORY` for deterministic checks. Inputs may be a directory or individual files. Read the resulting findings.json and explain evidence and limitations. Do not execute input files or connect to domain controllers. Missing or ambiguous evidence is Not Assessed. Do not invent findings or claim full CIS/NIST compliance. The initial rules cover explicit SMB signing, LDAP signing and reversible password encryption settings. Ask for additional evidence when needed. Report formats are HTML, XLSX, DOCX and TXT.
