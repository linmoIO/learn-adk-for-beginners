"""
Function Tools examples.

This module provides two simple synchronous tools:
- get_weather_report: returns mock weather for two cities
- analyze_sentiment: minimal keyword-based sentiment analysis
"""

from typing import Dict


def get_weather_report(city: str) -> Dict:
    """Retrieve mock weather for a given city.

    Returns:
        dict: A dict containing 'status' ('success' or 'error').
              On success, includes 'report'; on error, 'error_message'.
    """
    city_l = city.strip().lower()
    if city_l == "london":
        return {
            "status": "success",
            "report": "The current weather in London is cloudy with a temperature of 18 deg C and a chance of rain.",
        }
    elif city_l == "paris":
        return {
            "status": "success",
            "report": "The weather in Paris is sunny with a temperature of 25 deg C.",
        }
    else:
        return {
            "status": "error",
            "error_message": f"Weather information for '{city}' is not available.",
        }


def analyze_sentiment(text: str) -> Dict:
    """Analyze sentiment with minimal keyword rules.

    Returns:
        dict: Contains 'sentiment' ('positive'/'negative'/'neutral') and 'confidence'.
    """
    t = text.strip().lower()
    if any(k in t for k in ["good", "great", "sunny", "like"]):
        return {"sentiment": "positive", "confidence": 0.8}
    if any(k in t for k in ["bad", "rain", "hate", "terrible"]):
        return {"sentiment": "negative", "confidence": 0.7}
    return {"sentiment": "neutral", "confidence": 0.6}
