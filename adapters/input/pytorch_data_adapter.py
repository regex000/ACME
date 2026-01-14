"""Input adapter: PyTorch Dataset implementation."""

import warnings
warnings.filterwarnings("ignore", message=".*Failed to load image Python extension.*")

import torch
from pathlib import Path
from PIL import Image
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
from config.settings import Config
from core.ports import DataPort

class JerseySequenceDataset(Dataset):
    """PyTorch Dataset adapter for jersey sequences."""
    
    def __init__(self, split: str = "train"):
        self.config = Config.model
        self.data_config = Config.data
        self.transform = self._build_transform()
        self.samples = self._load_samples(split)
    
    def _build_transform(self) -> transforms.Compose:
        return transforms.Compose([
            transforms.Resize((self.config.img_size, self.config.img_size)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406],
                               std=[0.229, 0.224, 0.225])
        ])
    
    def _load_samples(self, split: str) -> list:
        samples = []
        val_split = Config.training.val_split
        
        for jersey_class in self.data_config.jersey_classes:
            class_path = self.data_config.root / jersey_class
            if not class_path.exists():
                continue
            
            sequences = sorted([d for d in class_path.iterdir() if d.is_dir()])
            split_idx = int(len(sequences) * val_split)
            
            sequences = sequences[:split_idx] if split == "train" else sequences[split_idx:]
            
            for seq_dir in sequences:
                seq_path = seq_dir / "0"
                if seq_path.exists():
                    # Check if there are any images in this directory
                    images = list(seq_path.glob("*.jpg"))
                    if images:
                        samples.append((seq_path, jersey_class))
        
        return samples
    
    def _load_sequence(self, seq_path: Path) -> torch.Tensor:
        images = sorted([f for f in seq_path.glob("*.jpg")])
        frames = [self.transform(Image.open(img).convert('RGB')) 
                 for img in images[:self.config.seq_length]]
        
        if not frames:
            raise ValueError(f"No images found in {seq_path}")
        
        while len(frames) < self.config.seq_length:
            frames.append(frames[-1])
        
        return torch.stack(frames[:self.config.seq_length])
    
    def __len__(self) -> int:
        return len(self.samples)
    
    def __getitem__(self, idx: int) -> dict:
        seq_path, jersey_class = self.samples[idx]
        sequence = self._load_sequence(seq_path)
        
        digits = [int(d) for d in jersey_class] + [0] * 2
        
        return {
            'sequence': sequence,
            'digit1': torch.tensor(digits[0], dtype=torch.long),
            'digit2': torch.tensor(digits[1], dtype=torch.long),
            'label': jersey_class
        }

class PyTorchDataAdapter(DataPort):
    """Adapter implementing DataPort using PyTorch."""
    
    def load_train_data(self) -> tuple:
        train_ds = JerseySequenceDataset(split="train")
        val_ds = JerseySequenceDataset(split="val")
        batch_size = Config.training.batch_size
        train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True)
        val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False)
        return train_loader, val_loader
    
    def load_val_data(self) -> tuple:
        val_ds = JerseySequenceDataset(split="val")
        batch_size = Config.training.batch_size
        val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False)
        return None, val_loader
