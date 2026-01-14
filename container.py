"""Dependency injection container - Wires all components."""

import warnings
# Suppress torchvision image extension warning before importing
warnings.filterwarnings("ignore", message=".*Failed to load image Python extension.*")

import torch
from config.settings import Config
from core.use_cases import (
    TrainingUseCase, PredictionUseCase, EvaluationUseCase, AnalysisUseCase
)
from adapters.input.pytorch_data_adapter import PyTorchDataAdapter
from adapters.input.pytorch_model_adapter import PyTorchModelAdapter
from adapters.output.file_storage_adapter import FileStorageAdapter
from adapters.output.visualization_adapter import MatplotlibVisualizationAdapter

class Container:
    """Service container for dependency injection."""
    
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        self.data_adapter = PyTorchDataAdapter()
        self.model_adapter = PyTorchModelAdapter(device=self.device)
        self.storage_adapter = FileStorageAdapter()
        self.visualization_adapter = MatplotlibVisualizationAdapter()
    
    def get_training_use_case(self) -> TrainingUseCase:
        return TrainingUseCase(
            self.model_adapter,
            self.data_adapter,
            self.storage_adapter
        )
    
    def get_prediction_use_case(self) -> PredictionUseCase:
        return PredictionUseCase(self.model_adapter)
    
    def get_evaluation_use_case(self) -> EvaluationUseCase:
        return EvaluationUseCase(
            self.model_adapter,
            self.data_adapter,
            self.storage_adapter
        )
    
    def get_analysis_use_case(self) -> AnalysisUseCase:
        return AnalysisUseCase(self.visualization_adapter)
