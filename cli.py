"""Interactive controlled natural language reasoner. Ctrl-D exits."""
import argparse
import json
from engine import KnowledgeBase

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--language',choices=['en','es'],default='en')
    args=ap.parse_args()
    kb=KnowledgeBase(args.language)
    while True:
        try: line=input('> ').strip()
        except EOFError: break
        if not line: continue
        try:
            if line.startswith(':forget '): kb.forget(int(line.split()[1]))
            elif line==':facts': pass
            elif line==':quit': break
            else: print('evidence',kb.tell(line))
            print(json.dumps(kb.conclusions(),ensure_ascii=False,indent=2))
        except (ValueError,KeyError) as exc:
            print('Input rejected:',exc)
if __name__=='__main__': main()
