/-
  Bitcoin Invariant — Lean 4 drafts for cycle-2 temporal results.

  STATUS: NOT MACHINE-CHECKED. No Lean toolchain was available in the cycle-2 environment
  (installing `elan` was blocked pending the project owner's approval). These files use only
  core Lean 4 (no Mathlib) and the `omega` decision procedure, so that they can be checked with
  `lean formal/lean/Temporal.lean` once a toolchain is installed. Until then they are
  *statements with proof attempts*, not evidence.
-/

namespace BitcoinInvariant

/-- A list of withdrawal heights is `D`-spaced if each successive pair is at least `D` apart.
    This is what BIP 68 (relative lock `D` on the unique successor) enforces for a serialized
    lineage. -/
def Spaced (D : Nat) : List Nat → Prop
  | [] => True
  | [_] => True
  | a :: b :: rest => a + D ≤ b ∧ Spaced D (b :: rest)

/-- Two distinct withdrawals of a spaced chain cannot share a window of `D` consecutive heights. -/
theorem pair_not_in_window (D x t₁ t₂ : Nat) (hD : 1 ≤ D) (hgap : t₁ + D ≤ t₂)
    (h₁ : x ≤ t₁) (h₂ : t₂ + 1 ≤ x + D) : False := by
  omega

/-- Every element after the head of a spaced list is at least `head + D`. -/
theorem spaced_head_le (D a : Nat) : ∀ (l : List Nat), Spaced D (a :: l) → ∀ b ∈ l, a + D ≤ b
  | [], _, b, hb => by simp at hb
  | c :: rest, h, b, hb => by
    have hac : a + D ≤ c := h.1
    have hrest : Spaced D (c :: rest) := h.2
    cases hb with
    | head => exact hac
    | tail _ hb' =>
      have := spaced_head_le D c rest hrest b hb'
      omega

/-- Number of withdrawals of a list falling in the window `[x, x + D)`. -/
def inWindow (D x : Nat) (l : List Nat) : Nat :=
  (l.filter (fun t => decide (x ≤ t ∧ t < x + D))).length

/-- Theorem T8 (count form): a `D`-spaced chain has at most one withdrawal per `D`-window.
    With each withdrawal `≤ B`, the window total is `≤ B`. -/
theorem t8_window (D x : Nat) (hD : 1 ≤ D) : ∀ (l : List Nat), Spaced D l → inWindow D x l ≤ 1
  | [], _ => by simp [inWindow]
  | a :: rest, h => by
    have hrest : Spaced D rest := by
      cases rest with
      | nil => trivial
      | cons b r => exact h.2
    by_cases ha : x ≤ a ∧ a < x + D
    · -- `a` is in the window, so no later element is
      have hnone : inWindow D x rest = 0 := by
        unfold inWindow
        rw [List.length_eq_zero_iff, List.filter_eq_nil_iff]
        intro b hb hbw
        have := spaced_head_le D a rest h b hb
        simp at hbw
        omega
      simp [inWindow, List.filter, ha] at *
      omega
    · have := t8_window D x hD rest hrest
      simp [inWindow, List.filter, ha] at *
      exact this

/-- T7 potential step for one input and one output (the general-arity version is the Z3 family
    plus the pen-and-paper proof in `renewal-capacity.md`). `min` caps are explicit. -/
theorem t7_step_1x1 (a r c h t g ao ro co den w : Nat)
    (hg : g ≤ t - h) (hht : h ≤ t) (hr : ro ≤ r) (hc : co ≤ c) (hao : ao ≤ co)
    (hspend : ao + den * w ≤ min c (a + r * g)) :
    min co ao + den * w ≤ min c (a + r * (t - h)) := by
  have hmono : r * g ≤ r * (t - h) := Nat.mul_le_mul_left r hg
  have : min co ao = ao := Nat.min_eq_right hao
  rw [this]
  have hmin : min c (a + r * g) ≤ min c (a + r * (t - h)) := by
    apply Nat.min_le_min_left -- may need `Nat.min_le_min` depending on core version
    omega
  omega

end BitcoinInvariant
