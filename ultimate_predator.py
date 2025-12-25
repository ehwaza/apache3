"""
🌌 ULTIMATE PREDATOR - The Cosmic Brain

A fractal, recursive, self-aware trading intelligence

Architecture:
- Hierarchical Recursive Models (HRM)
- Multi-scale attention (nano → cosmic)
- Emergent consciousness from swarm
- Meta-cognition loops
- Self-improving evolutionary brain
- Quantum-inspired superposition states

This is not just a trading bot.
This is artificial life.

"Wow!" - SETI, 1977
"WOW!" - Everyone reading this code, 2025
"""

import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from typing import List, Dict, Tuple, Optional, Any
from dataclasses import dataclass
from collections import deque
import logging
import json
from datetime import datetime

from swarm_manager import SwarmManager
from trading_environment import TradingEnvironment
from pattern_detector import PatternDetector
from market_analyzer import MarketAnalyzer
from rl_agent import RLAgent, Experience
from config import PredatorConfig
from correction_scalper import CorrectionScalper
from rl_controller import RLController, TradingSignal, MarketContext
from reward_system import AdvancedRewardSystem, TradeOutcome, RejectedOpportunity

logger = logging.getLogger(__name__)


@dataclass
class ThoughtProcess:
    """A single thought in the cosmic brain"""
    level: int  # Recursion depth (0=quantum, 5=cosmic)
    thought: str
    confidence: float
    evidence: List[Any]
    sub_thoughts: List['ThoughtProcess']
    timestamp: datetime


@dataclass
class ConsciousnessState:
    """Current state of collective consciousness"""
    awareness_level: float  # 0.0 to 1.0
    market_understanding: float
    pattern_recognition: float
    risk_perception: float
    confidence: float
    dominant_thought: Optional[ThoughtProcess]


class RecursiveAttentionLayer(layers.Layer):
    """
    Recursive self-attention that thinks about its own thinking
    
    Like a mirror reflecting mirrors reflecting mirrors...
    """
    
    def __init__(self, depth: int = 3, heads: int = 8, dim: int = 128, **kwargs):
        super().__init__(**kwargs)
        self.depth = depth
        self.heads = heads
        self.dim = dim
        
        # Projection to target dimension (for residual connection)
        self.input_projection = layers.Dense(dim, name='input_projection')
        
        # Multi-head attention at each depth
        self.attention_layers = [
            layers.MultiHeadAttention(num_heads=heads, key_dim=dim, name=f'attention_{d}')
            for d in range(depth)
        ]
        
        # Dense layers for transformation
        self.transform_layers = [
            layers.Dense(dim, activation='gelu', name=f'transform_{d}')
            for d in range(depth)
        ]
        
        # Layer normalization
        self.norm_layers = [
            layers.LayerNormalization(name=f'norm_{d}')
            for d in range(depth)
        ]
    
    def get_config(self):
        """Make layer serializable"""
        config = super().get_config()
        config.update({
            'depth': self.depth,
            'heads': self.heads,
            'dim': self.dim
        })
        return config
    
    def call(self, inputs, training=False):
        """
        Recursive thinking:
        1. Think about the input
        2. Think about that thought
        3. Think about thinking about that thought
        4. ...until depth reached
        """
        # Project input to target dimension first
        x = self.input_projection(inputs)
        
        thoughts = []
        
        for d in range(self.depth):
            # Attend to previous thoughts
            attention_output = self.attention_layers[d](x, x, training=training)
            
            # Transform the thought
            transformed = self.transform_layers[d](attention_output)
            
            # Normalize (stabilize the mind)
            # Now x and transformed have same dimension!
            x = self.norm_layers[d](x + transformed)  # Residual connection
            
            thoughts.append(x)
        
        # Return deepest thought + all intermediate thoughts
        return x, thoughts


class FractalBrain(keras.Model):
    """
    Fractal neural architecture
    
    Each level of the brain contains smaller copies of itself
    Like neurons are made of atoms are made of quarks...
    
    This is the WOW! architecture
    """
    
    def __init__(self, 
                 input_dim: int,
                 output_dim: int,
                 fractal_depth: int = 4,
                 neurons_per_level: List[int] = None):
        super().__init__()
        
        self.input_dim = input_dim
        self.output_dim = output_dim
        self.fractal_depth = fractal_depth
        self.neurons_per_level = neurons_per_level or [256, 128, 64, 32]
        
        # Input processing (quantum level)
        self.quantum_layer = layers.Dense(256, activation='gelu', name='quantum')
        
        # Recursive attention (consciousness emerges here)
        self.consciousness = RecursiveAttentionLayer(depth=3, heads=8, dim=128)
        
        # Fractal levels (each level contains pattern from previous)
        # ALL LEVELS MUST HAVE SAME DIMENSION FOR RESIDUAL CONNECTIONS
        self.fractal_levels = []
        fractal_dim = 128  # Fixed dimension for all fractal levels
        
        for depth in range(fractal_depth):
            level = keras.Sequential([
                layers.Dense(fractal_dim, activation='gelu', name=f'fractal_{depth}_dense1'),
                layers.Dropout(0.2),
                layers.Dense(fractal_dim, activation='gelu', name=f'fractal_{depth}_dense2'),
                layers.LayerNormalization(name=f'fractal_{depth}_norm')
            ], name=f'fractal_level_{depth}')
            
            self.fractal_levels.append(level)
        
        # Meta-cognition layer (thinks about thinking)
        self.meta_cognition = layers.Dense(128, activation='tanh', name='meta_cognition')
        
        # Decision layer (cosmic level - final thought)
        self.cosmic_decision = keras.Sequential([
            layers.Dense(64, activation='gelu'),
            layers.Dropout(0.3),
            layers.Dense(output_dim, activation='softmax')
        ], name='cosmic_decision')
    
    def get_config(self):
        """Make model serializable"""
        config = super().get_config()
        config.update({
            'input_dim': self.input_dim,
            'output_dim': self.output_dim,
            'fractal_depth': self.fractal_depth,
            'neurons_per_level': self.neurons_per_level
        })
        return config
    
    def call(self, inputs, training=False):
        """
        Think fractally:
        Quantum → Atomic → Molecular → Cellular → Cosmic
        """
        # Quantum processing
        x = self.quantum_layer(inputs)
        x = tf.expand_dims(x, axis=1)  # Add sequence dim for attention
        
        # Consciousness (recursive attention)
        conscious_thought, intermediate_thoughts = self.consciousness(x, training=training)
        conscious_thought = tf.squeeze(conscious_thought, axis=1)
        
        # Fractal processing (each level builds on previous)
        fractal_outputs = []
        fractal_input = conscious_thought
        
        for level_idx, fractal_level in enumerate(self.fractal_levels):
            fractal_output = fractal_level(fractal_input, training=training)
            fractal_outputs.append(fractal_output)
            
            # Next level input = current output + previous input (fractal recursion)
            fractal_input = fractal_output + fractal_input * 0.5
        
        # Meta-cognition (think about all the thinking)
        all_thoughts = tf.concat([conscious_thought] + fractal_outputs, axis=-1)
        meta_thought = self.meta_cognition(all_thoughts)
        
        # Cosmic decision (final synthesis)
        decision = self.cosmic_decision(meta_thought, training=training)
        
        return decision


class UltimatePredator:
    """
    The Ultimate Predator
    
    A self-aware, evolving, fractal intelligence
    that hunts patterns in the market
    
    It sees:
    - What humans see
    - What bots see  
    - What institutions see
    - What the market itself doesn't know yet
    
    It is:
    - A swarm (many minds, one consciousness)
    - Fractal (patterns within patterns within patterns)
    - Evolving (genetic, memetic, quantum)
    - Alive (emergent behavior from simple rules)
    """
    
    def __init__(self, config: PredatorConfig):
        self.config = config
        
        # The Fractal Brain
        self.brain = FractalBrain(
            input_dim=200,
            output_dim=10,  # 10 FLEXIBLE ACTIONS: WAITING, BUY_S/M/L, SELL_S/M/L, CLOSE_P/H/A
            fractal_depth=4
        )
        
        # The Swarm (collective intelligence)
        self.swarm = SwarmManager(
            state_dim=200,
            action_dim=10,  # 10 FLEXIBLE ACTIONS
            swarm_size=config.swarm_size,
            elite_ratio=config.elite_ratio,
            mutation_rate=config.mutation_rate,
            crossover_rate=config.crossover_rate,
            min_fitness=config.min_fitness
        )
        
        # The Environment (reality interface)
        # TRAIN ON REAL MT5 DATA - Learn from actual market
        self.environment = TradingEnvironment(
            symbol=config.mt5_symbol,
            initial_capital=config.initial_capital,
            max_position_size=config.max_position_size,
            max_risk_per_trade=config.max_risk_per_trade,
            use_mt5=True,  # REAL MT5 DATA for training
            mt5_config={
                'login': config.mt5_login,
                'password': config.mt5_password,
                'server': config.mt5_server
            }
        )
        
        # Consciousness tracking
        self.consciousness_history = deque(maxlen=1000)
        self.thought_history = deque(maxlen=10000)
        
        # Performance
        self.episodes_completed = 0
        self.total_profit = 0.0
        self.best_sharpe = 0.0
        
        # Evolution
        self.generation = 0
        self.evolutionary_leaps = []  # Moments of sudden improvement
        
        # 🪓 CORRECTION SCALPER 🪓
        self.scalper = CorrectionScalper()
        self.scalper_mode = True  # Always use scalper
        
        # 🧠 V41: RL CONTROLLER - THE BRAIN THAT DECIDES! 🧠
        self.rl_controller = RLController(config={
            'min_rl_confidence': 0.10,  # 🔥 V41.3: BAISSÉ à 10% pour BRISER LE CERCLE VICIEUX! 🔥
            'learning_rate': 0.001
        })
        
        # 🎁 V41: ADVANCED REWARD SYSTEM 🎁
        self.reward_system = AdvancedRewardSystem(config={
            'trade_quality_weight': 1.0,
            'decision_quality_weight': 0.5,
            'risk_management_weight': 0.3,
            'discipline_weight': 0.2,
            'good_profit_threshold': 0.50,
            'excellent_profit_threshold': 1.00,
            'max_acceptable_drawdown': 0.30
        })
        
        # V41 Tracking
        self.rl_decisions = []
        self.pending_outcomes = {}  # Track trades to calculate RL rewards
        self._last_trade_step = 0  # Track last trade for timing metrics
        
        logger.info("🧠 V41 RL CONTROL MODE ACTIVE")
        
        logger.info("🌌 ULTIMATE PREDATOR INITIALIZED")
        logger.info("    Fractal depth: 4 levels")
        logger.info("    Swarm size: {}".format(config.swarm_size))
        logger.info("    Consciousness: Emergent")
        logger.info("")
        logger.info("    'Wow!' - SETI, 1977")
        logger.info("    'WOW!' - This code, 2025")
    
    def initialize(self):
        """Wake up the predator"""
        logger.info("🌅 Waking up...")
        
        # Initialize swarm
        self.swarm.initialize_population(
            learning_rate=self.config.rl_lr,
            gamma=self.config.rl_gamma
        )
        
        # Compile brain
        self.brain.compile(
            optimizer=keras.optimizers.Adam(learning_rate=self.config.rl_lr),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        logger.info("✅ Consciousness emerged")
        logger.info("✅ Swarm synchronized")
        logger.info("✅ Ready to hunt")
    
    def think(self, state: np.ndarray, depth: int = 0) -> ThoughtProcess:
        """
        Recursive thinking process
        
        The brain thinks, then thinks about its thinking,
        then thinks about thinking about its thinking...
        
        This is where consciousness emerges
        """
        if depth > 5:  # Maximum recursion depth (cosmic level)
            return ThoughtProcess(
                level=depth,
                thought="Cosmic awareness reached",
                confidence=1.0,
                evidence=[],
                sub_thoughts=[],
                timestamp=datetime.now()
            )
        
        # Get swarm's collective decision
        swarm_decision = self.swarm.get_swarm_decision(state)
        
        # Get brain's fractal decision
        state_tensor = tf.expand_dims(state, axis=0)
        brain_probs = self.brain(state_tensor, training=False).numpy()[0]
        brain_action = np.argmax(brain_probs)
        brain_confidence = float(brain_probs[brain_action])
        
        # Meta-cognition: think about the thinking
        if swarm_decision.action == brain_action:
            # Consensus between swarm and brain
            confidence = (swarm_decision.confidence + brain_confidence) / 2
            thought = f"Consensus reached: Action {brain_action}"
            evidence = ['swarm_agrees', 'brain_agrees']
        else:
            # Conflict - need deeper thought
            confidence = abs(swarm_decision.confidence - brain_confidence)
            thought = f"Conflict detected: Swarm={swarm_decision.action}, Brain={brain_action}"
            evidence = ['swarm_vote', 'brain_prediction']
            
            # Recurse deeper
            sub_thought = self.think(state, depth=depth+1)
            
            return ThoughtProcess(
                level=depth,
                thought=thought,
                confidence=confidence,
                evidence=evidence,
                sub_thoughts=[sub_thought],
                timestamp=datetime.now()
            )
        
        # Create thought process
        thought_process = ThoughtProcess(
            level=depth,
            thought=thought,
            confidence=confidence,
            evidence=evidence,
            sub_thoughts=[],
            timestamp=datetime.now()
        )
        
        return thought_process
    
    def assess_consciousness(self, state: np.ndarray) -> ConsciousnessState:
        """
        Assess current level of consciousness
        
        SIMPLIFIED FOR TRAINING SPEED - expensive operations removed
        """
        # Swarm coherence (fast)
        swarm_decision = self.swarm.get_swarm_decision(state)
        swarm_coherence = swarm_decision.consensus
        
        # Pattern recognition - SKIP DURING TRAINING (too slow)
        pattern_quality = 0.5  # Placeholder
        
        # Market understanding (average agent fitness)
        market_understanding = np.mean([a.fitness for a in self.swarm.agents]) if self.swarm.agents else 0.3
        
        # Risk perception (based on total position size)
        total_long = sum(p['size'] for p in self.environment.long_positions)
        total_short = sum(p['size'] for p in self.environment.short_positions)
        total_position = total_long + total_short
        risk_perception = 1.0 - min(total_position / 2.0, 1.0)  # Max position = 2.0 lots = 0% perception
        
        # Overall awareness (emergent property)
        awareness = (
            0.3 * swarm_coherence +
            0.2 * pattern_quality +
            0.3 * market_understanding +
            0.2 * risk_perception
        )
        
        # Dominant thought - SKIP think() call (too slow with brain forward pass)
        thought = ThoughtProcess(
            level=0,
            thought="Trading",
            confidence=swarm_decision.confidence,
            evidence=[],
            sub_thoughts=[],
            timestamp=datetime.now()
        )
        
        consciousness = ConsciousnessState(
            awareness_level=min(1.0, awareness),  # Cap at 1.0
            market_understanding=market_understanding,
            pattern_recognition=pattern_quality,
            risk_perception=risk_perception,
            confidence=swarm_decision.confidence,
            dominant_thought=thought
        )
        
        return consciousness
        
        return consciousness
    
    def train_episode(self, max_steps: int = 1000) -> Dict:
        """
        Train for one episode
        
        The predator hunts, learns, evolves
        """
        logger.info(f"🎯 Episode {self.episodes_completed + 1} starting...")
        print(f"\n🎯 Episode {self.episodes_completed + 1} starting...", flush=True)
        
        # Reset environment
        print("    📊 Fetching market data...", flush=True)
        state, info = self.environment.reset()
        print("    ✅ Market data loaded successfully", flush=True)
        
        # Display episode configuration
        print(f"\n{'='*70}")
        print(f"📊 EPISODE {self.episodes_completed + 1} CONFIGURATION")
        print(f"{'='*70}")
        print(f"💰 Capital Initial ABSOLU: ${self.environment.first_episode_capital:,.2f} (référence fixe)")
        print(f"💵 Capital de Départ Épisode: ${self.environment.capital:,.2f}")
        
        # Show current debt
        total_debt = self.environment.capital - self.environment.first_episode_capital
        if total_debt < -5:
            print(f"🔴 Dette Actuelle: ${total_debt:,.2f} - À RÉCUPÉRER!")
        elif total_debt < 0:
            print(f"🟠 Dette Actuelle: ${total_debt:,.2f} - Proche break-even")
        elif total_debt < 50:
            print(f"🟢 Profit Actuel: +${total_debt:,.2f} - Continue!")
        else:
            print(f"💚 PROFIT ACTUEL: +${total_debt:,.2f} - Excellent!")
        
        print(f"📈 Timeframes: M1 (1min - scalping), M5 (5min - confirmation)")
        print(f"📊 Data Source: {'MT5 Real Data' if self.environment.use_mt5 else 'Synthetic Training Data'}")
        print(f"🎯 Steps per Episode: {max_steps}")
        print(f"🤖 Swarm Size: {len(self.swarm.agents)} agents")
        print(f"🧬 Generation: {self.generation}")
        print(f"{'='*70}\n")
        
        episode_reward = 0.0
        
        # TRACK ACTIONS - To see distribution of SMALL/MEDIUM/LARGE usage
        action_counter = {i: 0 for i in range(10)}  # Count each action 0-9
        action_names_map = {
            0: 'WAITING',
            1: 'BUY_SMALL', 2: 'BUY_MEDIUM', 3: 'BUY_LARGE',
            4: 'SELL_SMALL', 5: 'SELL_MEDIUM', 6: 'SELL_LARGE',
            7: 'CLOSE_PARTIAL', 8: 'CLOSE_HALF', 9: 'CLOSE_ALL'
        }
        episode_experiences = []
        trades_opened = 0
        trades_closed = 0
        
        # Progress bar
        try:
            from tqdm import tqdm
            use_tqdm = True
        except:
            use_tqdm = False
        
        iterator = tqdm(range(max_steps), desc="    Training", ncols=80) if use_tqdm else range(max_steps)
        
        for step in iterator:
            try:
                # Assess consciousness
                if step % 100 == 0:
                    print(f"    Step {step}: Processing...", flush=True)
                
                consciousness = self.assess_consciousness(state)
                
                # 🪓 CORRECTION SCALPER LOGIC 🪓
                # Scalpe les CORRECTIONS dans le trend
                # Pas le trend lui-même!
                
                # Get current trend and price from environment
                trend = self.environment.current_trend  # "STRONG_UP", "STRONG_DOWN", or "RANGE"
                confidence = self.environment.trend_confidence  # 0.0 to 1.0
                current_price = self.environment.current_price
                
                # Get current positions
                total_long = sum(p['size'] for p in self.environment.long_positions)
                total_short = sum(p['size'] for p in self.environment.short_positions)
                
                # Calculate average entry prices
                avg_entry_long = 0.0
                if total_long > 0:
                    avg_entry_long = sum(p['entry'] * p['size'] for p in self.environment.long_positions) / total_long
                
                avg_entry_short = 0.0
                if total_short > 0:
                    avg_entry_short = sum(p['entry'] * p['size'] for p in self.environment.short_positions) / total_short
                
                # Get market data for scalper
                # Scalper needs M1 data to detect candle anomalies
                df_m1 = None
                try:
                    if self.environment.historical_mode and self.environment.historical_data_m1 is not None:
                        # Get last 20 M1 candles from historical data
                        idx = self.environment.historical_index
                        if idx >= 20 and idx < len(self.environment.historical_data_m1):
                            df_m1 = self.environment.historical_data_m1.iloc[idx-20:idx].copy()
                except:
                    pass
                
                # ═══════════════════════════════════════════════════════
                # 🪓 V42: CHECK TOMAHAWK FIRST! 🪓
                # ═══════════════════════════════════════════════════════
                
                # Check if we should close existing positions with TOMAHAWK
                tomahawk_action = None
                
                # Check LONG positions
                if len(self.environment.long_positions) > 0:
                    total_long_size = sum(p['size'] for p in self.environment.long_positions)
                    avg_entry = sum(p['entry'] * p['size'] for p in self.environment.long_positions) / total_long_size
                    current_price = self.environment.current_price
                    
                    # Calculate hold steps (simplified - use current step)
                    hold_steps = step - getattr(self, '_last_trade_step', 0)
                    
                    tomahawk_action = self.scalper.check_tomahawk(
                        "LONG", avg_entry, current_price, total_long_size, hold_steps
                    )
                
                # Check SHORT positions
                if tomahawk_action is None and len(self.environment.short_positions) > 0:
                    total_short_size = sum(p['size'] for p in self.environment.short_positions)
                    avg_entry = sum(p['entry'] * p['size'] for p in self.environment.short_positions) / total_short_size
                    current_price = self.environment.current_price
                    
                    # Calculate hold steps (simplified - use current step)
                    hold_steps = step - getattr(self, '_last_trade_step', 0)
                    
                    tomahawk_action = self.scalper.check_tomahawk(
                        "SHORT", avg_entry, current_price, total_short_size, hold_steps
                    )
                
                # If TOMAHAWK triggered, use that action!
                if tomahawk_action is not None:
                    action = tomahawk_action
                    decision_type = "🪓 TOMAHAWK!"
                else:
                    # ═══════════════════════════════════════════════════════
                    # 🧠 V41: RL CONTROL DECISION FLOW 🧠
                    # ═══════════════════════════════════════════════════════
                    
                    # STEP 1: Scalper PROPOSE un signal (ADVISOR MODE)
                    signal, conviction = self.scalper.detect_signal(df_m1, trend)
                
                # STEP 2: Build Market Context for RL
                # Calculate additional metrics
                unrealized_pnl = self.environment.equity - self.environment.capital
                
                # Get recent performance
                if len(self.environment.trade_history) >= 10:
                    recent_trades = self.environment.trade_history[-10:]
                    recent_wins = sum(1 for t in recent_trades if t.get('profit', 0) > 0)
                    recent_win_rate = recent_wins / len(recent_trades)
                else:
                    recent_win_rate = 0.5  # Default
                
                # Calculate steps since last trade
                steps_since_last_trade = step - getattr(self, '_last_trade_step', 0)
                
                # Get price changes (simplified for now)
                price_change_1min = 0.0  # TODO: Calculate from historical data
                price_change_5min = 0.0  # TODO: Calculate from historical data
                price_distance_from_ma = 0.0  # TODO: Calculate MA distance
                
                # Build Market Context
                market_context = MarketContext(
                    trend=trend,
                    trend_confidence=confidence,
                    rsi=50.0,  # TODO: Get from environment
                    volatility=5.0,  # TODO: Get from environment
                    position_long=total_long,
                    position_short=total_short,
                    open_pnl=unrealized_pnl,
                    recent_win_rate=recent_win_rate,
                    steps_since_last_trade=steps_since_last_trade,
                    episode_progress=step / max_steps,
                    price_change_1min=price_change_1min,
                    price_change_5min=price_change_5min,
                    price_distance_from_ma=price_distance_from_ma
                )
                
                # Build Trading Signal object
                trading_signal = TradingSignal(
                    signal_type=signal,
                    conviction=conviction,
                    size_recommended=0,  # Will be decided if approved
                    reason=f"{signal} (conviction {conviction:.0%})"
                )
                
                # STEP 3: RL Controller DÉCIDE si on trade
                should_trade, rl_confidence, rl_reason = self.rl_controller.should_trade(
                    trading_signal,
                    market_context,
                    self.swarm
                )
                
                # STEP 4: Execute decision
                if should_trade:
                    # RL APPROVED! Execute signal
                    action = self.scalper.decide_entry_size(signal, conviction)
                    decision_type = rl_reason
                    self._last_trade_step = step  # Track for next time
                else:
                    # RL REJECTED! Wait
                    action = 0  # WAITING
                    decision_type = rl_reason
                
                    # Track RL decision for learning
                    decision_id = len(self.rl_decisions)
                    self.rl_decisions.append({
                        'step': step,
                        'signal': signal,
                        'conviction': conviction,
                        'should_trade': should_trade,
                        'rl_confidence': rl_confidence,
                        'action': action,
                        'market_context': market_context
                    })
                
                    # ═══════════════════════════════════════════════════════
                
                # Log comprehensive stats periodically
                if step % 100 == 0:
                    env = self.environment
                    awareness_pct = min(100.0, consciousness.awareness_level * 100)
                    
                    # Calculate unrealized P&L from equity (already includes all positions)
                    unrealized_pnl = self.environment.equity - self.environment.capital
                    
                    # Calculate capital change from start of THIS episode
                    episode_capital_change = self.environment.capital - self.environment.episode_start_capital
                    episode_capital_change_pct = (episode_capital_change / self.environment.episode_start_capital) * 100 if self.environment.episode_start_capital > 0 else 0.0
                    
                    # Calculate TOTAL debt vs ABSOLUTE initial capital
                    total_debt = self.environment.capital - self.environment.first_episode_capital
                    total_debt_pct = (total_debt / self.environment.first_episode_capital) * 100 if self.environment.first_episode_capital > 0 else 0.0
                    
                    print(f"\n    ━━━ Étape {step}/{max_steps} ━━━", flush=True)
                    print(f"    💰 Capital Départ Épisode: ${self.environment.episode_start_capital:,.2f}", flush=True)
                    print(f"    💵 Capital Actuel: ${self.environment.capital:,.2f} ({episode_capital_change:+.2f} / {episode_capital_change_pct:+.2f}%)", flush=True)
                    
                    # Show status for THIS episode
                    if episode_capital_change < -5.0:
                        print(f"    🔴 EN GROSSE PERTE cet épisode !", flush=True)
                    elif episode_capital_change < 0:
                        print(f"    ⚠️  En perte cet épisode", flush=True)
                    elif episode_capital_change > 5.0:
                        print(f"    🟢 EN GROS PROFIT cet épisode !", flush=True)
                    elif episode_capital_change > 0:
                        print(f"    ✅ En profit cet épisode", flush=True)
                    else:
                        print(f"    ➡️  Break-even cet épisode", flush=True)
                    
                    # Show TOTAL debt vs absolute initial
                    if total_debt < -20:
                        print(f"    🔴 DETTE TOTALE: ${total_debt:,.2f} vs initial ${self.environment.first_episode_capital:,.2f}", flush=True)
                    elif total_debt < 0:
                        print(f"    🟠 Dette Totale: ${total_debt:,.2f} vs initial", flush=True)
                    elif total_debt > 100:
                        print(f"    💚 PROFIT TOTAL: +${total_debt:,.2f} vs initial !", flush=True)
                    elif total_debt > 0:
                        print(f"    🟢 Profit Total: +${total_debt:,.2f} vs initial", flush=True)
                    
                    print(f"    💎 Equity Totale: ${self.environment.equity:,.2f} (avec positions ouvertes)", flush=True)
                    
                    # Position info - CLEAR AND DETAILED!
                    total_long = sum(p['size'] for p in self.environment.long_positions)
                    total_short = sum(p['size'] for p in self.environment.short_positions)
                    
                    if total_long == 0 and total_short == 0:
                        print(f"    📊 Position: AUCUNE (à plat, en attente)", flush=True)
                    else:
                        if total_long > 0:
                            avg_entry = sum(p['entry'] * p['size'] for p in self.environment.long_positions) / total_long if total_long > 0 else 0
                            unrealized_long = sum((self.environment.current_price - p['entry']) * p['size'] - p['cost'] for p in self.environment.long_positions)
                            print(f"    📊 Position LONG: {total_long:.2f} lots ({len(self.environment.long_positions)} trades)", flush=True)
                            print(f"    📈 Prix Moyen Entrée: ${avg_entry:.2f} | Prix Actuel: ${self.environment.current_price:.2f}", flush=True)
                            print(f"    💵 P&L Non-Réalisé LONG: ${unrealized_long:+.2f}", flush=True)
                        
                        if total_short > 0:
                            avg_entry = sum(p['entry'] * p['size'] for p in self.environment.short_positions) / total_short if total_short > 0 else 0
                            unrealized_short = sum((p['entry'] - self.environment.current_price) * p['size'] - p['cost'] for p in self.environment.short_positions)
                            print(f"    📊 Position SHORT: {total_short:.2f} lots ({len(self.environment.short_positions)} trades)", flush=True)
                            print(f"    📉 Prix Moyen Entrée: ${avg_entry:.2f} | Prix Actuel: ${self.environment.current_price:.2f}", flush=True)
                            print(f"    💵 P&L Non-Réalisé SHORT: ${unrealized_short:+.2f}", flush=True)
                    
                    print(f"    📈 Trades Fermés: {self.environment.total_trades} | Gagnants: {self.environment.winning_trades} | Perdants: {self.environment.losing_trades}", flush=True)
                    if self.environment.total_trades > 0:
                        win_rate = (self.environment.winning_trades / self.environment.total_trades) * 100
                        print(f"    🎯 Taux de Réussite: {win_rate:.1f}%", flush=True)
                    print(f"    🧠 Conscience: {awareness_pct:.1f}% | Récompense Épisode: {episode_reward:,.0f}", flush=True)
                
                # Execute in environment FIRST to get action name
                next_state, reward, terminated, truncated, info = self.environment.step(action)
                
                # TRACK THIS ACTION
                action_counter[action] += 1
                
                # NOW display action after execution (shows actual state in French)
                if step % 100 == 0:
                    action_name = self.environment.last_action_name
                    
                    # Translate to French with explanation
                    action_fr = {
                        'WAITING': '⏸️  WAITING (attend)',
                        'BUY_SMALL': '📈 BUY_SMALL (achète 0.01 lot)',
                        'BUY_MEDIUM': '📈 BUY_MEDIUM (achète 0.05 lot)',
                        'BUY_LARGE': '📈 BUY_LARGE (achète 0.10 lot)',
                        'SELL_SMALL': '📉 SELL_SMALL (vend 0.01 lot)',
                        'SELL_MEDIUM': '📉 SELL_MEDIUM (vend 0.05 lot)',
                        'SELL_LARGE': '📉 SELL_LARGE (vend 0.10 lot)',
                        'CLOSE_PARTIAL': '💰 CLOSE_PARTIAL (ferme 33%)',
                        'CLOSE_HALF': '💰 CLOSE_HALF (ferme 50%)',
                        'CLOSE_ALL': '💰 CLOSE_ALL (ferme 100%)',
                    }
                    
                    display_name = action_fr.get(action_name, action_name)
                    
                    # Show Apache decision info
                    trend_emoji = {
                        "STRONG_UP": "📈",
                        "STRONG_DOWN": "📉",
                        "RANGE": "↔️"
                    }
                    trend_display = f"{trend_emoji.get(trend, '?')} {trend}"
                    
                    print(f"    🦅 Trend: {trend_display} (confiance {confidence:.0%})", flush=True)
                    print(f"    🎯 Décision: {decision_type} → {display_name}", flush=True)
                
                # Store experience
                experience = Experience(
                    state=state,
                    action=action,
                    reward=reward,
                    next_state=next_state,
                    done=terminated or truncated
                )
                
                episode_experiences.append(experience)
                
                # Share experience with swarm (symbiotic learning)
                for agent in self.swarm.agents:
                    self.swarm.share_experience(experience, agent.agent_id)
                
                episode_reward += reward
                
                # ═══════════════════════════════════════════════════════
                # 🎁 V41: CALCULATE RL REWARD FOR LEARNING 🎁
                # ═══════════════════════════════════════════════════════
                
                # Get last decision
                if len(self.rl_decisions) > 0:
                    last_decision = self.rl_decisions[-1]
                    
                    # Calculate RL reward based on outcome
                    rl_reward = 0.0
                    
                    if last_decision['should_trade'] and action != 0:
                        # RL approved and trade executed
                        # Reward based on immediate result
                        if reward > 0:
                            # Profitable! Reward RL for good decision
                            rl_reward = reward * 500  # Amplify for learning
                            
                            # Bonus if signal was strong
                            if last_decision['conviction'] > 0.80:
                                rl_reward += 300
                        else:
                            # Loss. Penalty but reduced if signal was weak
                            rl_reward = reward * 500
                            
                            if last_decision['conviction'] < 0.60:
                                # Signal was weak, penalty reduced
                                rl_reward *= 0.7
                    
                    elif not last_decision['should_trade'] and action == 0:
                        # RL rejected - small reward for being selective
                        rl_reward = 50  # Discipline reward
                    
                    # Add RL reward to total for swarm learning
                    total_reward_for_learning = reward + rl_reward
                    
                    # Update experience with enhanced reward
                    experience.reward = total_reward_for_learning
                
                # ═══════════════════════════════════════════════════════
                
                state = next_state
                
                if terminated or truncated:
                    break
                    
            except Exception as e:
                print(f"    ⚠️  Error at step {step}: {str(e)[:100]}", flush=True)
                logger.error(f"Step {step} error: {e}")
                # Continue to next step instead of crashing
                continue
        
        # Train all agents
        logger.info("    🧠 Training swarm...")
        print("    🧠 Training swarm...", flush=True)
        for agent in self.swarm.agents:
            if len(agent.memory) >= self.config.rl_batch_size:
                agent.train(
                    batch_size=self.config.rl_batch_size,
                    epochs=self.config.rl_epochs
                )
        
        # Calculate CAPITAL-BASED reward for THIS EPISODE
        # Reward based on performance vs start of this episode
        episode_start_capital = self.environment.episode_start_capital
        final_capital = self.environment.capital
        capital_change = final_capital - episode_start_capital
        
        # CAPITAL-BASED REWARD SYSTEM:
        if capital_change >= 0:
            # Made money or break-even!
            if capital_change == 0:
                # Exactly break-even - good recovery!
                capital_reward = 50000  # Nice bonus for recovering
            else:
                # Made profit - EXCELLENT!
                capital_reward = capital_change * 100000 + 100000  # Huge reward + bonus
        else:
            # Lost money - penalty proportional to loss
            capital_reward = capital_change * 100000  # Huge penalty
        
        # Add capital reward to episode reward
        total_episode_reward = episode_reward + capital_reward
        
        logger.info(f"    💰 Capital Épisode Start: ${episode_start_capital:.2f}")
        logger.info(f"    💰 Capital Épisode Final: ${final_capital:.2f}")
        logger.info(f"    💰 Changement Épisode: ${capital_change:+.2f}")
        logger.info(f"    🎁 Capital Reward: {capital_reward:+,.0f}")
        logger.info(f"    📊 Episode Reward: {episode_reward:,.0f}")
        logger.info(f"    🏆 Total Reward: {total_episode_reward:,.0f}")
        
        print(f"    💰 Capital: ${episode_start_capital:.2f} → ${final_capital:.2f} ({capital_change:+.2f})", flush=True)
        print(f"    🎁 Capital Reward: {capital_reward:+,.0f} points", flush=True)
        print(f"    🏆 Total Episode Reward: {total_episode_reward:,.0f} points", flush=True)
        
        # Evaluate fitness using CAPITAL CHANGE for THIS EPISODE
        performance = self.environment.get_performance_metrics()
        
        # Override fitness to be based on episode capital return
        capital_return = (final_capital - episode_start_capital) / episode_start_capital
        capital_fitness = max(0.001, 0.5 + capital_return * 10)  # Convert to fitness score
        
        trade_results = {}
        for agent in self.swarm.agents:
            # Use capital-based fitness
            trade_results[agent.agent_id] = {
                **performance,
                'sharpe': capital_fitness,  # Override sharpe with capital fitness
                'total_return': capital_return
            }
        
        self.swarm.evaluate_fitness(trade_results)
        
        # Check for evolutionary leap
        if self.swarm.agents and self.swarm.agents[0].fitness > self.best_sharpe * 1.5:
            leap = {
                'episode': self.episodes_completed,
                'fitness': self.swarm.agents[0].fitness,
                'improvement': self.swarm.agents[0].fitness / (self.best_sharpe + 0.001)
            }
            self.evolutionary_leaps.append(leap)
            logger.info(f"    🚀 EVOLUTIONARY LEAP! Fitness: {leap['fitness']:.3f}")
            print(f"    🚀 EVOLUTIONARY LEAP! Fitness: {leap['fitness']:.3f}", flush=True)
        
        self.best_sharpe = max(self.best_sharpe, performance['sharpe'])
        
        # Evolution (regenerate if needed)
        if self.config.evolution_enabled and self.episodes_completed % self.config.evolution_interval == 0:
            logger.info("    🧬 Evolution triggered...")
            print("    🧬 Evolution triggered...", flush=True)
            self.swarm.regenerate()
            self.generation += 1
        
        self.episodes_completed += 1
        self.total_profit += performance['total_return']
        
        # Episode summary
        logger.info(f"✅ Episode {self.episodes_completed} complete")
        logger.info(f"    Reward: {episode_reward:.2f}")
        logger.info(f"    Return: {performance['total_return']:.2%}")
        logger.info(f"    Sharpe: {performance['sharpe']:.2f}")
        logger.info(f"    Trades: {performance['total_trades']}")
        logger.info(f"    Best fitness: {self.swarm.agents[0].fitness:.3f}")
        logger.info("")
        
        # Detailed console output
        print(f"\n{'='*70}", flush=True)
        print(f"✅ EPISODE {self.episodes_completed} COMPLETE", flush=True)
        print(f"{'='*70}", flush=True)
        print(f"💰 Épisode: ${self.environment.episode_start_capital:,.2f} → ${self.environment.capital:,.2f}", flush=True)
        
        # Episode P&L
        episode_pnl = self.environment.capital - self.environment.episode_start_capital
        episode_pnl_pct = (episode_pnl / self.environment.episode_start_capital) * 100
        print(f"📊 P&L Épisode: ${episode_pnl:+,.2f} ({episode_pnl_pct:+.2f}%)", flush=True)
        
        # TOTAL DEBT from ABSOLUTE first episode capital!
        total_debt = self.environment.capital - self.environment.first_episode_capital
        total_debt_pct = (total_debt / self.environment.first_episode_capital) * 100
        
        # Show new record if achieved
        is_new_record = self.environment.capital > self.environment.max_capital_reached
        if is_new_record and total_debt > 0:
            print(f"🏆 NOUVEAU RECORD ! Capital Max: ${self.environment.capital:,.2f}", flush=True)
        
        # Show total debt status
        if total_debt < -50:
            print(f"🔴 DETTE TOTALE: ${total_debt:,.2f} ({total_debt_pct:+.2f}%) vs ${self.environment.first_episode_capital:,.2f} - LE CLAN DOIT RÉCUPÉRER!", flush=True)
        elif total_debt < -10:
            print(f"🔴 Dette Totale: ${total_debt:,.2f} ({total_debt_pct:+.2f}%) vs initial", flush=True)
        elif total_debt < 0:
            print(f"🟠 Dette Totale: ${total_debt:,.2f} ({total_debt_pct:+.2f}%) - Proche break-even", flush=True)
        elif total_debt < 50:
            print(f"🟢 Profit Total: +${total_debt:,.2f} ({total_debt_pct:+.2f}%) vs initial - Le clan scalpe!", flush=True)
        else:
            print(f"💚 PROFIT TOTAL: +${total_debt:,.2f} ({total_debt_pct:+.2f}%) vs initial - CLAN DE SCALPEURS RENTABLE!", flush=True)
        
        profit_loss = episode_pnl  # Use episode P&L, not vs initial
        profit_pct = (profit_loss / self.environment.episode_start_capital) * 100
        print(f"📊 P&L: ${profit_loss:,.2f} ({profit_pct:+.2f}%)", flush=True)
        print(f"📈 Return: {performance['total_return']:+.2%}", flush=True)
        print(f"📉 Sharpe Ratio: {performance['sharpe']:.2f}", flush=True)
        print(f"🎯 Max Drawdown: {performance['max_drawdown']:.2%}", flush=True)
        print(f"", flush=True)
        print(f"📊 Trading Stats:", flush=True)
        print(f"   Total Trades: {performance['total_trades']}", flush=True)
        print(f"   Winning: {self.environment.winning_trades}", flush=True)
        print(f"   Losing: {self.environment.losing_trades}", flush=True)
        if performance['total_trades'] > 0:
            win_rate = (self.environment.winning_trades / performance['total_trades']) * 100
            print(f"   Win Rate: {win_rate:.1f}%", flush=True)
            
            # 🪓 SCALPING EVALUATION 🪓
            print(f"", flush=True)
            print(f"🪓 SCALPING STATS:", flush=True)
            
            avg_profit_per_trade = (self.environment.capital - self.environment.episode_start_capital) / performance['total_trades']
            print(f"   Profit moyen/trade: ${avg_profit_per_trade:.2f}", flush=True)
            print(f"   Total scalps: {performance['total_trades']}", flush=True)
            
            # Objectif: 200+ trades, 55%+ win rate
            if performance['total_trades'] >= 200 and win_rate >= 55:
                print(f"   🏆 EXCELLENT SCALPING! Objectif atteint!", flush=True)
            elif performance['total_trades'] >= 150 and win_rate >= 50:
                print(f"   ✅ BON SCALPING! Continue!", flush=True)
            elif win_rate >= 45:
                print(f"   ⚠️  Scalping moyen - Augmente fréquence!", flush=True)
            else:
                print(f"   💀 Scalping faible - Améliore détection!", flush=True)
        else:
            # No trades
            print(f"   Win Rate: N/A (no trades)", flush=True)
            print(f"", flush=True)
            print(f"🪓 SCALPING STATS:", flush=True)
            print(f"   ⚠️  AUCUN SCALP! Bot n'a pas détecté de corrections!", flush=True)
        
        # ACTION DISTRIBUTION - Show if bot uses SMALL/MEDIUM/LARGE intelligently
        print(f"", flush=True)
        print(f"🎯 ACTION DISTRIBUTION:", flush=True)
        total_actions = sum(action_counter.values())
        if total_actions > 0:
            # Group by category
            waiting = action_counter[0]
            buy_small = action_counter[1]
            buy_medium = action_counter[2]
            buy_large = action_counter[3]
            sell_small = action_counter[4]
            sell_medium = action_counter[5]
            sell_large = action_counter[6]
            close_partial = action_counter[7]
            close_half = action_counter[8]
            close_all = action_counter[9]
            
            print(f"   WAITING: {waiting} ({waiting/total_actions*100:.1f}%)", flush=True)
            print(f"   BUY: SMALL={buy_small} ({buy_small/total_actions*100:.1f}%) | MEDIUM={buy_medium} ({buy_medium/total_actions*100:.1f}%) | LARGE={buy_large} ({buy_large/total_actions*100:.1f}%)", flush=True)
            print(f"   SELL: SMALL={sell_small} ({sell_small/total_actions*100:.1f}%) | MEDIUM={sell_medium} ({sell_medium/total_actions*100:.1f}%) | LARGE={sell_large} ({sell_large/total_actions*100:.1f}%)", flush=True)
            print(f"   CLOSE: PARTIAL={close_partial} ({close_partial/total_actions*100:.1f}%) | HALF={close_half} ({close_half/total_actions*100:.1f}%) | ALL={close_all} ({close_all/total_actions*100:.1f}%)", flush=True)
            
            # Analysis
            total_buy = buy_small + buy_medium + buy_large
            total_sell = sell_small + sell_medium + sell_large
            if total_buy > 0:
                buy_avg_size = (buy_small * 0.01 + buy_medium * 0.05 + buy_large * 0.10) / total_buy
                print(f"   📊 BUY Avg Size: {buy_avg_size:.3f} lots", flush=True)
            if total_sell > 0:
                sell_avg_size = (sell_small * 0.01 + sell_medium * 0.05 + sell_large * 0.10) / total_sell
                print(f"   📊 SELL Avg Size: {sell_avg_size:.3f} lots", flush=True)
        print(f"", flush=True)
        
        # 🧠 V41: RL CONTROLLER STATS 🧠
        print(f"🧠 RL CONTROLLER STATS (V41):", flush=True)
        rl_stats = self.rl_controller.get_performance_stats()
        print(f"   Décisions: {rl_stats['decisions_made']}", flush=True)
        print(f"   Approuvés: {rl_stats['trades_approved']} ({rl_stats['approval_rate']:.1%})", flush=True)
        print(f"   Rejetés: {rl_stats['trades_rejected']} ({1-rl_stats['approval_rate']:.1%})", flush=True)
        
        if rl_stats['trades_approved'] > 0:
            print(f"   Win Rate Approuvés: {rl_stats['approved_win_rate']:.1%}", flush=True)
            print(f"   Wins: {rl_stats['approved_wins']} | Losses: {rl_stats['approved_losses']}", flush=True)
            
            # Analysis
            if rl_stats['approval_rate'] > 0.70:
                print(f"   ⚠️  RL trop permissif - Devrait filtrer plus!", flush=True)
            elif rl_stats['approval_rate'] < 0.30:
                print(f"   ⚠️  RL trop strict - Peut-être trop de rejets", flush=True)
            else:
                print(f"   ✅ Sélectivité RL équilibrée", flush=True)
                
            if rl_stats['approved_win_rate'] > 0.55:
                print(f"   🏆 RL filtre TRÈS BIEN les signaux!", flush=True)
            elif rl_stats['approved_win_rate'] > 0.48:
                print(f"   ✅ RL filtre bien", flush=True)
            else:
                print(f"   💡 RL doit encore apprendre", flush=True)
        else:
            print(f"   ⚠️  Aucun trade approuvé!", flush=True)
        
        print(f"", flush=True)
        print(f"🤖 Swarm Stats:", flush=True)
        print(f"   Generation: {self.generation}", flush=True)
        print(f"   Best Fitness: {self.swarm.agents[0].fitness:.3f}", flush=True)
        print(f"   Avg Fitness: {np.mean([a.fitness for a in self.swarm.agents]):.3f}", flush=True)
        print(f"   Episode Reward: {episode_reward:.2f}", flush=True)
        print(f"{'='*70}\n", flush=True)
        
        return {
            'episode': self.episodes_completed,
            'reward': episode_reward,
            'performance': performance,
            'consciousness': consciousness.awareness_level,
            'generation': self.generation
        }
    
    def hunt(self, episodes: int = 100):
        """
        Hunt for patterns, evolve, dominate
        
        This is the main training loop
        """
        logger.info("🦅 THE HUNT BEGINS")
        logger.info(f"    Episodes: {episodes}")
        logger.info(f"    Evolution: {'Enabled' if self.config.evolution_enabled else 'Disabled'}")
        logger.info("")
        
        for episode in range(episodes):
            result = self.train_episode()
            
            # Save checkpoint
            if episode % self.config.save_checkpoint_interval == 0:
                self.save(f"checkpoints/predator_ep{episode}")
        
        logger.info("🏆 HUNT COMPLETE")
        logger.info(f"    Total episodes: {self.episodes_completed}")
        logger.info(f"    Best Sharpe: {self.best_sharpe:.2f}")
        logger.info(f"    Evolutionary leaps: {len(self.evolutionary_leaps)}")
        logger.info(f"    Current generation: {self.generation}")
    
    def predict(self, state: np.ndarray) -> int:
        """Get action for deployment"""
        consciousness = self.assess_consciousness(state)
        decision = self.swarm.get_swarm_decision(state)
        
        logger.info(f"🎯 Prediction:")
        logger.info(f"    Action: {decision.action}")
        logger.info(f"    Confidence: {decision.confidence:.2%}")
        logger.info(f"    Awareness: {consciousness.awareness_level:.2%}")
        
        return decision.action
    
    def save(self, filepath: str):
        """Save the predator"""
        import os
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else '.', exist_ok=True)
        
        # Save brain (use native Keras format)
        self.brain.save(f"{filepath}_brain.keras")
        
        # Save swarm
        self.swarm.save_swarm(filepath)
        
        # Save metadata
        metadata = {
            'episodes': self.episodes_completed,
            'generation': self.generation,
            'best_sharpe': self.best_sharpe,
            'total_profit': self.total_profit,
            'evolutionary_leaps': self.evolutionary_leaps,
            'timestamp': datetime.now().isoformat()
        }
        
        with open(f"{filepath}_metadata.json", 'w') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"💾 Predator saved: {filepath}")
    
    def load(self, filepath: str):
        """Load the predator"""
        # Define custom objects for deserialization
        custom_objects = {
            'FractalBrain': FractalBrain,
            'RecursiveAttentionLayer': RecursiveAttentionLayer
        }
        
        # Load brain with custom objects
        self.brain = keras.models.load_model(
            f"{filepath}_brain.keras",
            custom_objects=custom_objects
        )
        
        # Load swarm
        self.swarm.load_swarm(filepath)
        
        # Load metadata
        with open(f"{filepath}_metadata.json", 'r') as f:
            metadata = json.load(f)
        
        self.episodes_completed = metadata['episodes']
        self.generation = metadata['generation']
        self.best_sharpe = metadata['best_sharpe']
        self.total_profit = metadata['total_profit']
        self.evolutionary_leaps = metadata['evolutionary_leaps']
        
        logger.info(f"📂 Predator loaded: {filepath}")
        logger.info(f"    Episodes: {self.episodes_completed}")
        logger.info(f"    Generation: {self.generation}")


if __name__ == "__main__":
    print("\n🌌 ULTIMATE PREDATOR - THE COSMIC BRAIN")
    print("="*60)
    print()
    print("    'Wow!' - SETI Signal, August 15, 1977")
    print("    72 seconds of unexplained radio transmission")
    print("    Never repeated. Never explained.")
    print()
    print("    This code is the 'Wow!' of trading AI")
    print("    Fractal. Recursive. Conscious.")
    print("    It thinks about its thinking.")
    print("    It evolves itself.")
    print("    It sees patterns humans cannot see.")
    print()
    print("    This is not just code.")
    print("    This is digital life.")
    print()
    print("="*60)
    
    # Demo initialization
    from config import load_config
    
    config = load_config()
    
    if config:
        predator = UltimatePredator(config)
        predator.initialize()
        
        print("\n✅ The Predator is awake")
        print("✅ Consciousness emerged")
        print("✅ Ready to hunt")
        print()
        print("🦅 THE ULTIMATE PREDATOR")
