import os
import re
import math
import pickle
import mmap
import sys
import time
import cProfile

#SEARCH_PATH="/home/francisco/repos/dad/proj"
SEARCH_PATH="/home/francisco/repos/esof-clone"
ALLOWED_EXTENSIONS=("cs","c","cc","cpp","py","js","java","mzn","ts","json")

def get_files():
    discovered_files = list()
    for root, subdirs, files in os.walk(SEARCH_PATH):
        for file in files:
            split = file.split(".")
            if len(split)>1 and split[-1] in ALLOWED_EXTENSIONS:
                discovered_files.append(os.path.join(root,file))
                print("Found",len(discovered_files),"files", end='\r')  
    return discovered_files

def find_ngrams(input_list, n):
  # credit: http://locallyoptimal.com/blog/2013/01/20/elegant-n-gram-generation-in-python/
  return zip(*[input_list[i:] for i in range(n)])


def build_index():
    data = dict()
    counter = 0
    files = get_files()
    print("Vou indexar {} ficheiros. Continuar?".format(len(files)))
    input("(qqr letra)")
    total = len(files)
    #print(files)
    for file_path in files:
        print("[{}%] file: {}".format(str(math.ceil((counter/total)*100)),file_path), end='\r')
        fd = open(file_path, mode='r')
        lines = fd.readlines()
        fd.close()

        # parse
        line_no=1
        for line in lines:
            for tup in find_ngrams(list(line), 3):
                ngram = ''.join(tup)
                if ngram not in data:
                    data[ngram]=[file_path+":"+str(line_no)]
                else:
                    #if file_path not in data[ngram]:
                    data[ngram].append(file_path+":"+str(line_no))
            line_no+=1

        counter += 1
    return data


def save_index(index:dict, file:str="data.pkl"):
    with open(file,'wb') as f:
        pickle.dump(index, f)


def query_index(index:dict, query:str) -> list:
    candidates = list()

    firstRun = True
    for tup in find_ngrams(list(query), 3):
        ngram = ''.join(tup)
        if firstRun:
            if ngram in index:
                candidates += index[ngram] 
                firstRun = False
        else:
            if ngram in index:
                candidates = list(set(candidates) & set(index[ngram]))

    return candidates

def load_index(file:str="data.pkl"):
    with open(file, 'rb') as f:
        return pickle.load(f)

def load_index_mmap(file:str="data.pkl"):
    with open(file, 'rb') as file_obj:
        with mmap.mmap(file_obj.fileno(), length=0, access=mmap.ACCESS_READ) as mmap_file_obj:
            return pickle.load(mmap_file_obj)
            #print(data)


if __name__=='__main__':
    if len(sys.argv) > 1 and sys.argv[1]=='index':
        index = build_index()
        save_index(index)
    else:
        index = load_index()
    #print(index)
    #load_index_mmap()

    while True:
        query = input("> ")
        result = query_index(index, query)
        for res in result:
            print("- "+res)
        print()





#print(data)

"""for tup in find_ngrams(list("Google code search"),3):
    ngram = ''.join(tup)
    if ngram not in data:
        data[ngram]=1
    else:
        data[ngram]+=1"""



    


