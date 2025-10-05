-- Group Theory Example with Intentional Semantic Conflicts
-- This demonstrates conceptual debt that C^4 should detect

/-
  This file contains intentional semantic conflicts:
  1. Mixing additive and multiplicative group notation
  2. Abstraction leaks between concrete and abstract structures
  3. Inconsistent axiomatic foundations
  4. Concept mismatches in dependencies
-/

-- Abstract group structure
class Group (G : Type) where
  mul : G → G → G
  one : G
  inv : G → G
  mul_assoc : ∀ a b c : G, mul (mul a b) c = mul a (mul b c)
  mul_one : ∀ a : G, mul a one = a
  one_mul : ∀ a : G, mul one a = a
  mul_inv : ∀ a : G, mul a (inv a) = one

-- Additive group structure (semantic conflict: different notation for same concept)
class AddGroup (G : Type) where
  add : G → G → G
  zero : G
  neg : G → G
  add_assoc : ∀ a b c : G, add (add a b) c = add a (add b c)
  add_zero : ∀ a : G, add a zero = a
  zero_add : ∀ a : G, add zero a = a
  add_neg : ∀ a : G, add a (neg a) = zero

-- Concrete implementation: Integers as a group
-- Conflict: Uses additive notation but claims to be a Group
def IntGroup : Group Int where
  mul := Int.add  -- SEMANTIC LEAK: using addition for multiplication
  one := 0
  inv := Int.neg
  mul_assoc := Int.add_assoc
  mul_one := Int.add_zero
  one_mul := Int.zero_add
  mul_inv := sorry  -- proof skipped

-- Subgroup concept (depends on Group)
class Subgroup (G : Type) [Group G] (H : Set G) where
  one_mem : Group.one ∈ H
  mul_mem : ∀ {a b : G}, a ∈ H → b ∈ H → Group.mul a b ∈ H
  inv_mem : ∀ {a : G}, a ∈ H → Group.inv a ∈ H

-- Homomorphism (semantic conflict with mixed notation)
structure GroupHom (G H : Type) [Group G] [Group H] where
  toFun : G → H
  map_mul : ∀ a b : G, toFun (Group.mul a b) = Group.mul (toFun a) (toFun b)
  -- CONFLICT: Should preserve identity but axiom missing

-- Abelian group (commutative)
class AbelianGroup (G : Type) extends Group G where
  mul_comm : ∀ a b : G, mul a b = mul b a

-- Natural numbers as monoid (not a group - abstraction leak)
def NatMonoid : Group Nat where  -- CONFLICT: Nat is not a group (no inverses)
  mul := Nat.add
  one := 0
  inv := id  -- SEMANTIC ERROR: identity is not an inverse
  mul_assoc := Nat.add_assoc
  mul_one := Nat.add_zero
  one_mul := Nat.zero_add
  mul_inv := sorry

-- Quotient group (requires normal subgroup - axiom inconsistency)
def QuotientGroup (G : Type) [Group G] (H : Subgroup G) : Type :=
  Quot (fun a b => Group.mul a (Group.inv b) ∈ H.carrier)
  -- CONFLICT: Assumes H is normal but doesn't require it

-- Cyclic group (concept mismatch)
structure CyclicGroup (G : Type) [Group G] where
  generator : G
  generates : ∀ g : G, ∃ n : Int, g = Group.mul generator generator  -- WRONG: should be exponentiation
  -- CONCEPT MISMATCH: confuses group operation with exponentiation

-- Free group (advanced concept depending on many axioms)
inductive FreeGroup (α : Type) : Type
  | of : α → FreeGroup α
  | mul : FreeGroup α → FreeGroup α → FreeGroup α
  | inv : FreeGroup α → FreeGroup α
  | one : FreeGroup α

-- Ring structure (combines additive and multiplicative groups - potential conflict)
class Ring (R : Type) extends AddGroup R where
  mul : R → R → R
  one_mul : R
  mul_assoc_ring : ∀ a b c : R, mul (mul a b) c = mul a (mul b c)
  mul_one_ring : ∀ a : R, mul a one_mul = a
  one_mul_ring : ∀ a : R, mul one_mul a = a
  left_distrib : ∀ a b c : R, mul a (add b c) = add (mul a b) (mul a c)
  right_distrib : ∀ a b c : R, mul (add a b) c = add (mul a c) (mul b c)
  -- CONFLICT: Inconsistent naming (one_mul vs one_mul_ring)

-- Field (division ring with commutative multiplication)
class Field (F : Type) extends Ring F where
  mul_comm_field : ∀ a b : F, mul a b = mul b a
  inv_field : F → F
  mul_inv_field : ∀ a : F, a ≠ zero → mul a (inv_field a) = one_mul
  -- CONFLICT: Uses zero from AddGroup and one_mul from Ring without clear relationship

-- Vector space (depends on Field but mixes notation)
class VectorSpace (V : Type) (F : Type) [Field F] extends AddGroup V where
  smul : F → V → V
  smul_assoc : ∀ (r s : F) (v : V), smul r (smul s v) = smul (Field.mul r s) v
  one_smul : ∀ v : V, smul Field.one_mul v = v
  -- CONFLICT: Mixes Field.mul and Field.one_mul with AddGroup structure

-- Linear map (homomorphism between vector spaces)
structure LinearMap (V W : Type) (F : Type) [Field F]
    [VectorSpace V F] [VectorSpace W F] where
  toFun : V → W
  map_add : ∀ v w : V, toFun (AddGroup.add v w) = AddGroup.add (toFun v) (toFun w)
  map_smul : ∀ (r : F) (v : V), toFun (VectorSpace.smul r v) = VectorSpace.smul r (toFun v)
  -- OK: Properly preserves both operations

-- Inner product space (adds metric structure)
class InnerProductSpace (V : Type) (F : Type) [Field F] extends VectorSpace V F where
  inner : V → V → F
  inner_add_left : ∀ u v w : V, inner (AddGroup.add u v) w =
    Field.add (inner u w) (inner v w)  -- CONFLICT: Field doesn't extend AddGroup explicitly
  inner_smul_left : ∀ (r : F) (v w : V), inner (VectorSpace.smul r v) w =
    Field.mul r (inner v w)
  conjugate_symmetric : ∀ v w : V, inner v w = inner w v  -- ASSUMES F is real
