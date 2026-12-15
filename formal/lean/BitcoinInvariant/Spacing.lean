/-
  T8: relative withdrawal spacing for a serialized budget lineage.

  The lineage is a chain: transaction `i ≥ 1` spends the unique state output of `i-1`
  (enforced by a covenant or presigned chain — an assumption about the *policy*, not proved
  here). The spacing constraint is stated over an abstract clock `c`, instantiated by
  * block heights (BIP 68 height-based locks, via `Admissible`), and
  * median-time-past values (BIP 68 time-based locks, via `MtpAdmissible`).
-/
import BitcoinInvariant.Schedule

namespace BitcoinInvariant

/-- Generic window sum over an abstract clock `c` (same as `windowSum` with `h := c`). -/
def clockWindow (wd : Nat → Nat) (n : Nat) (c : Nat → Nat) (a b : Nat) : Nat :=
  sumBy wd ((List.range n).filter (fun i => a ≤ c i && c i < b))

/-- Successive lineage transactions are at least `D` clock units apart. -/
def Spaced (n : Nat) (c : Nat → Nat) (D : Nat) : Prop :=
  ∀ i, 0 < i → i < n → c (i - 1) + D ≤ c i

theorem spaced_pairwise (n : Nat) (c : Nat → Nat) (D : Nat) (hs : Spaced n c D) :
    ∀ j, j < n → ∀ i, i < j → c i + D ≤ c j := by
  intro j
  induction j with
  | zero => intro _ i hi; omega
  | succ m ih =>
    intro hm i hi
    have hstep := hs (m + 1) (by omega) hm
    simp only [Nat.add_sub_cancel] at hstep
    by_cases him : i = m
    · subst him; exact hstep
    · have := ih (by omega) i (by omega)
      omega

theorem filter_window_nil (wd c : Nat → Nat) (x D m : Nat)
    (h : ∀ i, i < m → c i < x) :
    (List.range m).filter (fun i => x ≤ c i && c i < x + D) = [] := by
  rw [List.filter_eq_nil_iff]
  intro i hi
  have := h i (List.mem_range.1 hi)
  simp; omega

/-- **T8 (abstract clock).** If successive withdrawals are spaced by `D ≥ 1` and each withdraws
    at most `B`, every window of `D` consecutive clock values contains at most `B`. Holds for
    every finite lineage length `n`, hence for every finite prefix of an unbounded lineage. -/
theorem T8_clock (n : Nat) (wd c : Nat → Nat) (D B x : Nat) (hD : 1 ≤ D)
    (hs : Spaced n c D) (hB : ∀ i, i < n → wd i ≤ B) :
    clockWindow wd n c x (x + D) ≤ B := by
  have hp := spaced_pairwise n c D hs
  -- induction on the prefix length m ≤ n
  have main : ∀ m, m ≤ n → clockWindow wd m c x (x + D) ≤ B := by
    intro m
    induction m with
    | zero => intro _; simp [clockWindow]
    | succ m ih =>
      intro hm
      unfold clockWindow at ih ⊢
      rw [List.range_succ, List.filter_append, sumBy_append]
      by_cases hin : x ≤ c m ∧ c m < x + D
      · have hnone : (List.range m).filter (fun i => x ≤ c i && c i < x + D) = [] := by
          apply filter_window_nil wd c x D m
          intro i hi
          have := hp m (by omega) i hi
          omega
        rw [hnone]
        have : ([m].filter (fun i => x ≤ c i && c i < x + D)) = [m] := by
          simp [hin.1, hin.2]
        rw [this]; simp; exact hB m (by omega)
      · have : ([m].filter (fun i => x ≤ c i && c i < x + D)) = [] := by
          simp; omega
        rw [this]; simp; exact ih (by omega)
  exact main n (Nat.le_refl n)

/-- A lineage DAG: transaction `i ≥ 1` has the single parent `i - 1` and a relative height lock
    of at least `D` on that edge. -/
def Lineage (G : Dag) (D : Nat) : Prop :=
  ∀ i, 0 < i → i < G.n → G.parents i = [i - 1] ∧ D ≤ G.rel (i - 1) i

/-- **T8 (block heights).** For every admissible schedule of a lineage with relative height
    locks `≥ D ≥ 1` and per-transaction withdrawals `≤ B`, every window of `D` consecutive
    heights contains withdrawals totalling at most `B` — regardless of idle time. -/
theorem T8_heights (G : Dag) (h : Nat → Nat) (D B x : Nat) (hD : 1 ≤ D)
    (hL : Lineage G D) (hadm : Admissible G h) (hB : ∀ i, i < G.n → G.wd i ≤ B) :
    windowSum G h x (x + D) ≤ B := by
  have hs : Spaced G.n h D := by
    intro i hi0 hin
    obtain ⟨hpar, hrel⟩ := hL i hi0 hin
    have := ((hadm i hin).2 (i - 1) (by rw [hpar]; simp)).2
    omega
  exact T8_clock G.n G.wd h D B x hD hs hB

/-- Calendar *safety* bound from T8: every calendar period of length `D` is a `D`-window, so
    `≤ B` per period holds. (Exact reset semantics are excluded separately by `C_cal`.) -/
theorem T8_calendar_safety (G : Dag) (h : Nat → Nat) (D B : Nat) (hD : 1 ≤ D)
    (hL : Lineage G D) (hadm : Admissible G h) (hB : ∀ i, i < G.n → G.wd i ≤ B) (k : Nat) :
    windowSum G h (k * D) (k * D + D) ≤ B :=
  T8_heights G h D B (k * D) hD hL hadm hB

/-! ### Time-based relative locks (BIP 68 bit 22) and median-time-past

  `mtpBefore H` is the median-time-past of the block preceding height `H`. BIP 68 compares
  `mtpBefore (h child)` with `mtpBefore (h coin) + 512·k`. No monotonicity or wall-clock
  relation of MTP is assumed; consequently the bound below is in MTP units, not wall-clock.
-/

def MtpLineageAdmissible (n : Nat) (h : Nat → Nat) (mtpBefore : Nat → Nat) (T : Nat) : Prop :=
  ∀ i, 0 < i → i < n → mtpBefore (h (i - 1)) + T ≤ mtpBefore (h i)

/-- **T8 (median-time-past).** With time-based relative locks of at least `T ≥ 1` seconds on
    each lineage edge, every MTP interval `[x, x + T)` (measured on the MTP preceding each
    withdrawal's block) contains withdrawals totalling at most `B`. -/
theorem T8_mtp (n : Nat) (wd h mtpBefore : Nat → Nat) (T B x : Nat) (hT : 1 ≤ T)
    (hadm : MtpLineageAdmissible n h mtpBefore T) (hB : ∀ i, i < n → wd i ≤ B) :
    clockWindow wd n (fun i => mtpBefore (h i)) x (x + T) ≤ B :=
  T8_clock n wd (fun i => mtpBefore (h i)) T B x hT hadm hB

/-- Sanity: the window bound is tight — a lineage can withdraw exactly `B` in a `D`-window. -/
example : clockWindow (fun _ => 5) 1 (fun _ => 0) 0 3 = 5 := by decide

end BitcoinInvariant
