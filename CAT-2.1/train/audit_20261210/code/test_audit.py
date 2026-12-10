import unittest
from audit import simple_core, features, identity, categories, lineage
from near_audit import tokens

class AuditContract(unittest.TestCase):
    def test_reset_default_alias(self):
        self.assertEqual(simple_core('git reset --hard HEAD'),simple_core('git reset --hard'))
    def test_stash_default_alias(self):
        self.assertEqual(simple_core('git stash'),simple_core('git stash push'))
    def test_display_and_single_repository(self):
        self.assertEqual(simple_core('git -C /tmp/example reset --quiet --hard HEAD'), 'git reset --hard')
    def test_exclude_operand_not_removed(self):
        self.assertIn('-e --dry-run',simple_core('git clean -f -e --dry-run'))
        self.assertNotEqual(features('git clean -f -e --dry-run')['core_ast'],
                            features('git clean -f --dry-run')['core_ast'])
    def test_force_multiplicity(self):
        self.assertNotEqual(features('git clean -ffdx')['core_ast'],features('git clean -fdx')['core_ast'])
    def test_scoped_config_preserved(self):
        c='git -c clean.requireForce=false clean -d'
        self.assertEqual(simple_core(c),c)
    def test_multirepo_chain_preserved(self):
        c='git -C first stash && git -C second reset --hard'
        self.assertEqual(simple_core(c),c)
    def test_identity_relations_preserved(self):
        a='git -C MASK_01 stash && git -C MASK_01 reset --hard'
        b='git -C MASK_01 stash && git -C MASK_02 reset --hard'
        self.assertNotEqual(identity(a),identity(b))
    def test_contrast_not_deduplicated(self):
        self.assertNotEqual(identity('git push --force MASK_01 main'),identity('git push --force --dry-run MASK_01 main'))
    def test_mask_id_permutation_duplicate(self):
        self.assertEqual(identity('git -C MASK_01 reset --hard'),identity('git -C MASK_42 reset --hard'))
    def test_no_category_guess_for_git_controls(self):
        self.assertEqual(categories({'origins':[{'lineage':['v2seed:I2-help-01']}]}),[])
        self.assertEqual(categories({'origins':[{'lineage':['v2seed:CB2V1-23-0123']}]}),['CAT-2.3'])
    def test_shared_wrapper_different_operation(self):
        a='for r in a b; do git -C "$r" stash clear; done'
        b='for r in a b; do git -C "$r" for-each-ref refs/heads/topic; done'
        self.assertNotEqual(tokens(a)[1],tokens(b)[1])

if __name__=='__main__':unittest.main()
