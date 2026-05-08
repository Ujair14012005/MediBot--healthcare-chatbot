"""
PyTorch model for disease classification based on symptoms.
"""

import torch
import torch.nn as nn


class DiseaseClassifier(nn.Module):
    """
    A 4-layer feedforward neural network for multi-class disease classification.

    Architecture:
        Input (132 symptoms) -> 256 -> 128 -> 64 -> Output (41 diseases)

    Uses BatchNorm, ReLU activation, and Dropout for regularization.
    """

    def __init__(self, input_dim=132, num_classes=41, dropout_rate=0.3):
        """
        Initialize the disease classifier.

        Args:
            input_dim: Number of input features (symptoms) - default 132
            num_classes: Number of disease classes - default 41
            dropout_rate: Dropout probability for regularization
        """
        super(DiseaseClassifier, self).__init__()

        self.network = nn.Sequential(
            # Layer 1: 132 -> 256
            nn.Linear(input_dim, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(dropout_rate),

            # Layer 2: 256 -> 128
            nn.Linear(256, 128),
            nn.BatchNorm1d(128),
            nn.ReLU(),
            nn.Dropout(dropout_rate),

            # Layer 3: 128 -> 64
            nn.Linear(128, 64),
            nn.BatchNorm1d(64),
            nn.ReLU(),
            nn.Dropout(dropout_rate),

            # Output Layer: 64 -> 41
            nn.Linear(64, num_classes)
        )

    def forward(self, x):
        """
        Forward pass through the network.

        Args:
            x: Input tensor of shape (batch_size, input_dim)

        Returns:
            Logits tensor of shape (batch_size, num_classes)
        """
        return self.network(x)

    def predict_proba(self, x):
        """
        Get probability distribution over classes.

        Args:
            x: Input tensor of shape (batch_size, input_dim)

        Returns:
            Probability tensor of shape (batch_size, num_classes)
        """
        self.eval()
        with torch.no_grad():
            logits = self.forward(x)
            probabilities = torch.softmax(logits, dim=1)
        return probabilities

    def predict(self, x):
        """
        Get predicted class indices.

        Args:
            x: Input tensor of shape (batch_size, input_dim)

        Returns:
            Predicted class indices of shape (batch_size,)
        """
        probabilities = self.predict_proba(x)
        return torch.argmax(probabilities, dim=1)
