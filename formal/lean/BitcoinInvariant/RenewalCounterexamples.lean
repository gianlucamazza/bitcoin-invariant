/-
  Mechanized counterexamples: each hypothesis of T7 that is dropped breaks the bound.
  * `ceil_breaks_T7`: rounding refill *up* (claim rule not sound), with reset stamping.
  * `inherit_breaks_T7`: exact (sound) claims, but outputs inherit the oldest input age.
-/
import BitcoinInvariant.Renewal

namespace BitcoinInvariant

/-- Root: 1 sat capacity (`den = 2` units), rate ½ sat per block. -/
def cRoot : Bucket := ⟨100, 2, 1, 2, 0, 0⟩
def cB1 : Bucket := ⟨99, 0, 1, 2, 0, 0⟩
def cB2 : Bucket := ⟨98, 0, 1, 2, 1, 0⟩

def ceilStep1 : Step ceilClaim .reset 2 0 [cRoot] [cB1] 0 1 where
  ins := [cRoot]; outs := [cB1]; rest := []; g := fun _ => 0
  hL := by simp
  hL' := by simp
  hdom := by decide
  hage := by decide
  hrate := by decide
  hcap := by decide
  hvalue := by decide
  hout := by intro o ho; simp at ho; subst ho; exact ⟨by decide, rfl⟩
  hspend := by decide

def ceilStep2 : Step ceilClaim .reset 2 0 [cB1] [cB2] 1 1 where
  ins := [cB1]; outs := [cB2]; rest := []; g := fun _ => 1
  hL := by simp
  hL' := by simp
  hdom := by decide
  hage := by decide
  hrate := by decide
  hcap := by decide
  hvalue := by decide
  hout := by intro o ho; simp at ho; subst ho; exact ⟨by decide, rfl⟩
  hspend := by decide

theorem ceil_exec : Exec ceilClaim .reset 2 [cRoot] 0 [(0, 1, 0), (1, 1, 0)] :=
  .cons _ _ _ _ _ _ _ (Nat.le_refl 0) ceilStep1
    (.cons _ _ _ _ _ _ _ (by decide) ceilStep2 (.nil _ _))

/-- Ceil rounding: 2 sat withdrawn over heights [0, 1] although `den·W ≤ cap + rate·1 = 3`
    units (1.5 sat) is the T7 bound. -/
theorem ceil_breaks_T7 :
    ¬ (2 * win 0 0 1 [(0, 1, 0), (1, 1, 0)] ≤ cRoot.cap + cRoot.rate * (1 - 0)) := by decide

theorem ceil_not_sound : ¬ SoundClaim ceilClaim := by
  intro h
  have := h 2 cB1 1
  revert this; decide

/-- Root for the merge-age counterexample: cap 2 sat, rate 1 sat/block, `den = 1`. -/
def iRoot : Bucket := ⟨100, 2, 1, 2, 0, 0⟩
def iB1 : Bucket := ⟨98, 0, 1, 2, 0, 0⟩
def iB2 : Bucket := ⟨96, 0, 1, 2, 0, 0⟩

def inhStep1 : Step exactClaim .inheritOldest 1 0 [iRoot] [iB1] 5 2 where
  ins := [iRoot]; outs := [iB1]; rest := []; g := fun _ => 5
  hL := by simp
  hL' := by simp
  hdom := by decide
  hage := by decide
  hrate := by decide
  hcap := by decide
  hvalue := by decide
  hout := by intro o ho; simp at ho; subst ho; exact ⟨by decide, rfl⟩
  hspend := by decide

def inhStep2 : Step exactClaim .inheritOldest 1 0 [iB1] [iB2] 5 2 where
  ins := [iB1]; outs := [iB2]; rest := []; g := fun _ => 5
  hL := by simp
  hL' := by simp
  hdom := by decide
  hage := by decide
  hrate := by decide
  hcap := by decide
  hvalue := by decide
  hout := by intro o ho; simp at ho; subst ho; exact ⟨by decide, rfl⟩
  hspend := by decide

theorem inherit_exec : Exec exactClaim .inheritOldest 1 [iRoot] 0 [(5, 2, 0), (5, 2, 0)] :=
  .cons _ _ _ _ _ _ _ (by decide) inhStep1
    (.cons _ _ _ _ _ _ _ (Nat.le_refl 5) inhStep2 (.nil _ _))

/-- Inherit-oldest stamping: 4 sat in one block against the T7 bound `cap + rate·0 = 2`,
    although every claim is exact (sound). -/
theorem inherit_breaks_T7 :
    ¬ (1 * win 0 5 5 [(5, 2, 0), (5, 2, 0)] ≤ iRoot.cap + iRoot.rate * (5 - 5)) := by decide

end BitcoinInvariant
