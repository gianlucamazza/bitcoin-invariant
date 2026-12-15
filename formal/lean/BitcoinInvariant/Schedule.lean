/-
  Block-height schedules of transaction DAGs under Bitcoin lock rules.

  Model (see formal/lean/SPEC.md for the correspondence with the mathematics and BIPs):
  * Transactions are indexed `0 … n-1` in a topological order: every parent index is smaller
    than its child's index. Within one block, Bitcoin requires parents to precede children;
    the index order supplies that in-block order.
  * `minHeight i` is the smallest height at which `i`'s absolute lock (nLockTime/CLTV, height
    form) is satisfied. (IsFinalTx is `nLockTime < height`, so `minHeight = nLockTime + 1`.)
  * `rel p i` is the BIP 68 block-height relative lock on the edge `p → i`: the child is valid
    at height `h i` only if `h p + rel p i ≤ h i`. With `rel = 0` the child may share the block.
  * Time-based (MTP) locks are NOT part of this file; see `Spacing.lean`.
-/
import BitcoinInvariant.Basic

namespace BitcoinInvariant

structure Dag where
  n : Nat
  parents : Nat → List Nat
  rel : Nat → Nat → Nat
  minHeight : Nat → Nat
  /-- amount withdrawn from the budget by transaction `i` (0 if none) -/
  wd : Nat → Nat

/-- A height assignment is admissible if every absolute and relative lock holds and parents
    precede children in the topological index order. -/
def Admissible (G : Dag) (h : Nat → Nat) : Prop :=
  ∀ i, i < G.n → G.minHeight i ≤ h i ∧ ∀ p ∈ G.parents i, p < i ∧ h p + G.rel p i ≤ h i

/-- A set `S` of transactions is closed under children (contains all descendants of its
    members). Every subtree, and every union of subtrees, is such a set. -/
def ChildClosed (G : Dag) (S : Nat → Bool) : Prop :=
  ∀ i, i < G.n → ∀ p ∈ G.parents i, S p = true → S i = true

def delayOn (S : Nat → Bool) (h : Nat → Nat) (Δ : Nat) : Nat → Nat :=
  fun i => if S i then h i + Δ else h i

/-- **Lemma S1 (subtree delay).** Delaying a child-closed set of transactions by any `Δ`
    preserves admissibility. -/
theorem S1_delay_preserves (G : Dag) (h : Nat → Nat) (S : Nat → Bool) (Δ : Nat)
    (hadm : Admissible G h) (hS : ChildClosed G S) : Admissible G (delayOn S h Δ) := by
  intro i hi
  obtain ⟨habs, hpar⟩ := hadm i hi
  refine ⟨?_, ?_⟩
  · unfold delayOn; split <;> omega
  · intro p hp
    obtain ⟨hlt, hrel⟩ := hpar p hp
    refine ⟨hlt, ?_⟩
    unfold delayOn
    by_cases hSp : S p = true
    · have hSi := hS i hi p hp hSp
      simp [hSp, hSi]; omega
    · have hSp' : S p = false := by simpa using hSp
      cases hSi : S i <;> simp [hSi, hSp'] <;> omega

/-- **Lemma S2 (uniform shift).** -/
theorem S2_shift_preserves (G : Dag) (h : Nat → Nat) (Δ : Nat) (hadm : Admissible G h) :
    Admissible G (fun i => h i + Δ) := by
  have := S1_delay_preserves G h (fun _ => true) Δ hadm (by intro _ _ _ _ _; rfl)
  have e : delayOn (fun _ => true) h Δ = fun i => h i + Δ := by funext i; simp [delayOn]
  rwa [e] at this

/-- Absolute-only scheme: every relative lock on every edge is zero. -/
def AbsoluteOnly (G : Dag) : Prop := ∀ i, i < G.n → ∀ p ∈ G.parents i, G.rel p i = 0

/-- **Lemma S3 / T6a (logical form).** In an absolute-only scheme, every admissible schedule
    can be moved to a single height `τ` at or above all its heights. This is *logical*
    schedulability at one height; physical inclusion in one finite block is `T6a_packing`. -/
theorem T6a_logical (G : Dag) (h : Nat → Nat) (τ : Nat) (hadm : Admissible G h)
    (habs : AbsoluteOnly G) (hτ : ∀ i, i < G.n → h i ≤ τ) : Admissible G (fun _ => τ) := by
  intro i hi
  obtain ⟨hmin, hpar⟩ := hadm i hi
  refine ⟨by have := hτ i hi; show G.minHeight i ≤ τ; omega, ?_⟩
  intro p hp
  refine ⟨(hpar p hp).1, ?_⟩
  simp [habs i hi p hp]

/-- **Lemma S4.** A relative lock `≥ 1` forbids a parent and child from sharing a height
    (hence the cycle-1 T6 compression step fails as soon as such an edge exists). -/
theorem S4_relative_separates (G : Dag) (h : Nat → Nat) (hadm : Admissible G h)
    (i p : Nat) (hi : i < G.n) (hp : p ∈ G.parents i) (hrel : 1 ≤ G.rel p i) : h p < h i := by
  have := (hadm i hi).2 p hp; omega

theorem T6_compression_false_with_relative (G : Dag) (τ : Nat) (i p : Nat) (hi : i < G.n)
    (hp : p ∈ G.parents i) (hrel : 1 ≤ G.rel p i) : ¬ Admissible G (fun _ => τ) := by
  intro hadm
  have := S4_relative_separates G _ hadm i p hi hp hrel
  omega

/-! ### Physical inclusion: finite block capacity -/

/-- Number of transactions placed at height `j` by schedule `h`. -/
def countAt (G : Dag) (h : Nat → Nat) (j : Nat) : Nat :=
  ((List.range G.n).filter (fun i => h i == j)).length

/-- Packing schedule: transaction `i` goes to height `τ + i / K`. -/
def pack (τ K : Nat) : Nat → Nat := fun i => τ + i / K

theorem pack_admissible (G : Dag) (h : Nat → Nat) (τ K : Nat) (hadm : Admissible G h)
    (habs : AbsoluteOnly G) (hτ : ∀ i, i < G.n → h i ≤ τ) : Admissible G (pack τ K) := by
  intro i hi
  obtain ⟨hmin, hpar⟩ := hadm i hi
  refine ⟨by
    have := hτ i hi; show G.minHeight i ≤ τ + i / K
    generalize i / K = q; omega, ?_⟩
  intro p hp
  have hlt := (hpar p hp).1
  refine ⟨hlt, ?_⟩
  simp only [pack, habs i hi p hp, Nat.add_zero]
  have : p / K ≤ i / K := Nat.div_le_div_right (Nat.le_of_lt hlt)
  omega

/-- Counting lemma: at most `K` indices below `n` share a quotient by `K`. -/
theorem count_div_eq_le (K : Nat) (hK : 0 < K) (q : Nat) :
    ∀ n, ((List.range n).filter (fun i => i / K == q)).length ≤ K := by
  -- the filtered list is contained in the interval [q*K, q*K + K)
  have key : ∀ n, ((List.range n).filter (fun i => i / K == q)).length
      = min n (q * K + K) - min n (q * K) := by
    intro n
    induction n with
    | zero => simp
    | succ m ih =>
      rw [List.range_succ, List.filter_append, List.length_append, ih]
      by_cases hq : m / K = q
      · have h1 : q * K ≤ m := by
          have := (Nat.le_div_iff_mul_le hK).1 (Nat.le_of_eq hq.symm); omega
        have h2 : m < q * K + K := by
          have := (Nat.div_lt_iff_lt_mul hK).1 (show m / K < q + 1 by omega)
          rw [Nat.add_mul, Nat.one_mul] at this; exact this
        simp [hq]; omega
      · have : m < q * K ∨ q * K + K ≤ m := by
          rcases Nat.lt_or_ge (m / K) q with hlt | hge
          · left
            exact (Nat.div_lt_iff_lt_mul hK).1 hlt |> fun h => by
              have := h; rw [Nat.mul_comm] at this ⊢; omega
          · right
            have hgt : q + 1 ≤ m / K := by omega
            have := (Nat.le_div_iff_mul_le hK).1 hgt
            rw [Nat.add_mul, Nat.one_mul] at this; exact this
        simp [hq]; omega
  intro n; rw [key n]; omega

/-- **T6a (physical form).** In an absolute-only scheme, if a block holds at most `K ≥ 1`
    transactions, the whole admissible history fits in the `⌈n/K⌉` consecutive blocks
    `τ, τ+1, …, τ + (n-1)/K`, each holding at most `K` transactions. -/
theorem T6a_packing (G : Dag) (h : Nat → Nat) (τ K : Nat) (hK : 0 < K)
    (hadm : Admissible G h) (habs : AbsoluteOnly G) (hτ : ∀ i, i < G.n → h i ≤ τ) :
    Admissible G (pack τ K) ∧ (∀ j, countAt G (pack τ K) j ≤ K) ∧
    (∀ i, i < G.n → pack τ K i ≤ τ + (G.n - 1) / K) := by
  refine ⟨pack_admissible G h τ K hadm habs hτ, ?_, ?_⟩
  · intro j
    unfold countAt pack
    by_cases hj : τ ≤ j
    · have : (List.range G.n).filter (fun i => τ + i / K == j)
          = (List.range G.n).filter (fun i => i / K == j - τ) := by
        apply List.filter_congr; intro i _
        generalize i / K = q
        by_cases hq : q = j - τ
        · subst hq; simp; omega
        · have : τ + q ≠ j := by omega
          rw [beq_false_of_ne this, beq_false_of_ne hq]
      rw [this]; exact count_div_eq_le K hK (j - τ) G.n
    · have : (List.range G.n).filter (fun i => τ + i / K == j) = [] := by
        rw [List.filter_eq_nil_iff]; intro i _
        generalize i / K = q; simp; omega
      rw [this]; simp
  · intro i hi; unfold pack
    have : i / K ≤ (G.n - 1) / K := Nat.div_le_div_right (by omega)
    omega

/-- Weight form of the capacity assumption: if each transaction weighs at most `wmax` and
    `K * wmax ≤ maxBlockWeight`, any `K` transactions fit (by weight) in one block. -/
theorem capacity_from_weight (ws : List Nat) (wmax K maxW : Nat) (hlen : ws.length ≤ K)
    (hw : ∀ w ∈ ws, w ≤ wmax) (hK : K * wmax ≤ maxW) : ws.sum ≤ maxW := by
  have key : ∀ l : List Nat, (∀ w ∈ l, w ≤ wmax) → l.sum ≤ l.length * wmax := by
    intro l
    induction l with
    | nil => simp
    | cons a l ih =>
      intro hl
      simp only [List.sum_cons, List.length_cons, Nat.succ_mul]
      have h1 := hl a (by simp)
      have h2 := ih (fun w hw' => hl w (by simp [hw']))
      omega
  have := key ws hw
  have : ws.length * wmax ≤ K * wmax := Nat.mul_le_mul_right _ hlen
  omega

/-- A single block cannot physically hold more than `K` transactions: logical compression to
    one height is not physical inclusion when `n > K`. -/
theorem one_block_needs_capacity (G : Dag) (τ K : Nat) (hn : K < G.n) :
    K < countAt G (fun _ => τ) τ := by
  unfold countAt
  rw [List.filter_eq_self.2 (by intro _ _; simp)]
  simp; omega

/-! ### Withdrawal windows, shift invariance (T6b), calendar corollary -/

/-- Total withdrawn by transactions whose height lies in `[a, b)`. -/
def windowSum (G : Dag) (h : Nat → Nat) (a b : Nat) : Nat :=
  sumBy G.wd ((List.range G.n).filter (fun i => a ≤ h i && h i < b))

theorem windowSum_shift (G : Dag) (h : Nat → Nat) (a b Δ : Nat) :
    windowSum G (fun i => h i + Δ) (a + Δ) (b + Δ) = windowSum G h a b := by
  unfold windowSum
  congr 1
  apply List.filter_congr; intro i _
  apply Bool.eq_iff_iff.2; simp

theorem windowSum_split_aux (f : Nat → Nat) (h : Nat → Nat) (a b c : Nat) (hab : a ≤ b)
    (hbc : b ≤ c) : ∀ l : List Nat,
    sumBy f (l.filter (fun i => a ≤ h i && h i < c)) =
    sumBy f (l.filter (fun i => a ≤ h i && h i < b)) +
    sumBy f (l.filter (fun i => b ≤ h i && h i < c)) := by
  intro l
  induction l with
  | nil => simp
  | cons x l ih =>
    simp only [List.filter_cons]
    by_cases h1 : h x < b
    · by_cases h0 : a ≤ h x
      · have e1 : (a ≤ h x && h x < c) = true := by simp; omega
        have e2 : (a ≤ h x && h x < b) = true := by simp; omega
        have e3 : (b ≤ h x && h x < c) = false := by simp; omega
        simp only [e1, e2, e3, ite_true, sumBy_cons, ih]; simp; omega
      · have e1 : (a ≤ h x && h x < c) = false := by simp; omega
        have e2 : (a ≤ h x && h x < b) = false := by simp; omega
        have e3 : (b ≤ h x && h x < c) = false := by simp; omega
        simp only [e1, e2, e3, Bool.false_eq_true, ite_false]; exact ih
    · by_cases h2 : h x < c
      · have e1 : (a ≤ h x && h x < c) = true := by simp; omega
        have e2 : (a ≤ h x && h x < b) = false := by simp; omega
        have e3 : (b ≤ h x && h x < c) = true := by simp; omega
        simp only [e1, e2, e3, ite_true, sumBy_cons, ih]; simp; omega
      · have e1 : (a ≤ h x && h x < c) = false := by simp; omega
        have e2 : (a ≤ h x && h x < b) = false := by simp; omega
        have e3 : (b ≤ h x && h x < c) = false := by simp; omega
        simp only [e1, e2, e3, Bool.false_eq_true, ite_false]; exact ih

theorem windowSum_split (G : Dag) (h : Nat → Nat) (a b c : Nat) (hab : a ≤ b) (hbc : b ≤ c) :
    windowSum G h a c = windowSum G h a b + windowSum G h b c :=
  windowSum_split_aux G.wd h a b c hab hbc _

/-- A *scheme* is any family of DAGs (with withdrawal amounts) that a policy allows. -/
def Scheme := Dag → Prop

/-- **T6b (shift closure, withdrawal form).** For every scheme expressed with lock
    primitives, the window totals of a shifted admissible schedule are realized again. -/
theorem T6b_shift (F : Scheme) (G : Dag) (h : Nat → Nat) (hF : F G) (hadm : Admissible G h)
    (Δ a b : Nat) : ∃ h', F G ∧ Admissible G h' ∧
      windowSum G h' (a + Δ) (b + Δ) = windowSum G h a b :=
  ⟨fun i => h i + Δ, hF, S2_shift_preserves G h Δ hadm, windowSum_shift G h a b Δ⟩

/-- **Corollary C-cal.** No scheme can both (i) bound every calendar period `[kD, (k+1)D)` by
    `B` on every admissible schedule, and (ii) realize, for some period boundary `kD` with
    `k ≥ 1`, a schedule withdrawing at least `B` in the last block before the boundary and at
    least `B` in the first block after it. Needs `D ≥ 2`, `B ≥ 1`.
    (Exact calendar-reset semantics require (ii); the safety bound (i) alone is achievable,
    e.g. by `T8_calendar_safety`.) -/
theorem C_cal (F : Scheme) (D B : Nat) (hD : 2 ≤ D) (hB : 1 ≤ B)
    (safe : ∀ G h, F G → Admissible G h → ∀ k, windowSum G h (k * D) (k * D + D) ≤ B)
    (G : Dag) (h : Nat → Nat) (k : Nat) (hk : 1 ≤ k) (hF : F G) (hadm : Admissible G h)
    (hlast : B ≤ windowSum G h (k * D - 1) (k * D))
    (hfirst : B ≤ windowSum G h (k * D) (k * D + 1)) : False := by
  -- shift by one block: both withdrawals land in period k
  have hadm' := S2_shift_preserves G h 1 hadm
  have hkD : 1 ≤ k * D := by
    have : 1 * 2 ≤ k * D := Nat.mul_le_mul hk hD
    omega
  have e1 := windowSum_shift G h (k * D - 1) (k * D) 1
  have e2 := windowSum_shift G h (k * D) (k * D + 1) 1
  have s1 := windowSum_split G (fun i => h i + 1) (k * D) (k * D + 1) (k * D + D)
    (by omega) (by omega)
  have s2 := windowSum_split G (fun i => h i + 1) (k * D + 1) (k * D + 2) (k * D + D)
    (by omega) (by omega)
  have hsafe := safe G (fun i => h i + 1) hF hadm' k
  rw [show k * D - 1 + 1 = k * D by omega] at e1
  rw [show k * D + 1 + 1 = k * D + 2 by omega] at e2
  omega

end BitcoinInvariant
