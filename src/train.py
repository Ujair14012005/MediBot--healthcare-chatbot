"""
Training pipeline for the disease classification model.
Trains the model and saves all artifacts (model weights, encoders, NLP components).
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import numpy as np
import joblib
from pathlib import Path
from sklearn.model_selection import train_test_split

from .data_utils import (
    load_training_data,
    load_testing_data,
    build_symptom_vocabulary
)
from .model import DiseaseClassifier
from .nlp_engine import SymptomExtractor


# Paths
PROJECT_DIR = Path(__file__).parent.parent
MODELS_DIR = PROJECT_DIR / "models"


def train_model(
    epochs=100,
    batch_size=64,
    learning_rate=0.001,
    patience=10,
    val_split=0.2,
    device=None
):
    """
    Train the disease classification model.

    Args:
        epochs: Maximum number of training epochs
        batch_size: Batch size for training
        learning_rate: Initial learning rate
        patience: Early stopping patience
        val_split: Validation split ratio
        device: PyTorch device (auto-detected if None)

    Returns:
        model: Trained model
        history: Training history dict
    """
    # Set device
    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    # Load data
    print("\n[1/6] Loading training data...")
    X, y, symptom_names, label_encoder = load_training_data()
    print(f"  - Training samples: {len(X)}")
    print(f"  - Features (symptoms): {len(symptom_names)}")
    print(f"  - Classes (diseases): {len(label_encoder.classes_)}")

    # Split into train/val
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=val_split, random_state=42, stratify=y
    )
    print(f"  - Train/Val split: {len(X_train)}/{len(X_val)}")

    # Create data loaders
    train_dataset = TensorDataset(
        torch.FloatTensor(X_train),
        torch.LongTensor(y_train)
    )
    val_dataset = TensorDataset(
        torch.FloatTensor(X_val),
        torch.LongTensor(y_val)
    )

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)

    # Initialize model
    print("\n[2/6] Initializing model...")
    model = DiseaseClassifier(
        input_dim=len(symptom_names),
        num_classes=len(label_encoder.classes_)
    ).to(device)

    # Count parameters
    params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"  - Trainable parameters: {params:,}")

    # Loss and optimizer
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode="min", factor=0.5, patience=5
    )

    # Training loop
    print("\n[3/6] Training model...")
    history = {"train_loss": [], "val_loss": [], "val_acc": []}
    best_val_loss = float("inf")
    best_model_state = None
    patience_counter = 0

    for epoch in range(epochs):
        # Training phase
        model.train()
        train_loss = 0.0
        for batch_X, batch_y in train_loader:
            batch_X, batch_y = batch_X.to(device), batch_y.to(device)

            optimizer.zero_grad()
            outputs = model(batch_X)
            loss = criterion(outputs, batch_y)
            loss.backward()
            optimizer.step()

            train_loss += loss.item() * batch_X.size(0)

        train_loss /= len(train_loader.dataset)

        # Validation phase
        model.eval()
        val_loss = 0.0
        correct = 0
        total = 0

        with torch.no_grad():
            for batch_X, batch_y in val_loader:
                batch_X, batch_y = batch_X.to(device), batch_y.to(device)

                outputs = model(batch_X)
                loss = criterion(outputs, batch_y)
                val_loss += loss.item() * batch_X.size(0)

                _, predicted = torch.max(outputs, 1)
                total += batch_y.size(0)
                correct += (predicted == batch_y).sum().item()

        val_loss /= len(val_loader.dataset)
        val_acc = correct / total

        history["train_loss"].append(train_loss)
        history["val_loss"].append(val_loss)
        history["val_acc"].append(val_acc)

        # Learning rate scheduling
        scheduler.step(val_loss)

        # Early stopping check
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            best_model_state = model.state_dict().copy()
            patience_counter = 0
        else:
            patience_counter += 1

        # Print progress
        if (epoch + 1) % 10 == 0 or epoch == 0:
            print(f"  Epoch {epoch+1:3d}/{epochs}: "
                  f"train_loss={train_loss:.4f}, "
                  f"val_loss={val_loss:.4f}, "
                  f"val_acc={val_acc:.4f}")

        if patience_counter >= patience:
            print(f"  Early stopping at epoch {epoch+1}")
            break

    # Restore best model
    model.load_state_dict(best_model_state)

    return model, history, symptom_names, label_encoder


def evaluate_on_test_set(model, label_encoder, device=None):
    """
    Evaluate the trained model on the held-out test set.
    """
    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    print("\n[4/6] Evaluating on test set...")
    X_test, y_test = load_testing_data(label_encoder)

    model.eval()
    with torch.no_grad():
        X_tensor = torch.FloatTensor(X_test).to(device)
        outputs = model(X_tensor)
        _, predicted = torch.max(outputs, 1)
        predicted = predicted.cpu().numpy()

    accuracy = (predicted == y_test).sum() / len(y_test)
    print(f"  - Test accuracy: {accuracy:.4f} ({int(accuracy * len(y_test))}/{len(y_test)})")

    return accuracy


def save_artifacts(model, symptom_names, label_encoder):
    """
    Save all model artifacts to the models/ directory.
    """
    print("\n[5/6] Saving model artifacts...")
    MODELS_DIR.mkdir(exist_ok=True)

    # Save model weights
    torch.save(model.state_dict(), MODELS_DIR / "disease_model.pth")
    print(f"  - Saved: {MODELS_DIR / 'disease_model.pth'}")

    # Save label encoder
    joblib.dump(label_encoder, MODELS_DIR / "label_encoder.pkl")
    print(f"  - Saved: {MODELS_DIR / 'label_encoder.pkl'}")

    # Save symptom names list
    joblib.dump(symptom_names, MODELS_DIR / "symptom_list.pkl")
    print(f"  - Saved: {MODELS_DIR / 'symptom_list.pkl'}")

    # Build and save NLP components
    print("\n[6/6] Building NLP components...")
    symptom_vocab, _ = build_symptom_vocabulary()
    print(f"  - Symptom vocabulary size: {len(symptom_vocab)}")

    # Create and save the symptom extractor's vectorizer
    extractor = SymptomExtractor(symptom_vocab, symptom_names)

    joblib.dump(extractor.vectorizer, MODELS_DIR / "tfidf_vectorizer.pkl")
    print(f"  - Saved: {MODELS_DIR / 'tfidf_vectorizer.pkl'}")

    joblib.dump(list(symptom_vocab), MODELS_DIR / "symptom_vocabulary.pkl")
    print(f"  - Saved: {MODELS_DIR / 'symptom_vocabulary.pkl'}")

    print("\nAll artifacts saved successfully!")


def main():
    """
    Main training entry point.
    """
    print("=" * 60)
    print("Medical Diagnosis Chatbot - Training Pipeline")
    print("=" * 60)

    # Train model
    model, history, symptom_names, label_encoder = train_model(
        epochs=100,
        batch_size=64,
        learning_rate=0.001,
        patience=15
    )

    # Evaluate on test set
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    test_acc = evaluate_on_test_set(model, label_encoder, device)

    # Save artifacts
    save_artifacts(model, symptom_names, label_encoder)

    print("\n" + "=" * 60)
    print("Training complete!")
    print(f"Final validation accuracy: {history['val_acc'][-1]:.4f}")
    print(f"Test accuracy: {test_acc:.4f}")
    print("=" * 60)


if __name__ == "__main__":
    main()
