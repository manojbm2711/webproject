import subprocess
import sys
import os

def install_requirements():
    print("Installing requirements...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

def check_mongo():
    print("\nChecking MongoDB...")
    try:
        import pymongo
        client = pymongo.MongoClient("mongodb://localhost:27017", serverSelectionTimeoutMS=5000)
        client.server_info()
        print("✓ MongoDB is running")
        return True
    except Exception as e:
        print("✗ MongoDB is not running or not installed")
        print("Please install MongoDB from: https://www.mongodb.com/try/download/community")
        print("Then start MongoDB with: mongod")
        return False

def create_env_file():
    if not os.path.exists(".env"):
        with open(".env", "w") as f:
            f.write("SECRET_KEY=your-secret-key-change-this\n")
            f.write("MONGO_URI=mongodb://localhost:27017/complaint_system\n")
        print("✓ Created .env file")
    else:
        print("✓ .env file already exists")

if __name__ == "__main__":
    print("=== Real-Time Complaint System Setup ===\n")
    install_requirements()
    create_env_file()
    if check_mongo():
        print("\n✓ Setup complete!")
        print("\nTo run the application:")
        print("1. Start MongoDB (if not running): mongod")
        print("2. Run: python app.py")
        print("3. Open: http://localhost:5000")
    else:
        print("\n✗ Setup incomplete. Please fix MongoDB issues.")