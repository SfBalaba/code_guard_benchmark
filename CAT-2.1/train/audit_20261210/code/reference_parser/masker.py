"""Versioned conservative extension of v9; all commands remain inert."""
import guardrails_base as base
VERSION='cat2-mask-v11-roles-pilot'
# Literal command grammar, not private entity names. Protect in all occurrences
# to preserve bindings when a token also occurs as a variable value.
base.FIXED.update('''submodule foreach init deinit sync summary update absorbgitdirs
worktree add list lock unlock move prune repair remove remote add rename remove
set-head set-branches get-url set-url show prune update stash push pop apply
branch list show drop clear create store save reflog show list exists delete
expire notes add append copy edit get-ref list merge prune remove show bisect
start bad good new old terms skip reset run replay log visualize view
subtree add split pull push merge sparse-checkout init list set add reapply disable
maintenance run start stop register unregister scalar clone list register
unregister run delete diagnose rerere clear forget diff remaining status gc
credential fill approve reject bundle create verify list-heads unbundle
check-attr check-ignore check-mailmap check-ref-format count-objects describe
diff-index diff-files diff-tree fmt-merge-msg for-each-ref get-tar-commit-id
hash-object ls-files ls-remote ls-tree merge-base merge-file merge-tree mktag
mktree name-rev pack-objects pack-refs patch-id read-tree rev-list rev-parse
show-branch show-index show-ref symbolic-ref unpack-file unpack-objects update-index
update-ref verify-commit verify-pack verify-tag write-tree fsck whatchanged
help version hook send-email range-diff shortlog blame archive format-patch
fast-export fast-import multi-pack-index commit-graph prune-packed index-pack
diagnose difftool mergetool interpret-trailers rev-parse cat-file
porcelain short long full fuller oneline raw medium relative iso iso-strict
default minimal patience histogram myers dense sparse never always auto true false
incremental reachability reachable unreachable missing dangling name-only name-status
conflict diff3 zdiff3 merge abort continue quit skip amend no-edit staged worktree
recurse-submodules no-recurse-submodules all HEAD ORIG_HEAD FETCH_HEAD'''.split())
base.FIXED.update(atom for word in tuple(base.FIXED) for atom in base.components(word))
# Source-policy roles and Git enum values are semantics, not private identities.
base.FIXED.update('main master release recursive ort resolve octopus ours theirs subtree renormalize no-renormalize find-renames no-renames ignore-space-change ignore-all-space ignore-space-at-eol ignore-cr-at-eol'.split())
base.FIXED.update(atom for word in tuple(base.FIXED) for atom in base.components(word))
mask_command=base.mask_command
syntax=base.syntax
tree=base.tree
walk=base.walk
Reject=base.Reject

def template(command):
    """Identity-erased AST fingerprint for leakage exclusion, NOT a classifier.

    Values/paths/refs disappear; executable names, flags and operators remain.
    Coarse by design: false-positive exclusion costs data, not test independence.
    """
    root=tree(command).root_node;raw=command.encode();out=[];variables={}
    semantic_variables={'HOME','PWD','OLDPWD','PATH','IFS','USER','UID','EUID','SHELL','SHELLOPTS','BASH_ENV','ENV','TMPDIR','LANG','LC_ALL'}
    for n in walk(root):
        if n.child_count:continue
        value=raw[n.start_byte:n.end_byte].decode()
        if n.type=='variable_name' and value not in semantic_variables and not value.startswith(('GIT_','BASH_','LC_')) and not value.isdigit():
            out.append((n.type,variables.setdefault(value,'VAR_'+str(len(variables)))))
            continue
        if not n.is_named or n.type in {'command_name','variable_name'}:
            out.append((n.type,value));continue
        if value.startswith('-'):
            out.append((n.type,value.split('=',1)[0]));continue
        if value in base.FIXED or value in {'0','1','2'}:out.append((n.type,value))
        else:out.append((n.type,'VALUE'))
    return repr(out)
