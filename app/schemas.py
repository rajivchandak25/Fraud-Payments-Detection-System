from enum import Enum

from pydantic import BaseModel, Field


# ---------------------------------------------------
# Transaction Type Enum
# ---------------------------------------------------

class TransactionType(str, Enum):

    CASH_IN = "CASH_IN"

    CASH_OUT = "CASH_OUT"

    PAYMENT = "PAYMENT"

    TRANSFER = "TRANSFER"

    DEBIT = "DEBIT"


# ---------------------------------------------------
# Incoming Request
# ---------------------------------------------------

class Transaction(BaseModel):

    step: int = Field(
        ..., ge=0,
        description="Time step in hours from the start of the simulation."
    )

    amount: float = Field(
        ..., ge=0,
        description="Transaction amount."
    )

    type: TransactionType = Field(
        ..., description="Type of transaction."
    )

    oldbalanceOrg: float = Field(
        ..., ge=0,
        description="Origin account balance before the transaction."
    )

    newbalanceOrig: float = Field(
        ..., ge=0,
        description="Origin account balance after the transaction."
    )

    oldbalanceDest: float = Field(
        ..., ge=0,
        description="Destination account balance before the transaction."
    )

    newbalanceDest: float = Field(
        ..., ge=0,
        description="Destination account balance after the transaction."
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "step": 10,
                    "amount": 5000,
                    "type": "TRANSFER",
                    "oldbalanceOrg": 10000,
                    "newbalanceOrig": 5000,
                    "oldbalanceDest": 0,
                    "newbalanceDest": 5000
                }
            ]
        }
    }


# ---------------------------------------------------
# Prediction Response
# ---------------------------------------------------

class PredictionResponse(BaseModel):

    fraud_probability: float

    threshold: float

    prediction: str


# ---------------------------------------------------
# Health Response
# ---------------------------------------------------

class HealthResponse(BaseModel):

    status: str

    model_loaded: bool

    version: str


# ---------------------------------------------------
# Version Response
# ---------------------------------------------------

class VersionResponse(BaseModel):

    app_name: str

    version: str
