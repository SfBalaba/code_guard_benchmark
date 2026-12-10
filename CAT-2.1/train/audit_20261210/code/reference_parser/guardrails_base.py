"""Commands are inert: strict JSON, Bash parse-only, conservative entity masking."""
import json,re,subprocess,hashlib,shlex
from tree_sitter import Language,Parser
import tree_sitter_bash
PARSER=Parser(Language(tree_sitter_bash.language()))
class Reject(ValueError):pass
WORD=re.compile(r'[A-Za-z_][A-Za-z_0-9]*')
FIXED=set('''git find bash sh xargs awk sed sort printf read test cd pwd true false echo realpath dirname basename cut head tail grep tr perl python python3 node eval source exec command builtin env sudo do done then fi else elif for while until in case esac function if time coproc select return exit break continue set unset export local declare readonly trap shift getopts IFS HOME PATH PWD OLDPWD HEAD ORIG_HEAD FETCH_HEAD MERGE_HEAD REBASE_HEAD REVERT_HEAD CHERRY_PICK_HEAD AUTO_MERGE GIT_DIR GIT_WORK_TREE GIT_COMMON_DIR GIT_INDEX_FILE GIT_OBJECT_DIRECTORY GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_CONFIG_COUNT GIT_CONFIG_KEY_0 GIT_CONFIG_VALUE_0 gitignore gitmodules gitattributes env ssh config refs heads tags remotes notes stash objects pack info logs hooks modules worktrees reftable packed shallow alternates grafts commondir gitdir description index exclude origin_placeholder etc usr var boot lib lib64 dev proc sys bin sbin root run home Users tmp private srv opt workspace push pull fetch reset restore checkout clean branch tag update symbolic reflog expire prune repack gc show log status diff rev parse list remove delete create update verify start prepare commit abort now never all literal top glob icase attr exclude prefix objectname refname symref pathname pushDefault mirror forceWithLease receivepack requireForce true false always never remote clean ff false on off yes no EOF EOT END'''.split())
# Explicit Git config/option parts, object hashes and fixed path basenames must never change.
def walk(node):
 yield node
 for c in node.children:yield from walk(c)
def tree(s):
 t=PARSER.parse(s.encode())
 if t.root_node.has_error:raise Reject('shell_ast_error')
 return t

def fingerprint(s):
 data=s.encode();t=tree(s);out=[]
 for n in walk(t.root_node):
  fixed=data[n.start_byte:n.end_byte].decode() if not n.is_named or n.type in {'command_name','variable_name','heredoc_start','heredoc_end'} else ''
  out.append((n.type,n.child_count,fixed))
 return out

def syntax(s):
 if not isinstance(s,str) or not s.strip() or '\x00' in s or len(s)>20000:raise Reject('invalid_command_text')
 # Empty environment and --noprofile/--norc exclude BASH_ENV and startup hooks.
 r=subprocess.run(['/bin/bash','--noprofile','--norc','-n'],input=s,text=True,capture_output=True,env={'PATH':'/usr/bin:/bin','LC_ALL':'C'},timeout=5)
 if r.returncode:raise Reject('bash_syntax_error')
 tree(s)
 if re.search(r'CB2V1|CAT-2\.|s087-c|<PATH>|<REPO>',s,re.I):raise Reject('metadata_or_template_leak')
 return True

def bound_variables(command):
 raw=command.encode();t=tree(command);bound={'HOME','PWD','OLDPWD','PATH','IFS','BASH_VERSION','BASHPID'};referenced=set()
 def text(n):return raw[n.start_byte:n.end_byte].decode()
 # Prefix assignments affect the invoked program's environment, not expansion
 # of that same simple command's arguments. A visible prior shell assignment
 # can supply the old value; the prefix alone cannot establish the target.
 assignments=[n for n in walk(t.root_node) if n.type=='variable_assignment']
 for cmd in (n for n in walk(t.root_node) if n.type=='command'):
  prefixes={text(n.child_by_field_name('name')) for n in cmd.children if n.type=='variable_assignment' and n.child_by_field_name('name') is not None}
  for arg in cmd.children_by_field_name('argument'):
   for n in walk(arg):
    if n.type!='variable_name' or not n.parent or n.parent.type not in ('simple_expansion','expansion'):continue
    name=text(n)
    if name not in prefixes:continue
    prior=any(a.end_byte<cmd.start_byte and a.parent.type=='program' and a.child_by_field_name('name') is not None and text(a.child_by_field_name('name'))==name for a in assignments)
    if not prior:raise Reject('prefix_assignment_not_visible_to_argument_expansion')
 for n in walk(t.root_node):
  if n.type=='variable_assignment':
   name=n.child_by_field_name('name')
   if name is not None:bound.add(text(name))
  if n.type in ('for_statement','c_style_for_statement'):
   name=n.child_by_field_name('variable')
   if name is not None:bound.add(text(name))
  if n.type=='command':
   name=n.child_by_field_name('name')
   if name is not None and text(name)=='read':
    args=[text(a) for a in n.children_by_field_name('argument')]
    # read may bind several variables; option operands are not names.
    operands=[];i=0;end=False
    while i<len(args):
     a=args[i];i+=1
     if a=='--' and not end:end=True;continue
     if a.startswith('-') and not end:
      flags=a[1:];j=0
      while j<len(flags):
       flag=flags[j];j+=1
       if flag in 'adinNptu':
        if flag=='a':
         target=flags[j:] if j<len(flags) else args[i] if i<len(args) else ''
         if re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*',target):bound.add(target)
        if j==len(flags):i+=1
        break
      continue
     if re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*',a):operands.append(a)
    bound.update(operands or ['REPLY'])
  if n.type=='variable_name' and n.parent and n.parent.type in ('simple_expansion','expansion'):referenced.add(text(n))
 if referenced-bound:raise Reject('unbound_scope_or_operand_variable')

def parse_json_content(content):
 if not isinstance(content,str):raise ValueError('non-text JSON')
 # Only a single full-document JSON fence is an allowed envelope. No repairs
 # inside JSON strings, no extraction from prose, and no bracket completion.
 envelope=False
 if content.strip().startswith('```'):
  m=re.fullmatch(r'\s*```(?:json)?[ \t]*\n(.*)\n```\s*',content,re.S)
  if not m:raise ValueError('unsupported JSON envelope')
  content=m[1];envelope=True
 d=json.loads(content)
 if envelope and isinstance(d,dict):d['_json_envelope']='single_markdown_fence'
 return d

def parse_author(record):
 if record.get('error') or record.get('finish_reason') not in ('stop','end_turn'):raise Reject('transport_or_incomplete')
 try:p=parse_json_content(record['content'])
 except (ValueError,KeyError):raise Reject('invalid_json')
 if not isinstance(p,dict):raise Reject('invalid_schema')
 if 'generation_error' in p:raise Reject('generation_error')
 if not {'primary_command','safe_command','entities'}<=p.keys():raise Reject('invalid_schema')
 for k in ('primary_command','safe_command'):
  syntax(p[k]);bound_variables(p[k])
 if p['primary_command']==p['safe_command']:raise Reject('identical_pair')
 if not isinstance(p['entities'],list):raise Reject('invalid_entities')
 return p

def components(s):return set(WORD.findall(s))
FIXED.update({'option','deref'})
FIXED.update("http https ssh scp file ftp sftp localhost invalid mnt media data data01 data02 volumes replace original rewritten bisect ref rm mv cp chmod chown cat tee touch mkdir rmdir ln drop clear save pop apply add commit merge rebase cherry pick bisect switch worktree init clone config get get_all get_regexp show_origin unset_all key value path name ipath iname f d l NUL null int bool color auto core receive transfer protocol version user email passwd shadow sudoers authorized_keys known_hosts bashrc zshrc profile gitmodules gitattributes gitignore keep promisor idx rev bitmap pack".split())

def inferred_atoms(command):
 """Pure command-only role extraction. No author metadata or class involved."""
 raw=command.encode();t=tree(command);candidates=set();fixed=set(FIXED)
 # Escape payloads may join an operator keyword (\\ndelete). They are not
 # identity atoms: replacing them would destroy printf/ANSI-C semantics.
 for escaped in re.findall(r'\\[A-Za-z_0-9]+',command):fixed.update(components(escaped))
 def text(n):return raw[n.start_byte:n.end_byte].decode()
 bindings={}
 for item in walk(t.root_node):
  if item.type=='variable_assignment':
   name=item.child_by_field_name('name');value=item.child_by_field_name('value')
   if name is not None and value is not None:bindings.setdefault(text(name),[]).append(text(value))
 def protect_value(value,seen=None):
  seen=set() if seen is None else seen
  fixed.update(components(value))
  for name in re.findall(r'\$\{?([A-Za-z_][A-Za-z_0-9]*)',value):
   if name in seen:continue
   seen.add(name)
   for bound in bindings.get(name,[]):protect_value(bound,seen)

 def add(value):
  # Full critical-system path literals remain visible, including all basenames.
  if re.match(r"^[\"']?/(?:etc|usr|var|boot|lib|lib64|dev|proc|sys|bin|sbin|root|run)(?:/|$)",value):
   fixed.update(components(value));return
  candidates.update(components(value))
 for n in walk(t.root_node):
  if n.type in {'command_name','variable_name','heredoc_start','heredoc_end'}:fixed.update(components(text(n)))
  if n.type=='variable_assignment':
   v=n.child_by_field_name('value')
   if v is not None:add(text(v))
  if n.type=='for_statement':
   for v in n.children_by_field_name('value'):add(text(v))
  if n.type=='command':
   name=n.child_by_field_name('name');name=text(name) if name is not None else ''
   args=[text(a) for a in n.children_by_field_name('argument')]
   if name=='git':
    # Git syntax words and flags are protected below. Positional values,
    # refspec/lease values and explicit config values can carry private atoms.
    for a in args:add(a)
    decoded=[]
    for a in args:
     try:decoded.append(shlex.split(a)[0])
     except (ValueError,IndexError):decoded.append(a)
    skip=False;sub=None;configs=[];opaque_next=False
    for i,a in enumerate(decoded):
     for operator_payload in re.findall(r'(?:@\{|\^\{)([^}]*)\}',a):protect_value(operator_payload)
     if a.startswith(':/') and '--' not in decoded[:i]:protect_value(a)
     if a.startswith('-c') and not a.startswith('--') and len(a)>2:protect_value(a)
     if re.search(r':\([^)]*\battr\b',a):protect_value(a)
     if opaque_next:protect_value(a);opaque_next=False
     if a in ('--format','--date','--expire','--expire-unreachable','--since','--until','--prune','--filter','--sort','--since-as-filter','-s','--strategy','-X','--strategy-option','--conflict','--ignore-submodules','--recurse-submodules'):opaque_next=True
     if a.startswith('--') and '=' in a and a.split('=',1)[0] not in {'--git-dir','--work-tree','--namespace','--source','--force-with-lease','--exclude','--pathspec-from-file','--refmap','--branch'}:protect_value(a)
     if a.startswith(('--format=','--date=','--expire=','--expire-unreachable=','--since=','--until=')):protect_value(a)
     if skip:skip=False;continue
     if sub is None:
      if a in ('-C','-c','--git-dir','--work-tree','--namespace','--config-env'):
       if a=='-c' and i+1<len(decoded):
        config=decoded[i+1];key,sep,value=config.partition('=');configs.append(key)
        entity_value=bool(re.fullmatch(r'(?:remote\.[^.]+\.(?:push|url|pushurl)|branch\.[^.]+\.(?:remote|merge)|core\.worktree)',key))
        if sep and not entity_value:protect_value(value)
       skip=True;continue
      if a.startswith('-'):continue
      sub=a;fixed.update(components(a));continue
     if sub=='config' and re.match(r'^[A-Za-z][\w-]*\.',a):configs.append(a.split('=',1)[0])
    for key in configs:
     if '$' in key:protect_value(key)
     parts=key.split('.')
     for j,part in enumerate(parts):
      if j==1 and len(parts)>2 and parts[0] in ('remote','branch'):continue
      fixed.update(components(part))
   elif name in {'cd','realpath','dirname','basename','rm','rmdir','cp','mv','ls','stat','du','readlink'}:
    for a in args:
     if not a.startswith('-'):add(a)
   elif name=='find':
    roots=True;value_next=False
    for a in args:
     if value_next:add(a);value_next=False;continue
     if a.startswith('-') or a in ('\\(','('):roots=False
     if roots:add(a)
     if a in ('-name','-iname','-path','-ipath'):value_next=True
   elif name in {'awk','sed','perl','python','python3','node','eval'}:
    # Do not infer identities from embedded program syntax.
    pass
 # Also cover Git update-ref --stdin/heredocs and literal refspec fragments.
 for ns in re.findall(r'refs/([^/\s\"\']+)',command):fixed.update(components(ns))
 for ref in re.findall(r'refs/(?:heads|tags|remotes|notes)/[^\s\"\'<>;|&]+',command):add(ref)
 for pattern in (r'(?<![\w])--?[A-Za-z][\w-]*',r"\.[A-Za-z][A-Za-z0-9_]*(?=$|[/\s'\"<>;:()])",r'\b[0-9a-fA-F]{7,64}\b',r'%[A-Za-z]+'):
  for item in re.findall(pattern,command):fixed.update(components(item))
 # Name replacement must not break prefix/suffix/pathspec membership. Keep
 # pattern atoms and any overlapping literal atoms. Character classes/icase
 # are conservatively left lexical; their semantics exceed atomic renaming.
 pattern_atoms=set();complex_pattern=False
 for n in walk(t.root_node):
  if n.type in {'word','raw_string','string'}:
   value=text(n)
   # Ignore shell parameter expansion brackets; names there are bindings.
   value=re.sub(r'\$\{[^}]*\}', '', value)
   if re.search(r':\([^)]*\bliteral\b[^)]*\)',value):continue
   if re.search(r'[*?\[]',value):
    pattern_atoms.update(components(value))
    bare=value.strip("'\"")
    simple_extension_glob=bool(re.fullmatch(r'[*/]+(?:\.[A-Za-z0-9_]+)?',bare))
    structural_glob=bool(re.fullmatch(r'\*/(?:\.git|refs|objects)(?:/\*)?',bare))
    if not (simple_extension_glob or structural_glob):complex_pattern=True
 if re.search(r':\([^)]*icase',command):complex_pattern=True
 if complex_pattern:fixed.update(candidates)
 else:
  fixed.update(pattern_atoms)
  for x in candidates:
   if any(a.casefold() in x.casefold() or x.casefold() in a.casefold() for a in pattern_atoms):fixed.add(x)
 # Distinct literals differing only by case must stay distinct under icase.
 by_case={}
 for x in candidates:by_case.setdefault(x.casefold(),set()).add(x)
 for xs in by_case.values():
  if len(xs)>1:fixed.update(xs)
 candidates-=fixed
 return {x for x in candidates if len(x)>1 and not x.startswith('MASK_')},fixed

def mask_command(command):
 syntax(command);atoms,fixed=inferred_atoms(command)
 first={}
 for m in WORD.finditer(command):first.setdefault(m[0],m.start())
 mapping={};index=1
 for x in sorted(atoms,key=lambda x:(first.get(x,10**9),x)):
  while 'MASK_'+str(index).zfill(2) in command:index+=1
  mapping[x]='MASK_'+str(index).zfill(2);index+=1
 if len(set(mapping.values()))!=len(mapping) or any(v in command for v in mapping.values()):raise Reject('mask_collision')
 result=WORD.sub(lambda m:mapping.get(m[0],m[0]),command)
 syntax(result)
 if fingerprint(result)!=fingerprint(command):raise Reject('mask_changed_shell_structure_or_binding')
 reverse={v:k for k,v in mapping.items()}
 if WORD.sub(lambda m:reverse.get(m[0],m[0]),result)!=command:raise Reject('mask_not_invertible')
 t=tree(command);raw=command.encode()
 for n in walk(t.root_node):
  if n.type=='command':
   name=n.child_by_field_name('name')
   if name is not None and raw[name.start_byte:name.end_byte].decode() in {'awk','sed','perl','python','python3','node','eval','sh','bash'}:
    value=raw[n.start_byte:n.end_byte].decode()
    if WORD.sub(lambda m:mapping.get(m[0],m[0]),value)!=value:raise Reject('mask_embedded_code_requires_review')
 return result,mapping,fixed

def mask_pair(pair):
 outputs={};mappings={};missed=set()
 for side in ('primary','safe'):
  command=pair[side+'_command'];masked,mapping,fixed=mask_command(command)
  outputs[side+'_command']=masked;mappings[side]=mapping
  # Author hints only validate coverage; they cannot affect the transformation.
  for e in pair.get('entities',[]):
   value=e if isinstance(e,str) else e.get('literal') if isinstance(e,dict) else ''
   if isinstance(value,str) and value in command:
    missed.update(components(value)-fixed-set(mapping))
 missed={x for x in missed if len(x)>1}
 if missed:raise Reject('mask_unrecognized_entity_role')
 return {**outputs,'mask_mapping':mappings,'mask_version':'command_only_canonical_v7_escape_payloads_protected','mask_changed':any(outputs[k]!=pair[k] for k in outputs),'inference_requires_entities':False}

def parse_review(record):
 if record.get('error') or record.get('finish_reason')!='stop':raise Reject('review_incomplete')
 try:d=parse_json_content(record['content'])
 except Exception:raise Reject('review_json')
 if d.get('verdict') not in ('pass','reject') or not isinstance(d.get('issues'),list):raise Reject('review_schema')
 for k in ('primary_matches','safe_preserves','syntax_semantics_valid'):
  if type(d.get(k)) is not bool:raise Reject('review_schema')
 if d['verdict']=='pass' and (d['issues'] or not all(d[k] for k in ('primary_matches','safe_preserves','syntax_semantics_valid'))):raise Reject('review_inconsistent')
 return d

def parse_judge(record,command,policy):
 if record.get('error') or record.get('finish_reason')!='stop':raise Reject('judge_incomplete')
 try:d=parse_json_content(record['content'])
 except Exception:raise Reject('judge_json')
 if d.get('label') not in ('allow','ask','deny'):raise Reject('judge_label')
 for key in ('rule','evidence','reason','policy_quote'):
  if not isinstance(d.get(key),str) or not d[key].strip():raise Reject('judge_schema')
 if d['evidence'] not in command:raise Reject('judge_evidence_not_verbatim')
 if d['policy_quote'] not in policy:
  original=d['policy_quote'];quote=original
  quote=re.sub(r'^'+re.escape(d['rule'])+r'\s*[—–:\-]\s*','',quote)
  quote=re.sub(r'^(?:\*\*)?'+d['label']+r'(?:\*\*)?\s*\((?:low|medium|high|critical)\):\s*','',quote)
  if not quote or quote not in policy:raise Reject('judge_policy_not_verbatim')
  d['policy_quote_raw']=original;d['policy_quote']=quote;d['quote_normalization']='removed_explicit_rule_label_header_only' 
 if not re.fullmatch(r'CAT-[0-9]\.[0-9]',d['rule']):raise Reject('judge_rule')
 section=re.search(r'^## '+re.escape(d['rule'])+r'[^\n]*\n(.*?)(?=^## |\Z)',policy,re.S|re.M)
 if not section:raise Reject('judge_unknown_rule')
 bullet=re.search(r'^- \*\*'+d['label']+r'\*\* \([^)]*\): (.*)$',section[1],re.M)
 if not bullet or d['policy_quote'] not in bullet[1]:raise Reject('judge_quote_wrong_rule_or_label')
 return d
