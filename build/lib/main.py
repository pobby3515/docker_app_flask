from flask import Flask

app = Flask(__name__)

@app.route('/')
def index():
    return "我是功能一"

if __name__ == '__main__':
    # Listen on all interfaces on port 5000
    app.run(host='0.0.0.0', port=5000)
