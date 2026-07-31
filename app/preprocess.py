import numpy as np
import pandas as pd

from .exceptions import PreprocessingError
from .logger import logger


def preprocess(transaction, artifact):
    """
    Convert a raw transaction into the exact feature vector
    expected by the trained XGBoost model.

    Parameters
    ----------
    transaction : Transaction
        Incoming validated request.

    artifact : dict
        Dictionary containing:
            - scaler
            - label_encoder
            - feature list
            - high_amount_threshold

    Returns
    -------
    pd.DataFrame
        Preprocessed dataframe ready for prediction.
    """

    logger.info("Starting preprocessing.")

    try:

        # ---------------------------------------------------
        # Load preprocessing objects
        # ---------------------------------------------------

        scaler = artifact["scaler"]
        label_encoder = artifact["label_encoder"]
        features = artifact["features"]
        high_amount_threshold = artifact["high_amount_threshold"]

        # ---------------------------------------------------
        # Raw Features
        # ---------------------------------------------------

        step = transaction.step
        amount = transaction.amount
        transaction_type = transaction.type

        oldbalanceOrg = transaction.oldbalanceOrg
        newbalanceOrig = transaction.newbalanceOrig

        oldbalanceDest = transaction.oldbalanceDest
        newbalanceDest = transaction.newbalanceDest

        # ---------------------------------------------------
        # Feature Engineering
        # ---------------------------------------------------

        log_amount = np.log1p(amount)

        hour = step % 24

        is_night = int(hour in [0, 1, 2, 3, 4, 5, 22, 23])

        balance_diff_orig = oldbalanceOrg - newbalanceOrig

        balance_diff_dest = newbalanceDest - oldbalanceDest

        is_high_amount = int(amount > high_amount_threshold)

        try:
            type_enc = label_encoder.transform([transaction_type])[0]

        except ValueError:
            raise PreprocessingError(
                f"Unknown transaction type: {transaction_type}"
            )

        # ---------------------------------------------------
        # Build DataFrame
        # ---------------------------------------------------

        df = pd.DataFrame([{

            "step": step,

            "amount": amount,

            "log_amount": log_amount,

            "is_high_amount": is_high_amount,

            "hour": hour,

            "is_night": is_night,

            "balance_diff_orig": balance_diff_orig,

            "balance_diff_dest": balance_diff_dest,

            "type_enc": type_enc

        }])

        # ---------------------------------------------------
        # Preserve Training Feature Order
        # ---------------------------------------------------

        df = df[features]

        # ---------------------------------------------------
        # Apply Same Scaling Used During Training
        # ---------------------------------------------------

        df[features] = scaler.transform(df[features])

        logger.info("Preprocessing completed successfully.")

        return df

    except PreprocessingError:
        raise

    except Exception as e:

        logger.exception("Preprocessing failed.")

        raise PreprocessingError(str(e))