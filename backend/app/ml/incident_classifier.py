import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
import numpy as np
from typing import Dict, Tuple
import logging
from pathlib import Path
from app.config import settings

logger = logging.getLogger(__name__)


class IncidentClassifier:
    """
    Image classifier for pollution incidents using pre-trained ResNet50
    Fine-tuned for pollution-specific categories
    """

    INCIDENT_CLASSES = [
        "garbage_burning",
        "road_dust",
        "vehicle_emissions",
        "industrial_smoke",
        "firecracker_smoke",
        "construction_dust",
        "other"
    ]

    def __init__(self, model_path: str = None):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = self._build_model()
        self.transform = self._get_transforms()

        if model_path and Path(model_path).exists():
            self._load_weights(model_path)
        else:
            logger.warning("No pre-trained weights found. Using base ResNet50.")

    def _build_model(self) -> nn.Module:
        """
        Build the classification model using pre-trained ResNet50

        Returns:
            PyTorch model
        """
        # Load pre-trained ResNet50
        model = models.resnet50(pretrained=True)

        # Replace final fully connected layer
        num_features = model.fc.in_features
        model.fc = nn.Sequential(
            nn.Linear(num_features, 512),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(512, len(self.INCIDENT_CLASSES))
        )

        model = model.to(self.device)
        model.eval()

        return model

    def _get_transforms(self):
        """
        Get image preprocessing transforms

        Returns:
            torchvision transforms
        """
        return transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])

    def _load_weights(self, model_path: str):
        """
        Load pre-trained weights

        Args:
            model_path: Path to model weights
        """
        try:
            checkpoint = torch.load(model_path, map_location=self.device)
            self.model.load_state_dict(checkpoint['model_state_dict'])
            logger.info(f"Loaded model weights from {model_path}")
        except Exception as e:
            logger.error(f"Error loading model weights: {str(e)}")

    def classify_image(self, image_path: str) -> Dict:
        """
        Classify a pollution incident image

        Args:
            image_path: Path to image file

        Returns:
            Dictionary with predicted class and confidence
        """
        try:
            # Load and preprocess image
            image = Image.open(image_path).convert('RGB')
            image_tensor = self.transform(image).unsqueeze(0).to(self.device)

            # Predict
            with torch.no_grad():
                outputs = self.model(image_tensor)
                probabilities = torch.nn.functional.softmax(outputs, dim=1)
                confidence, predicted = torch.max(probabilities, 1)

            predicted_class = self.INCIDENT_CLASSES[predicted.item()]
            confidence_score = confidence.item()

            # Get top 3 predictions
            top_probs, top_indices = torch.topk(probabilities, k=min(3, len(self.INCIDENT_CLASSES)))
            top_predictions = [
                {
                    "class": self.INCIDENT_CLASSES[idx.item()],
                    "confidence": prob.item()
                }
                for prob, idx in zip(top_probs[0], top_indices[0])
            ]

            return {
                "predicted_class": predicted_class,
                "confidence": confidence_score,
                "top_predictions": top_predictions,
                "all_probabilities": {
                    cls: prob.item()
                    for cls, prob in zip(self.INCIDENT_CLASSES, probabilities[0])
                }
            }

        except Exception as e:
            logger.error(f"Error classifying image: {str(e)}")
            return {
                "predicted_class": "other",
                "confidence": 0.0,
                "error": str(e)
            }

    def classify_from_bytes(self, image_bytes: bytes) -> Dict:
        """
        Classify image from bytes

        Args:
            image_bytes: Image data as bytes

        Returns:
            Dictionary with predicted class and confidence
        """
        try:
            from io import BytesIO

            image = Image.open(BytesIO(image_bytes)).convert('RGB')
            image_tensor = self.transform(image).unsqueeze(0).to(self.device)

            with torch.no_grad():
                outputs = self.model(image_tensor)
                probabilities = torch.nn.functional.softmax(outputs, dim=1)
                confidence, predicted = torch.max(probabilities, 1)

            predicted_class = self.INCIDENT_CLASSES[predicted.item()]
            confidence_score = confidence.item()

            return {
                "predicted_class": predicted_class,
                "confidence": confidence_score
            }

        except Exception as e:
            logger.error(f"Error classifying image from bytes: {str(e)}")
            return {
                "predicted_class": "other",
                "confidence": 0.0,
                "error": str(e)
            }

    def get_severity_from_class(self, incident_class: str) -> str:
        """
        Estimate severity level from incident class

        Args:
            incident_class: Incident class name

        Returns:
            Severity level (low, moderate, high, critical)
        """
        severity_mapping = {
            "garbage_burning": "high",
            "road_dust": "moderate",
            "vehicle_emissions": "moderate",
            "industrial_smoke": "high",
            "firecracker_smoke": "moderate",
            "construction_dust": "moderate",
            "other": "low"
        }

        return severity_mapping.get(incident_class, "moderate")

    def save_model(self, save_path: str):
        """
        Save model weights

        Args:
            save_path: Path to save model
        """
        try:
            torch.save({
                'model_state_dict': self.model.state_dict(),
                'classes': self.INCIDENT_CLASSES
            }, save_path)
            logger.info(f"Model saved to {save_path}")
        except Exception as e:
            logger.error(f"Error saving model: {str(e)}")


# Initialize global classifier instance
_classifier_instance = None


def get_incident_classifier() -> IncidentClassifier:
    """
    Get or create incident classifier instance (singleton pattern)

    Returns:
        IncidentClassifier instance
    """
    global _classifier_instance

    if _classifier_instance is None:
        model_path = Path(settings.INCIDENT_CLASSIFIER_PATH) / "model.pth"
        if model_path.exists():
            _classifier_instance = IncidentClassifier(str(model_path))
        else:
            _classifier_instance = IncidentClassifier()

    return _classifier_instance
