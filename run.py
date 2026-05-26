import dotenv
from server.openai import connector

def main():
    dotenv.load_dotenv() 
    connector.test_loaded() # 核心逻辑

if __name__ == "__main__":
    main()
