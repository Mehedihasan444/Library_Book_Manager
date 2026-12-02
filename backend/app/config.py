import os


class Config:
    TESTING = False
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    DATABASE_PATH = os.path.join(BASE_DIR, "instance", "library.db")