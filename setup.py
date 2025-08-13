# setup.py - Complete setup script for Restaurant Billing System
import os
import sys
import subprocess

def check_python_version():
    """Check if Python version is 3.7+"""
    if sys.version_info < (3, 7):
        print("Error: Python 3.7 or higher is required.")
        print(f"Current version: {sys.version}")
        return False
    print(f"✓ Python version: {sys.version.split()[0]}")
    return True

def install_requirements():
    """Install required packages"""
    required_packages = [
        'pandas',
        'reportlab'
    ]
    
    print("Installing required packages...")
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✓ {package} is already installed")
        except ImportError:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
            print(f"✓ {package} installed successfully")

def create_directory_structure():
    """Create required directories"""
    directories = [
        'db',
        'data',
        'ui',
        'utils'
    ]
    
    print("Creating directory structure...")
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✓ Created directory: {directory}")
        else:
            print(f"✓ Directory exists: {directory}")

def create_init_files():
    """Create __init__.py files for modules"""
    init_dirs = ['ui', 'utils']
    
    for directory in init_dirs:
        init_file = os.path.join(directory, '__init__.py')
        if not os.path.exists(init_file):
            with open(init_file, 'w') as f:
                f.write(f'# {directory} module\n')
            print(f"✓ Created {init_file}")
        else:
            print(f"✓ {init_file} exists")

def check_file_structure():
    """Check if all required files exist"""
    required_files = [
        'app.py',
        'utils/db_utils.py',
        'utils/calculator.py',
        'ui/main_ui.py',
        'README.md'
    ]
    
    missing_files = []
    
    print("Checking file structure...")
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✓ {file_path}")
        else:
            print(f"✗ Missing: {file_path}")
            missing_files.append(file_path)
    
    return missing_files

def create_sample_data():
    """Create sample data files"""
    print("Creating sample data files...")
    
    # Import and run the sample data creator
    try:
        exec(open('create_sample_data.py').read())
        print("✓ Sample data files created")
    except Exception as e:
        print(f"Note: Could not create sample data files: {e}")
        print("You can create them manually later.")

def test_installation():
    """Test if the installation works"""
    print("Testing installation...")
    
    try:
        # Test imports
        import tkinter
        print("✓ tkinter available")
        
        import sqlite3
        print("✓ sqlite3 available")
        
        import pandas
        print("✓ pandas available")
        
        import reportlab
        print("✓ reportlab available")
        
        # Test database creation
        from utils.db_utils import DatabaseManager
        db = DatabaseManager('test.db')
        db.initialize_database()
        db.close_connection()
        
        # Clean up test database
        if os.path.exists('test.db'):
            os.remove('test.db')
        
        print("✓ Database operations working")
        
        return True
        
    except Exception as e:
        print(f"✗ Installation test failed: {e}")
        return False

def main():
    """Main setup function"""
    print("=" * 50)
    print("Restaurant Billing System - Setup")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        return False
    
    # Create directories
    create_directory_structure()
    
    # Create __init__ files
    create_init_files()
    
    # Install requirements
    try:
        install_requirements()
    except Exception as e:
        print(f"Error installing requirements: {e}")
        print("Please install manually: pip install pandas reportlab")
    
    # Check file structure
    missing_files = check_file_structure()
    
    if missing_files:
        print("\nWarning: Some files are missing:")
        for file in missing_files:
            print(f"  - {file}")
        print("Please ensure all files are in place before running the application.")
    
    # Test installation
    if test_installation():
        print("\n" + "=" * 50)
        print("✓ Setup completed successfully!")
        print("=" * 50)
        print("\nTo run the application:")
        print("  python app.py")
        print("\nFor help:")
        print("  python app.py --help")
        return True
    else:
        print("\n" + "=" * 50)
        print("✗ Setup completed with errors!")
        print("=" * 50)
        print("Please check the error messages above and resolve them.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)