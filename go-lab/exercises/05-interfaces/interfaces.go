// Package shapesx drills interfaces: implicit satisfaction, fmt.Stringer,
// sort.Interface, and type switches.
package shapesx

// NOTE: you will need "fmt" (Temperature.String) and "sort" (SortByArea),
// and optionally "math" for math.Pi. Add each import as you reach for it.

// Shape is anything with an area. Note: types satisfy this IMPLICITLY —
// there is no "implements" keyword.
type Shape interface {
	Area() float64
}

// Rect and Circ both satisfy Shape.
type Rect struct{ W, H float64 }
type Circ struct{ R float64 }

// Area implementations — declare these yourself (use 3.14159 or math.Pi for
// Circ). Each is a value receiver, no params, returning float64:
//
// TODO: declare and implement Area on `r Rect` (W * H).
// TODO: declare and implement Area on `c Circ` (π R²).
//
// Declaring them is what makes Rect and Circ satisfy Shape — nothing else.

// TotalArea sums the areas of all shapes. It accepts the Shape interface, so it
// works for any current or future shape type.
//
// TODO: declare and implement TotalArea — variadic Shape param shapes, returns
// float64.

// Temperature in Celsius. Give it a String() method so it satisfies
// fmt.Stringer and prints like "23.5°C" (one decimal place).
type Temperature float64

// String makes Temperature a fmt.Stringer.
//
// TODO: declare and implement String — value receiver `t Temperature`, no
// params, returns string. (A named non-struct type can have methods too.)

// ByArea attaches sort.Interface to a slice of Shape, sorting ascending by area.
type ByArea []Shape

// sort.Interface needs exactly these three methods, all on the value receiver
// `a ByArea`:
//
// TODO: declare and implement Len — no params, returns int.
// TODO: declare and implement Less — params (i, j int), returns bool.
// TODO: declare and implement Swap — params (i, j int), no results.

// SortByArea sorts shapes in place, ascending by area, using sort.Sort and the
// ByArea type above.
//
// TODO: declare and implement SortByArea — one []Shape param shapes, no
// results.

// DescribeType returns a label for the dynamic type of v using a type switch:
//
//	nil            -> "nil"
//	int            -> "int"
//	string         -> "string"
//	bool           -> "bool"
//	implements Shape -> "shape"
//	anything else  -> "unknown"
//
// TODO: declare and implement DescribeType — one `any` param v, returns string.
