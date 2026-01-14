"""Core domain ports (interfaces) - Define contracts."""

from abc import ABC, abstractmethod
from typing import Tuple, List
import torch

class DataPort(ABC):
    """Input port for data loading."""
    
    @abstractmethod
    def load_train_data(self) -> Tuple[object, object]:
        pass
    
    @abstractmethod
    def load_val_data(self) -> Tuple[object, object]:
        pass

class ModelPort(ABC):
    """Port for model operations."""
    
    @abstractmethod
    def train(self, train_loader, val_loader) -> dict:
        pass
    
    @abstractmethod
    def predict(self, sequence: torch.Tensor) -> Tuple[str, float]:
        pass
    
    @abstractmethod
    def evaluate(self, loader) -> Tuple[float, dict]:
        pass

class StoragePort(ABC):
    """Output port for persistence."""
    
    @abstractmethod
    def save_model(self, state_dict, path: str) -> None:
        pass
    
    @abstractmethod
    def load_model(self, path: str) -> dict:
        pass
    
    @abstractmethod
    def save_metrics(self, metrics: dict, path: str) -> None:
        pass

class VisualizationPort(ABC):
    """Output port for visualization."""
    
    @abstractmethod
    def plot_training_history(self, history: dict) -> None:
        pass
    
    @abstractmethod
    def generate_summary(self) -> dict:
        pass
