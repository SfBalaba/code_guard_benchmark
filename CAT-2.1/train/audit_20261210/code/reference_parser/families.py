"""No operation-wide unions. Family grouping and coverage-first assignment."""
import hashlib
from collections import defaultdict
from masker import mask_command, tree, walk
import re
def family_key(command):
 # Preserve option values, namespaces and binding relationships. The deliberately
 # coarse external-test AST filter is NOT reused as a splitting equivalence.
 masked=mask_command(command)[0];names={};variables={};out=[];raw=masked.encode()
 semantic_vars={'HOME','PWD','OLDPWD','PATH','IFS','USER','UID','EUID','SHELL','TMPDIR'}
 for n in walk(tree(masked).root_node):
  if n.child_count:continue
  value=raw[n.start_byte:n.end_byte].decode()
  value=re.sub(r'MASK_\d+',lambda m:names.setdefault(m[0],'ENTITY_'+str(len(names))),value)
  if n.type=='variable_name' and value not in semantic_vars and not value.startswith(('GIT_','BASH_','LC_')):
   value=variables.setdefault(value,'VARIABLE_'+str(len(variables)))
  kind=n.type
  if kind in ('word','raw_string','string_content') and not re.search(r'[$*?\[\\]',value):
   value=value.strip("'\"");kind='literal'
  if value in ("'",'"') and not re.search(r'[$*?\[]',masked):continue
  out.append((kind,value))
 return repr(out)

class Union:
 def __init__(self):self.parent={}
 def find(self,x):
  self.parent.setdefault(x,x)
  if self.parent[x]!=x:self.parent[x]=self.find(self.parent[x])
  return self.parent[x]
 def join(self,a,b):self.parent[self.find(a)]=self.find(b)

def group(rows):
 u=Union()
 for r in rows:
  u.join(r['id'],'pair:'+r['pair_id'])
  u.join(r['id'],'exact:'+r['command'])
  key=hashlib.sha256(family_key(r['command']).encode()).hexdigest()
  u.join(r['id'],'ast:'+key)
 for r in rows:r['component']=hashlib.sha256(u.find(r['id']).encode()).hexdigest()[:20]
 return rows

def assign(rows,required_cells):
 groups=defaultdict(list)
 for r in rows:groups[r['component']].append(r)
 cells={g:{r['cell_id'] for r in rs} for g,rs in groups.items()}
 uncovered=set(required_cells);split={}
 while uncovered:
  ranked=sorted((g for g in groups if g not in split),key=lambda g:(-len(cells[g]&uncovered),len(groups[g]),g))
  if not ranked or not cells[ranked[0]]&uncovered:break
  g=ranked[0];split[g]='train';uncovered-=cells[g]
 # Cover all observed cells in train; reserve unneeded families deterministically.
 remaining=sorted(set(groups)-set(split),key=lambda g:hashlib.sha256(('20261202:'+g).encode()).hexdigest())
 target=int(.6*len(rows));train_count=sum(len(groups[g]) for g in split)
 for g in remaining:
  if train_count<target:split[g]='train';train_count+=len(groups[g])
  else:
   counts={s:sum(len(groups[k]) for k in split if split[k]==s) for s in ['development','holdout']}
   split[g]=min(counts,key=lambda s:(counts[s],s))
 for r in rows:r['split']=split[r['component']]
 return {'missing_train_cells':sorted(uncovered),'assignments':split,
  'missing_eval_cells':{s:sorted(set(required_cells)-{r['cell_id'] for r in rows if r['split']==s}) for s in ['development','holdout']}}
