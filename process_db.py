from process import get_files, find_ngrams
import sys
import math
import sqlite3
import zlib

def query_db(query: str, *params):
        db_conn = None
        cursor = None
        #print("==== QUERY!", query)
        if not "DELETE FROM" in query and not "INSERT INTO" in query and not "INSERT OR IGNORE" in query and not "UPDATE" in query or "RETURNING" in query:
            # Only going to select
            # NOTE: DO NOT CHANGE THE CONDITION TO SELECT AS IT CAN BE USED
            #       IN NESTED QUARIES
            try:
                db_conn = sqlite3.connect('data.db', detect_types=sqlite3.PARSE_DECLTYPES|sqlite3.PARSE_COLNAMES)
                cursor = db_conn.cursor()
                cursor.execute(query, params)
                #return cursor.fetchall()
                return [list(row) for row in cursor.fetchall()]
            except Exception as e:
                # needs to be passed on
                raise Exception(e.args)
            finally:
                if cursor is not None and db_conn is not None:
                    if "RETURNING" in query:
                        db_conn.commit()
                    cursor.close()
                    db_conn.close()
        else:
            try:
                db_conn = sqlite3.connect('data.db', detect_types=sqlite3.PARSE_DECLTYPES|sqlite3.PARSE_COLNAMES)
                cursor = db_conn.cursor()
                cursor.execute(query, params)
            except Exception as e:
                # needs to be passed on
                raise Exception(e.args)
            finally:
                db_conn.commit()
                cursor.close()
                db_conn.close()

def build_index(search_path=[]):
    data = dict()
    data_to_insert = list()
    counter = 0
    if len(search_path)==0:
        files = get_files()
    else:
        files = get_files(search_path)
    print("Vou indexar {} ficheiros. Continuar?".format(len(files)))
    input("(qqr letra)")
    total = len(files)
    #print(files)
    for file_path_pair in files:
        file_path = file_path_pair[0]
        tld = file_path_pair[1]

        print("[{}%] file: {}".format(str(math.floor((counter/total)*100)),file_path))
        fd = open(file_path, mode='r')
        lines = fd.readlines()
        fd.close()
        # parse
        line_no=1
        for line in lines:
            for tup in find_ngrams(list(line), 3):
                ngram = ''.join(tup)
                #print("> ",ngram,file_path+":"+str(line_no),line,"TESTE")
                #query("INSERT OR IGNORE INTO code VALUES (?,?,?,?)", ngram,file_path+":"+str(line_no),line,"TESTE")
                line__ = line.replace("<","&lt;").replace(">","&gt;")
                data_to_insert += [(ngram,file_path+":"+str(line_no),zlib.compress(line__.encode('utf-8')).hex(),tld)]
                #if ngram not in data:
                #    data[ngram]=[file_path+":"+str(line_no)]
                #else:
                #    #if file_path not in data[ngram]:
                #    data[ngram].append(file_path+":"+str(line_no))
            line_no+=1

        counter += 1

    db_conn = sqlite3.connect('data.db', detect_types=sqlite3.PARSE_DECLTYPES|sqlite3.PARSE_COLNAMES)
    print()
    print("Inserting...")
    db_conn.executemany("INSERT OR IGNORE INTO code VALUES (?,?,?,?)", data_to_insert)
    db_conn.commit()
    return data

def query_index(query_:str):
    print(query_db("SELECT * FROM code WHERE ngram=?", query_))

def query_index(query:str,repo=None) -> list:
    candidates = list()
    cand_file = list()
    firstRun = True
    for tup in find_ngrams(list(query), 3):
        ngram = ''.join(tup)
        if firstRun:
            if not repo:
                result = query_db("SELECT * FROM code WHERE ngram=? LIMIT 2000", ngram)
                #result = query_db("SELECT ngram,file,code_files.lines_text,repo FROM code JOIN code_files ON code.lines_text=code_files.id WHERE ngram=?", ngram)
            else: result = query_db("SELECT * FROM code WHERE ngram=? AND repo=? LIMIT 5000", ngram,repo)
            if len(result) > 0:
                candidates = result 
                for can in candidates:
                    cand_file += [can[1]]
                firstRun = False
        else:
            #result = query_db("SELECT file FROM code WHERE ngram=?", ngram)
            
            conn = sqlite3.connect('data.db')
            conn.row_factory = lambda cursor, row: row[0]
            c = conn.cursor()
            if not repo:
                result = c.execute("SELECT file FROM code WHERE ngram=?", (ngram,)).fetchall()
            else:
                result = c.execute("SELECT file FROM code WHERE ngram=? AND repo=?", (ngram,repo)).fetchall()


            if len(result) > 0:
                cand_file = list(set(cand_file) & set(result))
                
    retur_lst = list()
    for can in candidates:
        if can[1] in cand_file:
            #print(can[2])
            can[2] = zlib.decompress(bytes.fromhex(can[2])).decode("utf-8")
            if query in can[2]:
                retur_lst.append(can)
    return retur_lst
    #return [x for x in candidates if x[1] in cand_file and query in x[2]]


def save_idex():
    pass


if __name__=='__main__':
    if len(sys.argv) > 1: 
        if sys.argv[1]=='index':
            path = sys.argv[2:] if len(sys.argv)>2 else ""
            index = build_index(path)
            print("== DONE! ==")
        elif sys.argv[1]=="cli":
            while True:
                query = input("> ")
                result = query_index(query)
                for res in result:
                    print("- "+res[2] )
                print()
                print(len(result))