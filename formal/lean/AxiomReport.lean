import BitcoinInvariant
import Temporal
open BitcoinInvariant BitcoinInvariant.Cycle2Draft
-- Schedule semantics
#print axioms S1_delay_preserves
#print axioms S2_shift_preserves
#print axioms T6a_logical
#print axioms S4_relative_separates
#print axioms T6_compression_false_with_relative
#print axioms T6a_packing
#print axioms capacity_from_weight
#print axioms one_block_needs_capacity
#print axioms T6b_shift
#print axioms C_cal
-- Spacing
#print axioms T8_clock
#print axioms T8_heights
#print axioms T8_calendar_safety
#print axioms T8_mtp
-- Renewal
#print axioms step_potential
#print axioms T7_window
#print axioms T7_root
#print axioms exact_sound
#print axioms floor_sound
#print axioms ceil_breaks_T7
#print axioms ceil_not_sound
#print axioms ceil_exec
#print axioms inherit_exec
#print axioms inherit_breaks_T7
-- Escrow
#print axioms T8prime
#print axioms T8prime_root
-- Cycle-2 draft (Temporal.lean)
#print axioms t8_window
#print axioms t7_step_1x1
-- Cycle 3 additions: executable bridge, sliding-window corollary, reviewer non-vacuity witnesses
#print axioms admissibleB_iff
#print axioms calendar_implies_sliding
#print axioms BitcoinInvariant.Review.G6_adm
#print axioms BitcoinInvariant.Review.G8_lin
#print axioms BitcoinInvariant.Review.safe_holds
#print axioms BitcoinInvariant.Review.ex7
#print axioms BitcoinInvariant.Review.exE
