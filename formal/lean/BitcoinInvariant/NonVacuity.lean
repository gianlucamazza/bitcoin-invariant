import BitcoinInvariant.Executable
import BitcoinInvariant.Spacing
import BitcoinInvariant.Renewal
import BitcoinInvariant.RenewalCounterexamples
import BitcoinInvariant.Escrow
-- Contributed by the independent Lean correspondence review (research/reviews/lean-correspondence-review.md).
open BitcoinInvariant

/-! Reviewer's non-vacuity witnesses. Each section constructs a non-trivial instance that
    satisfies all hypotheses of a main theorem and applies the theorem to it. -/

namespace BitcoinInvariant.Review

/-! ## T6a: two-tx absolute-only DAG with an edge (rel = 0), non-trivial minHeights -/
def G6 : Dag := mkDag [[], [0]] [((0, 1), 0)] [5, 3] [4, 4]
def h6 : Nat → Nat := listFn [5, 7]

theorem G6_adm : Admissible G6 h6 := (admissibleB_iff _ _).1 (by decide)
theorem G6_abs : AbsoluteOnly G6 := by
  intro i hi p hp
  have : i = 0 ∨ i = 1 := by simp [G6, mkDag] at hi; omega
  rcases this with rfl | rfl <;> simp [G6, mkDag] at hp ⊢ <;> subst hp <;> rfl

theorem G6_le : ∀ i, i < G6.n → h6 i ≤ 7 := by
  intro i hi
  have : i = 0 ∨ i = 1 := by simp [G6, mkDag] at hi; omega
  rcases this with rfl | rfl <;> decide

example : Admissible G6 (fun _ => 7) := T6a_logical G6 h6 7 G6_adm G6_abs G6_le
example := T6a_packing G6 h6 7 1 (by decide) G6_adm G6_abs G6_le
-- the compressed schedule really puts 8 sat in one height
example : windowSum G6 (fun _ => 7) 7 8 = 8 := by decide
-- the original schedule did not
example : windowSum G6 h6 7 8 = 4 := by decide

/-! ## T8 heights: 3-tx lineage, D = 3, each withdraws B = 2; tight window -/
def G8 : Dag := mkDag [[], [0], [1]] [((0, 1), 3), ((1, 2), 3)] [0, 0, 0] [2, 2, 2]
def h8 : Nat → Nat := listFn [0, 3, 100]

theorem G8_lin : Lineage G8 3 := by
  intro i hi0 hi
  have : i = 1 ∨ i = 2 := by simp [G8, mkDag] at hi; omega
  rcases this with rfl | rfl <;> decide
theorem G8_adm : Admissible G8 h8 := (admissibleB_iff _ _).1 (by decide)

example (x : Nat) : windowSum G8 h8 x (x + 3) ≤ 2 :=
  T8_heights G8 h8 3 2 x (by decide) G8_lin G8_adm
    (by intro i hi; have : i = 0 ∨ i = 1 ∨ i = 2 := by simp [G8, mkDag] at hi; omega
        rcases this with rfl | rfl | rfl <;> decide)
example : windowSum G8 h8 1 4 = 2 := by decide   -- tight: B reached
example : windowSum G8 h8 0 4 = 4 := by decide   -- a window of length D+1 can hold 2B

/-! ## T8 MTP: two-step lineage with an arbitrary (even non-monotone) MTP function -/
def mtp : Nat → Nat := fun H => if H = 10 then 1000 else if H = 20 then 1600 else 0
example (x : Nat) : clockWindow (fun _ => 7) 2 (fun i => mtp (listFn [10, 20] i)) x (x + 512) ≤ 7 :=
  T8_mtp 2 (fun _ => 7) (listFn [10, 20]) mtp 512 7 x (by decide)
    (by intro i h0 h1; have : i = 1 := by omega
        subst this; decide)
    (by intro _ _; exact Nat.le_refl _)

/-! ## C-cal: both sides are individually satisfiable.
    (i) a scheme that is safe: lineages with spacing D and wd ≤ B;
    (ii) a scheme (absolute-only, two independent txs) realizing B before and at kD. -/
def SafeScheme (D B : Nat) : Scheme := fun G => Lineage G D ∧ ∀ i, i < G.n → G.wd i ≤ B
theorem safe_holds (D B : Nat) (hD : 1 ≤ D) :
    ∀ G h, SafeScheme D B G → Admissible G h → ∀ k, windowSum G h (k * D) (k * D + D) ≤ B :=
  fun G h hF hadm k => T8_calendar_safety G h D B hD hF.1 hadm hF.2 k

def Gc : Dag := mkDag [[], []] [] [0, 0] [3, 3]
def hc : Nat → Nat := listFn [9, 10]      -- D = 5, k = 2: heights kD-1 = 9 and kD = 10
example : Admissible Gc hc := (admissibleB_iff _ _).1 (by decide)
example : 3 ≤ windowSum Gc hc (2 * 5 - 1) (2 * 5) := by decide
example : 3 ≤ windowSum Gc hc (2 * 5) (2 * 5 + 1) := by decide
-- and Gc is NOT in SafeScheme 5 3 (two roots ⇒ not a lineage), as C_cal predicts
example : ¬ SafeScheme 5 3 Gc := by
  intro ⟨hL, _⟩
  have := (hL 1 (by decide) (by decide)).1
  revert this; decide

/-! ## T7: 3-step execution, two domains, split, cross-domain interleaving, merge,
    two withdrawals, exact claims, reset stamping. -/
def rA : Bucket := ⟨100, 4, 2, 4, 0, 0⟩     -- domain 0: cap 4, rate 2, tokens 4
def rB : Bucket := ⟨50, 1, 1, 1, 0, 1⟩      -- domain 1
def a1 : Bucket := ⟨49, 1, 1, 2, 0, 0⟩      -- split halves of rA, created at 0
def b1 : Bucket := ⟨49, 0, 1, 1, 1, 1⟩      -- rB after withdrawal at t = 1
def m1 : Bucket := ⟨95, 0, 2, 4, 1, 0⟩      -- merge of a1,a1 at t = 1

-- step 1 (t=0, domain 0): split rA into a1,a1 and withdraw 2
def st1 : Step exactClaim .reset 1 0 [rA, rB] [a1, a1, rB] 0 2 where
  ins := [rA]; outs := [a1, a1]; rest := [rB]; g := fun _ => 0
  hL := by decide
  hL' := by decide
  hdom := by decide
  hage := by decide
  hrate := by decide
  hcap := by decide
  hvalue := by decide
  hout := by intro o ho; simp at ho; subst ho; exact ⟨by decide, rfl⟩
  hspend := by decide

-- step 2 (t=1, domain 1): interleaved other-domain withdrawal
def st2 : Step exactClaim .reset 1 1 [a1, a1, rB] [a1, a1, b1] 1 1 where
  ins := [rB]; outs := [b1]; rest := [a1, a1]; g := fun _ => 1
  hL := by decide
  hL' := by decide
  hdom := by decide
  hage := by decide
  hrate := by decide
  hcap := by decide
  hvalue := by decide
  hout := by intro o ho; simp at ho; subst ho; exact ⟨by decide, rfl⟩
  hspend := by decide

-- step 3 (t=1, domain 0, same height): merge a1,a1 (age 1 each) and withdraw 3
def st3 : Step exactClaim .reset 1 0 [a1, a1, b1] [m1, b1] 1 3 where
  ins := [a1, a1]; outs := [m1]; rest := [b1]; g := fun _ => 1
  hL := by decide
  hL' := by decide
  hdom := by decide
  hage := by decide
  hrate := by decide
  hcap := by decide
  hvalue := by decide
  hout := by intro o ho; simp at ho; subst ho; exact ⟨by decide, rfl⟩
  hspend := by decide

def tr7 : List (Nat × Nat × Nat) := [(0, 2, 0), (1, 1, 1), (1, 3, 0)]
theorem ex7 : Exec exactClaim .reset 1 [rA, rB] 0 tr7 :=
  .cons _ _ _ _ _ _ _ (Nat.le_refl 0) st1
    (.cons _ _ _ _ _ _ _ (by decide) st2
      (.cons _ _ _ _ _ _ _ (Nat.le_refl 1) st3 (.nil _ _)))

example (x y : Nat) (hx : 0 ≤ x) : 1 * win 0 x y tr7 ≤ 4 + 2 * (y - x) :=
  T7_window exact_sound 0 4 2 ex7 (by decide) (by decide) x y hx
example : win 0 0 1 tr7 = 5 := by decide   -- 5 ≤ 4 + 2·1 = 6: non-trivial use of the bound
example : win 0 1 1 tr7 = 3 := by decide   -- 3 ≤ 4 (window of one block)
-- step lemma on a merge step
example : pot 0 [m1, b1] 1 + (if (0:Nat) = 0 then 1 * 3 else 0) ≤ pot 0 [a1, a1, b1] 1 :=
  step_potential exact_sound 0 st3

/-! ## T8′: EExec with a split, then two withdrawals in the same block (D = 3). -/
def eR : Esc := ⟨10, 0, 0⟩
def eH : Esc := ⟨5, 1, 0⟩
def eW : Esc := ⟨5, 4, 0⟩
def es1 : EStep 3 0 [eR] [eH, eH] 1 0 :=
  { ins := [eR], outs := [eH, eH], rest := [], hL := by decide, hL' := by decide,
    hdom := by decide, hcreated := by decide, hcons := by decide,
    hout := by decide, hw := by decide, hmat := by decide }
def es2 : EStep 3 0 [eH, eH] [eW, eH] 4 5 :=
  { ins := [eH], outs := [eW], rest := [eH], hL := by decide, hL' := by decide,
    hdom := by decide, hcreated := by decide, hcons := by decide,
    hout := by decide, hw := by decide, hmat := by decide }
def es3 : EStep 3 0 [eW, eH] [eW, eW] 4 5 :=
  { ins := [eH], outs := [eW], rest := [eW], hL := by decide, hL' := by decide,
    hdom := by decide, hcreated := by decide, hcons := by decide,
    hout := by decide, hw := by decide, hmat := by decide }
def trE : List (Nat × Nat × Nat) := [(1, 0, 0), (4, 5, 0), (4, 5, 0)]
theorem exE : EExec 3 [eR] trE := .cons _ _ _ _ _ _ es1 (.cons _ _ _ _ _ _ es2 (.cons _ _ _ _ _ _ es3 (.nil _)))
example (x : Nat) : ewin 0 x 3 trE ≤ 10 := T8prime_root eR trE exE x
example : ewin 0 4 3 trE = 10 := by decide   -- tight

/-! ## Combined counterexample statements (stronger than the repo's separate lemmas) -/
example : ¬ (∀ s, Exec ceilClaim .reset 2 [cRoot] 0 s →
    ∀ x y, 2 * win 0 x y s ≤ cRoot.cap + cRoot.rate * (y - x)) :=
  fun h => ceil_breaks_T7 (h _ ceil_exec 0 1)
example : ¬ (∀ s, Exec exactClaim .inheritOldest 1 [iRoot] 0 s →
    ∀ x y, 1 * win 0 x y s ≤ iRoot.cap + iRoot.rate * (y - x)) :=
  fun h => inherit_breaks_T7 (h _ inherit_exec 5 5)

end BitcoinInvariant.Review
