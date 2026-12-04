import sys, json
sys.path.insert(0, __file__.rsplit('/',1)[0]); import asta_call as a
def show(items, n=600):
    for it in items or []:
        p = it.get('paper', {}); s = it.get('snippet', {})
        print(f"- [{p.get('corpusId')}] {p.get('title','')[:90]} | kind={s.get('snippetKind')} sec={s.get('section')}")
        print('   ', s.get('text','')[:n].replace('\n',' '))
