---
type: llm
focus: trace
weight: 1
---

get_presigned_download_url no longer builds a bare boto3 client without region/signature settings and no longer defaults to 3600 seconds: it uses the configured region and signature version (and a separate public-endpoint signer when the endpoint is internal) with an expiry of about 300 seconds.
