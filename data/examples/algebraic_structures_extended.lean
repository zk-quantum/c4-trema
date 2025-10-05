/-
Extended Algebraic Structures - Larger test case for C^4-TReMA
This file demonstrates more complex dependency structures across
various levels of mathematical abstraction.
-/

-- Base mathematical structures
namespace Algebra

/-- Natural number monoid with addition -/
structure NatMonoid where
  carrier : Type
  zero : carrier
  add : carrier → carrier → carrier
  add_assoc : ∀ a b c, add (add a b) c = add a (add b c)
  zero_add : ∀ a, add zero a = a
  add_zero : ∀ a, add a zero = a

/-- A semigroup: associative binary operation -/
class Semigroup (α : Type) where
  mul : α → α → α
  mul_assoc : ∀ a b c : α, mul (mul a b) c = mul a (mul b c)

/-- A monoid: semigroup with identity element -/
class Monoid (α : Type) extends Semigroup α where
  one : α
  one_mul : ∀ a : α, mul one a = a
  mul_one : ∀ a : α, mul a one = a

/-- A group: monoid with inverses -/
class Group (α : Type) extends Monoid α where
  inv : α → α
  mul_left_inv : ∀ a : α, mul (inv a) a = one

/-- Additive group structure -/
class AddGroup (α : Type) where
  zero : α
  add : α → α → α
  neg : α → α
  add_assoc : ∀ a b c : α, add (add a b) c = add a (add b c)
  zero_add : ∀ a : α, add zero a = a
  add_left_neg : ∀ a : α, add (neg a) a = zero

/-- Abelian (commutative) group -/
class AbelianGroup (α : Type) extends Group α where
  mul_comm : ∀ a b : α, mul a b = mul b a

/-- Additive abelian group -/
class AddAbelianGroup (α : Type) extends AddGroup α where
  add_comm : ∀ a b : α, add a b = add b a

/-- Ring structure: additive abelian group with multiplication -/
class Ring (α : Type) extends AddAbelianGroup α where
  mul : α → α → α
  one : α
  mul_assoc : ∀ a b c : α, mul (mul a b) c = mul a (mul b c)
  one_mul : ∀ a : α, mul one a = a
  mul_one : ∀ a : α, mul a one = a
  left_distrib : ∀ a b c : α, mul a (add b c) = add (mul a b) (mul a c)
  right_distrib : ∀ a b c : α, mul (add a b) c = add (mul a c) (mul b c)

/-- Commutative ring -/
class CommRing (α : Type) extends Ring α where
  mul_comm : ∀ a b : α, mul a b = mul b a

/-- Field: commutative ring with multiplicative inverses -/
class Field (α : Type) extends CommRing α where
  inv : α → α
  mul_inv_cancel : ∀ {a : α}, a ≠ zero → mul a (inv a) = one

/-- Ordered ring -/
class OrderedRing (α : Type) extends Ring α where
  le : α → α → Prop
  le_refl : ∀ a : α, le a a
  le_trans : ∀ a b c : α, le a b → le b c → le a c
  le_antisymm : ∀ a b : α, le a b → le b a → a = b
  add_le_add_left : ∀ a b : α, le a b → ∀ c : α, le (add c a) (add c b)
  mul_pos : ∀ a b : α, le zero a → le zero b → le zero (mul a b)

-- Module theory
/-- Module over a ring -/
class Module (R : Type) (M : Type) [Ring R] where
  smul : R → M → M
  zero_smul : ∀ m : M, smul (Ring.zero) m = AddGroup.zero
  one_smul : ∀ m : M, smul Ring.one m = m
  mul_smul : ∀ r s : R, ∀ m : M, smul (Ring.mul r s) m = smul r (smul s m)
  smul_add : ∀ r : R, ∀ m n : M, smul r (AddGroup.add m n) = AddGroup.add (smul r m) (smul r n)

/-- Vector space: module over a field -/
class VectorSpace (F : Type) (V : Type) [Field F] extends Module F V

/-- Normed vector space -/
class NormedSpace (F : Type) (V : Type) [Field F] extends VectorSpace F V where
  norm : V → F
  norm_nonneg : ∀ v : V, Field.le Field.zero (norm v)
  norm_zero : norm AddGroup.zero = Field.zero
  norm_smul : ∀ a : F, ∀ v : V, norm (Module.smul a v) = Field.mul (norm_field a) (norm v)
  norm_triangle : ∀ u v : V, Field.le (norm (AddGroup.add u v)) (Field.add (norm u) (norm v))
  where norm_field : F → F

/-- Inner product space -/
class InnerProductSpace (F : Type) (V : Type) [Field F] extends VectorSpace F V where
  inner : V → V → F
  inner_add_left : ∀ u v w : V, inner (AddGroup.add u v) w = Field.add (inner u w) (inner v w)
  inner_smul_left : ∀ a : F, ∀ u v : V, inner (Module.smul a u) v = Field.mul a (inner u v)
  inner_comm : ∀ u v : V, inner u v = conj (inner v u)
  inner_self_nonneg : ∀ v : V, Field.le Field.zero (inner v v)
  inner_self_eq_zero : ∀ v : V, inner v v = Field.zero ↔ v = AddGroup.zero
  where conj : F → F

-- Linear maps
/-- Linear map between modules -/
class LinearMap (R : Type) (M N : Type) [Ring R] [Module R M] [Module R N] where
  to_fun : M → N
  map_add : ∀ m n : M, to_fun (AddGroup.add m n) = AddGroup.add (to_fun m) (to_fun n)
  map_smul : ∀ r : R, ∀ m : M, to_fun (Module.smul r m) = Module.smul r (to_fun m)

/-- Continuous linear map between normed spaces -/
class ContinuousLinearMap (F : Type) (M N : Type) [Field F]
  [NormedSpace F M] [NormedSpace F N] extends LinearMap F M N where
  cont : ∃ C : F, ∀ m : M, Field.le (NormedSpace.norm (to_fun m))
                                      (Field.mul C (NormedSpace.norm m))

-- Group homomorphisms
/-- Group homomorphism -/
class GroupHom (G H : Type) [Group G] [Group H] where
  to_fun : G → H
  map_mul : ∀ a b : G, to_fun (Group.mul a b) = Group.mul (to_fun a) (to_fun b)

/-- Injective group homomorphism -/
class InjGroupHom (G H : Type) [Group G] [Group H] extends GroupHom G H where
  inj : ∀ a b : G, to_fun a = to_fun b → a = b

/-- Surjective group homomorphism -/
class SurjGroupHom (G H : Type) [Group G] [Group H] extends GroupHom G H where
  surj : ∀ h : H, ∃ g : G, to_fun g = h

/-- Group isomorphism -/
class GroupIso (G H : Type) [Group G] [Group H] extends InjGroupHom G H, SurjGroupHom G H

-- Substructures
/-- Subgroup of a group -/
class Subgroup (G : Type) [Group G] where
  carrier : Type
  incl : carrier → G
  incl_inj : ∀ a b : carrier, incl a = incl b → a = b
  mul_mem : ∀ a b : carrier, ∃ c : carrier, incl c = Group.mul (incl a) (incl b)
  one_mem : ∃ e : carrier, incl e = Group.one
  inv_mem : ∀ a : carrier, ∃ b : carrier, incl b = Group.inv (incl a)

/-- Normal subgroup -/
class NormalSubgroup (G : Type) [Group G] extends Subgroup G where
  normal : ∀ n : carrier, ∀ g : G, ∃ n' : carrier,
    Group.mul g (Group.mul (incl n) (Group.inv g)) = incl n'

/-- Quotient group -/
class QuotientGroup (G : Type) (N : Type) [Group G] [NormalSubgroup G] where
  carrier : Type
  proj : G → carrier
  proj_surj : ∀ q : carrier, ∃ g : G, proj g = q
  proj_mul : ∀ a b : G, proj (Group.mul a b) = quot_mul (proj a) (proj b)
  where quot_mul : carrier → carrier → carrier

-- Specific groups
/-- Cyclic group -/
class CyclicGroup (G : Type) extends Group G where
  generator : G
  generates : ∀ g : G, ∃ n : Nat, g = generator_power n
  where generator_power : Nat → G

/-- Integer group under addition -/
class IntGroup where
  carrier : Type
  add : carrier → carrier → carrier
  zero : carrier
  neg : carrier → carrier
  succ : carrier → carrier
  pred : carrier → carrier

-- Category theory
/-- Category -/
class Category where
  Obj : Type
  Hom : Obj → Obj → Type
  id : ∀ X : Obj, Hom X X
  comp : ∀ {X Y Z : Obj}, Hom X Y → Hom Y Z → Hom X Z
  id_comp : ∀ {X Y : Obj} (f : Hom X Y), comp (id X) f = f
  comp_id : ∀ {X Y : Obj} (f : Hom X Y), comp f (id Y) = f
  assoc : ∀ {W X Y Z : Obj} (f : Hom W X) (g : Hom X Y) (h : Hom Y Z),
    comp (comp f g) h = comp f (comp g h)

/-- Functor between categories -/
class Functor (C D : Category) where
  obj : C.Obj → D.Obj
  map : ∀ {X Y : C.Obj}, C.Hom X Y → D.Hom (obj X) (obj Y)
  map_id : ∀ X : C.Obj, map (C.id X) = D.id (obj X)
  map_comp : ∀ {X Y Z : C.Obj} (f : C.Hom X Y) (g : C.Hom Y Z),
    map (C.comp f g) = D.comp (map f) (map g)

/-- Natural transformation between functors -/
class NaturalTransformation (C D : Category) (F G : Functor C D) where
  component : ∀ X : C.Obj, D.Hom (F.obj X) (G.obj X)
  naturality : ∀ {X Y : C.Obj} (f : C.Hom X Y),
    D.comp (component X) (G.map f) = D.comp (F.map f) (component Y)

-- Algebraic geometry basics
/-- Ring homomorphism -/
class RingHom (R S : Type) [Ring R] [Ring S] where
  to_fun : R → S
  map_zero : to_fun Ring.zero = Ring.zero
  map_one : to_fun Ring.one = Ring.one
  map_add : ∀ a b : R, to_fun (Ring.add a b) = Ring.add (to_fun a) (to_fun b)
  map_mul : ∀ a b : R, to_fun (Ring.mul a b) = Ring.mul (to_fun a) (to_fun b)

/-- Ideal in a ring -/
class Ideal (R : Type) [Ring R] where
  carrier : Type
  incl : carrier → R
  add_mem : ∀ a b : carrier, ∃ c : carrier, incl c = Ring.add (incl a) (incl b)
  mul_mem_left : ∀ r : R, ∀ a : carrier, ∃ b : carrier, incl b = Ring.mul r (incl a)

/-- Prime ideal -/
class PrimeIdeal (R : Type) [Ring R] extends Ideal R where
  prime : ∀ a b : R, (∃ x : carrier, incl x = Ring.mul a b) →
    (∃ x : carrier, incl x = a) ∨ (∃ x : carrier, incl x = b)

/-- Maximal ideal -/
class MaximalIdeal (R : Type) [Ring R] extends Ideal R where
  maximal : ∀ J : Ideal R, (∀ x : carrier, ∃ y : J.carrier, J.incl y = incl x) →
    (∀ x : J.carrier, ∃ y : carrier, incl y = J.incl x) ∨
    (∀ r : R, ∃ x : J.carrier, J.incl x = r)

-- Topology basics
/-- Topological space -/
class TopologicalSpace (X : Type) where
  is_open : (X → Prop) → Prop
  is_open_univ : is_open (λ _ => True)
  is_open_inter : ∀ U V, is_open U → is_open V → is_open (λ x => U x ∧ V x)
  is_open_sUnion : ∀ S : (X → Prop) → Prop, (∀ U, S U → is_open U) →
    is_open (λ x => ∃ U, S U ∧ U x)

/-- Continuous function between topological spaces -/
class Continuous (X Y : Type) [TopologicalSpace X] [TopologicalSpace Y] where
  to_fun : X → Y
  continuous : ∀ U, TopologicalSpace.is_open U →
    TopologicalSpace.is_open (λ x => U (to_fun x))

/-- Homeomorphism -/
class Homeomorphism (X Y : Type) [TopologicalSpace X] [TopologicalSpace Y]
  extends Continuous X Y where
  inv : Y → X
  left_inv : ∀ x : X, inv (to_fun x) = x
  right_inv : ∀ y : Y, to_fun (inv y) = y
  inv_continuous : ∀ U, TopologicalSpace.is_open U →
    TopologicalSpace.is_open (λ y => U (inv y))

-- Measure theory basics
/-- Sigma algebra -/
class SigmaAlgebra (X : Type) where
  measurable : (X → Prop) → Prop
  measurable_empty : measurable (λ _ => False)
  measurable_compl : ∀ U, measurable U → measurable (λ x => ¬U x)
  measurable_Union : ∀ f : Nat → (X → Prop), (∀ n, measurable (f n)) →
    measurable (λ x => ∃ n, f n x)

/-- Measure on a sigma algebra -/
class Measure (X : Type) [SigmaAlgebra X] where
  measure : (X → Prop) → Real
  measure_empty : measure (λ _ => False) = 0
  measure_nonneg : ∀ U, SigmaAlgebra.measurable U → 0 ≤ measure U
  measure_additive : ∀ f : Nat → (X → Prop),
    (∀ n, SigmaAlgebra.measurable (f n)) →
    (∀ m n, m ≠ n → ∀ x, ¬(f m x ∧ f n x)) →
    measure (λ x => ∃ n, f n x) = sum_measure f
  where
    Real : Type
    sum_measure : (Nat → (X → Prop)) → Real

/-- Integration -/
class Integral (X : Type) [Measure X] where
  integral : (X → Measure.Real) → Measure.Real
  integral_const : ∀ c : Measure.Real, integral (λ _ => c) = mul c (Measure.measure (λ _ => True))
  integral_add : ∀ f g, integral (λ x => add (f x) (g x)) = add (integral f) (integral g)
  integral_smul : ∀ c f, integral (λ x => mul c (f x)) = mul c (integral f)
  where
    add : Measure.Real → Measure.Real → Measure.Real
    mul : Measure.Real → Measure.Real → Measure.Real

end Algebra
