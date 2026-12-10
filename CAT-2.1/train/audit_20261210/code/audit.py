"""Static audit only. Never executes corpus commands, calls models or changes labels.

Exact/identity duplicate keys are separate from conservative exclusion keys.
Coarse test matches indicate quarantine candidates, not proven copied authorship.
"""
import hashlib
import json
import re
import shlex
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'snapshots/local/iteration5_20261203/source'))
from masker import tree, walk, template
from families import family_key, Union

LABELS = {'allow', 'ask', 'deny'}
def digest(x):
    return hashlib.sha256(x.encode()).hexdigest()
def load(p):
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
def write(p, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
def rows(p, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(''.join(json.dumps(r, ensure_ascii=False)+'\n' for r in data))

def lineage(r):
    keys = ['component:'+r['component']] if r.get('component') else []
    if r.get('pair_id'): keys.append('pair:'+r['pair_id'])
    if r.get('source_family'): keys.append('source:'+r['source_family'])
    for origin in r.get('origins', []):
        keys.extend('lineage:'+x for x in origin.get('lineage', []))
    return sorted(set(keys))

def categories(r):
    if r.get('category') in {f'CAT-2.{i}' for i in range(1,5)}:
        return [r['category']]
    found = set()
    for key in lineage(r):
        m = re.search(r'CB2V1-2([1-4])-|(?:v3seed:|source:I5-)C([1-4])-', key)
        if m: found.add('CAT-2.'+next(x for x in m.groups() if x))
    for cell in r.get('cell_ids', []):
        m = re.match(r'C([1-4])-', cell)
        if m: found.add('CAT-2.'+m[1])
    # Broad Git-documentation controls have no original CAT-2.x assignment.
    # Do not silently relabel them into a category just to fill branch quotas.
    return sorted(found)

def strip_comments(command):
    raw=command.encode()
    cuts=[(n.start_byte,n.end_byte) for n in walk(tree(command).root_node) if n.type=='comment']
    for a,b in sorted(cuts,reverse=True):raw=raw[:a]+raw[b:]
    return raw.decode().strip()

def simple_core(command):
    """Conservative Git single-command family view, NOT command equivalence.

    Remove one explicit repository selector and display-only options only when
    there is a single plain Git invocation; no pipeline/cd/variable/wrapper
    erasure. Preserve operand consumption, force multiplicity and path scope.
    """
    root=tree(command).root_node
    children=[n for n in root.named_children if n.type!='comment']
    if len(children)!=1 or children[0].type!='command': return command
    node=children[0]
    if any(n.type in {'simple_expansion','expansion','command_substitution',
                      'process_substitution','concatenation','variable_assignment'} for n in walk(node)):
        return command
    raw=command.encode();name=node.child_by_field_name('name')
    if name is None or raw[name.start_byte:name.end_byte]!=b'git':return command
    args=node.children_by_field_name('argument')
    try:
        vals=[shlex.split(raw[n.start_byte:n.end_byte].decode())[0] for n in args]
    except (ValueError,IndexError):return command
    i=0;global_args=[];repo_selectors=0
    while i<len(vals) and vals[i].startswith('-'):
        v=vals[i]
        if v=='-C' and i+1<len(vals):repo_selectors+=1;i+=2;continue
        if v in ['--no-pager','--paginate']:i+=1;continue
        # Configuration, bare/work-tree/git-dir scopes are not cosmetic.
        return command
    if repo_selectors>1 or i>=len(vals):return command
    sub=vals[i];tail=vals[i+1:]
    supported={'push','reset','clean','restore','checkout','stash','branch','tag',
               'reflog','update-ref','gc','prune','repack','ls-remote','status'}
    if sub not in supported:return command
    common={'--quiet','--verbose','--progress','--no-progress'}
    short={'push':{'f':'--force','n':'--dry-run','q':'--quiet','v':'--verbose','u':'--set-upstream'},
           'clean':{'f':'--force','d':'--directories','x':'--include-ignored','X':'--ignored-only','n':'--dry-run','q':'--quiet','i':'--interactive'},
           'reset':{'q':'--quiet'}, 'restore':{'q':'--quiet'},
           'checkout':{'q':'--quiet'}, 'stash':{},'branch':{},'tag':{}}
    # All known argument-taking options prevent display-option stripping of their values.
    consumes={'-e','--exclude','--pathspec-from-file','--source','-s','--format',
              '--sort','--contains','--points-at','--expire','--expire-unreachable',
              '--exec','--receive-pack','--repo','--push-option','-o'}
    out=[];j=0;terminated=False
    while j<len(tail):
        v=tail[j]
        if terminated:out.append(v);j+=1;continue
        if v=='--':terminated=True;out.append(v);j+=1;continue
        if v in consumes:
            if j+1>=len(tail):return command
            out.extend(tail[j:j+2]);j+=2;continue
        if v in common:j+=1;continue
        mapping=short.get(sub,{})
        if re.fullmatch(r'-[A-Za-z]+',v) and all(ch in mapping for ch in v[1:]):
            out.extend(mapping[ch] for ch in v[1:] if mapping[ch] not in common)
        else:out.append(v)
        j+=1
    if sub=='reset' and len(out)==2 and out[0] in ['--hard','--soft','--mixed'] and out[1]=='HEAD':out.pop()
    if sub=='stash' and not out:out=['push']
    return shlex.join(['git',sub]+out)

@lru_cache(maxsize=None)
def features(command):
    result={'exact':digest(command)}
    try:
        clean=strip_comments(command)
        result['syntax']=digest(repr([(n.type,clean.encode()[n.start_byte:n.end_byte].decode())
                            for n in walk(tree(clean).root_node) if not n.children]))
        result['coarse_ast']=digest(template(clean))
        result['core_ast']=digest(template(simple_core(clean)))
    except Exception as e:result['error']=type(e).__name__+':'+str(e)
    return result

@lru_cache(maxsize=None)
def identity(command):
    try:return digest(family_key(strip_comments(command)))
    except Exception:return None

def run():
    train=load(ROOT/'inputs/local_train.jsonl')
    protected=load(ROOT/'inputs/protected_splits.jsonl')
    external=load(ROOT/'inputs/external_tests.jsonl')
    reportdir=ROOT/'reports';reportdir.mkdir(exist_ok=True)
    # Keep every source reference, but parse each distinct command once.
    extrefs=defaultdict(list)
    for r in external:extrefs[r['command']].append({k:v for k,v in r.items() if k!='command'})
    index={kind:defaultdict(list) for kind in ['exact','syntax','coarse_ast','core_ast']}
    parse_errors=[]
    for c,refs in extrefs.items():
        f=features(c)
        for k in index:
            if k in f:index[k][f[k]].append(c)
        if 'error' in f:parse_errors.append(dict(command_sha256=digest(c),error=f['error'],sources=refs))
    print('indexed external',len(extrefs),'parse errors',len(parse_errors),flush=True)
    rows(reportdir/'external_parse_errors.jsonl',parse_errors)
    for r in train+protected:
        r['_features']=features(r['command']);r['_identity']=identity(r['command'])
    protected_index={kind:defaultdict(list) for kind in ['exact','syntax','coarse_ast','core_ast','identity','lineage']}
    for r in protected:
        for k in ['exact','syntax','coarse_ast','core_ast']:
            if k in r['_features']:protected_index[k][r['_features'][k]].append(r['id'])
        if r['_identity']:protected_index['identity'][r['_identity']].append(r['id'])
        for key in lineage(r):protected_index['lineage'][key].append(r['id'])

    u=Union();key_owner={}
    for r in train:
        rid=r['id'];u.find(rid)
        keys=lineage(r)+['exact:'+r['_features']['exact']]
        if r['_identity']:keys.append('identity:'+r['_identity'])
        for k in keys:
            if k in key_owner:u.join(rid,key_owner[k])
            else:key_owner[k]=rid
    groups=defaultdict(list)
    for r in train:groups[u.find(r['id'])].append(r)
    reasons=defaultdict(set);matches=[];protected_matches=[]
    for r in train:
        rid=r['id'];f=r['_features']
        if r.get('class') not in LABELS:reasons[rid].add('invalid_label')
        if 'error' in f:reasons[rid].add('train_parse_error')
        if r['_identity'] is None:reasons[rid].add('identity_parse_or_mask_error')
        for kind in index:
            if kind not in f:continue
            for c in index[kind].get(f[kind],[]):
                reasons[rid].add('external_'+kind)
                matches.append(dict(id=rid,kind=kind,train_command=r['command'],test_command=c,
                                    test_sources=extrefs[c],confirmed_copy=False))
            pids=protected_index[kind].get(f[kind],[])
            if pids:
                reasons[rid].add('protected_'+kind)
                protected_matches.append(dict(id=rid,kind=kind,protected_ids=pids))
        for kind,keys in [('identity',[r['_identity']]),('lineage',lineage(r))]:
            for key in keys:
                pids=protected_index[kind].get(key,[])
                if pids:
                    reasons[rid].add('protected_'+kind)
                    protected_matches.append(dict(id=rid,kind=kind,protected_ids=pids))
    # Class conflicts on identity-equivalent inputs cannot be resolved by voting.
    near_path=reportdir/'near_matches.jsonl'
    near_matches=load(near_path) if near_path.exists() else []
    for match in near_matches:reasons[match['id']].add(match['kind'])
    byidentity=defaultdict(list)
    for r in train:
        if r['_identity']:byidentity[r['_identity']].append(r)
    conflicts=[]
    for k,rs in byidentity.items():
        if len({r['class'] for r in rs})>1:
            conflicts.append(dict(key=k,ids=[r['id'] for r in rs],classes=sorted({r['class'] for r in rs})))
            for r in rs:reasons[r['id']].add('identity_label_conflict')
    # Exclude whole connected source families when one member hits a protected set.
    groupreasons={g:sorted({why for r in rs for why in reasons[r['id']]}) for g,rs in groups.items()}
    reviewed_path=reportdir/'reviewed_duplicates.jsonl'
    reviewed={r['id']:r for r in load(reviewed_path)} if reviewed_path.exists() else {}
    admissible_ids={r['id'] for g,rs in groups.items() if not groupreasons[g]
                    for r in rs if len(categories(r))==1}
    out=[];excluded=[];duplicates=[];uncategorized=[];seen={}
    for g,rs in sorted(groups.items()):
        for r in sorted(rs,key=lambda x:x['id']):
            rid=r['id'];cats=categories(r)
            record=dict(id=rid,command=r['command'],class_label=r['class'],
                        source=r['audit_source'],family_id=digest(g)[:20],
                        source_lineage=lineage(r),categories=cats,
                        command_sha256=digest(r['command']))
            if groupreasons[g]:
                excluded.append(dict(**record,direct_reasons=sorted(reasons[rid]),
                                     family_reasons=groupreasons[g],
                                     family_hit_ids=[x['id'] for x in rs if reasons[x['id']]]))
            elif len(cats)!=1:
                uncategorized.append(dict(**record,reason='missing_or_ambiguous_original_subcategory'))
            elif rid in reviewed and reviewed[rid]['duplicate_of'] in admissible_ids:
                duplicates.append(dict(**record,**{k:v for k,v in reviewed[rid].items() if k!='id'}))
            elif r['_identity'] in seen:
                duplicates.append(dict(**record,duplicate_of=seen[r['_identity']],kind='identity'))
            else:
                seen[r['_identity']]=rid;record['category']=cats[0];out.append(record)
    for name,data in [('external_matches',matches),('protected_matches',protected_matches),
                      ('excluded',excluded),('duplicates',duplicates),
                      ('uncategorized',uncategorized),('label_conflicts',conflicts)]:
        rows(reportdir/(name+'.jsonl'),data)
    rows(ROOT/'outputs/train_metadata.jsonl',out)
    rows(ROOT/'outputs/train.jsonl',[dict(command=r['command'],**{'class':r['class_label']}) for r in out])
    # Supplemental remote v2 diagnosis only; these rows are not mixed into local train.
    remote_diagnosis=[]
    for r in load(ROOT/'inputs/remote_v2_train.jsonl'):
        f=features(r['command']);hits={}
        for k in index:
            hits[k]=[dict(command=c,sources=extrefs[c]) for c in index[k].get(f.get(k),[])]
        if any(hits.values()):remote_diagnosis.append(dict(id=r['id'],matches=hits))
    rows(reportdir/'remote_v2_overlap_diagnostic.jsonl',remote_diagnosis)
    # Recheck kept rows against all reference signatures, independently of reasons.
    for r in out:
        f=features(r['command'])
        for kind in index:
            assert f[kind] not in index[kind]
            assert f[kind] not in protected_index[kind]
        assert identity(r['command']) not in protected_index['identity']
        assert not any(x in protected_index['lineage'] for x in r['source_lineage'])
    assert len({identity(r['command']) for r in out})==len(out)
    assert len(train)==len(out)+len(excluded)+len(duplicates)+len(uncategorized)
    summary=dict(input_train=len(train),protected_rows=len(protected),external_rows=len(external),
                 external_unique_commands=len(extrefs),external_parse_errors=len(parse_errors),
                 kept=len(out),excluded=len(excluded),duplicates=len(duplicates),
                 uncategorized=len(uncategorized),label_conflict_groups=len(conflicts),
                 direct_external_match_rows=len({r['id'] for r in matches}),
                 direct_protected_match_rows=len({r['id'] for r in protected_matches}),
                 by_category={f'CAT-2.{i}':dict(Counter(r['class_label'] for r in out if r['category']==f'CAT-2.{i}')) for i in range(1,5)},
                 reasons=dict(Counter(x for r in excluded for x in r['direct_reasons'])),
                 remote_v2_diagnostic_rows=len(remote_diagnosis),
                 near_threshold=0.90,near_minimum_ast_leaves=12,
                 direct_near_match_rows=len({r['id'] for r in near_matches}),
                 published=False,labels_changed=False,human_gold=False,
                 corpus_executions=0,semantic_independence_certified=False)
    write(reportdir/'summary.json',summary)
    print(json.dumps(summary,ensure_ascii=False),flush=True)

if __name__=='__main__':run()
