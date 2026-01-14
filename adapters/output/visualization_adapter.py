"""Output adapter: Visualization implementation."""

import json
import matplotlib.pyplot as plt
from pathlib import Path
from core.ports import VisualizationPort
from config.settings import Config
from adapters.input.model_architecture import TemporalDigitNet

class MatplotlibVisualizationAdapter(VisualizationPort):
    """Adapter implementing VisualizationPort using Matplotlib."""
    
    def plot_training_history(self, history: dict) -> None:
        history_path = Config.paths.results / 'training_history.json'
        
        with open(history_path, 'r') as f:
            history = json.load(f)
        
        fig, axes = plt.subplots(1, 2, figsize=(12, 4))
        
        axes[0].plot(history['train_loss'], label='Train Loss')
        axes[0].plot(history['val_loss'], label='Val Loss')
        axes[0].set_xlabel('Epoch')
        axes[0].set_ylabel('Loss')
        axes[0].legend()
        axes[0].grid(True)
        axes[0].set_title('Training & Validation Loss')
        
        axes[1].plot(history['val_acc'], label='Val Accuracy')
        axes[1].set_xlabel('Epoch')
        axes[1].set_ylabel('Accuracy')
        axes[1].legend()
        axes[1].grid(True)
        axes[1].set_title('Validation Accuracy')
        
        plt.tight_layout()
        plt.savefig(Config.paths.results / 'training_curves.png', dpi=150)
        print(f"Saved training curves to {Config.paths.results}/training_curves.png")
    
    def generate_summary(self) -> dict:
        model = TemporalDigitNet()
        
        total_params = sum(p.numel() for p in model.parameters())
        trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
        
        summary = {
            'total_parameters': total_params,
            'trainable_parameters': trainable_params,
            'model_size_mb': total_params * 4 / (1024 * 1024)
        }
        
        with open(Config.paths.results / 'model_summary.json', 'w') as f:
            json.dump(summary, f, indent=2)
        
        print(f"Total Parameters: {total_params:,}")
        print(f"Model Size: {summary['model_size_mb']:.2f} MB")
        
        return summary
