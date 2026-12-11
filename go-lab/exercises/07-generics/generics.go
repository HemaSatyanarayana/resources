// Package generics drills type parameters, constraints, and generic helpers.
package generics

// Number is a type constraint: any of these underlying numeric kinds. The ~
// means "any type whose underlying type is this", so `type Celsius float64`
// also satisfies Number.
type Number interface {
	~int | ~int8 | ~int16 | ~int32 | ~int64 |
		~uint | ~uint8 | ~uint16 | ~uint32 | ~uint64 |
		~float32 | ~float64
}

// Map applies f to every element of s and returns a new slice of results.
// T is the input element type, U the output element type.
//
// TODO: declare and implement Map — type params `[T, U any]`, params
// (s []T, f func(T) U), returns []U.

// Filter returns a new slice containing only the elements for which pred is true.
//
// TODO: declare and implement Filter — type param `[T any]`, params
// (s []T, pred func(T) bool), returns []T.

// Reduce folds s into a single value, starting from init and combining with f.
// Example: Reduce([1,2,3], 0, func(acc, x int) int { return acc + x }) == 6
//
// TODO: declare and implement Reduce — type params `[T, U any]`, params
// (s []T, init U, f func(U, T) U), returns U.

// Sum adds up all elements. The Number constraint lets it work for ints,
// floats, and any type whose underlying type is numeric.
//
// TODO: declare and implement Sum — type param `[T Number]`, one []T param s,
// returns T.

// Keys returns the keys of m in an unspecified order. K must be comparable
// (a requirement for map keys); V can be anything.
//
// TODO: declare and implement Keys — type params `[K comparable, V any]`, one
// map[K]V param m, returns []K.
