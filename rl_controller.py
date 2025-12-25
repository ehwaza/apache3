"""
🧠 RL CONTROLLER - THE DECISION BRAIN 🧠

Le cerveau qui APPREND à filtrer les signaux du scalper.

Architecture:
- Scalper: PROPOSE des signaux (advisor)
- RL Controller: DÉCIDE si on trade (brain)
- Swarm: ÉVALUE la qualité (intelligence)

Objectif: Apprendre QUAND trader, pas QUOI trader!
"""

import numpy as np
import logging
from typing import Tuple, Dict, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class TradingSignal:
    """Signal proposé par le scalper"""
    signal_type: str  # "BUY_SIGNAL", "SELL_SIGNAL", "NO_SIGNAL"
    conviction: float  # 0.0-1.0
    size_recommended: int  # Action recommandée (1-9)
    reason: str  # Pourquoi ce signal?


@dataclass
class MarketContext:
    """Contexte de marché pour décision RL"""
    # Trend info
    trend: str
    trend_confidence: float
    
    # Technical indicators
    rsi: float
    volatility: float
    
    # Position info
    position_long: float
    position_short: float
    open_pnl: float
    
    # Performance history
    recent_win_rate: float
    steps_since_last_trade: int
    episode_progress: float
    
    # Price action
    price_change_1min: float
    price_change_5min: float
    price_distance_from_ma: float


class RLController:
    """
    🧠 RL CONTROLLER - Le Cerveau Décisionnel 🧠
    
    Reçoit les propositions du scalper
    Décide s'il faut les exécuter ou non
    APPREND quels signaux sont profitables
    
    Philosophy:
    - Le scalper est EXPERT en détection
    - Le RL est EXPERT en filtrage
    - Ensemble = Meilleur que séparés
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize RL Controller
        
        Args:
            config: Configuration dict
        """
        self.name = "RL Controller"
        
        # Configuration
        config = config or {}
        self.min_rl_confidence = config.get('min_rl_confidence', 0.60)
        self.learning_rate = config.get('learning_rate', 0.001)
        
        # State tracking
        self.decisions_made = 0
        self.trades_approved = 0
        self.trades_rejected = 0
        
        # Performance tracking
        self.approved_trades_won = 0
        self.approved_trades_lost = 0
        self.rejected_would_won = 0
        self.rejected_would_lost = 0
        
        # Learning history
        self.decision_history = []
        self.feature_importance = {}
        
        logger.info(f"🧠 {self.name} initialized - Learning to filter signals!")
        
    def should_trade(self, 
                    signal: TradingSignal,
                    context: MarketContext,
                    swarm) -> Tuple[bool, float, str]:
        """
        🎯 LA DÉCISION CENTRALE 🎯
        
        Le RL évalue si on doit trader le signal du scalper
        
        Args:
            signal: Signal proposé par scalper
            context: Contexte de marché actuel
            swarm: Swarm intelligence pour évaluation
            
        Returns:
            (should_trade, rl_confidence, reason)
            - should_trade: True si on trade, False si on wait
            - rl_confidence: Confiance du RL (0-1)
            - reason: Pourquoi cette décision
        """
        
        # Pas de signal = pas de trade
        if signal.signal_type == "NO_SIGNAL":
            return False, 0.0, "No signal from scalper"
        
        # Extract features for RL decision
        features = self._extract_features(signal, context)
        
        # Swarm evaluates trade opportunity
        rl_confidence = self._swarm_evaluate(features, swarm)
        
        # Make decision based on RL confidence
        should_trade = rl_confidence >= self.min_rl_confidence
        
        # Generate reason
        reason = self._generate_reason(should_trade, rl_confidence, signal, context)
        
        # Track decision
        self._track_decision(should_trade, rl_confidence, signal, context, features)
        
        # Update counters
        self.decisions_made += 1
        if should_trade:
            self.trades_approved += 1
        else:
            self.trades_rejected += 1
        
        return should_trade, rl_confidence, reason
    
    def _extract_features(self, 
                         signal: TradingSignal,
                         context: MarketContext) -> np.ndarray:
        """
        📊 FEATURE EXTRACTION 📊
        
        Extrait features pertinentes pour décision RL
        
        Features categories:
        1. Signal quality (scalper conviction, alignment)
        2. Market conditions (trend, volatility, indicators)
        3. Position status (exposure, P&L)
        4. Recent performance (win rate, timing)
        5. Episode context (progress, fatigue)
        """
        
        features = []
        
        # ═══════════════════════════════════════
        # 1. SIGNAL QUALITY FEATURES
        # ═══════════════════════════════════════
        
        # Scalper conviction (0-1)
        features.append(signal.conviction)
        
        # Signal-trend alignment (-1 to 1)
        # +1 = BUY with UP trend (aligned)
        # -1 = BUY with DOWN trend (counter)
        # 0 = RANGE or neutral
        if signal.signal_type == "BUY_SIGNAL":
            if context.trend == "STRONG_UP":
                alignment = 1.0
            elif context.trend == "STRONG_DOWN":
                alignment = -1.0
            else:
                alignment = 0.0
        elif signal.signal_type == "SELL_SIGNAL":
            if context.trend == "STRONG_DOWN":
                alignment = 1.0
            elif context.trend == "STRONG_UP":
                alignment = -1.0
            else:
                alignment = 0.0
        else:
            alignment = 0.0
        features.append(alignment)
        
        # Trend strength (0-1)
        features.append(context.trend_confidence)
        
        # ═══════════════════════════════════════
        # 2. MARKET CONDITIONS FEATURES
        # ═══════════════════════════════════════
        
        # RSI normalized (0-1, from 0-100)
        rsi_normalized = context.rsi / 100.0
        features.append(rsi_normalized)
        
        # RSI overbought/oversold signal (-1 to 1)
        # +1 = Very oversold (good for BUY)
        # -1 = Very overbought (good for SELL)
        if context.rsi < 30:
            rsi_signal = (30 - context.rsi) / 30.0  # 0 to 1
        elif context.rsi > 70:
            rsi_signal = -(context.rsi - 70) / 30.0  # 0 to -1
        else:
            rsi_signal = 0.0
        features.append(rsi_signal)
        
        # Volatility (normalized)
        features.append(min(context.volatility / 10.0, 1.0))
        
        # Price momentum short-term (1min change)
        features.append(np.tanh(context.price_change_1min / 5.0))
        
        # Price momentum medium-term (5min change)
        features.append(np.tanh(context.price_change_5min / 10.0))
        
        # Price distance from MA (normalized)
        features.append(np.tanh(context.price_distance_from_ma / 20.0))
        
        # ═══════════════════════════════════════
        # 3. POSITION STATUS FEATURES
        # ═══════════════════════════════════════
        
        # Total position exposure (0-1)
        total_position = context.position_long + context.position_short
        features.append(min(total_position / 0.30, 1.0))  # Max 0.30 lot
        
        # Position type (-1 to 1)
        # +1 = Only LONG
        # -1 = Only SHORT
        # 0 = Flat or balanced
        if total_position > 0:
            position_bias = (context.position_long - context.position_short) / total_position
        else:
            position_bias = 0.0
        features.append(position_bias)
        
        # Open P&L normalized (-1 to 1)
        features.append(np.tanh(context.open_pnl / 50.0))
        
        # ═══════════════════════════════════════
        # 4. RECENT PERFORMANCE FEATURES
        # ═══════════════════════════════════════
        
        # Recent win rate (0-1)
        features.append(context.recent_win_rate)
        
        # Steps since last trade (0-1, capped at 100)
        features.append(min(context.steps_since_last_trade / 100.0, 1.0))
        
        # ═══════════════════════════════════════
        # 5. EPISODE CONTEXT FEATURES
        # ═══════════════════════════════════════
        
        # Episode progress (0-1)
        features.append(context.episode_progress)
        
        # Time pressure (higher toward end)
        time_pressure = context.episode_progress ** 2
        features.append(time_pressure)
        
        return np.array(features, dtype=np.float32)
    
    def _swarm_evaluate(self, features: np.ndarray, swarm) -> float:
        """
        🐝 SWARM EVALUATION 🐝
        
        Le swarm évalue la qualité de l'opportunité
        
        Args:
            features: Features extraites
            swarm: Swarm intelligence
            
        Returns:
            confidence: 0-1, confiance du swarm
        """
        
        # Use swarm to evaluate features
        # Swarm has evolved to recognize good trading opportunities
        try:
            # Swarm returns best fitness from population
            confidence = swarm.evaluate_trade_opportunity(features)
            
            # Normalize to 0-1 if needed
            confidence = np.clip(confidence, 0.0, 1.0)
            
            return float(confidence)
            
        except Exception as e:
            logger.warning(f"Swarm evaluation failed: {e}, using default")
            # Fallback: Conservative default
            return 0.5
    
    def _generate_reason(self,
                        should_trade: bool,
                        rl_confidence: float,
                        signal: TradingSignal,
                        context: MarketContext) -> str:
        """
        Generate human-readable reason for decision
        """
        
        if should_trade:
            # Approved trade
            reason = f"🧠 RL APPROVED ({rl_confidence:.0%}) - {signal.reason}"
            
            # Add key factors
            if rl_confidence > 0.85:
                reason += " [HIGH CONFIDENCE]"
            
            if abs(context.price_change_5min) > 5.0:
                reason += " [STRONG MOMENTUM]"
                
            if (signal.signal_type == "BUY_SIGNAL" and context.rsi < 30) or \
               (signal.signal_type == "SELL_SIGNAL" and context.rsi > 70):
                reason += " [EXTREME RSI]"
                
        else:
            # Rejected trade
            reason = f"🧠 RL REJECTED ({rl_confidence:.0%}) - "
            
            # Explain why rejected
            if rl_confidence < 0.40:
                reason += "Low quality signal"
            elif context.volatility > 8.0:
                reason += "High volatility risk"
            elif context.position_long + context.position_short > 0.25:
                reason += "Position limit near"
            elif context.recent_win_rate < 0.30:
                reason += "Recent poor performance"
            else:
                reason += "Insufficient confidence"
        
        return reason
    
    def _track_decision(self,
                       should_trade: bool,
                       rl_confidence: float,
                       signal: TradingSignal,
                       context: MarketContext,
                       features: np.ndarray):
        """
        Track decision for learning and analysis
        """
        
        decision_record = {
            'should_trade': should_trade,
            'rl_confidence': rl_confidence,
            'signal_type': signal.signal_type,
            'scalper_conviction': signal.conviction,
            'trend': context.trend,
            'trend_confidence': context.trend_confidence,
            'rsi': context.rsi,
            'volatility': context.volatility,
            'features': features.copy(),
            'timestamp': self.decisions_made
        }
        
        # Keep last 1000 decisions
        self.decision_history.append(decision_record)
        if len(self.decision_history) > 1000:
            self.decision_history.pop(0)
    
    def update_decision_outcome(self, 
                               decision_idx: int,
                               trade_executed: bool,
                               trade_result: float):
        """
        Update decision history avec résultat réel
        
        Args:
            decision_idx: Index de la décision
            trade_executed: Est-ce que le trade a été exécuté?
            trade_result: Résultat du trade (P&L)
        """
        
        if decision_idx >= len(self.decision_history):
            return
        
        decision = self.decision_history[decision_idx]
        decision['trade_executed'] = trade_executed
        decision['trade_result'] = trade_result
        
        # Update performance counters
        if decision['should_trade'] and trade_executed:
            # Trade approved and executed
            if trade_result > 0:
                self.approved_trades_won += 1
            else:
                self.approved_trades_lost += 1
    
    def get_performance_stats(self) -> Dict:
        """
        Get RL controller performance statistics
        """
        
        approval_rate = self.trades_approved / max(self.decisions_made, 1)
        
        if self.trades_approved > 0:
            approved_win_rate = self.approved_trades_won / self.trades_approved
        else:
            approved_win_rate = 0.0
        
        return {
            'decisions_made': self.decisions_made,
            'trades_approved': self.trades_approved,
            'trades_rejected': self.trades_rejected,
            'approval_rate': approval_rate,
            'approved_win_rate': approved_win_rate,
            'approved_wins': self.approved_trades_won,
            'approved_losses': self.approved_trades_lost,
        }
    
    def reset_episode(self):
        """
        Reset for new episode
        """
        # Keep decision history across episodes for learning
        # Only reset episode-specific counters if needed
        pass
    
    def __str__(self):
        stats = self.get_performance_stats()
        return (f"RL Controller - "
                f"Decisions: {stats['decisions_made']} | "
                f"Approval: {stats['approval_rate']:.1%} | "
                f"Win Rate: {stats['approved_win_rate']:.1%}")
