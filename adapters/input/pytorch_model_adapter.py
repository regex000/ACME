"""Input adapter: Model training implementation."""

import json
import torch
import torch.nn as nn
import torch.optim as optim
from torch.optim.lr_scheduler import ReduceLROnPlateau
from config.settings import Config
from core.ports import ModelPort
from adapters.input.model_architecture import TemporalDigitNet

class PyTorchModelAdapter(ModelPort):
    """Adapter implementing ModelPort using PyTorch."""
    
    def __init__(self, device: str = "cpu"):
        self.device = device
        self.model = TemporalDigitNet().to(device)
        cfg = Config.training
        
        self.optimizer = optim.Adam(self.model.parameters(), lr=cfg.learning_rate)
        self.scheduler = ReduceLROnPlateau(self.optimizer, mode='min', 
                                          factor=0.5, patience=cfg.lr_scheduler_patience)
        self.criterion = nn.CrossEntropyLoss()
        self.history = {'train_loss': [], 'val_loss': [], 'val_acc': []}
    
    def train(self, train_loader, val_loader) -> dict:
        cfg = Config.training
        best_val_loss = float('inf')
        patience_counter = 0
        
        for epoch in range(cfg.epochs):
            train_loss = self._train_epoch(train_loader)
            val_loss, val_acc = self._validate(val_loader)
            
            self.history['train_loss'].append(train_loss)
            self.history['val_loss'].append(val_loss)
            self.history['val_acc'].append(val_acc)
            
            print(f"Epoch {epoch+1}/{cfg.epochs} | Train: {train_loss:.4f} | "
                  f"Val: {val_loss:.4f} | Acc: {val_acc:.4f}")
            
            self.scheduler.step(val_loss)
            
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                patience_counter = 0
                torch.save(self.model.state_dict(), str(Config.paths.model))
            else:
                patience_counter += 1
                if patience_counter >= cfg.early_stop_patience:
                    print("Early stopping triggered")
                    break
        
        self.model.load_state_dict(torch.load(str(Config.paths.model)))
        return self.history
    
    def _train_epoch(self, loader) -> float:
        self.model.train()
        total_loss = 0.0
        
        for batch in loader:
            seq = batch['sequence'].to(self.device)
            d1, d2 = batch['digit1'].to(self.device), batch['digit2'].to(self.device)
            
            self.optimizer.zero_grad()
            pred1, pred2 = self.model(seq)
            loss = self.criterion(pred1, d1) + self.criterion(pred2, d2)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
            self.optimizer.step()
            
            total_loss += loss.item()
        
        return total_loss / len(loader)
    
    def _validate(self, loader) -> tuple:
        self.model.eval()
        total_loss, correct, total = 0.0, 0, 0
        
        with torch.no_grad():
            for batch in loader:
                seq = batch['sequence'].to(self.device)
                d1, d2 = batch['digit1'].to(self.device), batch['digit2'].to(self.device)
                
                pred1, pred2 = self.model(seq)
                loss = self.criterion(pred1, d1) + self.criterion(pred2, d2)
                total_loss += loss.item()
                
                correct += (pred1.argmax(1) == d1).sum().item()
                correct += (pred2.argmax(1) == d2).sum().item()
                total += d1.size(0) * 2
        
        return total_loss / len(loader), correct / total
    
    def predict(self, sequence: torch.Tensor) -> tuple:
        with torch.no_grad():
            seq = sequence.unsqueeze(0).to(self.device)
            pred1, pred2 = self.model(seq)
            
            d1 = pred1.argmax(1).item()
            d2 = pred2.argmax(1).item()
            
            conf1 = torch.softmax(pred1, 1)[0, d1].item()
            conf2 = torch.softmax(pred2, 1)[0, d2].item()
            
            return f"{d1}{d2}", (conf1 + conf2) / 2
    
    def evaluate(self, loader) -> tuple:
        self.model.eval()
        results = {'correct': 0, 'total': 0, 'predictions': []}
        
        with torch.no_grad():
            for batch in loader:
                seq = batch['sequence'].to(self.device)
                d1_batch = batch['digit1'].to(self.device)
                d2_batch = batch['digit2'].to(self.device)
                labels = batch['label']
                
                pred1, pred2 = self.model(seq)
                pred_d1_batch = pred1.argmax(1)
                pred_d2_batch = pred2.argmax(1)
                
                # Process each item in the batch
                for i in range(seq.size(0)):
                    d1 = d1_batch[i].item()
                    d2 = d2_batch[i].item()
                    pred_d1 = pred_d1_batch[i].item()
                    pred_d2 = pred_d2_batch[i].item()
                    label = labels[i]
                    
                    predicted = f"{pred_d1}{pred_d2}"
                    correct = (pred_d1 == d1) and (pred_d2 == d2)
                    
                    results['correct'] += int(correct)
                    results['total'] += 1
                    results['predictions'].append({
                        'predicted': predicted,
                        'actual': label,
                        'correct': correct
                    })
        
        accuracy = results['correct'] / results['total']
        return accuracy, results
