import joblib

from .config import settings
from .exceptions import PredictionError
from .logger import logger
from .preprocess import preprocess

# ---------------------------------------------------
# Load Model Once
# ---------------------------------------------------

logger.info("Loading model artifact...")

try:

    artifact = joblib.load(settings.model_path)

    model = artifact["model"]

    threshold = artifact["threshold"]

    logger.info("Model loaded successfully.")

except Exception as e:

    logger.exception("Failed to load model.")

    raise PredictionError(
        f"Unable to load model: {e}"
    )

# ---------------------------------------------------
# Prediction Function
# ---------------------------------------------------


def predict(transaction):
    """
    Predict whether a transaction is fraudulent.
    """

    logger.info("Prediction request received.")

    try:

        # --------------------------------------------
        # Preprocessing
        # --------------------------------------------

        df = preprocess(transaction, artifact)

        logger.info("Running model inference.")

        # --------------------------------------------
        # Model Prediction
        # --------------------------------------------

        probability = model.predict_proba(df)[0][1]

        prediction = probability >= threshold

        result = {

            "fraud_probability": round(
                float(probability),
                4
            ),

            "threshold": round(
                float(threshold),
                4
            ),

            "prediction":
                "Fraud"
                if prediction
                else "Not Fraud"

        }

        logger.info(
            f"Prediction completed. "
            f"Probability={result['fraud_probability']}"
        )

        return result

    except Exception as e:

        logger.exception("Prediction failed.")

        raise PredictionError(
            f"Prediction failed: {e}"
        )