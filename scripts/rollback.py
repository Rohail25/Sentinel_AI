
from app.config import save_release, load_release
def main():
    before = load_release()
    save_release("baseline","1.0.0")
    print(f"Rollback: {before['active_model']} -> baseline (1.0.0)")
if __name__ == "__main__": main()
