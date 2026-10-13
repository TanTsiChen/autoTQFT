/- Inspect selected compiled propositions, without running project elaborators.
   Kernel replay is performed separately by Lean's bundled leanchecker.
   Statements and axioms are evidence, not an automatic interpretation of prose.
   No project-specific theorem, category encoding or research host is required.
-/
import Lean

open Lean

private def inspect (names : List String) : MetaM Json := do
  let mut rows := #[]
  for text in names do
    let name := text.toName
    let some info := (← getEnv).find? name
      | throwError "Selected declaration not found: {name}"
    let proposition ← Meta.isProp info.type
    let axioms ← collectAxioms name
    let statement ← Meta.ppExpr info.type
    rows := rows.push <| Json.mkObj [
      ("name", toJson text),
      ("is_proposition", toJson proposition),
      ("statement", toJson statement.pretty),
      ("type_expression", toJson (repr info.type).pretty),
      ("axioms", toJson (axioms.map Name.toString))]
  return Json.arr rows

unsafe def main (args : List String) : IO UInt32 := do
  let module :: names := args
    | throw <| IO.userError "Expected a module and selected theorem names."
  if names.isEmpty then
    throw <| IO.userError "Select at least one theorem."
  initSearchPath (← findSysroot)
  let options := ({} : Options).setBool `pp.fullNames true
      |>.setBool `pp.universes true |>.setBool `pp.notation false
  -- Import mathematical declarations without enabling project initializers.
  withImportModules #[{ module := module.toName }] options fun env => do
    let (result, _) ← (inspect names).run' |>.toIO
      { fileName := "<selected-proof-inspection>", fileMap := default, options }
      { env }
    IO.println result.compress
    return 0
