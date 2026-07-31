"""
Custom Exceptions for Fraud Detection API
"""


class PredictionError(Exception):
    """
    Raised when prediction fails.
    """
    pass


class PreprocessingError(Exception):
    """
    Raised when preprocessing fails.
    """
    pass


class ModelLoadError(Exception):
    """
    Raised when model loading fails.
    """
    pass