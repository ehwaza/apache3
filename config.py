"""
🔑 Configuration Manager - Ultimate Predator Swarm

Loads configuration from .env file
"""

import os
from dataclasses import dataclass
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


def load_env_file(filepath='.env') -> Optional[Dict]:
    """Load .env file and return config dict"""
    if not os.path.exists(filepath):
        logger.warning(f"⚠️  {filepath} not found, trying .env.template")
        filepath = '.env.template'
        
    if not os.path.exists(filepath):
        logger.error("❌ No config file found!")
        return None
    
    config = {}
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            if '=' in line:
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip()
                
                # Remove quotes
                if value.startswith('"') and value.endswith('"'):
                    value = value[1:-1]
                elif value.startswith("'") and value.endswith("'"):
                    value = value[1:-1]
                
                config[key] = value
    
    return config


@dataclass
class PredatorConfig:
    """Ultimate Predator Configuration"""
    
    # MT5
    mt5_login: int
    mt5_password: str
    mt5_server: str
    mt5_symbol: str
    mt5_magic: int
    mt5_deviation: int
    
    # Risk
    initial_capital: float
    max_risk_per_trade: float
    max_position_size: float
    max_daily_loss: float
    max_positions: int
    
    # Swarm
    swarm_size: int
    elite_ratio: float
    mutation_rate: float
    crossover_rate: float
    min_fitness: float
    regeneration_interval: int
    
    # RL
    rl_lr: float
    rl_gamma: float
    rl_epsilon: float
    rl_batch_size: int
    rl_epochs: int
    
    # Timeframes
    tf_weights: Dict[str, float]
    
    # Patterns
    pattern_min_confidence: float
    pattern_lookback: int
    support_resistance_strength: int
    
    # Market Intelligence
    detect_institutional: bool
    detect_bot_trading: bool
    volume_profile_depth: int
    order_flow_sensitivity: float
    
    # Evolution
    evolution_enabled: bool
    evolution_interval: int
    save_checkpoint_interval: int
    
    @classmethod
    def from_env(cls, env_dict: Dict) -> 'PredatorConfig':
        """Create config from environment dict"""
        
        tf_weights = {
            'M5': float(env_dict.get('TF_M5_WEIGHT', '0.10')),
            'M15': float(env_dict.get('TF_M15_WEIGHT', '0.15')),
            'H1': float(env_dict.get('TF_H1_WEIGHT', '0.30')),
            'H4': float(env_dict.get('TF_H4_WEIGHT', '0.30')),
            'D1': float(env_dict.get('TF_D1_WEIGHT', '0.15'))
        }
        
        return cls(
            # MT5
            mt5_login=int(env_dict.get('MT5_LOGIN', '0')),
            mt5_password=env_dict.get('MT5_PASSWORD', ''),
            mt5_server=env_dict.get('MT5_SERVER', 'MetaQuotes-Demo'),
            mt5_symbol=env_dict.get('MT5_SYMBOL', 'XAUUSD'),
            mt5_magic=int(env_dict.get('MT5_MAGIC_NUMBER', '777888')),
            mt5_deviation=int(env_dict.get('MT5_DEVIATION', '20')),
            
            # Risk
            initial_capital=float(env_dict.get('INITIAL_CAPITAL', '10000.0')),
            max_risk_per_trade=float(env_dict.get('MAX_RISK_PER_TRADE', '0.02')),
            max_position_size=float(env_dict.get('MAX_POSITION_SIZE', '0.10')),
            max_daily_loss=float(env_dict.get('MAX_DAILY_LOSS', '0.05')),
            max_positions=int(env_dict.get('MAX_POSITIONS', '5')),
            
            # Swarm
            swarm_size=int(env_dict.get('SWARM_SIZE', '15')),
            elite_ratio=float(env_dict.get('ELITE_RATIO', '0.20')),
            mutation_rate=float(env_dict.get('MUTATION_RATE', '0.15')),
            crossover_rate=float(env_dict.get('CROSSOVER_RATE', '0.70')),
            min_fitness=float(env_dict.get('MIN_FITNESS_THRESHOLD', '0.30')),
            regeneration_interval=int(env_dict.get('REGENERATION_INTERVAL', '100')),
            
            # RL
            rl_lr=float(env_dict.get('RL_LEARNING_RATE', '0.0003')),
            rl_gamma=float(env_dict.get('RL_GAMMA', '0.99')),
            rl_epsilon=float(env_dict.get('RL_EPSILON', '0.2')),
            rl_batch_size=int(env_dict.get('RL_BATCH_SIZE', '64')),
            rl_epochs=int(env_dict.get('RL_EPOCHS', '10')),
            
            # Timeframes
            tf_weights=tf_weights,
            
            # Patterns
            pattern_min_confidence=float(env_dict.get('PATTERN_MIN_CONFIDENCE', '0.70')),
            pattern_lookback=int(env_dict.get('PATTERN_LOOKBACK', '100')),
            support_resistance_strength=int(env_dict.get('SUPPORT_RESISTANCE_STRENGTH', '3')),
            
            # Market Intelligence
            detect_institutional=env_dict.get('DETECT_INSTITUTIONAL', 'true').lower() == 'true',
            detect_bot_trading=env_dict.get('DETECT_BOT_TRADING', 'true').lower() == 'true',
            volume_profile_depth=int(env_dict.get('VOLUME_PROFILE_DEPTH', '50')),
            order_flow_sensitivity=float(env_dict.get('ORDER_FLOW_SENSITIVITY', '0.75')),
            
            # Evolution
            evolution_enabled=env_dict.get('EVOLUTION_ENABLED', 'true').lower() == 'true',
            evolution_interval=int(env_dict.get('EVOLUTION_INTERVAL_EPISODES', '50')),
            save_checkpoint_interval=int(env_dict.get('SAVE_CHECKPOINT_INTERVAL', '100'))
        )


def load_config() -> Optional[PredatorConfig]:
    """Load configuration from .env file"""
    env_dict = load_env_file()
    
    if env_dict is None:
        logger.error("❌ Failed to load config")
        return None
    
    try:
        config = PredatorConfig.from_env(env_dict)
        logger.info("✅ Configuration loaded successfully")
        return config
    except Exception as e:
        logger.error(f"❌ Failed to parse config: {e}")
        return None


def test_mt5_connection(config: PredatorConfig) -> bool:
    """Test MT5 connection"""
    try:
        import MetaTrader5 as mt5
        
        print("\n" + "="*60)
        print("🔌 TESTING MT5 CONNECTION")
        print("="*60)
        
        # Try to initialize MT5
        if not mt5.initialize():
            error_code, error_msg = mt5.last_error()
            print("❌ MT5 initialize failed")
            print(f"   Error code: {error_code}")
            print(f"   Error message: {error_msg}")
            print("\n💡 POSSIBLE CAUSES:")
            print("   1. MetaTrader 5 is not installed")
            print("   2. MetaTrader 5 is not running")
            print("   3. MetaTrader 5 terminal needs to be opened first")
            print("\n✅ SOLUTION:")
            print("   → Open MetaTrader 5 application")
            print("   → Wait for it to fully load")
            print("   → Then run this script again")
            return False
        
        authorized = mt5.login(
            login=config.mt5_login,
            password=config.mt5_password,
            server=config.mt5_server
        )
        
        if not authorized:
            print(f"❌ Login failed: {mt5.last_error()}")
            mt5.shutdown()
            return False
        
        account_info = mt5.account_info()
        if account_info is None:
            print("❌ Account info unavailable")
            mt5.shutdown()
            return False
        
        # 🔥 UPDATE CONFIG WITH REAL MT5 BALANCE
        real_balance = float(account_info.balance)
        if real_balance > 0:
            config.initial_capital = real_balance
            print(f"💰 Updated capital from MT5: ${real_balance:,.2f}")
        
        print(f"\n✅ CONNECTION SUCCESSFUL!")
        print(f"   Account: {account_info.name}")
        print(f"   Balance: ${account_info.balance:,.2f}")
        print(f"   Server: {config.mt5_server}")
        
        # Test symbol
        symbol_info = mt5.symbol_info(config.mt5_symbol)
        if symbol_info is None:
            print(f"\n⚠️  Symbol {config.mt5_symbol} unavailable")
        else:
            print(f"\n📈 Symbol {config.mt5_symbol}:")
            print(f"   Bid: {symbol_info.bid}")
            print(f"   Ask: {symbol_info.ask}")
            print(f"   Spread: {symbol_info.spread} points")
        
        mt5.shutdown()
        print("\n" + "="*60)
        
        return True
        
    except ImportError:
        print("❌ MetaTrader5 not installed: pip install MetaTrader5")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


# Global config instance
CONFIG = load_config()


if __name__ == "__main__":
    print("\n🔧 ULTIMATE PREDATOR - CONFIG TEST")
    print("="*60)
    
    config = load_config()
    
    if config:
        print("\n✅ Config loaded:")
        print(f"   Symbol: {config.mt5_symbol}")
        print(f"   Swarm size: {config.swarm_size}")
        print(f"   Capital: ${config.initial_capital:,.2f}")
        print(f"   Evolution: {config.evolution_enabled}")
        
        print("\n🔌 Testing MT5 connection...")
        test_mt5_connection(config)
    else:
        print("\n❌ Failed to load config")
