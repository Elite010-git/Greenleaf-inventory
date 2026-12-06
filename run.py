"""Development entry point: `python run.py` then open http://127.0.0.1:5000

Author: Shubham Jadhav
"""
import os

from app import create_app

app = create_app()

if __name__ == "__main__":
    if not os.path.exists(app.config["DATABASE"]):
        from seed_data import seed

        print("No database found - generating sample data...")
        seed(app.config["DATABASE"])
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", 5000)),
            debug=os.environ.get("FLASK_DEBUG") == "1")
