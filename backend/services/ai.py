"""
Azure AI Services:
 - Computer Vision: auto-tag images
 - Language: sentiment analysis on comments
"""

import json
from config import cfg


class AIService:
    def __init__(self):
        self.vision_ok = bool(cfg.AZURE_VISION_KEY and cfg.AZURE_VISION_ENDPOINT)
        self.lang_ok = bool(cfg.AZURE_LANGUAGE_KEY and cfg.AZURE_LANGUAGE_ENDPOINT)

        if self.vision_ok:
            from azure.ai.vision.imageanalysis import ImageAnalysisClient
            from azure.core.credentials import AzureKeyCredential
            self._vision = ImageAnalysisClient(
                endpoint=cfg.AZURE_VISION_ENDPOINT,
                credential=AzureKeyCredential(cfg.AZURE_VISION_KEY),
            )
            print("✅ Azure Vision connected")
        else:
            print("⚠️  Azure Vision not configured")

        if self.lang_ok:
            from azure.ai.textanalytics import TextAnalyticsClient
            from azure.core.credentials import AzureKeyCredential
            self._lang = TextAnalyticsClient(
                endpoint=cfg.AZURE_LANGUAGE_ENDPOINT,
                credential=AzureKeyCredential(cfg.AZURE_LANGUAGE_KEY),
            )
            print("✅ Azure Language connected")
        else:
            print("⚠️  Azure Language not configured")

    def tag_image(self, image_url: str):
        """Returns (tags_list, caption_string)"""
        if not self.vision_ok:
            return [], ""
        try:
            from azure.ai.vision.imageanalysis.models import VisualFeatures
            result = self._vision.analyze_from_url(
                image_url=image_url,
                visual_features=[VisualFeatures.TAGS, VisualFeatures.CAPTION],
            )
            tags = [t.name for t in (result.tags.list if result.tags else []) if t.confidence > 0.65]
            caption = result.caption.text if result.caption else ""
            return tags, caption
        except Exception as e:
            print(f"Vision error: {e}")
            return [], ""

    def sentiment(self, text: str):
        """Returns (label, score) e.g. ('positive', 0.95)"""
        if not self.lang_ok or not text:
            return "neutral", 0.5
        try:
            docs = self._lang.analyze_sentiment([text])
            d = docs[0]
            if d.is_error:
                return "neutral", 0.5
            return d.sentiment, float(getattr(d.confidence_scores, d.sentiment, 0.5))
        except Exception as e:
            print(f"Sentiment error: {e}")
            return "neutral", 0.5


ai_svc = AIService()
