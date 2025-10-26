from flask import Flask, render_template, request
from process_db import query_index
from pygments import highlight
from pygments.lexers import PythonLexer, get_lexer_for_filename,find_lexer_class_for_filename
from pygments.formatters import HtmlFormatter
from pygments.util import ClassNotFound
from werkzeug.middleware.profiler import ProfilerMiddleware
from pygments.lexers.c_cpp import CLexer, CppLexer
from pygments.lexers.jvm import JavaLexer
from pygments.lexers.dotnet import CSharpLexer
from pygments.lexers.json5 import Json5Lexer
from  pygments.lexers.make import MakefileLexer
import time
import zlib

app = Flask(__name__)
#app.wsgi_app = ProfilerMiddleware(app.wsgi_app,profile_dir="profile")

#index = load_index()
#print(len(index))

lexers = {
    "c": CLexer(),
    "cpp": (cpplex:=CppLexer()),
    "cc": cpplex,
    "java": JavaLexer(),
    "cs": CSharpLexer(),
    "json": Json5Lexer(),
    "Makefile":MakefileLexer(),
    "py":PythonLexer(),
    "h":cpplex
}


@app.route("/")
def main_route():
    return render_template("index.html")

@app.route("/search", methods=['POST'])
def search_route():
    start_time = time.time()
    query = request.form.get("search")
    repo = None
    if query[0:5] == "repo:":
        repo = query.split(":")[1].split(' ')[0]
        query = query[5:].split(" ",maxsplit=1)[1]
    
    if len(query) < 3:
        return ""
    complete_str = "<ul>"
    qe = query_index(query,repo)
    lqe = len(qe)
    for result in (qe):
        #TODO: do this index-side!
        #result[2] = result[2].replace("<","&lt;").replace(">","&gt;")
        programming_lang = result[1].split(".")[-1].split(":")[0] if '.' in result[1] else result[1].split("/")[-1].split(":")[0]
        #result[2] = zlib.decompress(bytes.fromhex(result[2]))
        if programming_lang in lexers and lqe < 1000:
            #print(type(lexers[programming_lang]))  
            result[2] = highlight(result[2], lexers[programming_lang], HtmlFormatter(nowrap=True))  
            
        #lexer_type = find_lexer_class_for_filename(result[1].split(":")[0])
        #lexer_type = find_lexer_class_for_filename("a.java")
        #print(lexer_type)
        #if programming_lang == 'c':
            
        
        #lexer = get_lexer_for_filename(result[1].split("/")[-1].split(":")[0])
        #result[2] = highlight(result[2],lexer, HtmlFormatter(nowrap=True))
        complete_str+='<li><p class="file"><span class="repo">{}</span>{}<a class="lang lang-{}">{}</a></p><code>{}</code></li>'.format(result[3],result[1],programming_lang,programming_lang, result[2].replace(query,"<span class=\"mark\">"+query+"</span>"))
    complete_str+="</ul>"
    warning=""
    if lqe >= 1000:
        warning+="<p class=\"warning\"><i class=\"warn-ico bi bi-cone-striped\"></i> Code was not highlighted due to large amount of results</p>"
    if lqe == 2000:
        warning+="<p class=\"warning red\"><i class=\"warn-ico bi bi-exclamation-octagon\"></i> Results were truncated to 2000. This can be changed in SQL query</p>"
    print(query,":",time.time() - start_time)
    print("-----------")
    return "<h1>Result: {} ({})</h1>".format(query,lqe)+warning+complete_str

def rendered_code_search(query:str) -> str:
    return ""

