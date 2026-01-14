"""Core domain entities - Framework independent."""

from dataclasses import dataclass
from typing import Tuple

@dataclass
class JerseySequence:
    """Domain entity representing a jersey sequence."""
    frames: list
    digit1: int
    digit2: int
    label: str
    
    @property
    def predicted_number(self) -> str:
        return f"{self.digit1}{self.digit2}"

@dataclass
class PredictionResult:
    """Domain entity for prediction output."""
    predicted: str
    actual: str
    confidence: float
    correct: bool

@dataclass
class ModelMetrics:
    """Domain entity for model performance."""
    accuracy: float
    total_samples: int
    correct_predictions: int
    loss: float = 0.0
