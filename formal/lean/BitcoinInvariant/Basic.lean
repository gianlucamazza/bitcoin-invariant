/-
  Shared list/sum lemmas. Core Lean 4 only.
-/
namespace BitcoinInvariant

/-- Sum of a `Nat`-valued function over a list. -/
def sumBy {α : Type} (f : α → Nat) (l : List α) : Nat := (l.map f).sum

@[simp] theorem sumBy_nil {α} (f : α → Nat) : sumBy f [] = 0 := rfl

@[simp] theorem sumBy_cons {α} (f : α → Nat) (a : α) (l : List α) :
    sumBy f (a :: l) = f a + sumBy f l := by
  simp [sumBy, List.sum_cons]

@[simp] theorem sumBy_append {α} (f : α → Nat) (l₁ l₂ : List α) :
    sumBy f (l₁ ++ l₂) = sumBy f l₁ + sumBy f l₂ := by
  induction l₁ with
  | nil => simp
  | cons a l ih => simp [ih]; omega

theorem sumBy_perm {α} (f : α → Nat) {l₁ l₂ : List α} (h : l₁.Perm l₂) :
    sumBy f l₁ = sumBy f l₂ := by
  induction h with
  | nil => rfl
  | cons x _ ih => simp [ih]
  | swap x y l => simp; omega
  | trans _ _ ih₁ ih₂ => omega

theorem sumBy_le_sumBy {α} {f g : α → Nat} (l : List α) (h : ∀ a ∈ l, f a ≤ g a) :
    sumBy f l ≤ sumBy g l := by
  induction l with
  | nil => simp
  | cons a l ih =>
    simp only [sumBy_cons]
    have h1 := h a (by simp)
    have h2 := ih (fun b hb => h b (by simp [hb]))
    omega

theorem sumBy_add_le {α} {f g k : α → Nat} (l : List α) (c : Nat)
    (h : ∀ a ∈ l, f a ≤ g a + k a * c) :
    sumBy f l ≤ sumBy g l + sumBy k l * c := by
  induction l with
  | nil => simp
  | cons a l ih =>
    simp only [sumBy_cons, Nat.add_mul]
    have h1 := h a (by simp)
    have h2 := ih (fun b hb => h b (by simp [hb]))
    omega

theorem sumBy_congr_mem {α} {f g : α → Nat} (l : List α) (h : ∀ a ∈ l, f a = g a) :
    sumBy f l = sumBy g l := by
  have h1 := sumBy_le_sumBy l (fun a ha => Nat.le_of_eq (h a ha))
  have h2 := sumBy_le_sumBy (f := g) (g := f) l (fun a ha => Nat.le_of_eq (h a ha).symm)
  omega

end BitcoinInvariant
