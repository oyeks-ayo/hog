import os

class Appconfig(object):
    SQLALCHEMY_DATABASE_URI='mysql+mysqlconnector://root@localhost/hog'
    SQLALCHEMY_TRACK_MODIFICATIONS=False
    SECRET_KEY = os.getenv("SECRET_KEY", 'fallback_secret_key')