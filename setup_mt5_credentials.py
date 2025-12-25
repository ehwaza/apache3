"""
🔧 SETUP MT5 CREDENTIALS - INTERACTIVE

Easy setup pour tes identifiants MT5 !
Change tes credentials en 2 minutes !
"""

import os
import sys


def clear_screen():
    """Clear terminal"""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_banner():
    """Print banner"""
    print("\n" + "="*70)
    print("🔑 SETUP MT5 CREDENTIALS - EASY CONFIG")
    print("="*70)
    print("\nChange tes identifiants MT5 facilement !")
    print("Le fichier .env sera créé/mis à jour automatiquement")
    print("="*70)


def load_current_config():
    """Load current config from .env if exists"""
    config = {}
    
    if os.path.exists('.env'):
        with open('.env', 'r') as f:
            for line in f:
                line = line.strip()
                if '=' in line and not line.startswith('#'):
                    key, value = line.split('=', 1)
                    config[key.strip()] = value.strip()
    elif os.path.exists('.env.template'):
        # Load from template as default
        with open('.env.template', 'r') as f:
            for line in f:
                line = line.strip()
                if '=' in line and not line.startswith('#'):
                    key, value = line.split('=', 1)
                    config[key.strip()] = value.strip()
    
    return config


def ask_credentials():
    """Ask for MT5 credentials interactively"""
    
    # Load current values
    current = load_current_config()
    
    print("\n📋 IDENTIFIANTS MT5:")
    print("(Appuyez Entrée pour garder la valeur actuelle)")
    print()
    
    # Login
    current_login = current.get('MT5_LOGIN', '97698780')
    login = input(f"Login MT5 [{current_login}]: ").strip() or current_login
    
    # Password
    current_password = current.get('MT5_PASSWORD', 'Abcd1234!')
    password = input(f"Password [{current_password}]: ").strip() or current_password
    
    # Server
    current_server = current.get('MT5_SERVER', 'MetaQuotes-Demo')
    print(f"\n💡 Serveurs communs:")
    print("   - MetaQuotes-Demo")
    print("   - XMGlobal-Demo")
    print("   - Exness-Demo")
    print("   - ICMarkets-Demo 02")
    print("   - Pepperstone-Demo")
    server = input(f"\nServer [{current_server}]: ").strip() or current_server
    
    # Symbol
    current_symbol = current.get('MT5_SYMBOL', 'XAUUSD')
    print(f"\n💡 Symboles populaires: XAUUSD, EURUSD, GBPUSD, USDJPY")
    symbol = input(f"Symbol par défaut [{current_symbol}]: ").strip().upper() or current_symbol
    
    # Optional: Risk settings
    print("\n⚙️ PARAMÈTRES DE RISQUE:")
    print("(Appuyez Entrée pour garder les valeurs par défaut)")
    
    current_risk = current.get('MAX_RISK_PER_TRADE', '0.02')
    max_risk = input(f"Risque max par trade (%) [{current_risk}]: ").strip() or current_risk
    
    current_position = current.get('MAX_POSITION_SIZE', '0.08')
    max_position = input(f"Taille max position (%) [{current_position}]: ").strip() or current_position
    
    current_capital = current.get('INITIAL_CAPITAL', '10000.0')
    initial_capital = input(f"Capital initial ($) [{current_capital}]: ").strip() or current_capital
    
    return {
        'MT5_LOGIN': login,
        'MT5_PASSWORD': password,
        'MT5_SERVER': server,
        'MT5_SYMBOL': symbol,
        'MT5_MAGIC_NUMBER': current.get('MT5_MAGIC_NUMBER', '123456'),
        'MT5_DEVIATION': current.get('MT5_DEVIATION', '10'),
        'MAX_RISK_PER_TRADE': max_risk,
        'MAX_POSITION_SIZE': max_position,
        'INITIAL_CAPITAL': initial_capital
    }


def save_config(config):
    """Save config to .env file"""
    
    content = """# ===============================================
# MT5 CREDENTIALS - CHANGE HERE ANYTIME ! 🔑
# ===============================================

# MT5 Account Info
MT5_LOGIN={login}
MT5_PASSWORD={password}
MT5_SERVER={server}

# Trading Settings
MT5_SYMBOL={symbol}
MT5_MAGIC_NUMBER={magic}
MT5_DEVIATION={deviation}

# Risk Management
MAX_RISK_PER_TRADE={risk}
MAX_POSITION_SIZE={position}
INITIAL_CAPITAL={capital}

# ===============================================
# COMMENT CHANGER TES IDENTIFIANTS:
# ===============================================
# 1. Ouvre ce fichier (.env)
# 2. Change MT5_LOGIN, MT5_PASSWORD, MT5_SERVER
# 3. Sauvegarde
# 4. Relance le programme
# C'EST TOUT ! ✅
# ===============================================

# EXEMPLES DE SERVEURS COMMUNS:
# - MetaQuotes-Demo
# - XMGlobal-Demo
# - Exness-Demo
# - ICMarkets-Demo 02
# - Pepperstone-Demo
""".format(
        login=config['MT5_LOGIN'],
        password=config['MT5_PASSWORD'],
        server=config['MT5_SERVER'],
        symbol=config['MT5_SYMBOL'],
        magic=config['MT5_MAGIC_NUMBER'],
        deviation=config['MT5_DEVIATION'],
        risk=config['MAX_RISK_PER_TRADE'],
        position=config['MAX_POSITION_SIZE'],
        capital=config['INITIAL_CAPITAL']
    )
    
    with open('.env', 'w') as f:
        f.write(content)
    
    print("\n✅ Configuration sauvegardée dans .env")


def test_connection():
    """Test MT5 connection"""
    print("\n🔌 Test de connexion MT5...")
    
    try:
        from config import test_mt5_connection
        success = test_mt5_connection()
        return success
    except Exception as e:
        print(f"❌ Erreur test: {e}")
        return False


def show_config_file():
    """Show .env file location and content"""
    print("\n📁 FICHIER DE CONFIGURATION:")
    print(f"   Location: {os.path.abspath('.env')}")
    
    if os.path.exists('.env'):
        print("\n📄 Contenu actuel:")
        print("-" * 70)
        with open('.env', 'r') as f:
            content = f.read()
            # Hide password for security
            lines = content.split('\n')
            for line in lines:
                if 'PASSWORD' in line and '=' in line:
                    key, value = line.split('=', 1)
                    print(f"{key}=***HIDDEN***")
                else:
                    print(line)
        print("-" * 70)


def main_menu():
    """Main menu"""
    
    while True:
        clear_screen()
        print_banner()
        
        print("\n📋 MENU:")
        print("  1. 🔧 Configurer identifiants MT5")
        print("  2. 🔌 Test connexion MT5")
        print("  3. 📄 Voir configuration actuelle")
        print("  4. 🔑 Changer juste le password")
        print("  5. 🌐 Changer juste le server")
        print("  0. ❌ Quitter")
        
        choice = input("\n🎯 Choix (0-5): ").strip()
        
        if choice == '1':
            # Full setup
            config = ask_credentials()
            save_config(config)
            
            print("\n✅ Configuration complète !")
            
            test = input("\nTester la connexion maintenant? (oui/non): ").strip().lower()
            if test == 'oui':
                test_connection()
            
            input("\nAppuyez sur Entrée...")
            
        elif choice == '2':
            # Test connection
            if not os.path.exists('.env'):
                print("\n⚠️  Aucune configuration trouvée!")
                print("💡 Utilisez d'abord l'option 1")
                input("\nAppuyez sur Entrée...")
                continue
            
            test_connection()
            input("\nAppuyez sur Entrée...")
            
        elif choice == '3':
            # Show config
            show_config_file()
            input("\nAppuyez sur Entrée...")
            
        elif choice == '4':
            # Quick password change
            if not os.path.exists('.env'):
                print("\n⚠️  Aucune configuration trouvée!")
                print("💡 Utilisez d'abord l'option 1")
                input("\nAppuyez sur Entrée...")
                continue
            
            config = load_current_config()
            
            print("\n🔑 CHANGEMENT RAPIDE DE PASSWORD:")
            current_password = config.get('MT5_PASSWORD', '')
            new_password = input(f"Nouveau password [{current_password}]: ").strip() or current_password
            
            config['MT5_PASSWORD'] = new_password
            save_config(config)
            
            print("\n✅ Password mis à jour !")
            input("\nAppuyez sur Entrée...")
            
        elif choice == '5':
            # Quick server change
            if not os.path.exists('.env'):
                print("\n⚠️  Aucune configuration trouvée!")
                print("💡 Utilisez d'abord l'option 1")
                input("\nAppuyez sur Entrée...")
                continue
            
            config = load_current_config()
            
            print("\n🌐 CHANGEMENT RAPIDE DE SERVER:")
            print("\n💡 Serveurs communs:")
            print("   - MetaQuotes-Demo")
            print("   - XMGlobal-Demo")
            print("   - Exness-Demo")
            print("   - ICMarkets-Demo 02")
            print("   - Pepperstone-Demo")
            
            current_server = config.get('MT5_SERVER', '')
            new_server = input(f"\nNouveau server [{current_server}]: ").strip() or current_server
            
            config['MT5_SERVER'] = new_server
            save_config(config)
            
            print("\n✅ Server mis à jour !")
            input("\nAppuyez sur Entrée...")
            
        elif choice == '0':
            print("\n👋 Au revoir!")
            break
        else:
            print("\n❌ Choix invalide!")
            input("\nAppuyez sur Entrée...")


def quick_setup():
    """Quick non-interactive setup"""
    clear_screen()
    print_banner()
    
    print("\n⚡ SETUP RAPIDE")
    print("="*70)
    
    config = ask_credentials()
    save_config(config)
    
    print("\n✅ Configuration sauvegardée !")
    print("\n💡 Pour modifier plus tard:")
    print("   1. Ouvre le fichier .env")
    print("   2. Change les valeurs")
    print("   3. Sauvegarde")
    print("\n   OU utilise: python setup_mt5_credentials.py")
    
    test = input("\nTester la connexion maintenant? (oui/non): ").strip().lower()
    if test == 'oui':
        test_connection()


if __name__ == "__main__":
    try:
        # Check if .env exists
        if not os.path.exists('.env'):
            print("\n💡 Première utilisation détectée")
            print("   Lancement du setup rapide...")
            input("\nAppuyez sur Entrée...")
            quick_setup()
        else:
            main_menu()
            
    except KeyboardInterrupt:
        print("\n\n👋 Au revoir!")
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        input("\nAppuyez sur Entrée...")
