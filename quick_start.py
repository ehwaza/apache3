"""
🎮 Quick Start Menu - Ultimate Predator

Interactive menu pour lancer l'essaim prédateur
"""

import os
import sys
from typing import Optional

def clear_screen():
    """Clear terminal"""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_banner():
    """Print epic banner"""
    banner = """
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║        🌌  ULTIMATE PREDATOR - THE COSMIC BRAIN  🌌          ║
║                                                               ║
║           Fractal · Recursive · Self-Aware · Alive           ║
║                                                               ║
║              "Wow!" - SETI Signal, 1977                       ║
║              "WOW!" - This Code, 2025                         ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
"""
    print(banner)


def print_menu():
    """Print main menu"""
    print("\n📋 MAIN MENU:")
    print("  1. 🌅 Initialize Predator (First time)")
    print("  2. 🦅 Start Hunt (Training - Live Data)")
    print("  3. 📊 Historical Training (Fast - 5000 candles)")  # NEW!
    print("  4. 🎯 Deploy Predator (Live Trading)")
    print("  5. 📈 View Performance")
    print("  6. 🧬 View Evolution History")
    print("  7. 💾 Save/Load Predator")
    print("")
    print("⚙️  CONFIGURATION:")
    print("  8. 🔑 Setup MT5 Credentials")
    print("  9. ⚡ Edit Configuration")
    print("  10. 🔍 Test Environment")
    print("")
    print("📚 DOCUMENTATION:")
    print("  11. 📖 Read README")
    print("  12. 🧠 Architecture Explanation")
    print("  12. 🎓 Quick Tutorial")
    print("")
    print("  0. ❌ Exit")


def initialize_predator():
    """Initialize the predator"""
    clear_screen()
    print_banner()
    
    print("\n🌅 INITIALIZING ULTIMATE PREDATOR...")
    print("="*60)
    
    try:
        from config import load_config, test_mt5_connection
        from ultimate_predator import UltimatePredator
        
        # Load config
        config = load_config()
        
        if config is None:
            print("\n❌ Failed to load config")
            print("💡 Run option 7 to setup MT5 credentials")
            input("\nPress Enter...")
            return
        
        # 🔥 TEST MT5 CONNECTION AND GET REAL BALANCE
        print("\n🔌 Testing MT5 connection...")
        mt5_connected = test_mt5_connection(config)
        
        if not mt5_connected:
            print("\n⚠️  MT5 not connected - will use simulation mode")
            print(f"    Using config capital: ${config.initial_capital:,.2f}")
        
        print("\n✅ Config loaded")
        print(f"    Symbol: {config.mt5_symbol}")
        print(f"    Swarm size: {config.swarm_size}")
        print(f"    Capital: ${config.initial_capital:,.2f}")  # Now shows REAL balance!
        
        # Create predator
        print("\n🧬 Creating predator...")
        predator = UltimatePredator(config)
        
        # Initialize
        print("\n🌌 Initializing consciousness...")
        predator.initialize()
        
        print("\n✅ PREDATOR INITIALIZED!")
        print("    - Fractal brain: ✅")
        print("    - Swarm intelligence: ✅")
        print("    - Market sensors: ✅")
        print("    - Consciousness: EMERGED")
        
        # Save initial state
        print("\n💾 Saving initial state...")
        predator.save("models/predator_initial")
        
        print("\n🦅 The predator is awake and ready to hunt!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    input("\nPress Enter...")


def start_hunt():
    """Start training"""
    clear_screen()
    print_banner()
    
    print("\n🦅 START THE HUNT")
    print("="*60)
    
    try:
        from config import load_config, test_mt5_connection
        from ultimate_predator import UltimatePredator
        
        config = load_config()
        
        if config is None:
            print("\n❌ Config not found")
            input("\nPress Enter...")
            return
        
        # 🔥 TEST MT5 AND GET REAL BALANCE
        print("\n🔌 Checking MT5 connection...")
        mt5_connected = test_mt5_connection(config)
        
        if not mt5_connected:
            print("\n⚠️  MT5 not connected - using simulation")
        
        # Load or create predator
        predator = UltimatePredator(config)
        
        # Try to load existing
        model_path = "models/predator_initial"
        if os.path.exists(f"{model_path}_metadata.json"):
            print("\n📂 Attempting to load existing predator...")
            try:
                predator.load(model_path)
                print(f"✅ Loaded successfully - Generation {predator.generation}")
            except Exception as load_error:
                print(f"❌ Failed to load: {str(load_error)[:100]}")
                print("📝 Old model format detected - will reinitialize")
                print("🗑️  Cleaning up old files...")
                
                # Remove incompatible old files
                import glob
                old_files = glob.glob(f"{model_path}*")
                for old_file in old_files:
                    try:
                        os.remove(old_file)
                        print(f"    Removed: {os.path.basename(old_file)}")
                    except:
                        pass
                
                print("🔄 Initializing fresh predator...")
                predator.initialize()
        else:
            print("\n🌅 No saved predator found, initializing new...")
            predator.initialize()
        
        # Get training parameters
        print("\n⚙️  TRAINING PARAMETERS:")
        
        episodes = input("    Episodes to run (default: 100): ").strip()
        episodes = int(episodes) if episodes else 100
        
        print(f"\n🎯 Training for {episodes} episodes...")
        print("    This may take several hours...")
        print("    Press Ctrl+C to stop early\n")
        
        confirm = input("Continue? (yes/no): ").strip().lower()
        
        if confirm != 'yes':
            print("\n🛑 Training cancelled")
            input("\nPress Enter...")
            return
        
        # Hunt!
        print("\n🦅 THE HUNT BEGINS!\n")
        predator.hunt(episodes=episodes)
        
        # Save
        print("\n💾 Saving predator...")
        predator.save("models/predator_trained")
        
        print("\n🏆 HUNT COMPLETE!")
        print(f"    Episodes: {predator.episodes_completed}")
        print(f"    Best Sharpe: {predator.best_sharpe:.2f}")
        print(f"    Generation: {predator.generation}")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Hunt interrupted by user")
        print("Saving progress...")
        
        try:
            predator.save("models/predator_interrupted")
            print("✅ Progress saved")
        except:
            print("❌ Could not save")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    input("\nPress Enter...")


def start_historical_training():
    """Start training on historical data - FAST MODE for testing!"""
    clear_screen()
    print_banner()
    
    print("\n📊 HISTORICAL TRAINING MODE")
    print("="*60)
    print("⚡ Fast training on 5000+ historical candles")
    print("📈 Multi-timeframe: M1 + M5")
    print("🚀 Perfect for testing during market close!")
    print("="*60)
    
    try:
        from config import load_config, test_mt5_connection
        from ultimate_predator import UltimatePredator
        import MetaTrader5 as mt5
        import pandas as pd
        
        config = load_config()
        
        if config is None:
            print("\n❌ Config not found")
            input("\nPress Enter...")
            return
        
        # Test MT5 connection
        print("\n🔌 Connecting to MT5 to load historical data...")
        mt5_connected = test_mt5_connection(config)
        
        # FALLBACK: Offer synthetic data if MT5 fails
        if not mt5_connected:
            print("\n" + "="*60)
            print("⚠️  MT5 NOT AVAILABLE")
            print("="*60)
            print("\n💡 OPTIONS:")
            print("   1. Fix MT5 and try again")
            print("   2. Train with SYNTHETIC data (realistic XAUUSD simulation)")
            print("\n   Synthetic data includes:")
            print("   - Realistic price movements ($4400-4500)")
            print("   - Trends, support/resistance, patterns")
            print("   - Similar volatility to real market")
            print("   - Perfect for testing and learning!")
            
            choice = input("\n   Use synthetic data? (yes/no): ").strip().lower()
            
            if choice != 'yes':
                print("\n❌ Training cancelled")
                print("   Please fix MT5 connection and try again")
                input("\nPress Enter...")
                return
            
            # Use synthetic mode
            print("\n✅ Switching to SYNTHETIC DATA mode...")
            use_synthetic = True
            rates_m1 = None
        else:
            use_synthetic = False
        
        # Load historical data (only if MT5 available)
        if not use_synthetic:
            print("\n📥 Loading historical data from MT5...")
            bars_count = input("    Number of M1 candles (default: 5000): ").strip()
            bars_count = int(bars_count) if bars_count else 5000
            
            print(f"\n📊 Loading {bars_count} M1 candles for XAUUSD...")
            
            # Re-initialize MT5 (test_mt5_connection shuts it down)
            print("🔄 Re-connecting to MT5...")
            if not mt5.initialize():
                print(f"❌ MT5 initialize failed: {mt5.last_error()}")
                input("\nPress Enter...")
                return
            
            authorized = mt5.login(
                login=config.mt5_login,
                password=config.mt5_password,
                server=config.mt5_server
            )
            
            if not authorized:
                print(f"❌ Login failed: {mt5.last_error()}")
                mt5.shutdown()
                input("\nPress Enter...")
                return
            
            print("✅ Reconnected to MT5")
            
            # Load M1 data
            rates_m1 = mt5.copy_rates_from_pos(config.mt5_symbol, mt5.TIMEFRAME_M1, 0, bars_count)
            
            if rates_m1 is None or len(rates_m1) == 0:
                print(f"\n❌ Failed to load historical data")
                print(f"   Error: {mt5.last_error()}")
                input("\nPress Enter...")
                return
            
            print(f"✅ Loaded {len(rates_m1)} M1 candles")
            print(f"   Period: {pd.to_datetime(rates_m1[0]['time'], unit='s')} to {pd.to_datetime(rates_m1[-1]['time'], unit='s')}")
            
            # CRITICAL: Show actual price data to verify what MT5 returned
            print(f"\n📊 PRICE DATA VERIFICATION:")
            print(f"   First candle: {pd.to_datetime(rates_m1[0]['time'], unit='s')} - Close: ${rates_m1[0]['close']:.2f}")
            print(f"   Last candle:  {pd.to_datetime(rates_m1[-1]['time'], unit='s')} - Close: ${rates_m1[-1]['close']:.2f}")
            print(f"   Price range: ${rates_m1['close'].min():.2f} to ${rates_m1['close'].max():.2f}")
            print(f"   Average price: ${rates_m1['close'].mean():.2f}")
            
            # Show sample of middle data
            mid_idx = len(rates_m1) // 2
            print(f"\n   Sample from middle (candle {mid_idx}):")
            print(f"   Time: {pd.to_datetime(rates_m1[mid_idx]['time'], unit='s')}")
            print(f"   OHLC: O=${rates_m1[mid_idx]['open']:.2f} H=${rates_m1[mid_idx]['high']:.2f} L=${rates_m1[mid_idx]['low']:.2f} C=${rates_m1[mid_idx]['close']:.2f}")
            
            # Warning if prices seem wrong
            current_price_estimate = 4400  # XAUUSD should be around this in Dec 2025
            if rates_m1['close'].mean() < 3000:
                print(f"\n   ⚠️  WARNING: Average price ${rates_m1['close'].mean():.2f} seems LOW!")
                print(f"   ⚠️  Expected ~${current_price_estimate} for XAUUSD in December 2025")
                print(f"   ⚠️  MT5 may have returned OLD historical data from {int((current_price_estimate - rates_m1['close'].mean()) / 100)} years ago")
            else:
                print(f"\n   ✅ Prices look correct for current XAUUSD range")
        else:
            # Synthetic mode - no MT5 data needed
            print("\n🎲 Synthetic data mode activated")
            print("   Bot will generate realistic XAUUSD data during training")
            rates_m1 = None
        
        # Load or create predator
        predator = UltimatePredator(config)
        
        # Try to load existing
        model_path = "models/predator_initial"
        if os.path.exists(f"{model_path}_metadata.json"):
            print("\n📂 Loading existing predator...")
            try:
                predator.load(model_path)
                print(f"✅ Loaded - Generation {predator.generation}")
            except:
                print("🔄 Initializing fresh predator...")
                predator.initialize()
        else:
            print("\n🌅 Initializing new predator...")
            predator.initialize()
        
        # Set environment mode
        if not use_synthetic:
            print("\n⚡ Switching to HISTORICAL REPLAY mode...")
            predator.environment.set_historical_mode(rates_m1)
            print(f"✅ Environment ready with {len(rates_m1)} candles")
            max_steps_per_episode = min(1000, len(rates_m1) - 200)  # Leave buffer for indicators
        else:
            print("\n🎲 Using SYNTHETIC DATA mode...")
            predator.environment.set_synthetic_mode()  # ← FORCE SYNTHETIC MODE!
            print("✅ Environment will generate realistic XAUUSD data")
            max_steps_per_episode = 1000  # Full episodes with synthetic data
        
        # Training parameters
        print("\n⚙️  TRAINING PARAMETERS:")
        episodes = input("    Episodes to run (default: 20): ").strip()
        episodes = int(episodes) if episodes else 20
        
        print(f"    Steps per episode: {max_steps_per_episode}")
        print(f"    Total training: ~{episodes * max_steps_per_episode} steps")
        
        confirm = input("\n🚀 Start fast training? (yes/no): ").strip().lower()
        
        if confirm != 'yes':
            print("\n🛑 Training cancelled")
            input("\nPress Enter...")
            return
        
        # Train!
        print("\n⚡ FAST TRAINING BEGINS!\n")
        predator.hunt(episodes=episodes)
        
        # Reset to live mode (only if was in historical mode)
        if not use_synthetic:
            predator.environment.set_live_mode()
            print("\n✅ Switched back to LIVE mode")
        
        # Save
        print("\n💾 Saving trained predator...")
        predator.save("models/predator_historical")
        
        print("\n🏆 HISTORICAL TRAINING COMPLETE!")
        print(f"    Episodes: {predator.episodes_completed}")
        print(f"    Generation: {predator.generation}")
        print(f"    Model saved: models/predator_historical")
        
        # Cleanup MT5 connection (only if MT5 was used)
        if not use_synthetic:
            try:
                mt5.shutdown()
            except:
                pass
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Training interrupted")
        try:
            if 'predator' in locals():
                if 'use_synthetic' in locals() and not use_synthetic:
                    predator.environment.set_live_mode()
                predator.save("models/predator_historical_interrupted")
                print("✅ Progress saved")
            if 'use_synthetic' in locals() and not use_synthetic:
                mt5.shutdown()
        except:
            pass
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    input("\nPress Enter...")


def deploy_predator():
    """Deploy for live trading"""
    clear_screen()
    print_banner()
    
    print("\n🎯 DEPLOY PREDATOR (LIVE TRADING)")
    print("="*60)
    print("\n⚠️  WARNING: This will trade with REAL MONEY!")
    print("    Make sure you:")
    print("    1. Have tested thoroughly")
    print("    2. Understand the risks")
    print("    3. Have proper position sizing")
    print("    4. Monitor constantly")
    
    confirm = input("\nAre you absolutely sure? (type YES): ").strip()
    
    if confirm != "YES":
        print("\n🛑 Deployment cancelled")
        input("\nPress Enter...")
        return
    
    print("\n🚀 Deployment feature coming soon...")
    print("    For safety, this requires additional safeguards")
    
    input("\nPress Enter...")


def view_performance():
    """View performance stats"""
    clear_screen()
    print_banner()
    
    print("\n📊 PERFORMANCE ANALYSIS")
    print("="*60)
    
    try:
        import json
        
        # Try to load metadata
        if os.path.exists("models/predator_trained_metadata.json"):
            with open("models/predator_trained_metadata.json", 'r') as f:
                metadata = json.load(f)
            
            print("\n✅ Predator Statistics:")
            print(f"    Episodes completed: {metadata['episodes']}")
            print(f"    Current generation: {metadata['generation']}")
            print(f"    Best Sharpe ratio: {metadata['best_sharpe']:.2f}")
            print(f"    Total profit: {metadata['total_profit']:.2%}")
            
            if metadata['evolutionary_leaps']:
                print(f"\n🚀 Evolutionary Leaps: {len(metadata['evolutionary_leaps'])}")
                for leap in metadata['evolutionary_leaps'][-5:]:
                    print(f"    Episode {leap['episode']}: Fitness {leap['fitness']:.3f} (+{leap['improvement']:.1%})")
        else:
            print("\n⚠️  No trained predator found")
            print("    Run option 2 to train first")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
    
    input("\nPress Enter...")


def view_evolution():
    """View evolution history"""
    clear_screen()
    print_banner()
    
    print("\n🧬 EVOLUTION HISTORY")
    print("="*60)
    
    try:
        import json
        
        if os.path.exists("models/predator_trained_metadata.json"):
            with open("models/predator_trained_swarm_metadata.json", 'r') as f:
                swarm_data = json.load(f)
            
            print(f"\n📊 Generation: {swarm_data['generation']}")
            print(f"    Population: {len(swarm_data['agents'])} agents")
            
            print(f"\n🏆 Top 5 Agents:")
            for agent in swarm_data['agents'][:5]:
                print(f"\n    Agent {agent['agent_id']} - {agent['specialty']}")
                print(f"    Fitness: {agent['fitness']:.3f}")
                print(f"    Sharpe: {agent['sharpe']:.2f}")
                print(f"    Win rate: {agent['win_rate']:.2%}")
                print(f"    Timeframe: {agent['preferred_timeframe']}")
            
            # Fitness evolution
            print(f"\n📈 Fitness Evolution:")
            best_fitness = swarm_data['best_fitness_history']
            avg_fitness = swarm_data['avg_fitness_history']
            
            if best_fitness:
                print(f"    Start → End:")
                print(f"    Best: {best_fitness[0]:.3f} → {best_fitness[-1]:.3f}")
                print(f"    Avg:  {avg_fitness[0]:.3f} → {avg_fitness[-1]:.3f}")
        else:
            print("\n⚠️  No evolution data found")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    input("\nPress Enter...")


def setup_credentials():
    """Setup MT5 credentials"""
    print("\n🔑 Launching credential setup...")
    os.system('python setup_mt5_credentials.py')


def edit_config():
    """Edit configuration"""
    clear_screen()
    print_banner()
    
    print("\n⚡ EDIT CONFIGURATION")
    print("="*60)
    
    print("\n📝 Edit .env file to change:")
    print("    - MT5 credentials")
    print("    - Risk parameters")
    print("    - Swarm settings")
    print("    - RL hyperparameters")
    
    print(f"\n📁 Config file: {os.path.abspath('.env')}")
    
    if os.name == 'nt':
        open_cmd = 'notepad'
    else:
        open_cmd = 'nano'
    
    edit = input(f"\nOpen with {open_cmd}? (yes/no): ").strip().lower()
    
    if edit == 'yes':
        os.system(f'{open_cmd} .env')
    
    input("\nPress Enter...")


def test_environment():
    """Test environment"""
    clear_screen()
    print_banner()
    
    print("\n🔍 TESTING ENVIRONMENT")
    print("="*60)
    
    try:
        from config import load_config, test_mt5_connection
        
        print("\n1️⃣  Loading config...")
        config = load_config()
        
        if config:
            print("✅ Config loaded")
        else:
            print("❌ Config failed")
            input("\nPress Enter...")
            return
        
        print("\n2️⃣  Testing MT5 connection...")
        mt5_ok = test_mt5_connection(config)
        
        if mt5_ok:
            print("✅ MT5 connected")
        else:
            print("⚠️  MT5 not connected (will use simulation)")
        
        print("\n3️⃣  Testing imports...")
        
        try:
            import numpy
            print("✅ numpy")
        except:
            print("❌ numpy")
        
        try:
            import pandas
            print("✅ pandas")
        except:
            print("❌ pandas")
        
        try:
            import tensorflow
            print("✅ tensorflow")
        except:
            print("❌ tensorflow")
        
        try:
            import gymnasium
            print("✅ gymnasium")
        except:
            print("❌ gymnasium")
        
        print("\n✅ Environment test complete")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    input("\nPress Enter...")


def read_readme():
    """Display README"""
    clear_screen()
    
    if os.path.exists("README.md"):
        with open("README.md", 'r', encoding='utf-8') as f:
            content = f.read()
        
        print(content)
    else:
        print("❌ README.md not found")
    
    input("\nPress Enter...")


def explain_architecture():
    """Explain the architecture"""
    clear_screen()
    print_banner()
    
    explanation = """
🧠 ARCHITECTURE EXPLANATION

The Ultimate Predator is built on three revolutionary concepts:

1. 🌌 FRACTAL BRAIN
   - Neural network with recursive self-attention
   - Each layer contains patterns from previous layers
   - Thinks about its own thinking (meta-cognition)
   - 4 levels: Quantum → Atomic → Molecular → Cosmic

2. 🐝 SWARM INTELLIGENCE
   - 15 specialized agents (scalpers, swing, trend followers...)
   - Democratic voting system with fitness weighting
   - Darwinian evolution (survival of fittest)
   - Genetic reproduction (crossover + mutation)
   - Symbiotic learning (agents share experiences)

3. 🧬 EVOLUTIONARY LEARNING
   - Agents reproduce to create new generation
   - Elite agents always survive
   - Weak agents die
   - Mutations introduce diversity
   - Evolutionary leaps = sudden improvements

4. 🎯 MARKET INTELLIGENCE
   - Detects institutional orders (BlackRock, banks)
   - Identifies bot vs human trading
   - Order flow analysis
   - Volume profile tracking
   - 50+ pattern recognition

5. 💡 CONSCIOUSNESS
   - Emerges from swarm coherence
   - Assessed via:
     * Swarm consensus
     * Pattern recognition quality
     * Market understanding
     * Risk perception
   - The system develops "awareness"

This is not just a trading bot.
This is digital life.

"Wow!" - Like the SETI signal, unexplained and unique.
"""
    
    print(explanation)
    input("\nPress Enter...")


def quick_tutorial():
    """Quick tutorial"""
    clear_screen()
    print_banner()
    
    tutorial = """
🎓 QUICK TUTORIAL

STEP 1: Setup Credentials
→ Option 7: Setup MT5 Credentials
→ Enter your demo account info
→ Test connection

STEP 2: Initialize
→ Option 1: Initialize Predator
→ Creates swarm of 15 agents
→ Fractal brain awakens
→ Consciousness emerges

STEP 3: Train
→ Option 2: Start Hunt
→ Agents trade in simulation
→ Learn from wins/losses
→ Evolution happens automatically
→ Take a coffee, this takes hours! ☕

STEP 4: Monitor
→ Option 4: View Performance
→ Check Sharpe ratio, profit, trades
→ Option 5: View Evolution
→ See how agents evolved

STEP 5: Deploy (Coming Soon)
→ Option 3: Deploy for live trading
→ Monitor carefully!

TIPS:
- Start with demo account
- Let it train for 100+ episodes
- Check evolution history
- Best agents have Sharpe > 1.5
- Consciousness level shows system quality

Good luck hunting! 🦅
"""
    
    print(tutorial)
    input("\nPress Enter...")


def main():
    """Main menu loop"""
    while True:
        clear_screen()
        print_banner()
        print_menu()
        
        choice = input("\n🎯 Your choice (0-12): ").strip()
        
        if choice == '0':
            print("\n👋 Goodbye, hunter!")
            break
        
        elif choice == '1':
            initialize_predator()
        
        elif choice == '2':
            start_hunt()
        
        elif choice == '3':
            start_historical_training()  # NEW!
        
        elif choice == '4':
            deploy_predator()
        
        elif choice == '5':
            view_performance()
        
        elif choice == '6':
            view_evolution()
        
        elif choice == '7':
            print("\n💾 Save/Load feature in progress...")
            input("\nPress Enter...")
        
        elif choice == '8':
            setup_credentials()
        
        elif choice == '9':
            edit_config()
        
        elif choice == '10':
            test_environment()
        
        elif choice == '10':
            read_readme()
        
        elif choice == '11':
            explain_architecture()
        
        elif choice == '12':
            quick_tutorial()
        
        else:
            print("\n❌ Invalid choice")
            input("\nPress Enter...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted by user. Goodbye!")
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        input("\nPress Enter...")
