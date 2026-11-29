from pathlib import Path
root=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w01-nested-substitution-metadata')
p=root/'src/prosiform/cli.py';s=p.read_text()
pairs=[
('    authored route from a trial stand-in.','    authored route from a trial stand-in. `scope` identifies document or run\n    reach; `declarations` retains the preset and pair of each equal contribution.'),
('''    A group pair matters where `grouped` is true; a substitution matters
    where a selected link names its key. `selection` owns the selected''','''    An entry group containing a run-scoped alternative supplies configuration
    independently of consumed links, including an empty no-override profile.
    A document-local group matters through layout where `grouped` is true,
    or a selected link naming a pair's key. `selection` owns the selected'''),
('''    them all. Only the entry-stub part of `substitution` redirects the
    selected link identities used by this relevance query.''','''    them all. The entry's captured layers redirect the selected identities
    queried for local relevance; `Substitution.redirect` owns lookup.'''),
('''    A stub's pair is marked as a stand-in and other pairs as routes.
    A stand-in takes precedence over an agreeing route. A different
    substitute for an existing key is returned with the earlier pair
    and left out of the mapping. `subst_identity` and `subst_reference`
    own reference resolution.''','''    `scope` selects declarations belonging to this layer. Equal contributions
    retain each declaration origin; a trial contribution marks the result as
    a stand-in. Incompatible substitutes return both contributions. The caller
    holds trial and configuration in distinct layers. `subst_identity` and
    `subst_reference` own lexical resolution.'''),
('One source as a run reads it: its settings holding the run\'s names.','Attach run names and whether this source owns the entry selection.'),
('The names a run selects stubs by: those its entry\'s title gives.','The names the entry selects its run configuration and trial presets by.'),
('''    `ChoiceScope` records.''','''    `ChoiceScope` records. `run_pairs` retains entry-layer declaration evidence
    independently of each document and copy's governing pairs.'''),
('''    A pair is in force for the links its declaring document writes, so
    one no reference of the run named substitutes nothing. A routing
    pair routes whatever the document is bundled for, so it is unused
    only where no link of its document names its key, a link outside
    the selection naming it as one inside does. The warning''','''    A run pair is unused where no selected reference in the bundle set used
    that layer's declared substitute. Document-local routing is unused where
    no link its document writes names its key, including links outside selected
    content. `Redirects.served` supplies layer-specific use. Equal contributions
    retain each declaration. The warning'''),
]
for before,after in pairs:
 assert before in s,before
 s=s.replace(before,after)
s=s.replace('remedy="name an identity the declaring document links, or drop the pair",','''remedy=(
                "name an identity the declaring document links, or drop the pair"
                if one.scope == "document" else
                "reference the setting in selected content, or drop the pair"
            ),''')
p.write_text(s)
p=root/'src/prosiform/closure.py';s=p.read_text()
for before,after in [
('    `declared` holds that pair\'s substitute identity.','    `declared` holds that pair\'s substitute identity and `layer` identifies\n    document routing, entry configuration or trial use.'),
('A pair and its declared target identify one record. Its first','A layer, pair and declared target identify one record. Its first'),
('Whether a reference used this pair with its declared substitute.','Whether a reference used this layer\'s pair and declared substitute.'),
('run\'s entry and `stubs` its pairs. `composed` selects a copy;','run\'s entry, `stubs` its trial pairs and `configuration` its configuration\n    pairs. `composed` selects a copy;')]:
 assert before in s,before
 s=s.replace(before,after)
p.write_text(s)
p=root/'docs/selection.md';s=p.read_text().replace("A document's group is written once, so its links resolve through the `subst` pairs", "A document's group is written once, so its links resolve through the writer-local `subst` pairs");p.write_text(s)
