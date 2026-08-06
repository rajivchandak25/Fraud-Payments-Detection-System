# Fraud Payment Detection System | Python, Scikit-Learn, XGBoost, FastAPI, Docker, AWS ECS | [LINK](http://fraud-api-alb-137115582.ap-south-1.elb.amazonaws.com/) 2025

• Trained and optimized ensemble models (Random Forest, XGBoost) for binary classification of digital payment transactions, achieving high precision results via ROC-AUC, precision, and recall metrics.
• Engineered behavioural and transaction-level features to improve fraud identification and model generalization, and exposed the trained model through a FastAPI for real-time inference.
• Containerized the application using Docker and deployed it on AWS ECS with Fargate, configuring VPC networking, security groups, task definitions, ECS services, health checks.
• Implemented a production-style deployment using an Application Load Balancer and target groups, providing a persistent public API endpoint with automated container health monitoring and task recovery.

---

## 🚀 Live Links & Resources

- **Live API Base Endpoint**: [http://fraud-api-alb-137115582.ap-south-1.elb.amazonaws.com/](http://fraud-api-alb-137115582.ap-south-1.elb.amazonaws.com/)
- **FastAPI Interactive Swagger UI**: [http://fraud-api-alb-137115582.ap-south-1.elb.amazonaws.com/docs](http://fraud-api-alb-137115582.ap-south-1.elb.amazonaws.com/docs)
- **Dataset (Kaggle)**: [Financial Fraud Detection Dataset](https://www.kaggle.com/datasets/sriharshaeedala/financial-fraud-detection-dataset)

---

## 🏗️ Architecture & Deployment Overview

The project is fully containerized and deployed on **AWS Elastic Container Service (ECS)** with serverless infrastructure using **AWS Fargate** and an **Application Load Balancer (ALB)**.

```
                  ┌───────────────────────────────┐
                  │    Client / API Consumers     │
                  └──────────────┬────────────────┘
                                 │ HTTP (Port 80)
                                 ▼
                  ┌───────────────────────────────┐
                  │  Application Load Balancer    │
                  │            (ALB)              │
                  └──────────────┬────────────────┘
                                 │
                   ┌─────────────┴─────────────┐
                   ▼                           ▼
        ┌─────────────────────┐     ┌─────────────────────┐
        │  ECS Fargate Task   │     │  ECS Fargate Task   │
        │  (FastAPI Container)│     │  (FastAPI Container)│
        └─────────────────────┘     └─────────────────────┘
```

- **Docker Container**: Serves the high-performance FastAPI app backed by Uvicorn. Docker image is published on Docker Hub.
- **AWS ECS Fargate**: Manages container scaling and execution in a serverless, highly available environment.
- **Application Load Balancer (ALB)**: Routes traffic to container tasks and periodically executes health check probes on `/health`.
- **Docker Context Safety**: The training notebook (`Model Training.ipynb`) is ignored during Docker builds via `.dockerignore` (`*.ipynb`). This guarantees that adding training code to the GitHub repo does **not** increase image size, change dependencies, or interfere with existing Docker Hub images and deployed ECS containers.

---

## 📁 Project Structure

```
fraud_api/
├── .github/workflows/ci.yml         # test + docker-build on push/PR
├── .env.example                     # environment template (safe to commit)
├── .gitignore                       # git exclusion rules
├── .dockerignore                    # excludes .ipynb, tests, etc. from Docker context
├── Dockerfile                       # production container definition
├── docker-compose.yml               # local containerized setup
├── Model Training.ipynb             # Jupyter Notebook for model training & evaluation
├── requirements.txt                 # pinned runtime dependencies
├── requirements-dev.txt             # test & development dependencies
├── README.md                        # project documentation
├── app/
│   ├── __init__.py
│   ├── best_fraud_model_tuned.pkl   # trained model artifact (XGBoost + Scaler + Threshold)
│   ├── config.py                    # application settings & environment management
│   ├── exceptions.py                # custom API exception types
│   ├── logger.py                    # structured logging setup
│   ├── main.py                      # FastAPI application & route handlers
│   ├── predictor.py                 # singleton model inference engine
│   ├── preprocess.py                # feature transformation logic
│   └── schemas.py                   # Pydantic request & response validation schemas
└── tests/
    ├── test_api.py                  # API endpoint tests (TestClient)
    ├── test_predictor.py            # inference unit tests
    └── test_preprocess.py           # feature pre-processing unit tests
```

---

## 📊 Model Training & Notebook

The Jupyter notebook [`Model Training.ipynb`](./Model%20Training.ipynb) contains the end-to-end machine learning pipeline:
- **Data Exploration & Preprocessing**: Handling class imbalance, feature engineering, and log transformations.
- **Model Selection & Tuning**: Hyperparameter optimization for the XGBoost classifier.
- **Threshold Optimization**: Tuning probability threshold for optimal precision-recall balance.
- **Artifact Serialization**: Saving the final pipeline object to `app/best_fraud_model_tuned.pkl`.

---

## 🔌 API Endpoints

| Method | Endpoint    | Description                                  |
|--------|-------------|----------------------------------------------|
| `GET`  | `/`         | Liveness probe & service welcome message     |
| `GET`  | `/health`   | Health check endpoint for ALB / Docker probes|
| `GET`  | `/version`  | Application name and current version         |
| `POST` | `/predict`  | Submit transaction for fraud scoring         |
| `GET`  | `/docs`     | Interactive FastAPI Swagger UI               |

### Sample Request (`/predict`)

```bash
curl -X POST http://fraud-api-alb-137115582.ap-south-1.elb.amazonaws.com/predict \
  -H "Content-Type: application/json" \
  -d '{
        "step": 10,
        "amount": 5000,
        "type": "TRANSFER",
        "oldbalanceOrg": 10000,
        "newbalanceOrig": 5000,
        "oldbalanceDest": 0,
        "newbalanceDest": 5000
      }'
```

### Sample Response

```json
{
  "fraud_probability": 0.5942,
  "threshold": 0.9159,
  "prediction": "Not Fraud"
}
```

*Note:* `type` must be one of: `CASH_IN`, `CASH_OUT`, `PAYMENT`, `TRANSFER`, `DEBIT`. All numerical fields must be `>= 0`.

---

## 💻 Local Development & Testing

### 1. Run locally (without Docker)

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

### 2. Run unit tests

```bash
python -m pytest tests/ -v
```

### 3. Build & test container locally

```bash
docker build -t fraud-detection-api .
docker run -p 8000:8000 fraud-detection-api
```

Or via Docker Compose:

```bash
docker compose up --build
```

---

## ⚙️ Environment & Configuration

Environment settings are managed in `app/config.py` using `pydantic-settings`.

| Variable      | Default                           | Description                               |
|---------------|-----------------------------------|-------------------------------------------|
| `ENVIRONMENT` | `development`                     | `development` / `staging` / `production`  |
| `LOG_LEVEL`   | `INFO`                            | Standard logging level                    |
| `MODEL_PATH`  | `app/best_fraud_model_tuned.pkl`  | Location of the trained model artifact    |
| `API_KEY`     | *unset*                           | Reserved for authentication               |

---

## 🔄 CI/CD Pipeline

The repository includes GitHub Actions CI (`.github/workflows/ci.yml`):
1. **test**: Executes `pytest` test suite across all API endpoints and prediction modules.
2. **docker-build**: Validates Docker image build on every commit/PR to `main`.
- The model artifact is baked into the image at build time (`app/` is copied wholesale). If you retrain, just replace `app/best_fraud_model_tuned.pkl` and rebuild.
- `PORT` is configurable via env var (defaults to `8000`) — set it if your deployment platform requires a specific port.
