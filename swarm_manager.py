"""
🐝 Swarm Manager - Ultimate Predator

Manages swarm of RL agents with:
- Symbiotic communication (agents share knowledge)
- Darwinian selection (survival of the fittest)
- Genetic reproduction (crossover + mutation)
- Specialization (each agent has role)
- Voting mechanism (democratic decisions)
"""

import numpy as np
from typing import List, Dict, Tuple, Optional
from collections import Counter, deque
from dataclasses import dataclass
import logging
import json
import os

from rl_agent import RLAgent, Experience

logger = logging.getLogger(__name__)


@dataclass
class AgentSpecialization:
    """Agent specialization info"""
    agent_id: int
    specialty: str  # 'scalper', 'swing', 'trend_follower', 'mean_reversion', 'breakout'
    preferred_timeframe: str  # 'M5', 'M15', 'H1', 'H4', 'D1'
    risk_tolerance: float  # 0.0 to 1.0
    confidence_threshold: float  # 0.0 to 1.0


@dataclass
class SwarmDecision:
    """Collective swarm decision"""
    action: int
    confidence: float
    votes: Dict[int, int]  # action -> vote count
    consensus: float  # 0.0 to 1.0
    participating_agents: List[int]


class SwarmManager:
    """
    Manages swarm of RL agents with symbiotic evolution
    
    Features:
    - Population management
    - Fitness evaluation
    - Natural selection
    - Genetic reproduction
    - Symbiotic communication
    - Democratic voting
    """
    
    def __init__(self,
                 state_dim: int,
                 action_dim: int = 10,
                 swarm_size: int = 15,
                 elite_ratio: float = 0.20,
                 mutation_rate: float = 0.15,
                 crossover_rate: float = 0.70,
                 min_fitness: float = 0.30,
                 vote_threshold: float = 0.60):
        
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.swarm_size = swarm_size
        self.elite_ratio = elite_ratio
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate
        self.min_fitness = min_fitness
        self.vote_threshold = vote_threshold
        
        # Population
        self.agents: List[RLAgent] = []
        self.specializations: Dict[int, AgentSpecialization] = {}
        self.generation = 0
        self.next_agent_id = 0
        
        # Performance tracking
        self.generation_history = []
        self.best_fitness_history = []
        self.avg_fitness_history = []
        
        # Symbiotic memory (shared between agents)
        self.collective_memory = deque(maxlen=5000)
        self.knowledge_base = {
            'successful_patterns': [],
            'failed_patterns': [],
            'market_regimes': {},
            'best_strategies': {}
        }
        
        logger.info(f"🐝 Swarm Manager initialized")
        logger.info(f"    Population: {swarm_size} agents")
        logger.info(f"    Elite ratio: {elite_ratio}")
        logger.info(f"    Mutation rate: {mutation_rate}")
    
    def initialize_population(self, learning_rate: float = 0.0003, gamma: float = 0.99):
        """Initialize swarm with diverse agents"""
        logger.info(f"🌱 Initializing population of {self.swarm_size} agents...")
        
        specialties = ['scalper', 'swing', 'trend_follower', 'mean_reversion', 'breakout']
        timeframes = ['M5', 'M15', 'H1', 'H4', 'D1']
        
        for i in range(self.swarm_size):
            # Create agent
            agent = RLAgent(
                state_dim=self.state_dim,
                action_dim=self.action_dim,
                learning_rate=learning_rate * np.random.uniform(0.5, 1.5),  # Varied learning rates
                gamma=gamma,
                epsilon=0.2,
                agent_id=self.next_agent_id
            )
            
            # Assign specialization
            specialty = specialties[i % len(specialties)]
            timeframe = timeframes[i % len(timeframes)]
            risk_tolerance = np.random.uniform(0.3, 0.9)
            confidence_threshold = np.random.uniform(0.5, 0.8)
            
            spec = AgentSpecialization(
                agent_id=self.next_agent_id,
                specialty=specialty,
                preferred_timeframe=timeframe,
                risk_tolerance=risk_tolerance,
                confidence_threshold=confidence_threshold
            )
            
            self.agents.append(agent)
            self.specializations[self.next_agent_id] = spec
            self.next_agent_id += 1
        
        logger.info(f"✅ Population initialized: {len(self.agents)} agents")
        self._log_specializations()
    
    def _log_specializations(self):
        """Log agent specializations"""
        specialty_counts = Counter([s.specialty for s in self.specializations.values()])
        
        logger.info("📊 Specialization distribution:")
        for specialty, count in specialty_counts.items():
            logger.info(f"    {specialty}: {count} agents")
    
    def get_swarm_decision(self, state: np.ndarray, current_position: int = 0, 
                           allowed_actions: List[int] = None) -> SwarmDecision:
        """
        Get collective decision from swarm via voting
        
        Args:
            state: Current market state
            current_position: Current position (0=flat, 1=long, -1=short)
            allowed_actions: List of allowed action indices (respects trend)
        
        Returns:
            SwarmDecision with action and confidence
        """
        # 🪓 V37: Default to all actions if not specified
        if allowed_actions is None:
            allowed_actions = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
        
        votes = []
        participating = []
        
        for agent in self.agents:
            # Get agent's specialization
            spec = self.specializations[agent.agent_id]
            
            # Agent votes based on its specialty and confidence
            action = agent.get_action(state, training=False)
            
            # 🪓 V37: FORCE action to be within allowed actions! 🪓
            # If agent chose forbidden action, map to closest allowed action
            if action not in allowed_actions:
                # Find closest allowed action
                # Prioritize WAITING if action not allowed
                if 0 in allowed_actions:
                    action = 0  # WAITING
                else:
                    action = allowed_actions[0]  # First allowed action
            
            # Weight vote by fitness
            weight = int(agent.fitness * 10) + 1  # At least 1 vote
            
            for _ in range(weight):
                votes.append(action)
            
            participating.append(agent.agent_id)
        
        # Count votes
        vote_counts = Counter(votes)
        
        # Majority decision
        if not vote_counts:
            return SwarmDecision(
                action=0,  # HOLD default
                confidence=0.0,
                votes={},
                consensus=0.0,
                participating_agents=[]
            )
        
        decision_action, decision_votes = vote_counts.most_common(1)[0]
        total_votes = len(votes)
        
        consensus = decision_votes / total_votes if total_votes > 0 else 0.0
        
        # Confidence based on consensus and agent fitness
        avg_fitness = np.mean([a.fitness for a in self.agents])
        confidence = consensus * (0.5 + 0.5 * avg_fitness)
        
        # Check consensus threshold
        if consensus < self.vote_threshold:
            # Not enough consensus, default to HOLD unless strong signal
            if consensus < 0.4:
                decision_action = 0  # HOLD
                confidence *= 0.5
        
        decision = SwarmDecision(
            action=decision_action,
            confidence=confidence,
            votes=dict(vote_counts),
            consensus=consensus,
            participating_agents=participating
        )
        
        return decision
    
    def share_experience(self, experience: Experience, agent_id: int):
        """
        Share experience with collective memory (symbiotic learning)
        
        Good experiences are shared with all agents
        """
        # Store in collective memory
        self.collective_memory.append(experience)
        
        # If experience is valuable (high reward), share with all agents
        if abs(experience.reward) > 0.5:
            for agent in self.agents:
                if agent.agent_id != agent_id:  # Don't re-add to source agent
                    agent.store_experience(experience)
        
        # Update knowledge base
        if experience.reward > 1.0:
            self.knowledge_base['successful_patterns'].append({
                'state': experience.state.tolist(),
                'action': experience.action,
                'reward': experience.reward
            })
        elif experience.reward < -1.0:
            self.knowledge_base['failed_patterns'].append({
                'state': experience.state.tolist(),
                'action': experience.action,
                'reward': experience.reward
            })
    
    def evaluate_fitness(self, trade_results: Dict[int, Dict]) -> None:
        """
        Evaluate fitness for all agents based on trading results
        
        Args:
            trade_results: Dict mapping agent_id to performance metrics
        """
        logger.info("📊 Evaluating swarm fitness...")
        
        for agent in self.agents:
            if agent.agent_id in trade_results:
                results = trade_results[agent.agent_id]
                
                sharpe = results.get('sharpe', 0.0)
                win_rate = results.get('win_rate', 0.0)
                max_dd = results.get('max_drawdown', 0.0)
                
                agent.update_fitness(sharpe, win_rate, max_dd)
        
        # Sort by fitness
        self.agents.sort(key=lambda a: a.fitness, reverse=True)
        
        # Track history
        if self.agents:
            best_fitness = self.agents[0].fitness
            avg_fitness = np.mean([a.fitness for a in self.agents])
            
            self.best_fitness_history.append(best_fitness)
            self.avg_fitness_history.append(avg_fitness)
            
            logger.info(f"    Best fitness: {best_fitness:.3f} (Agent {self.agents[0].agent_id})")
            logger.info(f"    Avg fitness: {avg_fitness:.3f}")
            
            # Log top 3
            for i, agent in enumerate(self.agents[:3], 1):
                spec = self.specializations[agent.agent_id]
                logger.info(f"    #{i}: Agent {agent.agent_id} - {spec.specialty} - Fitness {agent.fitness:.3f}")
    
    def regenerate(self):
        """
        Regenerate population via natural selection and genetic algorithms
        
        Process:
        1. Select elite (top performers)
        2. Kill weak agents (below threshold)
        3. Reproduce to fill population (crossover + mutation)
        4. Assign specializations to new agents
        """
        logger.info(f"🧬 Regenerating generation {self.generation}...")
        
        # 1. Elite selection
        n_elite = max(1, int(len(self.agents) * self.elite_ratio))
        elite = self.agents[:n_elite]
        
        elite_ids = [a.agent_id for a in elite]
        logger.info(f"    Elite agents: {elite_ids}")
        
        # 2. Kill weak agents
        survivors = [a for a in self.agents if a.fitness >= self.min_fitness]
        killed = len(self.agents) - len(survivors)
        
        if killed > 0:
            logger.info(f"    💀 {killed} weak agents eliminated")
        
        # 3. Reproduce to fill population
        new_agents = list(elite)  # Start with elite
        new_specs = {a.agent_id: self.specializations[a.agent_id] for a in elite}
        
        while len(new_agents) < self.swarm_size:
            if len(survivors) < 2:
                # Not enough survivors, clone elite
                parent = np.random.choice(elite)
                child = parent.clone()
                child.agent_id = self.next_agent_id
                self.next_agent_id += 1
            else:
                # Tournament selection
                parent1 = self._tournament_selection(survivors)
                parent2 = self._tournament_selection(survivors)
                
                if np.random.random() < self.crossover_rate:
                    # Crossover
                    child = RLAgent.crossover(parent1, parent2, self.next_agent_id)
                    self.next_agent_id += 1
                else:
                    # Clone better parent
                    better_parent = parent1 if parent1.fitness > parent2.fitness else parent2
                    child = better_parent.clone()
                    child.agent_id = self.next_agent_id
                    self.next_agent_id += 1
            
            # Mutate (except elite)
            if child not in elite:
                child.mutate(self.mutation_rate)
            
            # Assign specialization (inherit from parent or mutate)
            if hasattr(child, 'agent_id'):
                parent_spec = self.specializations.get(
                    parent1.agent_id if np.random.random() < 0.5 else parent2.agent_id,
                    self.specializations[elite[0].agent_id]
                )
                
                # Possibly mutate specialization
                if np.random.random() < 0.2:
                    specialties = ['scalper', 'swing', 'trend_follower', 'mean_reversion', 'breakout']
                    timeframes = ['M5', 'M15', 'H1', 'H4', 'D1']
                    
                    new_spec = AgentSpecialization(
                        agent_id=child.agent_id,
                        specialty=np.random.choice(specialties),
                        preferred_timeframe=np.random.choice(timeframes),
                        risk_tolerance=np.random.uniform(0.3, 0.9),
                        confidence_threshold=np.random.uniform(0.5, 0.8)
                    )
                else:
                    new_spec = AgentSpecialization(
                        agent_id=child.agent_id,
                        specialty=parent_spec.specialty,
                        preferred_timeframe=parent_spec.preferred_timeframe,
                        risk_tolerance=parent_spec.risk_tolerance * np.random.uniform(0.9, 1.1),
                        confidence_threshold=parent_spec.confidence_threshold * np.random.uniform(0.9, 1.1)
                    )
                
                new_specs[child.agent_id] = new_spec
            
            new_agents.append(child)
        
        # Update population
        self.agents = new_agents[:self.swarm_size]
        self.specializations = new_specs
        self.generation += 1
        
        logger.info(f"✅ Generation {self.generation} created")
        logger.info(f"    Population: {len(self.agents)} agents")
        
        self._log_specializations()
    
    def _tournament_selection(self, candidates: List[RLAgent], tournament_size: int = 3) -> RLAgent:
        """Tournament selection for reproduction"""
        tournament = np.random.choice(candidates, size=min(tournament_size, len(candidates)), replace=False)
        winner = max(tournament, key=lambda a: a.fitness)
        return winner
    
    def get_best_agent(self) -> RLAgent:
        """Get best performing agent"""
        if not self.agents:
            return None
        return self.agents[0]
    
    def get_diverse_committee(self, size: int = 5) -> List[RLAgent]:
        """
        Get diverse committee of agents for decision making
        
        Selects agents with different specializations
        """
        if len(self.agents) <= size:
            return self.agents
        
        # Sort by fitness
        sorted_agents = sorted(self.agents, key=lambda a: a.fitness, reverse=True)
        
        committee = []
        used_specialties = set()
        
        # First, get top agents with unique specialties
        for agent in sorted_agents:
            spec = self.specializations[agent.agent_id]
            
            if spec.specialty not in used_specialties:
                committee.append(agent)
                used_specialties.add(spec.specialty)
                
                if len(committee) >= size:
                    break
        
        # Fill remaining spots with best fitness
        if len(committee) < size:
            for agent in sorted_agents:
                if agent not in committee:
                    committee.append(agent)
                    
                    if len(committee) >= size:
                        break
        
        return committee
    
    def evaluate_trade_opportunity(self, features: np.ndarray) -> float:
        """
        🧠 V41: EVALUATE TRADE OPPORTUNITY QUALITY 🧠
        
        Evaluates the quality of a trading opportunity based on features.
        Used by RL Controller to decide if a signal should be traded.
        
        Args:
            features: numpy array of features (from RL Controller)
                     Shape should be compatible with agent state_dim
        
        Returns:
            confidence: float 0.0-1.0 indicating opportunity quality
        """
        
        # Pad or truncate features to match agent state_dim (200)
        if len(features) < self.state_dim:
            # Pad with zeros
            padded_features = np.zeros(self.state_dim, dtype=np.float32)
            padded_features[:len(features)] = features
            features = padded_features
        elif len(features) > self.state_dim:
            # Truncate
            features = features[:self.state_dim]
        
        # Get predictions from swarm agents
        confidences = []
        
        for agent in self.agents:
            # Each agent evaluates the features
            # Use agent's Q-network to predict value
            try:
                # Get Q-values for all actions
                q_values = agent.model.predict(
                    features.reshape(1, -1), 
                    verbose=0
                )[0]
                
                # Max Q-value indicates opportunity quality
                max_q = np.max(q_values)
                
                # Normalize to 0-1 range (Q-values can be negative)
                # Use sigmoid-like transformation
                normalized_confidence = 1.0 / (1.0 + np.exp(-max_q / 100.0))
                
                # 🔧 V41.2 FIX: Don't weight by fitness if agent not trained yet!
                # 🔥 V41.3 BOOST: Augmenté à 0.7 pour PLUS de trades au départ! 🔥
                # New agents have fitness=0, which would always give 0 confidence
                if agent.fitness > 0.01:
                    # Agent is trained - weight by fitness
                    weighted_confidence = normalized_confidence * agent.fitness
                else:
                    # Agent not trained yet - use boosted confidence!
                    # V41.3: 0.7 au lieu de 0.5 pour CERCLE VERTUEUX! 🔥
                    weighted_confidence = normalized_confidence * 0.7  # BOOSTED!
                
                confidences.append(weighted_confidence)
                
            except Exception as e:
                # If prediction fails, use default low confidence
                confidences.append(0.3 * agent.fitness)
        
        # Average weighted confidence
        if confidences:
            avg_confidence = np.mean(confidences)
        else:
            avg_confidence = 0.5  # Default middle confidence
        
        # Clip to 0-1 range
        avg_confidence = np.clip(avg_confidence, 0.0, 1.0)
        
        return float(avg_confidence)
    
    def save_swarm(self, filepath: str):
        """Save entire swarm"""
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else '.', exist_ok=True)
        
        swarm_data = {
            'generation': self.generation,
            'next_agent_id': self.next_agent_id,
            'best_fitness_history': self.best_fitness_history,
            'avg_fitness_history': self.avg_fitness_history,
            'agents': []
        }
        
        for agent in self.agents:
            spec = self.specializations[agent.agent_id]
            
            agent_data = {
                'agent_id': agent.agent_id,
                'fitness': agent.fitness,
                'sharpe': agent.sharpe,
                'win_rate': agent.win_rate,
                'specialty': spec.specialty,
                'preferred_timeframe': spec.preferred_timeframe,
                'risk_tolerance': spec.risk_tolerance
            }
            
            swarm_data['agents'].append(agent_data)
            
            # Save agent models
            agent.save(f"{filepath}_agent_{agent.agent_id}")
        
        # Save metadata
        with open(f"{filepath}_swarm_metadata.json", 'w') as f:
            json.dump(swarm_data, f, indent=2)
        
        logger.info(f"💾 Swarm saved: {filepath}")
    
    def load_swarm(self, filepath: str):
        """Load swarm from file"""
        try:
            # Load metadata
            with open(f"{filepath}_swarm_metadata.json", 'r') as f:
                swarm_data = json.load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f"Swarm metadata not found: {filepath}_swarm_metadata.json")
        
        self.generation = swarm_data.get('generation', 0)
        self.next_agent_id = swarm_data.get('next_agent_id', len(swarm_data.get('agents', [])))
        self.best_fitness_history = swarm_data.get('best_fitness_history', [])
        self.avg_fitness_history = swarm_data.get('avg_fitness_history', [])
        
        # Load agents
        self.agents = []
        self.specializations = {}
        
        for agent_data in swarm_data['agents']:
            agent = RLAgent(
                state_dim=self.state_dim,
                action_dim=self.action_dim,
                agent_id=agent_data['agent_id']
            )
            
            # Load models
            try:
                agent.load(f"{filepath}_agent_{agent.agent_id}")
            except:
                logger.warning(f"Could not load agent {agent.agent_id} models")
            
            agent.fitness = agent_data['fitness']
            agent.sharpe = agent_data['sharpe']
            agent.win_rate = agent_data['win_rate']
            
            self.agents.append(agent)
            
            # Load specialization
            spec = AgentSpecialization(
                agent_id=agent_data['agent_id'],
                specialty=agent_data['specialty'],
                preferred_timeframe=agent_data['preferred_timeframe'],
                risk_tolerance=agent_data['risk_tolerance'],
                confidence_threshold=0.7
            )
            
            self.specializations[agent.agent_id] = spec
        
        logger.info(f"📂 Swarm loaded: {filepath}")
        logger.info(f"    Generation: {self.generation}")
        logger.info(f"    Agents: {len(self.agents)}")


if __name__ == "__main__":
    print("\n🐝 SWARM MANAGER TEST")
    print("="*60)
    
    # Create swarm
    swarm = SwarmManager(
        state_dim=50,
        action_dim=10,
        swarm_size=10,
        elite_ratio=0.2,
        mutation_rate=0.15
    )
    
    # Initialize population
    swarm.initialize_population()
    
    print(f"\n✅ Swarm created:")
    print(f"    Population: {len(swarm.agents)}")
    print(f"    Specializations: {len(swarm.specializations)}")
    
    # Test decision making
    state = np.random.randn(50)
    decision = swarm.get_swarm_decision(state)
    
    print(f"\n🎯 Swarm decision:")
    print(f"    Action: {decision.action}")
    print(f"    Confidence: {decision.confidence:.2%}")
    print(f"    Consensus: {decision.consensus:.2%}")
    print(f"    Votes: {decision.votes}")
    
    # Test regeneration
    print(f"\n🧬 Testing regeneration...")
    
    # Simulate fitness evaluation
    for agent in swarm.agents:
        agent.update_fitness(
            sharpe=np.random.uniform(0, 2),
            win_rate=np.random.uniform(0.3, 0.7),
            max_dd=np.random.uniform(-0.3, -0.1)
        )
    
    swarm.regenerate()
    
    print(f"✅ Regeneration completed")
    print(f"    Generation: {swarm.generation}")
    print(f"    Best fitness: {swarm.agents[0].fitness:.3f}")
    
    print("\n" + "="*60)
