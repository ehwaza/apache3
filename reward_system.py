"""
🎁 ADVANCED REWARD SYSTEM 🎁

Système de récompenses sophistiqué pour apprentissage RL

Objectif: Enseigner au RL:
1. Quand approuver les signaux (timing)
2. Quels signaux sont profitables (quality)
3. Comment gérer le risque (risk management)
4. Quand être patient (discipline)
"""

import numpy as np
import logging
from typing import Dict, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class TradeOutcome:
    """Résultat d'un trade exécuté"""
    profit: float  # P&L en $
    duration: int  # Nombre de steps
    max_drawdown: float  # Max adverse excursion
    max_runup: float  # Max favorable excursion
    exit_reason: str  # Pourquoi fermé?
    
    
@dataclass
class RejectedOpportunity:
    """Opportunité rejetée par RL"""
    would_have_profit: float  # P&L théorique
    signal_conviction: float  # Conviction du scalper
    rl_confidence: float  # Confiance du RL (qui a rejeté)


class AdvancedRewardSystem:
    """
    🎁 ADVANCED REWARD SYSTEM 🎁
    
    Calcule récompenses sophistiquées pour l'apprentissage RL
    
    Reward components:
    1. Trade quality reward (profit/loss avec bonus)
    2. Decision quality reward (bonnes décisions)
    3. Risk management reward (gestion du risque)
    4. Discipline reward (patience payante)
    5. Learning penalty (erreurs coûteuses)
    """
    
    def __init__(self, config: Dict = None):
        """
        Initialize reward system
        
        Args:
            config: Configuration dictionary
        """
        config = config or {}
        
        # Reward weights
        self.trade_quality_weight = config.get('trade_quality_weight', 1.0)
        self.decision_quality_weight = config.get('decision_quality_weight', 0.5)
        self.risk_management_weight = config.get('risk_management_weight', 0.3)
        self.discipline_weight = config.get('discipline_weight', 0.2)
        
        # Performance thresholds
        self.good_profit_threshold = config.get('good_profit_threshold', 0.50)
        self.excellent_profit_threshold = config.get('excellent_profit_threshold', 1.00)
        
        # Risk thresholds
        self.max_acceptable_drawdown = config.get('max_acceptable_drawdown', 0.30)
        
        logger.info("🎁 Advanced Reward System initialized")
    
    def calculate_rl_reward(self,
                           rl_approved: bool,
                           signal_conviction: float,
                           outcome: TradeOutcome = None,
                           missed_opportunity: RejectedOpportunity = None) -> Tuple[float, Dict]:
        """
        🎯 CALCUL RÉCOMPENSE RL 🎯
        
        Calcule la récompense totale pour une décision RL
        
        Args:
            rl_approved: Est-ce que RL a approuvé le trade?
            signal_conviction: Conviction du scalper (0-1)
            outcome: Résultat si trade exécuté
            missed_opportunity: Info si trade rejeté
            
        Returns:
            (total_reward, reward_breakdown)
        """
        
        reward_components = {}
        
        if rl_approved and outcome:
            # ═══════════════════════════════════════
            # RL A APPROUVÉ → TRADE EXÉCUTÉ
            # ═══════════════════════════════════════
            
            # 1. Trade quality reward
            trade_reward = self._calculate_trade_quality_reward(outcome, signal_conviction)
            reward_components['trade_quality'] = trade_reward
            
            # 2. Risk management reward
            risk_reward = self._calculate_risk_management_reward(outcome)
            reward_components['risk_management'] = risk_reward
            
            # 3. Execution quality
            execution_reward = self._calculate_execution_quality_reward(outcome)
            reward_components['execution'] = execution_reward
            
        elif not rl_approved and missed_opportunity:
            # ═══════════════════════════════════════
            # RL A REJETÉ → PAS DE TRADE
            # ═══════════════════════════════════════
            
            # 1. Decision quality reward
            decision_reward = self._calculate_decision_quality_reward(missed_opportunity)
            reward_components['decision_quality'] = decision_reward
            
            # 2. Discipline reward
            discipline_reward = self._calculate_discipline_reward(missed_opportunity)
            reward_components['discipline'] = discipline_reward
            
        else:
            # Cas inconnu ou incomplet
            logger.warning("Incomplete reward calculation input")
            return 0.0, {}
        
        # Total weighted reward
        total_reward = sum(
            reward * self._get_weight(component)
            for component, reward in reward_components.items()
        )
        
        return total_reward, reward_components
    
    def _calculate_trade_quality_reward(self,
                                       outcome: TradeOutcome,
                                       signal_conviction: float) -> float:
        """
        💰 TRADE QUALITY REWARD 💰
        
        Récompense basée sur qualité du trade
        
        Components:
        - Base reward proportionnel au profit
        - Bonus pour excellents trades
        - Penalty pour mauvais trades
        - Signal alignment bonus
        """
        
        profit = outcome.profit
        
        # ═══════════════════════════════════════
        # BASE REWARD - Proportionnel au profit
        # ═══════════════════════════════════════
        # Scale: $1 profit = 1000 points
        base_reward = profit * 1000.0
        
        # ═══════════════════════════════════════
        # QUALITY BONUSES
        # ═══════════════════════════════════════
        
        if profit > 0:
            # ✅ WINNING TRADE
            
            # Bonus pour bon profit
            if profit >= self.good_profit_threshold:
                base_reward += 500  # Good trade bonus
                
            # Bonus pour excellent profit
            if profit >= self.excellent_profit_threshold:
                base_reward += 1000  # Excellent trade bonus!
            
            # Bonus pour signal fort
            if signal_conviction > 0.80:
                # Signal était fort ET profitable!
                base_reward += 300
                
            # Bonus pour trade rapide
            if outcome.duration < 10:
                # Profit rapide = scalping efficace!
                base_reward += 200
                
        else:
            # ❌ LOSING TRADE
            
            # Penalty réduite si signal était faible
            if signal_conviction < 0.60:
                # Signal était faible, perte moins pénalisante
                base_reward *= 0.7
                
            # Penalty augmentée si grosse perte
            if profit < -0.50:
                # Grosse perte inacceptable!
                base_reward -= 1000
                
            # Penalty si trade trop long
            if outcome.duration > 50:
                # Perte + long temps = très mauvais
                base_reward -= 300
        
        return base_reward
    
    def _calculate_risk_management_reward(self, outcome: TradeOutcome) -> float:
        """
        🛡️ RISK MANAGEMENT REWARD 🛡️
        
        Récompense pour bonne gestion du risque
        
        Penalties pour:
        - Drawdown excessif
        - Risque mal géré
        
        Bonuses pour:
        - Drawdown limité
        - Good risk/reward ratio
        """
        
        reward = 0.0
        
        # ═══════════════════════════════════════
        # DRAWDOWN MANAGEMENT
        # ═══════════════════════════════════════
        
        if outcome.max_drawdown > self.max_acceptable_drawdown:
            # Drawdown trop important!
            penalty = (outcome.max_drawdown - self.max_acceptable_drawdown) * 1000
            reward -= penalty
        else:
            # Bon contrôle du drawdown
            bonus = 200
            reward += bonus
        
        # ═══════════════════════════════════════
        # RISK/REWARD RATIO
        # ═══════════════════════════════════════
        
        if outcome.profit > 0 and outcome.max_drawdown > 0:
            # Calcul R/R ratio
            rr_ratio = outcome.profit / abs(outcome.max_drawdown)
            
            if rr_ratio > 2.0:
                # Excellent R/R!
                reward += 500
            elif rr_ratio > 1.5:
                # Good R/R
                reward += 300
            elif rr_ratio < 0.5:
                # Mauvais R/R
                reward -= 200
        
        # ═══════════════════════════════════════
        # RUNUP CAPTURE
        # ═══════════════════════════════════════
        
        if outcome.max_runup > 0:
            # % of max runup captured
            capture_rate = outcome.profit / outcome.max_runup if outcome.max_runup > 0 else 0
            
            if capture_rate > 0.80:
                # Captured most of the move!
                reward += 400
            elif capture_rate < 0.30:
                # Left too much on table
                reward -= 200
        
        return reward
    
    def _calculate_execution_quality_reward(self, outcome: TradeOutcome) -> float:
        """
        ⚡ EXECUTION QUALITY REWARD ⚡
        
        Récompense pour qualité d'exécution
        """
        
        reward = 0.0
        
        # Bonus pour exit propre
        if outcome.exit_reason == "TOMAHAWK":
            # Exit par profit target = bon!
            reward += 300
        elif outcome.exit_reason == "STOP_LOSS":
            # Stop loss = acceptable
            reward += 0
        
        # Bonus pour durée optimale
        if 5 <= outcome.duration <= 30:
            # Durée idéale pour scalping
            reward += 200
        
        return reward
    
    def _calculate_decision_quality_reward(self, 
                                          missed: RejectedOpportunity) -> float:
        """
        🎯 DECISION QUALITY REWARD 🎯
        
        Récompense pour qualité de décision (trade rejeté)
        
        Good rejection: Signal faible qui aurait perdu
        Bad rejection: Signal fort qui aurait gagné
        """
        
        would_have_profit = missed.would_have_profit
        signal_conviction = missed.signal_conviction
        rl_confidence = missed.rl_confidence
        
        if would_have_profit <= 0:
            # ✅ BON REJET - Aurait perdu!
            
            # Base reward pour avoir évité la perte
            reward = abs(would_have_profit) * 500  # Moitié de la perte évitée
            
            # Bonus si signal était faible
            if signal_conviction < 0.60:
                # RL a bien détecté signal faible
                reward += 300
                
            # Bonus si RL était très confiant du rejet
            if rl_confidence < 0.40:
                # RL très sûr de rejeter
                reward += 200
                
        else:
            # ❌ MAUVAIS REJET - Aurait gagné!
            
            # Penalty pour opportunité manquée
            penalty = would_have_profit * 300  # Moins que si trade direct
            reward = -penalty
            
            # Penalty réduite si signal était faible
            if signal_conviction < 0.60:
                # Signal était faible, OK de rejeter
                reward *= 0.5
                
            # Penalty augmentée si signal était fort
            if signal_conviction > 0.80:
                # Signal fort raté!
                reward -= 500
        
        return reward
    
    def _calculate_discipline_reward(self, missed: RejectedOpportunity) -> float:
        """
        🧘 DISCIPLINE REWARD 🧘
        
        Récompense pour discipline (patience)
        
        Encourage à:
        - Ne pas over-trade
        - Attendre les meilleures opportunités
        - Être sélectif
        """
        
        # Small reward for being selective
        # Même si opportunité manquée, discipline = bon
        base_reward = 100
        
        # Bonus si RL confidence était borderline
        if 0.50 <= missed.rl_confidence <= 0.65:
            # Décision difficile, mais RL a choisi de ne pas trader
            # Encourage la prudence
            base_reward += 150
        
        return base_reward
    
    def _get_weight(self, component: str) -> float:
        """Get weight for reward component"""
        
        weights = {
            'trade_quality': self.trade_quality_weight,
            'decision_quality': self.decision_quality_weight,
            'risk_management': self.risk_management_weight,
            'discipline': self.discipline_weight,
            'execution': 0.2,
        }
        
        return weights.get(component, 1.0)
    
    def calculate_step_reward(self, 
                             action_taken: int,
                             trade_result: float,
                             position_change: float) -> float:
        """
        Calcule reward immédiat pour un step
        
        Args:
            action_taken: Action exécutée (0-9)
            trade_result: Résultat financier ($)
            position_change: Changement de position
            
        Returns:
            step_reward: Reward pour ce step
        """
        
        # Base reward = résultat financier
        reward = trade_result * 1000.0
        
        # Small penalty for changing position (transaction cost simulation)
        if position_change != 0:
            reward -= 2.0  # Small friction cost
        
        # Small penalty for waiting too long
        if action_taken == 0:  # WAITING
            reward -= 1.0
        
        return reward
