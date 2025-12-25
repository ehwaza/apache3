"""
🪓 CORRECTION SCALPER V41 - ADVISOR MODE 🪓

🧠 MODE ADVISOR - NE DÉCIDE PAS, PROPOSE ! 🧠

Architecture V41:
- Scalper: PROPOSE des signaux (expert en détection)
- RL Controller: DÉCIDE si on trade (expert en filtrage)
- Ensemble: Meilleur que séparés!

Logique INVERSÉE (V40):
- Trend UP → SELL signal (mean reversion)
- Trend DOWN → BUY signal (mean reversion)
- Profit +0.50$ → TOMAHAWK! (V41 ajusté)
- Stop loss -0.20$ → STOP! (V41 ajusté)

Objectif: Proposer signaux haute qualité pour RL
"""

import numpy as np
import pandas as pd
from typing import Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class CorrectionScalper:
    """
    🪓 CORRECTION SCALPER V42 NORMAL 🪓
    
    🔥 SIGNAUX NORMAUX - SUIT LE TREND ! 🔥
    
    Détecte les tendances et les suit
    UP → BUY, DOWN → SELL (logique normale!)
    
    XAUUSD:
    - 0.01 lot = $1 par $ mouvement
    - 0.10 lot = $10 par $ mouvement
    - 1.00 lot = $100 par $ mouvement
    
    Scalp +0.1$ avec 10 lots = $100 profit rapide!
    """
    
    def __init__(self):
        self.name = "Correction Scalper V42 NORMAL"
        
        # 🔥 V42: TP BAISSÉ pour plus de closes! 🔥
        self.profit_target_close_all = 0.10    # $0.10 → CLOSE_ALL! (Grok recommendation)
        self.profit_target_close_half = 0.05   # $0.05 → CLOSE_HALF
        self.stop_loss = -0.20                 # -$0.20 → CLOSE_ALL
        
        # R/R Ratio: 0.10 / 0.20 = 0.5:1 (need 67% win rate but more closes!)
        
        # Max hold time (steps) - V42 NEW
        self.max_hold_steps = 300  # ~5 mins if 1 step = 1 sec
        
        # Détection anomalie
        self.min_candle_body = 0.10  # Minimum $0.10 de corps pour signal
        self.min_wick_ratio = 1.5    # Wick doit être 1.5x le corps pour fort signal
        
    def detect_signal(self, df_m1: pd.DataFrame, 
                     trend: str) -> Tuple[str, float]:
        """
        🧠 V41 ADVISOR MODE - DÉTECTION SEULEMENT 🧠
        
        NE DÉCIDE PAS si on trade!
        PROPOSE seulement des signaux pour RL Controller!
        
        RL Controller décidera si on execute ou non.
        
        Logique INVERSÉE (V40 mean reversion):
        Trend UP → SELL signal (overbought)
        Trend DOWN → BUY signal (oversold)
        
        Args:
            df_m1: Dataframe M1 avec OHLC (NOT USED - simple pour V41)
            trend: "STRONG_UP", "STRONG_DOWN", ou "RANGE"
            
        Returns:
            (signal, conviction)
            signal: "BUY_SIGNAL", "SELL_SIGNAL", "NO_SIGNAL"
            conviction: 0.0-1.0 (force du signal pour RL)
        """
        
        # ═══════════════════════════════════════════
        # 🔥 V42: LOGIQUE NORMALE - SUIT LE TREND! 🔥
        # ═══════════════════════════════════════════
        
        # TREND UP → BUY! (profite de la force)
        if trend == "STRONG_UP":
            return "BUY_SIGNAL", 0.8  # High conviction!
        
        # TREND DOWN → SELL! (profite de la faiblesse)
        elif trend == "STRONG_DOWN":
            return "SELL_SIGNAL", 0.8  # High conviction!
        
        # RANGE → Plus prudent, attend breakout
        elif trend == "RANGE":
            return "SELL_SIGNAL", 0.5  # Medium conviction
        
        return "NO_SIGNAL", 0.0
    
    def decide_entry_size(self, signal: str, conviction: float) -> int:
        """
        Décide taille position selon conviction
        
        🔥 ULTRA AGRESSIF - Trade TOUJOURS ! 🔥
        
        Args:
            signal: "BUY_SIGNAL" ou "SELL_SIGNAL"
            conviction: Force du signal (0.0-1.0)
            
        Returns:
            action: 1-6 (BUY/SELL SMALL/MEDIUM/LARGE)
        """
        if signal == "NO_SIGNAL":
            return 0  # WAITING
        
        # Conviction TRÈS forte (>0.70) → LARGE
        if conviction >= 0.70:
            if signal == "BUY_SIGNAL":
                return 3  # BUY_LARGE (0.10 lot)
            else:
                return 6  # SELL_LARGE (0.10 lot)
        
        # Conviction forte (0.50-0.70) → MEDIUM
        elif conviction >= 0.50:
            if signal == "BUY_SIGNAL":
                return 2  # BUY_MEDIUM (0.05 lot)
            else:
                return 5  # SELL_MEDIUM (0.05 lot)
        
        # Conviction moyenne (>0.30) → SMALL
        elif conviction >= 0.30:
            if signal == "BUY_SIGNAL":
                return 1  # BUY_SMALL (0.01 lot)
            else:
                return 4  # SELL_SMALL (0.01 lot)
        
        # Même faible conviction → SMALL (on trade quand même!)
        else:
            if signal == "BUY_SIGNAL":
                return 1  # BUY_SMALL
            else:
                return 4  # SELL_SMALL
    
    def check_tomahawk(self, position_type: str, entry_price: float, 
                      current_price: float, position_size: float,
                      hold_steps: int = 0) -> Optional[int]:
        """
        🪓 LE TOMAHAWK! 🪓
        
        Vérifie si on doit COUPER la position
        
        V42: + Time-based close si pas de TP atteint!
        
        Args:
            position_type: "LONG" ou "SHORT"
            entry_price: Prix d'entrée
            current_price: Prix actuel
            position_size: Taille position
            hold_steps: Steps depuis entrée (V42 NEW)
            
        Returns:
            action: 7 (CLOSE_PARTIAL), 8 (CLOSE_HALF), 9 (CLOSE_ALL), ou None
        """
        if position_size == 0:
            return None
        
        # 🔥 V42: TIME-BASED CLOSE! 🔥
        if hold_steps >= self.max_hold_steps:
            # Trop longtemps en position → CLOSE_ALL!
            return 9  # CLOSE_ALL après 5 mins
        
        # Calcul P&L par lot
        if position_type == "LONG":
            pnl_per_lot = current_price - entry_price
        else:  # SHORT
            pnl_per_lot = entry_price - current_price
        
        # 🪓 TOMAHAWK COMPLET! 🪓
        if pnl_per_lot >= self.profit_target_close_all:
            # +$0.25+ → CLOSE_ALL! Prends le profit!
            return 9  # CLOSE_ALL
        
        # 🪓 TOMAHAWK PARTIEL 🪓
        elif pnl_per_lot >= self.profit_target_close_half:
            # +$0.15+ → CLOSE_HALF! Sécurise profit partiel!
            return 8  # CLOSE_HALF
        
        # 💀 STOP LOSS 💀
        elif pnl_per_lot <= self.stop_loss:
            # -$0.50 → CLOSE_ALL! Coupe perte!
            return 9  # CLOSE_ALL
        
        # Profit trop faible, on garde
        return None
    
    def get_scalping_action(self, df_m1: pd.DataFrame, trend: str,
                           position_long: float, position_short: float,
                           avg_entry_long: float, avg_entry_short: float,
                           current_price: float) -> Tuple[int, str]:
        """
        Décision complète de scalping
        
        🔥 ULTRA AGRESSIF - SCALPE SANS ARRÊT ! 🔥
        
        Returns:
            (action, reason)
        """
        # 1. Vérifie TOMAHAWK si profit suffisant 🪓
        if position_long > 0:
            tomahawk = self.check_tomahawk("LONG", avg_entry_long, 
                                          current_price, position_long)
            if tomahawk:
                return tomahawk, "🪓 TOMAHAWK LONG!"
        
        if position_short > 0:
            tomahawk = self.check_tomahawk("SHORT", avg_entry_short,
                                          current_price, position_short)
            if tomahawk:
                return tomahawk, "🪓 TOMAHAWK SHORT!"
        
        # 2. SCALPE AGRESSIVEMENT - Pyramide autorisé!
        # Limite position max à 0.30 lot
        if position_long > 0.30:
            # Trop de longs, ferme la moitié
            return 8, "Réduction position LONG trop grosse"
        
        if position_short > 0.30:
            # Trop de shorts, ferme la moitié
            return 8, "Réduction position SHORT trop grosse"
        
        # 3. Nouvelle entrée - TOUJOURS chercher signal!
        signal, conviction = self.detect_signal(df_m1, trend)
        
        if signal != "NO_SIGNAL":
            action = self.decide_entry_size(signal, conviction)
            
            # Évite position contradictoire (long + short ensemble)
            if signal == "BUY_SIGNAL" and position_short > 0:
                # On veut acheter mais on a des shorts
                # Ferme shorts d'abord
                return 9, "CLOSE shorts avant BUY"
            
            if signal == "SELL_SIGNAL" and position_long > 0:
                # On veut vendre mais on a des longs
                # Ferme longs d'abord
                return 9, "CLOSE longs avant SELL"
            
            reason = f"{signal} (conviction {conviction:.0%})"
            return action, reason
        
        # 4. Pas de signal → WAITING
        return 0, "Attente prochaine correction"
    
    def __str__(self):
        return f"{self.name} - Scalp corrections in trend"
