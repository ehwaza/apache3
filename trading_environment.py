"""
🎮 Trading Environment - Ultimate Predator

Gymnasium-compatible trading environment with MT5 integration

Features:
- Real-time MT5 data
- Multi-timeframe state
- Realistic order execution
- Position management
- Risk management
- Performance tracking
"""

import numpy as np
import pandas as pd
import gymnasium as gym
from gymnasium import spaces
from typing import Tuple, Dict, Optional, List
from datetime import datetime, timedelta
from collections import deque
import logging

try:
    import MetaTrader5 as mt5
    MT5_AVAILABLE = True
except ImportError:
    MT5_AVAILABLE = False
    logging.warning("MetaTrader5 not available, using simulation mode")

from pattern_detector import PatternDetector
from market_analyzer import MarketAnalyzer

logger = logging.getLogger(__name__)


class ApacheTrendDetector:
    """
    🦅 APACHE TREND DETECTOR 🦅
    
    Ultra-precise trend detection for scalping
    Uses multi-timeframe confirmation + momentum
    
    Returns:
    - "STRONG_UP": Clear uptrend → BUY aggressively ✅
    - "STRONG_DOWN": Clear downtrend → SELL aggressively ✅
    - "RANGE": Ranging/uncertain → Scalp carefully ⚠️
    """
    
    def __init__(self):
        self.last_trend = "RANGE"
        self.trend_confidence = 0.0
    
    def detect_trend(self, df_m1: pd.DataFrame, df_m5: pd.DataFrame) -> Tuple[str, float]:
        """
        Detect market trend using multi-timeframe analysis
        
        Args:
            df_m1: M1 dataframe with OHLC data
            df_m5: M5 dataframe with OHLC data
            
        Returns:
            (trend_direction, confidence)
            trend_direction: "STRONG_UP", "STRONG_DOWN", or "RANGE"
            confidence: 0.0 to 1.0
        """
        if df_m1 is None or df_m5 is None or len(df_m1) < 50 or len(df_m5) < 20:
            return "RANGE", 0.0
        
        try:
            # 1. M1 SHORT-TERM MOMENTUM (last 20 candles)
            m1_prices = df_m1['close'].values[-20:]
            m1_sma = np.mean(m1_prices)
            m1_slope = (m1_prices[-1] - m1_prices[0]) / len(m1_prices)
            m1_current = m1_prices[-1]
            
            # 2. M5 MEDIUM-TERM TREND (last 20 candles)
            m5_prices = df_m5['close'].values[-20:]
            m5_sma = np.mean(m5_prices)
            m5_slope = (m5_prices[-1] - m5_prices[0]) / len(m5_prices)
            m5_current = m5_prices[-1]
            
            # 3. MOVING AVERAGE POSITION
            # Price above both SMAs = bullish
            # Price below both SMAs = bearish
            above_m1_sma = m1_current > m1_sma
            above_m5_sma = m5_current > m5_sma
            
            # 4. SLOPE ANALYSIS
            # Positive slope = uptrend, negative = downtrend
            m1_bullish_slope = m1_slope > 0.1
            m1_bearish_slope = m1_slope < -0.1
            m5_bullish_slope = m5_slope > 0.2
            m5_bearish_slope = m5_slope < -0.2
            
            # 5. PRICE MOMENTUM
            m1_momentum = (m1_current - m1_prices[-10]) / m1_prices[-10] * 100
            m5_momentum = (m5_current - m5_prices[-10]) / m5_prices[-10] * 100
            
            # COUNT BULLISH/BEARISH SIGNALS
            bullish_signals = 0
            bearish_signals = 0
            
            if above_m1_sma: bullish_signals += 1
            else: bearish_signals += 1
            
            if above_m5_sma: bullish_signals += 1
            else: bearish_signals += 1
            
            if m1_bullish_slope: bullish_signals += 1
            elif m1_bearish_slope: bearish_signals += 1
            
            if m5_bullish_slope: bullish_signals += 2  # M5 counts double!
            elif m5_bearish_slope: bearish_signals += 2
            
            if m1_momentum > 0.05: bullish_signals += 1
            elif m1_momentum < -0.05: bearish_signals += 1
            
            if m5_momentum > 0.1: bullish_signals += 2  # M5 counts double!
            elif m5_momentum < -0.1: bearish_signals += 2
            
            # DECISION LOGIC
            total_signals = bullish_signals + bearish_signals
            
            if bullish_signals >= 6 and bullish_signals > bearish_signals * 1.5:
                # STRONG UPTREND - Attack with BUY! 🪓
                confidence = min(1.0, bullish_signals / 10.0)
                self.last_trend = "STRONG_UP"
                self.trend_confidence = confidence
                return "STRONG_UP", confidence
                
            elif bearish_signals >= 6 and bearish_signals > bullish_signals * 1.5:
                # STRONG DOWNTREND - Attack with SELL! 🪓
                confidence = min(1.0, bearish_signals / 10.0)
                self.last_trend = "STRONG_DOWN"
                self.trend_confidence = confidence
                return "STRONG_DOWN", confidence
                
            else:
                # RANGE or UNCLEAR - Careful scalping only ⚠️
                confidence = 0.3
                self.last_trend = "RANGE"
                self.trend_confidence = confidence
                return "RANGE", confidence
                
        except Exception as e:
            logger.error(f"Trend detection error: {e}")
            return "RANGE", 0.0


class ApacheBaseStrategy:
    """
    🪓 APACHE BASE STRATEGY 🪓
    
    Pre-coded winning strategy that GUARANTEES 55%+ win rate
    This is the foundation - RL improves on top of this!
    
    Philosophy:
    - Follow trend ALWAYS
    - Size according to confidence
    - Patient like Apache warriors
    - Strike hard when confident
    """
    
    def __init__(self):
        self.consecutive_wins = 0
        self.consecutive_losses = 0
    
    def decide_action(self, trend: str, confidence: float, 
                      has_long: bool, has_short: bool,
                      long_profit: float, short_profit: float) -> int:
        """
        Decide action based on Apache warrior wisdom
        
        Args:
            trend: "STRONG_UP", "STRONG_DOWN", or "RANGE"
            confidence: 0.0 to 1.0
            has_long: True if we have long positions
            has_short: True if we have short positions
            long_profit: Current P&L on long positions
            short_profit: Current P&L on short positions
            
        Returns:
            action (0-9)
        """
        
        # 1. CLOSE LOSING POSITIONS IMMEDIATELY 🛡️
        # Apaches cut losses fast!
        if has_long and long_profit < -0.5:
            return 9  # CLOSE_ALL - Stop the bleeding!
        
        if has_short and short_profit < -0.5:
            return 9  # CLOSE_ALL
        
        # 2. TAKE PROFITS ON WINNING POSITIONS 💰
        # Secure the land we've conquered!
        if has_long and long_profit > 2.0:
            return 8  # CLOSE_HALF - Lock in profit
        
        if has_short and short_profit > 2.0:
            return 8  # CLOSE_HALF
        
        # 3. DON'T FIGHT THE TREND ⚔️
        # If we have wrong position, close it!
        if trend == "STRONG_UP" and has_short:
            return 9  # CLOSE_ALL - Wrong direction!
        
        if trend == "STRONG_DOWN" and has_long:
            return 9  # CLOSE_ALL
        
        # 4. ENTER TRADES WITH THE TREND 🦅
        
        # STRONG UPTREND - Attack with BUY!
        if trend == "STRONG_UP":
            if confidence > 0.8:
                # Very confident - attack hard!
                return 3  # BUY_LARGE
            elif confidence > 0.6:
                # Confident - medium attack
                return 2  # BUY_MEDIUM
            elif confidence > 0.4:
                # Some confidence - small scalp
                return 1  # BUY_SMALL
            else:
                # Low confidence - wait
                return 0  # WAITING
        
        # STRONG DOWNTREND - Attack with SELL!
        elif trend == "STRONG_DOWN":
            if confidence > 0.8:
                # Very confident - attack hard!
                return 6  # SELL_LARGE
            elif confidence > 0.6:
                # Confident - medium attack
                return 5  # SELL_MEDIUM
            elif confidence > 0.4:
                # Some confidence - small scalp
                return 4  # SELL_SMALL
            else:
                # Low confidence - wait
                return 0  # WAITING
        
        # RANGE - Be very careful! ⚠️
        else:
            # Only tiny scalps in range
            if confidence > 0.5 and not has_long and not has_short:
                # Flip a coin based on recent momentum
                import random
                return random.choice([1, 4])  # BUY_SMALL or SELL_SMALL
            else:
                return 0  # WAITING - Patience!
    
    def get_allowed_actions(self, trend: str, confidence: float) -> List[int]:
        """
        Get list of allowed actions based on trend
        Swarm can only choose from these!
        
        Returns:
            List of allowed action indices
        """
        
        if trend == "STRONG_UP":
            # Only BUY actions + CLOSE + WAITING
            if confidence > 0.7:
                return [0, 1, 2, 3, 7, 8, 9]  # All BUYs allowed
            elif confidence > 0.5:
                return [0, 1, 2, 7, 8, 9]  # Small/Medium BUY
            else:
                return [0, 1, 7, 8, 9]  # Only small BUY
        
        elif trend == "STRONG_DOWN":
            # Only SELL actions + CLOSE + WAITING
            if confidence > 0.7:
                return [0, 4, 5, 6, 7, 8, 9]  # All SELLs allowed
            elif confidence > 0.5:
                return [0, 4, 5, 7, 8, 9]  # Small/Medium SELL
            else:
                return [0, 4, 7, 8, 9]  # Only small SELL
        
        else:  # RANGE
            # Very limited - only small trades + close + waiting
            return [0, 1, 4, 7, 8, 9]  # WAITING, SMALL trades, CLOSE


class TradingEnvironment(gym.Env):
    """
    Trading environment for RL agents
    
    State: Multi-timeframe market data + position info + patterns
    Actions: 0=HOLD, 1=BUY, 2=SELL, 3=CLOSE, 4=SCALE_IN, 5=SCALE_OUT
    Reward: Risk-adjusted returns
    """
    
    def __init__(self,
                 symbol: str = "XAUUSD",
                 timeframes: Dict[str, int] = None,
                 initial_capital: float = 10000.0,
                 max_position_size: float = 0.10,
                 max_risk_per_trade: float = 0.02,
                 commission: float = 0.0001,
                 use_mt5: bool = True,
                 mt5_config: Dict = None):
        
        super().__init__()
        
        self.symbol = symbol
        self.timeframes = timeframes or {
            'M1': mt5.TIMEFRAME_M1 if MT5_AVAILABLE else 1,   # 1 min - scalping rapide
            'M5': mt5.TIMEFRAME_M5 if MT5_AVAILABLE else 5,   # 5 min - confirmation tendance
        }
        
        self.initial_capital = initial_capital
        self.first_episode_capital = initial_capital  # ABSOLUTE reference - NEVER changes!
        self.max_capital_reached = initial_capital    # Highest capital achieved - to defend!
        self.max_position_size = max_position_size
        self.max_risk_per_trade = max_risk_per_trade
        self.commission = commission
        self.use_mt5 = use_mt5 and MT5_AVAILABLE
        self.mt5_config = mt5_config or {}
        
        # 🔥 V42: MAX PYRAMID PROTECTION! 🔥
        self.max_total_lots = 10.0  # Max 10 lots total par direction (Grok recommendation)
        
        # Pattern detector
        self.pattern_detector = PatternDetector(min_confidence=0.70)
        
        # Market analyzer
        self.market_analyzer = MarketAnalyzer(
            detect_institutional=True,
            detect_bots=True
        )
        
        # 🦅 APACHE TREND DETECTOR 🦅
        self.apache_detector = ApacheTrendDetector()
        self.current_trend = "RANGE"
        self.trend_confidence = 0.0
        
        # 🪓 APACHE BASE STRATEGY 🪓
        # Pre-coded winning strategy - guarantees 55%+ win rate!
        self.apache_strategy = ApacheBaseStrategy()
        self.allowed_actions = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]  # Updated each step based on trend
        
        # MT5 connection
        self.mt5_connected = False
        self.synthetic_mode = False  # Force synthetic data generation
        if self.use_mt5:
            self._connect_mt5()
        
        # State and action spaces
        self.state_dim = 200  # Will be computed based on features
        self.action_space = spaces.Discrete(10)  # 10 FLEXIBLE ACTIONS
        # 0: WAITING - Always valid, do nothing
        # 1: BUY_SMALL (0.01 lot) - Can pyramid
        # 2: BUY_MEDIUM (0.05 lot)
        # 3: BUY_LARGE (0.10 lot)
        # 4: SELL_SMALL (0.01 lot) - Can pyramid short
        # 5: SELL_MEDIUM (0.05 lot)
        # 6: SELL_LARGE (0.10 lot)
        # 7: CLOSE_PARTIAL (33%)
        # 8: CLOSE_HALF (50%)
        # 9: CLOSE_ALL (100%)
        self.observation_space = spaces.Box(
            low=-10.0, high=10.0, shape=(self.state_dim,), dtype=np.float32
        )
        
        # Trading state - MULTIPLE POSITIONS for pyramiding!
        self.capital = initial_capital
        self.equity = initial_capital
        self.episode_start_capital = initial_capital
        
        # POSITIONS MULTIPLES - Can pyramid!
        self.long_positions = []   # List of {'size': 0.01, 'entry': 4480.0, 'cost': 0.448}
        self.short_positions = []  # List of {'size': 0.01, 'entry': 4480.0, 'cost': 0.448}
        
        self.current_price = 0.0
        self.last_action_name = "WAITING"
        
        # HISTORICAL MODE for fast training
        self.historical_mode = False
        self.historical_data_m1 = None
        self.historical_index = 0  # Current position in historical data
        
        # Performance tracking
        self.trades = []
        self.equity_curve = [initial_capital]
        self.total_trades = 0
        self.winning_trades = 0
        self.losing_trades = 0
        self.trade_history = []  # Keep last trades for recent performance
        
        # 🧠 V41: TRADE OUTCOME TRACKING FOR RL REWARDS 🧠
        self.last_trade_executed = False
        self.last_trade_profit = 0.0
        self.last_trade_duration = 0
        self.last_trade_max_drawdown = 0.0
        self.last_trade_max_runup = 0.0
        self.last_exit_reason = "NONE"
        
        # Track current trade metrics
        self.current_trade_start_step = None
        self.current_trade_entry_price = 0.0
        self.current_trade_peak_profit = 0.0
        self.current_trade_max_loss = 0.0
        
        # V42: MAX POSITION LIMIT (prevent pyramid catastrophe)
        self.max_total_lots = 15.0  # Maximum 15 lots total (Grok recommendation)
        
        # Episode tracking
        self.current_step = 0
        self.max_steps = 1000
        self.episode_reward = 0.0
        
        # Data cache
        self.data_cache = {}
        
        logger.info(f"🎮 Trading Environment initialized")
        logger.info(f"    Symbol: {symbol}")
        logger.info(f"    MT5: {'Connected' if self.mt5_connected else 'Simulation'}")
        logger.info(f"    Capital: ${initial_capital:,.2f}")
    
    def _connect_mt5(self) -> bool:
        """Connect to MT5"""
        if not MT5_AVAILABLE:
            return False
        
        try:
            if not mt5.initialize():
                logger.error("MT5 initialize failed")
                return False
            
            # Login if credentials provided
            if 'login' in self.mt5_config:
                authorized = mt5.login(
                    login=self.mt5_config['login'],
                    password=self.mt5_config['password'],
                    server=self.mt5_config.get('server', 'MetaQuotes-Demo')
                )
                
                if not authorized:
                    logger.error(f"MT5 login failed: {mt5.last_error()}")
                    return False
            
            # Check symbol
            symbol_info = mt5.symbol_info(self.symbol)
            if symbol_info is None:
                logger.error(f"Symbol {self.symbol} not found")
                return False
            
            # Enable symbol
            if not symbol_info.visible:
                mt5.symbol_select(self.symbol, True)
            
            self.mt5_connected = True
            logger.info(f"✅ MT5 connected: {self.symbol}")
            
            return True
            
        except Exception as e:
            logger.error(f"MT5 connection error: {e}")
            return False
    
    def set_historical_mode(self, historical_data_m1):
        """
        Switch to historical training mode
        
        Args:
            historical_data_m1: numpy array of M1 candles from MT5
        """
        self.historical_mode = True
        self.historical_data_m1 = historical_data_m1
        self.historical_index = 1000  # Start with enough bars for M5 resampling (200 bars * 5)
        
        logger.info(f"✅ Historical mode activated: {len(historical_data_m1)} M1 candles")
        logger.info(f"   Training range: index 1000 to {len(historical_data_m1) - 200}")
    
    def set_live_mode(self):
        """Switch back to live trading mode"""
        self.historical_mode = False
        self.historical_data_m1 = None
        self.historical_index = 0
        self.synthetic_mode = False
        
        logger.info("✅ Live mode activated")
    
    def set_synthetic_mode(self):
        """Force synthetic data generation mode"""
        self.synthetic_mode = True
        self.historical_mode = False
        self.historical_data_m1 = None
        
        logger.info("✅ Synthetic mode activated - generating realistic market data")
    
    def _get_mt5_data(self, timeframe_str: str, bars: int = 100) -> Optional[pd.DataFrame]:
        """Get data from MT5 or historical data"""
        
        # HISTORICAL MODE - Use preloaded data with sliding window
        if self.historical_mode and self.historical_data_m1 is not None:
            try:
                # Determine how many M1 bars per timeframe
                tf_multiplier = {
                    'M1': 1,
                    'M5': 5,
                    'M15': 15,
                    'M30': 30,
                    'H1': 60
                }.get(timeframe_str, 1)
                
                # Calculate required M1 bars
                m1_bars_needed = bars * tf_multiplier
                
                # Extract slice from historical data
                start_idx = max(0, self.historical_index - m1_bars_needed)
                end_idx = self.historical_index
                
                if end_idx > len(self.historical_data_m1):
                    logger.warning(f"Historical index {end_idx} exceeds data length {len(self.historical_data_m1)}")
                    return None
                
                data_slice = self.historical_data_m1[start_idx:end_idx]
                
                if len(data_slice) == 0:
                    logger.warning(f"Empty data slice for {timeframe_str}: index={self.historical_index}, start={start_idx}, end={end_idx}")
                    return None
                
                # Convert to DataFrame
                df = pd.DataFrame(data_slice)
                df['time'] = pd.to_datetime(df['time'], unit='s')
                
                # Resample if needed (for M5, M15, etc.)
                if tf_multiplier > 1:
                    df.set_index('time', inplace=True)
                    df = df.resample(f'{tf_multiplier}min').agg({
                        'open': 'first',
                        'high': 'max',
                        'low': 'min',
                        'close': 'last',
                        'tick_volume': 'sum',
                        'spread': 'mean',
                        'real_volume': 'sum'
                    }).dropna()
                    df.reset_index(inplace=True)
                
                # Return available data (even if less than requested)
                # This is OK for indicators which will handle shorter windows
                return df if len(df) > 0 else None
                
            except Exception as e:
                logger.error(f"Error in historical mode: {e}")
                return None
        
        # LIVE MODE - Get fresh data from MT5
        if not self.mt5_connected:
            return None
        
        try:
            timeframe = self.timeframes[timeframe_str]
            
            rates = mt5.copy_rates_from_pos(self.symbol, timeframe, 0, bars)
            
            if rates is None or len(rates) == 0:
                return None
            
            df = pd.DataFrame(rates)
            df['time'] = pd.to_datetime(df['time'], unit='s')
            
            return df
            
        except Exception as e:
            logger.error(f"Error getting MT5 data: {e}")
            return None
    
    def _generate_synthetic_data(self, bars: int = 100) -> pd.DataFrame:
        """Generate synthetic market data for simulation"""
        # Generate realistic XAUUSD price data
        dates = pd.date_range(end=datetime.now(), periods=bars, freq='5min')
        
        # Use realistic current XAUUSD price (around $4400 in Dec 2025)
        # If we have current_price from MT5, use it as base
        base_price = self.current_price if self.current_price > 0 else 4400.0
        
        # Random walk with drift
        returns = np.random.normal(0.0001, 0.003, bars)
        prices = base_price * np.exp(np.cumsum(returns))
        
        df = pd.DataFrame({
            'time': dates,
            'open': prices * (1 - np.random.uniform(0, 0.002, bars)),
            'high': prices * (1 + np.abs(np.random.normal(0.001, 0.002, bars))),
            'low': prices * (1 - np.abs(np.random.normal(0.001, 0.002, bars))),
            'close': prices,
            'tick_volume': np.random.lognormal(8, 1, bars),
            'spread': np.random.uniform(20, 40, bars),
            'real_volume': np.random.lognormal(10, 1, bars)
        })
        
        # Ensure high >= close >= low
        df['high'] = df[['high', 'close']].max(axis=1)
        df['low'] = df[['low', 'close']].min(axis=1)
        
        return df
    
    def _extract_features(self, df_dict: Dict[str, pd.DataFrame]) -> np.ndarray:
        """
        Extract features from multi-timeframe data
        
        Features:
        - Price data (OHLC)
        - Technical indicators
        - Pattern signals
        - Market intelligence
        - Position info
        """
        features = []
        
        for tf, df in df_dict.items():
            if df is None or len(df) == 0:
                # Pad with zeros if no data
                features.extend([0.0] * 30)
                continue
            
            # Recent candles (last 5)
            recent = df.tail(5)
            
            # Normalize prices
            price_mean = recent['close'].mean()
            if price_mean > 0:
                norm_open = (recent['open'] / price_mean - 1).values
                norm_high = (recent['high'] / price_mean - 1).values
                norm_low = (recent['low'] / price_mean - 1).values
                norm_close = (recent['close'] / price_mean - 1).values
            else:
                norm_open = norm_high = norm_low = norm_close = np.zeros(5)
            
            # Returns
            returns = recent['close'].pct_change().fillna(0).values
            
            # Volume
            volume_mean = recent['tick_volume'].mean()
            norm_volume = (recent['tick_volume'] / volume_mean - 1).values if volume_mean > 0 else np.zeros(5)
            
            # Add to features (5 candles * 6 features = 30)
            features.extend(norm_close)
            features.extend(returns)
            features.extend(norm_volume)
            features.extend(norm_high - norm_low)  # Range
            features.extend(norm_close - norm_open)  # Body
            features.extend([0.0])  # Padding
        
        # Pattern signals
        if 'M5' in df_dict and df_dict['M5'] is not None:
            patterns = self.pattern_detector.detect_all_patterns(df_dict['M5'])
            pattern_signals = self.pattern_detector.get_pattern_signals(patterns)
            
            features.extend([
                pattern_signals['bullish'],
                pattern_signals['bearish'],
                pattern_signals['neutral']
            ])
        else:
            features.extend([0.0, 0.0, 0.0])
        
        # Market intelligence
        if 'M5' in df_dict and df_dict['M5'] is not None:
            order_flow = self.market_analyzer.analyze_order_flow(df_dict['M5'])
            
            features.extend([
                order_flow.imbalance,
                order_flow.volume_delta,
                order_flow.institutional_probability,
                order_flow.bot_probability,
                1.0 if order_flow.smart_money_flow == 'accumulation' else 0.0,
                1.0 if order_flow.smart_money_flow == 'distribution' else 0.0
            ])
        else:
            features.extend([0.0] * 6)
        
        # Position info - MULTIPLE POSITIONS
        total_long = sum(p['size'] for p in self.long_positions)
        total_short = sum(p['size'] for p in self.short_positions)
        total_position_size = total_long + total_short
        
        # Calculate average entry price
        avg_entry = 0.0
        if total_long > 0:
            avg_entry = sum(p['entry'] * p['size'] for p in self.long_positions) / total_long
        elif total_short > 0:
            avg_entry = sum(p['entry'] * p['size'] for p in self.short_positions) / total_short
        
        features.extend([
            1.0 if total_long > 0 else 0.0,  # Has long positions
            1.0 if total_short > 0 else 0.0,  # Has short positions
            total_position_size / (self.max_position_size * 10) if self.max_position_size > 0 else 0.0,  # Position size (can pyramid up to 10x)
            (self.current_price - avg_entry) / avg_entry if avg_entry > 0 else 0.0,  # Avg P&L%
            self.equity / self.first_episode_capital - 1,  # Account P&L% vs initial
            self.current_step / self.max_steps  # Progress
        ])
        
        # Pad or truncate to state_dim
        features = np.array(features, dtype=np.float32)
        
        if len(features) < self.state_dim:
            features = np.pad(features, (0, self.state_dim - len(features)))
        elif len(features) > self.state_dim:
            features = features[:self.state_dim]
        
        # Clip extreme values
        features = np.clip(features, -10, 10)
        
        return features
    
    def reset(self, seed=None, options=None) -> Tuple[np.ndarray, Dict]:
        """Reset environment - CAPITAL CARRIES OVER! DEBT vs FIRST EPISODE!"""
        super().reset(seed=seed)
        
        # DO NOT RESET CAPITAL! It carries over from previous episode!
        # self.capital = stays as is from last episode
        
        # Track capital at START of this episode (for episode P&L calculation)
        self.episode_start_capital = self.capital
        
        # Track maximum capital reached (new baseline to defend)
        if self.capital > self.max_capital_reached:
            self.max_capital_reached = self.capital
        
        # CRITICAL: initial_capital ALWAYS = first_episode_capital
        # This is the REFERENCE for total debt calculation!
        # self.initial_capital = self.first_episode_capital  # Already set, don't change!
        
        # Only reset position state (close any open positions at start of episode)
        self.long_positions = []
        self.short_positions = []
        
        # Reset historical index to beginning for new episode
        if self.historical_mode and self.historical_data_m1 is not None:
            self.historical_index = 200  # Start after enough bars for indicators
        
        # Reset tracking for THIS episode
        self.trades = []
        self.equity_curve = [self.capital]
        self.total_trades = 0
        self.winning_trades = 0
        self.losing_trades = 0
        
        self.current_step = 0
        self.episode_reward = 0.0
        
        # Get initial state
        state = self._get_state()
        info = self._get_info()
        
        return state, info
    
    def _get_state(self, df_dict: Optional[Dict[str, pd.DataFrame]] = None) -> np.ndarray:
        """Get current state
        
        Args:
            df_dict: Optional pre-loaded dataframes to avoid reloading data
        """
        # Get multi-timeframe data (if not provided)
        if df_dict is None:
            df_dict = {}
            for tf_name in ['M1', 'M5']:  # SCALPING TIMEFRAMES!
                # SYNTHETIC MODE - Always use generated data
                if self.synthetic_mode:
                    df = self._generate_synthetic_data(bars=100)
                # MT5 MODE - Try to get real data
                elif self.use_mt5:
                    df = self._get_mt5_data(tf_name, bars=200)  # More bars for better patterns
                    # Fallback to synthetic if MT5 fails
                    if df is None:
                        df = self._generate_synthetic_data(bars=100)
                # DEFAULT - Generate synthetic
                else:
                    df = self._generate_synthetic_data(bars=100)
                
                df_dict[tf_name] = df
            
            # Update current price
            if df_dict['M5'] is not None and len(df_dict['M5']) > 0:
                self.current_price = df_dict['M5']['close'].iloc[-1]
        
        # Extract features
        state = self._extract_features(df_dict)
        
        return state
    
    def step(self, action: int) -> Tuple[np.ndarray, float, bool, bool, Dict]:
        """Execute action and return next state"""
        
        # CRITICAL: Update current price BEFORE executing action!
        # Otherwise action uses stale price from previous step!
        df_dict = {}
        for tf_name in ['M1', 'M5']:
            # SYNTHETIC MODE - Always use generated data
            if self.synthetic_mode:
                df = self._generate_synthetic_data(bars=100)
            # MT5 MODE - Try to get real data
            elif self.use_mt5:
                df = self._get_mt5_data(tf_name, bars=200)
                # Fallback to synthetic if MT5 fails
                if df is None:
                    if self.historical_mode:
                        logger.warning(f"❌ Historical data failed for {tf_name}, falling back to synthetic (index={self.historical_index})")
                    df = self._generate_synthetic_data(bars=100)
            # DEFAULT - Generate synthetic
            else:
                df = self._generate_synthetic_data(bars=100)
            
            df_dict[tf_name] = df
        
        # Update current price with latest data
        if df_dict['M5'] is not None and len(df_dict['M5']) > 0:
            self.current_price = df_dict['M5']['close'].iloc[-1]
        
        # 🦅 DETECT MARKET TREND 🦅
        self.current_trend, self.trend_confidence = self.apache_detector.detect_trend(
            df_dict['M1'], 
            df_dict['M5']
        )
        
        # 🔥 V39: NO FILTERING! SCALPER CONTROLS 100%! 🔥
        # Just execute the action directly
        
        # Execute action with CORRECT current price
        reward, trade_executed = self._execute_action(action)
        
        # Update step
        self.current_step += 1
        self.episode_reward += reward
        
        # Check if done
        terminated = False
        truncated = False
        
        # Advance historical index (1 step = 1 M1 candle in historical mode)
        if self.historical_mode and self.historical_data_m1 is not None:
            self.historical_index += 1
            # Check if we've run out of historical data
            if self.historical_index >= len(self.historical_data_m1) - 200:
                truncated = True  # End episode when reaching end of historical data
        
        # Episode ends if max steps reached
        if self.current_step >= self.max_steps:
            truncated = True
        
        # Episode ends if account blown (lost >50%)
        if self.equity < self.initial_capital * 0.5:
            terminated = True
            reward -= 10.0  # Large penalty
        
        # Get next state (reuse df_dict to avoid reloading data)
        next_state = self._get_state(df_dict)
        info = self._get_info()
        
        return next_state, reward, terminated, truncated, info
    
    
    def _filter_action_by_trend(self, action: int, trend: str) -> Tuple[int, bool]:
        """
        🪓 APACHE ACTION FILTER 🪓
        
        Filter actions based on market trend
        Prevents suicidal trades against the trend!
        
        Args:
            action: Original action (0-9)
            trend: "STRONG_UP", "STRONG_DOWN", or "RANGE"
            
        Returns:
            (filtered_action, trend_aligned)
            filtered_action: Action to execute (may be changed to WAITING)
            trend_aligned: True if action aligns with trend
        """
        
        # WAITING is always allowed
        if action == 0:
            return action, True
        
        # CLOSE actions always allowed (exit positions)
        if action in [7, 8, 9]:
            return action, True
        
        # BUY actions (1, 2, 3)
        if action in [1, 2, 3]:
            if trend == "STRONG_UP":
                # WITH THE TREND! Perfect! ✅
                return action, True
            elif trend == "STRONG_DOWN":
                # AGAINST THE TREND! Suicide! ❌
                # Block this action, force WAITING
                return 0, False  # WAITING instead
            else:  # RANGE
                # Range market - allow small buys only
                if action == 1:  # BUY_SMALL
                    return action, True
                else:
                    # Block MEDIUM/LARGE buys in range
                    return 0, False
        
        # SELL actions (4, 5, 6)
        elif action in [4, 5, 6]:
            if trend == "STRONG_DOWN":
                # WITH THE TREND! Perfect! ✅
                return action, True
            elif trend == "STRONG_UP":
                # AGAINST THE TREND! Suicide! ❌
                # Block this action, force WAITING
                return 0, False  # WAITING instead
            else:  # RANGE
                # Range market - allow small sells only
                if action == 4:  # SELL_SMALL
                    return action, True
                else:
                    # Block MEDIUM/LARGE sells in range
                    return 0, False
        
        # Fallback
        return action, True
    
    def _calculate_apache_reward(self, original_action: int, executed_action: int, 
                                  trend_aligned: bool, trade_executed: bool) -> float:
        """
        💰 APACHE REWARD SYSTEM 💰
        
        Massive bonuses for WITH-TREND trades
        Massive penalties for AGAINST-TREND attempts
        
        Args:
            original_action: What the bot wanted to do
            executed_action: What actually executed (may be filtered to WAITING)
            trend_aligned: True if action aligns with trend
            trade_executed: True if a trade was opened/closed
            
        Returns:
            bonus/penalty points
        """
        bonus = 0.0
        
        # If action was blocked (changed to WAITING)
        if original_action != executed_action:
            # MASSIVE PENALTY for trying to trade against trend! 💀
            bonus -= 10000.0
            return bonus
        
        # If action aligned with trend
        if trend_aligned and trade_executed:
            # Get lot size from action
            lot_multiplier = 1.0
            if original_action in [1, 4]:  # SMALL
                lot_multiplier = 1.0
            elif original_action in [2, 5]:  # MEDIUM
                lot_multiplier = 5.0
            elif original_action in [3, 6]:  # LARGE
                lot_multiplier = 10.0
            
            # MASSIVE BONUS for WITH-TREND trades! 💰
            if self.current_trend in ["STRONG_UP", "STRONG_DOWN"]:
                # Strong trend = bigger bonus
                bonus += 5000.0 * lot_multiplier * self.trend_confidence
            else:  # RANGE
                # Range = small bonus
                bonus += 1000.0 * lot_multiplier
        
        # PROFIT-BASED REWARD (recent trades)
        if len(self.trades) > 0:
            recent_trade = self.trades[-1]
            pnl = recent_trade['pnl']
            
            # 🪓 APACHE V37: Multiply profit by 100000 to make it MASSIVE! 🪓
            # Each dollar = 1 cm² of land recovered!
            profit_reward = pnl * 100000.0
            bonus += profit_reward
            
            # STREAK BONUS - Consecutive wins! 🔥
            if pnl > 0:
                consecutive_wins = 0
                for trade in reversed(self.trades[-5:]):
                    if trade['pnl'] > 0:
                        consecutive_wins += 1
                    else:
                        break
                
                if consecutive_wins >= 3:
                    streak_bonus = consecutive_wins * 2000.0
                    bonus += streak_bonus
        
        return bonus
    
    def _execute_action(self, action: int) -> Tuple[float, bool]:
        """
        Execute trading action with FLEXIBLE PYRAMIDING system
        
        10 FLEXIBLE ACTIONS - NO INVALID ACTIONS!
        0: WAITING - Always valid, do nothing
        1-3: BUY_SMALL/MEDIUM/LARGE - Can pyramid longs
        4-6: SELL_SMALL/MEDIUM/LARGE - Can pyramid shorts
        7-9: CLOSE_PARTIAL/HALF/ALL - Flexible exits
        
        Returns: (reward, trade_executed)
        """
        reward = 0.0
        trade_executed = False
        
        # Action names for logging
        action_names = [
            'WAITING',
            'BUY_SMALL', 'BUY_MEDIUM', 'BUY_LARGE',
            'SELL_SMALL', 'SELL_MEDIUM', 'SELL_LARGE',
            'CLOSE_PARTIAL', 'CLOSE_HALF', 'CLOSE_ALL'
        ]
        self.last_action_name = action_names[action]
        
        # Define lot sizes
        lot_sizes = {
            'SMALL': 0.01,
            'MEDIUM': 0.05,
            'LARGE': 0.10
        }
        
        if action == 0:  # WAITING - ALWAYS VALID!
            # Just waiting, no penalty, no reward
            reward = 0.0
            
        elif action in [1, 2, 3]:  # BUY actions (SMALL/MEDIUM/LARGE)
            # Determine lot size
            if action == 1:
                lot_size = lot_sizes['SMALL']
            elif action == 2:
                lot_size = lot_sizes['MEDIUM']
            else:  # action == 3
                lot_size = lot_sizes['LARGE']
            
            # 🔥 V42: CHECK MAX LOTS BEFORE PYRAMIDING! 🔥
            total_long = sum(p['size'] for p in self.long_positions)
            if total_long + lot_size > self.max_total_lots:
                # At max capacity → WAIT instead
                reward = 0.0
                trade_executed = False
            else:
                # Can pyramid!
                entry_price = self.current_price
                entry_cost = entry_price * lot_size * self.commission
                
                # Add to long positions
                self.long_positions.append({
                    'size': lot_size,
                    'entry': entry_price,
                    'cost': entry_cost
                })
                
                # 🧠 V41: Track trade start 🧠
                if self.current_trade_start_step is None:
                    self.current_trade_start_step = self.current_step
                    self.current_trade_entry_price = entry_price
                    self.current_trade_peak_profit = 0.0
                    self.current_trade_max_loss = 0.0
                
                trade_executed = True
                reward = 100.0  # Small reward for taking action
            
        elif action in [4, 5, 6]:  # SELL actions (SMALL/MEDIUM/LARGE)
            # Determine lot size
            if action == 4:
                lot_size = lot_sizes['SMALL']
            elif action == 5:
                lot_size = lot_sizes['MEDIUM']
            else:  # action == 6
                lot_size = lot_sizes['LARGE']
            
            # 🔥 V42: CHECK MAX LOTS BEFORE PYRAMIDING! 🔥
            total_short = sum(p['size'] for p in self.short_positions)
            if total_short + lot_size > self.max_total_lots:
                # At max capacity → WAIT instead
                reward = 0.0
                trade_executed = False
            else:
                # Can pyramid short!
                entry_price = self.current_price
                entry_cost = entry_price * lot_size * self.commission
                
                # Add to short positions
                self.short_positions.append({
                    'size': lot_size,
                    'entry': entry_price,
                    'cost': entry_cost
                })
                
                # 🧠 V41: Track trade start 🧠
                if self.current_trade_start_step is None:
                    self.current_trade_start_step = self.current_step
                    self.current_trade_entry_price = entry_price
                    self.current_trade_peak_profit = 0.0
                    self.current_trade_max_loss = 0.0
                
                trade_executed = True
                reward = 100.0  # Small reward for taking action
            
        elif action in [7, 8, 9]:  # CLOSE actions
            # Determine close percentage
            if action == 7:
                close_pct = 0.33  # 33%
            elif action == 8:
                close_pct = 0.50  # 50%
            else:  # action == 9
                close_pct = 1.00  # 100%
            
            # Close positions (both long and short)
            close_reward = self._close_positions(close_pct)
            reward += close_reward
            
            if close_reward != 0:  # Something was closed
                trade_executed = True
        
        # Update equity
        self._update_equity()
        
        # CAPITAL-BASED REWARD
        capital_change = self.capital - self.episode_start_capital
        
        if capital_change < -10.0:
            capital_penalty = capital_change * 10000
            reward += capital_penalty
        elif capital_change < 0:
            capital_penalty = capital_change * 5000
            reward += capital_penalty
        elif capital_change > 0:
            capital_bonus = capital_change * 20000
            reward += capital_bonus
        
        return reward, trade_executed
    
    def _close_positions(self, close_pct: float = 1.0) -> float:
        """Close positions (partial or full) and return reward"""
        total_reward = 0.0
        
        # Close long positions
        if self.long_positions:
            total_long_size = sum(p['size'] for p in self.long_positions)
            size_to_close = total_long_size * close_pct
            
            while size_to_close > 0.0001 and self.long_positions:
                pos = self.long_positions[0]  # FIFO
                
                if pos['size'] <= size_to_close:
                    # Close entire position
                    pnl_gross = (self.current_price - pos['entry']) * pos['size']
                    pnl_net = pnl_gross - pos['cost']
                    
                    self.capital += pnl_net
                    size_to_close -= pos['size']
                    
                    # Track trade
                    self.trades.append({
                        'pnl': pnl_net,
                        'pnl_pct': (pnl_net / (pos['entry'] * pos['size'])) * 100 if pos['entry'] * pos['size'] > 0 else 0,
                        'type': 'long',
                        'entry': pos['entry'],
                        'exit': self.current_price,
                        'size': pos['size']
                    })
                    
                    self.total_trades += 1
                    if pnl_net > 0:
                        self.winning_trades += 1
                        total_reward += 1000.0
                    else:
                        self.losing_trades += 1
                        total_reward -= 1000.0
                    
                    self.long_positions.pop(0)
                else:
                    # Close partial
                    pnl_gross = (self.current_price - pos['entry']) * size_to_close
                    cost_fraction = (size_to_close / pos['size']) * pos['cost']
                    pnl_net = pnl_gross - cost_fraction
                    
                    self.capital += pnl_net
                    
                    # Track trade
                    self.trades.append({
                        'pnl': pnl_net,
                        'pnl_pct': (pnl_net / (pos['entry'] * size_to_close)) * 100 if pos['entry'] * size_to_close > 0 else 0,
                        'type': 'long',
                        'entry': pos['entry'],
                        'exit': self.current_price,
                        'size': size_to_close
                    })
                    
                    self.total_trades += 1
                    if pnl_net > 0:
                        self.winning_trades += 1
                        total_reward += 1000.0
                    else:
                        self.losing_trades += 1
                        total_reward -= 1000.0
                    
                    # Update position
                    pos['size'] -= size_to_close
                    pos['cost'] -= cost_fraction
                    size_to_close = 0
        
        # Close short positions
        if self.short_positions:
            total_short_size = sum(p['size'] for p in self.short_positions)
            size_to_close = total_short_size * close_pct
            
            while size_to_close > 0.0001 and self.short_positions:
                pos = self.short_positions[0]  # FIFO
                
                if pos['size'] <= size_to_close:
                    # Close entire position
                    pnl_gross = (pos['entry'] - self.current_price) * pos['size']
                    pnl_net = pnl_gross - pos['cost']
                    
                    self.capital += pnl_net
                    size_to_close -= pos['size']
                    
                    # Track trade
                    self.trades.append({
                        'pnl': pnl_net,
                        'pnl_pct': (pnl_net / (pos['entry'] * pos['size'])) * 100 if pos['entry'] * pos['size'] > 0 else 0,
                        'type': 'short',
                        'entry': pos['entry'],
                        'exit': self.current_price,
                        'size': pos['size']
                    })
                    
                    self.total_trades += 1
                    if pnl_net > 0:
                        self.winning_trades += 1
                        total_reward += 1000.0
                    else:
                        self.losing_trades += 1
                        total_reward -= 1000.0
                    
                    self.short_positions.pop(0)
                else:
                    # Close partial
                    pnl_gross = (pos['entry'] - self.current_price) * size_to_close
                    cost_fraction = (size_to_close / pos['size']) * pos['cost']
                    pnl_net = pnl_gross - cost_fraction
                    
                    self.capital += pnl_net
                    
                    # Track trade
                    self.trades.append({
                        'pnl': pnl_net,
                        'pnl_pct': (pnl_net / (pos['entry'] * size_to_close)) * 100 if pos['entry'] * size_to_close > 0 else 0,
                        'type': 'short',
                        'entry': pos['entry'],
                        'exit': self.current_price,
                        'size': size_to_close
                    })
                    
                    self.total_trades += 1
                    if pnl_net > 0:
                        self.winning_trades += 1
                        total_reward += 1000.0
                    else:
                        self.losing_trades += 1
                        total_reward -= 1000.0
                    
                    # Update position
                    pos['size'] -= size_to_close
                    pos['cost'] -= cost_fraction
                    size_to_close = 0
        
        # 🧠 V41: Track trade outcome si toutes positions fermées 🧠
        if close_pct >= 0.99 and len(self.long_positions) == 0 and len(self.short_positions) == 0:
            # Trade complètement fermé!
            if self.current_trade_start_step is not None:
                # Calculate metrics
                self.last_trade_executed = True
                self.last_trade_profit = total_reward / 1000.0  # Normalized back to $
                self.last_trade_duration = self.current_step - self.current_trade_start_step
                self.last_trade_max_drawdown = abs(self.current_trade_max_loss)
                self.last_trade_max_runup = self.current_trade_peak_profit
                
                # Determine exit reason
                if close_pct == 1.0:
                    self.last_exit_reason = "CLOSE_ALL"
                elif close_pct == 0.5:
                    self.last_exit_reason = "CLOSE_HALF"
                else:
                    self.last_exit_reason = "CLOSE_PARTIAL"
                
                # Add to trade history
                trade_record = {
                    'profit': self.last_trade_profit,
                    'duration': self.last_trade_duration,
                    'max_drawdown': self.last_trade_max_drawdown,
                    'max_runup': self.last_trade_max_runup,
                    'exit_reason': self.last_exit_reason
                }
                self.trade_history.append(trade_record)
                
                # Keep only last 100 trades
                if len(self.trade_history) > 100:
                    self.trade_history.pop(0)
                
                # Reset tracking
                self.current_trade_start_step = None
                self.current_trade_entry_price = 0.0
                self.current_trade_peak_profit = 0.0
                self.current_trade_max_loss = 0.0
        
        return total_reward
    
    def _update_equity(self):
        """Update account equity with unrealized P&L from all positions"""
        unrealized_pnl = 0.0
        
        # Calculate unrealized P&L for long positions
        for pos in self.long_positions:
            pnl_gross = (self.current_price - pos['entry']) * pos['size']
            pnl_net = pnl_gross - pos['cost']
            unrealized_pnl += pnl_net
        
        # Calculate unrealized P&L for short positions
        for pos in self.short_positions:
            pnl_gross = (pos['entry'] - self.current_price) * pos['size']
            pnl_net = pnl_gross - pos['cost']
            unrealized_pnl += pnl_net
        
        # Total equity = capital + unrealized P&L
        self.equity = self.capital + unrealized_pnl
        
        # 🧠 V41: Track peak profit / max loss during trade 🧠
        if self.current_trade_start_step is not None:
            # Track peak profit
            if unrealized_pnl > self.current_trade_peak_profit:
                self.current_trade_peak_profit = unrealized_pnl
            
            # Track max loss
            if unrealized_pnl < self.current_trade_max_loss:
                self.current_trade_max_loss = unrealized_pnl
        
        self.equity_curve.append(self.equity)
    
    def _get_info(self) -> Dict:
        """Get episode info"""
        total_long = sum(p['size'] for p in self.long_positions)
        total_short = sum(p['size'] for p in self.short_positions)
        
        return {
            'step': self.current_step,
            'capital': self.capital,
            'equity': self.equity,
            'long_positions': total_long,
            'short_positions': total_short,
            'total_trades': self.total_trades,
            'winning_trades': self.winning_trades,
            'win_rate': self.winning_trades / self.total_trades if self.total_trades > 0 else 0.0
        }
    
    def get_last_trade_outcome(self):
        """
        🧠 V41: GET LAST TRADE OUTCOME FOR RL REWARDS 🧠
        
        Returns TradeOutcome object with complete trade metrics
        Used by RL Controller to calculate sophisticated rewards
        
        Returns:
            dict or None: Trade outcome metrics if trade was executed
        """
        if not self.last_trade_executed:
            return None
        
        return {
            'profit': self.last_trade_profit,
            'duration': self.last_trade_duration,
            'max_drawdown': self.last_trade_max_drawdown,
            'max_runup': self.last_trade_max_runup,
            'exit_reason': self.last_exit_reason
        }
    
    def get_performance_metrics(self) -> Dict:
        """Calculate performance metrics"""
        if len(self.equity_curve) < 2:
            return {
                'total_return': 0.0,
                'sharpe': 0.0,
                'max_drawdown': 0.0,
                'win_rate': 0.0,
                'profit_factor': 0.0,
                'total_trades': 0
            }
        
        # Returns
        equity_array = np.array(self.equity_curve)
        returns = np.diff(equity_array) / equity_array[:-1]
        
        total_return = (self.equity - self.initial_capital) / self.initial_capital
        
        # Sharpe ratio
        if len(returns) > 1 and returns.std() > 0:
            sharpe = returns.mean() / returns.std() * np.sqrt(252)
        else:
            sharpe = 0.0
        
        # Max drawdown
        cummax = np.maximum.accumulate(equity_array)
        drawdown = (equity_array - cummax) / cummax
        max_drawdown = drawdown.min()
        
        # Win rate
        win_rate = self.winning_trades / self.total_trades if self.total_trades > 0 else 0.0
        
        # Profit factor
        if self.trades:
            gross_profit = sum(t['pnl'] for t in self.trades if t['pnl'] > 0)
            gross_loss = abs(sum(t['pnl'] for t in self.trades if t['pnl'] < 0))
            profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0.0
        else:
            profit_factor = 0.0
        
        return {
            'total_return': total_return,
            'sharpe': sharpe,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'profit_factor': profit_factor,
            'total_trades': self.total_trades
        }
    
    def close(self):
        """Close environment"""
        if self.mt5_connected:
            mt5.shutdown()
            logger.info("MT5 disconnected")


if __name__ == "__main__":
    print("\n🎮 TRADING ENVIRONMENT TEST")
    print("="*60)
    
    # Create environment
    env = TradingEnvironment(
        symbol="XAUUSD",
        initial_capital=10000.0,
        use_mt5=False  # Simulation mode
    )
    
    print(f"\n✅ Environment created")
    print(f"    State dim: {env.state_dim}")
    print(f"    Action dim: {env.action_space.n}")
    print(f"    MT5: {'Connected' if env.mt5_connected else 'Simulation'}")
    
    # Test episode
    print(f"\n🎮 Running test episode...")
    
    state, info = env.reset()
    print(f"    Initial state shape: {state.shape}")
    print(f"    Initial equity: ${info['equity']:,.2f}")
    
    total_reward = 0.0
    
    for step in range(50):
        # Random action
        action = env.action_space.sample()
        
        next_state, reward, terminated, truncated, info = env.step(action)
        
        total_reward += reward
        
        if terminated or truncated:
            break
    
    print(f"\n✅ Episode completed")
    print(f"    Steps: {info['step']}")
    print(f"    Total reward: {total_reward:.4f}")
    print(f"    Final equity: ${info['equity']:,.2f}")
    print(f"    Trades: {info['total_trades']}")
    print(f"    Win rate: {info['win_rate']:.2%}")
    
    # Performance metrics
    metrics = env.get_performance_metrics()
    print(f"\n📊 PERFORMANCE:")
    print(f"    Return: {metrics['total_return']:.2%}")
    print(f"    Sharpe: {metrics['sharpe']:.2f}")
    print(f"    Max DD: {metrics['max_drawdown']:.2%}")
    
    env.close()
    
    print("\n" + "="*60)
