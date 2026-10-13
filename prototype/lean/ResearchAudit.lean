/- Inspect selected compiled propositions, without running project elaborators.
   Kernel replay is performed separately by Lean's bundled leanchecker.
   Statements and axioms are evidence, not an automatic interpretation of prose.
   No project-specific theorem, category encoding or research host is required.
-/
import Lean

open Lean

private def origin? (env : Environment) (name : Name) : Option Name := do
  let index ← env.getModuleIdxFor? name
  return env.header.moduleNames[index.toNat]!

-- Names alone are not premises: a prelude module can redeclare propext.
-- Compare the actual declaration and its loaded origin to this toolchain's
-- standard library, without a version lock or copying its axiom formulas.
private def builtinAxiom (reference env : Environment) (builtin : SearchPath)
    (name : Name) : IO Bool := do
  let some (.axiomInfo expected) := reference.find? name | return false
  let some (.axiomInfo actual) := env.find? name | return false
  if actual != expected then return false
  let some module := origin? reference name | return false
  if origin? env name != some module then return false
  let some official ← builtin.findWithExt "olean" module | return false
  return (← IO.FS.realPath (← findOLean module)) == (← IO.FS.realPath official)

private def inspect (reference : Environment) (builtin : SearchPath)
    (names : List String) : MetaM Json := do
  let mut rows := #[]
  let env ← getEnv
  for text in names do
    let name := text.toName
    let some info := env.find? name
      | throwError "Selected declaration not found: {name}"
    let proposition ← Meta.isProp info.type
    let axioms ← collectAxioms name
    let mut premises := #[]
    for axiomName in axioms do
      let some axiomInfo := env.find? axiomName
        | throwError "Axiom declaration not found: {axiomName}"
      let recognized := #[`propext, `Classical.choice, `Quot.sound, `sorryAx].contains axiomName
      let fromBuiltin ← if recognized then builtinAxiom reference env builtin axiomName else pure false
      let axiomStatement ← Meta.ppExpr axiomInfo.type
      premises := premises.push <| Json.mkObj [
        ("name", toJson axiomName.toString),
        ("statement", toJson axiomStatement.pretty),
        ("type_expression", toJson (repr axiomInfo.type).pretty),
        ("module", toJson ((origin? env axiomName).map Name.toString)),
        ("standard", toJson (fromBuiltin && axiomName != `sorryAx)),
        ("admission", toJson (fromBuiltin && axiomName == `sorryAx))]
    let statement ← Meta.ppExpr info.type
    rows := rows.push <| Json.mkObj [
      ("name", toJson text),
      ("is_proposition", toJson proposition),
      ("is_unsafe", toJson info.isUnsafe),
      ("is_partial", toJson info.isPartial),
      ("statement", toJson statement.pretty),
      ("type_expression", toJson (repr info.type).pretty),
      ("axioms", Json.arr premises)]
  return Json.arr rows

unsafe def main (args : List String) : IO UInt32 := do
  let module :: names := args
    | throw <| IO.userError "Expected a module and selected theorem names."
  if names.isEmpty then
    throw <| IO.userError "Select at least one theorem."
  let sysroot ← findSysroot
  let builtin ← getBuiltinSearchPath sysroot
  let options := ({} : Options).setBool `pp.fullNames true
      |>.setBool `pp.universes true |>.setBool `pp.notation false
  -- Reference imports use only the installed standard library. The candidate
  -- keeps its own environment, including legitimate nonstandard prelude proofs.
  -- Neither import enables project initializers or axiom-extension caches.
  searchPathRef.set builtin
  withImportModules #[{ module := `Init }] options fun reference => do
    initSearchPath sysroot
    withImportModules #[{ module := module.toName }] options fun env => do
      let (result, _) ← (inspect reference builtin names).run' |>.toIO
        { fileName := "<selected-proof-inspection>", fileMap := default, options }
        { env }
      IO.println result.compress
      return 0
