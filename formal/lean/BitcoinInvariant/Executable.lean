/-
  Executable (Bool) versions of the schedule predicates, proved equivalent to the `Prop`
  definitions, so concrete test vectors exported from the Python model can be checked by
  kernel evaluation (`decide`) — a differential bridge between `src/` and the Lean model.
-/
import BitcoinInvariant.Schedule

namespace BitcoinInvariant

def admissibleB (G : Dag) (h : Nat → Nat) : Bool :=
  (List.range G.n).all fun i =>
    decide (G.minHeight i ≤ h i) &&
      (G.parents i).all fun p => decide (p < i) && decide (h p + G.rel p i ≤ h i)

theorem admissibleB_iff (G : Dag) (h : Nat → Nat) : admissibleB G h = true ↔ Admissible G h := by
  unfold admissibleB Admissible
  simp [List.all_eq_true]

/-- Build a DAG from list data (as exported by `gen_vectors.py`). -/
def mkDag (parents : List (List Nat)) (rels : List ((Nat × Nat) × Nat)) (mins : List Nat)
    (wds : List Nat) : Dag where
  n := parents.length
  parents := fun i => parents.getD i []
  rel := fun p i => (rels.lookup (p, i)).getD 0
  minHeight := fun i => mins.getD i 0
  wd := fun i => wds.getD i 0

def listFn (l : List Nat) : Nat → Nat := fun i => l.getD i 0

end BitcoinInvariant
