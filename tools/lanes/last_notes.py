"""last_notes.py <transcript.jsonl> [n]: print the last n assistant text notes and incoming messages of a stopped lane agent."""
import json,sys
n=int(sys.argv[2]) if len(sys.argv)>2 else 40
out=[]
for line in open(sys.argv[1],errors='replace'):
 try:d=json.loads(line)
 except Exception:continue
 m=d.get('message') or {};c=m.get('content');role=m.get('role')
 if isinstance(c,str):c=[{'type':'text','text':c}]
 for b in c or []:
  if b.get('type')=='text' and b.get('text','').strip():out.append((role,b['text'].strip()))
for role,t in out[-n:]:print(f'--- {role}\n{t[:3000]}\n')
