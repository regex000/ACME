"""Application orchestrator - Entry point."""

import warnings
import torch
from container import Container
from config.settings import Config

# Suppress torchvision image extension warning
warnings.filterwarnings("ignore", message=".*Failed to load image Python extension.*")

class Application:
    """Main application orchestrator."""
    
    def __init__(self):
        self.container = Container()
    
    def run_training_pipeline(self) -> None:
        """Execute complete training pipeline."""
        print(f"Device: {self.container.device}\n")
        print("=" * 50)
        print("JERSEY NUMBER RECOGNITION - TRAINING")
        print("=" * 50)
        
        print("\n[1/3] Training model...")
        training_uc = self.container.get_training_use_case()
        history = training_uc.execute()
        self.container.storage_adapter.save_history(history)
        
        print("\n[2/3] Generating analysis...")
        analysis_uc = self.container.get_analysis_use_case()
        analysis_uc.execute()
        
        print("\n[3/3] Evaluating model...")
        eval_uc = self.container.get_evaluation_use_case()
        accuracy, results = eval_uc.execute()
        print(f"Validation Accuracy: {accuracy:.4f}")
        
        print("\n" + "=" * 50)
        print("PIPELINE COMPLETE")
        print("=" * 50)
        print(f"Results saved to: {Config.paths.results}")
    
    def run_prediction(self, sequence: torch.Tensor) -> tuple:
        """Execute prediction on sequence."""
        prediction_uc = self.container.get_prediction_use_case()
        return prediction_uc.execute(sequence)

def main() -> None:
    """Main entry point."""
    app = Application()
    app.run_training_pipeline()

if __name__ == "__main__":
    main()
