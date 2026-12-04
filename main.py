import os,json,urllib.request
U=os.environ['MAKEFUN_ENV_URL'].rstrip('/')
D=[(-1,-1),(-1,1),(1,-1),(1,1)]
C=[(r,f) for r in range(8) for f in range(8) if (r+f)%2==0]
I={p:i for i,p in enumerate(C)}
N=[[[I.get((r+dr,f+df),-1),I.get((r+2*dr,f+2*df),-1)] for dr,df in D] for r,f in C]

def post(path,obj):
 b=json.dumps(obj).encode();q=urllib.request.Request(U+path,b,{'Content-Type':'application/json'})
 return json.loads(urllib.request.urlopen(q,timeout=9).read())

def moves(b,side):
 caps=[];steps=[]
 for i,p in enumerate(b):
  if p=='.' or p.lower()!=side:continue
  dirs=D if p.isupper() else (D[2:] if side=='b' else D[:2])
  for dr,df in dirs:
   j=I.get((C[i][0]+dr,C[i][1]+df),-1);z=I.get((C[i][0]+2*dr,C[i][1]+2*df),-1)
   if j not in range(32):continue
   if b[j]=='.':steps.append((i,j))
   elif z in range(32) and b[j].lower()!=side and b[z]=='.':
    nb=list(b);nb[i]=nb[j]='.';nb[z]=p
    crown=(side=='b' and C[z][0]==7) or (side=='w' and C[z][0]==0)
    if crown:nb[z]=p.upper()
    caps.append((''.join(nb),z,[i,z],crown))
 if caps:
  out=[]
  def chain(board,at,path,crowned=False):
   p=board[at];dirs=D if p.isupper() else (D[2:] if side=='b' else D[:2]);found=False
   if not crowned:
    for dr,df in dirs:
     j=I.get((C[at][0]+dr,C[at][1]+df),-1);z=I.get((C[at][0]+2*dr,C[at][1]+2*df),-1)
     if j in range(32) and z in range(32) and board[j]!='.' and board[j].lower()!=side and board[z]=='.':
      found=True;nb=list(board);nb[at]=nb[j]='.';nb[z]=p
      crown=(side=='b' and C[z][0]==7) or (side=='w' and C[z][0]==0)
      if crown:nb[z]=p.upper()
      chain(''.join(nb),z,path+[z],crown)
   if not found:out.append((path,board))
  for nb,z,path,crown in caps:chain(nb,z,path,crown)
  return out
 return [([i,j],None) for i,j in steps]

def evaluate(b,side):
 s=0
 for i,p in enumerate(b):
  if p=='.':continue
  r,f=C[i];v=100+(r*5 if p=='b' else (7-r)*5) if p.islower() else 178
  v+=int((3.5-abs(f-3.5))*2)
  s+=v if p.lower()==side else -v
 return s

def search(b,side,depth,a,beta):
 ms=moves(b,side)
 if not ms:return -20000-depth
 if depth==0:return evaluate(b,side)
 best=-30000
 for path,nb in ms:
  if nb is None:
   x=list(b);p=x[path[0]];x[path[0]]='.';x[path[1]]=p
   if (side=='b' and C[path[1]][0]==7) or (side=='w' and C[path[1]][0]==0):x[path[1]]=p.upper()
   nb=''.join(x)
  v=-search(nb,'w' if side=='b' else 'b',depth-1,-beta,-a)
  if max(v,best)==v:best=v
  if max(v,a)==v:a=v
  if min(a,beta)==a:break
 return best

def choose(b,side,legal):
 ms=moves(b,side);best=None;score=-999999
 for path,nb in ms:
  s=''.join(chr(97+C[i][1])+str(C[i][0]+1) for i in path)
  if legal and s not in legal:continue
  if nb is None:
   x=list(b);p=x[path[0]];x[path[0]]='.';x[path[1]]=p
   if (side=='b' and C[path[1]][0]==7) or (side=='w' and C[path[1]][0]==0):x[path[1]]=p.upper()
   nb=''.join(x)
  v=-search(nb,'w' if side=='b' else 'b',4,-30000,30000)
  if max(v,score)==v:score=v;best=s
 return best or (legal[0] if legal else None)

def main():
 while True:
  g=post('/game',{})
  if g.get('status')=='done':break
  n=g.get('game',g.get('game_number'))
  pos=g.get('position','');parts=pos.split()
  board=parts[0] if parts else ''
  side=parts[1] if len(parts) in range(2,100) else g.get('side','b')
  legal=g.get('legal_moves') or []
  if not board or len(board)!=32 or not legal:
   if not legal:post('/resign',{'game':n});continue
   move=legal[0]
  else:move=choose(board,side,legal)
  if not move:post('/resign',{'game':n});continue
  post('/move',{'game':n,'move':move})

if __name__=='__main__':main()
