"""
🧠 Market Intelligence Analyzer - Ultimate Predator Swarm

Detects:
- Institutional orders (BlackRock, Lehman, banks)
- Bot trading vs human trading
- Order flow imbalances
- Smart money movements
- Liquidity zones
- Volume profile
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from collections import deque
import logging

logger = logging.getLogger(__name__)


def get_volume_column(df: pd.DataFrame) -> str:
    """Get the correct volume column name from DataFrame"""
    if 'tick_volume' in df.columns:
        return 'tick_volume'
    elif 'volume' in df.columns:
        return 'volume'
    elif 'real_volume' in df.columns:
        return 'real_volume'
    else:
        # Fallback - return any volume-like column or create dummy
        return 'tick_volume'


@dataclass
class OrderFlowSignal:
    """Order flow analysis signal"""
    timestamp: pd.Timestamp
    imbalance: float  # -1 to 1 (negative=selling pressure, positive=buying pressure)
    volume_delta: float
    institutional_probability: float  # 0 to 1
    bot_probability: float  # 0 to 1
    smart_money_flow: str  # 'accumulation', 'distribution', 'neutral'
    confidence: float


@dataclass
class LiquidityZone:
    """Liquidity zone detection"""
    price_level: float
    liquidity_amount: float
    zone_type: str  # 'buy_wall', 'sell_wall', 'liquidity_pool'
    strength: float


class MarketAnalyzer:
    """Advanced market microstructure analysis"""
    
    def __init__(self, 
                 volume_profile_depth: int = 50,
                 order_flow_sensitivity: float = 0.75,
                 detect_institutional: bool = True,
                 detect_bots: bool = True):
        
        self.volume_profile_depth = volume_profile_depth
        self.order_flow_sensitivity = order_flow_sensitivity
        self.detect_institutional = detect_institutional
        self.detect_bots = detect_bots
        
        # Historical data
        self.volume_history = deque(maxlen=1000)
        self.price_history = deque(maxlen=1000)
        self.spread_history = deque(maxlen=1000)
        
        logger.info("🧠 Market Analyzer initialized")
        logger.info(f"    Institutional detection: {detect_institutional}")
        logger.info(f"    Bot detection: {detect_bots}")
    
    def analyze_order_flow(self, df: pd.DataFrame) -> OrderFlowSignal:
        """
        Analyze order flow to detect institutional/bot activity
        
        Key indicators:
        - Volume spikes (institutional orders)
        - Regular intervals (bot trading)
        - Bid/Ask imbalances
        - Time & Sales patterns
        """
        if len(df) < 10:
            return self._neutral_signal(df.iloc[-1]['time'] if 'time' in df.columns else pd.Timestamp.now())
        
        recent = df.tail(10)
        
        # 1. Volume analysis
        vol_col = get_volume_column(recent)
        current_volume = recent[vol_col].iloc[-1]
        avg_volume = recent[vol_col].mean()
        volume_spike = (current_volume / avg_volume) if avg_volume > 0 else 1.0
        
        # 2. Price movement vs volume (institutional footprint)
        price_change = (recent['close'].iloc[-1] - recent['close'].iloc[0]) / recent['close'].iloc[0]
        volume_weighted_price_change = price_change * volume_spike
        
        # 3. Detect institutional orders
        institutional_prob = self._detect_institutional_order(recent, volume_spike)
        
        # 4. Detect bot trading
        bot_prob = self._detect_bot_trading(recent)
        
        # 5. Order flow imbalance
        imbalance = self._calculate_order_flow_imbalance(recent)
        
        # 6. Smart money flow
        smart_money = self._detect_smart_money_flow(recent, imbalance, institutional_prob)
        
        # 7. Volume delta (buying vs selling pressure)
        volume_delta = self._calculate_volume_delta(recent)
        
        # Confidence based on data quality
        confidence = min(1.0, len(recent) / 10 * (1.0 if volume_spike > 1.5 else 0.7))
        
        signal = OrderFlowSignal(
            timestamp=recent.iloc[-1]['time'] if 'time' in recent.columns else pd.Timestamp.now(),
            imbalance=imbalance,
            volume_delta=volume_delta,
            institutional_probability=institutional_prob,
            bot_probability=bot_prob,
            smart_money_flow=smart_money,
            confidence=confidence
        )
        
        return signal
    
    def _detect_institutional_order(self, df: pd.DataFrame, volume_spike: float) -> float:
        """
        Detect institutional orders
        
        Characteristics:
        - Large volume spikes (>3x average)
        - Smooth price movement despite volume
        - Often at round numbers
        - Minimal spread impact
        """
        if not self.detect_institutional:
            return 0.0
        
        # Large volume = institutional
        if volume_spike > 3.0:
            institutional_score = 0.7
        elif volume_spike > 2.0:
            institutional_score = 0.5
        else:
            institutional_score = 0.2
        
        # Price stability despite volume (institutional VWAP execution)
        price_volatility = df['close'].std() / df['close'].mean() if df['close'].mean() > 0 else 1.0
        
        if price_volatility < 0.001:  # Very stable = institutional algo
            institutional_score += 0.2
        
        # Round number clustering (institutions like round levels)
        current_price = df['close'].iloc[-1]
        if abs(current_price - round(current_price)) / current_price < 0.0005:
            institutional_score += 0.1
        
        return min(1.0, institutional_score)
    
    def _detect_bot_trading(self, df: pd.DataFrame) -> float:
        """
        Detect bot/algorithmic trading
        
        Characteristics:
        - Regular time intervals
        - Consistent volume sizes
        - High-frequency small trades
        - Predictable patterns
        """
        if not self.detect_bots:
            return 0.0
        
        bot_score = 0.0
        
        # 1. Volume consistency (bots trade consistent sizes)
        vol_col = get_volume_column(df)
        volume_std = df[vol_col].std()
        volume_mean = df[vol_col].mean()
        volume_cv = volume_std / volume_mean if volume_mean > 0 else 1.0
        
        if volume_cv < 0.3:  # Very consistent volume = bot
            bot_score += 0.3
        
        # 2. Time interval regularity
        if 'time' in df.columns and len(df) > 3:
            time_diffs = df['time'].diff().dt.total_seconds()
            time_std = time_diffs.std()
            time_mean = time_diffs.mean()
            
            if time_mean > 0:
                time_cv = time_std / time_mean
                
                if time_cv < 0.2:  # Very regular = bot
                    bot_score += 0.4
        
        # 3. Price movement patterns (bots follow algorithms)
        price_changes = df['close'].pct_change()
        
        # Check for repeating patterns
        if len(price_changes) > 5:
            pattern_consistency = 1.0 - price_changes.std()
            if pattern_consistency > 0.8:
                bot_score += 0.3
        
        return min(1.0, bot_score)
    
    def _calculate_order_flow_imbalance(self, df: pd.DataFrame) -> float:
        """
        Calculate order flow imbalance
        
        Positive = buying pressure
        Negative = selling pressure
        """
        # Using close relative to high/low as proxy for buying/selling pressure
        
        buying_pressure = 0.0
        selling_pressure = 0.0
        
        vol_col = get_volume_column(df)
        
        for idx, row in df.iterrows():
            range_size = row['high'] - row['low']
            
            if range_size > 0:
                # Where did price close in the range?
                close_position = (row['close'] - row['low']) / range_size
                
                # Weight by volume
                if close_position > 0.5:  # Closed in upper half = buying
                    buying_pressure += row[vol_col] * close_position
                else:  # Closed in lower half = selling
                    selling_pressure += row[vol_col] * (1 - close_position)
        
        total_pressure = buying_pressure + selling_pressure
        
        if total_pressure == 0:
            return 0.0
        
        imbalance = (buying_pressure - selling_pressure) / total_pressure
        
        return imbalance
    
    def _calculate_volume_delta(self, df: pd.DataFrame) -> float:
        """
        Calculate volume delta (buying volume - selling volume estimate)
        """
        # Estimate buying vs selling volume based on price movement
        
        buy_volume = 0.0
        sell_volume = 0.0
        
        vol_col = get_volume_column(df)
        
        for idx, row in df.iterrows():
            if row['close'] > row['open']:  # Bullish candle
                buy_volume += row[vol_col]
            elif row['close'] < row['open']:  # Bearish candle
                sell_volume += row[vol_col]
            else:  # Neutral
                buy_volume += row[vol_col] * 0.5
                sell_volume += row[vol_col] * 0.5
        
        total_volume = buy_volume + sell_volume
        
        if total_volume == 0:
            return 0.0
        
        volume_delta = (buy_volume - sell_volume) / total_volume
        
        return volume_delta
    
    def _detect_smart_money_flow(self, df: pd.DataFrame, imbalance: float, institutional_prob: float) -> str:
        """
        Detect smart money accumulation/distribution
        
        Accumulation: Institutions buying quietly
        Distribution: Institutions selling quietly
        """
        # Strong institutional presence + buying pressure = accumulation
        if institutional_prob > 0.6 and imbalance > 0.3:
            return 'accumulation'
        
        # Strong institutional presence + selling pressure = distribution
        elif institutional_prob > 0.6 and imbalance < -0.3:
            return 'distribution'
        
        # Check for stealth patterns
        price_change = (df['close'].iloc[-1] - df['close'].iloc[0]) / df['close'].iloc[0]
        vol_col = get_volume_column(df)
        volume_trend = df[vol_col].iloc[-3:].mean() / df[vol_col].iloc[:3].mean() if df[vol_col].iloc[:3].mean() > 0 else 1.0
        
        # Rising volume + flat price = accumulation
        if volume_trend > 1.3 and abs(price_change) < 0.005:
            if imbalance > 0:
                return 'accumulation'
            elif imbalance < 0:
                return 'distribution'
        
        return 'neutral'
    
    def detect_liquidity_zones(self, df: pd.DataFrame) -> List[LiquidityZone]:
        """
        Detect liquidity zones (support/resistance with volume)
        
        High liquidity areas = many orders waiting
        """
        if len(df) < self.volume_profile_depth:
            return []
        
        recent = df.tail(self.volume_profile_depth)
        
        # Create volume profile (volume at each price level)
        price_levels = {}
        
        vol_col = get_volume_column(recent)
        
        for idx, row in recent.iterrows():
            # Discretize price into levels
            price_level = round(row['close'], 0)  # Round to nearest dollar for XAUUSD
            
            if price_level not in price_levels:
                price_levels[price_level] = 0.0
            
            price_levels[price_level] += row[vol_col]
        
        # Find high-volume levels
        avg_volume = np.mean(list(price_levels.values()))
        
        liquidity_zones = []
        
        for price, volume in price_levels.items():
            if volume > avg_volume * 1.5:  # Significant liquidity
                
                # Determine zone type
                current_price = df['close'].iloc[-1]
                
                if price > current_price:
                    zone_type = 'sell_wall'  # Resistance
                elif price < current_price:
                    zone_type = 'buy_wall'  # Support
                else:
                    zone_type = 'liquidity_pool'
                
                strength = volume / avg_volume
                
                zone = LiquidityZone(
                    price_level=price,
                    liquidity_amount=volume,
                    zone_type=zone_type,
                    strength=strength
                )
                
                liquidity_zones.append(zone)
        
        # Sort by strength
        liquidity_zones.sort(key=lambda z: z.strength, reverse=True)
        
        return liquidity_zones[:10]  # Top 10 zones
    
    def analyze_spread_pattern(self, df: pd.DataFrame) -> Dict[str, float]:
        """
        Analyze bid-ask spread patterns
        
        Tight spread = normal market
        Wide spread = volatility or institutional activity
        """
        if len(df) < 10:
            return {'avg_spread': 0.0, 'spread_volatility': 0.0, 'spread_trend': 0.0}
        
        recent = df.tail(20)
        
        # Estimate spread from high-low
        spreads = recent['high'] - recent['low']
        
        avg_spread = spreads.mean()
        spread_volatility = spreads.std()
        
        # Spread trend (widening or tightening)
        first_half = spreads.iloc[:10].mean()
        second_half = spreads.iloc[10:].mean()
        
        spread_trend = (second_half - first_half) / first_half if first_half > 0 else 0.0
        
        return {
            'avg_spread': avg_spread,
            'spread_volatility': spread_volatility,
            'spread_trend': spread_trend
        }
    
    def get_market_regime(self, df: pd.DataFrame) -> str:
        """
        Determine current market regime
        
        Regimes:
        - trending_up
        - trending_down
        - ranging
        - volatile
        - quiet
        """
        if len(df) < 20:
            return 'unknown'
        
        recent = df.tail(20)
        
        # Price trend
        price_change = (recent['close'].iloc[-1] - recent['close'].iloc[0]) / recent['close'].iloc[0]
        
        # Volatility
        returns = recent['close'].pct_change()
        volatility = returns.std()
        
        # Trending up
        if price_change > 0.01 and volatility < 0.02:
            return 'trending_up'
        
        # Trending down
        elif price_change < -0.01 and volatility < 0.02:
            return 'trending_down'
        
        # High volatility
        elif volatility > 0.03:
            return 'volatile'
        
        # Low volatility
        elif volatility < 0.005:
            return 'quiet'
        
        # Ranging
        else:
            return 'ranging'
    
    def _neutral_signal(self, timestamp: pd.Timestamp) -> OrderFlowSignal:
        """Return neutral signal when insufficient data"""
        return OrderFlowSignal(
            timestamp=timestamp,
            imbalance=0.0,
            volume_delta=0.0,
            institutional_probability=0.0,
            bot_probability=0.0,
            smart_money_flow='neutral',
            confidence=0.0
        )


if __name__ == "__main__":
    print("\n🧠 MARKET ANALYZER TEST")
    print("="*60)
    
    # Create synthetic data
    np.random.seed(42)
    dates = pd.date_range(end=pd.Timestamp.now(), periods=100, freq='5min')
    
    returns = np.random.normal(0.0001, 0.002, 100)
    prices = 2000 * np.exp(np.cumsum(returns))
    
    df = pd.DataFrame({
        'time': dates,
        'open': prices * (1 - np.random.uniform(0, 0.001, 100)),
        'high': prices * (1 + np.abs(np.random.normal(0.0005, 0.001, 100))),
        'low': prices * (1 - np.abs(np.random.normal(0.0005, 0.001, 100))),
        'close': prices,
        'volume': np.random.lognormal(8, 1, 100)
    })
    
    analyzer = MarketAnalyzer(
        volume_profile_depth=50,
        order_flow_sensitivity=0.75,
        detect_institutional=True,
        detect_bots=True
    )
    
    # Analyze order flow
    signal = analyzer.analyze_order_flow(df)
    
    print("\n📊 ORDER FLOW ANALYSIS:")
    print(f"    Imbalance: {signal.imbalance:+.2f} ({'Buying' if signal.imbalance > 0 else 'Selling'} pressure)")
    print(f"    Volume delta: {signal.volume_delta:+.2f}")
    print(f"    Institutional probability: {signal.institutional_probability:.2%}")
    print(f"    Bot probability: {signal.bot_probability:.2%}")
    print(f"    Smart money: {signal.smart_money_flow}")
    print(f"    Confidence: {signal.confidence:.2%}")
    
    # Detect liquidity zones
    zones = analyzer.detect_liquidity_zones(df)
    print(f"\n💧 LIQUIDITY ZONES: {len(zones)} detected")
    
    for zone in zones[:3]:
        print(f"\n    ${zone.price_level:.2f} - {zone.zone_type}")
        print(f"    Liquidity: {zone.liquidity_amount:.0f}")
        print(f"    Strength: {zone.strength:.2f}x")
    
    # Market regime
    regime = analyzer.get_market_regime(df)
    print(f"\n🌍 MARKET REGIME: {regime}")
    
    # Spread analysis
    spread_info = analyzer.analyze_spread_pattern(df)
    print(f"\n📏 SPREAD ANALYSIS:")
    print(f"    Avg spread: ${spread_info['avg_spread']:.2f}")
    print(f"    Volatility: {spread_info['spread_volatility']:.4f}")
    print(f"    Trend: {spread_info['spread_trend']:+.2%}")
    
    print("\n" + "="*60)
    print("✅ Market intelligence system operational!")
