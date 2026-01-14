"""Core model architecture - Framework specific."""

import torch
import torch.nn as nn
import torch.nn.functional as F
from config.settings import Config

class TemporalAttention(nn.Module):
    """Attention mechanism for temporal aggregation."""
    
    def __init__(self, hidden_dim: int):
        super().__init__()
        self.attention = nn.Linear(hidden_dim, 1)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        scores = self.attention(x)
        weights = F.softmax(scores, dim=1)
        return (x * weights).sum(dim=1)

class TemporalDigitNet(nn.Module):
    """CNN-RNN architecture for digit recognition."""
    
    def __init__(self, num_digits: int = 10):
        super().__init__()
        cfg = Config.model
        
        filters = cfg.cnn_filters
        self.cnn = nn.Sequential(
            nn.Conv2d(3, filters[0], 3, padding=1),
            nn.BatchNorm2d(filters[0]),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),
            nn.Dropout(cfg.dropout),
            nn.Conv2d(filters[0], filters[1], 3, padding=1),
            nn.BatchNorm2d(filters[1]),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),
            nn.Dropout(cfg.dropout),
            nn.AdaptiveAvgPool2d((4, 4))
        )
        
        cnn_out = filters[1] * 16
        self.rnn = nn.GRU(cnn_out, cfg.rnn_hidden, batch_first=True)
        self.attention = TemporalAttention(cfg.rnn_hidden)
        
        self.digit1_head = nn.Sequential(
            nn.Linear(cfg.rnn_hidden, 64),
            nn.ReLU(inplace=True),
            nn.Dropout(cfg.dropout),
            nn.Linear(64, num_digits)
        )
        
        self.digit2_head = nn.Sequential(
            nn.Linear(cfg.rnn_hidden, 64),
            nn.ReLU(inplace=True),
            nn.Dropout(cfg.dropout),
            nn.Linear(64, num_digits)
        )
    
    def forward(self, x: torch.Tensor) -> tuple:
        batch_size, seq_len, c, h, w = x.shape
        x = x.view(batch_size * seq_len, c, h, w)
        
        features = self.cnn(x)
        features = features.view(batch_size, seq_len, -1)
        
        rnn_out, _ = self.rnn(features)
        temporal_feat = self.attention(rnn_out)
        
        return self.digit1_head(temporal_feat), self.digit2_head(temporal_feat)
