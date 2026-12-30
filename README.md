# AWS Serverless Cloud Resume

A personal cloud-hosted resume website built end-to-end on **AWS** using **serverless architecture**, **Infrastructure as Code (AWS SAM)**, automated **unit testing**, and **CI/CD pipelines (GitHub Actions)**.

- **Live Demo:** [Click here](https://d24i2kotq1poa0.cloudfront.net)
- **Repository:** [Preya14/AWS-Serverless-Cloud-Resume](https://github.com/Preya14/AWS-Serverless-Cloud-Resume)

---

## Architecture

### Runtime Flow (Live Visitor Request)

```mermaid
flowchart LR
    U["Visitor Browser"] -->|"1. HTTPS Request"| CF["Amazon CloudFront (CDN + SSL + WAF)"]
    CF -->|"2. Private Read via OAC"| S3["Amazon S3 (HTML, CSS, JS)"]
    U -->|"3. POST /count"| API["Amazon API Gateway (HTTP API)"]
    API -->|"4. Triggers"| L["AWS Lambda (Python 3.13 + boto3)"]
    L -->|"5. Atomic ADD +1"| DB["Amazon DynamoDB (On-Demand)"]
    DB -->|"6. Updated Count"| L
    L -->|"7. JSON Response"| API
    API -->|"8. Updates Footer Counter"| U
```

### CI/CD Flow (GitHub Actions Monorepo)

```mermaid
flowchart TD
    Dev["Push to main"] --> GH["GitHub Actions"]
    GH -->|"frontend/** changed"| FE["frontend.yml"]
    FE --> S3Sync["aws s3 sync to S3"]
    S3Sync --> Inv["CloudFront Cache Invalidation"]

    GH -->|"backend/**, tests/**, or template.yaml changed"| BE["backend.yml"]
    BE --> Pytest["Run python -m pytest"]
    Pytest -->|"Pass"| SAM["sam build & sam deploy"]
    SAM --> AWS["CloudFormation Updates Stack"]
```

---

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript |
| **Hosting & CDN** | Amazon S3 (private), Amazon CloudFront (HTTPS, OAC, Free WAF) |
| **Backend API** | Amazon API Gateway (HTTP API), AWS Lambda (Python 3.13, `boto3`) |
| **Database** | Amazon DynamoDB (on-demand billing) |
| **Monitoring & Logs** | Amazon CloudWatch Logs (7-day retention) |
| **Infrastructure as Code** | AWS SAM (`template.yaml` / CloudFormation) |
| **Testing** | `pytest` + `unittest.mock` |
| **CI/CD** | GitHub Actions (path-filtered workflows) |

---

## Key Engineering Highlights

- **Private S3 + Origin Access Control (OAC):** The S3 bucket blocks all public access; only CloudFront can read website files.
- **HTTPS & Free Security Protections:** Served over HTTPS via CloudFront with HTTP/2, IPv6, and CloudFront WAF protections enabled on the free tier.
- **Atomic Visitor Counter:** Lambda uses DynamoDB's atomic `UpdateExpression="ADD #c :inc"` so concurrent visits never overwrite each other.
- **Safe JSON Serialization:** Converts DynamoDB `Decimal` values to Python `int` before calling `json.dumps()`.
- **Least-Privilege IAM & CORS:** Lambda uses `DynamoDBCrudPolicy` scoped strictly to the single visitor counter table, and API Gateway CORS is restricted to the live CloudFront origin.
- **Cost Controls:** Configured AWS Zero-Spend Budget alerts, DynamoDB on-demand pricing, and a 7-day CloudWatch Log Group retention policy.
- **Path-Filtered CI/CD:** Separate `frontend.yml` and `backend.yml` workflows ensure UI edits never trigger backend tests or SAM deployments, and failing `pytest` checks block broken backend deploys.

---

## Project Structure

```text
AWS-Serverless-Cloud-Resume/
├── frontend/
│   ├── assets/
│   │   └── profile.jpg
│   ├── index.html
│   ├── style.css
│   └── script.js
├── backend/
│   ├── app.py
│   └── requirements.txt
├── tests/
│   └── test_app.py
├── .github/
│   └── workflows/
│       ├── backend.yml
│       └── frontend.yml
├── template.yaml
├── samconfig.toml
├── .gitignore
└── README.md
```

---

## Running Locally & Deploying

### 1. Run Backend Unit Tests

```bash
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install pytest boto3
python -m pytest
```

### 2. Deploy Backend with AWS SAM

```bash
sam build
sam deploy --guided   # first time only
# subsequent deploys:
sam deploy
```

### 3. Deploy Frontend Manually (Optional)

```bash
aws s3 sync frontend/ s3://YOUR_BUCKET_NAME --delete
aws cloudfront create-invalidation --distribution-id YOUR_DISTRIBUTION_ID --paths "/*"
```

---

## CI/CD Setup (GitHub Secrets)

Configure these secrets under **Settings → Secrets and variables → Actions** (never commit credentials to the repository):

- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`
- `AWS_REGION`
- `S3_BUCKET_NAME`
- `CLOUDFRONT_DISTRIBUTION_ID`

---

## Challenges Solved

- **CloudFront verification on a new AWS account:** Opened an AWS Support activation case to unlock CloudFront resource creation before deploying the CDN.
- **Python import error in `pytest`:** Switched from bare `pytest` to `python -m pytest` locally and in GitHub Actions so the project root is always on `sys.path`.
- **Browser & CDN caching (`script.js`):** Discovered how CloudFront serves cached JS until invalidated, and verified fixes with `aws s3 cp` and invalidation.
- **Frontend placeholder guard bug:** Caught and removed a duplicate URL comparison (`if (API_URL === API_URL)`) that stopped `fetch()` from firing.

---

## Future Improvements

- Attach a custom domain with Route 53 and AWS Certificate Manager (ACM).
- Replace static IAM access keys in GitHub Actions with **GitHub OIDC** short-lived role assumption.
- Add integration tests against the deployed API endpoint in CI/CD.


