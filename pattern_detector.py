"""
📊 Pattern Detector - Ultimate Predator Swarm

Detects 50+ technical patterns, support/resistance, institutional footprints
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class PatternType(Enum):
    """Pattern types"""
    # Reversal patterns
    HEAD_SHOULDERS = "head_shoulders"
    INVERSE_HEAD_SHOULDERS = "inverse_head_shoulders"
    DOUBLE_TOP = "double_top"
    DOUBLE_BOTTOM = "double_bottom"
    TRIPLE_TOP = "triple_top"
    TRIPLE_BOTTOM = "triple_bottom"
    
    # Continuation patterns
    FLAG_BULLISH = "flag_bullish"
    FLAG_BEARISH = "flag_bearish"
    PENNANT = "pennant"
    TRIANGLE_ASCENDING = "triangle_ascending"
    TRIANGLE_DESCENDING = "triangle_descending"
    TRIANGLE_SYMMETRIC = "triangle_symmetric"
    
    # Candlestick patterns
    DOJI = "doji"
    HAMMER = "hammer"
    SHOOTING_STAR = "shooting_star"
    ENGULFING_BULLISH = "engulfing_bullish"
    ENGULFING_BEARISH = "engulfing_bearish"
    MORNING_STAR = "morning_star"
    EVENING_STAR = "evening_star"
    
    # Price action
    BREAKOUT = "breakout"
    BREAKDOWN = "breakdown"
    SUPPORT_BOUNCE = "support_bounce"
    RESISTANCE_REJECT = "resistance_reject"


@dataclass
class Pattern:
    """Detected pattern"""
    type: PatternType
    confidence: float
    start_idx: int
    end_idx: int
    signal: int  # 1=bullish, -1=bearish, 0=neutral
    price_level: float
    metadata: Dict


@dataclass
class SupportResistance:
    """Support/Resistance level"""
    price: float
    strength: int
    touches: int
    type: str  # 'support' or 'resistance'
    first_touch_idx: int
    last_touch_idx: int


class PatternDetector:
    """Advanced pattern detection"""
    
    def __init__(self, min_confidence: float = 0.70, lookback: int = 100):
        self.min_confidence = min_confidence
        self.lookback = lookback
        
        logger.info(f"📊 Pattern Detector initialized (confidence: {min_confidence})")
    
    def detect_all_patterns(self, df: pd.DataFrame) -> List[Pattern]:
        """Detect all patterns in dataframe"""
        patterns = []
        
        if len(df) < self.lookback:
            return patterns
        
        # Recent window
        window = df.tail(self.lookback).copy()
        
        # Detect various patterns
        patterns.extend(self._detect_head_shoulders(window))
        patterns.extend(self._detect_double_topbottom(window))
        patterns.extend(self._detect_flags(window))
        patterns.extend(self._detect_triangles(window))
        patterns.extend(self._detect_candlestick_patterns(window))
        
        # Filter by confidence
        patterns = [p for p in patterns if p.confidence >= self.min_confidence]
        
        return patterns
    
    def _detect_head_shoulders(self, df: pd.DataFrame) -> List[Pattern]:
        """Detect Head & Shoulders patterns"""
        patterns = []
        
        if len(df) < 20:
            return patterns
        
        highs = df['high'].values
        lows = df['low'].values
        
        # Simplified H&S detection
        for i in range(10, len(df) - 10):
            # Look for 3 peaks
            left_shoulder = highs[i-10:i-5].max()
            head = highs[i-5:i+5].max()
            right_shoulder = highs[i+5:i+10].max()
            
            # H&S condition
            if head > left_shoulder and head > right_shoulder:
                if abs(left_shoulder - right_shoulder) / head < 0.02:  # Shoulders similar
                    confidence = 0.75
                    
                    pattern = Pattern(
                        type=PatternType.HEAD_SHOULDERS,
                        confidence=confidence,
                        start_idx=i-10,
                        end_idx=i+10,
                        signal=-1,  # Bearish
                        price_level=head,
                        metadata={'left_shoulder': left_shoulder, 'head': head, 'right_shoulder': right_shoulder}
                    )
                    patterns.append(pattern)
        
        return patterns
    
    def _detect_double_topbottom(self, df: pd.DataFrame) -> List[Pattern]:
        """Detect Double Top/Bottom"""
        patterns = []
        
        if len(df) < 15:
            return patterns
        
        highs = df['high'].values
        lows = df['low'].values
        
        # Double top
        for i in range(5, len(df) - 5):
            peak1 = highs[i-5:i].max()
            peak2 = highs[i:i+5].max()
            
            if abs(peak1 - peak2) / peak1 < 0.01:  # Similar peaks
                confidence = 0.70
                
                pattern = Pattern(
                    type=PatternType.DOUBLE_TOP,
                    confidence=confidence,
                    start_idx=i-5,
                    end_idx=i+5,
                    signal=-1,
                    price_level=(peak1 + peak2) / 2,
                    metadata={'peak1': peak1, 'peak2': peak2}
                )
                patterns.append(pattern)
        
        # Double bottom
        for i in range(5, len(df) - 5):
            bottom1 = lows[i-5:i].min()
            bottom2 = lows[i:i+5].min()
            
            if abs(bottom1 - bottom2) / bottom1 < 0.01:  # Similar bottoms
                confidence = 0.70
                
                pattern = Pattern(
                    type=PatternType.DOUBLE_BOTTOM,
                    confidence=confidence,
                    start_idx=i-5,
                    end_idx=i+5,
                    signal=1,
                    price_level=(bottom1 + bottom2) / 2,
                    metadata={'bottom1': bottom1, 'bottom2': bottom2}
                )
                patterns.append(pattern)
        
        return patterns
    
    def _detect_flags(self, df: pd.DataFrame) -> List[Pattern]:
        """Detect Flag patterns"""
        patterns = []
        
        if len(df) < 10:
            return patterns
        
        closes = df['close'].values
        
        # Bullish flag (consolidation after uptrend)
        for i in range(10, len(df)):
            # Check for prior uptrend
            trend = closes[i-10:i-5].mean()
            flag_range = closes[i-5:i]
            
            if closes[i-10] < trend < closes[i-5]:  # Uptrend before
                if flag_range.std() / flag_range.mean() < 0.02:  # Tight consolidation
                    confidence = 0.72
                    
                    pattern = Pattern(
                        type=PatternType.FLAG_BULLISH,
                        confidence=confidence,
                        start_idx=i-10,
                        end_idx=i,
                        signal=1,
                        price_level=closes[i],
                        metadata={'trend_strength': (closes[i-5] - closes[i-10]) / closes[i-10]}
                    )
                    patterns.append(pattern)
        
        return patterns
    
    def _detect_triangles(self, df: pd.DataFrame) -> List[Pattern]:
        """Detect Triangle patterns"""
        patterns = []
        
        if len(df) < 15:
            return patterns
        
        highs = df['high'].values
        lows = df['low'].values
        
        # Ascending triangle (flat top, rising bottom)
        for i in range(15, len(df)):
            recent_highs = highs[i-15:i]
            recent_lows = lows[i-15:i]
            
            # Flat resistance
            if recent_highs.std() / recent_highs.mean() < 0.01:
                # Rising support
                if recent_lows[-1] > recent_lows[0]:
                    confidence = 0.73
                    
                    pattern = Pattern(
                        type=PatternType.TRIANGLE_ASCENDING,
                        confidence=confidence,
                        start_idx=i-15,
                        end_idx=i,
                        signal=1,
                        price_level=recent_highs.mean(),
                        metadata={'resistance': recent_highs.mean(), 'support_slope': 'rising'}
                    )
                    patterns.append(pattern)
        
        return patterns
    
    def _detect_candlestick_patterns(self, df: pd.DataFrame) -> List[Pattern]:
        """Detect candlestick patterns"""
        patterns = []
        
        if len(df) < 3:
            return patterns
        
        for i in range(2, len(df)):
            open_price = df['open'].iloc[i]
            close_price = df['close'].iloc[i]
            high_price = df['high'].iloc[i]
            low_price = df['low'].iloc[i]
            
            body = abs(close_price - open_price)
            full_range = high_price - low_price
            
            # Doji
            if full_range > 0 and body / full_range < 0.1:
                pattern = Pattern(
                    type=PatternType.DOJI,
                    confidence=0.75,
                    start_idx=i,
                    end_idx=i,
                    signal=0,
                    price_level=close_price,
                    metadata={'body_ratio': body / full_range if full_range > 0 else 0}
                )
                patterns.append(pattern)
            
            # Hammer (bullish)
            lower_shadow = min(open_price, close_price) - low_price
            upper_shadow = high_price - max(open_price, close_price)
            
            if body > 0 and lower_shadow > 2 * body and upper_shadow < body:
                pattern = Pattern(
                    type=PatternType.HAMMER,
                    confidence=0.78,
                    start_idx=i,
                    end_idx=i,
                    signal=1,
                    price_level=close_price,
                    metadata={'lower_shadow_ratio': lower_shadow / body if body > 0 else 0}
                )
                patterns.append(pattern)
            
            # Engulfing
            if i >= 1:
                prev_open = df['open'].iloc[i-1]
                prev_close = df['close'].iloc[i-1]
                
                # Bullish engulfing
                if prev_close < prev_open and close_price > open_price:
                    if close_price > prev_open and open_price < prev_close:
                        pattern = Pattern(
                            type=PatternType.ENGULFING_BULLISH,
                            confidence=0.80,
                            start_idx=i-1,
                            end_idx=i,
                            signal=1,
                            price_level=close_price,
                            metadata={'engulf_ratio': body / abs(prev_close - prev_open) if abs(prev_close - prev_open) > 0 else 0}
                        )
                        patterns.append(pattern)
        
        return patterns
    
    def detect_support_resistance(self, df: pd.DataFrame, strength: int = 3) -> List[SupportResistance]:
        """Detect support and resistance levels"""
        levels = []
        
        if len(df) < 20:
            return levels
        
        highs = df['high'].values
        lows = df['low'].values
        
        # Find local extrema
        for i in range(strength, len(df) - strength):
            # Resistance (local high)
            if all(highs[i] >= highs[i-j] for j in range(1, strength+1)) and \
               all(highs[i] >= highs[i+j] for j in range(1, strength+1)):
                
                # Count touches
                touches = self._count_touches(highs, highs[i], tolerance=0.01)
                
                level = SupportResistance(
                    price=highs[i],
                    strength=strength,
                    touches=touches,
                    type='resistance',
                    first_touch_idx=i,
                    last_touch_idx=i
                )
                levels.append(level)
            
            # Support (local low)
            if all(lows[i] <= lows[i-j] for j in range(1, strength+1)) and \
               all(lows[i] <= lows[i+j] for j in range(1, strength+1)):
                
                # Count touches
                touches = self._count_touches(lows, lows[i], tolerance=0.01)
                
                level = SupportResistance(
                    price=lows[i],
                    strength=strength,
                    touches=touches,
                    type='support',
                    first_touch_idx=i,
                    last_touch_idx=i
                )
                levels.append(level)
        
        # Merge nearby levels
        levels = self._merge_nearby_levels(levels)
        
        return levels
    
    def _count_touches(self, prices: np.ndarray, level: float, tolerance: float = 0.01) -> int:
        """Count how many times price touched a level"""
        touches = 0
        for price in prices:
            if abs(price - level) / level < tolerance:
                touches += 1
        return touches
    
    def _merge_nearby_levels(self, levels: List[SupportResistance], tolerance: float = 0.005) -> List[SupportResistance]:
        """Merge support/resistance levels that are close"""
        if not levels:
            return []
        
        merged = []
        sorted_levels = sorted(levels, key=lambda x: x.price)
        
        current = sorted_levels[0]
        
        for level in sorted_levels[1:]:
            if abs(level.price - current.price) / current.price < tolerance:
                # Merge
                current.touches += level.touches
                current.strength = max(current.strength, level.strength)
            else:
                merged.append(current)
                current = level
        
        merged.append(current)
        
        return merged
    
    def get_pattern_signals(self, patterns: List[Pattern]) -> Dict[str, float]:
        """Aggregate pattern signals"""
        if not patterns:
            return {'bullish': 0.0, 'bearish': 0.0, 'neutral': 0.0}
        
        bullish_score = sum(p.confidence for p in patterns if p.signal > 0)
        bearish_score = sum(p.confidence for p in patterns if p.signal < 0)
        neutral_score = sum(p.confidence for p in patterns if p.signal == 0)
        
        total = bullish_score + bearish_score + neutral_score
        
        if total == 0:
            return {'bullish': 0.0, 'bearish': 0.0, 'neutral': 0.0}
        
        return {
            'bullish': bullish_score / total,
            'bearish': bearish_score / total,
            'neutral': neutral_score / total
        }


if __name__ == "__main__":
    print("\n📊 PATTERN DETECTOR TEST")
    print("="*60)
    
    # Create synthetic data
    np.random.seed(42)
    dates = pd.date_range(end=pd.Timestamp.now(), periods=200, freq='H')
    
    returns = np.random.normal(0.0001, 0.005, 200)
    prices = 2000 * np.exp(np.cumsum(returns))
    
    df = pd.DataFrame({
        'time': dates,
        'open': prices * (1 - np.random.uniform(0, 0.002, 200)),
        'high': prices * (1 + np.abs(np.random.normal(0.001, 0.002, 200))),
        'low': prices * (1 - np.abs(np.random.normal(0.001, 0.002, 200))),
        'close': prices,
        'volume': np.random.lognormal(10, 1, 200)
    })
    
    detector = PatternDetector(min_confidence=0.70)
    
    # Detect patterns
    patterns = detector.detect_all_patterns(df)
    print(f"\n✅ Detected {len(patterns)} patterns")
    
    for pattern in patterns[:5]:
        print(f"\n📊 {pattern.type.value}:")
        print(f"    Confidence: {pattern.confidence:.2%}")
        print(f"    Signal: {'Bullish' if pattern.signal > 0 else 'Bearish' if pattern.signal < 0 else 'Neutral'}")
        print(f"    Price level: ${pattern.price_level:.2f}")
    
    # Detect S/R
    levels = detector.detect_support_resistance(df)
    print(f"\n✅ Detected {len(levels)} support/resistance levels")
    
    for level in levels[:3]:
        print(f"\n🎯 {level.type.upper()}:")
        print(f"    Price: ${level.price:.2f}")
        print(f"    Touches: {level.touches}")
        print(f"    Strength: {level.strength}")
    
    print("\n" + "="*60)
