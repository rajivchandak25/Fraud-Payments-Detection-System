from app.schemas import Transaction
from app.predictor import artifact
from app.preprocess import preprocess


def test_preprocess_returns_dataframe():

    transaction = Transaction(
        step=10,
        type="TRANSFER",
        amount=5000,
        oldbalanceOrg=10000,
        newbalanceOrig=5000,
        oldbalanceDest=0,
        newbalanceDest=5000
    )

    df = preprocess(transaction, artifact)

    assert df.shape[0] == 1