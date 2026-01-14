"""Core domain configuration - Independent of frameworks."""

from dataclasses import dataclass
from pathlib import Path

@dataclass
class DataConfig:
    root: Path = Path("e:/trainn/ACME/data")
    jersey_classes: list = None
    num_digits: int = 10
    
    def __post_init__(self):
        if self.jersey_classes is None:
            self.jersey_classes = ["4", "48", "49", "6", "64", "66", "8", "88", "89", "9"]

@dataclass
class ModelConfig:
    img_size: int = 64
    seq_length: int = 20
    cnn_filters: list = None
    rnn_hidden: int = 128
    dropout: float = 0.3
    
    def __post_init__(self):
        if self.cnn_filters is None:
            self.cnn_filters = [32, 64]

@dataclass
class TrainingConfig:
    batch_size: int = 4
    epochs: int = 3
    learning_rate: float = 1e-3
    val_split: float = 0.8
    early_stop_patience: int = 10
    lr_scheduler_patience: int = 5

@dataclass
class PathConfig:
    model: Path = Path("e:/trainn/ACME/model.pth")
    results: Path = Path("e:/trainn/ACME/results")
    
    def __post_init__(self):
        self.results.mkdir(parents=True, exist_ok=True)

class Config:
    data = DataConfig()
    model = ModelConfig()
    training = TrainingConfig()
    paths = PathConfig()
