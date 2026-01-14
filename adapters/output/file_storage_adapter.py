"""Output adapter: File storage implementation."""

import json
from pathlib import Path
from core.ports import StoragePort
from config.settings import Config

class FileStorageAdapter(StoragePort):
    """Adapter implementing StoragePort using file system."""
    
    def save_model(self, state_dict, path: str) -> None:
        import torch
        torch.save(state_dict, path)
    
    def load_model(self, path: str) -> dict:
        import torch
        return torch.load(path)
    
    def save_metrics(self, metrics: dict, filename: str) -> None:
        path = Config.paths.results / filename
        with open(path, 'w') as f:
            json.dump(metrics, f, indent=2)
    
    def save_history(self, history: dict, filename: str = 'training_history.json') -> None:
        path = Config.paths.results / filename
        with open(path, 'w') as f:
            json.dump(history, f, indent=2)
