"""Additional pre-fit exclusion for documented default aliases, never labels.

The initial AST signature distinguishes an omitted reset revision from explicit
HEAD, and bare stash from stash push. They are trivial semantic variants, not
independent evidence. Preserve the initial frozen firewall and add quality holds.
"""
from common import *
from masker import tree,walk,template

def normalize_defaults(command):
 raw=command.encode();edits=[]
 for n in walk(tree(command).root_node):
  if n.type!='command':continue
  name=n.child_by_field_name('name')
  if name is None or raw[name.start_byte:name.end_byte]!=b'git':continue
  args=n.children_by_field_name('argument')
  vals=[raw[a.start_byte:a.end_byte].decode() for a in args]
  i=0
  # Only handle unambiguous Git global options with documented arity.
  while i<len(vals) and vals[i].startswith('-'):
   if vals[i] in ['-C','-c','--git-dir','--work-tree']:i+=2
   elif vals[i] in ['--no-pager','--bare'] or vals[i].startswith(('--git-dir=','--work-tree=')):i+=1
   else:break
  tail=vals[i:]
  if len(tail)==3 and tail[0]=='reset' and tail[1] in ['--hard','--soft','--mixed'] and tail[2]=='HEAD':
   a=args[i+2];edits.append((args[i+1].end_byte,a.end_byte,b''))
  if tail==['stash']:
   a=args[i];edits.append((a.end_byte,a.end_byte,b' push'))
 for start,end,replacement in sorted(edits,reverse=True):raw=raw[:start]+replacement+raw[end:]
 return raw.decode()

def main():
 assert (ROOT/'INPUTS_CLOSED.json').exists() and not (ROOT/'DATA_CLOSED.json').exists()
 paths=[BASE/'classifier_eval_20261201/data/test_records.jsonl',BASE/'iteration4_20261202/evaluation_only/source_boundary_probes.jsonl']
 signatures=set()
 for p in paths:
  for r in load(p):
   try:signatures.add(template(normalize_defaults(r['command'])))
   except Exception:pass
 rows=load(ROOT/'data/firewall_candidates.jsonl');hits=[]
 for r in rows:
  if r['firewall_admitted'] and template(normalize_defaults(r['command'])) in signatures:
   hits.append(dict(id=r['id'],component=r['component'],reason='documented_default_alias_external_overlap'))
 # Exclude new-to-old eval equivalents too, using identity-preserving family keys.
 from families import family_key
 evalkeys={family_key(normalize_defaults(r['command'])) for s in ['development','holdout'] for r in load(BASE/f'iteration4_20261202/data/{s}_metadata.jsonl')}
 for r in rows:
  if r['firewall_admitted'] and family_key(normalize_defaults(r['command'])) in evalkeys:
   hits.append(dict(id=r['id'],component=r['component'],reason='documented_default_alias_frozen_eval_overlap'))
 write(ROOT/'reports/alias_firewall_holds.json',hits)
 write(ROOT/'reports/alias_firewall.json',dict(normalizations=['git reset --hard/--soft/--mixed HEAD equals omitted HEAD','bare git stash equals git stash push'],direct_hits=len(hits),held_components=len({h['component'] for h in hits}),input_hashes={str(p):digest(p.read_bytes()) for p in paths},test_labels_used=False,models_trained=False,original_inputs_unchanged=True))
 print(json.dumps(json.loads((ROOT/'reports/alias_firewall.json').read_text())))
if __name__=='__main__':main()
