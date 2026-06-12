from typing import List


def update_sentiment_ema(
    current_avg: float,
    new_score: float,
    alpha: float = 0.3
) -> float:
    """
    Update exponential moving average for sentiment.
    
    EMA formula: EMA_new = alpha * new_score + (1 - alpha) * EMA_old
    
    Args:
        current_avg: Current EMA value
        new_score: New sentiment score (-1.0 to 1.0)
        alpha: Smoothing factor (0.0 to 1.0, higher = more weight on recent)
    
    Returns:
        Updated EMA
    """
    return alpha * new_score + (1 - alpha) * current_avg


def calculate_churn_risk(
    sentiment_history: List[float],
    unanswered_count: int = 0
) -> float:
    """
    Calculate churn risk score based on sentiment trend.
    
    Args:
        sentiment_history: List of recent sentiment scores (most recent last)
        unanswered_count: Number of unanswered emails
    
    Returns:
        Churn risk score (0.0 to 1.0)
    """
    if not sentiment_history:
        return 0.0
    
    # Check for consecutive negative
    consecutive_negative = 0
    for score in reversed(sentiment_history):
        if score < -0.3:
            consecutive_negative += 1
        else:
            break
    
    # Base risk from average sentiment
    avg_sentiment = sum(sentiment_history[-5:]) / min(len(sentiment_history), 5)
    
    # Normalize to 0-1 scale (sentiment is -1 to 1)
    base_risk = max(0.0, -avg_sentiment)  # Negative sentiment = higher risk
    
    # Boost for consecutive negative
    consecutive_boost = min(consecutive_negative * 0.15, 0.45)
    
    # Boost for unanswered emails
    unanswered_boost = min(unanswered_count * 0.10, 0.30)
    
    total_risk = min(base_risk + consecutive_boost + unanswered_boost, 1.0)
    
    return total_risk


def should_trigger_escalation(
    sentiment_history: List[float],
    threshold: float = -0.3,
    consecutive_count: int = 3
) -> bool:
    """
    Determine if sentiment trend should trigger escalation.
    
    Args:
        sentiment_history: Recent sentiment scores
        threshold: Sentiment threshold for concern
        consecutive_count: Number of consecutive negative emails to trigger
    
    Returns:
        True if escalation should be triggered
    """
    if len(sentiment_history) < consecutive_count:
        return False
    
    recent = sentiment_history[-consecutive_count:]
    return all(score < threshold for score in recent)
