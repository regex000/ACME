"""Core domain use cases - Business logic."""

from typing import Tuple
import torch

class TrainingUseCase:
    """Use case: Train the model."""
    
    def __init__(self, model_port, data_port, storage_port):
        self.model_port = model_port
        self.data_port = data_port
        self.storage_port = storage_port
    
    def execute(self) -> dict:
        train_loader, val_loader = self.data_port.load_train_data()
        history = self.model_port.train(train_loader, val_loader)
        return history

class PredictionUseCase:
    """Use case: Predict jersey number."""
    
    def __init__(self, model_port):
        self.model_port = model_port
    
    def execute(self, sequence: torch.Tensor) -> Tuple[str, float]:
        return self.model_port.predict(sequence)

class EvaluationUseCase:
    """Use case: Evaluate model performance."""
    
    def __init__(self, model_port, data_port, storage_port):
        self.model_port = model_port
        self.data_port = data_port
        self.storage_port = storage_port
    
    def execute(self) -> Tuple[float, dict]:
        _, val_loader = self.data_port.load_val_data()
        accuracy, results = self.model_port.evaluate(val_loader)
        self.storage_port.save_metrics(
            {'accuracy': accuracy, 'total': results['total']},
            'evaluation_results.json'
        )
        return accuracy, results

class AnalysisUseCase:
    """Use case: Generate model analysis."""
    
    def __init__(self, visualization_port):
        self.visualization_port = visualization_port
    
    def execute(self) -> dict:
        summary = self.visualization_port.generate_summary()
        self.visualization_port.plot_training_history({})
        return summary
