/-
  T7: split-safe renewable capacity (relative-age token buckets) — arbitrary arity,
  multiple resource domains, rounding variants, merge-age rule variants.

  Units: allowance is in scaled units (1 sat = `den` units). All arithmetic is on `Nat`.
-/
import BitcoinInvariant.Basic

namespace BitcoinInvariant

structure Bucket where
  value : Nat
  tokens : Nat
  rate : Nat
  cap : Nat
  created : Nat
  dom : Nat
deriving DecidableEq, Repr

/-- True refill of a bucket at height `t` (relative age `t - created`). -/
def tau (b : Bucket) (t : Nat) : Nat := min b.cap (b.tokens + b.rate * (t - b.created))

/-- Allowance a script grants for a *claimed* age `g` (exact arithmetic). -/
def exactClaim (_den : Nat) (b : Bucket) (g : Nat) : Nat := min b.cap (b.tokens + b.rate * g)
/-- Refill rounded *down* to whole satoshis. -/
def floorClaim (den : Nat) (b : Bucket) (g : Nat) : Nat :=
  min b.cap (b.tokens + b.rate * g / den * den)
/-- Refill rounded *up* to whole satoshis. -/
def ceilClaim (den : Nat) (b : Bucket) (g : Nat) : Nat :=
  min b.cap (b.tokens + (b.rate * g + den - 1) / den * den)

/-- How outputs are time-stamped. `reset`: at the transaction height (what BIP 68 measures).
    `inheritOldest`: at the oldest input's creation height. -/
inductive Stamp | reset | inheritOldest

def minCreated (ins : List Bucket) (t : Nat) : Nat := ins.foldr (fun b m => min b.created m) t

def stampOK : Stamp → List Bucket → Bucket → Nat → Prop
  | .reset, _, o, t => o.created = t
  | .inheritOldest, ins, o, t => o.created = minCreated ins t

/-- One renewal transaction (rule RR) at height `t`, in resource domain `d`, withdrawing `w`
    satoshis. `claim` is the refill rule (exact/floor/ceil) applied to claimed ages `g`. -/
structure Step (claim : Nat → Bucket → Nat → Nat) (stamp : Stamp) (den d : Nat)
    (L L' : List Bucket) (t w : Nat) : Type where
  ins : List Bucket
  outs : List Bucket
  rest : List Bucket
  g : Bucket → Nat
  hL : L.Perm (ins ++ rest)
  hL' : L'.Perm (outs ++ rest)
  hdom : ∀ b ∈ ins ++ outs, b.dom = d
  hage : ∀ b ∈ ins, b.created ≤ t ∧ g b ≤ t - b.created
  hrate : sumBy Bucket.rate outs ≤ sumBy Bucket.rate ins
  hcap : sumBy Bucket.cap outs ≤ sumBy Bucket.cap ins
  hvalue : sumBy Bucket.value outs + w ≤ sumBy Bucket.value ins
  hout : ∀ o ∈ outs, o.tokens ≤ o.cap ∧ stampOK stamp ins o t
  hspend : sumBy Bucket.tokens outs + den * w ≤ sumBy (fun b => claim den b (g b)) ins

/-- Executions: steps at non-decreasing heights `t₁ ≤ t₂ ≤ …`, each `(t, w, d)`. -/
inductive Exec (claim : Nat → Bucket → Nat → Nat) (stamp : Stamp) (den : Nat) :
    List Bucket → Nat → List (Nat × Nat × Nat) → Prop
  | nil (L : List Bucket) (t0 : Nat) : Exec claim stamp den L t0 []
  | cons (L L' : List Bucket) (t0 t w d : Nat) (rest : List (Nat × Nat × Nat)) :
      t0 ≤ t → Step claim stamp den d L L' t w → Exec claim stamp den L' t rest →
      Exec claim stamp den L t0 ((t, w, d) :: rest)

/-! ### Per-domain projections -/

def inDom (e : Nat) (b : Bucket) : Bool := b.dom == e
def pot (e : Nat) (L : List Bucket) (t : Nat) : Nat := sumBy (fun b => tau b t) (L.filter (inDom e))
def rateOf (e : Nat) (L : List Bucket) : Nat := sumBy Bucket.rate (L.filter (inDom e))
def capOf (e : Nat) (L : List Bucket) : Nat := sumBy Bucket.cap (L.filter (inDom e))

/-- Withdrawals of domain `e` with height in `[x, y]`. -/
def win (e x y : Nat) (s : List (Nat × Nat × Nat)) : Nat :=
  sumBy (fun st => if st.2.2 = e ∧ x ≤ st.1 ∧ st.1 ≤ y then st.2.1 else 0) s

theorem proj_perm {f : Bucket → Nat} (e : Nat) {L M : List Bucket} (h : L.Perm M) :
    sumBy f (L.filter (inDom e)) = sumBy f (M.filter (inDom e)) :=
  sumBy_perm f (h.filter _)

theorem filter_all_dom (e : Nat) (l : List Bucket) (h : ∀ b ∈ l, b.dom = e) :
    l.filter (inDom e) = l := by
  rw [List.filter_eq_self]; intro b hb; simp [inDom, h b hb]

theorem filter_no_dom (e d : Nat) (hne : d ≠ e) (l : List Bucket) (h : ∀ b ∈ l, b.dom = d) :
    l.filter (inDom e) = [] := by
  rw [List.filter_eq_nil_iff]; intro b hb; simp [inDom, h b hb, hne]

/-! ### Bucket lemmas -/

theorem tau_le_cap (b : Bucket) (t : Nat) : tau b t ≤ b.cap := by unfold tau; omega

theorem tau_growth (b : Bucket) (t d : Nat) : tau b (t + d) ≤ tau b t + b.rate * d := by
  unfold tau
  have h1 : t + d - b.created ≤ (t - b.created) + d := by omega
  have h2 : b.rate * (t + d - b.created) ≤ b.rate * (t - b.created) + b.rate * d := by
    rw [← Nat.mul_add]; exact Nat.mul_le_mul_left _ h1
  omega

theorem tau_fresh (o : Bucket) (t : Nat) (hc : o.created = t) (ht : o.tokens ≤ o.cap) :
    tau o t = o.tokens := by
  unfold tau; rw [hc, Nat.sub_self, Nat.mul_zero, Nat.add_zero]; omega

theorem exact_le_tau (den : Nat) (b : Bucket) (t g : Nat) (hg : g ≤ t - b.created) :
    exactClaim den b g ≤ tau b t := by
  unfold exactClaim tau
  have : b.rate * g ≤ b.rate * (t - b.created) := Nat.mul_le_mul_left _ hg
  omega

theorem floor_le_exact (den : Nat) (b : Bucket) (g : Nat) :
    floorClaim den b g ≤ exactClaim den b g := by
  unfold floorClaim exactClaim
  have : b.rate * g / den * den ≤ b.rate * g := Nat.div_mul_le_self _ _
  omega

/-! ### Step lemmas -/

/-- A claim rule is *sound* if it never grants more than the exact refill. -/
def SoundClaim (claim : Nat → Bucket → Nat → Nat) : Prop :=
  ∀ den b g, claim den b g ≤ exactClaim den b g

theorem step_invariants {claim stamp den d L L' t w} (e : Nat)
    (s : Step claim stamp den d L L' t w) :
    rateOf e L' ≤ rateOf e L ∧ capOf e L' ≤ capOf e L := by
  obtain ⟨ins, outs, rest, g, hL, hL', hdom, -, hrate, hcap, -, -, -⟩ := s
  unfold rateOf capOf
  rw [proj_perm e hL, proj_perm e hL', proj_perm e hL, proj_perm e hL']
  simp only [List.filter_append, sumBy_append]
  by_cases hde : d = e
  · subst hde
    rw [filter_all_dom d ins (fun b hb => hdom b (by simp [hb])),
        filter_all_dom d outs (fun b hb => hdom b (by simp [hb]))]
    omega
  · rw [filter_no_dom e d hde ins (fun b hb => hdom b (by simp [hb])),
        filter_no_dom e d hde outs (fun b hb => hdom b (by simp [hb]))]
    simp

/-- **T7 step lemma (arbitrary arity).** Under a sound claim rule with reset stamping, a step in
    domain `e` lowers the potential by at least `den·w`; a step in another domain leaves the
    potential of `e` unchanged. -/
theorem step_potential {claim den d L L' t w} (hsound : SoundClaim claim) (e : Nat)
    (s : Step claim .reset den d L L' t w) :
    pot e L' t + (if d = e then den * w else 0) ≤ pot e L t := by
  obtain ⟨ins, outs, rest, g, hL, hL', hdom, hage, -, -, -, hout, hspend⟩ := s
  unfold pot
  rw [proj_perm e hL, proj_perm e hL']
  simp only [List.filter_append, sumBy_append]
  by_cases hde : d = e
  · subst hde
    simp only [ite_true]
    rw [filter_all_dom d ins (fun b hb => hdom b (by simp [hb])),
        filter_all_dom d outs (fun b hb => hdom b (by simp [hb]))]
    have hout_eq : sumBy (fun b => tau b t) outs = sumBy Bucket.tokens outs := by
      have : ∀ o ∈ outs, tau o t = o.tokens := fun o ho =>
        tau_fresh o t (hout o ho).2 (hout o ho).1
      have h1 := sumBy_le_sumBy (f := fun b => tau b t) (g := Bucket.tokens) outs
        (fun o ho => Nat.le_of_eq (this o ho))
      have h2 := sumBy_le_sumBy (f := Bucket.tokens) (g := fun b => tau b t) outs
        (fun o ho => Nat.le_of_eq (this o ho).symm)
      omega
    have hclaim : sumBy (fun b => claim den b (g b)) ins ≤ sumBy (fun b => tau b t) ins :=
      sumBy_le_sumBy ins (fun b hb =>
        Nat.le_trans (hsound den b (g b)) (exact_le_tau den b t (g b) (hage b hb).2))
    omega
  · simp only [hde, ite_false, Nat.add_zero]
    rw [filter_no_dom e d hde ins (fun b hb => hdom b (by simp [hb])),
        filter_no_dom e d hde outs (fun b hb => hdom b (by simp [hb]))]
    simp

theorem pot_growth (e : Nat) (L : List Bucket) (t d : Nat) :
    pot e L (t + d) ≤ pot e L t + rateOf e L * d := by
  unfold pot rateOf
  exact sumBy_add_le _ d (fun b _ => tau_growth b t d)

theorem pot_growth' (e : Nat) (L : List Bucket) (t t' : Nat) (h : t ≤ t') :
    pot e L t' ≤ pot e L t + rateOf e L * (t' - t) := by
  have := pot_growth e L t (t' - t)
  rwa [Nat.add_sub_cancel' h] at this

theorem pot_le_cap (e : Nat) (L : List Bucket) (t : Nat) : pot e L t ≤ capOf e L := by
  unfold pot capOf; exact sumBy_le_sumBy _ (fun b _ => tau_le_cap b t)

/-! ### Trace lemmas -/

theorem exec_times_ge {claim stamp den L t0 s} (h : Exec claim stamp den L t0 s) :
    ∀ st ∈ s, t0 ≤ st.1 := by
  induction h with
  | nil => simp
  | cons L L' t0 t w d rest ht _ _ ih =>
    intro st hst
    simp at hst
    rcases hst with rfl | hmem
    · exact ht
    · have := ih st hmem; simp; omega

theorem win_zero_of_late (e x y : Nat) (s : List (Nat × Nat × Nat)) (h : ∀ st ∈ s, y < st.1) :
    win e x y s = 0 := by
  induction s with
  | nil => rfl
  | cons st s ih =>
    unfold win at ih ⊢
    simp only [sumBy_cons]
    have h1 := h st (by simp)
    rw [ih (fun st' hs => h st' (by simp [hs]))]
    simp; omega

theorem win_congr_ge (e a b y : Nat) (s : List (Nat × Nat × Nat))
    (ha : ∀ st ∈ s, a ≤ st.1) (hb : ∀ st ∈ s, b ≤ st.1) : win e a y s = win e b y s := by
  unfold win
  apply sumBy_congr_mem
  intro st hst
  have h1 := ha st hst
  have h2 := hb st hst
  by_cases hc : st.2.2 = e ∧ st.1 ≤ y
  · have c1 : st.2.2 = e ∧ a ≤ st.1 ∧ st.1 ≤ y := ⟨hc.1, h1, hc.2⟩
    have c2 : st.2.2 = e ∧ b ≤ st.1 ∧ st.1 ≤ y := ⟨hc.1, h2, hc.2⟩
    simp only [c1, c2, ite_true, and_self]
  · have c1 : ¬ (st.2.2 = e ∧ a ≤ st.1 ∧ st.1 ≤ y) := fun h => hc ⟨h.1, h.2.2⟩
    have c2 : ¬ (st.2.2 = e ∧ b ≤ st.1 ∧ st.1 ≤ y) := fun h => hc ⟨h.1, h.2.2⟩
    simp only [c1, c2, ite_false]

theorem win_cons (e x y t w d : Nat) (rest : List (Nat × Nat × Nat)) :
    win e x y ((t, w, d) :: rest) = (if d = e ∧ x ≤ t ∧ t ≤ y then w else 0) + win e x y rest := by
  simp [win]

/-- Inner lemma: from state `L` at reference height `x` (all steps at heights `≥ x`), the
    withdrawals of domain `e` up to `y` are bounded by the potential at `x` plus accrual. -/
theorem main_bound {claim den} (hsound : SoundClaim claim) (e : Nat) :
    ∀ {L t0 s}, Exec claim .reset den L t0 s → ∀ x y, (∀ st ∈ s, x ≤ st.1) →
      den * win e x y s ≤ pot e L x + rateOf e L * (y - x) := by
  intro L t0 s hexec
  induction hexec with
  | nil => intros; simp [win]
  | cons L L' t0 t w d rest ht hstep hrest ih =>
    intro x y hall
    have hxt : x ≤ t := hall (t, w, d) (by simp)
    have hrest_ge := exec_times_ge hrest
    by_cases hty : t ≤ y
    · have hih := ih t y hrest_ge
      have hstp := step_potential hsound e hstep
      have hgrow := pot_growth' e L x t hxt
      have ⟨hr, _⟩ := step_invariants e hstep
      have hmul1 : rateOf e L' * (y - t) ≤ rateOf e L * (y - t) := Nat.mul_le_mul_right _ hr
      have hsplit : rateOf e L * (t - x) + rateOf e L * (y - t) = rateOf e L * (y - x) := by
        rw [← Nat.mul_add]; congr 1; omega
      have hwr : win e x y rest = win e t y rest :=
        win_congr_ge e x t y rest (fun st h => Nat.le_trans hxt (hrest_ge st h)) hrest_ge
      rw [win_cons, hwr, Nat.mul_add]
      by_cases hde : d = e
      · have hc : (d = e ∧ x ≤ t ∧ t ≤ y) := ⟨hde, hxt, hty⟩
        simp only [hc, and_self, ite_true]
        simp only [hde, ite_true] at hstp
        omega
      · have hc : ¬ (d = e ∧ x ≤ t ∧ t ≤ y) := fun h => hde h.1
        simp only [hc, ite_false, Nat.mul_zero, Nat.zero_add]
        simp only [hde, ite_false, Nat.add_zero] at hstp
        omega
    · have : win e x y ((t, w, d) :: rest) = 0 := by
        apply win_zero_of_late
        intro st hst
        simp at hst
        rcases hst with rfl | hmem
        · simp; omega
        · have := hrest_ge st hmem; omega
      rw [this]; simp

/-- **Theorem T7 (arrival curve, any reachable state).** For every execution (any arity, any
    interleaving of domains, any idle periods, same-height steps allowed) under a sound claim
    rule with reset stamping, starting from `L` with `capOf e L ≤ C` and `rateOf e L ≤ R`:
    for every window `[x, y]` with `x ≥ t0`, `den · W_e[x,y] ≤ C + R·(y − x)`. -/
theorem T7_window {claim den} (hsound : SoundClaim claim) (e C R : Nat) :
    ∀ {L t0 s}, Exec claim .reset den L t0 s → capOf e L ≤ C → rateOf e L ≤ R →
      ∀ x y, t0 ≤ x → den * win e x y s ≤ C + R * (y - x) := by
  intro L t0 s hexec
  induction hexec with
  | nil => intros; simp [win]
  | cons L L' t0 t w d rest ht hstep hrest ih =>
    intro hC hR x y hx
    have ⟨hr, hc⟩ := step_invariants e hstep
    by_cases htx : t < x
    · have hih := ih (by omega) (by omega) x y (by omega)
      unfold win at hih ⊢
      simp only [sumBy_cons]
      have : ¬ (d = e ∧ x ≤ t ∧ t ≤ y) := fun h => by omega
      simp only [this, ite_false, Nat.zero_add]
      exact hih
    · have hall : ∀ st ∈ ((t, w, d) :: rest), x ≤ st.1 := by
        intro st hst
        simp at hst
        rcases hst with rfl | hmem
        · simp; omega
        · have := exec_times_ge hrest st hmem; omega
      have hmain := main_bound hsound e
        (Exec.cons L L' t0 t w d rest ht hstep hrest) x y hall
      have hpot := pot_le_cap e L x
      have hmul : rateOf e L * (y - x) ≤ R * (y - x) := Nat.mul_le_mul_right _ hR
      omega

/-- T7 from a single root bucket of domain `e`, for every window (no restriction on `x`). -/
theorem T7_root {claim den} (hsound : SoundClaim claim) (root : Bucket) (t0 : Nat)
    (s : List (Nat × Nat × Nat)) (hexec : Exec claim .reset den [root] t0 s) (x y : Nat) :
    den * win root.dom x y s ≤ root.cap + root.rate * (y - x) := by
  have hC : capOf root.dom [root] ≤ root.cap := by simp [capOf, inDom, sumBy]
  have hR : rateOf root.dom [root] ≤ root.rate := by simp [rateOf, inDom, sumBy]
  by_cases hx : t0 ≤ x
  · exact T7_window hsound root.dom root.cap root.rate hexec hC hR x y hx
  · -- every step is at height ≥ t0 > x, so the window [x, y] sees the same steps as [t0, y]
    have hge := exec_times_ge hexec
    have heq : win root.dom x y s = win root.dom t0 y s := by
      unfold win
      apply sumBy_congr_mem
      intro st hst
      have := hge st hst
      by_cases hc : st.2.2 = root.dom ∧ st.1 ≤ y
      · have h1 : st.2.2 = root.dom ∧ x ≤ st.1 ∧ st.1 ≤ y := ⟨hc.1, by omega, hc.2⟩
        have h2 : st.2.2 = root.dom ∧ t0 ≤ st.1 ∧ st.1 ≤ y := ⟨hc.1, this, hc.2⟩
        simp only [h1, h2, ite_true, and_self]
      · have h1 : ¬ (st.2.2 = root.dom ∧ x ≤ st.1 ∧ st.1 ≤ y) := fun h => hc ⟨h.1, h.2.2⟩
        have h2 : ¬ (st.2.2 = root.dom ∧ t0 ≤ st.1 ∧ st.1 ≤ y) := fun h => hc ⟨h.1, h.2.2⟩
        simp only [h1, h2, ite_false]
    rw [heq]
    have hb := T7_window hsound root.dom root.cap root.rate hexec hC hR t0 y (Nat.le_refl _)
    have hmul : root.rate * (y - t0) ≤ root.rate * (y - x) :=
      Nat.mul_le_mul_left _ (by omega)
    omega

theorem exact_sound : SoundClaim exactClaim := fun _ _ _ => Nat.le_refl _
theorem floor_sound : SoundClaim floorClaim := floor_le_exact

end BitcoinInvariant
