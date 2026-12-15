/-
  T8′: escrowed spacing across split/merge lineages.

  Authority `b` is conserved; a withdrawal of `w ≤ Σ b_in` requires every input to have matured
  `D` blocks (BIP 68 relative height lock `D` on each spent input); outputs are new UTXOs
  created at the transaction height. No time-ordering of the trace is assumed.
-/
import BitcoinInvariant.Basic

namespace BitcoinInvariant

structure Esc where
  b : Nat
  created : Nat
  dom : Nat
deriving DecidableEq, Repr

structure EStep (D d : Nat) (L L' : List Esc) (t w : Nat) : Type where
  ins : List Esc
  outs : List Esc
  rest : List Esc
  hL : L.Perm (ins ++ rest)
  hL' : L'.Perm (outs ++ rest)
  hdom : ∀ q ∈ ins ++ outs, q.dom = d
  hcreated : ∀ q ∈ ins, q.created ≤ t
  hcons : sumBy Esc.b outs ≤ sumBy Esc.b ins
  hout : ∀ o ∈ outs, o.created = t
  hw : w ≤ sumBy Esc.b ins
  hmat : 0 < w → ∀ q ∈ ins, q.created + D ≤ t

inductive EExec (D : Nat) : List Esc → List (Nat × Nat × Nat) → Prop
  | nil (L : List Esc) : EExec D L []
  | cons (L L' : List Esc) (t w d : Nat) (rest : List (Nat × Nat × Nat)) :
      EStep D d L L' t w → EExec D L' rest → EExec D L ((t, w, d) :: rest)

/-- Authority of domain `e` held by UTXOs created strictly before `x`. -/
def psi (e x : Nat) (L : List Esc) : Nat :=
  sumBy Esc.b (L.filter (fun q => q.dom == e && decide (q.created < x)))

/-- Withdrawals of domain `e` in the window `[x, x + D)`. -/
def ewin (e x D : Nat) (s : List (Nat × Nat × Nat)) : Nat :=
  sumBy (fun st => if st.2.2 = e ∧ x ≤ st.1 ∧ st.1 < x + D then st.2.1 else 0) s

theorem estep_potential {D d L L' t w} (e x : Nat) (s : EStep D d L L' t w) :
    psi e x L' + (if d = e ∧ x ≤ t ∧ t < x + D then w else 0) ≤ psi e x L := by
  obtain ⟨ins, outs, rest, hL, hL', hdom, hcreated, hcons, hout, hw, hmat⟩ := s
  unfold psi
  rw [sumBy_perm _ (hL.filter _), sumBy_perm _ (hL'.filter _)]
  simp only [List.filter_append, sumBy_append]
  have dins : ∀ q ∈ ins, q.dom = d := fun q hq => hdom q (by simp [hq])
  have douts : ∀ q ∈ outs, q.dom = d := fun q hq => hdom q (by simp [hq])
  by_cases hde : d = e
  · subst hde
    by_cases htx : t < x
    · have fo : outs.filter (fun q => q.dom == d && decide (q.created < x)) = outs := by
        rw [List.filter_eq_self]; intro q hq; simp [douts q hq, hout q hq, htx]
      have fi : ins.filter (fun q => q.dom == d && decide (q.created < x)) = ins := by
        rw [List.filter_eq_self]; intro q hq
        have := hcreated q hq; simp [dins q hq]; omega
      rw [fo, fi]
      split
      · rename_i hc; obtain ⟨_, h1, _⟩ := hc; omega
      · omega
    · have fo : outs.filter (fun q => q.dom == d && decide (q.created < x)) = [] := by
        rw [List.filter_eq_nil_iff]; intro q hq; simp [hout q hq]; omega
      rw [fo]
      split
      · rename_i hc
        obtain ⟨_, h1, h2⟩ := hc
        by_cases hw0 : w = 0
        · subst hw0; simp
        · have fi : ins.filter (fun q => q.dom == d && decide (q.created < x)) = ins := by
            rw [List.filter_eq_self]; intro q hq
            have := hmat (by omega) q hq; simp [dins q hq]; omega
          rw [fi]; simp only [sumBy_nil]; omega
      · simp
  · have fo : outs.filter (fun q => q.dom == e && decide (q.created < x)) = [] := by
      rw [List.filter_eq_nil_iff]; intro q hq; simp [douts q hq, hde]
    have fi : ins.filter (fun q => q.dom == e && decide (q.created < x)) = [] := by
      rw [List.filter_eq_nil_iff]; intro q hq; simp [dins q hq, hde]
    have : ¬ (d = e ∧ x ≤ t ∧ t < x + D) := fun h => hde h.1
    rw [fo, fi]; simp only [this, ite_false]; simp

/-- **Theorem T8′.** For every execution (any splits, merges, interleavings, idle periods,
    same-height steps; no ordering assumption), withdrawals of domain `e` in every window of
    `D` consecutive heights are bounded by the authority held at the window's start. -/
theorem T8prime {D : Nat} (e x : Nat) :
    ∀ {L s}, EExec D L s → ewin e x D s ≤ psi e x L := by
  intro L s h
  induction h with
  | nil => simp [ewin]
  | cons L L' t w d rest hstep _ ih =>
    have := estep_potential e x hstep
    simp only [ewin, sumBy_cons] at ih ⊢
    omega

theorem T8prime_root {D : Nat} (root : Esc) (s : List (Nat × Nat × Nat))
    (h : EExec D [root] s) (x : Nat) : ewin root.dom x D s ≤ root.b := by
  have := T8prime (D := D) root.dom x h
  have : psi root.dom x [root] ≤ root.b := by
    unfold psi; simp only [List.filter_cons, List.filter_nil]
    split <;> simp
  omega

end BitcoinInvariant
