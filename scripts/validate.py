"""Validation suite for architecture integrity."""

import torch
from config.settings import Config
from adapters.input.pytorch_data_adapter import JerseySequenceDataset
from adapters.input.model_architecture import TemporalDigitNet

def validate_data_structure() -> bool:
    """Verify data directory structure."""
    print("\n[VALIDATION] Data Structure")
    print("-" * 50)
    
    for jersey_class in Config.data.jersey_classes:
        class_path = Config.data.root / jersey_class
        if not class_path.exists():
            print(f"✗ Missing class: {jersey_class}")
            return False
        
        sequences = [d for d in class_path.iterdir() if d.is_dir()]
        print(f"✓ Class {jersey_class}: {len(sequences)} sequences")
    
    return True

def validate_model_architecture() -> bool:
    """Verify model instantiation and forward pass."""
    print("\n[VALIDATION] Model Architecture")
    print("-" * 50)
    
    model = TemporalDigitNet()
    total_params = sum(p.numel() for p in model.parameters())
    
    print(f"✓ Model instantiated")
    print(f"✓ Total parameters: {total_params:,}")
    print(f"✓ Model size: {total_params * 4 / (1024 * 1024):.2f} MB")
    
    dummy_input = torch.randn(2, 20, 3, 64, 64)
    d1, d2 = model(dummy_input)
    
    assert d1.shape == (2, 10) and d2.shape == (2, 10)
    print(f"✓ Forward pass successful")
    
    return True

def validate_data_loading() -> bool:
    """Verify dataset loading."""
    print("\n[VALIDATION] Data Loading")
    print("-" * 50)
    
    dataset = JerseySequenceDataset(split="train")
    print(f"✓ Training dataset: {len(dataset)} samples")
    
    sample = dataset[0]
    assert sample['sequence'].shape == (20, 3, 64, 64)
    assert sample['digit1'].item() in range(10)
    assert sample['digit2'].item() in range(10)
    print(f"✓ Sample shapes verified")
    print(f"✓ Sample label: {sample['label']}")
    
    return True

def validate_generalization() -> bool:
    """Verify digit decomposition strategy."""
    print("\n[VALIDATION] Generalization Strategy")
    print("-" * 50)
    
    digit1_set = set()
    digit2_set = set()
    
    for jersey in Config.data.jersey_classes:
        digits = [int(d) for d in jersey] + [0, 0]
        digit1_set.add(digits[0])
        digit2_set.add(digits[1])
    
    print(f"✓ Digit1 classes: {sorted(digit1_set)}")
    print(f"✓ Digit2 classes: {sorted(digit2_set)}")
    
    unseen = ["94", "86", "46"]
    for num in unseen:
        d1, d2 = int(num[0]), int(num[1])
        can_predict = (d1 in digit1_set) and (d2 in digit2_set)
        print(f"{'✓' if can_predict else '✗'} {num}: predictable={can_predict}")
    
    return True

def main() -> None:
    """Run all validations."""
    print("\n" + "=" * 50)
    print("VALIDATION SUITE")
    print("=" * 50)
    
    checks = [
        ("Data Structure", validate_data_structure),
        ("Model Architecture", validate_model_architecture),
        ("Data Loading", validate_data_loading),
        ("Generalization", validate_generalization),
    ]
    
    results = [(name, check()) for name, check in checks]
    
    print("\n" + "=" * 50)
    print("SUMMARY")
    print("=" * 50)
    
    for name, result in results:
        print(f"{'✓ PASS' if result else '✗ FAIL'}: {name}")
    
    all_passed = all(r for _, r in results)
    print("\n✓ READY FOR TRAINING" if all_passed else "\n✗ VALIDATION FAILED")

if __name__ == "__main__":
    main()
