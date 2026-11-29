from pathlib import Path
root=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w01-nested-substitution-metadata')
p=root/'src/prosiform/cli.py'
s=p.read_text()
s=s.replace('{SUBST}[{at}]','{SUBST}.pairs[{at}]').replace('{SUBST}[{keys[key]}]','{SUBST}.pairs[{keys[key]}]')
s=s.replace('substitutes: dict[tuple[str, str | None], tuple[str, Subst]] = {}','substitutes: dict[tuple[str, str, tuple[str, str | None]], tuple[str, Subst]] = {}')
s=s.replace('substitutes.setdefault(key, (preset.name, pair))','substitutes.setdefault(\n                (preset.subst_scope, "trial" if preset.stub is not None else "route", key),\n                (preset.name, pair),\n            )')
s=s.replace('    routing: bool = False\n','    routing: bool = False\n    scope: str = "document"\n    declarations: tuple[tuple[str, Subst], ...] = ()\n')
s=s.replace('    if grouped and any(one.membership is not None for one in alternatives):','    if path == substitution.entry and any(\n        one.subst_scope == "run" and one.substs for one in alternatives\n    ):\n        return True\n    if grouped and any(one.membership is not None for one in alternatives):')
s=s.replace('entry_map = Substitution(entry=substitution.entry, stubs=substitution.stubs)','entry_map = Substitution(\n        entry=substitution.entry, stubs=substitution.stubs,\n        configuration=substitution.configuration,\n    )')
s=s.replace('    path: str,\n) -> tuple[Governed, Governed] | None:', '    path: str,\n    scope: str = "document",\n) -> tuple[Governed, Governed] | None:')
s=s.replace('    for pair in preset.substs:\n        one = Governed(', '    if preset.subst_scope != scope:\n        return None\n    for pair in preset.substs:\n        one = Governed(')
s=s.replace('            preset.stub is None,\n        )\n        key = subst_identity(pair.original, path)','            preset.stub is None,\n            scope,\n            ((preset.name, pair),),\n        )\n        key = subst_identity(pair.original, path)')
s=s.replace('        if first.routing and not one.routing:\n            above[key] = one','        declarations = first.declarations + (\n            () if (preset.name, pair) in first.declarations else one.declarations\n        )\n        above[key] = replace(\n            one if first.routing and not one.routing else first,\n            declarations=declarations,\n        )')
a=s.index('def entry_stubs('); b=s.index('\n\n@dataclass(frozen=True)\nclass ChoiceContext:',a)
s=s[:a]+'''def entry_pairs(
    entry: Reference, conversion: Conversion, trial: bool
) -> dict[tuple[str, str | None], Governed]:
    """Capture one selected entry layer through `layer` and its conflict checks.

    Trial stubs and run configuration are distinct layers. `run_names` owns
    selectable names; `subst_identity` and `subst_reference` own resolution.
    """
    pairs: dict[tuple[str, str | None], Governed] = {}
    for preset in conversion.presets:
        if (
            preset.subst_scope == "run"
            and (preset.stub is not None) == trial
            and preset.name.strip().casefold() in run_names(entry)
        ):
            clash = layer(pairs, preset, entry.path, "run")
            if clash is not None:
                raise disagreeing(*clash, entry.path, entry)
    return pairs


def staked(
    substitution: Substitution, entry: Reference, read: Mapping[str, Source]
) -> Substitution:
    """Bind the selected entry's trial and configuration maps once per run.

    An inherited mapping stays fixed across child builds. Entry selection
    resolves before the caller retains the captured mapping.
    """
    if substitution.entry is not None:
        return substitution
    conversion = read[entry.path].conversion
    return substitution.stubbed(
        entry.path,
        {key: one.substitute for key, one in entry_pairs(entry, conversion, True).items()},
        {key: one.substitute for key, one in entry_pairs(entry, conversion, False).items()},
    )


def stub_off_entry(one: Reference, conversion: Conversion) -> None:
    """Refuse explicit off-entry activation of a trial or run preset.

    Inactive declarations are permitted. Selection is checked on every
    reference, including references whose source has already been captured.
    The diagnostic locates the selecting reference and the declaration.
    """
    for preset in matching_presets(conversion, one.tags):
        if preset.stub is None and preset.subst_scope != "run":
            continue
        location = preset.subst_location
        diagnostic = Diagnostic(
            ERROR,
            f"{one.path!r} selects {preset.name!r} off the run's entry",
            code=STUB_OFF_ENTRY if preset.stub is not None else INVALID_USAGE,
            reference=one.original,
            resolved=one.path,
            chain=one.chain or None,
            remedy="select the preset on the compilation entry",
            location=None if one.origin is None else located(one.origin),
            related=None if location is None else (
                RelatedLocation(location.file, location.line, location.column,
                                f"prosiform.{preset.name}.subst is declared here"),
            ),
        )
        raise Failure(INPUT_FAILURE if preset.stub is not None else USAGE_FAILURE, diagnostic)
''' + s[b:]
s=s.replace('    entry = substitution.entry or requested[0].path\n','    inherited_mapping = substitution.entry is not None\n    entry = substitution.entry or requested[0].path\n')
s=s.replace('        if one.path in read:\n            return','        if one.path in read:\n            if one.path != entry:\n                stub_off_entry(one, read[one.path].conversion)\n            return')
s=s.replace('source = stubbed(opened.source, run)','source = stubbed(opened.source, run if one.path == entry else frozenset())')
s=s.replace('                read[path] = stubbed(source, run)\n            entered_choices = True','                read[path] = stubbed(source, run if path == entry else frozenset())\n            if not inherited_mapping:\n                substitution = staked(\n                    replace(substitution, entry=None, stubs={}, configuration={}),\n                    requested[0], read,\n                )\n            entered_choices = True')
s=s.replace('            pairs = entry_stubs(later_entry, source.conversion)\n            later_map = Substitution().stubbed(\n                one.path, {key: held.substitute for key, held in pairs.items()}\n            )','            later_map = staked(Substitution(), later_entry, {one.path: source})')
s=s.replace('                yield path, key, pair','                for preset, declaration in pair.declarations or ((pair.preset, pair.pair),):\n                    yield path, key, replace(pair, preset=preset, pair=declaration)')
s=s.replace('    choices: tuple[ChoiceScope, ...] = ()\n\n    def in_force','    choices: tuple[ChoiceScope, ...] = ()\n    run_pairs: Mapping[tuple[str, str | None], tuple[Governed, ...]] = field(default_factory=dict)\n\n    def in_force')
s=s.replace('        held = [\n            *(((path, 0, ()), pairs)', '        if self.substitution.entry is not None:\n            for key, pairs in self.run_pairs.items():\n                for pair in pairs:\n                    for preset, declaration in pair.declarations:\n                        yield self.substitution.entry, key, replace(\n                            pair, preset=preset, pair=declaration\n                        )\n        held = [\n            *(((path, 0, ()), pairs)')
s=s.replace('        choices,\n    )\n\n\ndef linked(','''        choices,
        {
            key: tuple(one[key] for one in layers if key in one)
            for layers in [[
                entry_pairs(requested[0], read[requested[0].path].conversion, True),
                entry_pairs(requested[0], read[requested[0].path].conversion, False),
            ]] if requested[0].path == substitution.entry
            for key in dict.fromkeys(key for one in layers for key in one)
        },
    )


def linked(''')
s=s.replace('            names(written[path], key)\n            if one.routing','            names(written.get(path, frozenset()), key)\n            if one.routing and one.scope == "document"')
s=s.replace('                if one.routing\n                else "no reference the run resolved where it is in force"','                if one.routing and one.scope == "document"\n                else "no reference the run resolved where it is in force"')
s=s.replace('`stub_off_entry` checks declarations','`stub_off_entry` checks explicit activation')
p.write_text(s)
