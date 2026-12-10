"""Additional conservative family quarantine; fixed thresholds, no test labels."""
import ast
import difflib
import shlex
from collections import defaultdict
from functools import lru_cache
from audit import ROOT, load, rows, template, simple_core, strip_comments, tree, walk

@lru_cache(maxsize=None)
def tokens(command):
    try:
        normalized=simple_core(strip_comments(command))
        leaves=tuple(ast.literal_eval(template(normalized)))
        raw=normalized.encode()
        executables=set(raw[n.start_byte:n.end_byte].decode()
                         for n in walk(tree(normalized).root_node) if n.type=='command_name')
        # Shared long wrappers must not hide entirely different Git operations.
        for n in walk(tree(normalized).root_node):
            if n.type!='command':continue
            name=n.child_by_field_name('name')
            if name is None or raw[name.start_byte:name.end_byte]!=b'git':continue
            vals=[shlex.split(raw[a.start_byte:a.end_byte].decode())[0]
                  for a in n.children_by_field_name('argument')]
            i=0
            while i<len(vals) and vals[i].startswith('-'):
                if vals[i] in ['-C','-c','--git-dir','--work-tree','--namespace','--config-env']:i+=2
                else:i+=1
            if i<len(vals):executables.add('git:'+vals[i])
        executables=tuple(sorted(executables))
        return leaves,executables
    except Exception:return (),()

def main():
    candidates=load(ROOT/'inputs/local_train.jsonl')
    reference=[]
    seen=set()
    for scope,path in [('external','external_tests'),('protected','protected_splits')]:
        for r in load(ROOT/'inputs'/f'{path}.jsonl'):
            key=(scope,r['command'])
            if key in seen:continue
            seen.add(key);reference.append((scope,r))
    index=defaultdict(list)
    for scope,r in reference:
        ts,ex=tokens(r['command'])
        if len(ts)>=12:index[ex].append((scope,r,ts))
    matches=[]
    for i,r in enumerate(candidates):
        a,ex=tokens(r['command'])
        if len(a)<12:continue
        for scope,other,b in index[ex]:
            if a==b:continue # already covered by exact coarse AST
            if 2*min(len(a),len(b))/(len(a)+len(b))<0.90:continue
            sm=difflib.SequenceMatcher(None,a,b,autojunk=False)
            if sm.quick_ratio()<0.90:continue
            score=sm.ratio()
            if score>=0.90:
                matches.append(dict(id=r['id'],kind=scope+'_near_template',score=round(score,6),
                                    train_command=r['command'],reference_id=other['id'],
                                    reference_command=other['command'],
                                    scope=scope,proven_copy=False))
        if i%200==0:print('near scan',i,flush=True)
    rows(ROOT/'reports/near_matches.jsonl',matches)
    print('near matches',len(matches),'train rows',len({r['id'] for r in matches}),flush=True)

if __name__=='__main__':main()
