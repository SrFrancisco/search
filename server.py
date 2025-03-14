from flask import Flask, render_template, request
from process import load_index, query_index

app = Flask(__name__)

index = load_index()
print(len(index))

@app.route("/")
def main_route():
    return render_template("index.html")

@app.route("/search", methods=['POST'])
def search_route():
    query = request.form.get("search")
    complete_str = "<ul>"
    global index
    for result in query_index(index, query):
        complete_str+="<li><a>{}</a></li>".format(result)
    complete_str+="</ul>"
    return "<h1>Result: {}</h1>".format(query) + rendered_code_search(query)+complete_str

def rendered_code_search(query:str) -> str:
    return ""

