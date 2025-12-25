"""
🤖 RL Agent - Ultimate Predator Swarm

Reinforcement Learning agent using PPO (Proximal Policy Optimization)

Actions (10 flexible actions):
0: WAITING
1: BUY_SMALL (0.01 lot)
2: BUY_MEDIUM (0.05 lot)
3: BUY_LARGE (0.10 lot)
4: SELL_SMALL (0.01 lot)
5: SELL_MEDIUM (0.05 lot)
6: SELL_LARGE (0.10 lot)
7: CLOSE_PARTIAL (33%)
8: CLOSE_HALF (50%)
9: CLOSE_ALL (100%)
"""

import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from typing import Tuple, List, Dict, Optional
from dataclasses import dataclass
from collections import deque
import logging

logger = logging.getLogger(__name__)


@dataclass
class Experience:
    """Experience tuple for replay memory"""
    state: np.ndarray
    action: int
    reward: float
    next_state: np.ndarray
    done: bool
    advantage: float = 0.0
    return_value: float = 0.0


class RLAgent:
    """
    Reinforcement Learning Agent with PPO
    
    State space: Market features + position info
    Action space: 10 actions (WAITING, BUY_S/M/L, SELL_S/M/L, CLOSE_P/H/A)
    """
    
    def __init__(self,
                 state_dim: int,
                 action_dim: int = 10,
                 learning_rate: float = 0.0003,
                 gamma: float = 0.99,
                 epsilon: float = 0.2,
                 agent_id: int = 0):
        
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.learning_rate = learning_rate
        self.gamma = gamma
        self.epsilon = epsilon
        self.agent_id = agent_id
        
        # Networks
        self.actor = self._build_actor()
        self.critic = self._build_critic()
        
        # Optimizers
        self.actor_optimizer = keras.optimizers.Adam(learning_rate=learning_rate)
        self.critic_optimizer = keras.optimizers.Adam(learning_rate=learning_rate)
        
        # Memory
        self.memory = deque(maxlen=10000)
        
        # Performance tracking
        self.episode_rewards = deque(maxlen=100)
        self.episode_actions = deque(maxlen=100)
        
        # Fitness
        # 🔥 V41.3: Initialisé à 0.5 au lieu de 0.0 pour CERCLE VERTUEUX! 🔥
        self.fitness = 0.5  # Start with middle fitness for better initial confidence!
        self.sharpe = 0.0
        self.win_rate = 0.0
        
        logger.info(f"🤖 RL Agent {agent_id} initialized (PPO)")
    
    def _build_actor(self) -> keras.Model:
        """Build actor network (policy)"""
        inputs = keras.Input(shape=(self.state_dim,))
        
        # Hidden layers
        x = layers.Dense(256, activation='relu')(inputs)
        x = layers.Dropout(0.2)(x)
        x = layers.Dense(128, activation='relu')(x)
        x = layers.Dropout(0.2)(x)
        x = layers.Dense(64, activation='relu')(x)
        
        # Output: action probabilities
        outputs = layers.Dense(self.action_dim, activation='softmax')(x)
        
        model = keras.Model(inputs=inputs, outputs=outputs)
        return model
    
    def _build_critic(self) -> keras.Model:
        """Build critic network (value function)"""
        inputs = keras.Input(shape=(self.state_dim,))
        
        # Hidden layers
        x = layers.Dense(256, activation='relu')(inputs)
        x = layers.Dropout(0.2)(x)
        x = layers.Dense(128, activation='relu')(x)
        x = layers.Dropout(0.2)(x)
        x = layers.Dense(64, activation='relu')(x)
        
        # Output: state value
        outputs = layers.Dense(1)(x)
        
        model = keras.Model(inputs=inputs, outputs=outputs)
        return model
    
    def get_action(self, state: np.ndarray, training: bool = True) -> int:
        """
        Get action from policy
        
        training=True: Sample from policy (exploration)
        training=False: Take best action (exploitation)
        """
        state = np.expand_dims(state, axis=0)
        
        # Get action probabilities
        action_probs = self.actor(state, training=False).numpy()[0]
        
        if training:
            # Sample action from distribution
            action = np.random.choice(self.action_dim, p=action_probs)
        else:
            # Take best action
            action = np.argmax(action_probs)
        
        return action
    
    def store_experience(self, experience: Experience):
        """Store experience in memory"""
        self.memory.append(experience)
    
    def compute_advantages(self, rewards: List[float], 
                          values: List[float], 
                          next_values: List[float],
                          dones: List[bool]) -> Tuple[np.ndarray, np.ndarray]:
        """
        Compute advantages using GAE (Generalized Advantage Estimation)
        """
        advantages = []
        returns = []
        
        gae = 0
        
        for t in reversed(range(len(rewards))):
            if dones[t]:
                next_value = 0
            else:
                next_value = next_values[t]
            
            # TD error
            delta = rewards[t] + self.gamma * next_value - values[t]
            
            # GAE
            gae = delta + self.gamma * 0.95 * gae * (1 - dones[t])
            
            advantages.insert(0, gae)
            returns.insert(0, gae + values[t])
        
        advantages = np.array(advantages)
        returns = np.array(returns)
        
        # Normalize advantages
        if len(advantages) > 1:
            advantages = (advantages - advantages.mean()) / (advantages.std() + 1e-8)
        
        return advantages, returns
    
    def train(self, batch_size: int = 64, epochs: int = 10) -> Dict[str, float]:
        """
        Train agent using PPO
        
        Returns training metrics
        """
        if len(self.memory) < batch_size:
            return {'actor_loss': 0.0, 'critic_loss': 0.0}
        
        # Sample batch
        batch = list(self.memory)[-batch_size:]
        
        states = np.array([exp.state for exp in batch])
        actions = np.array([exp.action for exp in batch])
        rewards = np.array([exp.reward for exp in batch])
        next_states = np.array([exp.next_state for exp in batch])
        dones = np.array([exp.done for exp in batch])
        
        # Compute values
        values = self.critic(states, training=False).numpy().flatten()
        next_values = self.critic(next_states, training=False).numpy().flatten()
        
        # Compute advantages and returns
        advantages, returns = self.compute_advantages(
            rewards.tolist(), 
            values.tolist(), 
            next_values.tolist(), 
            dones.tolist()
        )
        
        # Get old action probabilities
        old_probs = self.actor(states, training=False).numpy()
        old_action_probs = np.array([old_probs[i, actions[i]] for i in range(len(actions))])
        
        # Training loop
        actor_losses = []
        critic_losses = []
        
        for epoch in range(epochs):
            # Train actor (policy)
            with tf.GradientTape() as tape:
                # Current action probabilities
                action_probs = self.actor(states, training=True)
                current_action_probs = tf.gather_nd(
                    action_probs,
                    tf.stack([tf.range(len(actions)), actions], axis=1)
                )
                
                # PPO ratio
                ratio = current_action_probs / (old_action_probs + 1e-10)
                
                # Clipped surrogate objective
                surr1 = ratio * advantages
                surr2 = tf.clip_by_value(ratio, 1 - self.epsilon, 1 + self.epsilon) * advantages
                
                actor_loss = -tf.reduce_mean(tf.minimum(surr1, surr2))
                
                # Entropy bonus for exploration
                entropy = -tf.reduce_sum(action_probs * tf.math.log(action_probs + 1e-10), axis=1)
                actor_loss -= 0.01 * tf.reduce_mean(entropy)
            
            # Update actor
            actor_grads = tape.gradient(actor_loss, self.actor.trainable_variables)
            actor_grads = [tf.clip_by_norm(g, 1.0) for g in actor_grads]
            self.actor_optimizer.apply_gradients(zip(actor_grads, self.actor.trainable_variables))
            
            actor_losses.append(float(actor_loss))
            
            # Train critic (value function)
            with tf.GradientTape() as tape:
                predicted_values = self.critic(states, training=True)
                critic_loss = tf.reduce_mean(tf.square(returns - tf.squeeze(predicted_values)))
            
            # Update critic
            critic_grads = tape.gradient(critic_loss, self.critic.trainable_variables)
            critic_grads = [tf.clip_by_norm(g, 1.0) for g in critic_grads]
            self.critic_optimizer.apply_gradients(zip(critic_grads, self.critic.trainable_variables))
            
            critic_losses.append(float(critic_loss))
        
        return {
            'actor_loss': np.mean(actor_losses),
            'critic_loss': np.mean(critic_losses)
        }
    
    def update_fitness(self, sharpe: float, win_rate: float, max_dd: float):
        """Update agent fitness score"""
        # Normalize metrics
        sharpe_norm = np.clip(sharpe / 2.0, 0, 1)
        win_rate_norm = np.clip(win_rate, 0, 1)
        dd_norm = 1 - np.clip(abs(max_dd), 0, 1)
        
        # Weighted fitness
        self.fitness = (
            0.4 * sharpe_norm +
            0.3 * win_rate_norm +
            0.3 * dd_norm
        )
        
        self.sharpe = sharpe
        self.win_rate = win_rate
    
    def clone(self) -> 'RLAgent':
        """Clone this agent"""
        clone = RLAgent(
            state_dim=self.state_dim,
            action_dim=self.action_dim,
            learning_rate=self.learning_rate,
            gamma=self.gamma,
            epsilon=self.epsilon,
            agent_id=self.agent_id
        )
        
        # Copy weights
        clone.actor.set_weights(self.actor.get_weights())
        clone.critic.set_weights(self.critic.get_weights())
        
        return clone
    
    def mutate(self, mutation_rate: float = 0.1):
        """Mutate agent weights"""
        # Mutate actor
        actor_weights = self.actor.get_weights()
        mutated_actor = []
        
        for w in actor_weights:
            if np.random.random() < mutation_rate:
                noise = np.random.normal(0, 0.1, w.shape)
                mutated_w = w + noise
            else:
                mutated_w = w
            mutated_actor.append(mutated_w)
        
        self.actor.set_weights(mutated_actor)
        
        # Mutate critic
        critic_weights = self.critic.get_weights()
        mutated_critic = []
        
        for w in critic_weights:
            if np.random.random() < mutation_rate:
                noise = np.random.normal(0, 0.1, w.shape)
                mutated_w = w + noise
            else:
                mutated_w = w
            mutated_critic.append(mutated_w)
        
        self.critic.set_weights(mutated_critic)
    
    @staticmethod
    def crossover(parent1: 'RLAgent', parent2: 'RLAgent', child_id: int) -> 'RLAgent':
        """Create child agent from two parents"""
        child = RLAgent(
            state_dim=parent1.state_dim,
            action_dim=parent1.action_dim,
            learning_rate=parent1.learning_rate,
            gamma=parent1.gamma,
            epsilon=parent1.epsilon,
            agent_id=child_id
        )
        
        # Crossover actor weights
        actor_weights1 = parent1.actor.get_weights()
        actor_weights2 = parent2.actor.get_weights()
        child_actor_weights = []
        
        for w1, w2 in zip(actor_weights1, actor_weights2):
            mask = np.random.rand(*w1.shape) > 0.5
            child_w = np.where(mask, w1, w2)
            child_actor_weights.append(child_w)
        
        child.actor.set_weights(child_actor_weights)
        
        # Crossover critic weights
        critic_weights1 = parent1.critic.get_weights()
        critic_weights2 = parent2.critic.get_weights()
        child_critic_weights = []
        
        for w1, w2 in zip(critic_weights1, critic_weights2):
            mask = np.random.rand(*w1.shape) > 0.5
            child_w = np.where(mask, w1, w2)
            child_critic_weights.append(child_w)
        
        child.critic.set_weights(child_critic_weights)
        
        return child
    
    def save(self, filepath: str):
        """Save agent"""
        self.actor.save(f"{filepath}_actor.keras")
        self.critic.save(f"{filepath}_critic.keras")
    
    def load(self, filepath: str):
        """Load agent"""
        self.actor = keras.models.load_model(f"{filepath}_actor.keras")
        self.critic = keras.models.load_model(f"{filepath}_critic.keras")


if __name__ == "__main__":
    print("\n🤖 RL AGENT TEST")
    print("="*60)
    
    # Create agent
    agent = RLAgent(state_dim=50, action_dim=10, agent_id=0)
    
    # Test action selection
    state = np.random.randn(50)
    action = agent.get_action(state, training=True)
    
    print(f"\n✅ Agent created")
    print(f"    State dim: {agent.state_dim}")
    print(f"    Action dim: {agent.action_dim}")
    print(f"    Sample action: {action}")
    
    # Test experience storage
    experience = Experience(
        state=state,
        action=action,
        reward=1.0,
        next_state=np.random.randn(50),
        done=False
    )
    
    agent.store_experience(experience)
    print(f"\n✅ Experience stored")
    print(f"    Memory size: {len(agent.memory)}")
    
    # Test training (need more experiences first)
    for i in range(100):
        exp = Experience(
            state=np.random.randn(50),
            action=np.random.randint(0, 6),
            reward=np.random.randn(),
            next_state=np.random.randn(50),
            done=False
        )
        agent.store_experience(exp)
    
    metrics = agent.train(batch_size=64, epochs=5)
    print(f"\n✅ Training completed")
    print(f"    Actor loss: {metrics['actor_loss']:.4f}")
    print(f"    Critic loss: {metrics['critic_loss']:.4f}")
    
    print("\n" + "="*60)
