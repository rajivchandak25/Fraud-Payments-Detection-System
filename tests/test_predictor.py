from app.schemas import Transaction
from app.predictor import predict


def test_prediction_returns_expected_keys():

    transaction = Transaction(
        step=10,
        type="TRANSFER",
        amount=5000,
        oldbalanceOrg=10000,
        newbalanceOrig=5000,
        oldbalanceDest=0,
        newbalanceDest=5000
    )

    result = predict(transaction)

    assert "fraud_probability" in result
    assert "prediction" in result
    assert "threshold" in result