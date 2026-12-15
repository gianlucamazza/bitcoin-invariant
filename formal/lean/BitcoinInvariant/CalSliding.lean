import BitcoinInvariant.Schedule
-- Contributed by the independent Lean correspondence review.
open BitcoinInvariant

/-- Reviewer's generalization of C-cal: for lock-only schemes, a calendar-period bound is
    *equivalent* to the same bound on every sliding window of length D. -/
theorem calendar_implies_sliding (F : Scheme) (D B : Nat) (hD : 1 ≤ D)
    (safe : ∀ G h, F G → Admissible G h → ∀ k, windowSum G h (k * D) (k * D + D) ≤ B)
    (G : Dag) (h : Nat → Nat) (hF : F G) (hadm : Admissible G h) (x : Nat) :
    windowSum G h x (x + D) ≤ B := by
  have hxk : x ≤ x * D := by
    have := Nat.mul_le_mul_left x hD; simpa using this
  have hadm' := S2_shift_preserves G h (x * D - x) hadm
  have e := windowSum_shift G h x (x + D) (x * D - x)
  have hs := safe G _ hF hadm' x
  rw [show x + (x * D - x) = x * D by omega,
      show x + D + (x * D - x) = x * D + D by omega] at e
  omega
