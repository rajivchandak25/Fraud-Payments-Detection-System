# Fraud Payment Detection System | Python, Scikit-Learn, XGBoost, FastAPI, Docker, AWS ECS | [LINK](http://fraud-api-alb-137115582.ap-south-1.elb.amazonaws.com/) 2025

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.141.1-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-Ensemble-EC407A?style=for-the-badge)
![Scikit-Learn](https://img.shields.io/badge/Scikit_Learn-1.8.0-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![AWS ECS](https://img.shields.io/badge/AWS_ECS-Fargate-FF9900?style=for-the-badge&logo=amazonaws&logoColor=white)

---

## 📌 Project Overview

- **Trained and optimized ensemble models** (Random Forest, XGBoost) for binary classification of digital payment transactions, achieving high precision results via ROC-AUC, precision, and recall metrics.
- **Engineered behavioural and transaction-level features** to improve fraud identification and model generalization, and exposed the trained model through a FastAPI for real-time inference.
- **Containerized the application using Docker and deployed it on AWS ECS with Fargate**, configuring VPC networking, security groups, task definitions, ECS services, and health checks.
- **Implemented a production-style deployment using an Application Load Balancer and target groups**, providing a persistent public API endpoint with automated container health monitoring and task recovery.

---

## 🚀 Live Links & Documentation

| Resource | URL |
| :--- | :--- |
| **🌐 Live API Base Endpoint** | [http://fraud-api-alb-137115582.ap-south-1.elb.amazonaws.com/](http://fraud-api-alb-137115582.ap-south-1.elb.amazonaws.com/) |
| **📖 FastAPI Interactive Swagger UI** | [http://fraud-api-alb-137115582.ap-south-1.elb.amazonaws.com/docs](http://fraud-api-alb-137115582.ap-south-1.elb.amazonaws.com/docs) |
| **📊 Kaggle Dataset** | [Financial Fraud Detection Dataset](https://www.kaggle.com/datasets/sriharshaeedala/financial-fraud-detection-dataset) |

---

## 🏗️ Cloud Architecture & Deployment

The production service is containerized with Docker and deployed on **AWS Elastic Container Service (ECS)** powered by **AWS Fargate** (serverless containers) behind an **Application Load Balancer (ALB)**.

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

- **Docker Container**: Packages the FastAPI server with Uvicorn worker process.
- **AWS ECS Fargate**: Manages automatic container scaling and execution without infrastructure management.
- **Application Load Balancer (ALB)**: Distributes incoming traffic across container instances and monitors service status via `/health` health checks.

> [!NOTE]
> **Docker Context Isolation**: Notebook files (`*.ipynb`) are ignored during Docker builds via `.dockerignore`. Adding `Model Training.ipynb` to the repository transparently preserves training lineage without inflating container size or disrupting live ECS tasks.

---

## 📁 Project Structure

```text
fraud_api/
├── .github/workflows/ci.yml         # GitHub Actions CI workflow (test + docker-build)
├── .env.example                     # Environment configuration template
├── .gitignore                       # Git exclusion paths
├── .dockerignore                    # Build context exclusions (.ipynb, tests, etc.)
├── Dockerfile                       # Production container definition
├── docker-compose.yml               # Local container environment setup
├── Model Training.ipynb             # Jupyter Notebook for model training & evaluation
├── requirements.txt                 # Production dependencies
├── requirements-dev.txt             # Development & testing dependencies
├── README.md                        # Project documentation
├── app/
│   ├── __init__.py
│   ├── best_fraud_model_tuned.pkl   # Serialized model artifact (XGBoost + Scaler + Threshold)
│   ├── config.py                    # App configuration via pydantic-settings
│   ├── exceptions.py                # Custom domain exceptions
│   ├── logger.py                    # Structured logging setup
│   ├── main.py                      # FastAPI application entrypoint & routing
│   ├── predictor.py                 # Singleton inference engine
│   ├── preprocess.py                # Feature transformation logic
│   └── schemas.py                   # Pydantic request/response validation
└── tests/
    ├── test_api.py                  # Integration tests using FastAPI TestClient
    ├── test_predictor.py            # Predictor unit tests
    └── test_preprocess.py           # Feature engineering unit tests
```

---

## 📊 Model Pipeline & Training Notebook

The Jupyter notebook [`Model Training.ipynb`](./Model%20Training.ipynb) documents the complete ML engineering process:
1. **Data Exploration & Preprocessing**: Class imbalance handling, feature transformation, and log scaling.
2. **Model Selection & Hyperparameter Tuning**: Tuning ensemble classifiers (Random Forest, XGBoost).
3. **Threshold Optimization**: Optimizing probability thresholds for high precision and recall.
4. **Artifact Export**: Exporting the pipeline object to `app/best_fraud_model_tuned.pkl`.

---

## 🔌 API Endpoints & Usage

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Liveness probe & service welcome message |
| `GET` | `/health` | Health check probe (ALB / Docker healthchecks) |
| `GET` | `/version` | App name and version metadata |
| `POST` | `/predict` | Predict transaction fraud probability |
| `GET` | `/docs` | Interactive Swagger API documentation |

### Sample `POST /predict` Request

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

### Response

```json
{
  "fraud_probability": 0.5942,
  "threshold": 0.9159,
  "prediction": "Not Fraud"
}
```

> [!TIP]
> Valid `type` values: `CASH_IN`, `CASH_OUT`, `PAYMENT`, `TRANSFER`, `DEBIT`. All monetary fields require non-negative values (`>= 0`).

---

## 💻 Local Setup & Development

### 1. Run Locally (Virtual Environment)

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

### 2. Run Test Suite

```bash
python -m pytest tests/ -v
```

### 3. Containerized Local Run

```bash
docker build -t fraud-detection-api .
docker run -p 8000:8000 fraud-detection-api
```

Or with Docker Compose:

```bash
docker compose up --build
```

---

## ⚙️ Environment Configuration

Configuration is managed via `app/config.py` using `pydantic-settings`:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `ENVIRONMENT` | `development` | Environment mode (`development` / `staging` / `production`) |
| `LOG_LEVEL` | `INFO` | Standard Python logging level |
| `MODEL_PATH` | `app/best_fraud_model_tuned.pkl` | Path to trained model artifact |
| `API_KEY` | *unset* | Reserved for API authentication |

---

## 🔄 CI/CD Automation

Continuous Integration is powered by GitHub Actions ([`.github/workflows/ci.yml`](./.github/workflows/ci.yml)):
1. **`test` Job**: Runs the full `pytest` suite across endpoints and preprocessors.
2. **`docker-build` Job**: Verifies Docker container image build integrity on every push/PR to `main`.
